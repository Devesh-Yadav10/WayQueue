import unittest
from tempfile import TemporaryDirectory
from contextlib import closing
from wayqueue import Queue

class Tests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = tmp.name + "/jobs.sqlite"
        self.q = Queue(self.path)
        self.addCleanup(self.q.close)
        self.q.add("a", "hello", 10)

    def test_restart(self):
        self.q.close()
        with closing(Queue(self.path)) as q:
            self.assertIsNone(q.claim(now=9))
            self.assertEqual(q.claim(now=10)["body"], "hello")

    def test_duplicate(self):
        self.assertFalse(self.q.add("a","other",1))
        self.assertTrue(self.q.finish(self.q.claim(now=10)))
        self.assertFalse(self.q.add("a","other",1))
        self.assertIsNone(self.q.claim(now=100))

    def test_recovery(self):
        old = self.q.claim(now=10)
        with closing(Queue(self.path)) as other:
            self.assertIsNone(other.claim(now=69))
            new = other.claim(now=70)
            self.assertFalse(self.q.finish(old))
            self.assertTrue(other.finish(new))

    def test_retry(self):
        self.q.finish(self.q.claim(now=10), retry_at=12)
        self.assertIsNone(self.q.claim(now=11))
        self.assertEqual(self.q.claim(now=12)["attempts"],2)

    def test_order(self):
        self.q.add("b","first",5)
        self.assertEqual(self.q.claim(now=10)["id"],"b")

    def test_workers(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        barrier = Barrier(2)

        def worker(_):
            with Queue(self.path) as q:
                barrier.wait(timeout=10)
                return q.claim(now=10)

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(worker, range(2)))
        self.assertEqual(results.count(None), 1)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            self.q.add("", "bad", 0)
        with self.assertRaises(ValueError):
            self.q.claim(lease=float("nan"))
        with self.assertRaises(ValueError):
            self.q.finish(self.q.claim(now=10), retry_at=float("inf"))

    def test_invalid_deadlines_leave_job_untouched(self):
        for now, lease in [(1700000000, 1e-9), (1e308, 1e308),
                           (float("nan"), 60), (float("inf"), 60)]:
            with self.subTest(now=now, lease=lease):
                with self.assertRaises(ValueError):
                    self.q.claim(now=now, lease=lease)
        self.assertEqual(self.q.claim(now=10)["attempts"], 1)

    def test_fractional_deadline(self):
        self.q.claim(now=10, lease=0.25)
        self.assertIsNone(self.q.claim(now=10.24))
        self.assertEqual(self.q.claim(now=10.25)["attempts"], 2)

    def test_stale_retry_cannot_reschedule_new_owner(self):
        first = self.q.claim(now=10)
        second = self.q.claim(now=70)
        self.assertFalse(self.q.finish(first, retry_at=71))
        self.assertIsNone(self.q.claim(now=71))
        self.assertTrue(self.q.finish(second))

    def test_same_time_uses_key_order(self):
        self.q.add("z", "last", 10)
        self.q.add("b", "middle", 10)
        self.assertEqual([self.q.claim(now=10)["id"] for _ in range(3)],
                         ["a", "b", "z"])
