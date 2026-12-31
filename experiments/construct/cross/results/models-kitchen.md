## tests/valid/kitchen.json (4 pages, Lean ok = True)

| Total | Count |
|---|---|
| interactive elements in the manifest | 60 |
| interactive nodes in the Lean model | 60 |
| interactive elements the same in both (role, name, position) | 54 |
| tab stops in the manifest | 58 |
| tab stops in the Lean keyboard model | 58 |
| ids in the manifest | 17 |
| images in the manifest | 10 |
| text characters (not white space) in the manifest | 1357 |
| text runs in the manifest | 144 |

| Kind of difference | Count | Pages |
|---|---|---|
| background role: Lean surface, compiler page (characters) | 10 | 1 |
| background role: Lean surface, compiler page (text runs) | 1 | 1 |
| compiler id spelled differently (x-iii... in Lean, x-f<n> in the compiler) | 11 | 1 |
| current navigation item: a link in the Lean model, plain text in the compiled page | 3 | 3 |
| language: Lean en-GB, compiler en (characters) | 51 | 3 |
| language: Lean en-GB, compiler en (text runs) | 3 | 3 |
| language: Lean fr, compiler en (characters) | 17 | 1 |
| language: Lean fr, compiler en (text runs) | 1 | 1 |
| language: Lean fr, compiler en-GB (characters) | 34 | 1 |
| language: Lean fr, compiler en-GB (text runs) | 4 | 1 |
| name differs only in the order or spacing of its parts (image in a link, or a line break) | 3 | 1 |
| site-name home link: in the compiled page, not in the Lean model | 3 | 3 |
| tab stop count differs on the page | 2 | 2 |
| text colour role: Lean link, compiler text (characters) | 22 | 3 |
| text colour role: Lean link, compiler text (text runs) | 3 | 3 |
| text colour role: Lean text, compiler link (characters) | 54 | 3 |
| text colour role: Lean text, compiler link (text runs) | 3 | 3 |

- example, background role: Lean surface, compiler page (text runs): `{"page": "/", "run": "in card cell"}`
- example, compiler id spelled differently (x-iii... in Lean, x-f<n> in the compiler): `{"lean": "x-iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii", "manifest": "x-f1"}`
- example, current navigation item: a link in the Lean model, plain text in the compiled page: `{"page": "/", "lean": ["link", "Home"]}`
- example, language: Lean en-GB, compiler en (text runs): `{"page": "/", "run": "Skip to main content"}`
- example, language: Lean fr, compiler en (text runs): `{"page": "/second/", "run": "Skip to main content"}`
- example, language: Lean fr, compiler en-GB (text runs): `{"page": "/second/", "run": "Kitchen <Sink> & \"Co\""}`
- example, name differs only in the order or spacing of its parts (image in a link, or a line break): `{"page": "/", "lean": "linebreak", "manifest": "line break"}`
- example, site-name home link: in the compiled page, not in the Lean model: `{"page": "/second/", "manifest": ["link", "Kitchen <Sink> & \"Co\""]}`
- example, tab stop count differs on the page: `{"page": "/", "lean": 43, "manifest": 42}`
- example, text colour role: Lean link, compiler text (text runs): `{"page": "/", "run": "Home"}`
- example, text colour role: Lean text, compiler link (text runs): `{"page": "/second/", "run": "Kitchen <Sink> & \"Co\""}`

