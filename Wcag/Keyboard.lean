/-!
# Step 4: SC 2.1.2 No Keyboard Trap, end to end

WCAG 2.2: "If keyboard focus can be moved to a component of the page using
a keyboard interface, then focus can be moved away from that component
using only a keyboard interface…"

This file gives:

1. a model of a page's keyboard behaviour (**modelled**);
2. the criterion as a Lean proposition (**narrowed**, see `NoKeyboardTrap`);
3. two certificate checkers, each **proved sound**: one proves a page has
   no trap, the other proves a page has one;
4. examples, including a page that satisfies 2.1.2 as written while the
   user still cannot get out of two components, a gap in the criterion
   itself, proved.
-/

namespace Wcag.Keyboard

/-- The keys the model knows. **modelled** -/
inductive Key where
  | tab | shiftTab | escape | enter | arrowUp | arrowDown
  deriving DecidableEq, Repr

def allKeys : List Key := [.tab, .shiftTab, .escape, .enter, .arrowUp, .arrowDown]

theorem allKeys_complete : ∀ k : Key, k ∈ allKeys := by
  intro k; cases k <;> decide

/-- A page's keyboard behaviour. **modelled**: focus states are `0 … n-1`,
focus starts at state 0, each state belongs to a component (`owner`), and
each key moves focus to exactly one state. Time, scripts that change the
page, and the browser's own controls are left out. -/
structure KeyPage where
  n : Nat
  owner : Nat → Nat
  step : Nat → Key → Nat

/-- Where focus ends up after a sequence of keys. -/
def run (p : KeyPage) : Nat → List Key → Nat
  | s, [] => s
  | s, k :: ks => run p (p.step s k) ks

/-- Keys never move focus outside the page's states. -/
abbrev Valid (p : KeyPage) : Prop :=
  ∀ s, s < p.n → ∀ k ∈ allKeys, p.step s k < p.n

