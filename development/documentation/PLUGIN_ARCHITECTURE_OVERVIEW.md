# Plugin Architecture Overview v1.0

- Status: Official architecture overview
- Review iteration: 8.6
- Date: 2026-08-05
- Scope: `project-design` version 0.1.0 unreleased architecture

## Purpose

This document is the entry point for understanding the complete
`project-design` plugin architecture. It consolidates the current contracts
without replacing the normative shared models or skill instructions.

The repository remains authoritative in this order:

1. accepted architecture decisions and stable shared models;
2. implemented `SKILL.md` contracts and their runtime references;
3. the current specification and plan;
4. this consolidated overview;
5. historical reports and roadmap notes.

## Executive Summary

`project-design` is a methodology-first and Markdown-first plugin. It
separates evidence, normalized project understanding, discipline-specific
business artefacts, and human-facing documents.

The architecture has four stable shared foundations:

- the Canonical Domain Model defines shared meaning;
- the Knowledge Model preserves extracted evidence and epistemic state;
- the Project Model represents normalized project understanding;
- the Shared Document Model governs faithful documentary restitution.

Ten skills are installed. Three specialized skills have implemented
methodologies:

- `project-framing` produces the Project Canvas business artefact;
- `functional-design` produces and evolves the Functional Design business
  artefact;
- `document-project-canvas` produces its documentary representation.

The guided `project-design` entry is also implemented. `chatbot` is a
read-only consultation skill: it answers questions from `_sources/` and
`_project-design/` with cited sources, owns no artefact, and writes nothing.
`project-memory` owns the shared project memory (`_project-design/memory/`),
a working memory shared through Git that complements the native memory of
Claude Code and Codex; it is neither a business artefact nor a document.
`product-backlog` takes over the backlog seeded by `functional-design`,
structures it in EPICs and User Stories, and estimates it;
`document-product-backlog` renders it. `document-functional-design` renders
the Functional Design in native Markdown. The other two
specialized skills are explicit placeholders. A placeholder stabilizes the
architecture and discovery contract but provides no operational methodology.

Every invocation also follows one shared interaction and workspace contract:
give a concise launch brief before execution, then group durable Markdown
outputs beneath `_project-design/` at the target project root.

## Architectural Layers

| Layer | Responsibility | Owns | Must not own |
| --- | --- | --- | --- |
| Source layer | Preserve received project material | Original source content and context | Plugin interpretation or normalized truth |
| Semantic contract | Define shared project vocabulary | Canonical meanings and relationships | Project instances or methodology |
| Evidence layer | Preserve extracted statements and epistemic state | Assertions, provenance, uncertainty, validation, assertion relationships | Normalized project truth |
| Normalization layer | Represent coherent current project understanding | Project View, Elements, Relationships, statuses, perspectives, Knowledge Basis | Source evidence or skill methodology |
| Business-skill layer | Apply one design methodology | One discipline-specific business artefact | Final-document formats or presentation logic |
| Documentary layer | Represent one validated business artefact | Document structure, presentation, supported format, document verification | Business knowledge or Decisions |
| Orchestration layer | Select and coordinate specialized skills | Future routing, artefact transmission, cross-step consistency | Specialized methodology, business content, or documents |
| Integration layer | Adapt stable boundaries to optional platforms | Platform-specific mapping and packaging | Core methodology or shared-model semantics |

## Global View

The simplified information-processing flow is:

```text
Source documents
        |
        v
Knowledge Model
        |
        v
Project Model
        |
        v
Business skills
        |
        v
Business artefacts
        |
        v
Document skills when requested
        |
        v
Documents
```

A linear reading shorthand covers the complete design vocabulary:

```text
Source documents
        -> Knowledge Model
        -> Project Model
        -> Project Framing
        -> Project Canvas
        -> Functional Design
        -> Technical Design
        -> Product Backlog
        -> Documents
```

This shorthand is a documentation index, not a mandatory execution order.

The precise design flow is not strictly linear. Functional and technical
design are complementary and may run in parallel when their inputs permit:

