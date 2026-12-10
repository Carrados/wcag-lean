import Wcag.Data

/-!
# Step 2a: every glossary term, sorted by what verifying it involves

This is an editorial classification, not a proof. Each line is a call
made by reading the term's definition, and anyone can challenge one.

A kind says what sort of verification a term calls for. It does not say
who or what performs it. "Semantic" means it turns on meaning; it does not
mean "needs a human". Whether a semantic property can be established at
design or authoring time, and by what kind of intelligence, is a research
question this project keeps open.

What *is* enforced: `kind` must give an answer for every term. If a later
WCAG adds a term, `Term` gains a constructor (it is generated from the
source) and this file stops compiling until the new term is classified.
No term can go unclassified.
-/

namespace Wcag

inductive Kind where
  /-- About the content's structure as software exposes it: candidates for
  Lean types over a model of the accessibility tree. -/
  | structural
  /-- Needs a model of time, input events or rendering behaviour. -/
  | behavioural
  /-- Defined by a formula or numeric threshold over what is rendered. -/
  | measurable
  /-- Time-based media: captions, audio description and the rest. -/
  | media
  /-- About the standard or the conformance claim, not about content. -/
  | conformance
  /-- Turns on meaning, purpose or intent: semantic verification. -/
  | semantic
  /-- Depends on facts about the world or its users, gathered by observation. -/
  | empirical
  deriving DecidableEq, Repr

open Term in
def kind : Term → Kind
  | «dfn-abbreviations» => .semantic                 -- "not become part of the language"
  | «dfn-accessibility-supported» => .empirical       -- "tested for interoperability" with users' AT
  | «dfn-alternative-for-time-based-media» => .media
  | «dfn-ambiguous-to-users-in-general» => .semantic -- "readers without disabilities would not know"
  | «dfn-ascii-art» => .semantic                     -- is this arrangement a picture?
  | «dfn-assistive-technologies» => .conformance      -- a class of software, not content
  | «dfn-audio» => .media
  | «dfn-audio-descriptions» => .media
  | «dfn-audio-only» => .media
  | «dfn-blinking» => .behavioural
  | «dfn-blocks-of-text» => .semantic                -- needs sentence boundaries in a human language
  | «dfn-captcha» => .semantic                       -- defined by purpose
  | «dfn-captions» => .media
  | «dfn-change-of-context» => .behavioural           -- a change over time; its listed cases are checkable
  | «dfn-cognitive-function-test» => .semantic
  | «dfn-conform» => .conformance
  | «dfn-conforming-alternate-versions» => .conformance
  | «dfn-content» => .structural
  | «dfn-context-sensitive-help» => .semantic
  | «dfn-contrast-ratio» => .measurable               -- (L1 + 0.05) / (L2 + 0.05)
  | «dfn-correct-reading-sequence» => .semantic      -- "does not change the meaning"
  | «dfn-css-pixels» => .measurable
  | «dfn-down-event» => .behavioural
  | «dfn-dragging-movements» => .behavioural
  | «dfn-emergency» => .semantic
  | «dfn-essential» => .semantic
  | «dfn-extended-audio-description» => .media
  | «dfn-flashes» => .measurable                      -- made exact by the thresholds term
  | «dfn-focus-indicator» => .behavioural             -- pixels that change when focus moves
  | «dfn-functionality» => .structural
  | «dfn-general-flash-and-red-flash-thresholds» => .measurable
  | «dfn-human-language-s» => .semantic
  | «dfn-idioms» => .semantic
  | «dfn-images-of-text» => .semantic                -- is this image text?
  | «dfn-informative» => .conformance
  | «dfn-input-error» => .behavioural
  | «dfn-jargon» => .semantic
  | «dfn-keyboard-interface» => .structural
  | «dfn-keyboard-shortcuts» => .structural
  | «dfn-labels» => .structural
  | «dfn-large-scale» => .measurable                  -- 18 point, or 14 point bold
  | «dfn-legal-commitments» => .semantic
  | «dfn-purpose-of-each-link» => .semantic
  | «dfn-live» => .media
  | «dfn-lower-secondary-education-level» => .semantic
  | «dfn-mechanism» => .semantic                     -- "process or technique": too open to model
  | «dfn-media-alternative-for-text» => .media
  | «dfn-motion-animation» => .behavioural
  | «dfn-bounding-boxes» => .measurable
  | «dfn-name» => .structural
  | «dfn-navigated-sequentially» => .structural
  | «dfn-non-text-content» => .structural
  | «dfn-normative» => .conformance
  | «dfn-on-a-full-screen-window» => .empirical      -- "the most common sized" display
  | «dfn-pause» => .behavioural
  | «dfn-perimeter» => .measurable
  | «dfn-pointer-inputs» => .behavioural
  | «dfn-prerecorded» => .media
  | «dfn-presentation» => .structural
  | «dfn-primary-education» => .semantic
  | «dfn-processes» => .structural
  | «dfn-programmatically-determinable» => .structural
  | «dfn-programmatically-determined-link-context» => .structural
  | «dfn-programmatically-set» => .structural
  | «dfn-pure-decoration» => .semantic
  | «dfn-real-time-events» => .behavioural
  | «dfn-regions» => .structural
  | «dfn-relationships» => .structural                -- "meaningful": the exposed part is structural
  | «dfn-relative-luminance» => .measurable
  | «dfn-relied-upon» => .conformance
  | «dfn-role» => .structural
  | «dfn-same-functionality» => .semantic            -- "same result" needs a person to compare
  | «dfn-same-relative-order» => .structural
  | «dfn-satisfies» => .conformance
  | «dfn-section» => .semantic                       -- "deals with related topics"
  | «dfn-set-of-web-pages» => .structural
  | «dfn-sign-language» => .media
  | «dfn-sign-language-interpretation» => .media
  | «dfn-single-pointer» => .behavioural
  | «dfn-specific-sensory-experience» => .semantic
  | «dfn-states» => .structural
  | «dfn-status-messages» => .behavioural
  | «dfn-structure» => .structural
  | «dfn-style-properties» => .structural
  | «dfn-supplementary-content» => .semantic
  | «dfn-synchronized-media» => .media
  | «dfn-targets» => .structural
  | «dfn-technologies» => .conformance
  | «dfn-text» => .structural
  | «dfn-text-alternative» => .structural
  | «dfn-up-event» => .behavioural
  | «dfn-used-in-an-unusual-or-restricted-way» => .semantic
  | «dfn-user-agents» => .conformance
  | «dfn-user-controllable» => .structural
  | «dfn-user-interface-components» => .structural    -- "perceived as a single control": see Model.lean
  | «dfn-user-inactivity» => .behavioural
  | «dfn-video» => .media
  | «dfn-video-only» => .media
  | «dfn-viewport» => .structural
  | «dfn-visually-customized» => .behavioural
  | «dfn-web-page-s» => .structural

def count (k : Kind) : Nat := (allTerms.filter fun t => decide (kind t = k)).length

/-- How the 101 terms fall. -/
theorem kind_counts :
    count .structural = 28 ∧ count .semantic = 25 ∧ count .behavioural = 15 ∧
    count .media = 14 ∧ count .conformance = 9 ∧ count .measurable = 8 ∧
    count .empirical = 2 := by
  decide +kernel

theorem counts_total :
    count .structural + count .semantic + count .behavioural + count .media +
    count .conformance + count .measurable + count .empirical = allTerms.length := by
  decide +kernel

end Wcag
