# Lean builder's notes (Experiment 3)

Written by the Lean builder, 31 December 2026. They cover `Wcag/Built.lean` only.

Every theorem in that file is about Lean models of a page. None is about HTML, a compiler or a browser. Whether compiled pages match the models is what measure M tests.

## What was built

- The page language of `LANGUAGE.md` as Lean types: `Site`, `Page`, `NavItem`, `Block`, `Inline`, `Image`, `Table`, `Form`, `Field`.
- `pageItems`: a page's leaves as a flat list, in reading order.
- The checker, `ok : Site → Bool`. It is computable, so `#eval ok …` and `decide +kernel` both work on a site written as a Lean term.
- Four functions into the models that were already in the repository: `pageNodes` (`Model.Page`), `pageHNodes` (`Compose.HPage`), `pageLPage` (`Compose.LPage`), `pageKeys` (`Keyboard.KeyPage`). One new small model, `pageRuns`, gives the palette roles of each piece of text.
- The palette as `Contrast.RGB` values, and the theorems below.

No existing file was changed except `Wcag.lean`, which gained `import Wcag.Built`. The existing predicates are used as they are: `namesAndRolesStrict`, `textAlternativesPresent`, `focusableNotHidden`, `langsCorrect`, `effLang`, `NoKeyboardTrap`, `AllReachable`, `verdict`, `pass_sound`.

No `sorry`, `axiom`, `native_decide` or `unsafe`. `#print axioms` shows only `propext` and `Quot.sound`.

## The main design choice

The language is a tree: blocks hold blocks, inlines hold inlines. The checker and the models don't work on the tree. They work on a flat list of leaves (`Item`) that `Block.items` and `Inline.items` produce from it. So every theorem has the shape:

> for every site `s`, if `ok s = true` then (property) holds of (model of the leaves of each page of `s`).

That is a statement about every site the types can express. But the step from tree to leaves is a definition, not something proved. If `Block.items` left a construct out, the theorems would simply not be about that construct. What it does is short and can be read: sections 3 and 5 of the file.

The tree types are mutual inductives with their own list types (`Blocks`, `BlockLists`, `Inlines`), so the recursion is plain structural recursion.

## Narrowed

- Narrowed: an image's `width` and `height` are natural numbers. Negative sizes can't be written.
- Narrowed: one `Image` record holds an optional `alt` and a `decorative` flag, so it can hold both or neither. The checker rejects both and neither (rule 3). `"decorative": false` and a missing `decorative` are the same thing here.
- Narrowed: a field's missing `required` is `false`. `required` is then dropped: no leaf, model or theorem uses it.
- Narrowed: a heading's level is any natural number in the type. The checker requires 2, 3 or 4 for author headings.
- Narrowed: the two link shapes are one constructor with an optional image.
- Narrowed: containers are not in the models. Lists, quotes, cards, tables, figures, rules, line breaks, emphasis and the form element itself produce no node. Only what they hold does. Landmarks other than the main region (header, navigation, footer) produce no node either.
- Narrowed: a page's `description` is ignored. A form's `method` is ignored.
- Narrowed: the text content of a link or heading is the plain joining of its strings. A line break adds nothing, and no spaces are added between parts or before an image's `alt`. So the model's name for a link is guaranteed not blank; it is not guaranteed to equal the string a browser computes.
- Narrowed: rule 1 (text is text), rule 7 (no hiding) and rule 8 (only native controls) are not checks. They hold because the types have no way to say otherwise. Nothing is proved about escaping, which is the compiler's job.
- Narrowed: rule 5 for a site path checks only that the `href` starts with `/`. It doesn't apply rule 11's character set to it, because a link to a place on another page needs `#`. So `//example.org` and `/a b` pass rule 5 here.
- Narrowed: the regular expressions of rules 4, 6, 9 and 11 are written as functions on lists of characters (`anchorOk`, `langOk`, `fieldNameOk`, `pathOk`). They were tried on examples, not proved equal to the expressions. `langOk` splits on hyphens and checks each part's length and characters.
- Narrowed: rule 10's depth is counted on blocks only: a block alone is 1, and each list, quote or card adds 1 to what it holds. A list item is not a level of its own. Inlines can nest to any depth.
- Narrowed: the compiler's ids in the model are `x-main` for the main region and `x-` followed by a run of the letter `i` for the leaf at each position. A real compiler will spell them differently. The proofs use only that they start `x-`, differ from `x-main`, and differ from each other.

