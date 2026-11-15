# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/). Each released
version matches a Git tag `vX.Y.Z`. The plugin release version is distinct
from the methodology version of each skill.

## [Unreleased]

## [0.4.0] - 2026-11-15

### Added

- `chatbot` methodology 0.1: a read-only question session on the project
  memory. It reads every document of `_sources/` (including meeting
  transcripts and minutes) and every artefact of `_project-design/`, and
  answers each question with **Answer**, **Source** (document § and page,
  meeting date and `hh:mm:ss` minute or line, artefact section), and a
  **Follow-up question** only when the answer is unclear. The session ends
  when the user says it is finished; on a doubtful message the skill asks
  whether to leave the session. Works in Codex and Claude Code.

## [0.3.0] - 2026-11-15

### Added

- `functional-design` methodology 0.3 creates `_project-design/product-backlog.md`
  from every row of the Canvas 5.2 and 5.3 tables, with a stable ID, a Scope
  column, and empty Effort, Value, and Priority columns filled by the user.
  Before creating it, the skill asks for the scales: Effort in ideal days or
  story points, Value in MoSCoW or T-shirt size (XS to XL), and Priority as an
  integer (upper bound asked, 5 by default, 1 being the highest priority) or T-shirt size. The column labels
  and preamble carry the chosen scales; an update reuses them. The backlog and the Functional Design inventory 2.2 stay
  synchronized; inventory 2.2 opens with a link to the backlog and now uses
  `Application` and `Scope` columns.
- Canvas freeze: when the first downstream step starts, the user is asked
  whether to freeze the approved Canvas. The decision is recorded with the new
  `set-canvas-freeze` workflow command and in the Functional Design controls.
  A frozen Canvas changes only on the user's express request or an accepted
  proposal (`project-framing` methodology 0.8).

## [0.2.0] - 2026-11-10

### Changed

- Aligned the Project Canvas on the format stabilized by hand on a real
  pre-sales project: `project-framing` methodology 0.7 and
  `document-project-canvas` methodology 0.3.
- The Canvas opens with the title `Project Canvas — <project>, <project
  purpose>`, a short preamble, and the list of its ten parts; sections and
  subsections are numbered (`1.`, `1.1`…), with fixed subsections for Users
  (4.1 Populations) and Technical Constraints (6.1 stack, 6.2 constraints by
  theme, 6.3 infrastructure, 6.4 data migration).
- Functional Scope now has 5.1 `Application | Module`, then 5.2 MVP and 5.3
  Outside MVP tables with `Application | Module | Feature | Short description
  | Profile | Source | Verified` columns. The Verified column is created empty
  and is never written by the plugin.
- Outside MVP describes removals and exclusions in referenced prose; its table
  holds only options, future evolutions, and deferred systems.
- Questions use `No. | Application | Module | Question | Answers provided`.
- Decisions list only decisions actually taken, or show a Sprint 0 note with
  an empty table.
- `_sources/` no longer creates a `documents/` subdirectory: users organize it
  freely, every document of the tree is indexed, and `add-local` accepts an
  optional `--subdirectory`.

### Removed

- The rule hiding source references: the Canvas now shows human-readable
  references (Source column, `(§x p.y)`, `(question N)`); internal
  identifiers, normalization labels, and arbitration history stay forbidden.
- The `[Nouveau]` marker, the "Removed, replaced by…" Outside MVP rows, the
  included-services list, and the prohibition on stating a settled stack.
- The Downstream Readiness block from the Canvas and its documents; the
  readiness assessment is now given in the delivery message.

## [0.1.0] - 2026-09-29

First tagged release. It gathers every change since the initial scaffolding of
2026-07-23.

### Added

- Added the initial plugin structure.
- Added the Codex manifest.
- Added the Claude Code manifest.
- Added the initial orchestration and specialized skill scaffolding.
- Added shared-resource placeholders and conventions.
- Added Spec Kit integration placeholders and architectural boundaries.
- Added root `AGENTS.md` and `CLAUDE.md` entry points that direct Codex and
  Claude to the single continuity source in `development/PROJECT_CONTEXT.md`.
- Defined the boundary between development examples and approved skill
  references used at runtime.
- Added a cross-conversation project context and simplified manual tests to
  one Markdown file per skill.
- Implemented `project-framing` methodology version 0.1 with proportionate
  questioning, uncertainty-aware framing, lifecycle separation, traceable
  outputs, four fixture validations, and a real-project manual test workbook.
- Added the initial French terminology companion for all canonical concepts,
  shared-model labels, and localization fallback rules.
- Defined version 0.1 of the Minimal Normalized Project Model with shared
  elements, relationships, normalization status, lifecycle perspective, and
  Knowledge Model traceability.
- Defined version 0.1 of the Minimal Knowledge Model for assertions,
  provenance, epistemic state, contradiction, coexistence, and traceability.
