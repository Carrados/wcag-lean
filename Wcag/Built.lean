import Wcag.Model
import Wcag.Compose
import Wcag.Keyboard
import Wcag.Contrast

/-!
# Experiment 3: a page language, a checker, and seven obligations

Pre-registered in `experiments/EXPERIMENT-3.md`. The language is fixed in
`experiments/construct/LANGUAGE.md`. Every narrowing and modelling choice
made here is listed in `experiments/construct/LEAN-NOTES.md`.

What this file contains:

1. the page language as Lean types (`Site`, `Page`, `Block`, `Inline`,
   `Image`, `Form`, `Field`);
2. a function that lists a page's leaves in reading order (`pageItems`);
3. the checker, `ok : Site → Bool`;
4. functions from a page to the models that already exist in this
   repository (`pageNodes`, `pageHNodes`, `pageLPage`, `pageKeys`), and a
   model of which palette colours each piece of text gets (`pageRuns`);
5. one theorem for each of T1 to T7, about **every** site.

Every theorem here is about those models. Nothing here is about HTML, a
compiler or a browser. Whether a compiler's output matches the models is
tested elsewhere in the experiment, not proved.

Labels, as in `Model.lean`: **faithful**, **narrowed**, **modelled**.
-/

namespace Wcag.Built

open Wcag

/-! ## 1. The language -/

/-- `image` in LANGUAGE.md. The file gives two shapes (with `alt`, or with
`decorative: true`). Here one record can hold both or neither, so that the
checker has something to reject (rule 3). **narrowed**: sizes are natural
numbers. -/
structure Image where
  src : String
  alt : Option String
  decorative : Bool
  width : Nat
  height : Nat
  deriving Repr

mutual
/-- `inline` in LANGUAGE.md. The two link shapes are one constructor with
an optional image. **faithful** -/
inductive Inline where
  /-- a plain string -/
  | text (s : String)
  /-- `{ "t": text, "lang": lang }` -/
  | span (s : String) (lang : String)
  | em (xs : Inlines)
  | strong (xs : Inlines)
  | code (s : String)
  | br
  | link (xs : Inlines) (href : String) (image : Option Image)
/-- `[inline]`, written out as its own type so that functions over it are
plain structural recursion. -/
inductive Inlines where
  | nil
  | cons (x : Inline) (xs : Inlines)
end

/-- The kinds of field that are a single control. -/
inductive InputKind where
  | text | email | tel | url | textarea | checkbox
  deriving DecidableEq, Repr

/-- `field` in LANGUAGE.md. **narrowed**: a missing `required` is `false`. -/
inductive Field where
  | input (kind : InputKind) (label : String) (name : String) (required : Bool)
  | radio (label : String) (name : String) (options : List String)

inductive Method where
  | get | post
  deriving DecidableEq, Repr

/-- `form` in LANGUAGE.md. **faithful** -/
structure Form where
  action : String
  method : Method
  fields : List Field
  submit : String

/-- The `table` block's content. **faithful** -/
structure Table where
  caption : Option Inlines
  head : List Inlines
  rows : List (List Inlines)

mutual
/-- `block` in LANGUAGE.md. **faithful**, except that a heading's level is
any natural number here and the checker requires 2, 3 or 4. -/
inductive Block where
  | h (level : Nat) (content : Inlines) (anchor : Option String)
  | p (content : Inlines)
  | list (items : BlockLists) (ordered : Bool)
  | quote (bs : Blocks)
  | code (s : String)
  | rule
  | image (img : Image)
  | figure (img : Image) (caption : Inlines)
  | table (t : Table)
  | card (bs : Blocks)
  | form (f : Form)
/-- `[block]` -/
inductive Blocks where
  | nil
  | cons (b : Block) (bs : Blocks)
/-- `[[block]]`: the items of a list. -/
inductive BlockLists where
  | nil
  | cons (bs : Blocks) (rest : BlockLists)
end

structure NavItem where
  text : String
  href : String

/-- `page` in LANGUAGE.md. **faithful** -/
structure Page where
  path : String
  title : String
  lang : Option String
  description : Option String
  blocks : Blocks
  footer : Option Blocks

/-- `site` in LANGUAGE.md. **faithful** -/
structure Site where
  name : String
  lang : String
  mark : Option Image
  nav : List NavItem
  footer : Blocks
  pages : List Page

/-! ## 2. The palette (T1) -/

inductive Scheme where
  | light | dark
  deriving DecidableEq, Repr

/-- The four text roles of the colour table. -/
inductive TextRole where
  | text | muted | link | visited
  deriving DecidableEq, Repr

/-- The two background roles of the colour table. -/
inductive BgRole where
  | page | surface
  deriving DecidableEq, Repr

/-- The text colours of LANGUAGE.md's table. **faithful** -/
def textColour : Scheme → TextRole → Contrast.RGB
  | .light, .text => ⟨0x1A, 0x1A, 0x1A⟩
  | .light, .muted => ⟨0x45, 0x45, 0x45⟩
  | .light, .link => ⟨0x0B, 0x3D, 0x91⟩
  | .light, .visited => ⟨0x5B, 0x2A, 0x86⟩
  | .dark, .text => ⟨0xF2, 0xF2, 0xF2⟩
  | .dark, .muted => ⟨0xC8, 0xC8, 0xC8⟩
  | .dark, .link => ⟨0xA8, 0xCB, 0xFF⟩
  | .dark, .visited => ⟨0xDC, 0xC6, 0xF8⟩

/-- The background colours of LANGUAGE.md's table. **faithful** -/
def bgColour : Scheme → BgRole → Contrast.RGB
  | .light, .page => ⟨0xFF, 0xFF, 0xFF⟩
  | .light, .surface => ⟨0xF2, 0xF2, 0xF2⟩
  | .dark, .page => ⟨0x12, 0x12, 0x12⟩
  | .dark, .surface => ⟨0x1E, 0x1E, 0x1E⟩

/-- **T1, the palette. Proved.** For each of the two schemes, each of the
four text colours against each of the two background colours of the same
scheme (sixteen pairs in all) gets the verdict `pass` at 4.5 to 1 from the
decision procedure in `Contrast.lean`. It says nothing about which colours
a browser paints. -/
theorem palette_passes_4_5 (sch : Scheme) (t : TextRole) (b : BgRole) :
    Contrast.verdict (textColour sch t) (bgColour sch b) 9 2 = .pass := by
  cases sch <;> cases t <;> cases b <;> decide +kernel

/-- **Proved.** The same sixteen pairs get the verdict `pass` at 7 to 1. -/
theorem palette_passes_7 (sch : Scheme) (t : TextRole) (b : BgRole) :
    Contrast.verdict (textColour sch t) (bgColour sch b) 7 1 = .pass := by
  cases sch <;> cases t <;> cases b <;> decide +kernel

/-- **Proved.** Every palette colour is a valid 8-bit colour, which is what
`Contrast.pass_sound` needs. -/
theorem textColour_valid (sch : Scheme) (t : TextRole) :
    Contrast.Valid (textColour sch t) := by
  cases sch <;> cases t <;> decide

/-- Every palette background is a valid 8-bit colour. -/
theorem bgColour_valid (sch : Scheme) (b : BgRole) :
    Contrast.Valid (bgColour sch b) := by
  cases sch <;> cases b <;> decide

/-! ## 3. A page as a list of leaves, in reading order

The language is a tree. The checker and the models below work on a flat
list of the things in it that matter to the seven obligations, in reading
order. `Block.items` and `Inline.items` produce that list. Containers
(lists, quotes, cards, tables, figures, emphasis) are not items; what they
hold is. **modelled** -/

