import Wcag.Model

/-!
# Composition: which tree properties survive putting passing parts together?

Accessibility by construction needs this: if parts that pass can be
combined into pages that fail, then passing parts are not enough, and the
conditions on combining them become part of the engineering.

Three ways of combining are looked at here, because they behave differently:

1. **Appending** content to a page (`p ++ q`).
2. **Wrapping** content in a container that changes it (here, `aria-hidden`).
3. **Embedding** a fragment in a host page that supplies defaults (here,
   the page's language).

For each, counterexamples were sought first.

Results, in short:

* Checks that look only at the node itself compose with no condition.
* Checks that look things up elsewhere in the page compose under one
  condition (ids do not collide), provided they are *stable*: a pass
  survives more things becoming findable. Proved once, for every stable check.
* Wrapping can break a passing part. It is safe exactly when the part has
  nothing focusable.
* Embedding can break a passing part when the part relied on the page's
  defaults. It is safe when the part declares its own language.
-/

namespace Wcag.Compose
open Wcag.Model

/-! ## 1. Appending -/

/-- How a node check sees the rest of the page: only by looking up ids. -/
abbrev Env := String → Option Node

/-- `env'` extends `env`: whatever `env` finds, `env'` finds the same. -/
def Extends (env' env : Env) : Prop := ∀ r m, env r = some m → env' r = some m

/-- A check is **stable** if a pass survives the page growing so that more
ids can be found. Checks that need an id *not* to exist are not stable. -/
def Stable (c : Env → Node → Bool) : Prop :=
  ∀ env env' n, Extends env' env → c env n = true → c env' n = true

/-- A page passes a node check when every node passes, looking ids up in
that page. -/
def holds (c : Env → Node → Bool) (p : Page) : Bool := p.all (c (lookup p))

theorem extends_left (p q : Page) : Extends (lookup (p ++ q)) (lookup p) :=
  fun r m h => lookup_append_left p q r m h

theorem extends_right (p q : Page)
    (hdisj : ∀ r, (lookup q r).isSome = true → lookup p r = none) :
    Extends (lookup (p ++ q)) (lookup q) := by
  intro r m h
  rw [lookup_append_right p q r (hdisj r (by simp [h]))]
  exact h

/-- **Proved, for every stable check.** Two passing parts make a passing page,
provided no id the second part can find also identifies something in the
first. -/
theorem compose (c : Env → Node → Bool) (hc : Stable c) (p q : Page)
    (hp : holds c p = true) (hq : holds c q = true)
    (hdisj : ∀ r, (lookup q r).isSome = true → lookup p r = none) :
    holds c (p ++ q) = true := by
  simp only [holds, List.all_eq_true, List.mem_append] at *
  intro n hn
  cases hn with
  | inl h => exact hc _ _ n (extends_left p q) (hp n h)
  | inr h => exact hc _ _ n (extends_right p q hdisj) (hq n h)

/-- **Proved.** Checks that look only at the node itself compose with no
condition at all. -/
theorem compose_local (c : Node → Bool) (p q : Page)
    (hp : p.all c = true) (hq : q.all c = true) : (p ++ q).all c = true := by
  simp [List.all_append, hp, hq]

/-! ### The name checks are stable -/

/-- The computed name, given a way to look ids up. Same as `nameIn`. -/
def nameWith (env : Env) (n : Node) : Option String :=
  match n.labelledBy with
  | some r => (env r).bind (·.text)
  | none => n.ownName

/-- SC 4.1.2, name and role, as a node check. -/
def nameRoleCheck (env : Env) (n : Node) : Bool :=
  !n.isComponent || (nonEmpty (nameWith env n) && n.role.isSome)

/-- SC 1.1.1, an alternative exists, as a node check. -/
def altCheck (env : Env) (n : Node) : Bool :=
  !n.isImage || nonEmpty (nameWith env n)

/-- The general check is the same as Model.lean's, so results transfer. -/
theorem holds_nameRole (p : Page) : holds nameRoleCheck p = namesAndRoles p := rfl
theorem holds_alt (p : Page) : holds altCheck p = textAlternativesPresent p := rfl

/-- The strengthened check from Model.lean, as a node check. -/
def nameRoleStrictCheck (env : Env) (n : Node) : Bool :=
  !n.isComponent || (nonBlank (nameWith env n) && n.hasWidgetRole)

theorem holds_nameRoleStrict (p : Page) :
    holds nameRoleStrictCheck p = namesAndRolesStrict p := rfl

/-- A non-empty name survives the page growing. -/
theorem nameWith_stable (env env' : Env) (n : Node) (hext : Extends env' env)
    (h : nonEmpty (nameWith env n) = true) : nameWith env' n = nameWith env n := by
  unfold nameWith at *
  cases hr : n.labelledBy with
  | none => simp [hr]
  | some r =>
    simp only [hr] at h ⊢
    cases he : env r with
    | none => simp [he, nonEmpty] at h
    | some m => rw [hext r m he]

theorem nameRoleCheck_stable : Stable nameRoleCheck := by
  intro env env' n hext h
  unfold nameRoleCheck at *
  cases hc : n.isComponent
  · simp
  · simp only [hc] at h ⊢
    simp only [Bool.not_true, Bool.false_or, Bool.and_eq_true] at h ⊢
    rw [nameWith_stable env env' n hext h.1]
    exact h

theorem altCheck_stable : Stable altCheck := by
  intro env env' n hext h
  unfold altCheck at *
  cases hc : n.isImage
  · simp
  · simp only [hc, Bool.not_true, Bool.false_or] at h ⊢
    rw [nameWith_stable env env' n hext h]
    exact h

theorem nonBlank_nonEmpty (x : Option String) (h : nonBlank x = true) :
    nonEmpty x = true := by
  unfold nonBlank at h
  simp only [Bool.and_eq_true] at h
  exact h.1

theorem nameRoleStrictCheck_stable : Stable nameRoleStrictCheck := by
  intro env env' n hext h
  unfold nameRoleStrictCheck at *
  cases hc : n.isComponent
  · simp
  · simp only [hc, Bool.not_true, Bool.false_or, Bool.and_eq_true] at h ⊢
    rw [nameWith_stable env env' n hext (nonBlank_nonEmpty _ h.1)]
    exact h

/-- **Proved.** The strengthened name-and-role check composes under the same
condition. -/
theorem namesAndRolesStrict_compose (p q : Page)
    (hp : namesAndRolesStrict p = true) (hq : namesAndRolesStrict q = true)
    (hdisj : ∀ r, (lookup q r).isSome = true → lookup p r = none) :
    namesAndRolesStrict (p ++ q) = true := by
  have h := compose nameRoleStrictCheck nameRoleStrictCheck_stable p q
    (by rw [holds_nameRoleStrict]; exact hp) (by rw [holds_nameRoleStrict]; exact hq) hdisj
  rwa [holds_nameRoleStrict] at h

/-- **Proved.** SC 1.1.1's "an alternative exists" composes under the same
condition as names and roles. -/
theorem textAlternatives_compose (p q : Page)
    (hp : textAlternativesPresent p = true) (hq : textAlternativesPresent q = true)
    (hdisj : ∀ r, (lookup q r).isSome = true → lookup p r = none) :
    textAlternativesPresent (p ++ q) = true := by
  have h := compose altCheck altCheck_stable p q
    (by rw [holds_alt]; exact hp) (by rw [holds_alt]; exact hq) hdisj
  rwa [holds_alt] at h

/-- **Proved counterexample.** An image named by aria-labelledby passes on
its own, and fails once a part with a clashing id comes first. -/
def captionedImage : Page := [
  ⟨none, none, none, some "cap", some "Map of Heswall", false, false⟩,
  ⟨some "img", none, some "cap", none, none, false, false⟩
]

theorem captionedImage_passes : textAlternativesPresent captionedImage = true := by
  decide +kernel

theorem textAlternatives_can_fail :
    textAlternativesPresent ([⟨none, none, none, some "cap", none, false, false⟩] ++ captionedImage)
      = false := by
  decide +kernel

/-! ## 2. Wrapping: aria-hidden -/

/-- A node, plus whether it is hidden from assistive technology. -/
structure HNode where
  node : Node
  hidden : Bool
  deriving DecidableEq, Repr

abbrev HPage := List HNode

/-- ACT rule 6cfa84, for SC 4.1.2: nothing hidden from assistive technology
can take keyboard focus. Otherwise a screen reader user lands on something
that, as far as their screen reader is concerned, isn't there. -/
def focusableNotHidden (p : HPage) : Bool :=
  p.all fun h => !(h.hidden && h.node.focusable)

/-- Wrapping content in a container with aria-hidden="true" hides all of it. -/
def hideAll (p : HPage) : HPage := p.map fun h => { h with hidden := true }

def buttonPart : HPage := [⟨⟨some "button", some "Send", none, none, none, true, true⟩, false⟩]

theorem buttonPart_passes : focusableNotHidden buttonPart = true := by decide +kernel

/-- **Proved counterexample.** A passing button fails once wrapped. -/
theorem wrapping_can_fail : focusableNotHidden (hideAll buttonPart) = false := by
  decide +kernel

/-- **Proved: exactly when wrapping is safe.** Wrapped content passes if and
only if nothing in it is focusable. -/
theorem wrap_safe_iff (q : HPage) :
    focusableNotHidden (hideAll q) = true ↔ ∀ h ∈ q, h.node.focusable = false := by
  simp [focusableNotHidden, hideAll]

/-! ## 3. Embedding: the page's language (SC 3.1.2) -/

/-- A text node: its own declared language, and the language its text is
actually in. The second is a semantic fact, given here. **modelled** -/
structure LNode where
  hasText : Bool
  lang : Option String
  contentLang : Option String
  deriving DecidableEq, Repr

structure LPage where
  lang : Option String
  nodes : List LNode
  deriving DecidableEq, Repr

/-- The language a node is read in: its own, otherwise the page's. -/
def effLang (pageLang : Option String) (n : LNode) : Option String :=
  match n.lang with
  | some l => some l
  | none => pageLang

/-- SC 3.1.1 and 3.1.2, **narrowed**: every passage is read in the language
it is written in. -/
def langsCorrect (pg : LPage) : Bool :=
  pg.nodes.all fun n => !n.hasText || decide (n.contentLang = effLang pg.lang n)

/-- Embedding a fragment: its content joins the host, under the host's
language. -/
def embed (host frag : LPage) : LPage := ⟨host.lang, host.nodes ++ frag.nodes⟩

def englishHost : LPage := ⟨some "en", [⟨true, none, some "en"⟩]⟩
def frenchFragment : LPage := ⟨some "fr", [⟨true, none, some "fr"⟩]⟩
def frenchFragmentDeclared : LPage := ⟨some "fr", [⟨true, some "fr", some "fr"⟩]⟩

theorem host_passes : langsCorrect englishHost = true := by decide +kernel
theorem fragment_passes : langsCorrect frenchFragment = true := by decide +kernel

/-- **Proved counterexample.** A French fragment that passes on its own page
is read as English once embedded. -/
theorem embedding_can_fail : langsCorrect (embed englishHost frenchFragment) = false := by
  decide +kernel

/-- **Proved: the condition.** A passing fragment stays correct in any passing
host if every text node in it declares its own language. -/
theorem embed_preserves (host frag : LPage)
    (hh : langsCorrect host = true) (hf : langsCorrect frag = true)
    (hdecl : ∀ n ∈ frag.nodes, n.hasText = true → n.lang.isSome = true) :
    langsCorrect (embed host frag) = true := by
  simp only [langsCorrect, embed, List.all_append, Bool.and_eq_true] at *
  refine ⟨hh, ?_⟩
  simp only [List.all_eq_true] at hf ⊢
  intro n hn
  have h1 := hf n hn
  cases ht : n.hasText
  · simp
  · cases hl : n.lang with
    | none => have := hdecl n hn ht; simp [hl] at this
    | some l => simpa [ht, hl, effLang] using h1

theorem declared_fragment_composes :
    langsCorrect (embed englishHost frenchFragmentDeclared) = true := by
  decide +kernel

end Wcag.Compose