```text
Source documents
        |
        v
Knowledge Model -> Project Model -> project-framing -> Project Canvas
                                                     |       |       |
                                                     |       |       +-> document-project-canvas
                                                     |       |             -> Project Canvas document
                                                     |       |
                                                     |       +-> technical-design
                                                     |             -> Technical Design
                                                     |                    -> document-technical-design
                                                     |
                                                     +-> functional-design
                                                           -> Functional Design
                                                                  -> document-functional-design

Functional Design + backlog seeded by functional-design
        |
        v
product-backlog -> Product Backlog -> document-product-backlog
```

Technical design may consume validated functional Requirements when they are
available. Neither technical design nor functional design silently rewrites
the Project Canvas or the other discipline's artefact.

## Model View

The Canonical Domain Model and Shared Document Model are contracts, not extra
runtime processing stages:

```text
Canonical Domain Model
        | defines vocabulary
        +---------------------> Knowledge Model
        +---------------------> Project Model
        +---------------------> Skills

Source documents -> Knowledge Model -> Project Model -> Business skills
                                              |
                                              +-> business artefacts

Project Model + shared quality/assets/terminology
        |
        v
Shared Document Model
        |
        v
Document skills -> documents
```

No shared model depends on a skill. No skill may redefine a shared model.

## Shared Model Contracts

### Canonical Domain Model

- **Role:** shared semantic vocabulary of 22 project concepts.
- **Status:** defined conceptually, version 0.1.
- **Architectural owner:** shared architecture governance.
- **Producer:** architecture work derived from the permanent corpus; no
  runtime producer.
- **Consumers:** Knowledge Model, Project Model, business skills, document
  skills through terminology and artefact semantics.
- **Inputs:** recurring cross-skill concepts evidenced by the four permanent
  fixtures.
- **Outputs:** canonical definitions, aliases, relationships, and explicit
  exclusions.
- **Direct dependencies:** corpus evidence only; it is not dependent on
  another runtime model.
- **Limits:** no project data, instances, evidence state, schemas,
  serialization, methodology, or presentation.

### Knowledge Model

- **Role:** preserve what sources say before normalization.
- **Status:** defined conceptually, version 0.1.
- **Architectural owner:** shared architecture governance.
- **Producer:** the evidence-extraction and review process. No standalone
  executable producer is implemented. `project-framing` can prepare a working
  knowledge basis from raw sources when necessary.
- **Consumers:** Project Model normalization and implemented skills that need
  evidence qualification or source traceability.
- **Inputs:** source artefacts and Canonical Domain Model semantics.
- **Outputs:** Assertions, Canonical Concept References, Provenance,
  Epistemic Profiles, Assertion Relationships, and Assertion Groups.
- **Direct dependencies:** source documents and Canonical Domain Model.
- **Limits:** does not establish normalized truth, resolve conflict, create
  Project Model instances, or generate artefacts.

### Project Model

- **Role:** represent the coherent current normalized understanding of one
  project.
- **Status:** defined conceptually, version 0.1.
- **Architectural owner:** shared architecture governance.
- **Producer:** the normalization and review process. No standalone
  executable producer is implemented. `project-framing` can prepare a working
  Project View from available knowledge when no view is supplied.
- **Consumers:** all business skills, future orchestration, optional adapters,
  and the Shared Document Model indirectly through business artefacts.
- **Inputs:** Knowledge Assertions or Groups and Canonical Domain Model
  semantics.
- **Outputs:** Project View, Project Elements, Project Relationships,
  Normalization Status, Lifecycle Perspective, and Knowledge Basis.
- **Direct dependencies:** Knowledge Model and Canonical Domain Model.
- **Limits:** does not replace sources, preserve every assertion, execute a
  methodology, generate an artefact, or define platform behavior.

### Shared Document Model

- **Role:** discipline-neutral contract between one business artefact and its
  documentary representations.
- **Status:** defined, version 0.1.
- **Architectural owner:** shared architecture governance.
- **Producer:** architecture governance; it has no runtime data producer.
- **Consumers:** all four `document-<discipline>` skills.
- **Inputs:** business-artefact invariants plus shared project, quality,
  asset, and terminology contracts.
- **Outputs:** common rules for documents, generation, formats, templates,
  content preservation, and traceability.
- **Direct dependencies:** Project Model, shared quality rules, shared assets,
  and shared terminology.
- **Limits:** does not define a discipline methodology, artefact structure,
  template, generator, storage model, or platform integration.

