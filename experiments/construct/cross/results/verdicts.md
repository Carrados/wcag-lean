### The experiment's own site files (90 files)

| Result | Files |
|---|---|
| Python rejects, Lean accepts | 19 |
| agree: accept | 3 |
| agree: reject | 45 |
| no Lean term; Python rejects | 23 |

Fingerprint mismatches (Lean held a different site from the JSON): 0 

| File | Python | Lean | Result |
|---|---|---|---|
| `sites/carrados.json` | accept | accept | agree: accept |
| `tests/valid/hostile.json` | accept | accept | agree: accept |
| `tests/valid/kitchen.json` | accept | accept | agree: accept |
| `tests/reject/01-unknown-key-on-site.json` | reject (SHAPE) | inexpressible (site: unknown key 'theme': the Lean type has no such field) | no Lean term; Python rejects |
| `tests/reject/02-unknown-key-on-page.json` | reject (SHAPE) | inexpressible (site.pages[0]: unknown key 'style': the Lean type has no such field) | no Lean term; Python rejects |
| `tests/reject/03-unknown-key-on-block.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1]: unknown key 'class': the Lean type has no such field) | no Lean term; Python rejects |
| `tests/reject/04-unknown-block.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[4]: unknown block with keys ['html']) | no Lean term; Python rejects |
| `tests/reject/05-unknown-inline.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].p[2]: unknown inline with keys ['html']) | no Lean term; Python rejects |
| `tests/reject/06-unknown-key-on-link.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].p[1]: unknown key 'onclick': the Lean type has no such field) | no Lean term; Python rejects |
| `tests/reject/07-unknown-key-on-image.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[2].image: unknown key 'style': the Lean type has no such field) | no Lean term; Python rejects |
| `tests/reject/08-unknown-key-on-field.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[3].form.fields[0]: unknown key 'placeholder': the Lean type has no such field) | no Lean term; Python rejects |
| `tests/reject/09-heading-level-1.json` | reject (SHAPE) | reject (heading level not 2-4) | agree: reject |
| `tests/reject/10-heading-level-true.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[0].h: expected a natural number, got True) | no Lean term; Python rejects |
| `tests/reject/11-form-method-put.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[3].form.method: method 'put' is not get or post) | no Lean term; Python rejects |
| `tests/reject/12-text-is-a-number.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].p[0]: an inline is a string or an object, got int) | no Lean term; Python rejects |
| `tests/reject/13-text-is-an-object-code.json` | reject (R1) | inexpressible (site.pages[0].blocks[1].p[2].code: expected a string, got dict) | no Lean term; Python rejects |
| `tests/reject/14-text-has-a-control-character.json` | reject (G1) | accept | Python rejects, Lean accepts |
| `tests/reject/15-blank-heading.json` | reject (R2) | reject (R2 blank heading or page title) | agree: reject |
| `tests/reject/16-blank-link.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `tests/reject/17-blank-link-nbsp.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `tests/reject/18-blank-link-zero-width.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `tests/reject/19-blank-link-hangul-filler.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `tests/reject/20-blank-link-only-decorative-image.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `tests/reject/21-blank-nav-item.json` | reject (R2) | reject (site parts: R2 blank link or nav name; R2 blank link or nav name) | agree: reject |
| `tests/reject/22-blank-field-label.json` | reject (R2) | reject (R2 blank field label) | agree: reject |
| `tests/reject/23-blank-radio-option.json` | reject (R2) | reject (R2 blank radio option) | agree: reject |
| `tests/reject/24-blank-submit.json` | reject (R2) | reject (R2 blank submit) | agree: reject |
| `tests/reject/25-blank-page-title.json` | reject (R2) | reject (R2 blank heading or page title) | agree: reject |
| `tests/reject/26-image-alt-and-decorative.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `tests/reject/27-image-neither-alt-nor-decorative.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `tests/reject/28-image-blank-alt.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `tests/reject/29-image-decorative-false.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `tests/reject/30-anchor-starts-with-x.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `tests/reject/31-anchor-is-x-main.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `tests/reject/32-anchor-uppercase.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `tests/reject/33-anchor-with-space-and-attribute.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `tests/reject/34-anchor-trailing-newline.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `tests/reject/35-anchor-duplicate.json` | reject (R4) | reject (R4 anchor used twice) | agree: reject |
| `tests/reject/36-anchor-duplicate-in-footer.json` | reject (R4) | reject (R4 anchor used twice) | agree: reject |
| `tests/reject/37-href-to-compiler-id.json` | reject (R4) | reject (R5 href) | agree: reject |
| `tests/reject/38-href-to-compiler-id-on-site-path.json` | reject (R4) | accept | Python rejects, Lean accepts |
| `tests/reject/39-href-javascript.json` | reject (R5) | reject (R5 href) | agree: reject |
| `tests/reject/40-href-javascript-mixed-case.json` | reject (R5) | reject (R5 href) | agree: reject |
| `tests/reject/41-href-data.json` | reject (R5) | reject (R5 href) | agree: reject |
| `tests/reject/42-href-relative.json` | reject (R5) | reject (R5 href) | agree: reject |
| `tests/reject/43-href-protocol-relative.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `tests/reject/44-href-backslash.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `tests/reject/45-href-with-tab.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `tests/reject/46-href-leading-space-javascript.json` | reject (R5) | reject (R5 href) | agree: reject |
| `tests/reject/47-href-missing-anchor.json` | reject (R5) | reject (R5 href) | agree: reject |
| `tests/reject/48-href-empty.json` | reject (R5) | reject (R5 href) | agree: reject |
| `tests/reject/49-href-https-no-host.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `tests/reject/50-nav-href-javascript.json` | reject (R5) | reject (R5 href) | agree: reject |
| `tests/reject/51-form-action-javascript.json` | reject (R5) | reject (R5 href) | agree: reject |
| `tests/reject/52-lang-bad-site.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `tests/reject/53-lang-missing-site.json` | reject (SHAPE) | inexpressible (site: missing key 'lang': the Lean field is not optional) | no Lean term; Python rejects |
| `tests/reject/54-lang-bad-inline.json` | reject (R6) | reject (R6 lang on a text run) | agree: reject |
| `tests/reject/55-lang-bad-page.json` | reject (R6) | reject (R6 page lang) | agree: reject |
| `tests/reject/56-field-kind-select.json` | reject (R8) | inexpressible (site.pages[0].blocks[3].form.fields[0].kind: field kind 'select' is not one the Lean type has) | no Lean term; Python rejects |
| `tests/reject/57-field-kind-password.json` | reject (R8) | inexpressible (site.pages[0].blocks[3].form.fields[0].kind: field kind 'password' is not one the Lean type has) | no Lean term; Python rejects |
| `tests/reject/58-field-kind-hidden.json` | reject (R8) | inexpressible (site.pages[0].blocks[3].form.fields[0].kind: field kind 'hidden' is not one the Lean type has) | no Lean term; Python rejects |
| `tests/reject/59-field-name-bad.json` | reject (R9) | reject (R9 field name) | agree: reject |
| `tests/reject/60-field-name-starts-with-digit.json` | reject (R9) | reject (R9 field name) | agree: reject |
| `tests/reject/61-depth-seven.json` | reject (R10) | reject (R10 depth (blocks)) | agree: reject |
| `tests/reject/62-path-no-leading-slash.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `tests/reject/63-path-dot-dot.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `tests/reject/64-path-uppercase.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `tests/reject/65-image-src-dot-dot.json` | reject (R11) | reject (R11 image src) | agree: reject |
| `tests/reject/66-image-src-with-quote.json` | reject (R11) | reject (R11 image src) | agree: reject |
| `tests/reject/67-path-duplicate.json` | reject (G2) | accept | Python rejects, Lean accepts |
| `tests/reject/68-image-src-not-an-image.json` | reject (G4) | accept | Python rejects, Lean accepts |
| `tests/reject/69-image-src-is-the-stylesheet.json` | reject (G4) | accept | Python rejects, Lean accepts |
| `tests/reject/70-link-inside-link.json` | reject (G5) | reject (gap1 link inside a link) | agree: reject |
| `tests/reject/71-radio-without-options.json` | reject (G7) | accept | Python rejects, Lean accepts |
| `tests/reject/72-field-name-twice.json` | reject (G8) | accept | Python rejects, Lean accepts |
| `tests/reject/73-image-width-zero.json` | reject (G9) | accept | Python rejects, Lean accepts |
| `tests/reject/74-image-width-a-string.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[2].image.width: expected a natural number, got '100%') | no Lean term; Python rejects |
| `tests/reject/75-blank-site-name.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `tests/reject/76-link-text-with-edge-space.json` | reject (G11) | accept | Python rejects, Lean accepts |
| `tests/reject/77-label-with-line-break.json` | reject (G11) | accept | Python rejects, Lean accepts |
| `tests/reject/78-emoji-in-text.json` | reject (G12) | accept | Python rejects, Lean accepts |
| `tests/reject/79-emoji-variation-selector.json` | reject (G12) | accept | Python rejects, Lean accepts |
| `tests/reject/80-emoji-bmp-in-link.json` | reject (G12) | accept | Python rejects, Lean accepts |
| `tests/reject/81-inline-too-deep.json` | reject (G6) | accept | Python rejects, Lean accepts |
| `tests/reject/raw-duplicate-key.json` | reject (SHAPE) | inexpressible (file: duplicate key 'lang' in an object) | no Lean term; Python rejects |
| `tests/reject/raw-float-width.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[2].image.width: expected a natural number, got 120.5) | no Lean term; Python rejects |
| `tests/reject/raw-lone-surrogate.json` | reject (G1) | inexpressible (site.pages[0].blocks[1].p[0]: string holds a lone surrogate U+D800; Lean strings cannot) | no Lean term; Python rejects |
| `tests/reject/raw-nan.json` | reject (SHAPE) | inexpressible (file: NaN is not a JSON value the types hold) | no Lean term; Python rejects |
| `tests/reject/raw-not-json.json` | reject (SHAPE) | inexpressible (file: not JSON: Expecting value: line 1 column 1 (char 0)) | no Lean term; Python rejects |
| `tests/reject/raw-top-level-list.json` | reject (SHAPE) | inexpressible (site: expected an object, got list) | no Lean term; Python rejects |

