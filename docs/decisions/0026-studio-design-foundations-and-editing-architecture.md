# 0026 Studio Design Foundations and Three-Tier Reading & Editing Architecture

Purpose: any human contributor or coding agent designing a new frontend feature—even when no pre-built component or handbook sample exists—derives an interface that keeps creative content dominant, surfaces calm, geometry still, and controls matched to the data's domain nature instead of collapsing into enterprise CRUD forms.

Status: established 2026-12-05 by owner confirmation of the design philosophy and rollout plan (records 1 and 2). Application state: authoritative rules written in `feat/foundations-v2`; interactive `00 / FOUNDATIONS` handbook showcase and `core/tests/` rule checks applied on the same branch.
Date: 2026-12-05
Module: core/rules
Supersedes in part: [decision 0025](0025-edit-form.md) (superseding `EditForm` as the universal editing rule across profile, inspector and look views; marked in place) and reorganizes `core/rules/UI-RULES.md` from `v0.12`/`v0.13` to `v1.0`. No goal record applies.

## Owner records

1. **2026-12-05**, rejecting `EditForm` (decision 0025) as the finished answer and directing the evolution into a Spectrum-style first-principles manual: 「这点不是, 还没有优化完,这是我最不满意的地方 / 我需要你再看casting里面正在做的新的callback这款产品, 理解有哪些功能要做什么, 本质上其实和故事工作台是一个性质, 甚至可能将这个产品扩展成story forge, 因为现在做的是故事创作流程中的一环. / 然后我需要你深度调研UI/UX设计的先进理论, 我需要将我的整套设计进化成一套由第一性的设计原理支撑的设计理念和规范, 然后我想出一套类似于spectrum这样的原则说明书. 可以在遇到任何前端功能时, 哪怕没有现成的组件或者模版, agent可以根据这套理念, 自己就能做出符合预期的前端界面来.」
   Gloss: "That point is wrong—it is not finished optimising yet, and it is what I am most dissatisfied with. Look at the new Callback product being built inside casting to understand what features it has and what it does; in essence it is of the same nature as the Story Forge workbench, and may even expand into Story Forge, because it is one link in the story-creation workflow. Then deeply research advanced UI/UX design theory: I need my entire design evolved into a design philosophy and specification backed by first-principles design laws, and I want a Spectrum-like principles manual so that when facing any frontend feature—even without a ready-made component or template—an agent can derive an interface that meets expectations on its own."
2. **2026-12-05**, after reviewing the Foundations draft and rollout plan: 「我看了, 没看出什么问题, 怎么落地?」 / 「我看了落地plan没问题」 / 「确认」
   Gloss: "I read it and saw no issues; how do we land it?" / "I read the rollout plan and it is fine." / "Confirmed."

## Decisions

### D1. `core/rules/FOUNDATIONS.md` is the authoritative first-principles constitution

Serves: enabling deterministic UI derivation for un-templated features.

`core/rules/FOUNDATIONS.md` establishes:
1. **Product ontology**: Spatial AI Creative Studio (unifying Story Forge and Callback along one story-creation pipeline: Script -> Spine -> Spatial Canvas -> Casting/Sculpt -> Look/Continuity -> Audition -> Storyboard/Timeline -> Copilot/Blueprint).
2. **Four First-Principles Axioms (`P1–P4`)**:
   - `P1` Content Sovereignty & Calm Instruments (Gestalt Figure-Ground, Beaudouin-Lafon Instrumental Interaction, Calm Technology).
   - `P2` Signal-to-Noise & Zero-Ornament Hierarchy (Tufte Data-Ink Ratio, Sweller Cognitive Load Theory, Spectrum 2 Attention Hierarchy).
   - `P3` Spatial Constancy & Direct Physics (Rasmussen Ecological Interface Design, Zero CLS, Apple Fluid Interfaces).
   - `P4` Mixed-Initiative Human-AI Co-Creation (Horvitz Mixed-Initiative UI: always-in-front Copilot, transparent AI proposals, low-friction human override & restore, honest async progress).
