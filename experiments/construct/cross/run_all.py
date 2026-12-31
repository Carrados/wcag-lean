#!/usr/bin/env python3
"""Runs both checkers on every site file of the experiment and on the probes.

    python3 -I run_all.py [--keep dir]

Writes results/verdicts.json and results/verdicts.md (the tables used in
CROSS-CHECK.md). Needs `lean` on PATH and the project built.
"""
import collections
import concurrent.futures
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verdict  # noqa: E402

CONSTRUCT = os.path.dirname(HERE)


def files():
    out = [('experiment', os.path.join(CONSTRUCT, 'sites', 'carrados.json'))]
    out += [('experiment', p) for p in sorted(glob.glob(os.path.join(CONSTRUCT, 'tests', 'valid', '*.json')))]
    out += [('experiment', p) for p in sorted(glob.glob(os.path.join(CONSTRUCT, 'tests', 'reject', '*.json')))
            if os.path.basename(p) != 'expected.json']
    out += [('probe', p) for p in sorted(glob.glob(os.path.join(HERE, 'probes', '*.json')))]
    return out


def main(argv):
    keep = argv[argv.index('--keep') + 1] if '--keep' in argv else os.path.join('/tmp', 'cross-work')
    os.makedirs(keep, exist_ok=True)
    todo = files()
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, os.cpu_count() or 2)) as ex:
        results = list(ex.map(lambda t: dict(verdict.evaluate(t[1], keep), group=t[0]), todo))
    for r in results:
        r['file'] = os.path.relpath(r['file'], CONSTRUCT)
        r.pop('lean_out', None)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    with open(os.path.join(HERE, 'results', 'verdicts.json'), 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=True, indent=1)
    lines = []
    for group, title in (('experiment', 'The experiment\'s own site files'), ('probe', 'The cross-checker\'s probes')):
        rs = [r for r in results if r['group'] == group]
        counts = collections.Counter(r['class'] for r in rs)
        lines.append('### %s (%d files)\n' % (title, len(rs)))
        lines.append('| Result | Files |\n|---|---|')
        for k, v in sorted(counts.items()):
            lines.append('| %s | %d |' % (k, v))
        fp_bad = [r['file'] for r in rs if r['same_site'] is False]
        lines.append('\nFingerprint mismatches (Lean held a different site from the JSON): %d %s\n' % (len(fp_bad), fp_bad or ''))
        lines.append('| File | Python | Lean | Result |\n|---|---|---|---|')
        for r in rs:
            py = r['python'] + ((' (' + ', '.join(r['python_rules']) + ')') if r['python_rules'] else '')
            why = '; '.join(r['lean_why'])
            if len(why) > 150:
                why = why[:150] + '...'
            ln = r['lean'] + ((' (' + why + ')') if why else '')
            lines.append('| `%s` | %s | %s | %s |' % (r['file'], py, ln.replace('|', '\\|'), r['class']))
        lines.append('')
    with open(os.path.join(HERE, 'results', 'verdicts.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    counts = collections.Counter((r['group'], r['class']) for r in results)
    for k, v in sorted(counts.items()):
        print('%-12s %-36s %d' % (k[0], k[1], v))
    print('fingerprint mismatches: %d' % sum(r['same_site'] is False for r in results))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
