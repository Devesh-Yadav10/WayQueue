import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from wayqueue import Queue


class LeaseStatsTests(unittest.TestCase):
    def test_observer_sees_extended_lease_expire_and_reclaim(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "jobs.db"
            with Queue(path) as worker, Queue(path) as observer:
                worker.add("lesson", "Reminder", 10)
                job = worker.claim(now=10, lease=5)
                self.assertTrue(worker.extend(job, until=20, now=12))

                leased = dict(ready=0, scheduled=0, leased=1, closed=0)
                self.assertEqual(observer.stats(now=15), leased)
                self.assertEqual(observer.stats(now=19), leased)
                self.assertEqual(observer.stats(now=20),
                                 dict(ready=1, scheduled=0, leased=0, closed=0))

                replacement = observer.claim(now=20, lease=5)
                self.assertEqual(replacement["attempts"], 2)
                self.assertEqual(worker.stats(now=20), leased)
                self.assertTrue(observer.finish(replacement))
                self.assertEqual(worker.stats(now=20),
                                 dict(ready=0, scheduled=0, leased=0, closed=1))
