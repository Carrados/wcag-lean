## sites/carrados.json (51 pages, Lean ok = True)

| Total | Count |
|---|---|
| interactive elements in the manifest | 1257 |
| interactive nodes in the Lean model | 1251 |
| interactive elements the same in both (role, name, position) | 1207 |
| tab stops in the manifest | 1257 |
| tab stops in the Lean keyboard model | 1251 |
| ids in the manifest | 301 |
| images in the manifest | 63 |
| text characters (not white space) in the manifest | 270188 |
| text runs in the manifest | 4320 |

| Kind of difference | Count | Pages |
|---|---|---|
| current navigation item: a link in the Lean model, plain text in the compiled page | 44 | 44 |
| language: Lean en-GB, compiler en (characters) | 867 | 51 |
| language: Lean en-GB, compiler en (text runs) | 51 | 51 |
| site-name home link: in the compiled page, not in the Lean model | 50 | 50 |
| tab stop count differs on the page | 6 | 6 |
| text colour role: Lean link, compiler text (characters) | 427 | 44 |
| text colour role: Lean link, compiler text (text runs) | 44 | 44 |
| text colour role: Lean text, compiler link (characters) | 1350 | 50 |
| text colour role: Lean text, compiler link (text runs) | 50 | 50 |

- example, current navigation item: a link in the Lean model, plain text in the compiled page: `{"page": "/about/", "lean": ["link", "About"]}`
- example, language: Lean en-GB, compiler en (text runs): `{"page": "/", "run": "Skip to main content"}`
- example, site-name home link: in the compiled page, not in the Lean model: `{"page": "/404.html", "manifest": ["link", "Carrados Insight Without Sight"]}`
- example, tab stop count differs on the page: `{"page": "/404.html", "lean": 15, "manifest": 16}`
- example, text colour role: Lean link, compiler text (text runs): `{"page": "/about/", "run": "About"}`
- example, text colour role: Lean text, compiler link (text runs): `{"page": "/404.html", "run": "Carrados Insight Without Sight"}`

