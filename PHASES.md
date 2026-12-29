# BLACKBOX engineering plan

1. Recorder reliability — isolate sampling from HTTP, preserve v1 history, bound retention, profile overhead.
2. Windows evidence — compare installed programs and startup entries, read crash events and correlate with recorded samples.
3. Analysis — robust rolling anomaly detection, offline Hinglish intent recognition and evidence-based answers.
4. Investigation workspace — event navigation, replay, printable PDF reports and native Windows shell with tray controls.
5. Verification — unit and browser tests, Windows CI and an unsigned portable test build. Review platform results and privacy before distribution.
6. Distribution — per-user installer, optional sign-in launch, opt-in update notifications, portable build, SHA-256 checksums and signed GitHub provenance. Windows Authenticode requires an authorized publisher certificate. [Release details](RELEASE.md).
