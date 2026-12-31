# Unremarkable (the held-out site): results of the rebuild

Written by the rebuilder, a fresh agent that saw the language, checker, compiler, stylesheet, harness and comparer only after they were frozen, and changed none of them. Produced by `convert_unremarkable.py`, then the frozen `check.py`, `compile.py`, `compare.py` and `harness.py`. Chrome 158.0.8127.107, headless. Figures are read from `unremarkable-compare.json` and `unremarkable-harness.json`. The site file is `sites/unremarkable.json`; it is written by the converter and was not edited by hand.

Fingerprints of the seven frozen files (`sha256sum -c FROZEN.sha256`): all OK before the work started and all OK after it ended.

The checker accepted the converted site on the first run: 17 pages.

## E, expressiveness: not met

- Pages fully preserved: **0 of 17** (0%). The threshold for the held-out site is 90%. **E fails.**
- Worst word loss on any page: **26.126%**, on `fix/index.html` (58 of 222 words). The threshold is that no page loses more than 5%. **This fails too.** It is the only page above 5%; the next worst is 2.21% (`start/index.html`).
- Words in the 17 originals, as the comparer counts them: 8141. Words it counts as lost: 77.
- Pages differing, by category: text 17, headings 1, links 2, images 0, landmarks 1, tables 0 (the site has no tables), forms 2.

### What differs, where, and why

| Category | Pages | Cause |
|---|---|---|
| text | 16 (every page but the home page) | The original header writes the site's name twice in one link: once clipped to nothing on screen and read by assistive technology, once visible and `aria-hidden`. A sighted reader sees one word, a screen reader says one word, and the comparer counts two ("Unremarkable Unremarkable"). The language cannot hide anything (rule 7), so the rebuild has the name once. On 12 pages this one word is the only difference of any kind: `404.html`, `accessibility`, `as-if`, `fix/owner`, `fix/r`, `fix/sent`, `how-it-works`, `prices`, `privacy`, `questions`, `what-is-accessibility`, `worked-example`. |
| text | `index.html` | Two causes. The same doubled name, here in the `h1`. And the original home page has no site name in its header (it was taken out on purpose on 7 November 2026, so the name is not said twice before the heading); the compiler always writes one, so the rebuild has an extra "Unremarkable" there. |
| text | `about/index.html` | The original keeps a 41-line transcript inside a closed `details` disclosure. The comparer does not count closed content as visible. The language has no disclosure, so the rebuild shows it, always open: 401 more words in the rebuild, none lost. |
| text | `fix/index.html` | A form in the language holds only fields. So the question over the nine checkboxes (11 words) and the paragraph that stood just above the Send button (43 words) were moved to just before the form. The comparer counts words that moved as lost. The hidden spam-trap field's label, "Leave this empty" (3 words), is dropped with the field. With the doubled name, that is the 58. Of those 58, 54 are still on the page, in a different place, and 4 are gone. |
| text | `start/index.html` | The spam-trap label, "Leave this empty", dropped with its field, and the doubled name. |
| headings | `index.html` | `h1` "Unremarkable Unremarkable" (the same doubling) against `h1` "Unremarkable". |
| links | `index.html` | The skip link. Its target is the same place, but the comparer compares the 60 characters that follow the target, and those start with the doubled name. |
| links | `start/sent/index.html` | In the original, "Start" in the menu is a link on this page. The compiler marks a menu item as the current page, with no link, when the page is inside that item's section, and `/start/sent/` is inside `/start/`. One link fewer. |
| landmarks | `index.html` | Three named regions (`section` with `aria-labelledby`): "The rule", "Intention-based publishing", "Start here". The language has no regions. They are cards now. |
| forms | `fix/index.html` | (a) Two hints tied to their fields by `aria-describedby` became the end of the field's label, so those two accessible names are longer. (b) Nine checkboxes shared the name `reading`, each with its own value; the checker allows a name once per form and the language has no values, so they are now `reading-by-eye`, `reading-screen-reader` and so on. (c) The hidden spam-trap field `website` is dropped. |
| forms | `start/index.html` | Three hints folded into labels, as above, and the spam-trap field dropped. The other fields match: same kind, name and label. |