## Gaps filled, on the strict side

These make the Lean checker reject things `LANGUAGE.md` doesn't plainly reject. The Python checker needs to agree, or the two will differ.

1. **No link inside a link.** The grammar allows `link` inside `link`. HTML doesn't: a parser closes the outer link when the inner one opens, and the outer link is left with no content and so no name. That would break T2 on a site the rules as written accept. `itemOk` rejects it.
2. **What "whitespace" means in rule 2 and rule 3.** Here a character is blank if Lean calls it whitespace (space, tab, carriage return, line feed) or it is in `blankChars`: the other Unicode white-space characters, and a list of characters that print nothing (zero-width space and joiners, soft hyphen, direction marks, word joiner, the byte-order mark, Hangul fillers, braille blank, and a few more). A name made only of those is rejected. The list is a choice. It is not all of Unicode's invisible characters.
3. **Heading level** must be 2, 3 or 4 (the grammar says so; the rules don't repeat it).
4. **An image's `src`** must pass rule 11 (it is typed `path`).
5. **A form's `action`** must pass rule 5 (it is typed `href`). So must each navigation item's `href`, checked against the anchors of each page it appears on.
6. **The site's own parts are checked even when unused.** A site footer that every page replaces, and the header and navigation of a site with no pages, must still pass the leaf rules and the depth rule (`sitePartsOk`). A link to an `#anchor` in them can only be checked on a page, and is.

## Not checked, though one might expect it

- The site's `name` may be blank. Rule 2 doesn't list it.
- Two pages may share a `path`.
- Field names needn't be unique. Two radio fields in one form may share a `name`.
- A radio field may have no options.
- Table rows needn't match the head's width.

## Modelling assumptions, by model

**Names and roles (`pageNodes`).**
- A link, a submit button and an image carry their names themselves. A field or radio button is two nodes: its label, which carries the compiler id, and the control, which is named by reference to that id (`labelledBy`). In HTML the reference runs the other way (`label for`). In both, the name depends on the id resolving to the right element, which is why T2 needs the id facts.
- Roles: `link`, `button`, `textbox` (text, email, tel, url, textarea), `checkbox`, `radio`, `heading`, `img`, `main`. Text is a node with no role.
- The site name in the header is plain text, not a link. If the compiler makes it a link home, the model is missing a node, and a blank site name would be a blank link name.
- The current-page mark on a navigation item is not modelled.
- A decorative image stays in the list as a node with no role, name, id or text, so the hidden-node model can mark it.

**Hidden nodes (`pageHNodes`).** The same nodes, each with a hidden flag. Only a decorative image is hidden.

**Language (`pageLPage`).** The page's language is its own or the site's. Each leaf with text is a node: a run with its own `lang` declares it, everything else inherits. `contentLang`, the language the text is really in, is set equal to the declared one. That is an assumption no checker can test.

**Keyboard (`pageKeys`).** Tab stops are, in reading order: every link, every single-control field, every submit button, and each radio group once. There is one focus state per tab stop, numbered from 1, plus state 0 for "outside the page" (the browser's own interface), where focus starts and where it goes after the last stop. Tab goes to the next state and wraps. Shift+Tab goes to the previous and wraps. Every other key leaves focus where it is. Each state is its own component. Assumed, not proved: the browser's interface passes focus on; focus order is reading order; nothing but Tab and Shift+Tab moves focus; a radio group is one stop. Following a link or sending a form leaves the page and isn't modelled.

**Colour (`pageRuns`).** Each piece of text gets a text role and a background role from where it sits: body text is `text` on `page`; captions and the footer are `muted`; anything in a link is `link` (shown as `link` or `visited`); cards, code, table headings, the text typed in a field and a button's text are on `surface`. That the stylesheet really does this is M5's business.

## The theorems

Each is quoted exactly. "Accepted or not" means the theorem needs no hypothesis about the checker; the pre-registered form with `ok s = true` is also stated and follows at once.

**T1. Proved.**

```lean
theorem palette_passes_4_5 (sch : Scheme) (t : TextRole) (b : BgRole) :
    Contrast.verdict (textColour sch t) (bgColour sch b) 9 2 = .pass
theorem palette_passes_7 (sch : Scheme) (t : TextRole) (b : BgRole) :
    Contrast.verdict (textColour sch t) (bgColour sch b) 7 1 = .pass
theorem t1_text_uses_palette (s : Site) (pg : Page) :
    ∀ run, run ∈ pageRuns s pg → ∀ role, role ∈ roleStates run.1 → ∀ sch : Scheme,
      (textColour sch role, bgColour sch run.2) ∈ palettePairs sch
theorem t1_contrast (s : Site) (_h : ok s = true) :
    ∀ pg, pg ∈ s.pages → ∀ run, run ∈ pageRuns s pg → ∀ role, role ∈ roleStates run.1 →
      ∀ sch : Scheme,
        Contrast.verdict (textColour sch role) (bgColour sch run.2) 9 2 = .pass
```

All sixteen pairs of the table pass at 4.5 to 1, and at 7 to 1. Every pair the colour model gives any text on any page is one of the sixteen. `palette_true_ratio` carries this through `Contrast.pass_sound` to true luminance values, under that theorem's own assumptions. It says nothing about what is painted. Because the roles are a closed type, `t1_text_uses_palette` is true by construction: the content is in the table and the verdicts.

**T2. Proved.**

```lean
theorem t2_names_and_roles (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages → Model.namesAndRolesStrict (pageNodes s pg) = true
```

On every page of every accepted site, every interactive node of the model has a name with a character that isn't ASCII whitespace and a role in `Model.widgetRoles`. It doesn't say the name means anything, or matches a browser's.

**T3. Proved.**

```lean
theorem t3_ids_distinct (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages → (idsOf (pageNodes s pg)).Nodup
```

On every page of every accepted site, the ids on the model's nodes (the main region's, every author anchor, the compiler id of every field and radio button) are pairwise distinct. It is about the model's ids, not the ids a real compiler writes.

**T4. Proved.**

```lean
theorem t4_any_site (s : Site) (pg : Page) :
    Compose.focusableNotHidden (pageHNodes s pg) = true
theorem t4_focusable_not_hidden (s : Site) (_h : ok s = true) :
    ∀ pg, pg ∈ s.pages → Compose.focusableNotHidden (pageHNodes s pg) = true
```

On every page of every site, accepted or not, no node of the model is both hidden and focusable. It holds because the only hidden thing in the model is a decorative image. It doesn't show a compiler or stylesheet hides nothing.

**T5. Proved.**

```lean
theorem t5_language (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages →
      (∃ l, (pageLPage s pg).lang = some l ∧ langOk l = true)
      ∧ ∀ n, n ∈ (pageLPage s pg).nodes → n.hasText = true →
          ∃ l, Compose.effLang (pageLPage s pg).lang n = some l ∧ langOk l = true
```

On every page of every accepted site, the page has a language of the right shape, and every text node is read in a language of the right shape. It doesn't say the language is the true one. `t5_langsCorrect_if_declarations_true` shows the existing `langsCorrect` holds, but only because the model assumes declarations are true; it is evidence of nothing.

**T6. Proved, about the ring model.**

```lean
theorem t6_any_site (s : Site) (pg : Page) :
    Keyboard.NoKeyboardTrap (pageKeys s pg) ∧ Keyboard.AllReachable (pageKeys s pg)
theorem t6_keyboard (s : Site) (_h : ok s = true) :
    ∀ pg, pg ∈ s.pages →
      Keyboard.NoKeyboardTrap (pageKeys s pg) ∧ Keyboard.AllReachable (pageKeys s pg)
```

For every page of every site, the ring of tab stops plus the outside state has no trap, and every state can be reached with Tab. `ring_shiftTab_undoes_tab` adds that Shift+Tab undoes Tab. The ring is assumed, as set out above. This is the weakest of the seven: it is a fact about rings of at least two states, joined to the fact that every page has a skip link.

**T7. Proved.**

```lean
theorem t7_text_alternatives (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages → Model.textAlternativesPresent (pageNodes s pg) = true
theorem t7_images_alt_or_decorative (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages → ∀ img, Item.image img ∈ pageItems s pg →
      (img.decorative = true ∧ img.alt = none)
      ∨ (img.decorative = false ∧ ∃ a, img.alt = some a ∧ hasInk a = true)
```

On every page of every accepted site, every node with role `img` has a non-empty name, and every image leaf is either decorative with no `alt`, or not decorative with an `alt` that isn't blank. It doesn't say the alternative describes the picture.

## Not proved

- That the leaves `pageItems` lists are all and only what the tree holds. It is a definition.
- That the keyboard ring is what a page does. Nor is the count of tab stops tied by a theorem to the focusable nodes of `pageNodes`; they are counted from the same leaves, with a radio group counted once in one and each button counted in the other.
- Anything using rule 5 (that an `#anchor` link lands), rule 10 (depth) or rule 11 (paths). `ok` checks them; no theorem needs them.
- That the Lean checker and the Python checker agree. Not tested by this builder.
- Anything about the compiler, its escaping, its stylesheet, or a browser.

## Where LANGUAGE.md was unclear, and how it was read

- **"Whitespace"**: read as above (gap 2).
- **A link's name, "text content plus the `alt` of any image in it"**: read as the joined text of everything inside the link, then the `alt`. An `alt` on a decorative image can't occur in an accepted site.
- **"A link that holds only a decorative image is rejected"**: read as following from the blank-name rule. Such a link's name is empty. A link with text and a decorative image is accepted.
- **Whether a `link` may hold a `link`**: the grammar allows it; read as not allowed (gap 1).
- **"A site path starting with `/`"** in rule 5: read as any string starting with `/`.
- **"Blocks nest at most 6 deep"**: read as described under Narrowed.
- **Rule 4's "unique within its page"**: read as unique among all anchors of the compiled page, the footer's included.
- **Where the main region starts and which id the skip link targets**: the model has one id, `x-main`, on the main region, with the `h1` inside it.
- **The site name**: read as plain text in the header.
- **Radio fields**: the field's `label` is read as the group's label (plain text in the model), and each option's text as the label of its own button. Each button gets its own compiler id.

## Things a reviewer or attacker may want to know

- T1, T4 and T6 need nothing from the checker. They hold of every site the types allow. That is the language doing the work, as the hypothesis says it should, but it also means those three say nothing about the checker.
- T2, T3, T5 and T7 do use the checker: `demo_accepted` and the `rejects_…` examples at the end of the file show it accepts a site with every kind of leaf and rejects thirteen named faults.
- Two radio fields with the same `name` in one form are one group to a browser. The keyboard model would count two stops where a browser has one. The rules don't forbid it and nor does this checker.

## How it was compiled

The pre-registration expected GitHub Actions to be the only compiler. The Lean 4.19.0 release archive turned out to be downloadable from GitHub, so the file was also built locally with the same toolchain version (`lake build`). CI on the branch is still the reference.
