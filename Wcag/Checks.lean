import Wcag.Data

/-!
# Checks on the text of WCAG 2.2

Every theorem here is about the specification's text as recorded in
`Wcag/Data.lean`. Nothing is claimed about any website.

If the WCAG source changes and a statement stops being true, this file
stops compiling. That is the point.
-/

set_option maxRecDepth 100000

namespace Wcag

/-! ## 1. Circular definitions in the glossary

A definition "uses" another term when its defining text links to it.
Links in notes and examples are not counted (see `noteEdges`). -/

/-- The one link we will show every circle has to pass through. -/
def cut : Term × Term := (.«dfn-presentation», .«dfn-content»)

/-- **Finding.** "content" is defined using "presentation", and
"presentation" is defined using "content". -/
theorem content_presentation_circle :
    (Term.«dfn-content», Term.«dfn-presentation») ∈ defEdges ∧ cut ∈ defEdges := by
  decide +kernel

/-- The certificate: every defining link except `cut` goes strictly down `rank`. -/
theorem ranked : ∀ e ∈ defEdges, e = cut ∨ rank e.2 < rank e.1 := by
  decide +kernel

/-- `Chain a b`: following definitions from `a`, link by link, reaches `b`,
without ever using the link `cut`. -/
inductive Chain : Term → Term → Prop
  | single {a b : Term} : (a, b) ∈ defEdges → (a, b) ≠ cut → Chain a b
  | step {a b c : Term} : (a, b) ∈ defEdges → (a, b) ≠ cut → Chain b c → Chain a c

theorem chain_descends {a b : Term} (h : Chain a b) : rank b < rank a := by
  induction h with
  | single hm hne =>
    cases ranked _ hm with
    | inl h => exact absurd h hne
    | inr h => exact h
  | step hm hne _ ih =>
    cases ranked _ hm with
    | inl h => exact absurd h hne
    | inr h => exact Nat.lt_trans ih h

/-- **Result.** No other circle exists: any chain of definitions that comes
back to where it started must use "presentation → content". -/
theorem no_other_circle (a : Term) : ¬ Chain a a :=
  fun h => Nat.lt_irrefl _ (chain_descends h)

/-! ## 2. Numbering

WCAG 2.2, "Numbering in WCAG 2.2": new success criteria "have been appended
to the end of the set of success criteria within their guideline". We check
the promise for 2.1 additions too. -/

/-- Walks the list remembering the previous criterion. Within a guideline,
criteria never step back to an older WCAG version. -/
def appendOnlyFrom : SCInfo → List SCInfo → Bool
  | _, [] => true
  | x, y :: rest =>
      (if x.principle = y.principle ∧ x.guideline = y.guideline then
        decide (x.since ≤ y.since) else true) && appendOnlyFrom y rest

def appendOnly : List SCInfo → Bool
  | [] => true
  | x :: rest => appendOnlyFrom x rest

theorem numbering_promise_kept : appendOnly criteria = true := by
  decide +kernel

/-! ## 3. What the document says about itself -/

theorem criteria_count : criteria.length = 87 := by
  decide +kernel

/-- 87 numbered, one of them (4.1.1) obsolete with no level: 86 in force. -/
theorem in_force_count :
    (criteria.filter fun s => decide (s.level ≠ .none)).length = 86 := by
  decide +kernel

/-- Every entry in the "new in WCAG 2.2" list has the number and level it
claims, and really is a 2.2 criterion. -/
theorem new_list_accurate :
    ∀ c ∈ claimedNew, ∃ s ∈ criteria,
      s.sc = c.sc ∧ s.principle = c.principle ∧ s.guideline = c.guideline ∧
      s.number = c.number ∧ s.level = c.level ∧ s.since = 22 := by
  decide +kernel

/-- Nothing new is missing from that list. -/
theorem new_list_complete :
    ∀ s ∈ criteria, s.since = 22 → ∃ c ∈ claimedNew, c.sc = s.sc := by
  decide +kernel

/-- The "new" markers in the source agree with where each criterion lives. -/
theorem new_marks_agree :
    ∀ s ∈ criteria, (s.markedNew = true ↔ s.since = 22) := by
  decide +kernel

/-- 4.1.1 is where the document says it is, and carries no level. -/
theorem removed_accurate :
    ∀ r ∈ claimedRemoved, ∃ s ∈ criteria,
      s.sc = r.2.2.2 ∧ s.principle = r.1 ∧ s.guideline = r.2.1 ∧
      s.number = r.2.2.1 ∧ s.level = .none := by
  decide +kernel

end Wcag