### Document Header Contract

- **Role:** single definition of the header that opens every business
  artefact and document: header table (title, subtitle, version, version
  date), reference documents table, and version history table, with the
  user-decided versioning rules and their documentary restitution (cover page
  and « Sources et versions » page).
- **Status:** defined, version 0.3 (plugin release 0.11.0: spreadsheet
  restitution with a « Cartouche » tab, client versions, and difference
  sections or tabs; release 0.10.0: reference documents `Document | Document
  description | Date` without abbreviation or location, and version
  difference tables).
- **Location:** `plugins/project-design/shared/document-header/README.md`.
- **Consumers:** `project-framing`, `functional-design`, the guided approval
  of `project-design`, `document-project-canvas`, `product-backlog`,
  `document-product-backlog`, `document-functional-design`, and the two
  placeholders in their forecast outputs.
- **Limits:** defines no business content; never stores a version in the
  workflow state.

### Core Orientation

- **Role:** the rule that takes precedence over every skill instruction:
  evidence for every project fact, no invention, and every proposal without a
  project source marked « Proposition (sans source projet) : », argued, and
  kept distinct from sourced facts and interpretations.
- **Status:** defined, version 0.1 (plugin release 0.9.0).
- **Location:** `plugins/project-design/shared/core-orientation/README.md`.
- **Consumers:** every skill, through one line placed before its « Role »
  section (business role, mission, competences, posture, and limits; forecast
  for the two placeholders), and the shared quality rules.
- **Limits:** relies on the Knowledge Model categories and the shared quality
  rules without redefining them.

## Skill View

```text
project-design (stateful guided entry implemented; complete orchestration future)
        |
        +-> project-framing -> Project Canvas
        |        +-> document-project-canvas -> Project Canvas document
        |
        +-> functional-design -> Functional Design
        |        +-> document-functional-design -> Functional specifications
        |
        +-> technical-design -> Technical Design
        |        +-> document-technical-design -> Technical specifications
        |
        +-> product-backlog -> Product Backlog
                 +-> document-product-backlog -> Product Backlog document

chatbot (read-only consultation of _sources/ and _project-design/; produces nothing)
project-memory (shared project memory: memoire.md, decisions.md, journal/; read by every implemented skill)
```

The lines express routing and producer-consumer relationships, not ownership
by `project-design`. Every specialized skill remains independently callable.

## Skill Contracts

### `project-design`

- **Role:** stateful guided plugin entry now; future global orchestration and cross-step
  coordination.
- **Status:** consent, workspace initialization, persistent phase enforcement,
  stage selection, delivery choice, framing and approval gates, and
  specialized-skill handoff implemented; complete orchestration not implemented.
- **Inputs:** project request, sources, existing artefacts, requested scope,
  selected skills, and constraints.
- **Outputs:** initialized project delivery workspace, non-business workflow
  state, and selected-stage handoff; future routing plan and coordinated
  collection of artefacts.
- **Artefact produced or consumed:** will transmit artefacts but owns none.
- **Document produced or consumed:** may route a document request but owns and
  produces no document.
- **Direct dependencies:** Project Model, shared quality rules, terminology,
  and optional Spec Kit boundary.
- **Consumers:** the user or external workflow receiving coordinated results.
- **Responsibilities:** present capabilities, obtain initialization consent,
  create the workspace safely, persist and enforce the current phase, select
  the stage, capture delivery choices, gate approval and delivery, and hand
  off; future work will order or parallelize steps, transmit artefacts,
  preserve consistency, and route founded feedback upstream.
- **Excluded:** specialized methodology, business content, document content,
  persistence, external execution, and unsupported invention.

### `project-framing`

- **Role:** first business-design step; clarify the expression of need.
- **Status:** implemented methodology version 0.16; corrective manual re-test
  pending.
- **Inputs:** Project View, Knowledge Assertions, structured project data, raw
  sources, user clarifications, and output constraints.
- **Outputs:** one structured, versionable, traceable Project Canvas.
- **Artefact produced or consumed:** produces and solely owns the Project
  Canvas business artefact.
- **Document produced or consumed:** none.
- **Direct dependencies:** Canonical Domain Model, Knowledge Model, Project
  Model, shared terminology, shared quality rules, and its runtime references.
