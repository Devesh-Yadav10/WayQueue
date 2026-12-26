# 0.2.0

- Cancel and reschedule waiting jobs by key. A cancelled key remains reserved.
- Extend an active lease with its claim token and an absolute deadline.
- Inspect ready, scheduled, leased and closed counts with one SQLite query.
- Reject leases that overflow or round down to the current timestamp.
- Existing 0.1.0 databases work without schema migration. No new dependencies.

Install with `python -m pip install --upgrade wayqueue==0.2.0`. Stop workers and back up the database before upgrading. A cancelled job counts as closed. An expired job is ready for reclaim but stays protected from cancellation while it has a token.