Images matched on every page (25 images: file, alternative text or "decorative", in order).

### A judgement the reader should know about

On `fix/index.html` I had to put the paragraph "Your report goes to the site's owner…" somewhere outside the form. I put it before the form, so a reader meets it before the Send button, as in the original. I made that choice before running the comparer. Putting it after the form would have moved fewer words past it and given a lower word-loss figure; I did not measure that, and did not change the choice after seeing the result.

Folding each hint into its field's label was also a choice. The other honest option was to move the hints out of the form. Folding keeps each hint with its field and in its place in reading order, and costs a longer accessible name, which the forms category reports.

Server template slots (`{{ERROR}}`, `{{PAGE_FIELD}}`, `{{OWNER}}`, `{{REPORT}}`, `{{LINK}}`, `{{BACK}}`) are visible text in the built pages I was given, so they are kept as plain text. On the live site a Worker replaces them at request time. Dropping them instead would have cost one or two words on five pages.

### A defect I believe is in the frozen comparer, and a second number that is NOT pre-registered

The result above stands as the result. Separately:

The pre-registration says E compares "the visible text". The frozen comparer counts every rendered text node, including text clipped to nothing (its notes say so) and text marked `aria-hidden`. For images the same comparer honours `aria-hidden` (such an image is "decorative"), and it reads link names and landmarks from the accessibility tree. For text it does not. This site writes its name once for the ear and once for the eye, in the same place. Nobody gets it twice, and the comparer counts it twice. That one word decides 12 of the 17 pages.

`compare_fixed.py` is a copy of `compare.py` with one line added: when collecting text, skip a subtree marked `aria-hidden="true"`. Nothing else is changed. Output: `unremarkable-compare-fixed-NOT-PREREGISTERED.json`.

| | Frozen comparer (the result) | One-line change (not pre-registered) |
|---|---|---|
| Pages fully preserved | 0 of 17 (0%) | 12 of 17 (70.59%) |
| Worst word loss | 26.126% (`fix/index.html`) | 24.771% (`fix/index.html`) |
| Pages differing: text | 17 | 3 (`about`, `fix`, `index`) |
| headings | 1 | 0 |
| links | 2 | 2 |
| landmarks | 1 | 1 |
| forms | 2 | 2 |

**E fails either way**: 70.59% is below 90%, and the fix page is far above 5%. The five pages that still differ are `index.html` (extra site name in the header, skip-link landing text, three regions), `about` (the disclosure), `fix` and `start` (forms), and `start/sent` (the menu link).

I do not offer the one-line change as the right definition. It would also hide from E any text that is visible but `aria-hidden` with nothing said in its place. A stricter reading of "visible" (leave out clipped and off-screen text) would not rescue the pages either: the original's skip link is off screen until focused and the rebuild's is always visible, so all 17 would differ again.

Two smaller oddities in the comparer, which change no page's result here: it lists form controls that are hidden from everybody (the spam trap appears as a text field with label `null`), and it treats the content of a closed `details` as not there, so a rebuild that shows it is "extra text" and a rebuild that dropped it would match.

## M, model match: zero mismatches

| Measure | Light | Dark |
|---|---|---|
| M1 duplicate ids | 0 | 0 |
| M2 name and role | 0 | 0 |
| M3 focusable and hidden | 0 | 0 |
| M4 language | 0 | 0 |
| M5 colours and pixels | 0 | 0 |
| M6 Tab order | 0 | 0 |
| M7 image alternatives | 0 | 0 |

Total mismatches: **0** across 17 pages in both schemes. There is no mismatch of any kind to give an example of.

What was measured, per scheme: 298 interactive elements (279 links, 4 text areas, 3 text fields, 1 email field, 9 checkboxes, 2 submit buttons), 298 Tab stops, 844 text runs, 25 images, 102 ids.

Limits of this result:

- Link text painted in the visited colour: 0 runs in either scheme. As on Carrados, the visited pair was never measured in pixels.
- How focus left the page: Tab reached the body, Shift+Tab wrapped round, on all 34 page-runs. The harness counts wrapping as leaving.
- This site adds what Carrados did not have: real forms (text, email, text area, checkbox, submit) and cards, including cards inside list items and images inside cards. There are no radio buttons and no tables here, so those are still measured only on the tool builder's test sites.
- One viewport, 1280 by 800.

## Function: forms and other interactive features

The original runs no script. Each page has one `script` element, of type `application/ld+json`: structured data for search engines and agents. It executes nothing. It is dropped (a loss, listed below), and no behaviour goes with it.

Both forms post to a Worker that is not part of the built pages. I could not read it. What it expects is inferred from the pages.

| Feature | Original | Rebuild | Can it still do the job? |
|---|---|---|---|
| Start form, `/start/` | `post` to `/start/`. Fields: `name` (text, required), `organisation` (text, required), `email` (email, required), `what` (text area, required), `more` (text area). Hidden spam trap `website`. | Same action and method. The same five fields, same names, same kinds, same four required. No `website`. | **Yes**, for a person filling it in: every field the server needs arrives under the same name. Lost: the spam trap (the server gets no `website` value, and bots are no longer caught by it); `maxlength` on every field; `autocomplete` (`name`, `organization`, `email`), which is how a browser offers to fill these in and is what WCAG 1.3.5 asks for; hints as descriptions (they are in the labels now); giving the form back filled in after an error (the `{{NAME}}`-style slots were in `value` attributes and text areas, which the language does not have). |
| Fix form, `/fix/` | `post` to `/fix/`. Fields: `what` (text area, required), `expected` (text area), nine checkboxes all named `reading` with values `by-eye`, `screen-reader`, `magnifier`, `voice`, `keyboard`, `switch`, `braille`, `agent`, `other`, inside a group with the question as its legend; `setup` (text). Hidden spam trap `website`. A slot, `{{PAGE_FIELD}}`, where the Worker puts either a sentence naming the page being reported or a field asking for its address. | Same action and method. `what` (required), `expected` and `setup` unchanged in name and kind. Nine checkboxes named `reading-by-eye` … `reading-other`, each sending `on`. No group. No `website`. | **Partly.** The report itself (`what`, `expected`, `setup`) arrives as before. The "how were you reading" answers arrive under nine names the server does not know, so they are lost unless the server is changed. The question is no longer tied to its choices: it is a paragraph before the form, and a screen reader user reaching the checkboxes hears "Reading the screen, checkbox" with no question. Which page the report is about depends on the `{{PAGE_FIELD}}` slot; it is now a line of text outside the form, so anything the Worker put there would no longer be sent with the form. Also lost, as on the Start form: the spam trap, `maxlength`, `autocomplete="off"` on `setup`, hints as descriptions, and the form given back filled in and ticked after an error. |
| "Fix something on this page" link in the footer | A link to `/fix/?page=<this page's address>` on 12 pages | The same link with the same address, on the same 12 pages | Yes |
| Transcript on the About page | A `details` disclosure, closed until opened, with "What NVDA said, line by line" as its button | A card, always open, with that line as a plain paragraph above the list | The content can still be read. The choice to skip it is gone: 41 list items are now always in the reading order, and there is no button. |
| Skip link | Off screen until it takes focus; moves focus to `main` (which has `tabindex="-1"`) | Always visible; `main` has no `tabindex` | Yes in this Chrome (M6 passes). Whether focus follows the link in other browsers is not measured. |
| Menu, current page | The current page's item is not a link | The same, by the compiler's own rule | Yes, with one difference: on `/start/sent/` the "Start" item is no longer a link. |
| Server template slots in page text | `{{ERROR}}`, `{{PAGE_FIELD}}`, `{{OWNER}}`, `{{REPORT}}`, `{{LINK}}`, `{{BACK}}`: the Worker replaces them with markup at request time | Kept as the same plain text, as paragraphs | A Worker could still find and replace them. But whatever it put there would be markup no checker has seen, so none of T1 to T7 would be established for the pages people actually receive on `/fix/`, `/fix/owner/`, `/fix/r/`, `/fix/sent/` and `/start/`. The language has no way to say "the server fills this in". |
| Markdown versions and agent files | `index.md` beside 11 pages, `llms.txt`, `llms-full.txt`, `robots.txt`, `sitemap.xml`, and a `link rel="alternate"` to the Markdown on each page | None. The footer link to `/llms.txt` and the links to `/llms-full.txt` and `/robots.txt` on the accessibility page are still written, and lead to files the rebuild does not have. | No. The compiler writes only pages, pictures, its stylesheet and its manifest. |
| Search engines | `meta robots noindex` on 6 pages (`404.html`, the four `/fix/` pages, `/start/sent/`); canonical links on 11 | Neither | No |