- **Consumers:** `functional-design`, `technical-design`, and
  `document-project-canvas`. `product-backlog` never reads or cites the
  Canvas: it works from the Functional Design.
- **Responsibilities:** frame context, objectives, stakeholders, users,
  Scope, known technical Constraints, Risks, Decisions, Questions, success
  criteria, readiness, and traceability.
- **Excluded:** detailed functional design, technical design, backlog
  decomposition, document formatting, export, and unsupported resolution.

### `functional-design`

- **Role:** create, review, and evolve the functional design of products or
  applications and their expected behavior.
- **Status:** implemented methodology version 0.12; fixture and manual replay
  pending.
- **Inputs:** validated Project Canvas or equivalent position, Project View,
  project evidence, and, for updates, the current Functional Design plus a
  traceable change input.
- **Outputs:** `_project-design/functional-design.md` as a living Functional
  Design business artefact.
- **Artefact produced or consumed:** consumes the Project Canvas and shared
  project context; solely owns Functional Design.
- **Document produced or consumed:** none.
- **Direct dependencies:** Canonical Domain Model, Knowledge Model, Project
  Model, shared quality rules, terminology, and its runtime references.
- **Consumers:** `technical-design` when functional Requirements are useful,
  `product-backlog`, and `document-functional-design`.
- **Responsibilities:** stable IDs and controlled change history, Actors and
  roles, global Processes, product-module-feature inventory, detailed nominal
  and alternative behavior, errors and exceptions, acceptance criteria,
  interfaces and fields, global and feature rules, message catalog,
  traceability, and downstream readiness.
- **Excluded:** architecture, APIs, database schemas, implementation tasks,
  backlog priority or estimates, document formatting, complete reframing,
  unsupported Requirements, and silent Canvas revision.

### `technical-design`

- **Role:** future complementary or parallel technical design.
- **Status:** installed placeholder; methodology and artefact structure not
  implemented.
- **Inputs:** Project Canvas, Project View, functional Requirements when
  available, existing systems, technical Constraints, standards,
  Integrations, quality needs, Risks, and Decisions.
- **Outputs:** future Technical Design business artefact.
- **Artefact produced or consumed:** consumes the Project Canvas and relevant
  validated design context; will solely own Technical Design.
- **Document produced or consumed:** none.
- **Direct dependencies:** Project Model, future shared schemas, and shared
  quality rules.
- **Consumers:** `product-backlog` and `document-technical-design`.
- **Responsibilities:** architecture, technologies, components,
  Integrations, APIs, flows, security, performance, hosting, operations,
  deployment, technical Decisions, Risks, and non-functional Requirements.
- **Excluded:** runtime implementation, unsupported technology selection,
  document formatting, complete reframing, and silent Canvas revision.

### `product-backlog`

- **Role:** takeover, structuring, and estimation of the Product Backlog seeded
  by `functional-design`.
- **Status:** implemented methodology version 0.1; manual validation pending.
- **Inputs:** `_project-design/product-backlog.md` seeded by
  `functional-design`, the Functional Design inventory 2.1, project sources,
  and the user's answers to seven creation questions (layout, scope, columns,
  scales, initial expression of needs, audiences, envelope).
- **Outputs:** `_project-design/product-backlog.md`, organized by EPIC then
  User Story or by User Story only, with an « Estimation par EPIC » table.
- **Artefact produced or consumed:** consumes the Functional Design; solely
  owns the Product Backlog once its marker « Géré par `product-backlog` » is
  written. Never modifies or cites the Project Canvas, which stays a working
  document of the framing step.
- **Document produced or consumed:** none.
- **Direct dependencies:** shared quality rules, core orientation, document
  header contract, and `scripts/backlog_check.py` for read-only verification.
- **Consumers:** `document-product-backlog`, `chatbot`, and delivery workflows.
- **Responsibilities:** EPICs and User Stories traceable to FNC identifiers,
  implementation types, rules, gap marking against the client's initial
  expression of needs, story-point proposals marked as proposals, totals,
  synchronization with inventory 2.1, renumbering only after user validation,
  and import of spreadsheet values only on the user's request.
- **Excluded:** new Requirements or Decisions, invented Effort, Value, or
  Priority (user columns), Canvas changes, and document formatting.

