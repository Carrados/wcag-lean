#!/usr/bin/env python3
"""Both checkers' verdicts on site JSON files.

    python3 -I verdict.py site.json [more.json ...] [--json out.json] [--keep dir]

For each file: the Python checker's verdict (check.py run as a separate
process, exactly as the experiment runs it), and the Lean checker's verdict
(json2lean.py, then `lean` on the generated file). Needs `lean` on PATH and
the project built (`lake build`); run_one.sh sees to both.
"""
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CONSTRUCT = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(CONSTRUCT))
LEAN_LIB = os.path.join(ROOT, '.lake', 'build', 'lib', 'lean')


def python_verdict(path):
    r = subprocess.run([sys.executable, '-I', os.path.join(CONSTRUCT, 'check.py'), path],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    rules = []
    for line in r.stdout.splitlines():
        m = re.match(r'^(R\d+|G\d+|SHAPE) at ', line)
        if m and m.group(1) not in rules:
            rules.append(m.group(1))
    if r.returncode == 0:
        return 'accept', [], r.stdout
    if r.returncode == 1:
        return 'reject', rules, r.stdout
    return 'error', [], r.stdout + r.stderr


def lean_verdict(path, workdir, models=False):
    """Returns a dict: verdict accept|reject|inexpressible|error, why, same_site."""
    base = re.sub(r'[^A-Za-z0-9_]', '_', os.path.basename(path))
    lean_file = os.path.join(workdir, base + '.lean')
    cmd = [sys.executable, '-I', os.path.join(HERE, 'json2lean.py'), path, lean_file]
    if models:
        cmd.append('--models')
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode == 3:
        return {'verdict': 'inexpressible', 'why': [r.stdout.strip().replace('INEXPRESSIBLE ', '', 1)], 'same_site': None}
    if r.returncode != 0:
        return {'verdict': 'error', 'why': [(r.stdout + r.stderr).strip()[-400:]], 'same_site': None}
    py_fp = r.stdout.split()[1:3]
    env = dict(os.environ, LEAN_PATH=LEAN_LIB)
    out_file = os.path.join(workdir, base + '.out')
    with open(out_file, 'wb') as out:
        r = subprocess.run(['lean', lean_file], stdout=out, stderr=subprocess.STDOUT, env=env, cwd=ROOT)
    verdict, fp, why, errors = None, None, [], []
    with open(out_file, encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.startswith('LEAN_OK '):
                verdict = 'accept' if line.split()[1] == 'true' else 'reject'
            elif line.startswith('LEAN_FP '):
                fp = line.split()[1:3]
            elif line.startswith('WHY '):
                tag = 'site parts: ' if line.startswith('WHY siteparts') else ''
                w = tag + line.strip().split(': ', 1)[1]
                if w not in why:
                    why.append(w)
            elif 'error' in line and len(errors) < 3:
                errors.append(line.strip()[:300])
    if verdict is None or r.returncode != 0 or errors:
        return {'verdict': 'error', 'why': errors or ['lean exited %d with no verdict' % r.returncode], 'same_site': None,
                'out': out_file}
    return {'verdict': verdict, 'why': why, 'same_site': fp == py_fp, 'out': out_file, 'lean': lean_file}


def classify(py, lean):
    lv = lean['verdict']
    if lv == 'error' or py == 'error':
        return 'ERROR'
    if lv == 'inexpressible':
        return 'no Lean term; Python rejects' if py == 'reject' else 'NO LEAN TERM; PYTHON ACCEPTS'
    if py == lv:
        return 'agree: ' + py
    if py == 'accept':
        return 'PYTHON ACCEPTS, LEAN REJECTS'
    return 'Python rejects, Lean accepts'


def evaluate(path, workdir, models=False):
    py, rules, text = python_verdict(path)
    lean = lean_verdict(path, workdir, models)
    return {'file': path, 'python': py, 'python_rules': rules, 'python_output': text.strip().splitlines()[:6],
            'lean': lean['verdict'], 'lean_why': lean['why'], 'same_site': lean['same_site'],
            'class': classify(py, lean), 'lean_out': lean.get('out')}


def main(argv):
    args, out_json, keep = [], None, None
    it = iter(argv[1:])
    for a in it:
        if a == '--json':
            out_json = next(it)
        elif a == '--keep':
            keep = next(it)
        else:
            args.append(a)
    if not args:
        print(__doc__)
        return 2
    tmp = None
    if keep:
        os.makedirs(keep, exist_ok=True)
        workdir = keep
    else:
        tmp = tempfile.TemporaryDirectory()
        workdir = tmp.name
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as ex:
        results = list(ex.map(lambda p: evaluate(p, workdir), args))
    for r in results:
        print('file:    %s' % r['file'])
        print('PYTHON:  %s%s' % (r['python'].upper(), (' (' + ', '.join(r['python_rules']) + ')') if r['python_rules'] else ''))
        print('LEAN:    %s%s' % (r['lean'].upper(), (' (' + '; '.join(r['lean_why']) + ')') if r['lean_why'] else ''))
        if r['same_site'] is not None:
            print('SAME SITE IN BOTH (fingerprint): %s' % ('yes' if r['same_site'] else 'NO - converter or Lean changed the site'))
        print('RESULT:  %s' % r['class'])
        if r['python'] == 'reject':
            for line in r['python_output'][:3]:
                print('         python> ' + line)
        print()
    if out_json:
        with open(out_json, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=1)
    if tmp:
        tmp.cleanup()
    bad = [r for r in results if r['class'] in ('ERROR', 'PYTHON ACCEPTS, LEAN REJECTS', 'NO LEAN TERM; PYTHON ACCEPTS') or r['same_site'] is False]
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
