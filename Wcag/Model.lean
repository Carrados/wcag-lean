import Wcag.Kinds

/-!
# Step 2b: a model of a page, and the first structural terms in Lean

A page is modelled as its accessibility tree: what a user agent exposes to
assistive technology. That is what "programmatically determined" means in
practice, and it is what a screen reader user actually gets.

Every definition carries a fidelity label:

* **faithful**: says what the WCAG definition says, given the model.
* **narrowed**: covers a checkable core of the definition. The doc comment
  says what is left out, and why.
* **modelled**: a choice about how the model represents the world, rather
  than a WCAG definition.

Arguments about whether this matches WCAG belong here, line by line.
-/

namespace Wcag.Model

/-- One node of the accessibility tree. **modelled** -/
structure Node where
  /-- dfn-role -/
  role : Option String
  /-- dfn-name -/
  name : Option String
  /-- dfn-states -/
  states : List String
  /-- dfn-text: the characters the node carries, if any -/
  text : Option String
  /-- the tree says it accepts user action -/
  interactive : Bool
  /-- it is in the sequential focus order -/
  focusable : Bool
  /-- index of the parent node, if any -/
  parent : Option Nat
  deriving DecidableEq, Repr

/-- dfn-web-page-s, as a screen reader meets it: the tree's nodes in
document order. **narrowed**: WCAG's web page is a resource and everything
rendered with it; this is the part exposed to assistive technology. -/
abbrev Page := List Node

/-- dfn-name. **faithful**: "text by which software can identify a component
… to the user". A name exists and is not empty. -/
def Node.hasName (n : Node) : Bool :=
  match n.name with
  | some s => decide (s ≠ "")
  | none => false

/-- dfn-role. **faithful**: a role is exposed. -/
def Node.hasRole (n : Node) : Bool := n.role.isSome

/-- dfn-user-interface-components. **narrowed**: WCAG says "perceived by
users as a single control for a distinct function". Perception is
judgement; the model takes each node the tree exposes as interactive. A
control the tree fails to expose at all is a failure this narrowing cannot
see, and needs the rendering model of a later step. -/
def Node.isComponent (n : Node) : Bool := n.interactive

/-- dfn-non-text-content, **narrowed** to images: nodes with role `img`.
Images marked decorative are exposed with no `img` role, which matches
WCAG's own exception for pure decoration. Whether something *is* decoration
is judgement. -/
def Node.isImage (n : Node) : Bool := n.role == some "img"

/-- dfn-navigated-sequentially. **narrowed**: focus moves through the
focusable nodes in document order. Reordering by tabindex is not yet
modelled. -/
def focusOrder (p : Page) : List Nat :=
  ((List.range p.length).zip p).filterMap fun (i, n) =>
    if n.focusable then some i else none

/-! ## First success-criterion fragments

These are the checkable cores. They are not the whole criteria. -/

/-- SC 4.1.2 Name, Role, Value: the name-and-role part. **narrowed**: values
and states come later. -/
def namesAndRoles (p : Page) : Bool :=
  p.all fun n => !n.isComponent || (n.hasName && n.hasRole)

/-- SC 1.1.1 Non-text Content: that a text alternative exists. **narrowed**:
whether it "serves the equivalent purpose" is judgement, and stays with a
person. -/
def textAlternativesPresent (p : Page) : Bool :=
  p.all fun n => !n.isImage || n.hasName

/-! ## General results (true of every page, not just examples) -/

/-- Checks compose: a page passes exactly when each of its parts passes.
This is why a builder that only emits passing parts can only emit passing
pages. -/
theorem namesAndRoles_append (p q : Page) :
    namesAndRoles (p ++ q) = (namesAndRoles p && namesAndRoles q) := by
  simp [namesAndRoles, List.all_append]

theorem textAlternatives_append (p q : Page) :
    textAlternativesPresent (p ++ q) =
      (textAlternativesPresent p && textAlternativesPresent q) := by
  simp [textAlternativesPresent, List.all_append]

/-- Adding non-interactive content can never break the name-and-role check. -/
theorem namesAndRoles_add_static (p : Page) (n : Node) (h : n.interactive = false) :
    namesAndRoles (p ++ [n]) = namesAndRoles p := by
  simp [namesAndRoles, List.all_append, Node.isComponent, h]

/-! ## Two small pages, to show the definitions bite -/

/-- A heading and a labelled button. -/
def contactPage : Page := [
  ⟨some "heading", none, [], some "Contact us", false, false, none⟩,
  ⟨some "button", some "Send", [], none, true, true, some 0⟩
]

/-- An icon-only button, with no accessible name. A screen reader says
"button" and nothing else. -/
def iconButtonPage : Page := [
  ⟨some "button", none, [], none, true, true, none⟩
]

theorem contactPage_passes : namesAndRoles contactPage = true := by
  decide +kernel

theorem iconButtonPage_fails : namesAndRoles iconButtonPage = false := by
  decide +kernel

theorem contactPage_focus : focusOrder contactPage = [1] := by
  decide +kernel

end Wcag.Model
