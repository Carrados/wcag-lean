# Glossary sweep

Experiment 1 found a requirement hidden in a glossary definition: WCAG defines "text" as characters expressing something in human language, so contrast doesn't apply to a row of dashes. This sweep checks every glossary term that any criterion in force links to, for conditions of the same kind.

**Method.** For each of the 86 criteria in force, the terms its normative text links to were listed from the WCAG source (255 uses of 88 distinct terms). Each term's normative definition (notes and examples excluded) was read for conditions that change when the criterion applies, what counts as meeting it, or an exception. Only those were added, as obligations quoting the definition (`term:` in `obligations.yaml`). Restatements were not added. `extract/measure.py` checks that each quotation is in that term's definition, and that the criterion actually uses the term.

**This is an editorial reading.** Every decision is below, so each can be challenged.

**Result.** 35 obligations now quote a definition, from 13 terms. Two of them (text, for 1.4.3 and 1.4.6) were added after Experiment 1 and are now sourced from the definition. Notable consequences: an empirical condition now appears at Level A (2.5.4, via accessibility supported), and seven criteria gain an exception their own text omits (1.2.4 to 1.2.8 via synchronized media; 3.3.8 and 3.3.9 via cognitive function test).

| Term | Used by | Decision |
|---|---|---|
| abbreviations | 3.1.4 | No hidden condition. Restates the judgement already recorded in 3.1.4(a). |
| accessibility-supported | 2.5.4 | **Added**: 2.5.4(f). The 2.5.4 exception needs an "accessibility supported interface", and the definition makes that empirical (tested with users' assistive technology). |
| alternative-for-time-based-media | 1.2.1, 1.2.3, 1.2.8, 1.2.9 | No hidden condition. Its content requirements are what the existing per-item semantic obligations judge. |
| ambiguous-to-users-in-general | 2.4.4, 2.4.9 | No hidden condition. Restates the exception already recorded (2.4.4c, 2.4.9c). |
| assistive-technologies | 1.1.1, 1.4.4, 1.4.8, 4.1.2, 4.1.3 | No hidden condition. Names a class of software; adds no condition to the criteria. |
| audio | 1.2.2, 1.2.4, 1.2.6 | No hidden condition. Names a technology; no condition. |
| audio-descriptions | 1.2.3, 1.2.5, 1.2.7 | No hidden condition. What to describe is judged by the existing per-item obligations. |
| audio-only | 1.2.1, 1.2.9, 1.4.7 | No hidden condition. Scope is already recorded as a tree-level condition. |
| blinking | 2.2.2 | **Added**: 2.2.2(h). Whether something blinks in WCAG's sense depends on whether it is meant to draw attention. |
| blocks-of-text | 1.4.8, 2.5.5 | No hidden condition. "More than one sentence": already the scope judged in 1.4.8(a); for 2.5.5(c) the existing obligation covers it. |
| bounding-boxes | 2.5.8 | No hidden condition. Changes how 2.5.8(b) is computed (wrapped components are measured as if on one line), not what kind of verification it needs. Recorded here; mode unchanged. |
| captcha | 1.1.1, 1.4.7 | No hidden condition. An initialism; no condition. |
| captions | 1.2.2, 1.2.4, 1.4.4 | No hidden condition. Captions must cover speech and non-speech audio: already the content of 1.2.2(d) and 1.2.4(c). |
| change-of-context | 3.2.1, 3.2.2, 3.2.5 | **Added**: 3.2.1(b), 3.2.2(c), 3.2.5(c). One kind of change of context is "content that changes the meaning of the web page": a semantic judgement. |
| cognitive-function-test | 3.3.8, 3.3.9 | **Added**: 3.3.8(f), 3.3.9(d). Name, e-mail and phone number are not cognitive function tests: an exception the criterion text doesn't state. |
| context-sensitive-help | 3.3.5 | No hidden condition. Restates 3.3.5(a). |
| contrast-ratio | 1.4.3, 1.4.6, 1.4.11 | No hidden condition. The formula itself; formalised in Wcag/Contrast.lean. No hidden condition. |
| correct-reading-sequence | 1.3.2 | No hidden condition. Restates the judgement in 1.3.2(b). |
| css-pixels | 1.4.10, 2.4.13, 2.5.5, 2.5.8 | No hidden condition. A unit of measure; no condition beyond using CSS pixels. |
| down-event | 2.5.2 | No hidden condition. Names a platform event; no condition. |
| dragging-movements | 2.5.7 | No hidden condition. Defines the scope already recorded in 2.5.7(a). |
| emergency | 2.2.4 | No hidden condition. Restates the exception in 2.2.4(b). |
| essential | 1.3.4, 1.4.5, 1.4.9, 1.4.11, 2.2.1, 2.2.2, 2.2.3, 2.3.3, 2.5.1, 2.5.2, 2.5.4, 2.5.5, 2.5.6, 2.5.7, 2.5.8, 3.3.7 | No hidden condition. Its second clause (no conforming alternative exists) is part of every "essential" exception, which is already classified as semantic. Recorded here rather than added 16 times. |
| extended-audio-description | 1.2.7 | No hidden condition. Defines the requirement already in 1.2.7(b). |
| flashes | 2.3.1, 2.3.2 | No hidden condition. Made exact by the thresholds term; no hidden condition. |
| focus-indicator | 2.4.7, 2.4.13 | No hidden condition. Defines the pixels measured in 2.4.7 and 2.4.13; no new condition. |
| functionality | 2.1.1, 2.1.3, 2.5.1, 2.5.2, 2.5.4, 2.5.7 | No hidden condition. Restates the scope already judged in 2.1.1(b) and 2.1.3(b). |
| general-flash-and-red-flash-thresholds | 2.3.1 | No hidden condition. The thresholds are the content of 2.3.1(b); measurable, as recorded. |
| human-language-s | 1.4.12, 3.1.1, 3.1.2 | No hidden condition. Includes signed languages; no change to verification. |
| idioms | 3.1.3 | No hidden condition. Restates the judgement in 3.1.3(a). |
| images-of-text | 1.4.3, 1.4.4, 1.4.5, 1.4.6, 1.4.9, 2.5.3 | No hidden condition. "In order to achieve a particular visual effect" narrows scope by intent; the obligations that use it are already per-item semantic. |
| input-error | 1.4.13, 3.3.1, 3.3.3, 3.3.4, 3.3.6 | No hidden condition. No condition beyond the existing obligations. |
| jargon | 3.1.3 | No hidden condition. Restates 3.1.3(a). |
| keyboard-interface | 2.1.1, 2.1.2, 2.1.3 | No hidden condition. No condition. |
| keyboard-shortcuts | 2.1.4 | No hidden condition. Defines the scope in 2.1.4(a). |
| labels | 2.4.6, 2.5.3, 3.3.2 | **Added**: 2.4.6(b), 3.3.2(d). A label is "presented to a user"; a name exposed only to software doesn't count. |
| large-scale | 1.4.3, 1.4.6 | **Added**: 1.4.3(j), 1.4.6(j). Large text includes CJK text of equivalent size, which isn't defined numerically. |
| legal-commitments | 3.3.4 | No hidden condition. Restates 3.3.4(a). |
| live | 1.2.4, 1.2.9 | No hidden condition. No condition beyond scope. |
| lower-secondary-education-level | 3.1.5 | No hidden condition. Already the empirical condition in 3.1.5(a). |
| mechanism | 1.4.2, 1.4.8, 1.4.13, 2.1.4, 2.2.2, 2.4.1, 2.4.9, 2.5.2, 3.1.3, 3.1.4, 3.1.6, 3.2.5, 3.2.6, 3.3.4, 3.3.6, 3.3.8, 3.3.9 | No hidden condition. "Process or technique": no condition (its note, which mentions user agents, is not normative text). |
| media-alternative-for-text | 1.2.1, 1.2.2, 1.2.3 | No hidden condition. Restates the exceptions already recorded. |
| motion-animation | 2.3.3 | No hidden condition. Defines the scope in 2.3.3(a). |
| name | 1.1.1, 2.5.3, 4.1.2 | **Added**: 4.1.2(e). A name is text, and text expresses something in human language, so a name like a file name doesn't qualify. |
| navigated-sequentially | 2.4.3 | No hidden condition. No condition. |
| non-text-content | 1.1.1, 3.3.8 | **Added**: 1.1.1(m). Character sequences that express no human language are non-text content, so they need text alternatives. |
| on-a-full-screen-window | 1.4.8 | No hidden condition. Already the empirical condition in 1.4.8(g). |
| pause | 1.4.2, 2.2.2 | **Added**: 1.4.2(d), 2.2.2(g). Paused content must stay paused until the user resumes it. |
| perimeter | 2.4.13 | No hidden condition. Defines the measurement in 2.4.13(a); no new condition. |
| pointer-inputs | 2.5.5, 2.5.8 | No hidden condition. No condition. |
| prerecorded | 1.2.1, 1.2.2, 1.2.3, 1.2.5, 1.2.6, 1.2.7, 1.2.8, 1.4.7 | No hidden condition. "Not live"; no condition. |
| presentation | 1.3.1, 1.4.11, 2.5.5, 2.5.8 | No hidden condition. No condition beyond the existing obligations. |
| processes | 2.4.5, 3.3.7, 3.3.8, 3.3.9 | No hidden condition. Restates the scope already recorded. |
| programmatically-determinable | 1.3.1, 1.3.2, 1.3.5, 1.3.6, 3.1.1, 3.1.2, 4.1.2, 4.1.3 | No hidden condition. Requires that user agents including assistive technologies can extract the information. That is the cross-cutting accessibility-support requirement, and the project-level assumption that the accessibility tree is what assistive technology receives. Recorded as an assumption, not added to each of 8 criteria. |
| programmatically-determined-link-context | 2.4.4 | No hidden condition. Defines the context already in 2.4.4(a). |
| programmatically-set | 4.1.2 | No hidden condition. Same cross-cutting accessibility-support requirement as programmatically determinable. |
| pure-decoration | 1.1.1, 1.4.3, 1.4.6, 1.4.9 | No hidden condition. Restates the exceptions already recorded as semantic. |
| purpose-of-each-link | 2.4.4, 2.4.9 | No hidden condition. Restates 2.4.4(b) and 2.4.9(b). |
| real-time-events | 2.2.1, 2.2.3 | No hidden condition. Restates the exception already recorded. |
| regions | 1.3.6 | No hidden condition. No condition. |
| relationships | 1.3.1 | No hidden condition. No condition beyond 1.3.1. |
| role | 4.1.2, 4.1.3 | No hidden condition. "Text or number": no condition. |
| same-functionality | 3.2.4 | No hidden condition. Restates the scope judged in 3.2.4(a). |
| same-relative-order | 3.2.3 | No hidden condition. Restates 3.2.3(b). |
| section | 2.4.10 | No hidden condition. Restates 2.4.10(a). |
| set-of-web-pages | 2.4.5, 2.4.8, 3.2.3, 3.2.4, 3.2.6 | **Added**: 2.4.5(c), 2.4.8(b), 3.2.3(d), 3.2.4(c), 3.2.6(e). Deciding which pages form the set (common purpose, same author) is a judgement. |
| sign-language-interpretation | 1.2.6 | No hidden condition. No condition. |
| single-pointer | 2.5.1, 2.5.2, 2.5.7 | No hidden condition. No condition. |
| specific-sensory-experience | 1.1.1 | No hidden condition. Restates the case in 1.1.1(g). |
| states | 1.4.11, 4.1.2 | No hidden condition. No condition. |
| status-messages | 4.1.3 | No hidden condition. Restates the scope judged in 4.1.3(a). |
| structure | 1.3.1 | No hidden condition. No condition. |
| style-properties | 1.4.12 | No hidden condition. No condition. |
| supplementary-content | 3.1.5 | No hidden condition. No condition. |
| synchronized-media | 1.2.2, 1.2.3, 1.2.4, 1.2.5, 1.2.6, 1.2.7, 1.2.8, 2.2.3 | **Added**: 1.2.4(d), 1.2.5(d), 1.2.6(c), 1.2.7(d), 1.2.8(c). The definition carries the media-alternative exception, which five criteria omit from their own text. |
| targets | 2.5.5, 2.5.8 | No hidden condition. No condition. |
| text | 1.1.1, 1.4.3, 1.4.4, 1.4.5, 1.4.6, 1.4.9, 1.4.12, 2.5.3, 3.1.2 | **Added**: 1.4.3(i), 1.4.4(d), 1.4.6(i), 1.4.12(d), 2.5.3(c). Text expresses something in human language: symbol strings and icon glyphs are out of scope. |
| text-alternative | 1.1.1 | No hidden condition. That an alternative is text in the human-language sense is part of the equivalence already judged in 1.1.1(c). |
| up-event | 2.5.2 | No hidden condition. No condition. |
| used-in-an-unusual-or-restricted-way | 3.1.3 | No hidden condition. Restates 3.1.3(a). |
| user-agents | 1.4.11, 1.4.13, 2.4.13, 2.5.5, 2.5.7, 2.5.8, 4.1.2 | No hidden condition. Used in "determined by the user agent" exceptions; no condition beyond them. |
| user-controllable | 3.3.4 | No hidden condition. Restates 3.3.4 scope. |
| user-inactivity | 2.2.6 | No hidden condition. No condition. |
| user-interface-components | 1.3.6, 1.4.3, 1.4.6, 1.4.11, 2.1.4, 2.4.11, 2.4.12, 2.5.3, 2.5.4, 3.2.1, 3.2.2, 4.1.2 | **Added**: 2.4.11(c), 2.4.12(c), 3.2.1(c), 3.2.2(d), 4.1.2(f). A component is what users perceive as a single control, not what the tree exposes. |
| video | 1.2.3, 1.2.5, 1.2.7 | No hidden condition. No condition. |
| video-only | 1.2.1, 1.2.8 | No hidden condition. No condition beyond scope. |
| visually-customized | 1.4.5 | No hidden condition. Lists the four properties (font, size, colour, background) that 1.4.5(b) must check. Changes what is measured, not the mode. |
| web-page-s | 2.3.1, 2.3.2, 2.4.1, 2.4.2, 2.4.3, 2.4.5, 3.1.1, 3.2.3, 3.2.6, 3.3.4, 3.3.6 | No hidden condition. No condition beyond the existing scope. |
