#!/usr/bin/env python3
"""Reviewer's probe: a right-to-left override before two links in one paragraph.
Does Tab order still follow what the eye sees? (T6 only asks that every stop is reached.)"""
import functools, http.server, json, os, subprocess, sys, threading
from playwright.sync_api import sync_playwright
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = '/tmp/rv/probes/bidi'
site = {"name": "Probe", "lang": "en", "nav": [], "footer": [{"p": ["Foot"]}], "pages": [{"path": "/", "title": "Bidi", "blocks": [
    {"p": ["\u202e", {"link": ["first"], "href": "/a/"}, " then ", {"link": ["second"], "href": "/b/"}, " then ", {"link": ["third"], "href": "/c/"}]}]}]}
os.makedirs('/tmp/rv/probes', exist_ok=True); f = '/tmp/rv/probes/bidi.json'; json.dump(site, open(f, 'w'))
json.dump(site, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probes', 'bidi.json'), 'w'), ensure_ascii=True)
r = subprocess.run([sys.executable, '-I', os.path.join(C, 'check.py'), f], capture_output=True, text=True); print(r.stdout.strip())
subprocess.run(['rm', '-rf', OUT]); os.makedirs('/tmp/rv/probes/e', exist_ok=True)
print(subprocess.run([sys.executable, '-I', os.path.join(C, 'compile.py'), f, '/tmp/rv/probes/e', OUT], capture_output=True, text=True).stdout.strip())
subprocess.run([sys.executable, '-I', os.path.join(C, 'harness.py'), OUT, OUT + '-harness.json'], capture_output=True, text=True)
print('harness:', json.load(open(OUT + '-harness.json'))['summary']['total_mismatches'], 'mismatches')
h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=OUT); h.log_message = lambda *a, **k: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(); pg.goto('http://127.0.0.1:%d/' % srv.server_address[1])
    print('left edge of each link in main, in document order:', pg.evaluate("[...document.querySelectorAll('main a')].map(a=>[a.textContent, Math.round(a.getBoundingClientRect().left)])"))
    order = []
    for i in range(6):
        pg.keyboard.press('Tab'); order.append(pg.evaluate("document.activeElement===document.body?'BODY':document.activeElement.textContent"))
    print('Tab order:', order); b.close()
