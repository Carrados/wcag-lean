import Wcag.Data

/-!
# Step 3: every success criterion, by the verification it calls for

An editorial classification, not a proof. It is a reading of each
criterion's text, open to challenge line by line.

Four modes of verification are kept apart:

* **deterministic**: decidable from a model. The model needed is named:
  the accessibility tree, the rendering, or behaviour over time and input.
* **semantic**: turns on meaning or purpose. The scope is named:
  `component` means once per reusable component or pattern, which can then
  be carried into everything built from it; `instance` means once per
  authored item (each image, each heading), at authoring time.
* **empirical**: depends on facts gathered by observing the world or users.
* **experiential**: established only through a person's experience of the
  page in use.

A mode says what sort of verification is needed. It does not say who or
what performs it, or whether it must happen after construction.

A criterion can call for more than one mode: a list means each part needs
its own mode.
-/

namespace Wcag

inductive Model where
  | tree | rendering | behaviour
  deriving DecidableEq, Repr

inductive Scope where
  | component | instance
  deriving DecidableEq, Repr

inductive Mode where
  | deterministic (m : Model)
  | semantic (s : Scope)
  | empirical
  | experiential
  deriving DecidableEq, Repr

def Mode.isDeterministic : Mode → Bool
  | .deterministic _ => true
  | _ => false

