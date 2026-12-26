# Contributing to WayQueue

Start with the [open issues](https://github.com/Oghonazarovpm/WayQueue/issues) or [roadmap](docs/roadmap.md). Russian, Tajik and English reports are welcome. Check for existing work and describe your approach before starting a larger change.

## Local development

Fork the repository, clone your fork and open its root. Python 3.9+ with SQLite is enough for the core tests.

```sh
git switch -c test/retry-after-restart
python -m unittest -v
python -m compileall -q wayqueue.py examples
```

Use a temporary directory for file databases. Pass explicit Unix seconds to claim(now=...) instead of sleeping. Give each thread a separate connection. Never send real Telegram messages in tests. Keep dependencies for integrations optional.

## Review

1. Reproduce the issue with minimal data. For a fix, verify the new test fails on the old implementation.
2. Keep a pull request focused on one behavior. Show the expected result and test command. Document any public API changes.
3. Inspect the diff for local databases, credentials and personal data. Push to your fork and open a pull request against main.
4. Explain design choices and respond to review. CI runs the same suite on three Python versions.

For an adoption report, share a public usage link only with the project owner's permission. Describe what is scheduled, the failure you observed and the version in use. Private data is unnecessary.

For classroom practice see [the Russian workshop](docs/workshop-ru.md).
