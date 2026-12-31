#!/usr/bin/env python3
"""Compares Built.lean's small string tests with check.py's, function by function.

    LEAN_PATH=<root>/.lake/build/lib/lean lean funcs.lean > funcs.out
    python3 -I funcs_check.py funcs.out

For anchors, field names, paths and language tags: every string of up to 4
characters over an 11-letter alphabet (and tags up to 10 characters over
a, 1, -) must get the same answer from both. For blankness: every Unicode
character that check.py counts as visible must be visible to Lean too
(otherwise a name Python accepts could be blank to Lean).
"""
import itertools
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import check  # noqa: E402  (read only; the frozen checker's own functions)


def up_to(alpha, n):
    for k in range(n + 1):
        for t in itertools.product(alpha, repeat=k):
            yield ''.join(t)


def main(argv):
    got = {}
    with open(argv[1], encoding='utf-8') as f:
        for line in f:
            k, _, v = line.rstrip('\n').partition(' ')
            got[k] = v
    small = ['a', 'x', '1', '-', '_', '.', '/', 'A', '\n', '\u00e9', ' ']
    tests = [
        ('ANCHOR', small, 4, lambda s: bool(check.ANCHOR_RE.fullmatch(s)) and not s.startswith('x-')),
        ('FIELD', small, 4, lambda s: bool(check.NAME_RE.fullmatch(s))),
        ('PATH', small, 4, lambda s: bool(check.PATH_RE.fullmatch(s)) and '..' not in s),
        ('LANGA', ['a', '1', '-'], 10, lambda s: bool(check.LANG_RE.fullmatch(s))),
        ('LANGB', ['a', 'Z', '9', '-', '_', '\n', '\u00e9'], 5, lambda s: bool(check.LANG_RE.fullmatch(s))),
    ]
    bad = 0
    for key, alpha, n, f in tests:
        strs = list(up_to(alpha, n))
        lean = got[key]
        assert len(lean) == len(strs), (key, len(lean), len(strs))
        diff = [(s, lean[i]) for i, s in enumerate(strs) if (lean[i] == '1') != f(s)]
        py_only = [s for s, b in diff if b == '0']
        print('%-7s %7d strings, %d accepted by both, %d differences (%d accepted by Python only)' % (
            key, len(strs), sum(1 for i, s in enumerate(strs) if lean[i] == '1' and f(s)), len(diff), len(py_only)))
        for s, b in diff[:10]:
            print('   %r: lean=%s' % (s, b))
        bad += len(diff)
    inv = set(int(x) for x in re.findall(r'\d+', got['INVISIBLE']))
    py_visible = [c for c in range(0x110000) if not 0xD800 <= c <= 0xDFFF and check.is_visible_char(chr(c))]
    clash = [c for c in py_visible if c in inv]
    lean_only = 0x110000 - 0x800 - len(inv) - len(py_visible)
    print('BLANK   %d characters blank to Lean; %d visible to Python; %d visible to Python but blank to Lean; '
          '%d visible to Lean but blank to Python' % (len(inv), len(py_visible), len(clash), lean_only))
    lower = set(int(x) for x in re.findall(r'\d+', got['LOWER']))
    alnum = set(int(x) for x in re.findall(r'\d+', got['ALNUM']))
    ok_lower = lower == set(range(ord('a'), ord('z') + 1))
    ok_alnum = alnum == set(map(ord, 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'))
    print('CLASSES Lean isLower is exactly a-z: %s; Lean isAlphanum is exactly A-Za-z0-9: %s' % (ok_lower, ok_alnum))
    return 1 if bad or clash or not ok_lower or not ok_alnum else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
