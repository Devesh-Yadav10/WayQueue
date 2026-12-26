# WayQueue roadmap

These are proposals. Check [open issues](https://github.com/Oghonazarovpm/WayQueue/issues) before starting. Use [the contribution guide](../CONTRIBUTING.md) for local setup.

## First contributions

### 1. Test duplicate keys across two writers

Start two connections at a barrier and add the same key with different bodies. Check exactly one insertion wins and the stored body belongs to the winner. Use a temporary file and bounded waits.

### 2. Test a retry after closing the database

Schedule a retry at time 30, close the queue and reopen it. Check times 29 and 30, the original payload and the second attempt number. Use explicit now values.

### 3. Test delivery of Unicode and multiline payloads

Round-trip a Tajik message with an emoji, quotes and a newline through a file database and a retry. Assert exact content and key equality.

### 4. Add a runnable offline reminder example

Create examples/offline.py with a temporary database. Demonstrate a failure, delayed retry and successful completion using explicit timestamps. Document expected output and test it without sleeping.

### 5. Document safe recurring reminder keys

Show two daily occurrences with distinct keys and duplicate scheduling of one occurrence. Run the snippet in a test. Explain timezone choice and why completed keys remain reserved.

## Reliability and integrations

### 6. Test competing acknowledgments

Use separate connections to finish the same claim concurrently. Check only one succeeds and the completed job stays unavailable after reopening.

### 7. Test recovery after a worker exits

Use a subprocess that claims a task then exits without finishing. Reopen the file and verify recovery at expiry. Bound process runtime and avoid sleeps.

### 8. Exercise SQLite write contention

Hold a write transaction from another connection. Use a short busy timeout and verify a failed claim does not leave the queue unusable after rollback.

### 9. Test for starvation when one job keeps failing

Demonstrate an immediate retry repeatedly winning a tie. Add an example with bounded backoff that lets the next job run. Keep the queue ordering contract.

### 10. Test the Telegram example without network access

Mock urlopen and time. Verify success, timeout and a rejected response. Check scheduled retry and ensure a dummy token never appears in captured output.

### 11. Test the Django command in isolation

Use a temporary WAYQUEUE_PATH and Django call_command. Run the demo twice and check a single print. Keep Django optional and document the test command.

### 12. Check README code in CI

Extract the quick start Python block from the repository README and run twice in a temporary directory. Verify exactly one visible delivery and no persistent test files.

## Operations

### 13. Benchmark claim time with retained records

Provide a repeatable script measuring claim latency with 0 and 10000 completed entries. Print SQLite version and median latency. Avoid timing thresholds in CI.

### 14. Document backup and restore

Demonstrate the SQLite backup API with an isolated destination. Reopen and check a scheduled and a completed job. Explain the risk of replay after restoring a stale snapshot.

### 15. Show safe shutdown of a polling worker

Provide an offline example using a stop event and bounded polling. Verify shutdown while idle and while a handler is running. Close the connection in its owning thread.

### 16. Demonstrate idempotent delivery

Simulate a crash between a local side effect and finish. Use a unique delivery key in a second SQLite table. A replay must leave exactly one effect.

## Design proposals

### 17. Investigate data retention options

Write a design note comparing redaction with deletion. Explain duplicate keys, completed jobs, migration and backward compatibility. No schema changes in this task.

### 18. Specify retry limits

Propose behavior on the last attempt, crashes during the last lease and manual replay. Include a state table and compatibility plan before changing the API.

### 19. Design read-only queue statistics

Define pending, due, leased and completed at a fixed instant. Explain how to distinguish a retry from an active lease and cover expired tokens. Include sample SQL and fixture results.

### 20. Design cancellation for pending jobs

Compare cancellation and completion, key reuse and races with claim. Include a two-worker timeline and expected outcomes. Wait for design review before implementation.
