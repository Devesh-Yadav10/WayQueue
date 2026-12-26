"""One worker tick. Set BOT_TOKEN and CHAT_ID before running."""
import json
import os
import time
from urllib.request import urlopen, Request
from wayqueue import Queue


def tick(q, token):
    job = q.claim()
    if job is None:
        return
    try:
        req = Request(f"https://api.telegram.org/bot{token}/sendMessage",
                      data=job["body"].encode(), headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=10) as response:
            if not json.load(response)["ok"]:
                raise RuntimeError("message rejected")
    except Exception:
        q.finish(job, retry_at=time.time() + 120)
        raise RuntimeError("Delivery failed. Retry scheduled.") from None
    if not q.finish(job):
        print("Lease was reclaimed. Check for duplicate delivery.")


if __name__ == "__main__":
    with Queue("telegram.db") as queue:
        queue.add("demo-1", json.dumps({"chat_id": os.environ["CHAT_ID"],
                                       "text": "Class starts soon"}), time.time())
        tick(queue, os.environ["BOT_TOKEN"])
