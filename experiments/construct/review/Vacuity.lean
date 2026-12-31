import Wcag.Built
/-!
Reviewer's checks on `Wcag/Built.lean` (Experiment 3). Not part of the library build.
Run from the repository root, after `lake build`:

    lake env lean experiments/construct/review/Vacuity.lean

Part 1: which theorems would still be true if the checker accepted everything.
Part 2: sites the Lean checker accepts although a real page built from them would be bad.
Part 3: T2, T3, T5 and T7 are not vacuous: without the checker their conclusions can fail.
-/
open Wcag Wcag.Built

/-! ## Part 1 -/

/-- T1's conclusion holds of ANY list of role pairs. The site, the page and the checker
do no work in `t1_contrast`: it is the palette theorem again. -/
theorem review_t1_any_list (runs : List (TextRole × BgRole)) :
    ∀ run, run ∈ runs → ∀ role, role ∈ roleStates run.1 → ∀ sch : Scheme,
      Contrast.verdict (textColour sch role) (bgColour sch run.2) 9 2 = .pass :=
  fun run _ role _ sch => palette_passes_4_5 sch role run.2

/-- T6's conclusion holds of the ring of ANY positive number of stops. Nothing about the
page is used except that it has at least one stop, and the model always adds one. -/
theorem review_t6_any_count (m : Nat) (hm : 0 < m) :
    Keyboard.NoKeyboardTrap (ringPage m) ∧ Keyboard.AllReachable (ringPage m) :=
  ⟨ring_no_trap m hm, ring_all_reachable m⟩

/-- A second or later radio button is no state of the keyboard model: a form with one
group of three radios adds one stop, not three. -/
example : stops (formItems bodyCtx ⟨"/", .post, [.radio "G" "g" ["a", "b", "c"]], "Go"⟩) = 2 := by
  decide +kernel

/-! ## Part 2 -/

def page1 (bs : Blocks) : Page := ⟨"/", "Home", none, none, bs, none⟩
def para (s : String) : Blocks := one (.p (txt s))

/-- The attacker's joiner text (snowflake, zero-width joiner, snowflake). Accepted, and
its colour model is one run of `text` on `page`, which T1 then "proves" passes. -/
def joinerSite : Site := siteWith (para "\u2744\u200d\u2744")
example : ok joinerSite = true := by decide +kernel
example : (pageRuns joinerSite (page1 (para "\u2744\u200d\u2744"))).contains (.text, .page) = true := by
  decide +kernel

/-- A blank site name is accepted by Lean. The compiled page makes the site name a link. -/
def blankNameSite : Site := { siteWith (para "x") with name := " " }
example : ok blankNameSite = true := by decide +kernel

/-- An author reference to a compiler id through a site path is accepted by Lean. -/
example : ok (siteWith (one (.p (.cons (.link (txt "go") "/#x-main" none) .nil)))) = true := by
  decide +kernel

/-- A language tag that names no language, and the emoji script tag, are accepted. -/
example : langOk "qq-zzzzzzzz" = true := by decide +kernel
example : langOk "und-Zsye" = true := by decide +kernel

/-! ## Part 3 -/

def blankLink : Blocks := one (.p (.cons (.link (txt " ") "https://example.org/" none) .nil))
example : ok (siteWith blankLink) = false := by decide +kernel
example : Model.namesAndRolesStrict (pageNodes (siteWith blankLink) (page1 blankLink)) = false := by
  decide +kernel

def twoAnchors : Blocks := .cons (.h 2 (txt "A") (some "a")) (one (.h 2 (txt "B") (some "a")))
example : ok (siteWith twoAnchors) = false := by decide +kernel
example : decide ((idsOf (pageNodes (siteWith twoAnchors) (page1 twoAnchors))).Nodup) = false := by
  decide +kernel

def bareImage : Blocks := one (.image ⟨"/a.png", none, false, 1, 1⟩)
example : ok (siteWith bareImage) = false := by decide +kernel
example : Model.textAlternativesPresent (pageNodes (siteWith bareImage) (page1 bareImage)) = false := by
  decide +kernel

#print axioms review_t1_any_list
#print axioms review_t6_any_count
