"""Exercise storage, legacy format and retention in an isolated child process."""

import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = r"""
import json, time
from pathlib import Path
import os
assert Path.home() == Path(os.environ['BB_TMP'])
import blackbox as b
t=int(time.time())
def query(action):
    return json.loads(b.query(action,0))
with b.db:
    for age in [0,2,6]:
        b.db.execute('insert into samples values (?,?)',(t-age*86400,json.dumps({'apps':{'A,"β':12}})))
        b.event(t-age*86400,'Crash • test')
assert len(query('7')['rows'])==3
assert len(query('3')['events'])==2
assert query('1')['rows']==[{'t':t,'apps':{'A,"β':12}}]
assert not query('clear')['events']
assert not query('read')['rows']
b.db.close()
"""


class Storage(unittest.TestCase):
    def test_retention(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, BB_TMP=tmp)
            subprocess.run([sys.executable, "-c", SCRIPT], env=env, check=True)

    def test_delayed_scan_and_duplicate_events(self):
        script = r"""
import json, os, time
from pathlib import Path
assert Path.home() == Path(os.environ['BB_TMP'])
import blackbox as b
t=int(time.time())
b.inventory=lambda: {'Software':{'Editor':'1'},'Startup':{}}
b.crashes=lambda since: [(t, 123)]
b.scan(b.generation, t)
b.scan(b.generation, t)
assert len(json.loads(b.query('read',0))['events'])==1
b.inventory=lambda: {'Software':{'Editor':'2'},'Startup':{}}
b.scan(b.generation, t)
assert len(json.loads(b.query('read',0))['events'])==2
old=b.generation
b.query('clear',0)
b.scan(old,t)
state=json.loads(b.query('read',0))
assert not state['inventory'] and not state['events']
b.db.close()
"""
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, HOME=tmp, USERPROFILE=tmp, BB_TMP=tmp)
            subprocess.run([sys.executable, "-c", script], env=env, check=True)