open SC in
def basis : SC → List Mode
  | «non-text-content» => [.deterministic .tree, .semantic .instance]
      -- 1.1.1 non-text content: an alternative exists (tree); that it is equivalent (content)
  | «audio-only-and-video-only-prerecorded» => [.deterministic .tree, .semantic .instance]
      -- 1.2.1 audio-only and video-only (prerecorded): an alternative exists; that it is accurate
  | «captions-prerecorded» => [.deterministic .tree, .semantic .instance]
      -- 1.2.2 captions (prerecorded): captions exist; that they are accurate
  | «audio-description-or-media-alternative-prerecorded» => [.deterministic .tree, .semantic .instance]
      -- 1.2.3 audio description or media alternative (prerecorded): description or alternative exists; that it is adequate
  | «captions-live» => [.deterministic .tree, .semantic .instance]
      -- 1.2.4 captions (live): live captions exist; that they are accurate
  | «audio-description-prerecorded» => [.deterministic .tree, .semantic .instance]
      -- 1.2.5 audio description (prerecorded): audio description exists; that it is adequate
  | «sign-language-prerecorded» => [.deterministic .tree, .semantic .instance]
      -- 1.2.6 sign language (prerecorded): sign language interpretation exists; that it is adequate
  | «extended-audio-description-prerecorded» => [.deterministic .tree, .semantic .instance]
      -- 1.2.7 extended audio description (prerecorded): extended audio description exists; that it is adequate
  | «media-alternative-prerecorded» => [.deterministic .tree, .semantic .instance]
      -- 1.2.8 media alternative (prerecorded): a media alternative exists; that it is complete
  | «audio-only-live» => [.deterministic .tree, .semantic .instance]
      -- 1.2.9 audio-only (live): a live audio alternative exists; that it is equivalent
  | «info-and-relationships» => [.deterministic .tree, .deterministic .rendering, .semantic .instance]
      -- 1.3.1 info and relationships: what presentation conveys is also in the tree: a rendering-versus-tree comparison
  | «meaningful-sequence» => [.deterministic .tree, .semantic .instance]
      -- 1.3.2 meaningful sequence: tree order; that the order is meaningful
  | «sensory-characteristics» => [.semantic .instance]
      -- 1.3.3 sensory characteristics: instructions do not rely on shape, size, location or sound alone
  | «orientation» => [.deterministic .rendering]
      -- 1.3.4 orientation: renders in both orientations
  | «identify-input-purpose» => [.deterministic .tree, .semantic .component]
      -- 1.3.5 identify input purpose: autocomplete tokens present; the right token chosen once per field pattern
  | «identify-purpose» => [.deterministic .tree, .semantic .component]
      -- 1.3.6 identify purpose: purpose of components, icons and regions exposed
  | «use-of-color» => [.deterministic .rendering, .semantic .component]
      -- 1.4.1 use of color: colour is not the only visual means
  | «audio-control» => [.deterministic .behaviour]
      -- 1.4.2 audio control: audio over 3 seconds can be paused or controlled
  | «contrast-minimum» => [.deterministic .rendering]
      -- 1.4.3 contrast (minimum): contrast ratio 4.5:1, 3:1 for large text
  | «resize-text» => [.deterministic .rendering]
      -- 1.4.4 resize text: text resizes to 200% without loss
  | «images-of-text» => [.semantic .instance]
      -- 1.4.5 images of text: is this image text?
  | «contrast-enhanced» => [.deterministic .rendering]
      -- 1.4.6 contrast (enhanced): contrast ratio 7:1, 4.5:1 for large text
  | «low-or-no-background-audio» => [.deterministic .rendering]
      -- 1.4.7 low or no background audio: background audio 20 dB below speech
  | «visual-presentation» => [.deterministic .rendering, .deterministic .behaviour]
      -- 1.4.8 visual presentation: visual presentation options
  | «images-of-text-no-exception» => [.semantic .instance]
      -- 1.4.9 images of text (no exception): is this image text?
  | «reflow» => [.deterministic .rendering]
      -- 1.4.10 reflow: reflow at 320 CSS pixels
  | «non-text-contrast» => [.deterministic .rendering, .semantic .component]
      -- 1.4.11 non-text contrast: 3:1 for components and graphics that are required to understand
  | «text-spacing» => [.deterministic .rendering]
      -- 1.4.12 text spacing: no loss with the given spacing values
  | «content-on-hover-or-focus» => [.deterministic .behaviour]
      -- 1.4.13 content on hover or focus: dismissible, hoverable, persistent
  | «keyboard» => [.deterministic .behaviour]
      -- 2.1.1 keyboard: all functionality from a keyboard interface
  | «no-keyboard-trap» => [.deterministic .behaviour]
      -- 2.1.2 no keyboard trap: focus can always leave
  | «keyboard-no-exception» => [.deterministic .behaviour]
      -- 2.1.3 keyboard (no exception): all functionality from a keyboard, no exception
  | «character-key-shortcuts» => [.deterministic .behaviour]
      -- 2.1.4 character key shortcuts: single-key shortcuts can be turned off or remapped
  | «timing-adjustable» => [.deterministic .behaviour]
      -- 2.2.1 timing adjustable: time limits adjustable
  | «pause-stop-hide» => [.deterministic .behaviour]
      -- 2.2.2 pause, stop, hide: moving content can be paused
  | «no-timing» => [.deterministic .behaviour]
      -- 2.2.3 no timing: no timing
  | «interruptions» => [.deterministic .behaviour]
      -- 2.2.4 interruptions: interruptions can be postponed or suppressed
  | «re-authenticating» => [.deterministic .behaviour]
      -- 2.2.5 re-authenticating: re-authenticating keeps data
  | «timeouts» => [.deterministic .behaviour, .semantic .instance]
      -- 2.2.6 timeouts: users warned about data-loss timeouts
  | «three-flashes-or-below-threshold» => [.deterministic .rendering]
      -- 2.3.1 three flashes or below threshold: flash thresholds over rendered frames
  | «three-flashes» => [.deterministic .rendering]
      -- 2.3.2 three flashes: no flashes more than three times a second
  | «animation-from-interactions» => [.deterministic .behaviour]
      -- 2.3.3 animation from interactions: interaction-triggered motion can be disabled
  | «bypass-blocks» => [.deterministic .tree]
      -- 2.4.1 bypass blocks: a mechanism to skip repeated blocks
  | «page-titled» => [.deterministic .tree, .semantic .instance]
      -- 2.4.2 page titled: a title exists; that it describes topic or purpose
  | «focus-order» => [.deterministic .behaviour, .semantic .component]
      -- 2.4.3 focus order: focus order preserves meaning and operability
  | «link-purpose-in-context» => [.deterministic .tree, .semantic .instance]
      -- 2.4.4 link purpose (in context): link text plus programmatic context; that it gives the purpose
  | «multiple-ways» => [.semantic .component]
      -- 2.4.5 multiple ways: more than one way to find a page: a site-level design decision
  | «headings-and-labels» => [.semantic .instance]
      -- 2.4.6 headings and labels: headings and labels describe topic or purpose
  | «focus-visible» => [.deterministic .rendering, .deterministic .behaviour]
      -- 2.4.7 focus visible: a visible focus indicator
  | «location» => [.semantic .component]
      -- 2.4.8 location: location within a set of pages is available
  | «link-purpose-link-only» => [.deterministic .tree, .semantic .instance]
      -- 2.4.9 link purpose (link only): link text alone gives the purpose
  | «section-headings» => [.semantic .instance]
      -- 2.4.10 section headings: section headings organise the content
  | «focus-not-obscured-minimum» => [.deterministic .rendering, .deterministic .behaviour]
      -- 2.4.11 focus not obscured (minimum): focused component not entirely hidden
  | «focus-not-obscured-enhanced» => [.deterministic .rendering, .deterministic .behaviour]
      -- 2.4.12 focus not obscured (enhanced): focused component not hidden at all
  | «focus-appearance» => [.deterministic .rendering]
      -- 2.4.13 focus appearance: focus indicator area and contrast
  | «pointer-gestures» => [.deterministic .behaviour]
      -- 2.5.1 pointer gestures: path gestures have a single-pointer alternative
  | «pointer-cancellation» => [.deterministic .behaviour]
      -- 2.5.2 pointer cancellation: activation on the up-event, or abort/undo
  | «label-in-name» => [.deterministic .tree, .deterministic .rendering]
      -- 2.5.3 label in name: visible label text is contained in the name: decidable
  | «motion-actuation» => [.deterministic .behaviour]
      -- 2.5.4 motion actuation: motion actuation has an alternative and can be disabled
  | «target-size-enhanced» => [.deterministic .rendering]
      -- 2.5.5 target size (enhanced): targets at least 44 by 44 CSS pixels
  | «concurrent-input-mechanisms» => [.deterministic .behaviour]
      -- 2.5.6 concurrent input mechanisms: input modalities not restricted
  | «dragging-movements» => [.deterministic .behaviour]
      -- 2.5.7 dragging movements: dragging has a single-pointer alternative
  | «target-size-minimum» => [.deterministic .rendering]
      -- 2.5.8 target size (minimum): targets at least 24 by 24 CSS pixels, or spaced
  | «language-of-page» => [.deterministic .tree, .semantic .instance]
      -- 3.1.1 language of page: lang is set; that it is the right language
  | «language-of-parts» => [.deterministic .tree, .semantic .instance]
      -- 3.1.2 language of parts: lang set on parts; that it is right
  | «unusual-words» => [.semantic .instance]
      -- 3.1.3 unusual words: unusual words defined
  | «abbreviations» => [.semantic .instance]
      -- 3.1.4 abbreviations: abbreviations expanded
  | «reading-level» => [.semantic .instance, .empirical]
      -- 3.1.5 reading level: reading level, or a simpler version
  | «pronunciation» => [.semantic .instance]
      -- 3.1.6 pronunciation: pronunciation available where meaning depends on it
  | «on-focus» => [.deterministic .behaviour]
      -- 3.2.1 on focus: focus does not change context
  | «on-input» => [.deterministic .behaviour]
      -- 3.2.2 on input: input does not change context unexpectedly
  | «consistent-navigation» => [.deterministic .tree]
      -- 3.2.3 consistent navigation: repeated navigation in the same relative order across a set of pages
  | «consistent-identification» => [.semantic .component]
      -- 3.2.4 consistent identification: same function, same identification
  | «change-on-request» => [.deterministic .behaviour]
      -- 3.2.5 change on request: changes of context only on request
  | «consistent-help» => [.deterministic .tree]
      -- 3.2.6 consistent help: help in the same relative order across a set of pages
  | «error-identification» => [.deterministic .behaviour, .semantic .instance]
      -- 3.3.1 error identification: errors detected and described in text
  | «labels-or-instructions» => [.deterministic .tree, .semantic .instance]
      -- 3.3.2 labels or instructions: labels or instructions present; that they suffice
  | «error-suggestion» => [.deterministic .behaviour, .semantic .instance]
      -- 3.3.3 error suggestion: suggestions given when known
  | «error-prevention-legal-financial-data» => [.deterministic .behaviour, .semantic .component]
      -- 3.3.4 error prevention (legal, financial, data): reversible, checked or confirmed: a design decision per process
  | «help» => [.semantic .component]
      -- 3.3.5 help: context-sensitive help
  | «error-prevention-all» => [.deterministic .behaviour, .semantic .component]
      -- 3.3.6 error prevention (all): reversible, checked or confirmed, for all submissions
  | «redundant-entry» => [.deterministic .behaviour]
      -- 3.3.7 redundant entry: previously entered information auto-populated or selectable
  | «accessible-authentication-minimum» => [.deterministic .behaviour, .semantic .component]
      -- 3.3.8 accessible authentication (minimum): no cognitive function test, or an alternative or mechanism
  | «accessible-authentication-enhanced» => [.deterministic .behaviour, .semantic .component]
      -- 3.3.9 accessible authentication (enhanced): no cognitive function test, enhanced
  | «parsing» => []
      -- 4.1.1 parsing (obsolete and removed): obsolete and removed in WCAG 2.2
  | «name-role-value» => [.deterministic .tree]
      -- 4.1.2 name, role, value: name, role, states and values exposed
  | «status-messages» => [.deterministic .tree, .deterministic .behaviour]
      -- 4.1.3 status messages: status messages exposed without focus

