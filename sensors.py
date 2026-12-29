"""Local observations only. No command strings, account names or crash messages."""

import subprocess
import sys
from statistics import median


def anomalies(history, current):
    if len(history) < 12:
        return []
    out = []
    for metric, floor in [("cpu", 20), ("ram", 8), ("net", 1024)]:
        values = [r[metric] for r in history if r[metric] is not None]
        if current[metric] is None or len(values) < 12:
            continue
        center = median(values)
        mad = median(abs(x - center) for x in values)
        if current[metric] - center >= max(floor, 4 * 1.4826 * mad):
            unit = " KiB/s" if metric == "net" else "%"
            out.append(
                f"{metric.upper()} spike • {current[metric]}{unit} vs median {center:g}{unit} ({len(values)} samples)"
            )
    return out


def changes(old, new):
    if old is None:
        return []
    result = []
    for category in ("Software", "Startup"):
        a, b = old[category], new[category]
        for key in sorted(a.keys() | b.keys()):
            if key not in a:
                result.append(f"{category} added • {key} {b[key]}")
            elif key not in b:
                result.append(f"{category} removed • {key} {a[key]}")
            elif a[key] != b[key]:
                result.append(f"{category} changed • {key} {a[key]} → {b[key]}")
    return result


def inventory():
    import winreg as w

    result = {"Software": {}, "Startup": {}}
    for root, scope in [(w.HKEY_LOCAL_MACHINE, "PC"), (w.HKEY_CURRENT_USER, "User")]:
        for view, flag in [("64", w.KEY_WOW64_64KEY), ("32", w.KEY_WOW64_32KEY)]:
            for kind, leaf in [("Software", "Uninstall"), ("Startup", "Run")]:
                path = "Software\\Microsoft\\Windows\\CurrentVersion\\" + leaf
                try:
                    key = w.OpenKey(root, path, 0, w.KEY_READ | flag)
                except FileNotFoundError:
                    continue
                with key:
                    subkeys, values, _ = w.QueryInfoKey(key)
                    for i in range(subkeys if kind == "Software" else values):
                        if kind == "Software":
                            with w.OpenKey(
                                key, w.EnumKey(key, i), 0, w.KEY_READ | flag
                            ) as child:
                                try:
                                    name = w.QueryValueEx(child, "DisplayName")[0]
                                except FileNotFoundError:
                                    continue
                                try:
                                    version = w.QueryValueEx(child, "DisplayVersion")[0]
                                except FileNotFoundError:
                                    version = ""
                        else:
                            name = w.EnumValue(key, i)[0]
                            version = ""
                        result[kind][f"{name} [{scope}/{view}]"] = str(version)
    return result


def crashes(since):
    if sys.platform != "win32":
        return []
    # Read event metadata only. Never store event payloads.
    import os
    from pathlib import Path

    exe = (
        Path(os.environ["SystemRoot"])
        / "System32/WindowsPowerShell/v1.0/powershell.exe"
    )
    script = """
    $ErrorActionPreference='Stop'
    $from=[DateTimeOffset]::FromUnixTimeSeconds(%d).UtcDateTime.ToString('yyyy-MM-ddTHH:mm:ss.fffZ')
    $xpath="*[System[Provider[@Name='Application Error'] and EventID=1000 and TimeCreated[@SystemTime >= '$from']]]"
    $query=[System.Diagnostics.Eventing.Reader.EventLogQuery]::new('Application',[System.Diagnostics.Eventing.Reader.PathType]::LogName,$xpath)
    $query.ReverseDirection=$true
    $reader=[System.Diagnostics.Eventing.Reader.EventLogReader]::new($query)
    try {
        for($i=0; $i -lt 100; $i++) {
            $entry=$reader.ReadEvent()
            if($null -eq $entry){break}
            $ts=([DateTimeOffset]$entry.TimeCreated).ToUnixTimeSeconds()
            Write-Output "$ts,$($entry.RecordId)"
            $entry.Dispose()
        }
    } finally { $reader.Dispose() }
    exit 0
    """ % int(since)
    raw = subprocess.check_output(
        [str(exe), "-NoProfile", "-NonInteractive", "-Command", script],
        timeout=12,
        creationflags=subprocess.CREATE_NO_WINDOW,
        stderr=None if os.getenv("CI") else subprocess.DEVNULL,
    )
    return [
        tuple(map(int, line.split(",")))
        for line in raw.decode("ascii").splitlines()
        if line.strip()
    ]
