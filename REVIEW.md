# Phase 5 review

See the [current verification report](docs/TESTING.md) for the packaged Windows smoke test, measurements and remaining limits.

## Joint checks before phase 6

- Confirm unsigned folder starts on a clean Windows 11 account with WebView2. Verify tray hide, restore, pause and quit. No elevated rights.
- Check startup inventory against known entries and compare a normal app update with the registry diff. Verify a known Application Error 1000 record where available. Check behaviour with restricted log access.
- Review the printed report for personal names and URL headers. Compare one low-memory PC against the recorder-only baseline including WebView2 overhead. Test sleep, resume and long sessions.
- Decide whether to expand the six-intent model, keep the current privacy defaults and approve signing, packaging and update policy. Phase 6 remains on hold.