## Measure D: visual design and interaction the rebuild does not reproduce

Seen by rendering both sites in headless Chrome at 1280 and 390 pixels wide, in light and dark, and looking at the screenshots. None of this counts towards pass or fail.

**The whole look**

- Colour. The original is pale pink paper with near-black ink and one deep berry-red accent, and in dark mode a near-black plum page with pale ink and a bright pink accent. The rebuild is white, grey, near-black and blue links; in dark mode near-black, dark grey, near-white and pale blue links. Both follow the system's light or dark setting. Nothing of the original's colour survives.
- Typefaces. The original sets headings and lead paragraphs in a book serif, running text in the system sans-serif, and the wordmark and big figures in Fraunces, a heavy display face it ships as a font file. The rebuild is one sans-serif throughout.
- Scale. The original's page headings are enormous: "Fix something" and "Who's Unremarkable" fill most of the width of the page, in type about eight times the size of the body text at a desktop width, and they grow and shrink with the window. Section headings are large, with a short thick berry bar above each. The rebuild's headings are modest fixed sizes with no bar.
- Width. The original uses a page up to about 1090 pixels wide, with text held to a comfortable measure inside it. The rebuild is one column about 700 pixels wide for everything.
- Links. The original's are berry, with a thin underline that thickens under the pointer. The rebuild's are blue, underlined, with no hover change and with a small gap on either side that the original does not have.
- Focus ring: berry in the original (paper-coloured on the dark bands); text-coloured in the rebuild.

**Header and footer**

- The wordmark. In the original header the name is a small logotype: "Un" in light italic berry, "remarkable" in heavy black. The rebuild has the plain word, bold, as a blue underlined link.
- Header layout. The original puts the wordmark on the left and the menu on the same line on the right, links in ink, the current page in berry. The rebuild stacks the skip link, the name and the menu, and shows the current page in bold.
- The home page has no wordmark in its header in the original, because the heading just below is the wordmark. The rebuild's header says "Unremarkable" and then the heading says it again.
- Skip link: invisible until focused in the original; always the first visible line in the rebuild.
- Footer. The original's pink trainer drawing is small (about 70 pixels wide) above "This site is Unremarkable", which is in the serif face, larger, in ink. In the rebuild the trainer is its full 120 pixels and the line is ordinary muted text.

**Home page**

