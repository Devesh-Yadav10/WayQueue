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
