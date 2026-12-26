# WayQueue

[![PyPI version](https://img.shields.io/pypi/v/wayqueue)](https://pypi.org/project/wayqueue/) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/Oghonazarovpm/WayQueue/blob/main/LICENSE) [![Tests](https://github.com/Oghonazarovpm/WayQueue/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Oghonazarovpm/WayQueue/actions/workflows/ci.yml)

Schedule reminders in a local SQLite file with Python 3.9+ and no runtime dependencies.
Useful for small bots and teaching background jobs on one machine.

## Installation

Install from [PyPI](https://pypi.org/project/wayqueue/) using Python 3.9 or later:

```bash
pip install wayqueue
```

For a local checkout, run `python -m pip install .`.

## Try it

Run this example twice using the same database. Only the first run prints the reminder.

```python
import time
from wayqueue import Queue

with Queue("reminders.db") as q:
    q.add("lesson-42", "Class starts soon", time.time())
    job = q.claim(lease=60)
    if job:
        print(job["body"])
        if not q.finish(job):
            print("Another worker reclaimed this job")
```

## Worker contract

- `add(key, body, due)` stores a string payload. Use a unique nonempty string per occurrence and Unix seconds. Duplicate keys return False, even after completion.
- `claim(lease=60)` returns the earliest due job or None. The result contains id, body, attempts and token. Use one connection per thread and poll from your own loop.
- `finish(job)` acknowledges delivery. On failure call `q.finish(job, retry_at=time.time()+120)`. Both return False if another worker has reclaimed or completed the job.
- A crash leaves the job eligible after the lease expires. A crash after delivery may produce duplicates. Make handlers idempotent and choose a lease longer than normal processing time.

SQLite serializes writes. Use local storage. Completed records remain in the file, so avoid sensitive bodies and plan retention. There is no retry limit or built-in scheduler.

## Examples

- [Telegram](https://github.com/Oghonazarovpm/WayQueue/blob/main/examples/telegram.py) sends one real message with BOT_TOKEN and CHAT_ID from the environment. Run again to process a due retry.
- [Django](https://github.com/Oghonazarovpm/WayQueue/blob/main/examples/django_reminders.py) goes in an installed app's management/commands directory with package initializers. Set WAYQUEUE_PATH in settings to a writable database path. Run `python manage.py django_reminders --demo`.

## Contributing

[Contributor guide](https://github.com/Oghonazarovpm/WayQueue/blob/main/CONTRIBUTING.md) · [Roadmap](https://github.com/Oghonazarovpm/WayQueue/blob/main/docs/roadmap.md) · [Практикум на русском](https://github.com/Oghonazarovpm/WayQueue/blob/main/docs/workshop-ru.md)


Run `python -m unittest -v`. Include a regression test for fixes. Report issues with Python and SQLite versions and a minimal example without credentials or user data.

Distributed under the [MIT License](https://github.com/Oghonazarovpm/WayQueue/blob/main/LICENSE).
