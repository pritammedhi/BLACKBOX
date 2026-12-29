import json, os, platform, secrets, sqlite3, time, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
import psutil as ps

home = Path.home()/'.p14blackbox'
home.mkdir(mode=0o700, exist_ok=True)
db = sqlite3.connect(home/'history.db')
db.execute('create table if not exists samples(t integer primary key, data text)')
db.execute('create table if not exists prefs(days integer)')
days = (db.execute('select days from prefs').fetchone() or [3])[0]
running = False
net = None
token = secrets.token_urlsafe(24)
html = Path(__file__).with_name('index.html').read_bytes()

def prune():
    with db:
        db.execute('delete from samples where t < ?', (time.time()-86400*days,))

def capture():
    global net
    apps = {}
    for p in ps.process_iter(['name','memory_info']):
        name, mem = p.info['name'], p.info['memory_info']
        if name and mem:
            apps[name] = apps.get(name,0)+mem.rss
    n = ps.net_io_counters()
    now = time.monotonic()
    rate = None
    if n:
        total = n.bytes_recv+n.bytes_sent
        if net and total>=net[0] and now>net[1]:
            rate = round((total-net[0])/(now-net[1])/1024,1)
        net = total,now
    m = ps.virtual_memory()
    data = dict(cpu=ps.cpu_percent(),ram=m.percent,disk=ps.disk_usage(str(home)).percent,
                net=rate,apps={k:round(v/1048576,1) for k,v in sorted(apps.items(),key=lambda x:-x[1])[:10]})
    with db:
        db.execute('insert or replace into samples values (?,?)',(int(time.time()),json.dumps(data)))
    prune()

class Handler(BaseHTTPRequestHandler):
    timeout = 1
    def log_message(self,*args): pass
    def reply(self,body,typ='application/json'):
        self.send_response(200)
        self.send_header('Content-Type',typ)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.headers.get('Host')!=host or self.path!='/'+token+'/':
            return self.send_error(404)
        self.reply(html,'text/html; charset=utf-8')
    def do_POST(self):
        global running, days, net
        if self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host or self.path!='/'+token+'/api':
            return self.send_error(403)
        action=self.headers.get('X-Action','')
        if action=='start' and not running:
            net=None
            ps.cpu_percent()
            time.sleep(.15)
            capture()
            running=True
            self.server.next=time.monotonic()+10
        elif action=='pause': running=False
        elif action=='clear':
            running=False
            with db: db.execute('delete from samples')
            db.execute('vacuum')
        elif action in ('1','3','7'):
            days=int(action)
            with db:
                db.execute('delete from prefs')
                db.execute('insert into prefs values (?)',(days,))
            prune()
        try:
            since=int(self.headers.get('X-Since','0'))
        except ValueError: return self.send_error(400)
        rows=[dict(t=t,**json.loads(s)) for t,s in db.execute('select * from samples where t>? order by t',(since,))]
        first=db.execute('select min(t) from samples').fetchone()[0]
        self.reply(json.dumps(dict(rows=rows,first=first,days=days,running=running,os=platform.system())).encode())

if __name__=='__main__':
    prune()
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        server.timeout=.5
        host='127.0.0.1:'+str(server.server_port)
        url='http://'+host+'/'+token+'/'
        print('BLACKBOX | Ctrl+C to stop and exit. Open locally:',url,flush=True)
        if not os.getenv('BB_TEST'): webbrowser.open(url)
        try:
            while True:
                server.handle_request()
                if running and time.monotonic()>=server.next:
                    capture()
                    server.next=time.monotonic()+10
        except KeyboardInterrupt: pass
        finally: db.close()
