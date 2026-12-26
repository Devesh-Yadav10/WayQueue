"""Copy into an installed Django app under management/commands/."""
import time
from django.conf import settings
from django.core.management.base import BaseCommand
from wayqueue import Queue


class Command(BaseCommand):
    help = "Print one queued reminder"

    def add_arguments(self, parser):
        parser.add_argument("--demo", action="store_true")

    def handle(self, *args, **options):
        with Queue(settings.WAYQUEUE_PATH) as q:
            if options["demo"]:
                q.add("demo-1", "Class starts soon", time.time())
            job = q.claim()
            if job:
                self.stdout.write(job["body"])
                if not q.finish(job):
                    self.stderr.write("Job reclaimed by another worker")