- The heading is the joke. In the original it is the wordmark at huge size, the full width of the page, with "Un" in berry italic and struck through by a hand-drawn stroke, so the eye reads "remarkable" while a screen reader says "Unremarkable". The rebuild has the word "Unremarkable" in plain bold type. The joke is gone.
- "Start a website" is a solid berry button in the original. In the rebuild it is an ordinary link.
- The four figures ("AAA", "0", "0", "By ear") are a row of four columns, each with a thick berry rule above, the figure in very large heavy type and its caption small beneath. In the rebuild they are a four-item bulleted list with the figure in bold at text size.
- "Our work" is a grid of cards, three to a row. Each card is drawn as a little browser window: a black bar with three dots, the screenshot filling the card's width, then the site's name in large serif type, then a muted description. In the rebuild it is a numbered list, one item under another, each a grey box with the name as a small link first, then the screenshot at up to full column width, then the description. The numbers 1 to 5 show in the rebuild; the original hides list numbers here.
- "The rule" is a full-width black band from one edge of the window to the other, with pale text and the rule itself in very large serif type. "Intention-based publishing" is a full-width deeper-pink band. "Start here" is a full-width berry band with pale text. In the rebuild all three are grey boxes with a thin border, the width of the column, with ordinary text.
- "How we build" is six short blocks in three columns, each with a rule above and its first sentence as a small serif heading on its own line. In the rebuild it is a bulleted list with the first sentence in bold, running on.
- Cloud Dancer and Phix stand side by side in two columns, each picture above its sentence, and Cloud Dancer dances for under five seconds when the page opens, if the system allows motion. In the rebuild they are a bulleted list, one above the other, pictures at full size, and nothing moves.

**Other pages**

- The "Design fiction" note under every heading: a pink panel with a thick berry bar down its left side, narrower than the text column. In the rebuild, a grey box with a thin border all round. The same for "Before you send" on the Start page.
- Lead paragraphs (13 pages) are in large serif type. In the rebuild they are ordinary paragraphs.
- About page. The portrait floats to the right of the opening text on wide screens, about a quarter of the page wide, with a thin border and a small caption; the heading "What I've built" clears it. In the rebuild the portrait is on its own line at full size (370 by 900 pixels) and pushes the text a long way down. The signature "Charli" is in large berry italic lettering in the original and is an ordinary line in the rebuild. The transcript is a closed pink panel with a triangle in the original, and an open grey box of 41 numbered lines in the rebuild, in the ordinary face instead of a monospaced one. The rebuilt page is about 1.7 times as tall.
- How it works. "A fix, start to finish" is a row of five panels, each with its number drawn large in a berry circle (and hidden from screen readers) and its first word as a small heading. In the rebuild it is a numbered list of grey boxes, one under another.
- Prices. The price lists have a little extra space between items; otherwise this page loses only the general look.
- What is web accessibility. The quotation has a berry bar on its left in the original and a text-coloured bar in the rebuild.

**Forms**

- Labels are bold in the original, with "(optional)" lighter beside them and each hint in small muted type on its own line between label and field. In the rebuild the label is ordinary weight and the hint runs on inside it as one sentence.
- Fields are full width on the pink page with a thick ink border in the original; grey with a thin border and narrower in the rebuild.
- The nine checkboxes sit as a tidy list under their bold question in the original, with berry ticks. In the rebuild they follow the second text area with no question above them, ticks in the text colour.
- The Send button is solid berry with pale bold text, turning ink-black under the pointer. In the rebuild it is a grey button with a thin border and no hover change.
- In the built original the text areas and the setup field show their template slots (`{{WHAT}}` and so on) until the Worker fills them. The rebuild's fields are empty.

**Responses to the reader's settings that are gone**

- More contrast: when the system asks for it, the original turns secondary text and rules to the full text colour. The rebuild has no such rule (its muted colour is fixed).
- Forced colours: the original adds borders to its panels, bands and button. The rebuild leaves it to the browser.
- Phones: the original tightens its spacing and puts the four figures two by two. The rebuild is one column at every width.
- Reduced motion: the original's one animation is off unless motion is allowed. The rebuild has no motion at all.

## Every loss, by page

From `sites/unremarkable-losses.json`, which the converter writes: 138 kinds of loss. A loss on every page is listed once, first.

### On all 17 pages

- skip link: hidden until it takes focus in the original; always visible in the rebuild (the stylesheet may not move or hide anything)
- head metadata dropped: meta og:title
- head metadata dropped: meta og:description
- head metadata dropped: meta og:url
- head metadata dropped: meta og:type
- head metadata dropped: meta og:site_name
- head link dropped: rel=icon (the favicon)
- head link dropped: rel=preload (the display font)
- head script dropped: type=application/ld+json (structured data for search engines and agents; it is data, and runs nothing)
- main tabindex="-1" dropped (it let the skip link move keyboard focus to the main region in every browser)
- boxed note (div class "as-if": panel colour with a thick accent rule on the left): now a card
- an image inside a paragraph or list item is now an image block of its own, in the same place
- paragraph class "credit": its styling (size, typeface, colour, width)
- image class "trainer": its size, placement or animation

