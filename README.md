# What problem does BLACKBOX solve?

**Your PC ran fine yesterday. Today it freezes. What changed before it slowed down?**

By the time you open Task Manager, the spike may have passed. A crash entry gives you a time, but the surrounding CPU load, memory use and recent software changes can be scattered across several tools. That makes it hard to decide what to check first.

## How P14 BLACKBOX helps

Start recording before the problem occurs. BLACKBOX keeps a local timeline so you can compare a healthy moment with a slowdown, find the apps using memory and review nearby Windows events. It starts paused. It cannot recover resource samples from before recording started.

For example, suppose RAM rose from 43% to 82% around an update. Select the earlier reading as a baseline, click the spike and ask **“RAM kisne li?”** Check whether the same app grew across both samples. A nearby update is a lead to investigate. The timeline alone cannot prove that the update caused the slowdown.

| Question | Evidence to inspect |
|---|---|
| Why did the PC feel slow? | Peak CPU time, memory delta and recording gaps |
| What changed after an update? | Windows registered software versions and Run entry names |
| What happened before a crash? | Application Error 1000 record and the nearest earlier sample |
| Can I share my findings? | Print a selected interval after reviewing app names and private details |

## Download BLACKBOX for Windows

[Windows x64 installer](https://github.com/pritammedhi/BLACKBOX/releases/download/v1.0.0/BLACKBOX-Setup-x64.exe) · [Portable ZIP](https://github.com/pritammedhi/BLACKBOX/releases/download/v1.0.0/BLACKBOX-Portable-x64.zip) · [Checksums and release notes](https://github.com/pritammedhi/BLACKBOX/releases/tag/v1.0.0)

Windows 10/11 x64 with Edge WebView2 Runtime. No Python installation is needed for either download. Read the [verification instructions](RELEASE.md) before running. GitHub signs build provenance. The Windows publisher is unverified.

- Setup installs for the current user. Sign-in launch is optional and starts paused. To change this setting, run Setup again and change the startup checkbox.
- For portable use, extract the entire ZIP and run BLACKBOX.exe inside the folder. Keep the accompanying files together.
- Use the tray menu to check for updates. Enable **Check GitHub on launch** for automatic checks. Installation remains manual. Close the app before upgrading.
- The uninstaller preserves local data, including the update preference. To remove data, clear history and disable update checks before uninstalling.

![Example timeline showing a CPU spike and rising RAM using synthetic readings](docs/dashboard.png)

*Illustration with 90 synthetic samples. No personal machine history is included.*

## How we built it

We split recording, analysis and presentation so that a slow Windows log query does not hold up resource sampling. Both Windows desktop and browser modes use the same local dashboard.

| Layer | Technology | Implementation choice |
|---|---|---|
| Capture | Python, psutil, threading | [blackbox.py](blackbox.py) samples system counters independently of the browser. |
| Windows evidence | winreg, Windows PowerShell, .NET EventLogReader | [sensors.py](sensors.py) compares registry snapshots and reads crash times and record numbers. |
| Storage | SQLite in write-ahead logging mode | One local database with time-indexed readings and duplicate event suppression. |
| Analysis | Median absolute deviation and multinomial Naive Bayes | Robust spike thresholds and a small in-browser model that routes questions to six calculations. |
| UI | HTML, JavaScript, Canvas and print CSS | [index.html](index.html) draws graphs, replays samples and prepares reports without a web framework. |
| Native shell | pywebview, WebView2, pystray, Pillow | [desktop.py](desktop.py) embeds the dashboard and exposes tray controls. |
| Verification | unittest, Playwright, GitHub Actions, PyInstaller | [Windows CI](.github/workflows/windows.yml) tests the application and packages a temporary test build. |

## System architecture

![Browser and desktop share a loopback server with independent sampling and Windows evidence workers writing SQLite](docs/architecture.svg)

## Data flow

![From start recording through local capture, comparison, storage and optional reporting](docs/data-flow.svg)

Read the [engineering guide](docs/ENGINEERING.md) for the schema, concurrency model, calculations and privacy boundaries. See the [verification report](docs/TESTING.md) for results, reproduction steps and remaining manual checks.

## Start

Download and extract the repository. Use Python 3.10+ and a modern browser.

- Windows with Python Launcher installed: double-click **Start.cmd**. The first launch installs psutil from PyPI if missing.
- Linux or macOS: in the extracted folder run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python blackbox.py
```

The dashboard opens on a random loopback port. If it doesn't open, copy the private URL printed in the terminal into your browser. Keep that URL private. Run one instance per user without administrator privileges.

## Investigate a slowdown

1. Click **Start recording** while the machine is idle. Wait for at least two samples.
2. Choose an early sample with the slider and press **Set baseline here**.
3. Open an ordinary app, wait 20 seconds and press **Latest**. Compare percentages and the biggest memory increase among apps common to both snapshots. Click the graph to inspect a peak. Auto baseline uses the first visible sample.
4. Pause to stop sampling. Closing the tab leaves the recorder running. Ctrl+C in the terminal exits. Restarting opens paused with saved history.

## Using the dashboard

- **Evidence log** shows the newest 500 events. Click one to select the next recorded sample (or the last available), with up to six previous readings for context. Check timestamps, especially around interruptions.
- **Replay** steps through recorded snapshots at 450 ms each. It compresses time and gaps. No screen or audio is captured.
- **Ask locally** uses a small multinomial Naive Bayes classifier trained in the browser on six topic groups. Try “laptop slow kyun hai”, “RAM”, “network speed”, “startup”, “update” or “crash”. It chooses a diagnostic calculation for the selected interval. It cannot execute commands. Mixed questions can be misclassified. No external model or API key.
- **Print / PDF** uses the browser print dialog. Choose Save as PDF. Review names and disable headers/footers to exclude the private URL before sharing. Use browser mode if printing is unavailable inside the native shell.

### Windows desktop development

Use Windows 10/11 x64 with Edge WebView2 Runtime. For development use Python 3.12, install dependencies with `py -3.12 -m pip install -r windows-requirements.txt`, then run `py -3.12 native.py`. The host embeds the same dashboard. Use the tray to hide, show, pause or quit. Closing the window exits desktop mode.

[Windows validation](https://github.com/pritammedhi/BLACKBOX/actions/workflows/windows.yml) tests Windows sources, storage and Chromium interactions, then builds a temporary unsigned PyInstaller folder. Keep the executable and _internal folder together. Building does not test interactive tray behaviour. The [release workflow](.github/workflows/release.yml) separately tests installation and uninstallation before publishing. See [phase plan](PHASES.md).

## How to interpret evidence

| Source | What is observed | Limits |
|---|---|---|
| Every ~10 seconds | CPU interval average, RAM, space used on home volume, combined network rate and 10 largest visible process groups by resident memory | Shared memory may count twice. Short tasks can be missed. First rate requires two samples. |
| Rolling baseline | Previous 12–60 readings since recording started or a long gap | Flag an increase over the median of at least four scaled median absolute deviations and a minimum increase of 20 CPU points, 8 RAM points or 1024 KiB/s. Ordinary workloads can trigger alerts. |
| Windows registry, ~60 seconds | Uninstall display names and versions, Run entry names, user and machine views | Differences indicate observed registry changes. Entries may duplicate across views. Changes during pauses may appear at next scan. No startup delay measurement or per-file attribution. |
| Windows Application log, ~60 seconds | Application Error event 1000 timestamp and record number, up to 100 per query | No crash dump or stack analysis. Events since the last scan can be missed if recording stops. |

Neither a spike nor a nearby event proves a cause or compromise. No automatic fixes.

## Privacy and validation

SQLite data is unencrypted in ~/.p14blackbox/history.db. History includes app names and Windows inventory. No screenshots, command lines, typed keys, addresses, crash messages or packet contents are saved. Keep 1, 3 or 7 days under Storage & privacy. Older rows expire at launch, recording or retention changes. Clear history pauses recording and removes samples, events and inventory. Dependencies require initial installation. Recording works offline. Optional desktop update checks contact GitHub with a user agent containing the app version. Recorded metrics and questions are never included.

Run `python -m unittest test_engine test_history test_updates`, then install Playwright and Chromium with `python -m pip install playwright` and `python -m playwright install chromium`. Run `python test_dashboard.py` for the isolated browser smoke test or `python benchmark.py` for the synthetic seven-day response benchmark. Avoid running the app with elevated privileges.