### The cross-checker's probes (299 files)

| Result | Files |
|---|---|
| NO LEAN TERM; PYTHON ACCEPTS | 3 |
| PYTHON ACCEPTS, LEAN REJECTS | 13 |
| Python rejects, Lean accepts | 59 |
| agree: accept | 68 |
| agree: reject | 132 |
| no Lean term; Python rejects | 24 |

Fingerprint mismatches (Lean held a different site from the JSON): 0 

| File | Python | Lean | Result |
|---|---|---|---|
| `cross/probes/a01-unused-site-footer-fine.json` | accept | accept | agree: accept |
| `cross/probes/a02-unused-site-footer-blank-heading.json` | accept | reject (site parts: R2 blank heading or page title) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a03-unused-site-footer-heading-level-5.json` | accept | reject (site parts: heading level not 2-4) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a04-unused-site-footer-image-neither.json` | accept | reject (site parts: R3 image alt/decorative) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a05-unused-site-footer-image-both.json` | accept | reject (site parts: R3 image alt/decorative) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a06-unused-site-footer-link-in-link.json` | accept | reject (site parts: gap1 link inside a link) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a07-unused-site-footer-blank-link.json` | accept | reject (site parts: R2 blank link or nav name) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a08-unused-site-footer-bad-lang.json` | accept | reject (site parts: R6 lang on a text run) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a09-unused-site-footer-depth-7.json` | accept | reject (site parts: R10 depth (site footer)) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a10-unused-site-footer-bad-field-name.json` | accept | reject (site parts: R9 field name) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a11-unused-site-footer-blank-submit.json` | accept | reject (site parts: R2 blank submit) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a12-unused-site-footer-anchor-x.json` | accept | reject (site parts: R4 anchor shape) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a13-unused-site-footer-image-src-bad.json` | accept | reject (site parts: R11 image src) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a14-unused-site-footer-not-blocks.json` | accept | inexpressible (site.footer[0]: a block is an object, got int) | NO LEAN TERM; PYTHON ACCEPTS |
| `cross/probes/a15-unused-site-footer-unknown-block.json` | accept | inexpressible (site.footer[0]: unknown block with keys ['script']) | NO LEAN TERM; PYTHON ACCEPTS |
| `cross/probes/a16-unused-site-footer-href-javascript.json` | accept | accept | agree: accept |
| `cross/probes/a17-unused-site-footer-lone-surrogate.json` | accept | inexpressible (site.footer[0].p[0]: string holds a lone surrogate U+D800; Lean strings cannot) | NO LEAN TERM; PYTHON ACCEPTS |
| `cross/probes/a18-unused-site-footer-blank-radio-option.json` | accept | reject (site parts: R2 blank radio option) | PYTHON ACCEPTS, LEAN REJECTS |
| `cross/probes/a19-unused-site-footer-emoji.json` | accept | accept | agree: accept |
| `cross/probes/a20-unused-site-footer-anchor-clash-with-page.json` | accept | accept | agree: accept |
| `cross/probes/a21-unused-site-footer-two-pages-one-uses-it-blank-heading.json` | reject (R2) | reject (site parts: R2 blank heading or page title; R2 blank heading or page title) | agree: reject |
| `cross/probes/b01-no-pages-fine.json` | accept | accept | agree: accept |
| `cross/probes/b02-no-pages-footer-blank-heading.json` | reject (R2) | reject (site parts: R2 blank heading or page title) | agree: reject |
| `cross/probes/b03-no-pages-nav-href-javascript.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/b04-no-pages-nav-href-missing-anchor.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/b05-no-pages-mark-no-alt.json` | reject (R3) | reject (site parts: R3 image alt/decorative) | agree: reject |
| `cross/probes/b06-no-pages-blank-site-name.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/b07-no-pages-footer-href-javascript.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/b08-no-pages-blank-nav-text.json` | reject (R2) | reject (site parts: R2 blank link or nav name) | agree: reject |
| `cross/probes/b09-no-pages-bad-site-lang.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/b10-no-pages-empty-everything.json` | accept | accept | agree: accept |
| `cross/probes/c-link-name-only-bom.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-braille-blank.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-cgj-034f.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-combining-acute-alone.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c-link-name-only-control-0001.json` | reject (G1, R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c-link-name-only-halfwidth-filler.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-hangul-filler.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-ideographic-space.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-interlinear-anchor-fff9.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c-link-name-only-khmer-inherent-17b5.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-language-tag-e0001.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c-link-name-only-line-separator.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-mongolian-vowel-separator.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-musical-null-notehead-1d159.json` | accept | accept | agree: accept |
| `cross/probes/c-link-name-only-nbsp.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-nel-0085.json` | reject (G1, R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-object-replacement-fffc.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c-link-name-only-private-use.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c-link-name-only-shorthand-format-1bca0.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c-link-name-only-soft-hyphen.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-tab.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-unassigned-0378.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c-link-name-only-variation-selector-fe00.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c-link-name-only-zero-width-joiner.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c-link-name-only-zwsp.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c40-heading-only-nbsp.json` | reject (R2) | reject (R2 blank heading or page title) | agree: reject |
| `cross/probes/c41-heading-only-combining-mark.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c42-heading-ink-only-in-link-image-alt.json` | accept | accept | agree: accept |
| `cross/probes/c43-link-only-decorative-image.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c44-link-only-br.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/c45-link-text-plus-decorative-image.json` | accept | accept | agree: accept |
| `cross/probes/c46-title-only-hangul-filler-3164.json` | reject (R2) | reject (R2 blank heading or page title) | agree: reject |
| `cross/probes/c47-title-leading-spaces.json` | accept | accept | agree: accept |
| `cross/probes/c48-title-only-private-use.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c49-nav-text-only-zwsp.json` | reject (R2) | reject (site parts: R2 blank link or nav name; R2 blank link or nav name) | agree: reject |
| `cross/probes/c50-nav-text-only-combining-mark.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c51-alt-only-zwsp.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `cross/probes/c52-alt-only-combining-mark.json` | reject (R3) | accept | Python rejects, Lean accepts |
| `cross/probes/c53-alt-empty.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `cross/probes/c54-alt-trailing-space.json` | reject (G11) | accept | Python rejects, Lean accepts |
| `cross/probes/c55-submit-only-nbsp.json` | reject (R2) | reject (R2 blank submit) | agree: reject |
| `cross/probes/c56-field-label-only-private-use.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c57-site-name-blank.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c58-site-name-only-zwsp.json` | reject (R2) | accept | Python rejects, Lean accepts |
| `cross/probes/c59-heading-space-then-letter-in-em.json` | accept | accept | agree: accept |
| `cross/probes/c60-link-name-inner-double-space.json` | reject (G11) | accept | Python rejects, Lean accepts |
| `cross/probes/c61-link-name-only-in-span-and-code.json` | accept | accept | agree: accept |
| `cross/probes/d-anchor-arabic-digit.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-dotless-i.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-e-acute.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-empty.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-fullwidth-a.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-inner-space.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-long.json` | accept | accept | agree: accept |
| `cross/probes/d-anchor-nul-inside.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-starts-with-dash.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-starts-with-digit.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-trailing-dash.json` | accept | accept | agree: accept |
| `cross/probes/d-anchor-trailing-newline.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-underscore.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-uppercase.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-x-alone.json` | accept | accept | agree: accept |
| `cross/probes/d-anchor-x-dash.json` | reject (R4) | reject (R4 anchor shape) | agree: reject |
| `cross/probes/d-anchor-xx-dash-a.json` | accept | accept | agree: accept |
| `cross/probes/d30-anchor-twice-on-page.json` | reject (R4) | reject (R4 anchor used twice) | agree: reject |
| `cross/probes/d31-anchor-in-page-and-used-site-footer.json` | reject (R4) | reject (R4 anchor used twice) | agree: reject |
| `cross/probes/d32-href-to-anchor-in-footer.json` | accept | accept | agree: accept |
| `cross/probes/d33-nav-href-anchor-on-one-page-only.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/d34-nav-href-anchor-on-every-page.json` | accept | accept | agree: accept |
| `cross/probes/d35-href-hash-alone.json` | reject (R4) | reject (R5 href) | agree: reject |
| `cross/probes/d36-href-to-anchor-inside-list-quote-card.json` | accept | accept | agree: accept |
| `cross/probes/d37-href-to-x-main.json` | reject (R4) | reject (R5 href) | agree: reject |
| `cross/probes/d38-href-anchor-uppercase-of-existing.json` | reject (R4) | reject (R5 href) | agree: reject |
| `cross/probes/d39-site-footer-href-anchor-missing-on-page.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/d40-form-action-anchor.json` | accept | accept | agree: accept |
| `cross/probes/e-site-lang-digits-first.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-dotless-i.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-double-dash.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-e-acute.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-e.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-empty.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-en-8chars.json` | accept | accept | agree: accept |
| `cross/probes/e-site-lang-en-9chars.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-en-a.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-en-dash.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-en-digits.json` | accept | accept | agree: accept |
| `cross/probes/e-site-lang-en.json` | accept | accept | agree: accept |
| `cross/probes/e-site-lang-eng.json` | accept | accept | agree: accept |
| `cross/probes/e-site-lang-engl.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-fullwidth.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-i-klingon.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-kelvin-sign.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-leading-space.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-private-x.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-trailing-newline.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-underscore.json` | reject (R6) | reject (R6 site lang) | agree: reject |
| `cross/probes/e-site-lang-upper.json` | accept | accept | agree: accept |
| `cross/probes/e-site-lang-zh-hant-tw.json` | accept | accept | agree: accept |
| `cross/probes/e40-page-lang-bad.json` | reject (R6) | reject (R6 page lang) | agree: reject |
| `cross/probes/e41-page-lang-good.json` | accept | accept | agree: accept |
| `cross/probes/e42-span-lang-bad.json` | reject (R6) | reject (R6 lang on a text run) | agree: reject |
| `cross/probes/e43-span-lang-bad-inside-link-in-heading.json` | reject (R6) | reject (R6 lang on a text run) | agree: reject |
| `cross/probes/e44-span-lang-bad-in-table-cell.json` | reject (R6) | reject (R6 lang on a text run) | agree: reject |
| `cross/probes/f-href-data.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-empty.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-file.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-fullwidth-slash.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-http-at-host.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-https-fine.json` | accept | accept | agree: accept |
| `cross/probes/f-href-https-no-host.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-https-single-slash.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-https-upper.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-javascript.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-leading-space.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-mailto-empty.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-mailto-fine.json` | accept | accept | agree: accept |
| `cross/probes/f-href-path-backslash.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-path-dot-dot.json` | accept | accept | agree: accept |
| `cross/probes/f-href-path-nul.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-path-rtl-override.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-path-to-compiler-id.json` | reject (R4) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-path-unicode.json` | accept | accept | agree: accept |
| `cross/probes/f-href-path-with-query-and-fragment.json` | accept | accept | agree: accept |
| `cross/probes/f-href-protocol-relative.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-query-only.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-relative.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-space-in-path.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-tab-in-scheme.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-tel-empty.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-tel-fine.json` | accept | accept | agree: accept |
| `cross/probes/f-href-trailing-newline.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f-href-vbscript.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f-href-zwsp-then-slash.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f40-href-fragment-missing-on-other-page.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f41-form-action-javascript.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f42-form-action-protocol-relative.json` | reject (R5) | accept | Python rejects, Lean accepts |
| `cross/probes/f43-nav-href-relative.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/f44-link-image-href-javascript.json` | reject (R5) | reject (R5 href) | agree: reject |
| `cross/probes/g-page-path-dot-segment.json` | reject (G2) | accept | Python rejects, Lean accepts |
| `cross/probes/g-page-path-double-slash.json` | reject (G2) | accept | Python rejects, Lean accepts |
| `cross/probes/g-page-path-empty.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-fine-html.json` | accept | accept | agree: accept |
| `cross/probes/g-page-path-fullwidth-slash.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-just-dot.json` | reject (G2) | accept | Python rejects, Lean accepts |
| `cross/probes/g-page-path-no-slash.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-percent.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-space.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-styles-css.json` | reject (G2) | accept | Python rejects, Lean accepts |
| `cross/probes/g-page-path-three-dots.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-tilde.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-trailing-newline.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-two-dots-inside.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-unicode.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g-page-path-upper.json` | reject (R11) | reject (R11 page path) | agree: reject |
| `cross/probes/g30-two-pages-same-path.json` | reject (G2) | accept | Python rejects, Lean accepts |
| `cross/probes/g31-two-pages-a-and-a-slash.json` | reject (G2) | accept | Python rejects, Lean accepts |
| `cross/probes/g32-image-src-not-an-image-type.json` | reject (G4) | accept | Python rejects, Lean accepts |
| `cross/probes/g33-image-src-upper.json` | reject (R11) | reject (R11 image src) | agree: reject |
| `cross/probes/g34-image-src-manifest-json.json` | reject (G4) | accept | Python rejects, Lean accepts |
| `cross/probes/g35-image-src-double-slash.json` | reject (G2) | accept | Python rejects, Lean accepts |
| `cross/probes/g36-image-src-is-a-page.json` | reject (G4) | accept | Python rejects, Lean accepts |
| `cross/probes/h01-image-decorative-false-with-alt.json` | reject (R3) | accept | Python rejects, Lean accepts |
| `cross/probes/h02-image-decorative-false-no-alt.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `cross/probes/h03-image-width-zero.json` | reject (G9) | accept | Python rejects, Lean accepts |
| `cross/probes/h04-image-width-huge.json` | reject (G9) | accept | Python rejects, Lean accepts |
| `cross/probes/h05-image-width-negative.json` | reject (G9) | inexpressible (site.pages[0].blocks[1].image.width: expected a natural number, got -1) | no Lean term; Python rejects |
| `cross/probes/h06-mark-with-alt.json` | accept | accept | agree: accept |
| `cross/probes/h07-mark-alt-blank.json` | reject (R3) | reject (site parts: R3 image alt/decorative; R3 image alt/decorative) | agree: reject |
| `cross/probes/h08-mark-both.json` | reject (R3) | reject (site parts: R3 image alt/decorative; R3 image alt/decorative) | agree: reject |
| `cross/probes/h09-alt-emoji.json` | accept | accept | agree: accept |
| `cross/probes/h10-figure-blank-caption.json` | accept | accept | agree: accept |
| `cross/probes/h11-figure-image-neither.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `cross/probes/h12-link-image-alt-blank-but-text.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `cross/probes/h13-link-image-both.json` | reject (R3) | reject (R3 image alt/decorative) | agree: reject |
| `cross/probes/h14-mark-null.json` | reject (SHAPE) | inexpressible (site.mark: expected an object, got NoneType) | no Lean term; Python rejects |
| `cross/probes/h15-image-width-float.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].image.width: expected a natural number, got 10.0) | no Lean term; Python rejects |
| `cross/probes/h16-image-width-true.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].image.width: expected a natural number, got True) | no Lean term; Python rejects |
| `cross/probes/h17-image-alt-number.json` | reject (R1) | inexpressible (site.pages[0].blocks[1].image.alt: expected a string, got int) | no Lean term; Python rejects |
| `cross/probes/h18-image-decorative-string.json` | reject (R3) | inexpressible (site.pages[0].blocks[1].image.decorative: expected true or false, got 'true') | no Lean term; Python rejects |
| `cross/probes/i01-link-directly-in-link.json` | reject (G5) | reject (gap1 link inside a link) | agree: reject |
| `cross/probes/i02-link-in-em-in-link.json` | reject (G5) | reject (gap1 link inside a link) | agree: reject |
| `cross/probes/i03-link-in-strong-in-link-in-heading.json` | reject (G5) | reject (gap1 link inside a link) | agree: reject |
| `cross/probes/i04-link-in-link-in-table-head.json` | reject (G5) | reject (gap1 link inside a link) | agree: reject |
| `cross/probes/i05-link-in-link-in-figure-caption.json` | reject (G5) | reject (gap1 link inside a link) | agree: reject |
| `cross/probes/i06-two-links-side-by-side.json` | accept | accept | agree: accept |
| `cross/probes/j01-five-quotes-then-paragraph.json` | accept | accept | agree: accept |
| `cross/probes/j02-six-quotes-then-paragraph.json` | reject (R10) | reject (R10 depth (blocks)) | agree: reject |
| `cross/probes/j03-six-quotes-empty.json` | accept | accept | agree: accept |
| `cross/probes/j04-seven-quotes-empty.json` | reject (R10) | reject (R10 depth (blocks)) | agree: reject |
| `cross/probes/j05-six-lists-innermost-item-empty.json` | accept | accept | agree: accept |
| `cross/probes/j06-seven-lists-innermost-item-empty.json` | reject (R10) | reject (R10 depth (blocks)) | agree: reject |
| `cross/probes/j07-mixed-five-then-form.json` | accept | accept | agree: accept |
| `cross/probes/j08-mixed-six-then-rule.json` | reject (R10) | reject (R10 depth (blocks)) | agree: reject |
| `cross/probes/j09-page-footer-depth-7.json` | reject (R10) | reject (R10 depth (footer)) | agree: reject |
| `cross/probes/j10-used-site-footer-depth-7.json` | reject (R10) | reject (site parts: R10 depth (site footer); R10 depth (footer)) | agree: reject |
| `cross/probes/j11-six-lists-with-no-items.json` | accept | accept | agree: accept |
| `cross/probes/j12-seven-lists-innermost-has-no-items.json` | reject (R10) | reject (R10 depth (blocks)) | agree: reject |
| `cross/probes/j13-inline-nine-deep.json` | reject (G6) | accept | Python rejects, Lean accepts |
| `cross/probes/j14-inline-150-deep.json` | reject (G6) | accept | Python rejects, Lean accepts |
| `cross/probes/j15-wide-list-item-with-deep-and-shallow.json` | reject (R10) | reject (R10 depth (blocks)) | agree: reject |
| `cross/probes/k-field-name-dot.json` | reject (R9) | reject (R9 field name) | agree: reject |
| `cross/probes/k-field-name-e-acute.json` | reject (R9) | reject (R9 field name) | agree: reject |
| `cross/probes/k-field-name-empty.json` | reject (R9) | reject (R9 field name) | agree: reject |
| `cross/probes/k-field-name-space.json` | reject (R9) | reject (R9 field name) | agree: reject |
| `cross/probes/k-field-name-starts-underscore.json` | reject (R9) | reject (R9 field name) | agree: reject |
| `cross/probes/k-field-name-trailing-newline.json` | reject (R9) | reject (R9 field name) | agree: reject |
| `cross/probes/k-field-name-underscore-dash.json` | accept | accept | agree: accept |
| `cross/probes/k-field-name-upper.json` | reject (R9) | reject (R9 field name) | agree: reject |
| `cross/probes/k01-radio-no-options.json` | reject (G7) | accept | Python rejects, Lean accepts |
| `cross/probes/k02-radio-no-options-bad-name.json` | reject (G7, R9) | accept | Python rejects, Lean accepts |
| `cross/probes/k03-radio-blank-option.json` | reject (R2) | reject (R2 blank radio option) | agree: reject |
| `cross/probes/k04-radio-blank-label.json` | reject (R2) | reject (R2 blank radio legend) | agree: reject |
| `cross/probes/k05-two-radios-same-name.json` | reject (G8) | accept | Python rejects, Lean accepts |
| `cross/probes/k20-checkbox-required.json` | accept | accept | agree: accept |
| `cross/probes/k21-field-label-inner-tab.json` | reject (G11) | accept | Python rejects, Lean accepts |
| `cross/probes/k22-field-kind-select.json` | reject (R8) | inexpressible (site.pages[0].blocks[1].form.fields[0].kind: field kind 'select' is not one the Lean type has) | no Lean term; Python rejects |
| `cross/probes/k23-radio-with-required-key.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].form.fields[0]: unknown key 'required': the Lean type has no such field) | no Lean term; Python rejects |
| `cross/probes/k24-text-field-with-options-key.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].form.fields[0]: unknown key 'options': the Lean type has no such field) | no Lean term; Python rejects |
| `cross/probes/k25-form-method-upper.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].form.method: method 'POST' is not get or post) | no Lean term; Python rejects |
| `cross/probes/k26-required-not-bool.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].form.fields[0].required: expected true or false, got 1) | no Lean term; Python rejects |
| `cross/probes/k27-every-kind.json` | accept | accept | agree: accept |
| `cross/probes/k28-same-field-name-in-two-forms.json` | accept | accept | agree: accept |
| `cross/probes/l01-empty-list.json` | accept | accept | agree: accept |
| `cross/probes/l02-list-of-empty-items.json` | accept | accept | agree: accept |
| `cross/probes/l03-empty-paragraph.json` | accept | accept | agree: accept |
| `cross/probes/l04-empty-table.json` | accept | accept | agree: accept |
| `cross/probes/l05-table-ragged-rows-empty-cells.json` | accept | accept | agree: accept |
| `cross/probes/l06-empty-nav.json` | accept | accept | agree: accept |
| `cross/probes/l07-empty-site-footer.json` | accept | accept | agree: accept |
| `cross/probes/l08-empty-page-blocks.json` | accept | accept | agree: accept |
| `cross/probes/l09-heading-empty-content.json` | reject (R2) | reject (R2 blank heading or page title) | agree: reject |
| `cross/probes/l10-empty-quote-and-card.json` | accept | accept | agree: accept |
| `cross/probes/l11-empty-page-footer.json` | accept | accept | agree: accept |
| `cross/probes/l12-empty-code-and-text.json` | accept | accept | agree: accept |
| `cross/probes/l13-empty-link-list-but-image-alt.json` | accept | accept | agree: accept |
| `cross/probes/m01-page-footer-anchor-clashes-with-own-blocks.json` | reject (R4) | reject (R4 anchor used twice) | agree: reject |
| `cross/probes/m02-site-footer-link-to-anchor-present-on-its-only-user.json` | accept | accept | agree: accept |
| `cross/probes/m03-unused-site-footer-link-to-missing-anchor.json` | accept | accept | agree: accept |
| `cross/probes/m04-page-footer-null.json` | reject (SHAPE) | inexpressible (site.pages[0].footer: expected a list, got NoneType) | no Lean term; Python rejects |
| `cross/probes/m05-page-footer-heading-level-1.json` | reject (SHAPE) | reject (heading level not 2-4) | agree: reject |
| `cross/probes/m06-site-footer-form-and-image.json` | accept | accept | agree: accept |
| `cross/probes/m07-page-footer-blank-link.json` | reject (R2) | reject (R2 blank link or nav name) | agree: reject |
| `cross/probes/m08-page-lang-null.json` | reject (R6) | inexpressible (site.pages[0].lang: expected a string, got NoneType) | no Lean term; Python rejects |
| `cross/probes/m09-page-description-odd-characters.json` | accept | accept | agree: accept |
| `cross/probes/n01-emoji-in-paragraph.json` | reject (G12) | accept | Python rejects, Lean accepts |
| `cross/probes/n02-control-0001-in-paragraph.json` | reject (G1) | accept | Python rejects, Lean accepts |
| `cross/probes/n03-nul-in-paragraph.json` | reject (G1) | accept | Python rejects, Lean accepts |
| `cross/probes/n04-astral-letter-in-heading.json` | accept | accept | agree: accept |
| `cross/probes/n05-quotes-backslashes-newlines.json` | reject (G1) | accept | Python rejects, Lean accepts |
| `cross/probes/n06-noncharacter-fffe.json` | reject (G1) | accept | Python rejects, Lean accepts |
| `cross/probes/n07-heading-level-5.json` | reject (SHAPE) | reject (heading level not 2-4) | agree: reject |
| `cross/probes/n08-heading-level-1.json` | reject (SHAPE) | reject (heading level not 2-4) | agree: reject |
| `cross/probes/n09-heading-level-0.json` | reject (SHAPE) | reject (heading level not 2-4) | agree: reject |
| `cross/probes/n10-heading-level-true.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].h: expected a natural number, got True) | no Lean term; Python rejects |
| `cross/probes/n11-heading-level-string.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].h: expected a natural number, got '2') | no Lean term; Python rejects |
| `cross/probes/n12-rule-false.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1]: rule is False; Lean has only the rule itself) | no Lean term; Python rejects |
| `cross/probes/n13-br-false.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].p[0]: br is False; Lean has only the line break itself) | no Lean term; Python rejects |
| `cross/probes/n14-block-with-two-kinds.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1]: unknown key 'quote': the Lean type has no such field) | no Lean term; Python rejects |
| `cross/probes/n15-duplicate-key.json` | reject (SHAPE) | inexpressible (file: duplicate key 'name' in an object) | no Lean term; Python rejects |
| `cross/probes/n16-ordered-missing.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1]: missing key 'ordered': the Lean field is not optional) | no Lean term; Python rejects |
| `cross/probes/n17-ordered-number.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].ordered: expected true or false, got 1) | no Lean term; Python rejects |
| `cross/probes/n18-utf8-bom-at-start.json` | reject (SHAPE) | inexpressible (file: not JSON: Unexpected UTF-8 BOM (decode using utf-8-sig): line 1 column 1 (char 0)) | no Lean term; Python rejects |
| `cross/probes/n19-inline-number.json` | reject (SHAPE) | inexpressible (site.pages[0].blocks[1].p[0]: an inline is a string or an object, got int) | no Lean term; Python rejects |
| `cross/probes/n20-pages-object.json` | reject (SHAPE) | inexpressible (site.pages: expected a list, got dict) | no Lean term; Python rejects |
| `cross/probes/n21-long-text-with-every-ascii.json` | accept | accept | agree: accept |
| `cross/probes/n22-bmp-and-astral-mix.json` | accept | accept | agree: accept |
| `cross/probes/n23-text-ending-in-backslash.json` | accept | accept | agree: accept |
| `cross/probes/n24-string-gap-lookalike.json` | accept | accept | agree: accept |

