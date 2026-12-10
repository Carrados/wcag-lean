import Wcag.Kinds

/-!
# Step 2b: a model of a page, and the first structural terms in Lean

A page is modelled as its accessibility tree, meaning what a user agent
exposes to assistive technology.

Every definition carries a label:

* **faithful**: says what the WCAG definition says, given the model.
* **narrowed**: covers a core of the definition. The doc comment says what
  is left out.
* **modelled**: a choice about how the model represents the world.

Every theorem is proved about the model. Whether the model matches real
browsers and assistive technology is an assumption, recorded in the README.
-/

namespace Wcag.Model

/-- One node of the accessibility tree. **modelled** -/
structure Node where
  /-- dfn-role -/
  role : Option String
  /-- a name the node carries itself (aria-label, or its own content) -/
  ownName : Option String
  /-- aria-labelledby: the id of another node whose text names this one -/
  labelledBy : Option String
  /-- the node's id attribute -/
  domId : Option String
  /-- dfn-text: the characters the node carries, if any -/
  text : Option String
  /-- the tree says it accepts user action -/
  interactive : Bool
  /-- it is in the sequential focus order -/
  focusable : Bool
  deriving DecidableEq, Repr

/-- dfn-web-page-s as assistive technology meets it: the tree's nodes in
document order. **narrowed** -/
abbrev Page := List Node

/-- The first node with this id, as `getElementById` returns. **faithful**
to the DOM: with duplicate ids, the first in document order wins. -/
def lookup (p : Page) (r : String) : Option Node :=
  p.find? fun m => m.domId == some r

/-- A string that exists and is not empty. -/
def nonEmpty : Option String → Bool
  | some s => decide (s ≠ "")
  | none => false

/-- dfn-name, as computed in a page. **narrowed** from the accessible name
algorithm: aria-labelledby wins and takes the referenced node's text,
otherwise the node's own name. It leaves out multiple ids, recursion,
hidden content and the other steps of the algorithm. -/
def nameIn (p : Page) (n : Node) : Option String :=
  match n.labelledBy with
  | some r => (lookup p r).bind (·.text)
  | none => n.ownName

/-- dfn-user-interface-components. **narrowed**: WCAG says "perceived by
users as a single control". Here, each node the tree exposes as
interactive. -/
def Node.isComponent (n : Node) : Bool := n.interactive

/-- dfn-non-text-content, **narrowed** to nodes with role `img`. -/
def Node.isImage (n : Node) : Bool := n.role == some "img"

/-- dfn-navigated-sequentially. **narrowed**: focusable nodes in document
order. No tabindex reordering. -/
def focusOrder (p : Page) : List Nat :=
  ((List.range p.length).zip p).filterMap fun (i, n) =>
    if n.focusable then some i else none

/-! ## Criterion fragments (checkable cores, not whole criteria) -/

/-- SC 4.1.2 Name, Role, Value: the name-and-role part. **narrowed** -/
def namesAndRoles (p : Page) : Bool :=
  p.all fun n => !n.isComponent || (nonEmpty (nameIn p n) && n.role.isSome)

/-- SC 1.1.1: that a text alternative exists. **narrowed**: whether it
serves the equivalent purpose is a semantic property, not modelled here. -/
def textAlternativesPresent (p : Page) : Bool :=
  p.all fun n => !n.isImage || nonEmpty (nameIn p n)

/-! ## Composition

The question: if two parts each pass, does the page built from them pass?

Names are computed by looking things up across the whole page, so a part's
names can change when other content is added. The answer is: only under a
condition. -/

/-! ### Counterexample: two passing parts make a failing page -/

/-- An embedded widget that leaves an empty element with id `label`. -/
def partA : Page := [
  ⟨none, none, none, some "label", none, false, false⟩
]

/-- A form field labelled by aria-labelledby="label". -/
def partB : Page := [
  ⟨none, none, none, some "label", some "Email address", false, false⟩,
  ⟨some "textbox", none, some "label", none, none, true, true⟩
]

theorem partA_passes : namesAndRoles partA = true := by decide +kernel
theorem partB_passes : namesAndRoles partB = true := by decide +kernel

/-- **Proved.** Put A before B, and the field's label now resolves to A's
empty element. The field loses its name. Each part passes. The page fails. -/
theorem composition_can_fail : namesAndRoles (partA ++ partB) = false := by
  decide +kernel

/-! ### The condition under which it composes -/

theorem lookup_append_left (p q : Page) (r : String) (m : Node)
    (h : lookup p r = some m) : lookup (p ++ q) r = some m := by
  unfold lookup at *
  rw [List.find?_append, h] <;> rfl

theorem lookup_append_right (p q : Page) (r : String)
    (h : lookup p r = none) : lookup (p ++ q) r = lookup q r := by
  unfold lookup at *
  rw [List.find?_append, h] <;> rfl

theorem nameIn_left (p q : Page) (n : Node)
    (h : nonEmpty (nameIn p n) = true) : nameIn (p ++ q) n = nameIn p n := by
  cases hr : n.labelledBy with
  | none => simp [nameIn, hr]
  | some r =>
    cases hl : lookup p r with
    | none => simp [nameIn, hr, hl, nonEmpty] at h
    | some m => simp [nameIn, hr, hl, lookup_append_left p q r m hl]

