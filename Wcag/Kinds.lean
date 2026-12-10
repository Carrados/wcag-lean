import Wcag.Data

/-!
# Step 2a: every glossary term, sorted by what it would take to check it

This is an editorial classification, not a proof. Each line is a call
made by reading the term's definition, and anyone can challenge one.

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
  /-- Turns on meaning, purpose or intent: needs a person. -/
  | judgement
  deriving DecidableEq, Repr

open Term in
def kind : Term → Kind
  | «dfn-abbreviations» => .judgement                 -- "not become part of the language"
  | «dfn-accessibility-supported» => .conformance
  | «dfn-alternative-for-time-based-media» => .media
  | «dfn-ambiguous-to-users-in-general» => .judgement -- "readers without disabilities would not know"
  | «dfn-ascii-art» => .judgement                     -- is this arrangement a picture?
  | «dfn-assistive-technologies» => .conformance      -- a class of software, not content
  | «dfn-audio» => .media
  | «dfn-audio-descriptions» => .media
  | «dfn-audio-only» => .media
  | «dfn-blinking» => .behavioural
  | «dfn-blocks-of-text» => .judgement                -- needs sentence boundaries in a human language
  | «dfn-captcha» => .judgement                       -- defined by purpose
  | «dfn-captions» => .media
  | «dfn-change-of-context» => .behavioural           -- a change over time; its listed cases are checkable
  | «dfn-cognitive-function-test» => .judgement
  | «dfn-conform» => .conformance
  | «dfn-conforming-alternate-versions» => .conformance
  | «dfn-content» => .structural
  | «dfn-context-sensitive-help» => .judgement
  | «dfn-contrast-ratio» => .measurable               -- (L1 + 0.05) / (L2 + 0.05)
  | «dfn-correct-reading-sequence» => .judgement      -- "does not change the meaning"
  | «dfn-css-pixels» => .measurable
  | «dfn-down-event» => .behavioural
  | «dfn-dragging-movements» => .behavioural
  | «dfn-emergency» => .judgement
  | «dfn-essential» => .judgement
  | «dfn-extended-audio-description» => .media
  | «dfn-flashes» => .measurable                      -- made exact by the thresholds term
  | «dfn-focus-indicator» => .behavioural             -- pixels that change when focus moves
  | «dfn-functionality» => .structural
  | «dfn-general-flash-and-red-flash-thresholds» => .measurable
  | «dfn-human-language-s» => .judgement
  | «dfn-idioms» => .judgement
  | «dfn-images-of-text» => .judgement                -- is this image text?
  | «dfn-informative» => .conformance
  | «dfn-input-error» => .behavioural
  | «dfn-jargon» => .judgement
  | «dfn-keyboard-interface» => .structural
  | «dfn-keyboard-shortcuts» => .structural
  | «dfn-labels» => .structural
  | «dfn-large-scale» => .measurable                  -- 18 point, or 14 point bold
  | «dfn-legal-commitments» => .judgement
  | «dfn-purpose-of-each-link» => .judgement
  | «dfn-live» => .media
  | «dfn-lower-secondary-education-level» => .judgement
  | «dfn-mechanism» => .judgement                     -- "process or technique": too open to model
  | «dfn-media-alternative-for-text» => .media
  | «dfn-motion-animation» => .behavioural
  | «dfn-bounding-boxes» => .measurable
  | «dfn-name» => .structural
  | «dfn-navigated-sequentially» => .structural
  | «dfn-non-text-content» => .structural
  | «dfn-normative» => .conformance
  | «dfn-on-a-full-screen-window» => .judgement       -- "most common sized" display: empirical
  | «dfn-pause» => .behavioural
  | «dfn-perimeter» => .measurable
  | «dfn-pointer-inputs» => .behavioural
  | «dfn-prerecorded» => .media
  | «dfn-presentation» => .structural
  | «dfn-primary-education» => .judgement
  | «dfn-processes» => .structural
  | «dfn-programmatically-determinable» => .structural
  | «dfn-programmatically-determined-link-context» => .structural
  | «dfn-programmatically-set» => .structural
  | «dfn-pure-decoration» => .judgement
  | «dfn-real-time-events» => .behavioural
  | «dfn-regions» => .structural
  | «dfn-relationships» => .structural                -- "meaningful": the exposed part is structural
  | «dfn-relative-luminance» => .measurable
  | «dfn-relied-upon» => .conformance
  | «dfn-role» => .structural
  | «dfn-same-functionality» => .judgement            -- "same result" needs a person to compare
  | «dfn-same-relative-order» => .structural
  | «dfn-satisfies» => .conformance
  | «dfn-section» => .judgement                       -- "deals with related topics"
  | «dfn-set-of-web-pages» => .structural
  | «dfn-sign-language» => .media
  | «dfn-sign-language-interpretation» => .media
  | «dfn-single-pointer» => .behavioural
  | «dfn-specific-sensory-experience» => .judgement
  | «dfn-states» => .structural
  | «dfn-status-messages» => .behavioural
  | «dfn-structure» => .structural
  | «dfn-style-properties» => .structural
  | «dfn-supplementary-content» => .judgement
  | «dfn-synchronized-media» => .media
  | «dfn-targets» => .structural
  | «dfn-technologies» => .conformance
  | «dfn-text» => .structural
  | «dfn-text-alternative» => .structural
  | «dfn-up-event» => .behavioural
  | «dfn-used-in-an-unusual-or-restricted-way» => .judgement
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

/-- How the 101 terms fall. Only the 28 structural and 8 measurable terms
are candidates for full proof over a model of a page; the 26 judgement
terms mark where a person must stay in the loop. -/
theorem kind_counts :
    count .structural = 28 ∧ count .judgement = 26 ∧ count .behavioural = 15 ∧
    count .media = 14 ∧ count .conformance = 10 ∧ count .measurable = 8 := by
  decide +kernel

theorem counts_total :
    count .structural + count .judgement + count .behavioural +
    count .media + count .conformance + count .measurable = allTerms.length := by
  decide +kernel

end Wcag