def inForce : List SCInfo := criteria.filter fun s => decide (s.level ≠ .none)

/-- Every criterion in force has been classified (4.1.1, obsolete, has not). -/
theorem every_criterion_classified :
    ∀ s ∈ criteria, (s.level ≠ .none ↔ basis s.sc ≠ []) := by
  decide +kernel

/-- **Observation, under this reading.** No criterion's text calls for
experiential evaluation. WCAG writes its criteria as testable statements. -/
theorem no_criterion_is_experiential :
    ∀ s ∈ criteria, Mode.experiential ∉ basis s.sc := by
  decide +kernel

/-- How the 86 criteria in force fall, under this reading:
43 are deterministic in every part, given a sufficient model;
13 more need semantic verification only once per component or pattern;
30 need semantic verification of individual authored items;
1 calls for empirical evidence;
4 are decidable from the accessibility tree alone. -/
theorem criteria_counts :
    (inForce.filter fun s => (basis s.sc).all Mode.isDeterministic).length = 43 ∧
    (inForce.filter fun s =>
      (basis s.sc).contains (.semantic .component) &&
      !(basis s.sc).contains (.semantic .instance)).length = 13 ∧
    (inForce.filter fun s => (basis s.sc).contains (.semantic .instance)).length = 30 ∧
    (inForce.filter fun s => (basis s.sc).contains .empirical).length = 1 ∧
    (inForce.filter fun s => basis s.sc == [.deterministic .tree]).length = 4 := by
  decide +kernel

end Wcag