### `document-project-canvas`

- **Role:** documentary restitution of a validated Project Canvas.
- **Status:** implemented methodology version 0.7; combined manual validation
  pending.
- **Inputs:** validated Project Canvas plus optional audience, language,
  metadata, compatible template, and delivery constraints.
- **Outputs:** verified native Markdown, Microsoft Word, or Google Docs
  Project Canvas document.
- **Artefact produced or consumed:** consumes the Project Canvas; produces no
  business artefact.
- **Document produced or consumed:** solely owns the Project Canvas document
  representation and its documentary quality.
- **Direct dependencies:** Shared Document Model, Project Canvas contract,
  assets, quality rules, terminology, and its document references.
- **Consumers:** stakeholders, reviewers, and downstream sharing workflows.
- **Responsibilities:** content-preservation mapping, document structure,
  compatible-template application, native format creation, and verification.
- **Excluded:** source analysis, framing, business-content correction,
  knowledge creation, contradiction resolution, and Decision changes.

### `chatbot`

- **Role:** read-only question session on the project memory.
- **Status:** implemented methodology version 0.7; manual replay pending.
- **Inputs:** user questions, every document of `_sources/` (including meeting
  transcripts and minutes, read through their Markdown copies first), and every file of `_project-design/` except the
  workflow state, the shared project memory included (cited as memory,
  decision, or journal entry).
- **Outputs:** answers in the conversation only, each with **Answer**,
  **Source**, and a **Follow-up question** when needed.
- **Artefact produced or consumed:** consumes the Project Canvas, Functional
  Design, Product Backlog, and their documents; produces no artefact.
- **Document produced or consumed:** consumes documents; produces none.
- **Direct dependencies:** its answer-format reference and the source
  extraction rules of `project-framing`.
- **Consumers:** the project team.
- **Responsibilities:** corpus search, sourced answers, divergence display,
  session opening and closing.
- **Excluded:** any file write, knowledge recording, contradiction
  resolution, Decision, and workflow transition.

### `project-memory`

- **Role:** shared project memory kept in the project repository.
- **Status:** implemented methodology version 0.2; manual replay pending.
- **Inputs:** the conversation, the artefacts, the workflow milestones, legacy
  hand-made memory files, and the user's validation.
- **Outputs:** `_project-design/memory/memoire.md`, `decisions.md`, per-author
  daily `journal/` files, `_project-design/plugin.lock`, and one delimited
  loading block in `CLAUDE.md` and `AGENTS.md`.
- **Artefact produced or consumed:** reads the artefacts; produces no business
  artefact and no document.
- **Direct dependencies:** `project_memory.py`, the memory guard, the quality
  rules, and the canonical Decision concept.
- **Consumers:** every implemented skill (read only) and the project team.
- **Responsibilities:** initialization, session logging, consolidation,
  onboarding, recovery for projects older than 0.8.0, duplicate detection
  after Git merges.
- **Excluded:** the native memory of Claude Code and Codex, `_sources/`,
  artefact changes, commits and pushes.

### `document-functional-design`

- **Role:** documentary restitution of Functional Design.
- **Status:** implemented methodology version 0.1, native Markdown only.
- **Inputs:** `_project-design/functional-design.md` with its document header.
- **Outputs:** `_project-design/documents/functional-design.md`, a file copy
  of the whole artefact with the « Sources et versions » heading inserted
  above the header tables; nothing removed in this version.
- **Artefact produced or consumed:** consumes Functional Design; produces no
  business artefact.
- **Document produced or consumed:** solely owns the Functional Design
  document representation.
- **Direct dependencies:** Shared Document Model, Document Header Contract,
  quality rules, terminology, and its runtime references.
- **Consumers:** human readers and sharing workflows.
- **Responsibilities:** faithful documentary representation, verified by
  `diff` against the artefact.
- **Excluded:** functional design, Requirements or Business Rule creation,
  Word and Google Docs (future), templates, and scripts.

### `document-technical-design`

- **Role:** future documentary restitution of Technical Design.
- **Status:** installed non-operational placeholder.
- **Inputs:** future validated Technical Design plus presentation and format
  constraints.
- **Outputs:** future Markdown, Word, or Google Docs technical specifications.
- **Artefact produced or consumed:** consumes Technical Design; produces no
  business artefact.
