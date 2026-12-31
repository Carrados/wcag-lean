#!/usr/bin/env python3
"""Reviewer's probes: run the frozen checker, compiler and harness on review/probes/*.json,
then a keyboard and accessibility-tree probe of keys.json with real key presses.
Outputs go to /tmp/rv/probes and a summary to stdout."""
import functools, glob, http.server, json, os, subprocess, sys, threading
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(HERE); OUT = '/tmp/rv/probes'
os.makedirs(OUT, exist_ok=True)
def run(*a): return subprocess.run([sys.executable, '-I'] + list(a), capture_output=True, text=True)
res = {}
for f in sorted(glob.glob(os.path.join(HERE, 'probes', 'name-*.json'))) + [os.path.join(HERE, 'probes', 'keys.json')]:
    n = os.path.basename(f)[:-5]
    c = run(os.path.join(C, 'check.py'), f)
    if c.returncode != 0:
        res[n] = {'check': 'reject', 'why': c.stdout.strip().splitlines()[0][:90]}; continue
    out = os.path.join(OUT, n); subprocess.run(['rm', '-rf', out])
    empty = os.path.join(OUT, 'empty-assets'); os.makedirs(empty, exist_ok=True)
    k = run(os.path.join(C, 'compile.py'), f, empty, out)
    h = run(os.path.join(C, 'harness.py'), out, os.path.join(OUT, n + '-harness.json'))
    try:
        hj = json.load(open(os.path.join(OUT, n + '-harness.json')))
        det = []
        for pg, v in hj['pages'].items():
            for sch in ('light',):
                for m, r in v[sch].items():
                    if m.startswith('M') and r['mismatches']:
                        det += [(m, d.get('kind'), d.get('chrome'), d.get('manifest')) for d in r['details'][:3]]
        res[n] = {'check': 'accept', 'harness_total': hj['summary']['total_mismatches'], 'details': det}
    except Exception as e:
        res[n] = {'check': 'accept', 'harness': 'no output', 'err': (k.stdout + k.stderr + h.stderr)[-300:]}
names = json.load(open(os.path.join(HERE, 'probes', 'names-all.json')))['pages'][0]['blocks']
for n, r in res.items():
    src = ''
    if n.startswith('name-'):
        src = ascii(names[int(n[5:])]['p'][0]['link'])
    print(n, src, json.dumps(r, ensure_ascii=True)[:420])

# keyboard probe on keys.json
root = os.path.join(OUT, 'keys')
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=root); handler.log_message = lambda *a, **k: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = 'http://127.0.0.1:%d' % srv.server_address[1]
DESC = "(() => {const e=document.activeElement; if(!e||e===document.body) return 'BODY'; return e.tagName+(e.type?'['+e.type+']':'')+' '+(e.id||'')+' '+(e.textContent||'').trim().slice(0,30)+(e.closest('main')?' (in main)':' (outside main)')})()"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1280, 'height': 800}); pg.goto(base + '/', wait_until='load')
    seq = []
    for i in range(40):
        pg.keyboard.press('Tab'); d = pg.evaluate(DESC); seq.append(d)
        if d == 'BODY': break
    print('\nTAB ORDER on /:'); [print('  ', i + 1, s) for i, s in enumerate(seq)]
    radios = pg.evaluate("[...document.querySelectorAll('input[type=radio]')].map(r=>r.id+' name='+r.name+' form#'+[...document.forms].indexOf(r.form))")
    print('radios:', radios)
    tabbed = set(s.split()[1] for s in seq if s.startswith('INPUT[radio]'))
    print('radios reached by Tab:', sorted(tabbed), 'of', len(radios))
    # arrows inside the first group
    pg.goto(base + '/', wait_until='load'); pg.focus('input[type=radio]'); arrow = [pg.evaluate(DESC)]
    for i in range(3): pg.keyboard.press('ArrowDown'); arrow.append(pg.evaluate(DESC))
    print('ArrowDown from the first radio:', arrow)
    print('checked after arrows, per form:', pg.evaluate("[...document.forms].map(f=>[...f.querySelectorAll('input[type=radio]')].map(r=>r.checked))"))
    # skip link
    pg.goto(base + '/', wait_until='load'); pg.keyboard.press('Tab'); a = pg.evaluate(DESC); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    after = pg.evaluate(DESC); url = pg.url.replace(base, ''); pg.keyboard.press('Tab'); nxt = pg.evaluate(DESC)
    print('SKIP LINK: first Tab ->', a, '| Enter -> url', url, 'active', after, '| next Tab ->', nxt)
    # empty page: what the accessibility tree holds
    pg.goto(base + '/empty/', wait_until='load'); cdp = pg.context.new_cdp_session(pg)
    ax = cdp.send('Accessibility.getFullAXTree')['nodes']
    print('EMPTY PAGE accessibility tree:', [(n['role']['value'], n.get('name', {}).get('value')) for n in ax if not n.get('ignored') and n['role']['value'] not in ('generic', 'InlineTextBox', 'none')])
    pg.keyboard.press('Tab'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200); pg.keyboard.press('Tab')
    print('EMPTY PAGE: skip link then Tab ->', pg.evaluate(DESC))
    b.close()
