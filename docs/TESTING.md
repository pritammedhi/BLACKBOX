# Verification report

If BLACKBOX misses a change or reports stale data, the timeline can mislead someone investigating a slowdown. These checks exercise capture, storage, presentation and desktop startup.

## Phase 6 • public v1.0.0

[Release run](https://github.com/pritammedhi/BLACKBOX/actions/runs/52493633651) passed on Windows for aecbb20. All ten unit tests passed, including version ordering, invalid release metadata and opt-in preferences. Chromium, packaged window and installed window tests passed. Setup was run with startup deselected, then reinstalled with startup selected. The test verified shortcut absence, creation and removal on uninstall. It did not simulate an actual sign-in.

The [published binaries](https://github.com/pritammedhi/BLACKBOX/releases/tag/v1.0.0) were downloaded again. Both hashes matched SHA256SUMS.txt and the portable archive passed integrity testing. GitHub CLI 2.108.0 verified both provenance signatures using the inline attestation bundles from GitHub's REST API. Windows Authenticode signing remains unavailable. The live release API returned v1.0.0. Future update prompts and tray interaction still require interactive testing.

## Historical phase 5 results

Application revision [fc4d99f](https://github.com/pritammedhi/BLACKBOX/commit/fc4d99f) passed [Windows validation run 52486824330](https://github.com/pritammedhi/BLACKBOX/actions/runs/52486824330). Documentation-only commits can follow this revision.

| Check | Windows runner | Linux workspace |
|---|---|---|
| Warm-up, outlier, noisy history, inventory diff | 4 passed | 4 passed |
| Registry and event reader API calls | Passed | Windows only, skipped |
| Legacy data, retention and clearing | Passed | Passed |
| Duplicate crash ID and stale scan after clearing | Passed | Passed |
| Playwright Chromium dashboard scenario | Passed | Passed twice |
| PyInstaller folder and artifact upload | Passed | Windows only |
| Packaged window opens, responds and closes successfully | Passed | Windows only |

The browser test records two samples, pauses, exercises all six intents and an unknown question, checks report generation and PDF bytes, replays, pins, reloads and clears. It checks horizontal fit at 375 px. It also checks rejection of bad origins, unrecognized actions, invalid cursors and a missing URL token. An oversized timestamp previously reached SQLite. The handler now rejects invalid bounds before querying.

## Reproduce from the repository root

Use Python 3.12 in an isolated virtual environment. Windows validation uses windows-requirements.txt. The browser-only path uses requirements.txt.

```sh
python -m pip install -r requirements.txt playwright
python -m playwright install chromium
python -m unittest test_engine test_history -v
python test_dashboard.py
python benchmark.py
```

For native packaging, use the [Windows workflow](../.github/workflows/windows.yml) and [window smoke test](../.github/smoke.ps1) on an isolated runner. The temporary artifact is named BLACKBOX-Windows-test. GitHub reported SHA-256 b299f56443c1a98868ab3a7d97d53fbd64992a0efa77a38638b006506201abb9 for this run only. Artifacts expire after three days.

## Measurements and limits

One Linux benchmark took 0.222 s for 100 back-to-back capture calls with 17.9 MiB RSS afterward. Calls within one second replace the same row. A separate seven-day synthetic dataset with 60,480 rows produced a 17.4 MiB response in 0.203 s with 38.7 MiB RSS afterward. These are backend observations. They exclude browser rendering and Windows sensors.

The native smoke test checks the window title, responsiveness, close request and exit code. It does not exercise tray actions, WebView controls or a real crash. The Windows sensor test can pass with an empty event log. See the [manual review checklist](../REVIEW.md). These earlier checks preceded the phase 6 release.