/-- **SC 2.1.2, narrowed.** Wherever keys can take focus, some further keys
take it to a different component. Narrowed: any key counts as a "standard
exit method", and the "user is advised" clause is not modelled. -/
def NoKeyboardTrap (p : KeyPage) : Prop :=
  ∀ ks : List Key, ∃ ks' : List Key,
    p.owner (run p (run p 0 ks) ks') ≠ p.owner (run p 0 ks)

theorem run_lt (p : KeyPage) (hv : Valid p) :
    ∀ (ks : List Key) (s : Nat), s < p.n → run p s ks < p.n
  | [], _, h => h
  | k :: ks, s, h => run_lt p hv ks (p.step s k) (hv s h k (allKeys_complete k))

/-- **Proved: the no-trap certificate is sound.** If every state has an
escape route to a different component, the page has no keyboard trap. -/
theorem escape_certificate_sound (p : KeyPage) (h0 : 0 < p.n) (hv : Valid p)
    (esc : Nat → List Key)
    (hesc : ∀ s, s < p.n → p.owner (run p s (esc s)) ≠ p.owner s) :
    NoKeyboardTrap p := by
  intro ks
  exact ⟨esc (run p 0 ks), hesc _ (run_lt p hv ks 0 h0)⟩

theorem stays_in (p : KeyPage) (S : List Nat)
    (hclosed : ∀ s ∈ S, ∀ k ∈ allKeys, p.step s k ∈ S) :
    ∀ (ks : List Key) (s : Nat), s ∈ S → run p s ks ∈ S
  | [], _, h => h
  | k :: ks, s, h => stays_in p S hclosed ks (p.step s k) (hclosed s h k (allKeys_complete k))

/-- **Proved: the trap certificate is sound.** If some keys lead into a set
of states that no key leaves, all belonging to one component, the page has
a keyboard trap. -/
theorem trap_certificate_sound (p : KeyPage) (S : List Nat) (ks0 : List Key)
    (hin : run p 0 ks0 ∈ S)
    (hclosed : ∀ s ∈ S, ∀ k ∈ allKeys, p.step s k ∈ S)
    (hown : ∀ s ∈ S, p.owner s = p.owner (run p 0 ks0)) :
    ¬ NoKeyboardTrap p := by
  intro h
  obtain ⟨ks', hne⟩ := h ks0
  exact hne (hown _ (stays_in p S hclosed ks' _ hin))

/-! ## Examples -/

/-- A link (component 0), then a custom widget (component 1) that swallows
every key. -/
def trapPage : KeyPage where
  n := 2
  owner := fun s => s
  step := fun s k => match s, k with
    | 0, .tab => 1
    | 0, _ => 0
    | _, _ => 1

theorem trapPage_traps : ¬ NoKeyboardTrap trapPage :=
  trap_certificate_sound trapPage [1] [.tab] (by decide +kernel)
    (by decide +kernel) (by decide +kernel)

/-- The same widget, with Escape returning focus to the link. -/
def fixedPage : KeyPage where
  n := 2
  owner := fun s => s
  step := fun s k => match s, k with
    | 0, .tab => 1
    | 0, _ => 0
    | _, .escape => 0
    | _, _ => 1

theorem fixedPage_no_trap : NoKeyboardTrap fixedPage :=
  escape_certificate_sound fixedPage (by decide +kernel) (by decide +kernel)
    (fun s => if s = 0 then [.tab] else [.escape]) (by decide +kernel)

/-! ## Correction (adversarial review, 10 Dec 2026)

The page below was first presented as "a gap in the criterion itself". That
overstated it. The page does satisfy SC 2.1.2 in the model, but it fails
SC 2.1.1 Keyboard, because component Z's functionality can never be reached
by keyboard (`cyclePage_fails_2_1_1`). WCAG taken as a whole catches it. What
it shows is that 2.1.2 *on its own* does not guarantee page-level escape.

## 2.1.2 alone does not guarantee escape

Components X (state 0) and Y (state 1) each pass focus to the other, and
nothing passes it on. Component Z (state 2) can never be reached.

Components X (state 0) and Y (state 1) each pass focus to the other, and
nothing passes it on. Component Z (state 2), and everything after it, can
never be reached. -/

def cyclePage : KeyPage where
  n := 3
  owner := fun s => s
  step := fun s _ => match s with
    | 0 => 1
    | 1 => 0
    | _ => 0

/-- **Proved.** The page satisfies SC 2.1.2 as formalised: from every
component, focus can be moved away. -/
theorem cyclePage_satisfies_2_1_2 : NoKeyboardTrap cyclePage :=
  escape_certificate_sound cyclePage (by decide +kernel) (by decide +kernel)
    (fun _ => [.tab]) (by decide +kernel)

/-- **Proved.** And yet the user can never reach component Z. -/
theorem cyclePage_z_unreachable : ∀ ks, run cyclePage 0 ks ≠ 2 := by
  intro ks h
  have hs := stays_in cyclePage [0, 1] (by decide +kernel) ks 0 (by decide +kernel)
  rw [h] at hs
  exact absurd hs (by decide +kernel)

/-- **SC 2.1.1, narrowed** to reachability: every focus state can be reached
by keyboard from the start. Operating each component is not modelled. -/
def AllReachable (p : KeyPage) : Prop :=
  ∀ s, s < p.n → ∃ ks : List Key, run p 0 ks = s

/-- **Proved.** The cycle page fails 2.1.1, so it is not a counterexample to
WCAG as a whole. -/
theorem cyclePage_fails_2_1_1 : ¬ AllReachable cyclePage := by
  intro h
  obtain ⟨ks, hks⟩ := h 2 (by decide)
  exact cyclePage_z_unreachable ks hks

/-! ## A harder case: 2.1.1 and 2.1.2 both pass, and there is no way back

Component A (state 0) hands focus to B (state 1). B and C (state 2) pass
focus between themselves. Every component can be reached, and focus can
always be moved away from each one. But once focus leaves A, it never
returns, short of reloading the page.

Whether WCAG counts this as a keyboard trap turns on the word "component" in
2.1.2. That word is not in WCAG's glossary. ("User interface component" is,
but 2.1.2 says "a component of the page".) If B and C are separate
components, 2.1.2 passes. If together they are one component, it fails.
The model cannot settle that: it is an open interpretive question about
WCAG, recorded as such, not a counterexample to WCAG. -/

def oneWayPage : KeyPage where
  n := 3
  owner := fun s => s
  step := fun s _ => match s with
    | 0 => 1
    | 1 => 2
    | _ => 1

/-- The same page, reading B and C as one component. -/
def oneWayPageCoarse : KeyPage where
  n := 3
  owner := fun s => if s = 0 then 0 else 1
  step := oneWayPage.step

theorem oneWay_satisfies_2_1_2 : NoKeyboardTrap oneWayPage :=
  escape_certificate_sound oneWayPage (by decide +kernel) (by decide +kernel)
    (fun _ => [.tab]) (by decide +kernel)

theorem oneWay_satisfies_2_1_1 : AllReachable oneWayPage := by
  intro s hs
  match s, hs with
  | 0, _ => exact ⟨[], by decide +kernel⟩
  | 1, _ => exact ⟨[.tab], by decide +kernel⟩
  | 2, _ => exact ⟨[.tab, .tab], by decide +kernel⟩
  | n + 3, h => simp [oneWayPage] at h <;> omega

/-- **Proved.** Once focus has left A, no keys bring it back. -/
theorem oneWay_no_return : ∀ ks, run oneWayPage 1 ks ≠ 0 := by
  intro ks h
  have hs := stays_in oneWayPage [1, 2] (by decide +kernel) ks 1 (by decide +kernel)
  rw [h] at hs
  exact absurd hs (by decide +kernel)

/-- **Proved.** Read B and C as one component, and the same page has a
keyboard trap. -/
theorem oneWay_coarse_traps : ¬ NoKeyboardTrap oneWayPageCoarse :=
  trap_certificate_sound oneWayPageCoarse [1, 2] [.tab] (by decide +kernel)
    (by decide +kernel) (by decide +kernel)

end Wcag.Keyboard
