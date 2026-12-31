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

/-- **The checker.** A site is accepted when its language is well formed
and every page passes. -/
def ok (s : Site) : Bool := langOk s.lang && s.pages.all (pageOk s)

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

theorem ok_page (s : Site) (h : ok s = true) (pg : Page) (hpg : pg ∈ s.pages) :
    pageOk s pg = true := by
  simp only [ok, Bool.and_eq_true, List.all_eq_true] at h
  exact h.2 pg hpg

theorem pageOk_items (s : Site) (pg : Page) (h : pageOk s pg = true) :
    ∀ it, it ∈ pageItems s pg → itemOk it = true := by
  simp only [pageOk, Bool.and_eq_true, List.all_eq_true] at h
  exact h.1.1.1.1.1.1.1

theorem pageOk_anchors (s : Site) (pg : Page) (h : pageOk s pg = true) :
    nodupB (anchorsOf (pageItems s pg)) = true := by
  simp only [pageOk, Bool.and_eq_true] at h
  exact h.1.1.1.1.1.1.2

theorem pageOk_lang (s : Site) (pg : Page) (h : pageOk s pg = true) :
    langOptOk pg.lang = true := by
  simp only [pageOk, Bool.and_eq_true] at h
  exact h.1.1.2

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

theorem startsX_cid (j : Nat) : startsX (cid j) = true := rfl

theorem cid_inj (a b : Nat) (h : cid a = cid b) : a = b := by
  have h2 := congrArg (fun s => s.data.length) h
  simpa [cid] using h2

theorem mainId_ne_cid (j : Nat) : mainId ≠ cid j := by
  intro h
  have hm : 'm' ∈ mainId.data := by decide
  rw [h] at hm
  simp [cid] at hm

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

theorem link_is_widget : Model.widgetRoles.contains "link" = true := by decide +kernel
theorem button_is_widget : Model.widgetRoles.contains "button" = true := by decide +kernel
theorem radio_is_widget : Model.widgetRoles.contains "radio" = true := by decide +kernel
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

end Wcag.Built
