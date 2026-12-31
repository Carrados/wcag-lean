"""Shared plumbing for harness.py and compare.py: a local web server, one
headless Chrome, and the DevTools Protocol calls that read Chrome's own DOM
and accessibility tree. No measurement logic lives here."""
import functools
import http.server
import os
import threading

CHROME = '/usr/bin/google-chrome'
# --disable-lcd-text: grey-scale antialiasing, so an antialiased pixel is a
# blend of exactly the text colour and its background (LCD antialiasing
# shifts the three channels separately and puts every edge pixel off the
# blend line; that is a property of the display pipeline, not of the page).
CHROME_ARGS = ['--no-sandbox', '--disable-lcd-text', '--font-render-hinting=none',
               '--force-color-profile=srgb', '--hide-scrollbars']
VIEWPORT = {'width': 1280, 'height': 800}


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(directory):
    """Serve a directory on 127.0.0.1 at a free port. Returns (server, base_url)."""
    handler = functools.partial(_Quiet, directory=os.path.abspath(directory))
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, 'http://127.0.0.1:%d' % srv.server_address[1]


def launch(p):
    return p.chromium.launch(executable_path=CHROME, args=CHROME_ARGS)


def html_files(directory):
    """Every .html file under a directory, as sorted relative paths."""
    out = []
    for root, _, files in os.walk(directory):
        for f in files:
            if f.endswith('.html'):
                out.append(os.path.relpath(os.path.join(root, f), directory).replace(os.sep, '/'))
    return sorted(out)


def url_path(rel):
    """The URL path a file is served at: x/index.html -> /x/."""
    if rel == 'index.html':
        return '/'
    if rel.endswith('/index.html'):
        return '/' + rel[:-len('index.html')]
    return '/' + rel


def dom_elements(cdp):
    """Chrome's DOM as a list of element nodes in document order (the same
    order as document.querySelectorAll('*')): [{name, attrs, backend}]."""
    root = cdp.send('DOM.getDocument', {'depth': -1, 'pierce': False})['root']
    out = []

    def walk(n):
        if n.get('nodeType') == 1:
            a = n.get('attributes', [])
            out.append({'name': n.get('localName', ''), 'attrs': dict(zip(a[0::2], a[1::2])),
                        'backend': n['backendNodeId']})
        for c in n.get('children', []):
            walk(c)
    walk(root)
    return out


def ax_by_backend(cdp):
    """Chrome's accessibility tree: (nodes in tree order, backend DOM id -> node)."""
    cdp.send('Accessibility.enable')
    nodes = cdp.send('Accessibility.getFullAXTree')['nodes']
    by = {}
    for n in nodes:
        b = n.get('backendDOMNodeId')
        if b is not None and b not in by:
            by[b] = n
    return nodes, by


def ax_role(n):
    return (n.get('role') or {}).get('value', '') if n else None


def ax_name(n):
    return (n.get('name') or {}).get('value', '') if n else None
