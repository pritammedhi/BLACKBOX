"""Reproducible local recorder microbenchmark. No history is retained."""

import json
import os
import tempfile
import time
from pathlib import Path

import psutil

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        os.environ.update(HOME=tmp, USERPROFILE=tmp)
        assert Path.home() == Path(tmp)
        import blackbox as b

        proc = psutil.Process()
        proc.cpu_percent()
        b.capture()
        start = time.perf_counter()
        for _ in range(100):
            b.capture()
        elapsed = time.perf_counter() - start
        print(
            f"100 samples: {elapsed:.3f}s, RSS {proc.memory_info().rss / 2**20:.1f} MiB"
        )
        row = json.dumps(
            dict(
                cpu=10,
                ram=33,
                net=30,
                disk=55,
                apps={f"example{i}.exe": 123.4 for i in range(10)},
            )
        )
        now = int(time.time())
        with b.db:
            b.db.execute("delete from samples")
            b.db.executemany(
                "insert into samples values (?,?)",
                ((now - i * 10, row) for i in range(60480)),
            )
        start = time.perf_counter()
        response = b.query("read", 0)
        print(
            f"60480 synthetic samples: {len(response) / 2**20:.1f} MiB, {time.perf_counter() - start:.3f}s, post-query RSS {proc.memory_info().rss / 2**20:.1f} MiB"
        )
        b.db.close()