### The site as a whole

- files not carried into the rebuild (the compiler writes only pages, their pictures, its stylesheet and its manifest): `_headers`, `about/index.md`, `accessibility/index.md`, `as-if/index.md`, `brand/favicon.svg`, `brand/unremarkable-wordmark-black.svg`, `brand/unremarkable-wordmark-dark.svg`, `brand/unremarkable-wordmark-white.svg`, `brand/unremarkable-wordmark.svg`, `favicon.svg`, `fonts/OFL.txt`, `fonts/fraunces-latin-400-italic.woff2`, `fonts/fraunces-latin-900-normal.woff2`, `how-it-works/index.md`, `index.md`, `llms-full.txt`, `llms.txt`, `pictures/charli-head.webp`, `prices/index.md`, `privacy/index.md`, `questions/index.md`, `robots.txt`, `sitemap.xml`, `start/index.md`, `styles.css`, `what-is-accessibility/index.md`, `worked-example/index.md`

### `/`

- the original header has no site name on this page (it was taken out on purpose, so the name is not said twice before the heading); the compiler always writes one, so the rebuild has an extra line "Unremarkable" in its header
- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- the h1 was a drawn wordmark: the name written once for the ear (visually hidden) and once for the eye (very large, "Un" in italic accent colour and struck through by hand, so the eye reads "remarkable"); now one plain text heading
- paragraph class "lede": its styling (size, typeface, colour, width)
- paragraph class "intro": its styling (size, typeface, colour, width)
- paragraph class "cta": its styling (size, typeface, colour, width)
- link class "button": its styling (a button-like or display-type link is now a plain underlined link)
- list class "numbers": its layout (columns, grid, drawn numbers, rules, spacing)
- list class "work cards": its layout (columns, grid, drawn numbers, rules, spacing)
- link class "work-name": its styling (a button-like or display-type link is now a plain underlined link)
- image class "shot": its size, placement or animation
- span class "work-line": its styling
- named region landmark 'The rule' (section with aria-labelledby): the language has no regions; now a card
- section class "rule band": a full-width coloured band (inverted or accent colours): now a card
- paragraph class "rule-statement": its styling (size, typeface, colour, width)
- list class "pillars": its layout (columns, grid, drawn numbers, rules, spacing)
- named region landmark 'Intention-based publishing' (section with aria-labelledby): the language has no regions; now a card
- section class "band band-panel": a full-width coloured band (inverted or accent colours): now a card
- list class "agents": its layout (columns, grid, drawn numbers, rules, spacing)
- image class "agent-picture dancing": its size, placement or animation
- image class "agent-picture": its size, placement or animation
- named region landmark 'Start here' (section with aria-labelledby): the language has no regions; now a card
- section class "rule start-panel band band-berry": a full-width coloured band (inverted or accent colours): now a card
- paragraph class "belief": its styling (size, typeface, colour, width)
- the <title> text changes: was 'Unremarkable: website design and build', the compiler writes 'Unremarkable'

### `/404.html`

- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- head metadata dropped: meta robots (content "noindex": the page asked search engines not to index it)
- the <title> text changes: was 'Page not found: Unremarkable', the compiler writes 'Page not found — Unremarkable'

### `/about/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- figure class "portrait": its placement (floated beside the text on wide screens) and size
- paragraph class "signoff": its styling (size, typeface, colour, width)
- heading class "after-portrait": its styling or layout
- disclosure widget (details/summary, 'What NVDA said, line by line'): the language has none; now a card that is always open, its summary a plain paragraph, so its content is always shown and there is no button
- the <title> text changes: was "Who's Unremarkable: Unremarkable", the compiler writes "Who's Unremarkable — Unremarkable"