- Defined version 0.1 of the corpus-driven Canonical Domain Model with 22
  shared concepts and explicit exclusions.
- Accepted the layered Source Documents, Knowledge Model, Project Model, and
  Generated Artefacts information architecture.
- Added golden-output governance, regression classification, release
  validation, and execution-history conventions.
- Added repository-wide and skill-specific quality checklists.
- Added shared scenarios for Codex and Claude Code.
- Added four fictional, fully anonymized, multi-artefact permanent regression
  fixtures representing realistic consulting inputs.
- Added the documentation-first testing strategy.
- Documented the separation between design skills and future
  document-specific restitution skills.
- Added runtime Project Canvas guidance and a short fictional structural
  example, including readiness and traceable later-adjustment rules.
- Extended fixture scenarios, quality criteria, and the manual replay to test
  `project-framing` and `document-project-canvas` sequentially.
- Implemented `document-project-canvas` methodology version 0.1 for verified
  native Markdown, Microsoft Word, and Google Docs restitution from a
  validated Project Canvas without changing business knowledge.
- Defined Shared Document Model version 0.1 as the discipline-neutral contract
  for business artefacts, documents, formats, templates, traceability, and all
  current or future document skills.
- Added the official Plugin Architecture Overview v1.0 and a complete
  coherence review of models, skills, artefact ownership, document ownership,
  flows, dependencies, boundaries, and roadmap readiness.
- Added the `_project-design/` target-project workspace convention for all
  durable Markdown artefacts and documents generated by the plugin.
- Added a concise pre-execution brief for every skill covering the selected
  capability, inputs, generated deliverables, and user-supplied models or
  templates.
- Implemented the guided `project-design` entry with explicit consent, safe
  idempotent `_project-design/` initialization, default `project-framing`
  selection, documentary-output choice, and specialized-skill handoff.
- Added `_project-design/project-design-state.json` for non-business control
  state only, with atomic updates and no project, source, question, answer, or
  Canvas content.
- Added explicit framing-iteration preparation, pending-answer,
  question-batch closure, and iteration-completion phases so existing Canvas
  questions resume safely across conversations, partial answers and explicit
  deferrals remain distinct, and every necessary question can be presented
  without an arbitrary numeric cap.
- Added runtime structure, quality checklist, fictional example, automated
  contract checks, all-four-fixture observations, and a manual creation/update
  replay without changing Golden Outputs.
- Added stable identifiers, change-history rules, actors and roles, global
  Processes, the product-module-feature inventory, detailed feature
  specifications, interfaces and fields, Business Rules, acceptance criteria,
  and a single global message catalog.
- Implemented `functional-design` methodology version 0.1 for creation,
  review, and controlled evolution of a living Functional Design artefact.
- Added a project-manager interaction contract for grounded recommendations,
  decision consequences, progressive answers, reuse of explicit setup choices,
  reviewable approval, and an actionable direct functional-design handoff.

### Changed

- Expanded the cross-conversation context with the prompt history, future
  roadmap, deferred decisions, and runtime-example policy.
- Made runtime quality contracts self-contained so the installed plugin no
  longer depends on fixtures or development checklists.
- Isolated the installable plugin under `plugins/project-design/`, moved
  versioned development resources under `development/`, added an ignored
  `.local/` workspace, and added a repository marketplace entry.
- Updated the four fixture scenarios, quality contracts, and manual tests for
  Project Canvas validation without changing Golden Outputs.
- Recorded the earlier generic documentary-orchestrator option, now
  superseded by the discipline-specific architecture.
- Repositioned `project-framing` as the first project-design step and made a
  ten-section Project Canvas its primary Markdown artefact.
- Audited and clarified the documented skill architecture, installed versus
  future capability status, design-versus-restitution boundary, and separate
  documentary roadmap before the definitive discipline-specific decision.
- Replaced the former generic documentary-orchestration placeholder with four
  discipline-specific document-skill placeholders and made the
  business-artefact/document boundary definitive.
- Made `project-framing` present the ten Canvas chapters, accept a project
  description or sources, and co-construct the Canvas through focused
  question-and-answer rounds before optional Word or Google Docs restitution.
- Advanced guided-entry/framing/functional methodology revisions to 0.5/0.6/0.2;
  plugin release versions and installed copies are unchanged.
- Distinguished active and explicitly deferred Canvas questions on resumption
  and corrected a conflicting reference that made saved readiness optional.
- Rewrote the root README in French on the Globalis marketplace model:
  installation-first layout, corrected Codex and Claude Code install and
  update commands, skill table, example prompts, and maintainer checks.
- Moved the primary Git remote to
  `git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git`.
- Restructured this changelog on the Keep a Changelog format.

### Fixed

- Reject invalid Word packages before recording completed delivery; retain
  native rendering and semantic verification as separate required checks.

[Unreleased]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/compare/v0.4.0...main
[0.4.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.4.0
[0.3.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.3.0
[0.2.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.2.0
[0.1.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.1.0
