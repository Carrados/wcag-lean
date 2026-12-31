## tests/valid/hostile.json (2 pages, Lean ok = True)

| Total | Count |
|---|---|
| interactive elements in the manifest | 66 |
| interactive nodes in the Lean model | 65 |
| interactive elements the same in both (role, name, position) | 45 |
| tab stops in the manifest | 63 |
| tab stops in the Lean keyboard model | 62 |
| ids in the manifest | 32 |
| images in the manifest | 23 |
| text characters (not white space) in the manifest | 8307 |
| text runs in the manifest | 275 |

| Kind of difference | Count | Pages |
|---|---|---|
| compiler id spelled differently (x-iii... in Lean, x-f<n> in the compiler) | 10 | 1 |
| language: Lean fr, compiler en (characters) | 207 | 1 |
| language: Lean fr, compiler en (text runs) | 8 | 1 |
| name differs only in the order or spacing of its parts (image in a link, or a line break) | 20 | 1 |
| site-name home link: in the compiled page, not in the Lean model | 1 | 1 |
| tab stop count differs on the page | 1 | 1 |
| text colour role: Lean text, compiler link (characters) | 29 | 1 |
| text colour role: Lean text, compiler link (text runs) | 1 | 1 |

- example, compiler id spelled differently (x-iii... in Lean, x-f<n> in the compiler): `{"lean": "x-iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii`
- example, language: Lean fr, compiler en (text runs): `{"page": "/other/", "run": "Skip to main content"}`
- example, name differs only in the order or spacing of its parts (image in a link, or a line break): `{"page": "/", "lean": "</p><script>alert(1)</script></p><script>alert(1)</script>", "manifest": "</p><script>alert(1)</script> </p><script>alert(1)</script>"}`
- example, site-name home link: in the compiled page, not in the Lean model: `{"page": "/other/", "manifest": ["link", "<img src=x onerror=alert(1)> </p><script>alert(1)</script>"]}`
- example, tab stop count differs on the page: `{"page": "/other/", "lean": 7, "manifest": 8}`
- example, text colour role: Lean text, compiler link (text runs): `{"page": "/other/", "run": "</p><script>alert(1)</script>"}`