theorem nameIn_right (p q : Page) (n : Node)
    (hdisj : ∀ r, (lookup q r).isSome = true → lookup p r = none)
    (h : nonEmpty (nameIn q n) = true) : nameIn (p ++ q) n = nameIn q n := by
  cases hr : n.labelledBy with
  | none => simp [nameIn, hr]
  | some r =>
    cases hl : lookup q r with
    | none => simp [nameIn, hr, hl, nonEmpty] at h
    | some m =>
      simp [nameIn, hr, hl, lookup_append_right p q r (hdisj r (by simp [hl]))]

/-- **Proved.** Two passing parts make a passing page, provided no id that
the second part uses also identifies something in the first part. That is
the condition the counterexample breaks. -/
theorem namesAndRoles_compose (p q : Page)
    (hp : namesAndRoles p = true) (hq : namesAndRoles q = true)
    (hdisj : ∀ r, (lookup q r).isSome = true → lookup p r = none) :
    namesAndRoles (p ++ q) = true := by
  simp only [namesAndRoles, List.all_eq_true, List.mem_append] at *
  intro n hn
  cases hn with
  | inl hn =>
    have h := hp n hn
    cases hi : n.isComponent
    · simp
    · simp [hi] at h ⊢
      rw [nameIn_left p q n h.1]
      exact h
  | inr hn =>
    have h := hq n hn
    cases hi : n.isComponent
    · simp
    · simp [hi] at h ⊢
      rw [nameIn_right p q n hdisj h.1]
      exact h

/-! ## Adversarial review: what the simplified name check lets through

The reviewer asked for counterexamples the model admits. Two, proved: -/

/-- A button whose name is a single space. -/
def blankNamePage : Page := [⟨some "button", some " ", none, none, none, true, true⟩]

/-- A control whose role is not an ARIA role. -/
def bogusRolePage : Page := [⟨some "banana", some "Send", none, none, none, true, true⟩]

/-- **Proved: a fidelity defect.** The original check accepts a blank name. -/
theorem namesAndRoles_accepts_blank : namesAndRoles blankNamePage = true := by decide +kernel

/-- **Proved: a fidelity defect.** The original check accepts any role string. -/
theorem namesAndRoles_accepts_bogus_role : namesAndRoles bogusRolePage = true := by decide +kernel

/-- A name with at least one character that isn't whitespace. -/
def nonBlank (x : Option String) : Bool :=
  nonEmpty x && match x with
    | some s => s.toList.any fun c => !c.isWhitespace
    | none => false

/-- ARIA 1.2 widget and composite roles that a user interface component can
take. **narrowed**: a closed list, not ARIA's full role model. -/
def widgetRoles : List String :=
  ["button", "checkbox", "combobox", "gridcell", "link", "listbox", "menu",
   "menubar", "menuitem", "menuitemcheckbox", "menuitemradio", "option",
   "progressbar", "radio", "radiogroup", "scrollbar", "searchbox", "separator",
   "slider", "spinbutton", "switch", "tab", "tablist", "textbox", "treeitem",
   "tree", "treegrid", "grid"]

def Node.hasWidgetRole (n : Node) : Bool :=
  match n.role with
  | some r => widgetRoles.contains r
  | none => false

/-- SC 4.1.2 name and role, **strengthened** after review: the name must
contain something other than whitespace, and the role must be a widget role.

**What this guarantees, given the model:** every node the tree exposes as
interactive has a non-blank computed name and a recognised widget role.

**Outside the model:** names from content or subtree text; CSS-generated
content; hidden content in name calculation; multiple ids in
aria-labelledby; aria-label versus aria-labelledby precedence beyond the
first rule; whether the name is *meaningful* (semantic); interactive
elements the tree fails to expose as interactive; required states and
properties for each role; and the match between this model and real
browsers. -/
def namesAndRolesStrict (p : Page) : Bool :=
  p.all fun n => !n.isComponent || (nonBlank (nameIn p n) && n.hasWidgetRole)

theorem strict_rejects_blank : namesAndRolesStrict blankNamePage = false := by decide +kernel
theorem strict_rejects_bogus_role : namesAndRolesStrict bogusRolePage = false := by decide +kernel

/-! ## Examples -/

def contactPage : Page := [
  ⟨some "heading", none, none, none, some "Contact us", false, false⟩,
  ⟨some "button", some "Send", none, none, none, true, true⟩
]

/-- An icon-only button with no accessible name. -/
def iconButtonPage : Page := [
  ⟨some "button", none, none, none, none, true, true⟩
]

theorem contactPage_passes : namesAndRoles contactPage = true := by decide +kernel
theorem iconButtonPage_fails : namesAndRoles iconButtonPage = false := by decide +kernel
theorem contactPage_focus : focusOrder contactPage = [1] := by decide +kernel
theorem contactPage_passes_strict : namesAndRolesStrict contactPage = true := by decide +kernel

end Wcag.Model
