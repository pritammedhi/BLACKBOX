# P14 BLACKBOX

Local PC flight recorder with a timeline and rule-based Hinglish explanations. Runs on the computer where you start Python. No cloud account, telemetry upload or remote access.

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

## Privacy and limits

Every ten seconds the recorder saves time, CPU and RAM percentages, space used on the home volume, aggregate network throughput and the ten largest visible process groups by resident memory. Network rate needs two readings. CPU and network are interval averages. App memory can double-count shared pages. App names can be sensitive.

SQLite data is unencrypted in ~/.p14blackbox/history.db. Keep 1, 3 or 7 days under **Storage & privacy**. Old rows expire on launch, recording or retention change. Clear history pauses and removes samples. No screenshots, keys, command lines, packet contents or browsing history are collected. Dependencies require initial installation, then operation is offline.

Only recorded periods are available. Short events may be missed. Charts compare observations and do not establish causality, identify malware or reconstruct installer or crash events. This release does not include an AI model or automatic repairs.

## Browser smoke test

Install playwright with pip, then run `python -m playwright install chromium` and `python test_dashboard.py`. Uses temporary history, tests recording, origin rejection, comparison, pause, pinning, reload and deletion. Linux Chromium tested. Windows and macOS remain unverified.