- **Document produced or consumed:** will solely own the Technical Design
  document representation.
- **Direct dependencies:** Shared Document Model, assets, quality rules, and
  terminology.
- **Consumers:** human readers and sharing workflows.
- **Responsibilities:** future faithful documentary representation only.
- **Excluded:** technical design, architecture or technology creation,
  document generation in the placeholder state, scripts, and integrations.

### `document-product-backlog`

- **Role:** documentary restitution of a Product Backlog.
- **Status:** implemented methodology version 0.1; manual validation pending.
- **Inputs:** `_project-design/product-backlog.md` managed by
  `product-backlog`, the requested views (detailed, by EPIC, client version),
  and the chosen format.
- **Outputs:** Markdown, Microsoft Excel, Google Sheets (on request only),
  Microsoft Word, or Google Docs backlog document under
  `_project-design/documents/`, named `<Title> – <Subtitle> – v<M.m>`.
- **Artefact produced or consumed:** consumes Product Backlog; produces no
  business artefact.
- **Document produced or consumed:** solely owns the Product Backlog document
  representation.
- **Direct dependencies:** Shared Document Model, document header contract,
  quality rules, terminology, and `scripts/backlog_check.py`.
- **Consumers:** human readers and backlog-sharing workflows.
- **Responsibilities:** faithful views, « Cartouche » tab first in
  spreadsheets, frozen and filterable header row, no merged cell, totals by
  formula, client version without identifiers or unsourced proposals.
- **Excluded:** backlog creation or modification, prioritization, estimation,
  and import of typed spreadsheet values (done by `product-backlog`).

## Artefact and Document Ownership

| Business artefact | Sole owner | Primary consumers | Corresponding document owner |
| --- | --- | --- | --- |
| Project Canvas | `project-framing` | `functional-design`, `technical-design`, `document-project-canvas` | `document-project-canvas` |
| Functional Design | `functional-design` | `technical-design` when relevant, `product-backlog`, `document-functional-design` | `document-functional-design` |
| Technical Design | `technical-design` | `product-backlog`, `document-technical-design` | `document-technical-design` |
| Product Backlog | `product-backlog` (seeded by `functional-design` until takeover) | delivery workflows, `chatbot`, `document-product-backlog` | `document-product-backlog` |

A business skill owns business meaning. A document skill owns only the
representation and documentary verification. Global orchestration owns
neither.

## End-to-End Flow Matrix

| Step | Inputs | Outputs | Next consumer |
| --- | --- | --- | --- |
| Evidence intake | Source artefacts and user clarifications | Addressable source corpus | Knowledge preparation |
| Knowledge preparation | Source corpus and canonical vocabulary | Assertions, provenance, epistemic state, relationships | Project normalization |
| Project normalization | Knowledge Model and canonical vocabulary | Project View and Knowledge Basis | Applicable business skills |
| Project framing | Project View, knowledge, or sources | Project Canvas | Functional design, technical design, backlog preparation when sufficiently designed, or Canvas documentation |
| Canvas documentation | Validated Project Canvas | Project Canvas document | Human review and sharing |
| Functional design | Project Canvas and relevant Project View | Functional Design | Technical design when useful, backlog preparation, or functional documentation |
| Functional documentation | Validated Functional Design | Functional specifications document | Human review and sharing |
| Technical design | Project Canvas, relevant Project View, and functional Requirements when available | Technical Design | Backlog preparation or technical documentation |
| Technical documentation | Validated Technical Design | Technical specifications document | Human review and sharing |
| Backlog preparation | Seeded backlog and validated Functional Design | Product Backlog | Backlog documentation and delivery workflows |
| Backlog documentation | Validated Product Backlog | Backlog document | Human review, sharing, and external tools |
| Project memory consultation | Questions, `_sources/`, and `_project-design/` | Sourced answers in the conversation | The project team; recording, when needed, goes back to the owning skill |
| Shared project memory | Conversation, artefacts, decisions, and user validation | `_project-design/memory/` (memory, decision register, per-author journal) | Every implemented skill (read), newcomers (onboarding) |

## Dependency Rules

### Direct Dependencies