/-- One leaf of a page. The text and background roles record where the
leaf sits: the compiler's stylesheet gives muted text to captions and the
footer, link colours to links, and the surface background to cards, code,
table headings, fields and buttons. -/
inductive Item where
  /-- a run of text, with its own language if the author gave one -/
  | text (s : String) (lang : Option String) (fg : TextRole) (bg : BgRole)
  /-- a heading: its level, its text content, its author anchor -/
  | heading (level : Nat) (name : String) (anchor : Option String)
  /-- a link: its name (text content plus the image's alternative), its
  target, and whether it sits inside another link -/
  | link (name : String) (href : String) (nested : Bool)
  | image (img : Image)
  /-- a single-control field, with the colours of its label -/
  | field (kind : InputKind) (label : String) (name : String) (fg : TextRole) (bg : BgRole)
  /-- the label of a group of radio buttons -/
  | legend (label : String) (fg : TextRole) (bg : BgRole)
  /-- one radio button; `first` marks the first of its group -/
  | radio (first : Bool) (name : String) (option : String) (fg : TextRole) (bg : BgRole)
  /-- a form's submit button -/
  | submit (text : String)
  /-- the start of a form: only its action, for the link rule -/
  | formStart (action : String)

/-- Where a leaf sits. -/
structure Ctx where
  fg : TextRole
  bg : BgRole
  inLink : Bool

def altOf : Option Image → String
  | some i => i.alt.getD ""
  | none => ""

mutual
/-- The text content of an inline. **narrowed**: a line break adds
nothing. -/
def Inline.textOf : Inline → String
  | .text s => s
  | .span s _ => s
  | .em xs => Inlines.textOf xs
  | .strong xs => Inlines.textOf xs
  | .code s => s
  | .br => ""
  | .link xs _ img => Inlines.textOf xs ++ altOf img
def Inlines.textOf : Inlines → String
  | .nil => ""
  | .cons x xs => Inline.textOf x ++ Inlines.textOf xs
end

def imageItems : Option Image → List Item
  | some i => [.image i]
  | none => []

mutual
def Inline.items (c : Ctx) : Inline → List Item
  | .text s => [.text s none c.fg c.bg]
  | .span s l => [.text s (some l) c.fg c.bg]
  | .em xs => Inlines.items c xs
  | .strong xs => Inlines.items c xs
  | .code s => [.text s none c.fg .surface]
  | .br => []
  | .link xs href img =>
    .link (Inlines.textOf xs ++ altOf img) href c.inLink
      :: (Inlines.items ⟨.link, c.bg, true⟩ xs ++ imageItems img)
def Inlines.items (c : Ctx) : Inlines → List Item
  | .nil => []
  | .cons x xs => Inline.items c x ++ Inlines.items c xs
end

def cellsItems (c : Ctx) : List Inlines → List Item
  | [] => []
  | cell :: rest => Inlines.items c cell ++ cellsItems c rest

def rowsItems (c : Ctx) : List (List Inlines) → List Item
  | [] => []
  | row :: rest => cellsItems c row ++ rowsItems c rest

def tableItems (c : Ctx) (t : Table) : List Item :=
  (match t.caption with
    | some cap => Inlines.items ⟨.muted, c.bg, c.inLink⟩ cap
    | none => [])
  ++ cellsItems ⟨c.fg, .surface, c.inLink⟩ t.head
  ++ rowsItems c t.rows

def radioItems (name : String) (fg : TextRole) (bg : BgRole) : Bool → List String → List Item
  | _, [] => []
  | first, o :: os => .radio first name o fg bg :: radioItems name fg bg false os

def fieldItems (c : Ctx) : Field → List Item
  | .input kind label name _ => [.field kind label name c.fg c.bg]
  | .radio label name options => .legend label c.fg c.bg :: radioItems name c.fg c.bg true options

def fieldsItems (c : Ctx) : List Field → List Item
  | [] => []
  | f :: rest => fieldItems c f ++ fieldsItems c rest

def formItems (c : Ctx) (f : Form) : List Item :=
  .formStart f.action :: (fieldsItems c f.fields ++ [.submit f.submit])

mutual
def Block.items (c : Ctx) : Block → List Item
  | .h level content anchor =>
    .heading level (Inlines.textOf content) anchor :: Inlines.items c content
  | .p content => Inlines.items c content
  | .list items _ => BlockLists.items c items
  | .quote bs => Blocks.items c bs
  | .code s => [.text s none c.fg .surface]
  | .rule => []
  | .image img => [.image img]
  | .figure img caption => .image img :: Inlines.items ⟨.muted, c.bg, c.inLink⟩ caption
  | .table t => tableItems c t
  | .card bs => Blocks.items ⟨c.fg, .surface, c.inLink⟩ bs
  | .form f => formItems c f
def Blocks.items (c : Ctx) : Blocks → List Item
  | .nil => []
  | .cons b bs => Block.items c b ++ Blocks.items c bs
def BlockLists.items (c : Ctx) : BlockLists → List Item
  | .nil => []
  | .cons bs rest => Blocks.items c bs ++ BlockLists.items c rest
end

mutual
/-- How deep blocks nest (rule 10). A block on its own is 1; each list,
quote or card adds 1 to what it holds. -/
def Block.depth : Block → Nat
  | .list items _ => 1 + BlockLists.depth items
  | .quote bs => 1 + Blocks.depth bs
  | .card bs => 1 + Blocks.depth bs
  | _ => 1
def Blocks.depth : Blocks → Nat
  | .nil => 0
  | .cons b bs => max (Block.depth b) (Blocks.depth bs)
def BlockLists.depth : BlockLists → Nat
  | .nil => 0
  | .cons bs rest => max (Blocks.depth bs) (BlockLists.depth rest)
end

/-! ### The page chrome the compiler adds -/

/-- The id of the main region, the skip link's target. Compiler-made. -/
def mainId : String := String.mk ['x', '-', 'm', 'a', 'i', 'n']

/-- The compiler's id for the leaf at position `k`. **modelled**: `x-`
followed by `k` letters `i`. A real compiler may spell its ids differently;
what the proofs use is that the ids start with `x-`, differ from `mainId`,
and differ from each other. -/
def cid (k : Nat) : String := String.mk ('x' :: '-' :: List.replicate k 'i')

def skipText : String := "Skip to main content"

def bodyCtx : Ctx := ⟨.text, .page, false⟩
def footCtx : Ctx := ⟨.muted, .page, false⟩

def navItems : List NavItem → List Item
  | [] => []
  | n :: rest => .link n.text n.href false :: .text n.text none .link .page :: navItems rest

/-- Everything before the main region: the skip link, the header with the
site's mark and name, and the navigation. **modelled**: the site name is
plain text, not a link. -/
def headItems (s : Site) : List Item :=
  [.link skipText (String.mk ('#' :: mainId.data)) false, .text skipText none .link .page]
  ++ imageItems s.mark ++ [.text s.name none .text .page] ++ navItems s.nav

/-- The footer a page gets: its own if it has one, otherwise the site's. -/
def Page.footerBlocks (s : Site) (pg : Page) : Blocks :=
  match pg.footer with
  | some f => f
  | none => s.footer

/-- What the author wrote for a page: its blocks, then its footer. -/
def contentItems (s : Site) (pg : Page) : List Item :=
  Blocks.items bodyCtx pg.blocks ++ Blocks.items footCtx (pg.footerBlocks s)

/-- Everything from the main region on: the `h1` made from the title, the
page's blocks, the footer. -/
def bodyItems (s : Site) (pg : Page) : List Item :=
  [.heading 1 pg.title none, .text pg.title none .text .page] ++ contentItems s pg

/-- Every leaf of a compiled page, in reading order. The main region's own
node sits between `headItems` and `bodyItems`; see `pageNodes`. -/
def pageItems (s : Site) (pg : Page) : List Item := headItems s ++ bodyItems s pg

/-! ## 4. The checker -/

/-- Characters that count as blank. LANGUAGE.md says "whitespace". This is
Lean's ASCII whitespace plus the other Unicode white-space characters and a
few characters that print nothing. A gap filled on the strict side; see
the notes. -/
def blankChars : List Nat :=
  [0x0B, 0x0C, 0x1C, 0x1D, 0x1E, 0x1F, 0x85, 0xA0, 0xAD, 0x034F, 0x061C, 0x115F, 0x1160,
   0x1680, 0x17B4, 0x17B5, 0x180E, 0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006,
   0x2007, 0x2008, 0x2009, 0x200A, 0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2028, 0x2029,
   0x202A, 0x202B, 0x202C, 0x202D, 0x202E, 0x202F, 0x205F, 0x2060, 0x2061, 0x2062, 0x2063,
   0x2064, 0x2066, 0x2067, 0x2068, 0x2069, 0x206A, 0x206B, 0x206C, 0x206D, 0x206E, 0x206F,
   0x2800, 0x3000, 0x3164, 0xFEFF, 0xFFA0]

/-- A character that is not blank. -/
def visible (c : Char) : Bool := !c.isWhitespace && !blankChars.contains c.toNat

/-- Rule 2's test: the string has a character that is not blank. -/
def hasInk (s : String) : Bool := s.data.any visible

/-- Starts with `x-`: the mark of a compiler id (rule 4). -/
def startsX (s : String) : Bool :=
  match s.data with
  | a :: b :: _ => a == 'x' && b == '-'
  | _ => false

def isLowerOrDigit (c : Char) : Bool := c.isLower || c.isDigit

/-- Rule 4: `^[a-z][a-z0-9-]*$`, and not starting `x-`. -/
def anchorOk (a : String) : Bool :=
  (match a.data with
    | c :: rest => c.isLower && rest.all fun d => isLowerOrDigit d || d == '-'
    | [] => false)
  && !startsX a

def anchorOptOk : Option String → Bool
  | some a => anchorOk a
  | none => true

/-- Rule 9: `^[a-z][a-z0-9_-]*$`. -/
def fieldNameOk (n : String) : Bool :=
  match n.data with
  | c :: rest => c.isLower && rest.all fun d => isLowerOrDigit d || d == '_' || d == '-'
  | [] => false

/-- Split a list of characters at each hyphen. -/
def splitDash : List Char → List (List Char)
  | [] => [[]]
  | c :: rest =>
    if c == '-' then [] :: splitDash rest
    else match splitDash rest with
      | seg :: segs => (c :: seg) :: segs
      | [] => [[c]]

/-- Rule 6: `^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$`. -/
def langOk (l : String) : Bool :=
  match splitDash l.data with
  | first :: rest =>
    decide (2 ≤ first.length) && decide (first.length ≤ 3) && first.all Char.isAlpha
    && rest.all fun seg =>
      decide (2 ≤ seg.length) && decide (seg.length ≤ 8) && seg.all Char.isAlphanum
  | [] => false

def langOptOk : Option String → Bool
  | some l => langOk l
  | none => true

def noDotDot : List Char → Bool
  | [] => true
  | a :: rest =>
    (match rest with
      | b :: _ => !(a == '.' && b == '.')
      | [] => true)
    && noDotDot rest

/-- Rule 11: starts with `/`, only `a-z 0-9 - _ . /`, no `..`. -/
def pathOk (p : String) : Bool :=
  (match p.data with
    | c :: _ => c == '/'
    | [] => false)
  && (p.data.all fun c => isLowerOrDigit c || c == '-' || c == '_' || c == '.' || c == '/')
  && noDotDot p.data

/-- Rule 3: an `alt` with something in it, or `decorative`, never both and
never neither. Rule 11 for its `src`. -/
def imageOk (img : Image) : Bool :=
  pathOk img.src &&
  match img.alt, img.decorative with
  | some a, false => hasInk a
  | none, true => true
  | _, _ => false

def startsWith (p : String) (s : String) : Bool := p.data.isPrefixOf s.data

/-- Rule 5: the allowed forms of `href`. `anchors` are the page's own. -/
def hrefOk (anchors : List String) (h : String) : Bool :=
  startsWith "https://" h || startsWith "http://" h || startsWith "mailto:" h
  || startsWith "tel:" h || startsWith "/" h
  || match h.data with
    | c :: rest => c == '#' && anchors.contains (String.mk rest)
    | [] => false

/-- The rules that look at one leaf: 2 (no blank names), 3 (images),
4 (the shape of an anchor), 6 (the shape of a language), 9 (field names),
and a gap filled: no link inside a link. -/
def itemOk : Item → Bool
  | .text _ lang _ _ => langOptOk lang
  | .heading _ name anchor => hasInk name && anchorOptOk anchor
  | .link name _ nested => hasInk name && !nested
  | .image img => imageOk img
  | .field _ label name _ _ => hasInk label && fieldNameOk name
  | .legend label _ _ => hasInk label
  | .radio _ name option _ _ => hasInk option && fieldNameOk name
  | .submit text => hasInk text
  | .formStart _ => true

/-- The author anchor a leaf carries, if any. Only headings can. -/
def itemAnchor : Item → Option String
  | .heading _ _ anchor => anchor
  | _ => none

/-- The author anchors on a page, in order. -/
def anchorsOf (items : List Item) : List String := items.filterMap itemAnchor

/-- No string appears twice. -/
def nodupB : List String → Bool
  | [] => true
  | a :: l => !decide (a ∈ l) && nodupB l

/-- The target a leaf points at, if it has one. -/
def itemHref : Item → Option String
  | .link _ href _ => some href
  | .formStart action => some action
  | _ => none

def itemHrefOk (anchors : List String) (it : Item) : Bool :=
  match itemHref it with
  | some h => hrefOk anchors h
  | none => true

/-- Author headings are level 2, 3 or 4. -/
def itemLevelOk : Item → Bool
  | .heading level _ _ => level == 2 || level == 3 || level == 4
  | _ => true

/-- The checker for one page of a site. -/
def pageOk (s : Site) (pg : Page) : Bool :=
  (pageItems s pg).all itemOk
  && nodupB (anchorsOf (pageItems s pg))
  && (navItems s.nav ++ contentItems s pg).all (itemHrefOk (anchorsOf (pageItems s pg)))
  && (contentItems s pg).all itemLevelOk
  && pathOk pg.path
  && langOptOk pg.lang
  && decide (Blocks.depth pg.blocks ≤ 6)
  && decide (Blocks.depth (pg.footerBlocks s) ≤ 6)

/-- The site's own parts, checked even if no page uses them: the header and
navigation leaves, and the site footer's leaves and depth. A link to an
`#anchor` in them is checked on each page it appears on, by `pageOk`. -/
def sitePartsOk (s : Site) : Bool :=
  (headItems s ++ Blocks.items footCtx s.footer).all itemOk
  && (Blocks.items footCtx s.footer).all itemLevelOk
  && decide (Blocks.depth s.footer ≤ 6)

/-- **The checker.** A site is accepted when its language is well formed,
every page passes, and its own parts pass. -/
def ok (s : Site) : Bool := langOk s.lang && s.pages.all (pageOk s) && sitePartsOk s

/-! ## 5. The models -/

/-- The accessibility-tree role of a single-control field. -/
def roleOf : InputKind → String
  | .checkbox => "checkbox"
  | _ => "textbox"

/-- The nodes a leaf at position `k` puts in the accessibility tree.
**modelled**:

* a field or a radio button is two nodes: its label, carrying the compiler
  id `cid k`, and the control, named by reference to that id. In HTML the
  reference runs the other way (`label for`); either way the name depends
  on the id resolving to the right element;
* a decorative image is a node with no role, name or text (it is not
  exposed as an image); `pageHNodes` marks it hidden;
* a link, a button, a heading and an image carry their names themselves.
-/
def itemNodes (k : Nat) : Item → List Model.Node
  | .text s _ _ _ => [⟨none, none, none, none, some s, false, false⟩]
  | .heading _ name anchor => [⟨some "heading", some name, none, anchor, none, false, false⟩]
  | .link name _ _ => [⟨some "link", some name, none, none, none, true, true⟩]
  | .image img =>
    if img.decorative then [⟨none, none, none, none, none, false, false⟩]
    else [⟨some "img", img.alt, none, none, none, false, false⟩]
  | .field kind label _ _ _ =>
    [⟨none, none, none, some (cid k), some label, false, false⟩,
     ⟨some (roleOf kind), none, some (cid k), none, none, true, true⟩]
  | .legend label _ _ => [⟨none, none, none, none, some label, false, false⟩]
  | .radio _ _ option _ _ =>
    [⟨none, none, none, some (cid k), some option, false, false⟩,
     ⟨some "radio", none, some (cid k), none, none, true, true⟩]
  | .submit text => [⟨some "button", some text, none, none, none, true, true⟩]
  | .formStart _ => []

/-- Is this leaf hidden from assistive technology? Only a decorative image
(rule 7). -/
def itemHidden : Item → Bool
  | .image img => img.decorative
  | _ => false

def itemHNodes (k : Nat) (it : Item) : List Compose.HNode :=
  (itemNodes k it).map fun n => ⟨n, itemHidden it⟩

/-- The leaf's text, as the language model sees it: whether it has text
and the language the author declared on it. **modelled**: `contentLang`,
the language the text is really in, is set to the declared language. That
is an assumption, not something a checker can know. -/
def itemLNodes (pageLang : String) : Item → List Compose.LNode
  | .text _ (some l) _ _ => [⟨true, some l, some l⟩]
  | .text _ none _ _ => [⟨true, none, some pageLang⟩]
  | .heading _ _ _ => []
  | .link _ _ _ => []
  | .image img => if img.decorative then [] else [⟨true, none, some pageLang⟩]
  | .field _ _ _ _ _ => [⟨true, none, some pageLang⟩]
  | .legend _ _ _ => [⟨true, none, some pageLang⟩]
  | .radio _ _ _ _ _ => [⟨true, none, some pageLang⟩]
  | .submit _ => [⟨true, none, some pageLang⟩]
  | .formStart _ => []

/-- The colours the stylesheet gives the text of a leaf: a text role and a
background role. A field is its label and the text typed into it; a button
is its text on the surface colour. **modelled** -/
def itemRuns : Item → List (TextRole × BgRole)
  | .text _ _ fg bg => [(fg, bg)]
  | .field _ _ _ fg bg => [(fg, bg), (.text, .surface)]
  | .legend _ fg bg => [(fg, bg)]
  | .radio _ _ _ fg bg => [(fg, bg)]
  | .submit _ => [(.text, .surface)]
  | _ => []

/-- Lay leaves out in order, numbering them from `k`. -/
def flatFrom {α : Type} (f : Nat → Item → List α) : Nat → List Item → List α
  | _, [] => []
  | k, it :: rest => f k it ++ flatFrom f (k + 1) rest

/-- A compiled page: the head leaves, the main region, the body leaves. -/
def assemble {α : Type} (f : Nat → Item → List α) (mid : α) (s : Site) (pg : Page) : List α :=
  flatFrom f 1 (headItems s) ++ mid :: flatFrom f (1 + (headItems s).length) (bodyItems s pg)

/-- The main region's node. It carries `mainId`, the skip link's target. -/
def mainNode : Model.Node := ⟨some "main", none, none, some mainId, none, false, false⟩

/-- **The names-and-roles model of a page** (`Model.Page`). -/
def pageNodes (s : Site) (pg : Page) : Model.Page := assemble itemNodes mainNode s pg

/-- **The hidden-node model of a page** (`Compose.HPage`). -/
def pageHNodes (s : Site) (pg : Page) : Compose.HPage :=
  assemble itemHNodes ⟨mainNode, false⟩ s pg

/-- The language a page is in: its own, otherwise the site's. -/
def Page.langOf (s : Site) (pg : Page) : String := pg.lang.getD s.lang

/-- **The language model of a page** (`Compose.LPage`). -/
def pageLPage (s : Site) (pg : Page) : Compose.LPage :=
  ⟨some (pg.langOf s), flatFrom (fun _ => itemLNodes (pg.langOf s)) 1 (pageItems s pg)⟩

/-- **The colour model of a page**: the role pair of every piece of text. -/
def pageRuns (s : Site) (pg : Page) : List (TextRole × BgRole) :=
  flatFrom (fun _ => itemRuns) 1 (pageItems s pg)

/-- The colours a text role can show in: a link is either unvisited or
visited. -/
def roleStates : TextRole → List TextRole
  | .link => [.link, .visited]
  | r => [r]

/-! ## 6. Lemmas -/

theorem mem_flatFrom {α : Type} (f : Nat → Item → List α) :
    ∀ (items : List Item) (k : Nat) (x : α), x ∈ flatFrom f k items →
      ∃ j it, it ∈ items ∧ x ∈ f j it ∧ ∀ y, y ∈ f j it → y ∈ flatFrom f k items
  | [], _, _, h => by simp [flatFrom] at h
  | it :: rest, k, x, h => by
    simp only [flatFrom, List.mem_append] at h
    cases h with
    | inl h =>
      exact ⟨k, it, List.mem_cons_self .., h, fun y hy => by
        simp only [flatFrom, List.mem_append]; exact Or.inl hy⟩
    | inr h =>
      obtain ⟨j, it', hit, hx, hall⟩ := mem_flatFrom f rest (k + 1) x h
      exact ⟨j, it', List.mem_cons_of_mem _ hit, hx, fun y hy => by
        simp only [flatFrom, List.mem_append]; exact Or.inr (hall y hy)⟩

/-- Laying out two lists of leaves one after the other is laying out the first, then the second numbered on from where the first stopped. -/
theorem flatFrom_append {α : Type} (f : Nat → Item → List α) :
    ∀ (a b : List Item) (k : Nat),
      flatFrom f k (a ++ b) = flatFrom f k a ++ flatFrom f (k + a.length) b
  | [], b, k => by simp [flatFrom]
  | it :: a, b, k => by
    simp only [List.cons_append, flatFrom, List.length_cons, List.append_assoc]
    rw [flatFrom_append f a b (k + 1)]
    have e : k + 1 + a.length = k + (a.length + 1) := by omega
    rw [e]

/-- Everything on an assembled page is the main region, or comes from one
of the page's leaves. -/
theorem mem_assemble {α : Type} (f : Nat → Item → List α) (mid : α) (s : Site) (pg : Page)
    (x : α) (h : x ∈ assemble f mid s pg) :
    x = mid ∨ ∃ j it, it ∈ pageItems s pg ∧ x ∈ f j it ∧
      ∀ y, y ∈ f j it → y ∈ assemble f mid s pg := by
  simp only [assemble, List.mem_append, List.mem_cons] at h
  rcases h with h | h | h
  · obtain ⟨j, it, hit, hx, hall⟩ := mem_flatFrom f _ _ x h
    refine Or.inr ⟨j, it, ?_, hx, fun y hy => ?_⟩
    · simp only [pageItems, List.mem_append]; exact Or.inl hit
    · simp only [assemble, List.mem_append, List.mem_cons]; exact Or.inl (hall y hy)
  · exact Or.inl h
  · obtain ⟨j, it, hit, hx, hall⟩ := mem_flatFrom f _ _ x h
    refine Or.inr ⟨j, it, ?_, hx, fun y hy => ?_⟩
    · simp only [pageItems, List.mem_append]; exact Or.inr hit
    · simp only [assemble, List.mem_append, List.mem_cons]; exact Or.inr (Or.inr (hall y hy))

/-- If the checker accepts a site, each of its pages passes `pageOk`. -/
theorem ok_page (s : Site) (h : ok s = true) (pg : Page) (hpg : pg ∈ s.pages) :
    pageOk s pg = true := by
  simp only [ok, Bool.and_eq_true, List.all_eq_true] at h
  exact h.1.2 pg hpg

/-- On a page that passes `pageOk`, every leaf passes `itemOk`. -/
theorem pageOk_items (s : Site) (pg : Page) (h : pageOk s pg = true) :
    ∀ it, it ∈ pageItems s pg → itemOk it = true := by
  simp only [pageOk, Bool.and_eq_true, List.all_eq_true] at h
  exact h.1.1.1.1.1.1.1

/-- On a page that passes `pageOk`, the anchor list passes `nodupB`. -/
theorem pageOk_anchors (s : Site) (pg : Page) (h : pageOk s pg = true) :
    nodupB (anchorsOf (pageItems s pg)) = true := by
  simp only [pageOk, Bool.and_eq_true] at h
  exact h.1.1.1.1.1.1.2

/-- On a page that passes `pageOk`, the page's own language, if it has one, has the shape of rule 6. -/
theorem pageOk_lang (s : Site) (pg : Page) (h : pageOk s pg = true) :
    langOptOk pg.lang = true := by
  simp only [pageOk, Bool.and_eq_true] at h
  exact h.1.1.2

/-- If `nodupB` says yes, the strings are pairwise distinct. -/
theorem nodupB_sound : ∀ l : List String, nodupB l = true → l.Nodup
  | [], _ => List.nodup_nil
  | a :: l, h => by
    simp only [nodupB, Bool.and_eq_true, Bool.not_eq_true', decide_eq_false_iff_not] at h
    exact List.nodup_cons.mpr ⟨h.1, nodupB_sound l h.2⟩

/-- The checker's non-blank test is at least as strict as `Model.nonBlank`. -/
theorem hasInk_nonBlank (s : String) (h : hasInk s = true) :
    Model.nonBlank (some s) = true := by
  unfold hasInk at h
  rw [List.any_eq_true] at h
  obtain ⟨c, hc, hv⟩ := h
  have hne : s ≠ "" := by
    intro e
    subst e
    simp at hc
  have hw : c.isWhitespace = false := by
    simp only [visible, Bool.and_eq_true, Bool.not_eq_true'] at hv
    exact hv.1
  simp only [Model.nonBlank, Model.nonEmpty, Bool.and_eq_true, decide_eq_true_eq,
    List.any_eq_true]
  exact ⟨hne, c, hc, by simp [hw]⟩

/-- Every compiler leaf id starts `x-`. -/
theorem startsX_cid (j : Nat) : startsX (cid j) = true := rfl

/-- Compiler leaf ids for different positions are different strings. -/
theorem cid_inj (a b : Nat) (h : cid a = cid b) : a = b := by
  have h2 := congrArg (fun s => s.data.length) h
  simpa [cid] using h2

/-- The main region's id is not a compiler leaf id. -/
theorem mainId_ne_cid (j : Nat) : mainId ≠ cid j := by
  intro h
  have hm : 'm' ∈ mainId.data := by decide
  rw [h] at hm
  simp [cid] at hm

/-- An anchor the checker accepts does not start `x-`. -/
theorem anchorOk_not_x (a : String) (h : anchorOk a = true) : startsX a = false := by
  simp only [anchorOk, Bool.and_eq_true, Bool.not_eq_true'] at h
  exact h.2

/-! ## 7. Names and roles (T2) -/

/-- On a leaf the checker accepts, a node whose id is a compiler leaf id is
a label with something in it. -/
theorem item_label_text (j k : Nat) (it : Item) (hok : itemOk it = true) (m : Model.Node)
    (hm : m ∈ itemNodes k it) (hid : m.domId = some (cid j)) :
    Model.nonBlank m.text = true := by
  cases it with
  | text s lang fg bg =>
    simp only [itemNodes, List.mem_singleton] at hm
    subst hm
    simp at hid
  | heading level name anchor =>
    simp only [itemNodes, List.mem_singleton] at hm
    subst hm
    simp only at hid
    subst hid
    simp only [itemOk, anchorOptOk, Bool.and_eq_true] at hok
    have := anchorOk_not_x _ hok.2
    rw [startsX_cid] at this
    simp at this
  | link name href nested =>
    simp only [itemNodes, List.mem_singleton] at hm
    subst hm
    simp at hid
  | image img =>
    simp only [itemNodes] at hm
    split at hm <;> (simp only [List.mem_singleton] at hm; subst hm; simp at hid)
  | field kind label name fg bg =>
    simp only [itemNodes, List.mem_cons, List.mem_singleton, List.not_mem_nil, or_false] at hm
    simp only [itemOk, Bool.and_eq_true] at hok
    rcases hm with hm | hm
    · subst hm
      exact hasInk_nonBlank _ hok.1
    · subst hm
      simp at hid
  | legend label fg bg =>
    simp only [itemNodes, List.mem_singleton] at hm
    subst hm
    simp at hid
  | radio first name option fg bg =>
    simp only [itemNodes, List.mem_cons, List.mem_singleton, List.not_mem_nil, or_false] at hm
    simp only [itemOk, Bool.and_eq_true] at hok
    rcases hm with hm | hm
    · subst hm
      exact hasInk_nonBlank _ hok.1
    · subst hm
      simp at hid
  | submit text =>
    simp only [itemNodes, List.mem_singleton] at hm
    subst hm
    simp at hid
  | formStart action =>
    simp [itemNodes] at hm

/-- On an accepted page, any node whose id is a compiler leaf id is a label
with something in it. -/
theorem page_label_text (s : Site) (pg : Page)
    (hall : ∀ it, it ∈ pageItems s pg → itemOk it = true) :
    ∀ m, m ∈ pageNodes s pg → ∀ j, m.domId = some (cid j) →
      Model.nonBlank m.text = true := by
  intro m hm j hid
  rcases mem_assemble itemNodes mainNode s pg m hm with h | ⟨k, it, hit, hx, _⟩
  · subst h
    simp only [mainNode, Option.some.injEq] at hid
    exact absurd hid (mainId_ne_cid j)
  · exact item_label_text j k it (hall it hit) m hx hid

/-- If some node of the page carries the id `r`, and every node carrying
`r` has non-blank text, then looking `r` up gives non-blank text. -/
theorem lookup_label (p : Model.Page) (r : String) (lbl : Model.Node)
    (hmem : lbl ∈ p) (hid : lbl.domId = some r)
    (hB : ∀ m, m ∈ p → m.domId = some r → Model.nonBlank m.text = true) :
    Model.nonBlank ((Model.lookup p r).bind (·.text)) = true := by
  unfold Model.lookup
  cases hf : p.find? (fun m => m.domId == some r) with
  | none =>
    rw [List.find?_eq_none] at hf
    have := hf lbl hmem
    simp [hid] at this
  | some m =>
    have h1 := List.find?_some hf
    have h2 := List.mem_of_find?_eq_some hf
    have h3 : m.domId = some r := by simpa using h1
    simpa using hB m h2 h3

/-- `link` is in `Model.widgetRoles`. -/
theorem link_is_widget : Model.widgetRoles.contains "link" = true := by decide +kernel
/-- `button` is in `Model.widgetRoles`. -/
theorem button_is_widget : Model.widgetRoles.contains "button" = true := by decide +kernel
/-- `radio` is in `Model.widgetRoles`. -/
theorem radio_is_widget : Model.widgetRoles.contains "radio" = true := by decide +kernel
/-- The role of every single-control field is in `Model.widgetRoles`. -/
theorem roleOf_is_widget (kind : InputKind) :
    Model.widgetRoles.contains (roleOf kind) = true := by
  cases kind <;> decide +kernel

/-- One node of an accepted leaf passes the strict name-and-role test, when
names are looked up in a page `p` that holds the leaf's nodes and in which
compiler leaf ids only ever sit on non-blank labels. -/
theorem item_strict (p : Model.Page) (k : Nat) (it : Item) (hok : itemOk it = true)
    (hsub : ∀ y, y ∈ itemNodes k it → y ∈ p)
    (hB : ∀ m, m ∈ p → ∀ j, m.domId = some (cid j) → Model.nonBlank m.text = true)
    (n : Model.Node) (hn : n ∈ itemNodes k it) :
    (!n.isComponent || (Model.nonBlank (Model.nameIn p n) && n.hasWidgetRole)) = true := by
  cases it with
  | text s lang fg bg =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    rfl
  | heading level name anchor =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    rfl
  | link name href nested =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    simp only [itemOk, Bool.and_eq_true] at hok
    simp only [Model.Node.isComponent, Model.nameIn, Model.Node.hasWidgetRole,
      hasInk_nonBlank _ hok.1, link_is_widget, Bool.not_true, Bool.false_or, Bool.and_self]
  | image img =>
    simp only [itemNodes] at hn
    split at hn <;> (simp only [List.mem_singleton] at hn; subst hn; rfl)
  | field kind label name fg bg =>
    simp only [itemOk, Bool.and_eq_true] at hok
    have hlbl : Model.nonBlank ((Model.lookup p (cid k)).bind (·.text)) = true :=
      lookup_label p (cid k) ⟨none, none, none, some (cid k), some label, false, false⟩
        (hsub _ (by simp [itemNodes])) rfl (fun m hm hid => hB m hm k hid)
    simp only [itemNodes, List.mem_cons, List.mem_singleton, List.not_mem_nil, or_false] at hn
    rcases hn with hn | hn
    · subst hn
      rfl
    · subst hn
      simp only [Model.Node.isComponent, Model.nameIn, Model.Node.hasWidgetRole, hlbl,
        roleOf_is_widget, Bool.not_true, Bool.false_or, Bool.and_self]
  | legend label fg bg =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    rfl
  | radio first name option fg bg =>
    simp only [itemOk, Bool.and_eq_true] at hok
    have hlbl : Model.nonBlank ((Model.lookup p (cid k)).bind (·.text)) = true :=
      lookup_label p (cid k) ⟨none, none, none, some (cid k), some option, false, false⟩
        (hsub _ (by simp [itemNodes])) rfl (fun m hm hid => hB m hm k hid)
    simp only [itemNodes, List.mem_cons, List.mem_singleton, List.not_mem_nil, or_false] at hn
    rcases hn with hn | hn
    · subst hn
      rfl
    · subst hn
      simp only [Model.Node.isComponent, Model.nameIn, Model.Node.hasWidgetRole, hlbl,
        radio_is_widget, Bool.not_true, Bool.false_or, Bool.and_self]
  | submit text =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    simp only [itemOk] at hok
    simp only [Model.Node.isComponent, Model.nameIn, Model.Node.hasWidgetRole,
      hasInk_nonBlank _ hok, button_is_widget, Bool.not_true, Bool.false_or, Bool.and_self]
  | formStart action =>
    simp [itemNodes] at hn

/-- **T2. Proved, for every site.** If the checker accepts a site, then for
every page of it, `Model.namesAndRolesStrict` holds of `pageNodes`: every
node the model marks interactive (each link, each field control, each radio
button, each submit button, the skip link and the navigation links) has a
computed name with a character that is not ASCII whitespace, and a role in
`Model.widgetRoles`. A field's name is computed by looking its label's id
up in the whole page, as `Model.nameIn` does.

It is about the model `pageNodes`, not about HTML or a browser. It does
not say the name is meaningful, or that it equals the string a browser
would compute. -/
theorem t2_names_and_roles (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages → Model.namesAndRolesStrict (pageNodes s pg) = true := by
  intro pg hpg
  have hall := pageOk_items s pg (ok_page s h pg hpg)
  have hB := page_label_text s pg hall
  simp only [Model.namesAndRolesStrict, List.all_eq_true]
  intro n hn
  rcases mem_assemble itemNodes mainNode s pg n hn with hmain | ⟨j, it, hit, hx, hsub⟩
  · subst hmain
    rfl
  · exact item_strict (pageNodes s pg) j it (hall it hit) hsub hB n hx

/-! ## 8. Ids (T3) -/

/-- The ids on a page, in document order. -/
def idsOf (p : Model.Page) : List String := p.filterMap (·.domId)

/-- What ids an accepted leaf at position `k` puts on the page: none; or
its compiler id; or its author anchor, which does not start `x-`. -/
theorem item_ids (k : Nat) (it : Item) (hok : itemOk it = true) :
    (idsOf (itemNodes k it) = [] ∧ itemAnchor it = none)
    ∨ (idsOf (itemNodes k it) = [cid k] ∧ itemAnchor it = none)
    ∨ (∃ a, idsOf (itemNodes k it) = [a] ∧ itemAnchor it = some a ∧ startsX a = false) := by
  cases it with
  | text s lang fg bg => exact Or.inl ⟨rfl, rfl⟩
  | heading level name anchor =>
    cases anchor with
    | none => exact Or.inl ⟨rfl, rfl⟩
    | some a =>
      simp only [itemOk, anchorOptOk, Bool.and_eq_true] at hok
      exact Or.inr (Or.inr ⟨a, rfl, rfl, anchorOk_not_x a hok.2⟩)
  | link name href nested => exact Or.inl ⟨rfl, rfl⟩
  | image img =>
    refine Or.inl ⟨?_, rfl⟩
    simp only [itemNodes]
    split <;> rfl
  | field kind label name fg bg => exact Or.inr (Or.inl ⟨rfl, rfl⟩)
  | legend label fg bg => exact Or.inl ⟨rfl, rfl⟩
  | radio first name option fg bg => exact Or.inr (Or.inl ⟨rfl, rfl⟩)
  | submit text => exact Or.inl ⟨rfl, rfl⟩
  | formStart action => exact Or.inl ⟨rfl, rfl⟩

/-- For accepted leaves with distinct anchors, laid out from position `k`:
the ids are pairwise distinct, and each is an author anchor that does not
start `x-`, or the compiler id of a position from `k` on. -/
theorem ids_flat : ∀ (items : List Item) (k : Nat),
    (∀ it, it ∈ items → itemOk it = true) → (anchorsOf items).Nodup →
    (idsOf (flatFrom itemNodes k items)).Nodup ∧
    ∀ x, x ∈ idsOf (flatFrom itemNodes k items) →
      (x ∈ anchorsOf items ∧ startsX x = false) ∨ ∃ j, k ≤ j ∧ x = cid j
  | [], _, _, _ => by
    refine ⟨List.nodup_nil, ?_⟩
    intro x hx
    simp [flatFrom, idsOf] at hx
  | it :: rest, k, hok, hnd => by
    have hokit := hok it (List.mem_cons_self ..)
    have hokrest : ∀ it', it' ∈ rest → itemOk it' = true :=
      fun it' h' => hok it' (List.mem_cons_of_mem _ h')
    have hsplit : idsOf (flatFrom itemNodes k (it :: rest))
        = idsOf (itemNodes k it) ++ idsOf (flatFrom itemNodes (k + 1) rest) := by
      simp only [flatFrom, idsOf, List.filterMap_append]
    rw [hsplit]
    rcases item_ids k it hokit with ⟨hids, hanc⟩ | ⟨hids, hanc⟩ | ⟨a, hids, hanc, hax⟩
    · have hanch : anchorsOf (it :: rest) = anchorsOf rest := by
        simp only [anchorsOf, List.filterMap_cons, hanc]
      rw [hanch] at hnd ⊢
      obtain ⟨ih1, ih2⟩ := ids_flat rest (k + 1) hokrest hnd
      rw [hids, List.nil_append]
      refine ⟨ih1, ?_⟩
      intro x hx
      rcases ih2 x hx with h | ⟨j, hj, hxj⟩
      · exact Or.inl h
      · exact Or.inr ⟨j, by omega, hxj⟩
    · have hanch : anchorsOf (it :: rest) = anchorsOf rest := by
        simp only [anchorsOf, List.filterMap_cons, hanc]
      rw [hanch] at hnd ⊢
      obtain ⟨ih1, ih2⟩ := ids_flat rest (k + 1) hokrest hnd
      rw [hids, List.singleton_append]
      refine ⟨List.nodup_cons.mpr ⟨?_, ih1⟩, ?_⟩
      · intro hmem
        rcases ih2 (cid k) hmem with ⟨_, hx⟩ | ⟨j, hj, hxj⟩
        · rw [startsX_cid] at hx
          simp at hx
        · have := cid_inj k j hxj
          omega
      · intro x hx
        rcases List.mem_cons.mp hx with hx | hx
        · exact Or.inr ⟨k, Nat.le_refl k, hx⟩
        · rcases ih2 x hx with h | ⟨j, hj, hxj⟩
          · exact Or.inl h
          · exact Or.inr ⟨j, by omega, hxj⟩
    · have hanch : anchorsOf (it :: rest) = a :: anchorsOf rest := by
        simp only [anchorsOf, List.filterMap_cons, hanc]
      rw [hanch] at hnd ⊢
      obtain ⟨hanot, hndrest⟩ := List.nodup_cons.mp hnd
      obtain ⟨ih1, ih2⟩ := ids_flat rest (k + 1) hokrest hndrest
      rw [hids, List.singleton_append]
      refine ⟨List.nodup_cons.mpr ⟨?_, ih1⟩, ?_⟩
      · intro hmem
        rcases ih2 a hmem with ⟨hin, _⟩ | ⟨j, _, hxj⟩
        · exact hanot hin
        · rw [hxj, startsX_cid] at hax
          simp at hax
      · intro x hx
        rcases List.mem_cons.mp hx with hx | hx
        · subst hx
          exact Or.inl ⟨List.mem_cons_self .., hax⟩
        · rcases ih2 x hx with ⟨hin, hxx⟩ | ⟨j, hj, hxj⟩
          · exact Or.inl ⟨List.mem_cons_of_mem _ hin, hxx⟩
          · exact Or.inr ⟨j, by omega, hxj⟩

/-- The main region's id starts `x-`. -/
theorem startsX_mainId : startsX mainId = true := rfl

/-- **T3. Proved, for every site.** If the checker accepts a site, then on
every page of it the ids carried by the nodes of `pageNodes` are pairwise
distinct. Those ids are: the main region's id, every author anchor, and
the compiler's id for every field and radio button.

It is about the model's ids. The model's compiler ids are `x-` followed by
a run of the letter `i`; a real compiler's ids are spelt differently, and
whether they are distinct is tested, not proved. -/
theorem t3_ids_distinct (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages → (idsOf (pageNodes s pg)).Nodup := by
  intro pg hpg
  have hpok := ok_page s h pg hpg
  have hall := pageOk_items s pg hpok
  have hnd := nodupB_sound _ (pageOk_anchors s pg hpok)
  obtain ⟨h1, h2⟩ := ids_flat (pageItems s pg) 1 hall hnd
  have hflat : flatFrom itemNodes 1 (pageItems s pg)
      = flatFrom itemNodes 1 (headItems s)
        ++ flatFrom itemNodes (1 + (headItems s).length) (bodyItems s pg) := by
    simp only [pageItems]
    exact flatFrom_append itemNodes (headItems s) (bodyItems s pg) 1
  rw [hflat] at h1 h2
  have hshape : idsOf (pageNodes s pg)
      = idsOf (flatFrom itemNodes 1 (headItems s))
        ++ mainId :: idsOf (flatFrom itemNodes (1 + (headItems s).length) (bodyItems s pg)) := by
    simp only [pageNodes, assemble, idsOf, List.filterMap_append, List.filterMap_cons, mainNode]
  rw [hshape]
  simp only [idsOf, List.filterMap_append] at h1 h2
  simp only [idsOf]
  unfold List.Nodup
  rw [List.pairwise_middle (fun hxy => Ne.symm hxy)]
  refine List.nodup_cons.mpr ⟨?_, h1⟩
  intro hmem
  rcases h2 mainId hmem with ⟨_, hx⟩ | ⟨j, _, hxj⟩
  · rw [startsX_mainId] at hx
    simp at hx
  · exact mainId_ne_cid j hxj

/-! ## 9. Text alternatives (T7) -/

theorem roleOf_not_img (kind : InputKind) : (some (roleOf kind) == some "img") = false := by
  cases kind <;> decide

/-- One node of an accepted leaf passes the text-alternative test. -/
theorem item_alt (p : Model.Page) (k : Nat) (it : Item) (hok : itemOk it = true)
    (n : Model.Node) (hn : n ∈ itemNodes k it) :
    (!n.isImage || Model.nonEmpty (Model.nameIn p n)) = true := by
  cases it with
  | text s lang fg bg =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    rfl
  | heading level name anchor =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    rfl
  | link name href nested =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    rfl
  | image img =>
    simp only [itemNodes] at hn
    split at hn
    · simp only [List.mem_singleton] at hn
      subst hn
      rfl
    · rename_i hdec
      simp only [List.mem_singleton] at hn
      subst hn
      simp only [itemOk, imageOk, Bool.and_eq_true] at hok
      have h2 := hok.2
      cases halt : img.alt with
      | none =>
        cases hd : img.decorative with
        | true => exact absurd hd hdec
        | false => simp [halt, hd] at h2
      | some a =>
        cases hd : img.decorative with
        | true => exact absurd hd hdec
        | false =>
          simp only [halt, hd] at h2
          have hnb := hasInk_nonBlank a h2
          have hne := Compose.nonBlank_nonEmpty _ hnb
          simp only [Model.Node.isImage, Model.nameIn, hne, Bool.or_true]
  | field kind label name fg bg =>
    simp only [itemNodes, List.mem_cons, List.mem_singleton, List.not_mem_nil, or_false] at hn
    rcases hn with hn | hn
    · subst hn
      rfl
    · subst hn
      simp only [Model.Node.isImage, roleOf_not_img, Bool.not_false, Bool.true_or]
  | legend label fg bg =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    rfl
  | radio first name option fg bg =>
    simp only [itemNodes, List.mem_cons, List.mem_singleton, List.not_mem_nil, or_false] at hn
    rcases hn with hn | hn
    · subst hn
      rfl
    · subst hn
      rfl
  | submit text =>
    simp only [itemNodes, List.mem_singleton] at hn
    subst hn
    rfl
  | formStart action =>
    simp [itemNodes] at hn

/-- **T7. Proved, for every site.** If the checker accepts a site, then for
every page of it, `Model.textAlternativesPresent` holds of `pageNodes`:
every node with role `img` has a non-empty computed name. In this model
the nodes with role `img` are exactly the images not marked decorative,
and the name is the `alt` the author wrote.

It does not say the alternative describes the picture. A decorative image
has no role in the model, so this theorem says nothing about it; see
`t7_images_alt_or_decorative`. -/
theorem t7_text_alternatives (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages → Model.textAlternativesPresent (pageNodes s pg) = true := by
  intro pg hpg
  have hall := pageOk_items s pg (ok_page s h pg hpg)
  simp only [Model.textAlternativesPresent, List.all_eq_true]
  intro n hn
  rcases mem_assemble itemNodes mainNode s pg n hn with hmain | ⟨j, it, hit, hx, _⟩
  · subst hmain
    rfl
  · exact item_alt (pageNodes s pg) j it (hall it hit) n hx

/-- **Proved, for every site.** If the checker accepts a site, every image
leaf on every page (in the content, the footer, inside a link, or the
site's mark) is exactly one of: marked decorative with no `alt`; or not
marked decorative, with an `alt` that has a character that is not blank.
This restates checker rule 3 for the leaves of `pageItems`. -/
theorem t7_images_alt_or_decorative (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages → ∀ img, Item.image img ∈ pageItems s pg →
      (img.decorative = true ∧ img.alt = none)
      ∨ (img.decorative = false ∧ ∃ a, img.alt = some a ∧ hasInk a = true) := by
  intro pg hpg img himg
  have hok := pageOk_items s pg (ok_page s h pg hpg) _ himg
  simp only [itemOk, imageOk, Bool.and_eq_true] at hok
  have h2 := hok.2
  cases halt : img.alt with
  | none =>
    cases hd : img.decorative with
    | true => exact Or.inl ⟨rfl, rfl⟩
    | false => simp [halt, hd] at h2
  | some a =>
    cases hd : img.decorative with
    | true => simp [halt, hd] at h2
    | false =>
      simp only [halt, hd] at h2
      exact Or.inr ⟨rfl, a, rfl, h2⟩

/-! ## 10. Nothing focusable is hidden (T4) -/

/-- **T4. Proved, for every site, accepted or not.** For every page,
`Compose.focusableNotHidden` holds of `pageHNodes`: no node is both hidden
from assistive technology and focusable. In this model the only hidden
nodes are decorative images, and the model makes no image focusable.

It holds without the checker because the language has no construct that
hides anything else (rule 7). It is about the model: it does not show that
a compiler emits nothing hidden, or that a style sheet hides nothing. -/
theorem t4_any_site (s : Site) (pg : Page) :
    Compose.focusableNotHidden (pageHNodes s pg) = true := by
  simp only [Compose.focusableNotHidden, List.all_eq_true]
  intro hn hmem
  rcases mem_assemble itemHNodes ⟨mainNode, false⟩ s pg hn hmem with hmain | ⟨j, it, _, hx, _⟩
  · subst hmain
    rfl
  · simp only [itemHNodes, List.mem_map] at hx
    obtain ⟨n, hnmem, rfl⟩ := hx
    cases it with
    | image img =>
      simp only [itemNodes] at hnmem
      split at hnmem <;> (simp only [List.mem_singleton] at hnmem; subst hnmem; simp)
    | text s lang fg bg => rfl
    | heading level name anchor => rfl
    | link name href nested => rfl
    | field kind label name fg bg => rfl
    | legend label fg bg => rfl
    | radio first name option fg bg => rfl
    | submit text => rfl
    | formStart action => rfl

/-- **T4, in the pre-registered form.** For every site the checker accepts
and every page of it, `Compose.focusableNotHidden (pageHNodes s pg)`. The
hypothesis is not needed; see `t4_any_site`. -/
theorem t4_focusable_not_hidden (s : Site) (_h : ok s = true) :
    ∀ pg, pg ∈ s.pages → Compose.focusableNotHidden (pageHNodes s pg) = true :=
  fun pg _ => t4_any_site s pg

/-! ## 11. Language (T5) -/

theorem page_lang_ok (s : Site) (h : ok s = true) (pg : Page) (hpg : pg ∈ s.pages) :
    langOk (pg.langOf s) = true := by
  have hl := pageOk_lang s pg (ok_page s h pg hpg)
  simp only [ok, Bool.and_eq_true] at h
  unfold Page.langOf
  cases hpl : pg.lang with
  | none => exact h.1.1
  | some l =>
    rw [hpl] at hl
    exact hl

/-- **T5. Proved, for every site.** If the checker accepts a site, then for
every page of it, in the language model `pageLPage`: the page has a
language, and it matches the pattern of rule 6; and every node that has
text is read in some language (its own if the author gave one, otherwise
the page's), and that language matches the pattern of rule 6.

It does not say that any declared language is the language the text is
really written in. -/
theorem t5_language (s : Site) (h : ok s = true) :
    ∀ pg, pg ∈ s.pages →
      (∃ l, (pageLPage s pg).lang = some l ∧ langOk l = true)
      ∧ ∀ n, n ∈ (pageLPage s pg).nodes → n.hasText = true →
          ∃ l, Compose.effLang (pageLPage s pg).lang n = some l ∧ langOk l = true := by
  intro pg hpg
  have hL := page_lang_ok s h pg hpg
  have hall := pageOk_items s pg (ok_page s h pg hpg)
  refine ⟨⟨pg.langOf s, rfl, hL⟩, ?_⟩
  intro n hn _
  simp only [pageLPage] at hn
  obtain ⟨j, it, hit, hx, _⟩ := mem_flatFrom _ _ _ n hn
  have hok := hall it hit
  cases it with
  | text t lang fg bg =>
    cases lang with
    | none =>
      simp only [itemLNodes, List.mem_singleton] at hx
      subst hx
      exact ⟨pg.langOf s, rfl, hL⟩
    | some l =>
      simp only [itemLNodes, List.mem_singleton] at hx
      subst hx
      simp only [itemOk, langOptOk] at hok
      exact ⟨l, rfl, hok⟩
  | heading level name anchor => simp [itemLNodes] at hx
  | link name href nested => simp [itemLNodes] at hx
  | image img =>
    simp only [itemLNodes] at hx
    split at hx
    · simp at hx
    · simp only [List.mem_singleton] at hx
      subst hx
      exact ⟨pg.langOf s, rfl, hL⟩
  | field kind label name fg bg =>
    simp only [itemLNodes, List.mem_singleton] at hx
    subst hx
    exact ⟨pg.langOf s, rfl, hL⟩
  | legend label fg bg =>
    simp only [itemLNodes, List.mem_singleton] at hx
    subst hx
    exact ⟨pg.langOf s, rfl, hL⟩
  | radio first name option fg bg =>
    simp only [itemLNodes, List.mem_singleton] at hx
    subst hx
    exact ⟨pg.langOf s, rfl, hL⟩
  | submit text =>
    simp only [itemLNodes, List.mem_singleton] at hx
    subst hx
    exact ⟨pg.langOf s, rfl, hL⟩
  | formStart action => simp [itemLNodes] at hx

/-- **Proved, for every site, accepted or not, and it says very little.**
`Compose.langsCorrect` holds of `pageLPage`. That predicate compares the
language each passage is read in with the language it is really written
in. The model *assumes* the second equals the first (see `itemLNodes`), so
this holds by construction. It is here only to show the existing predicate
is satisfied under that assumption; it is no evidence that any author's
declaration is right. -/
theorem t5_langsCorrect_if_declarations_true (s : Site) (pg : Page) :
    Compose.langsCorrect (pageLPage s pg) = true := by
  simp only [Compose.langsCorrect, List.all_eq_true, pageLPage]
  intro n hn
  obtain ⟨j, it, _, hx, _⟩ := mem_flatFrom _ _ _ n hn
  cases it with
  | text t lang fg bg =>
    cases lang with
    | none =>
      simp only [itemLNodes, List.mem_singleton] at hx
      subst hx
      simp [Compose.effLang]
    | some l =>
      simp only [itemLNodes, List.mem_singleton] at hx
      subst hx
      simp [Compose.effLang]
  | heading level name anchor => simp [itemLNodes] at hx
  | link name href nested => simp [itemLNodes] at hx
  | image img =>
    simp only [itemLNodes] at hx
    split at hx
    · simp at hx
    · simp only [List.mem_singleton] at hx
      subst hx
      simp [Compose.effLang]
  | field kind label name fg bg =>
    simp only [itemLNodes, List.mem_singleton] at hx
    subst hx
    simp [Compose.effLang]
  | legend label fg bg =>
    simp only [itemLNodes, List.mem_singleton] at hx
    subst hx
    simp [Compose.effLang]
  | radio first name option fg bg =>
    simp only [itemLNodes, List.mem_singleton] at hx
    subst hx
    simp [Compose.effLang]
  | submit text =>
    simp only [itemLNodes, List.mem_singleton] at hx
    subst hx
    simp [Compose.effLang]
  | formStart action => simp [itemLNodes] at hx

/-! ## 12. Keyboard (T6)

**The model, and what it assumes.** A page's tab stops are, in reading
order: every link (the skip link and navigation links included), every
single-control field, every submit button, and each group of radio buttons
counted once (browsers give a radio group one tab stop; moving between its
buttons with the arrow keys happens inside that stop and is not modelled).

Focus has one state for each tab stop, numbered from 1 in reading order,
and one more, state 0, for "outside the page": the browser's own
interface, where focus starts and where it goes after the last stop. Tab
moves to the next state and wraps round; Shift+Tab moves to the previous
state and wraps round; every other key leaves focus where it is. Each
state is its own component.

Assumed, not proved: that the browser's interface passes focus on rather
than keeping it; that no key but Tab and Shift+Tab moves focus (following
a link or sending a form leaves the page and is not modelled); that focus
order is reading order, which holds if nothing reorders it (rule 8 and the
stylesheet rules forbid `tabindex` and positioning). -/

/-- Does this leaf make a tab stop? -/
def isStop : Item → Bool
  | .link _ _ _ => true
  | .field _ _ _ _ _ => true
  | .radio first _ _ _ _ => first
  | .submit _ => true
  | _ => false

/-- The number of tab stops among some leaves. -/
def stops (items : List Item) : Nat := (items.filter isStop).length

def tabStep (m : Nat) (s : Nat) : Keyboard.Key → Nat
  | .tab => (s + 1) % (m + 1)
  | .shiftTab => (s + m) % (m + 1)
  | _ => s

/-- A ring of `m` tab stops plus the outside state 0. -/
def ringPage (m : Nat) : Keyboard.KeyPage := ⟨m + 1, fun s => s, tabStep m⟩

/-- **The keyboard model of a page** (`Keyboard.KeyPage`). -/
def pageKeys (s : Site) (pg : Page) : Keyboard.KeyPage := ringPage (stops (pageItems s pg))

/-- No key takes focus outside a ring's states. -/
theorem ring_valid (m : Nat) : Keyboard.Valid (ringPage m) := by
  intro s hs k _
  cases k
  · exact Nat.mod_lt _ (Nat.succ_pos m)
  · exact Nat.mod_lt _ (Nat.succ_pos m)
  all_goals exact hs

/-- In a ring with at least one tab stop, Tab always moves focus to a different state. -/
theorem ring_tab_moves (m s : Nat) (hm : 0 < m) (hs : s < m + 1) :
    (s + 1) % (m + 1) ≠ s := by
  by_cases h : s + 1 < m + 1
  · rw [Nat.mod_eq_of_lt h]
    omega
  · have e : s + 1 = m + 1 := by omega
    rw [e, Nat.mod_self]
    omega

/-- A ring with at least one tab stop has no keyboard trap. -/
theorem ring_no_trap (m : Nat) (hm : 0 < m) : Keyboard.NoKeyboardTrap (ringPage m) :=
  Keyboard.escape_certificate_sound (ringPage m) (Nat.succ_pos m) (ring_valid m)
    (fun _ => [.tab]) (fun s hs => ring_tab_moves m s hm hs)

/-- Pressing Tab `t` times from state `a` reaches state `a + t`, while that is still a state of the ring. -/
theorem ring_run_tabs (m : Nat) : ∀ (t a : Nat), a + t < m + 1 →
    Keyboard.run (ringPage m) a (List.replicate t .tab) = a + t
  | 0, _, _ => rfl
  | t + 1, a, h => by
    have hstep : (ringPage m).step a .tab = a + 1 := by
      show (a + 1) % (m + 1) = a + 1
      exact Nat.mod_eq_of_lt (by omega)
    simp only [List.replicate_succ, Keyboard.run, hstep]
    rw [ring_run_tabs m t (a + 1) (by omega)]
    omega

/-- Every state of a ring is reached by pressing Tab that many times. -/
theorem ring_all_reachable (m : Nat) : Keyboard.AllReachable (ringPage m) := by
  intro s hs
  refine ⟨List.replicate s .tab, ?_⟩
  have h := ring_run_tabs m s 0 (by simpa [ringPage] using hs)
  simpa using h

/-- Shift+Tab undoes Tab, from every state of a ring. -/
theorem ring_shiftTab_undoes_tab (m s : Nat) (hs : s < m + 1) :
    (ringPage m).step ((ringPage m).step s .tab) .shiftTab = s := by
  show ((s + 1) % (m + 1) + m) % (m + 1) = s
  by_cases h : s + 1 < m + 1
  · rw [Nat.mod_eq_of_lt h]
    have e : s + 1 + m = s + (m + 1) := by omega
    rw [e, Nat.add_mod_right]
    exact Nat.mod_eq_of_lt (by omega)
  · have e : s + 1 = m + 1 := by omega
    rw [e, Nat.mod_self, Nat.zero_add]
    rw [Nat.mod_eq_of_lt (by omega)]
    omega

/-- Every page has a tab stop: the skip link. -/
theorem stops_pos (s : Site) (pg : Page) : 0 < stops (pageItems s pg) := by
  simp [stops, pageItems, headItems, isStop, List.filter_cons]

/-- **T6. Proved, for every site, accepted or not.** For every page, the
keyboard model `pageKeys` satisfies `Keyboard.NoKeyboardTrap` (from any
state that keys can reach, some keys move focus to a different state) and
`Keyboard.AllReachable` (every state, so every tab stop, can be reached
from the start by keys).

This is a statement about a ring of states built from a count of the
page's tab stops. The ring shape is the model's assumption, set out above;
the theorem does not derive it from HTML or from a browser. -/
theorem t6_any_site (s : Site) (pg : Page) :
    Keyboard.NoKeyboardTrap (pageKeys s pg) ∧ Keyboard.AllReachable (pageKeys s pg) :=
  ⟨ring_no_trap _ (stops_pos s pg), ring_all_reachable _⟩

/-- **T6, in the pre-registered form.** For every site the checker accepts
and every page of it, the keyboard model has no trap and every state is
reachable. The hypothesis is not needed; see `t6_any_site`. -/
theorem t6_keyboard (s : Site) (_h : ok s = true) :
    ∀ pg, pg ∈ s.pages →
      Keyboard.NoKeyboardTrap (pageKeys s pg) ∧ Keyboard.AllReachable (pageKeys s pg) :=
  fun pg _ => t6_any_site s pg

/-! ## 13. Contrast for every piece of text (T1) -/

/-- The colour table of LANGUAGE.md written out again as numbers: for each
scheme, the eight text-and-background pairs. -/
def palettePairs : Scheme → List (Contrast.RGB × Contrast.RGB)
  | .light =>
    [(⟨26, 26, 26⟩, ⟨255, 255, 255⟩), (⟨26, 26, 26⟩, ⟨242, 242, 242⟩),
     (⟨69, 69, 69⟩, ⟨255, 255, 255⟩), (⟨69, 69, 69⟩, ⟨242, 242, 242⟩),
     (⟨11, 61, 145⟩, ⟨255, 255, 255⟩), (⟨11, 61, 145⟩, ⟨242, 242, 242⟩),
     (⟨91, 42, 134⟩, ⟨255, 255, 255⟩), (⟨91, 42, 134⟩, ⟨242, 242, 242⟩)]
  | .dark =>
    [(⟨242, 242, 242⟩, ⟨18, 18, 18⟩), (⟨242, 242, 242⟩, ⟨30, 30, 30⟩),
     (⟨200, 200, 200⟩, ⟨18, 18, 18⟩), (⟨200, 200, 200⟩, ⟨30, 30, 30⟩),
     (⟨168, 203, 255⟩, ⟨18, 18, 18⟩), (⟨168, 203, 255⟩, ⟨30, 30, 30⟩),
     (⟨220, 198, 248⟩, ⟨18, 18, 18⟩), (⟨220, 198, 248⟩, ⟨30, 30, 30⟩)]

/-- **Proved.** Each of the sixteen listed pairs passes at 4.5 to 1 and at
7 to 1. -/
theorem palettePairs_pass (sch : Scheme) :
    ∀ pr, pr ∈ palettePairs sch →
      Contrast.verdict pr.1 pr.2 9 2 = .pass ∧ Contrast.verdict pr.1 pr.2 7 1 = .pass := by
  cases sch <;> decide +kernel

/-- **T1, every piece of text is a palette pair. Proved, for every site,
accepted or not.** For every page, every piece of text in the colour model
`pageRuns`, each colour its text role can show in (a link is unvisited or
visited) and each scheme: the pair of text colour and background colour is
one of the eight listed in `palettePairs` for that scheme.

The colour model says which roles the stylesheet is meant to give each
leaf. That a real stylesheet does so is tested, not proved. -/
theorem t1_text_uses_palette (s : Site) (pg : Page) :
    ∀ run, run ∈ pageRuns s pg → ∀ role, role ∈ roleStates run.1 → ∀ sch : Scheme,
      (textColour sch role, bgColour sch run.2) ∈ palettePairs sch := by
  intro run _ role _ sch
  cases sch <;> cases role <;> cases run.2 <;> decide

/-- **T1. Proved, for every site, accepted or not.** For every page, every
piece of text in the colour model `pageRuns`, each colour its text role
can show in and each scheme: the decision procedure of `Contrast.lean`
gives `pass` at 4.5 to 1, and also at 7 to 1.

It is about the colours of the table, assigned by the model. It says
nothing about what a browser paints. -/
theorem t1_any_site (s : Site) (pg : Page) :
    ∀ run, run ∈ pageRuns s pg → ∀ role, role ∈ roleStates run.1 → ∀ sch : Scheme,
      Contrast.verdict (textColour sch role) (bgColour sch run.2) 9 2 = .pass
      ∧ Contrast.verdict (textColour sch role) (bgColour sch run.2) 7 1 = .pass :=
  fun run _ role _ sch => ⟨palette_passes_4_5 sch role run.2, palette_passes_7 sch role run.2⟩

/-- **T1, in the pre-registered form.** For every site the checker accepts
and every page of it, every piece of text in `pageRuns` passes at 4.5 to 1
in both schemes. The hypothesis is not needed; see `t1_any_site`. -/
theorem t1_contrast (s : Site) (_h : ok s = true) :
    ∀ pg, pg ∈ s.pages → ∀ run, run ∈ pageRuns s pg → ∀ role, role ∈ roleStates run.1 →
      ∀ sch : Scheme,
        Contrast.verdict (textColour sch role) (bgColour sch run.2) 9 2 = .pass :=
  fun pg _ run hrun role hrole sch => (t1_any_site s pg run hrun role hrole sch).1

/-- **Proved.** What the verdict means for true values: for any true
linearised channel values within the bounds of `Contrast.lean`'s tables,
the contrast ratio of every palette pair is at least 4.5 to 1. The
assumptions of `Contrast.pass_sound` carry over unchanged. -/
theorem palette_true_ratio (sch : Scheme) (t : TextRole) (b : BgRole) (m : Nat)
    (f : Nat → Nat) (hm : 0 < m) (hf : Contrast.Bounded m f) :
    Contrast.Meets (Contrast.weighM m f (textColour sch t))
      (Contrast.weighM m f (bgColour sch b)) 9 2 :=
  Contrast.pass_sound _ _ 9 2 m f hm hf (textColour_valid sch t) (bgColour_valid sch b)
    (palette_passes_4_5 sch t b)

/-! ## 14. The checker is not empty: examples

These are single sites, so they prove nothing about the language. They
are here to show that the checker accepts something with every kind of
leaf in it, and rejects the things the rules name. -/

def one (b : Block) : Blocks := .cons b .nil
def txt (s : String) : Inlines := .cons (.text s) .nil

def demoBlocks : Blocks :=
  .cons (.h 2 (txt "Hello") (some "hello"))
  (.cons (.p (.cons (.text "Go ") (.cons (.link (txt "back up") "#hello" none)
    (.cons (.span " s'il vous plaît" "fr") .nil))))
  (.cons (.card (one (.figure ⟨"/img/cat.png", some "A cat asleep", false, 40, 30⟩ (txt "Fig. 1"))))
  (.cons (.list (.cons (one (.p (txt "One"))) (.cons (one (.image ⟨"/img/dot.png", none, true, 4, 4⟩)) .nil)) false)
  (.cons (.table ⟨some (txt "Sizes"), [txt "Name", txt "Size"], [[txt "A", txt "1"]]⟩)
  (one (.form ⟨"/send", .post,
    [.input .email "Email" "email" true, .radio "Colour" "colour" ["Red", "Blue"]], "Send"⟩))))))

def siteWith (bs : Blocks) : Site :=
  ⟨"Demo", "en-GB", some ⟨"/img/mark.png", some "Demo", false, 32, 32⟩, [⟨"Home", "/"⟩],
    one (.p (.cons (.link (txt "Licence") "https://example.org/licence" none) .nil)),
    [⟨"/", "Home", none, none, bs, none⟩]⟩

/-- One site, with every kind of leaf, that the checker accepts. About this one site only. -/
theorem demo_accepted : ok (siteWith demoBlocks) = true := by decide +kernel

/-- One site: a link whose text is a space and a tab is rejected. -/
theorem rejects_blank_link :
    ok (siteWith (one (.p (.cons (.link (txt " \t") "/x" none) .nil)))) = false := by
  decide +kernel

/-- One site: a heading made of a no-break space and a zero-width space is rejected. -/
theorem rejects_no_break_space_heading :
    ok (siteWith (one (.h 2 (txt "\u00A0\u200B") none))) = false := by decide +kernel

/-- One site: a link holding only a decorative image is rejected. -/
theorem rejects_link_with_only_decorative_image :
    ok (siteWith (one (.p (.cons
      (.link .nil "/x" (some ⟨"/img/dot.png", none, true, 4, 4⟩)) .nil)))) = false := by
  decide +kernel

/-- One site: a link inside a link is rejected. -/
theorem rejects_link_in_link :
    ok (siteWith (one (.p (.cons
      (.link (.cons (.link (txt "inner") "/a" none) .nil) "/b" none) .nil)))) = false := by
  decide +kernel

/-- One site: an image with no `alt` and not decorative is rejected. -/
theorem rejects_image_with_neither :
    ok (siteWith (one (.image ⟨"/img/cat.png", none, false, 4, 4⟩))) = false := by
  decide +kernel

/-- One site: an image with an `alt` and marked decorative is rejected. -/
theorem rejects_image_with_both :
    ok (siteWith (one (.image ⟨"/img/cat.png", some "A cat", true, 4, 4⟩))) = false := by
  decide +kernel

/-- One site: an author anchor starting `x-` is rejected. -/
theorem rejects_compiler_style_anchor :
    ok (siteWith (one (.h 2 (txt "Top") (some "x-main")))) = false := by decide +kernel

/-- One site: the same anchor twice on a page is rejected. -/
theorem rejects_repeated_anchor :
    ok (siteWith (.cons (.h 2 (txt "One") (some "part")) (one (.h 3 (txt "Two") (some "part")))))
      = false := by
  decide +kernel

/-- One site: a `javascript:` link is rejected. -/
theorem rejects_script_href :
    ok (siteWith (one (.p (.cons (.link (txt "Go") "javascript:alert(1)" none) .nil))))
      = false := by
  decide +kernel

/-- One site: a link to an anchor the page does not have is rejected. -/
theorem rejects_missing_anchor_target :
    ok (siteWith (one (.p (.cons (.link (txt "Go") "#nowhere" none) .nil)))) = false := by
  decide +kernel

/-- One site: a language that does not fit rule 6 is rejected. -/
theorem rejects_bad_language :
    ok (siteWith (one (.p (.cons (.span "Bonjour" "french!") .nil)))) = false := by
  decide +kernel

/-- One site: a field with an empty label is rejected. -/
theorem rejects_blank_field_label :
    ok (siteWith (one (.form ⟨"/send", .post, [.input .text "" "q" false], "Send"⟩)))
      = false := by
  decide +kernel

/-- One site: an author heading of level 1 is rejected. -/
theorem rejects_heading_level_1 :
    ok (siteWith (one (.h 1 (txt "Second title") none))) = false := by decide +kernel

end Wcag.Built
