import io
import json
import os
import platform
import secrets
import sqlite3
import sys
import threading
import time
import webbrowser
from collections import deque
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import psutil as ps

from sensors import anomalies, changes, crashes, inventory

home = Path.home() / ".p14blackbox"
home.mkdir(mode=0o700, exist_ok=True)
db = sqlite3.connect(home / "history.db", check_same_thread=False)
db.execute("create table if not exists samples(t integer primary key, data text)")
db.execute("create table if not exists prefs(days integer)")
days = (db.execute("select days from prefs").fetchone() or [3])[0]
running = False
net = None
token = secrets.token_urlsafe(24)
html = Path(__file__).with_name("index.html").read_bytes()

lock = threading.RLock()
wake = threading.Event()
history = deque(maxlen=60)
windows = sys.platform == "win32"
generation = 0
health = {}
last_scan = 0
last_event = 0
db.executescript("""
PRAGMA journal_mode=WAL;
PRAGMA secure_delete=ON;
CREATE TABLE IF NOT EXISTS events(t INTEGER, msg TEXT, UNIQUE(t,msg));
CREATE TABLE IF NOT EXISTS inventory(data TEXT);
""")


def prune():
    cutoff = int(time.time() - 86400 * days)
    with db:
        for table in ("samples", "events"):
            db.execute(f"delete from {table} where t < ?", (cutoff,))
        if not db.execute("select 1 from samples limit 1").fetchone():
            db.execute("delete from inventory")


def event(t, msg):
    db.execute("insert or ignore into events values (?,?)", (t, msg))


def capture():
    global net
    apps = {}
    for p in ps.process_iter(["name", "memory_info"]):
        name, mem = p.info["name"], p.info["memory_info"]
        if name and mem:
            apps[name] = apps.get(name, 0) + mem.rss
    n = ps.net_io_counters()
    now = time.monotonic()
    rate = None
    if n:
        total = n.bytes_recv + n.bytes_sent
        if net and total >= net[0] and now > net[1]:
            rate = round((total - net[0]) / (now - net[1]) / 1024, 1)
        net = total, now
    m = ps.virtual_memory()
    data = dict(
        cpu=ps.cpu_percent(),
        ram=m.percent,
        disk=ps.disk_usage(str(home)).percent,
        net=rate,
        apps={
            k: round(v / 1048576, 1)
            for k, v in sorted(apps.items(), key=lambda x: -x[1])[:10]
        },
    )
    t = int(time.time())
    if history and t - history[-1]["t"] > 20:
        history.clear()
        data["net"] = None
    with db:
        db.execute("insert or replace into samples values (?,?)", (t, json.dumps(data)))
        for msg in anomalies(history, data):
            event(t, msg)
    history.append(dict(t=t, **data))
    prune()


def monitor():
    global last_scan
    while True:
        wake.wait(1)
        wake.clear()
        with lock:
            if not running:
                continue
            if time.monotonic() >= server.next:
                try:
                    capture()
                    health.pop("sampling", None)
                except Exception as e:
                    health["sampling"] = type(e).__name__
                server.next = time.monotonic() + 10
            if not windows or time.monotonic() < last_scan:
                continue
            last_scan = time.monotonic() + 60
            epoch = generation
            since = last_event
        # Slow event log queries run outside the HTTP and sampling paths.
        threading.Thread(target=scan, args=(epoch, since), daemon=True).start()


def scan(epoch, since):
    global last_event
    now = int(time.time())
    for kind, read in [("inventory", inventory), ("crashes", lambda: crashes(since))]:
        try:
            result = read()
            with lock, db:
                if generation != epoch:
                    return
                if kind == "inventory":
                    old = db.execute("select data from inventory").fetchone()
                    if old:
                        for msg in changes(json.loads(old[0]), result):
                            event(now, msg)
                    db.execute("delete from inventory")
                    db.execute(
                        "insert into inventory values (?)", (json.dumps(result),)
                    )
                else:
                    for t, record in result:
                        event(t, f"Crash • Application Error 1000 • record {record}")
                    last_event = now
                health.pop(kind, None)
        except Exception as e:
            with lock:
                if epoch == generation:
                    health[kind] = type(e).__name__


def query(action, since):
    global running, days, net, generation, last_scan, last_event
    with lock:
        if action == "start" and not running:
            generation += 1
            history.clear()
            net = None
            ps.cpu_percent()
            time.sleep(0.15)
            capture()
            running = True
            last_event = int(time.time())
            last_scan = 0
            server.next = time.monotonic() + 10
            wake.set()
        elif action in ("pause", "clear"):
            running = False
            generation += 1
            if action == "clear":
                history.clear()
                health.clear()
                with db:
                    for table in ("samples", "events", "inventory"):
                        db.execute(f"delete from {table}")
                db.execute("pragma wal_checkpoint(truncate)")
        elif action in ("1", "3", "7"):
            days = int(action)
            with db:
                db.execute("delete from prefs")
                db.execute("insert into prefs values (?)", (days,))
            prune()
        raw = db.execute(
            "select t,data from samples where t>=? order by t", (since,)
        ).fetchall()
        first = db.execute("select min(t) from samples").fetchone()[0]
        events = db.execute(
            "select t,msg from events order by t desc limit 500"
        ).fetchall()
        inv = db.execute("select data from inventory").fetchone()
        state = dict(
            first=first,
            days=days,
            running=running,
            os=platform.system(),
            events=events,
            inventory=json.loads(inv[0]) if inv else {},
            health=health.copy(),
        )
    # Stored samples are JSON objects. Avoid materialising 60k decoded app maps.
    buf = io.BytesIO()
    buf.write(json.dumps(state)[:-1].encode())
    buf.write(b',"rows":[')
    for index, (t, payload) in enumerate(raw):
        if index:
            buf.write(b",")
        buf.write(('{"t":' + str(t) + "," + payload[1:]).encode())
    buf.write(b"]}")
    return buf.getvalue()


class Handler(BaseHTTPRequestHandler):
    timeout = 1

    def log_message(self, *args):
        pass

    def reply(self, body, typ="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", typ)
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'",
        )
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("Host") != host or self.path != "/" + token + "/":
            return self.send_error(404)
        self.reply(html, "text/html; charset=utf-8")

    def do_POST(self):
        if (
            self.headers.get("Host") != host
            or self.headers.get("Origin") != "http://" + host
            or self.path != "/" + token + "/api"
        ):
            return self.send_error(403)
        action = self.headers.get("X-Action", "")
        try:
            since = int(self.headers.get("X-Since", "0"))
        except ValueError:
            return self.send_error(400)
        if not 0 <= since < 2**63 or action not in {
            "read",
            "start",
            "pause",
            "clear",
            "1",
            "3",
            "7",
        }:
            return self.send_error(400)
        self.reply(query(action, since))


def run():
    global host, server
    prune()
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.timeout = 0.5
        host = "127.0.0.1:" + str(server.server_port)
        url = "http://" + host + "/" + token + "/"
        print("BLACKBOX | Ctrl+C to stop and exit. Open locally:", url, flush=True)
        threading.Thread(target=monitor, daemon=True).start()
        if "--desktop" in sys.argv:
            from desktop import launch

            threading.Thread(target=server.serve_forever, daemon=True).start()
            launch(url, query)
            return
        if not os.getenv("BB_TEST"):
            webbrowser.open(url)
        try:
            while True:
                server.handle_request()
        except KeyboardInterrupt:
            pass
        finally:
            with lock:
                db.close()


if __name__ == "__main__":
    run()