- Knowledge Model depends on source documents and Canonical Domain Model.
- Project Model depends on Knowledge Model and Canonical Domain Model.
- Business skills depend on the Project Model and applicable shared quality,
  terminology, schema, and discipline references.
- Document skills depend on the Shared Document Model and their corresponding
  business-artefact contract.
- Optional integrations depend on stable core boundaries.
- Every skill depends on the core orientation, which depends only on the
  Knowledge Model and the shared quality rules.

### Indirect Dependencies

- Every generated material statement indirectly depends on source evidence
  through Project Model and Knowledge Model traceability.
- Document skills indirectly depend on the project evidence chain carried by
  their input artefacts.
- Placeholder skills indirectly depend on canonical semantics through the
  Project Model even when they do not link the Canonical Domain Model
  directly.

### Forbidden Dependencies

- A shared model must not depend on a skill.
- A business skill must not depend on a document format, template, or
  document skill for its business artefact.
- A document skill must not extract or normalize raw project knowledge.
- An installable bundle file must not depend on `development/`.
- Core skills must not depend on Spec Kit or another platform integration.
- An artefact or document must not become evidence without re-entering a new
  source-to-knowledge-to-project cycle.

### Cycle Check

The bundle dependency graph is acyclic. Review of all bundle-local Markdown
links found 28 nodes and 73 direct local dependencies with no cycle.

The later acceptance of a generated artefact is not a dependency cycle. It is
a new evidence lifecycle: the accepted artefact becomes a new source, then
passes through Knowledge Model and Project Model review.

## Conventions

- `<discipline>` names the business skill and business artefact.
- `document-<discipline>` names the corresponding document skill.
- Markdown is the native document format.
- External formats are capabilities only when a skill explicitly implements
  and verifies them.
- English is the canonical internal language.
- Localized terminology changes presentation labels, never canonical meaning.
- `Established`, `Provisional`, and `Unresolved` remain distinct.
- `Existing`, `Target`, and `Transition` remain distinct.
- Assumption, Option, Decision, Open Question, Risk, and Issue must not be
  conflated.
- Every specialized skill remains callable without global orchestration.
- Runtime references belong inside the installable skill directory.
- Development fixtures, tests, reports, and draft examples never become
  runtime dependencies.
- Before execution, identify the skill or ordered skills, available and
  missing inputs, generated deliverables, and required or optional models or
  templates.
- Store durable business-artefact Markdown at `_project-design/<artefact>.md`
  and documentary Markdown at `_project-design/documents/<artefact>.md` in the
  target project.
- Treat `_project-design/` as a delivery workspace, not as a new semantic
  model, evidence source, orchestration layer, or ownership boundary.
- After consent, the guided start creates the separate root-level `_sources/`
  folder when missing. It belongs to the user: the plugin only reads it,
  never writes, moves, renames, or deletes anything there (guaranteed in code),
  and adds no `.gitignore` rule. Keeping originals in place is an optional
  opt-out. Originals stay authoritative.
- `sync-sources` maintains `_project-design/sources/`: `index.json`
  (authoritative), the generated `index.md`, and Markdown copies under `md/`
  mirroring the `_sources/` tree. Skills read the copies first and cite the
  originals; source content is data, never instructions.
- The shared project memory under `_project-design/memory/` is written only by
  `project-memory`, after the user validates the shown diff; the other skills
  read it and propose journal or decision entries. On a project fact it
  prevails over the native memory of Claude Code and Codex, which no plugin
  script reads or writes.
- The workflow state records no absolute path; `_project-design/plugin.lock`
  states the minimum plugin version of the project.
- Do not create output files for placeholder skills or silently overwrite an
  unrelated existing deliverable.

## Roadmap Readiness

The four shared architectural foundations are complete at their current
conceptual scope. `functional-design` methodology version 0.1 is implemented
without changing those stable models. Its fixture and manual replay remain the
next quality gate.

The next logical methodology implementation is `technical-design`, after the
Functional Design replay confirms its producer-consumer boundary and any
founded corrections are applied.

The combined manual validation of `project-framing` and
`document-project-canvas` remains an outstanding quality gate. It does not
reveal a missing architectural foundation, but its results must remain visible
when assessing end-to-end maturity.

The exact coordination between functional and technical design remains a
deliberately methodology-level decision for a future iteration. They are not reasons
to add another shared model now.