3. **Ten Foundations (`F1–F10`)**: Attention Hierarchy (`L0–L4`), App Frame & Z-Axis Layers, Surface Allocation & One-Fact-One-Home, Three-Tier Reading & Editing Architecture, Color & Surfaces, Bilingual Typography & Rhythm, Layout/Density & Give-Way Physics, Behavior & Adaptive Motion, Five States & Async Honesty, and Design Data & Executable Registry.
4. **Agent 6-Step Generative Playbook & 12-Item Pre-Delivery Veto Gate**: mandatory derivation protocol whenever an agent builds a feature without an existing template.

### D2. F4 Three-Tier Reading & Editing Architecture supersedes `0025 EditForm` as the universal editing pattern

Serves: record 1 (eliminating the layout explosion and heavy Save-scroll friction of turning studio property inspectors into batch CRUD forms).

Every editable datum maps to one of three paradigms by domain nature:
1. **Tier I — Direct Inspector Controls (zero mode switch, zero Save button)**: Bounded discrete enums, switches, bipolar scales, numeric ranges and unit numbers (e.g., drama settings, gender, age range, height/skin band, appearance axes, temperament degrees, model parameters) render in compact aligned rows (`InspectorRow`) whose read state IS the quiet recessed control (`Select`, `Segmented`, `NumberField`, `Slider`, `RangeSlider`, `ColorSwatch`). Selection or slider release commits immediately with debounce and optimistic feedback, showing a quiet override dot and hover `Restore AI value` action whenever diverged from AI output.
2. **Tier II — Progressive Prose & Scoped Popover Refinement (zero whole-card explosion)**:
   - First-order narrative text (biography, facial prose, look item description) reads as calm prose at rest; clicking that single item converts ONLY that item in place to a width-matched auto-resizing `Textarea` (blur or `Cmd/Ctrl+Enter` saves, `Esc` reverts), leaving sibling rows untouched.
   - Second-order AI guardrails (such as per-axis `须有` / `忌` must/must-not notes) never expand into stacked multi-line form fields inside a card; they fold into a single quiet indicator/summary line and open an anchored frosted `Popover` editor on demand.
   - Media-prompt dual cards keep full-bleed media dominant with a top-left `Prompt` overlay toggle (defaulting on when no media exists, off once generated).
3. **Tier III — Transactional Commit Form (`Form` + `Field`)**: Reserved strictly for creating/importing entities, credential binding (API keys), billing/destructive actions, or tightly coupled multi-field atomic commits requiring joint validation before side effects.

Existing `EditForm` (`templates/react/src/ui/editForm.tsx`) stays exported as `@deprecated` during migration so downstream consumers (`casting-front`) do not break before their Wave 3 migration, and is retired as the recommended inspector pattern.

### D3. `core/rules/UI-RULES.md` v1.0 reorganizes quantitative rules under `F1–F10`

Serves: single coherent rulebook without chronological patch drift.

`core/rules/UI-RULES.md` advances to `v1.0`, incorporating the five-state, three-tier ink, dismissal-stack and motion-degradation rules (rules 32–37 from decision 0023) and superseding rule 38 in place with F4's three-tier editing rule, organized under `F1–F10` while keeping stable rule numbers for historical references.

### D4. Mandatory pre-coding derivation declaration in `AGENTS.md`

Serves: ensuring agents execute `FOUNDATIONS.md` rather than treating it as passive documentation.

Root `AGENTS.md` requires any agent designing or building an un-templated frontend surface to state three explicit derivations before coding: (1) target host surface and give-way relation (`F3`/`F7`), (2) `L0` subject and unique `L1` signal action (`F1`), and (3) per-field `F4` Tier I / II / III mapping.

## Acceptance

- A1: `core/rules/FOUNDATIONS.md`, `core/rules/UI-RULES.md` (`v1.0`), `AGENTS.md` and `docs/decisions/0025-edit-form.md` (with in-place supersession marks) are present, UTF-8 without BOM, LF-only, and written in authoritative English.
- A2: The React handbook renders section `00 / FOUNDATIONS` (`#foundations`) demonstrating `P1–P4`, `L0–L4` attention ladder, `F2/F3` spatial layers and an interactive side-by-side demo of `F4` Tiers I, II and III in light/dark themes, `zh`/`en`, and `1440px`/`390px`.
- A3: `python3 -m unittest discover -s core/tests` asserts `FOUNDATIONS.md` presence, `UI-RULES v1.0`, and zero CRLF.