### `/accessibility/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- the <title> text changes: was 'Accessibility statement: Unremarkable', the compiler writes 'Accessibility statement — Unremarkable'

### `/as-if/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- the <title> text changes: was 'As if: Unremarkable', the compiler writes 'As if — Unremarkable'

### `/fix/`

- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- head metadata dropped: meta robots (content "noindex": the page asked search engines not to index it)
- server template slot {{ERROR}}: kept as the plain text it is in the built page (the site's Worker replaces it with markup at request time, which no checker has seen)
- form class "fix-form": its styling
- server template slot {{PAGE_FIELD}}: kept as the plain text it is in the built page (the site's Worker replaces it with markup at request time, which no checker has seen)
- text inside the form moved to just before the form (a form in the language holds only fields): '{{PAGE_FIELD}}'
- hint for the field 'what' was a description (aria-describedby) in a paragraph of its own: now the end of the field's label, so the field's accessible name is longer
- server template slot in a field (textarea content {{WHAT}}): the field can no longer be given back filled in after an error
- field attribute aria-describedby dropped (name=what)
- field attribute maxlength="5000" dropped (name=what)
- field attribute rows="6" dropped (name=what)
- label span "optional": its lighter styling (the words are kept in the label)
- server template slot in a field (textarea content {{EXPECTED}}): the field can no longer be given back filled in after an error
- field attribute maxlength="2000" dropped (name=expected)
- field attribute rows="3" dropped (name=expected)
- checkbox group (fieldset with a legend): the language groups only radio buttons, so the group is gone and its question is no longer tied to its choices
- group question (legend) inside the form moved to just before the form (a form in the language holds only fields): 'How were you reading the page? (optional, choose any that apply)'
- checkboxes sharing the name 'reading', each with its own value: the checker allows a name once in a form and the language has no values, so each is now named <name>-<value> and sends "on"
- list class "choices": the choices were a list of 9 items; now bare checkboxes
- hint for the field 'setup' was a description (aria-describedby) in a paragraph of its own: now the end of the field's label, so the field's accessible name is longer
- field attribute aria-describedby dropped (name=setup)
- field attribute autocomplete="off" dropped (name=setup)
- field attribute maxlength="300" dropped (name=setup)
- server template slot in a field (value="{{SETUP}}"): the field can no longer be given back filled in or ticked after an error
- paragraph inside the form moved to just before the form (a form in the language holds only fields): "Your report goes to the site's owner, who fixes the problem and tests the fix. When you..."
- hidden spam-trap field dropped (label 'Leave this empty', name=website, hidden from everybody: off screen, aria-hidden, tabindex -1). The language cannot hide anything. Its label text goes with it
- the <title> text changes: was 'Fix something on a page: Unremarkable', the compiler writes 'Fix something — Unremarkable'

### `/fix/owner/`

- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- head metadata dropped: meta robots (content "noindex": the page asked search engines not to index it)
- server template slot {{OWNER}}: kept as the plain text it is in the built page (the site's Worker replaces it with markup at request time, which no checker has seen)
- the <title> text changes: was 'Check a fix: Unremarkable', the compiler writes 'Check a fix — Unremarkable'

### `/fix/r/`

- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- head metadata dropped: meta robots (content "noindex": the page asked search engines not to index it)
- server template slot {{REPORT}}: kept as the plain text it is in the built page (the site's Worker replaces it with markup at request time, which no checker has seen)
- the <title> text changes: was 'Your report: Unremarkable', the compiler writes 'Your report — Unremarkable'

### `/fix/sent/`

- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- head metadata dropped: meta robots (content "noindex": the page asked search engines not to index it)
- server template slot {{LINK}} {{BACK}}: kept as the plain text it is in the built page (the site's Worker replaces it with markup at request time, which no checker has seen)
- the <title> text changes: was 'Report sent: Unremarkable', the compiler writes 'Thank you — Unremarkable'

### `/how-it-works/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- paragraph class "lede": its styling (size, typeface, colour, width)
- paragraph class "rule-statement": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- list class "steps": its layout (columns, grid, drawn numbers, rules, spacing)
- list class "loop": its layout (columns, grid, drawn numbers, rules, spacing)
- the <title> text changes: was 'How it works: Unremarkable', the compiler writes 'How it works — Unremarkable'

### `/prices/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- list class "price-list": its layout (columns, grid, drawn numbers, rules, spacing)
- the <title> text changes: was 'Prices: Unremarkable', the compiler writes 'Prices — Unremarkable'

### `/privacy/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- the <title> text changes: was 'Privacy: Unremarkable', the compiler writes 'Privacy — Unremarkable'

### `/questions/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- the <title> text changes: was 'Questions: Unremarkable', the compiler writes 'Questions — Unremarkable'

### `/start/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- server template slot {{ERROR}}: kept as the plain text it is in the built page (the site's Worker replaces it with markup at request time, which no checker has seen)
- form class "fix-form": its styling
- hint for the field 'what' was a description (aria-describedby) in a paragraph of its own: now the end of the field's label, so the field's accessible name is longer
- server template slot in a field (textarea content {{WHAT}}): the field can no longer be given back filled in after an error
- field attribute aria-describedby dropped (name=what)
- field attribute maxlength="5000" dropped (name=what)
- field attribute rows="6" dropped (name=what)
- label span "optional": its lighter styling (the words are kept in the label)
- hidden spam-trap field dropped (label 'Leave this empty', name=website, hidden from everybody: off screen, aria-hidden, tabindex -1). The language cannot hide anything. Its label text goes with it
- boxed note (div class "before-you-send": panel colour with a thick accent rule on the left): now a card
- field attribute autocomplete="name" dropped (name=name)
- field attribute maxlength="200" dropped (name=name)
- server template slot in a field (value="{{NAME}}"): the field can no longer be given back filled in or ticked after an error
- field attribute autocomplete="organization" dropped (name=organisation)
- field attribute maxlength="200" dropped (name=organisation)
- server template slot in a field (value="{{ORGANISATION}}"): the field can no longer be given back filled in or ticked after an error
- hint for the field 'email' was a description (aria-describedby) in a paragraph of its own: now the end of the field's label, so the field's accessible name is longer
- field attribute aria-describedby dropped (name=email)
- field attribute autocomplete="email" dropped (name=email)
- field attribute maxlength="320" dropped (name=email)
- server template slot in a field (value="{{EMAIL}}"): the field can no longer be given back filled in or ticked after an error
- hint for the field 'more' was a description (aria-describedby) in a paragraph of its own: now the end of the field's label, so the field's accessible name is longer
- server template slot in a field (textarea content {{MORE}}): the field can no longer be given back filled in after an error
- field attribute aria-describedby dropped (name=more)
- field attribute maxlength="2000" dropped (name=more)
- field attribute rows="3" dropped (name=more)
- the <title> text changes: was 'Start a website: Unremarkable', the compiler writes 'Start a website — Unremarkable'

### `/start/sent/`

- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- head metadata dropped: meta robots (content "noindex": the page asked search engines not to index it)
- the <title> text changes: was 'What would happen next: Unremarkable', the compiler writes 'What would happen next — Unremarkable'
- nav item 'Start' is a link on this page in the original; the compiler marks it as the current page (no link), because the page is inside that section

### `/what-is-accessibility/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- blockquote cite attribute dropped (the source is still linked in the text below it)
- the <title> text changes: was 'What is web accessibility?: Unremarkable', the compiler writes 'What is web accessibility? — Unremarkable'

### `/worked-example/`

- head link dropped: rel=canonical
- head link dropped: rel=alternate (the page's Markdown version, for agents)
- paragraph class "lede": its styling (size, typeface, colour, width)
- header wordmark: the name was written twice, once for the ear (visually hidden) and once for the eye (hidden from assistive technology, in the Fraunces display face with "Un" in accent italic); now one plain text name
- the <title> text changes: was 'A worked example: Unremarkable', the compiler writes 'A worked example — Unremarkable'
