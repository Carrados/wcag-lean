# Related work

What has been done before, what this project borrows, and what, as far as a search could find, is new. The claim to novelty gets the same treatment as everything else in this repository: stated narrowly, sourced, and open to correction. If you know of work that belongs here, please open an issue.

**Search method and limits.** Web and arXiv searches on 10 December 2026, covering formal methods for WCAG and for user interfaces, keyboard-navigation models, studies of WCAG's testability and reliability, claims about automated coverage, and practitioner writing on component composition. No paywalled databases (ACM Digital Library, IEEE Xplore, Scopus) were searched directly. This is a literature scan, not a systematic review.

## 1. Law as code

- **Catala** (Merigoux, Chataing and Protzenko, Inria and Microsoft Research, ICFP 2021). A programming language for translating statutes into executable code, built on default logic so that a general rule and its exceptions can be written the way law writes them. It was evaluated on section 121 of the US Internal Revenue Code and on French family benefits, where it found a bug in the official implementation. [Paper](https://arxiv.org/abs/2103.03198), [project](https://github.com/catalalang/catala).
- **Lexifina** (2026). Formalised the whole of Title 26 in Lean, checked every cross-reference with machine-checked certificates, and modelled the 2025 income tax. This project's step 1 (checking WCAG's own wiring) copies that move directly. [Write-up](https://lexifina.com/blog/formalizing-the-us-tax-code).

**What we take:** the idea that a normative text can be the object of formal checking, and that doing so finds defects in the text itself.

**Relevance to the logic formulas:** WCAG's criteria have the same base-rule-plus-exceptions shape that Catala was built around. `obligations/logic.yaml` encodes exceptions as negated conditions in ordinary logic. Catala's default logic is a better-founded way to do this, and adopting it is an open option.

## 2. Formal methods for interactive systems

A field going back to the 1990s, led by groups at York, Minho, Newcastle, Toulouse and Waikato.

- **Interactors and model checking.** Campos and Harrison translated interactor specifications into a model checker to verify interactive-system designs ("Model checking interactor specifications", Automated Software Engineering, 2001). The IVY workbench grew out of this work, and has been used to verify a space system's user interface (IEEE Transactions on Human-Machine Systems, 2016).
- **PVSio-web.** A web-based environment for modelling and prototyping interactive systems in the PVS theorem prover, used for the user interfaces of medical devices.
- **Survey.** Oliveira, Palanque, Weyers, Bowen and Dix, "State of the Art on Formal Methods for Interactive Systems" (in *The Handbook of Formal Methods in Human-Computer Interaction*, 2017).

**What we take:** the whole idea of modelling an interface as states and transitions and proving properties about it.

**What differs, as far as this search found:** this work targets safety and usability properties of particular systems (infusion pumps, cockpits, control rooms). None of it formalises WCAG conformance, and none of it treats accessibility guidelines as the specification.

## 3. WCAG as structured or formal data

- **ACT Rules Format** (W3C). A format for writing accessibility test rules precisely enough that results are transparent and reproducible, with test cases and implementation reports. This project uses the ACT data directly for its automated-coverage figures.
- **A declarative model of web accessibility requirements** (2020). An ontology of WCAG's principles, guidelines, criteria, techniques and failures, built on ACT Rules. Its authors note that WCAG's own wording is hard to translate into a formal, machine-readable form, and that results from different tools are often inconsistent because the guidelines are ambiguous. [ResearchGate](https://www.researchgate.net/publication/349815070_A_Declarative_Model_for_Web_Accessibility_Requirements_and_its_Implementation).
- **Accessible Name and Description Computation** (W3C, AccName 1.2, working draft 2026). The algorithm browsers use to compute accessible names. `Wcag/Model.lean` formalises only its first step. The full algorithm is the obvious next target for formalisation.

**What differs:** these structure WCAG, or describe how to test it. None of them proves properties of WCAG's text or of pages built to it.

## 4. Keyboard navigation models

- **Chiou, Alotaibi and Halfond** (University of Southern California): "Detecting and localizing keyboard accessibility failures in web applications" (ESEC/FSE 2021), dialog-related failures (ICSE 2023), BAGEL for navigation barriers, and a 2026 paper at ICST on linear navigation failures. They model a page as a **Keyboard Focus Flow Graph** (patented as US 12,229,390): states, keyboard inputs and transitions, analysed to detect failures including keyboard traps.
- **A11yLTLNav** (Ge, Shi, Peng, Greenman and Jiang, Michigan and Utah, arXiv 2026). Formalises browser-observable navigation failures as Linear Temporal Logic properties over action-state traces, and checks them by randomly exploring live pages. The authors say they know of no earlier checker that turns documented failure mechanisms into reusable temporal properties. They also note that composite widgets are hard to capture with a small reusable set of properties. [arXiv](https://arxiv.org/abs/2609.17959).
- **Flow-A11y** (arXiv 2026), on flow-aware accessibility testing.

**What we take, and must credit:** `Wcag/Keyboard.lean`'s page model is essentially a focus flow graph. That idea is Chiou and colleagues'.

**What differs:** their work, and A11yLTLNav, *detects* failures on real pages. This project *proves* things: that its certificate checkers are sound, that 2.1.2 alone doesn't guarantee escape, and that the outcome of 2.1.2 depends on how "component" is read. Testing and proof are complementary. A natural next step is to take their graphs from real pages and feed them to the Lean checkers.

## 5. How testable and reliable WCAG is

- **Brajnik, Yesilada and Harper**, "Is accessibility conformance an elusive property? A study of validity and reliability of WCAG 2.0" (ACM Transactions on Accessible Computing, 2012). With experienced evaluators, average agreement was 70 to 75%, and the 80% agreement that WCAG 2.0 aimed for was almost never reached. Later work found that evaluating in pairs raised agreement.
- **W3C, "Challenges with Accessibility Guidelines Conformance and Testing"** (working draft, 2020). The working group's own account of where page-based conformance checking breaks down.

**Relevance:** this is the empirical side of what `obligations/` tries to make explicit. Where evaluators disagree, that points to obligations whose mode or wording is contested. Comparing their per-criterion agreement with our classification is a possible validation.

## 6. Claims about automated coverage

Three widely quoted figures, with three different denominators:

| Source | Denominator | Figure |
|---|---|---|
| Vigo, Brown and Conway, W4A 2013 | WCAG 2.0 success criteria the tools report on at all | at most 50% |
| UK Government Digital Service, 2017 | 143 deliberately planted barriers on one test page | best single tool 37% (41% counting prompts for manual checks); all 10 tools combined 71% |
| Deque, 2021 | issues found in about 2,000 first-time audits, counted by volume | 57.38% |

Deque argued explicitly that the common figure of 20 to 30% comes from counting success criteria, and that counting issues by volume gives a higher figure. Karl Groves criticised the 2013 paper's method. A 2026 paper sums up the field as "independent analyses estimate … approximately 30–57%".

**What this shows:** the field's headline percentages aren't contradictory. They measure different things, and the denominator is rarely stated next to the number. That's the problem `extract/measure.py` is built to address. It reports every figure as a count, with its denominator, under several units (obligation, criterion, coarser and finer decompositions), and states its assumptions.

**What differs:** these studies measure *detection* on real or seeded pages. This project measures *verifiability* from the text, and separates detection from establishment. It doesn't measure real-world detection rates, and its figures shouldn't be compared directly with the ones above.

## 7. Composition in practice

Practitioners already know that accessible components don't guarantee accessible pages:

- Hidde de Vries, "Component conformance": WCAG conformance applies to whole pages. A skip link isn't meaningfully accessible if the page lacks the id it points to, and a focus indicator isn't meaningfully visible if a container clips it. [Blog](https://hidde.blog/component-conformance/).
- The US Web Design System team notes that using the same component twice on a page can produce duplicate accessible names. [Discussion](https://github.com/uswds/uswds/discussions/5759).
- "Why Accessible Components Don't Guarantee Accessible Systems" (Design Systems Collective): failures emerge from how components behave together.

**What we take:** the phenomenon. The id-collision counterexample formalises exactly the failure de Vries describes.

**What appears new:** stating the conditions precisely and proving them. Lean proves that a whole class of checks (stable, id-based ones) composes exactly when ids don't collide; that wrapping in `aria-hidden` is safe exactly when nothing focusable is inside; and that embedding is safe when components declare their own language.

## 8. Language models and agents for WCAG evaluation

- López-Gil and Pereira used a language model to evaluate three criteria that usually need manual checking: 1.1.1, 2.4.4 and 3.1.2.
- "Agentic Web Accessibility Auditing" (arXiv 2026) assigns one agent per criterion, with an evidence record.

**Relevance:** this is evidence for the principle that semantic doesn't mean human. Those three criteria are classified *semantic* here, and they're being automated. The ACT data agrees: the only obligations automated tools can currently *establish* are semantic ones.

## 9. Proof-flavoured accessibility tools

- **ProofA11y** (GitHub prototype): describes "proof-carrying repair contracts" with machine-checkable postconditions for the criteria it supports. It's a prototype, and its stated goal of fixing every WCAG violation perfectly is the kind of claim this project's review process exists to test. [Repository](https://github.com/sridevinalagarla/AARE-project).

## What appears new here, as far as this search found

1. **WCAG's own text as the object of machine-checked proof**: its wiring, its glossary's single circular definition, its claims about its own numbering, and an interpretive dependency of 2.1.2 on a word it uses without linking to a definition.
2. **Proved composition conditions for accessibility properties**, with proved counterexamples, as a foundation for accessibility by construction.
3. **A reproducible, adversarially tested measurement of verifiability**: obligations traced to the normative text, logic formulas, ACT-evidenced detection separated from establishment, sensitivity analysis, and regression tests that deliberately damage the method.

## What is not new

- Modelling interfaces as state machines and proving things about them (section 2).
- Modelling keyboard focus as a graph (section 4).
- Knowing that accessible components can make inaccessible pages (section 7).
- Formalising normative text (section 1).
- Doubting automated-coverage percentages (section 6).

The combination, and its application to accessibility by construction, is where this project's contribution would lie, if it survives scrutiny.
