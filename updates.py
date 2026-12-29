"""Desktop-only update checks. Never download or execute application code."""
import json
import re
import threading
import urllib.request
import webbrowser
from pathlib import Path

VERSION = "1.0.0"
REPO = "pritammedhi/BLACKBOX"
PREF = Path.home() / ".p14blackbox" / "check-updates"
busy = threading.Lock()


def newer(tag):
    if not isinstance(tag, str) or not re.fullmatch(r"v\d{1,6}\.\d{1,6}\.\d{1,6}", tag, re.ASCII):
        raise ValueError("Unexpected version")
    return tuple(map(int, tag[1:].split("."))) > tuple(map(int, VERSION.split(".")))


def latest():
    url = f"https://api.github.com/repos/{REPO}/releases/latest"
    request = urllib.request.Request(url, headers={"User-Agent": f"BLACKBOX/{VERSION}"})
    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read(512000))["tag_name"]


def check(automatic=False):
    import ctypes
    if not busy.acquire(blocking=False):
        return
    message = ctypes.windll.user32.MessageBoxW
    try:
        try:
            tag = latest()
            available = newer(tag)
        except (OSError, ValueError, KeyError, TypeError):
            if not automatic:
                message(0, "Could not reach or verify GitHub release metadata.", "BLACKBOX", 48)
            return
        if available:
            if message(0, f"Version {tag} is available. Open the GitHub download page?", "BLACKBOX", 36) == 6:
                webbrowser.open(f"https://github.com/{REPO}/releases/tag/{tag}")
        elif not automatic:
            message(0, f"Version {VERSION} is up to date.", "BLACKBOX", 64)
    finally:
        busy.release()


def start_check(automatic=False):
    threading.Thread(target=check, args=(automatic,), daemon=True).start()


def toggle():
    if PREF.exists():
        PREF.unlink()
    else:
        PREF.touch()
