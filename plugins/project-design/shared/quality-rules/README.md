# Shared Quality Rules

## Status

IMPLEMENTED - common verification contract version 0.1.

This directory defines common quality principles and traceability rules.
Skill-specific criteria remain in each implemented skill and will expand as
the remaining methodologies are defined.

Under the accepted
[common information architecture](../project-model/information-architecture.md),
the Knowledge Model distinguishes:

- Fact
- Interpretation
- Assumption
- Proposal
- Decision
- Open Question

Version 0.1 of these responsibilities, including provenance, confidence,
uncertainty, validation, and assertion relationships, is defined in the
[Minimal Knowledge Model](../knowledge-model/README.md).

The shared models and future methodologies must prohibit unsupported
invention, preserve source traceability, and prevent unresolved assumptions
from being represented as validated decisions.

Version 0.1 of the
[Minimal Normalized Project Model](../project-model/README.md) distinguishes
Established, Provisional, and Unresolved project information; Existing,
Target, and Transition perspectives; and Supporting, Qualifying, and Opposing
Knowledge Basis links.

Canonical meanings for Assumption, Option, Decision, and Open Question are
defined in the
[Canonical Domain Model](../terminology/canonical-domain-model.md). Fact,
Interpretation, and epistemic Proposal classification remain Knowledge Model
responsibilities.

## Common Verification Contract

Every installable methodology must:

- support material statements with source evidence or an explicit Knowledge
  Basis;
- preserve provenance and material opposing evidence;
- keep Established, Provisional, and Unresolved information distinct;
- keep Existing, Target, and Transition perspectives distinct;
- preserve unresolved contradictions until sufficient evidence and authority
  support a resolution;
- keep canonical distinctions such as Assumption, Option, Decision, Risk,
  Issue, Need, Requirement, Stakeholder, and Actor;
- avoid inventing owners, dates, measures, priorities, Constraints,
  Requirements, Business Rules, or Decisions;
- make missing information and uncertainty visible without treating source
  absence as proof that information does not exist;
- keep generated statements traceable through normalized project information
  and extracted knowledge to source artefacts;
- remain within the responsibility and downstream boundaries of the invoked
  skill.

Localized outputs must use the preferred terminology for the requested
language while preserving canonical distinctions. The initial mapping and
fallback rules are defined by the
[French terminology companion](../terminology/canonical-terms.fr.md).

Each implemented skill must keep its methodology-level quality contract inside
its installable directory. Development tests validate these contracts but are
not runtime dependencies.

## Invocation Brief

Before executing any `project-design` skill, give the user one short launch
brief that states:

- the selected skill or ordered set of skills and its immediate purpose;
- the inputs already available and any required input still missing;
- the business artefact, document, or other deliverable that will be produced;
- every model or template the user must provide, distinguishing required,
  optional, and replaced by a built-in default.

Keep this brief operational and concise. Do not restate the methodology. When
several skills are requested, present one combined brief in execution order.
Proceed without asking for redundant confirmation when all required inputs and
choices are available, except for the mandatory `project-design` consent gate
before workspace initialization. Ask only when consent or a missing required
input, format, or template choice would materially change or block the result.

For a placeholder skill, the brief must state that the methodology is not yet
implemented, name the forecast inputs and outputs, and clearly say that no
artefact or document will be generated.

## Project Workspace Delivery

When a skill generates a durable Markdown artefact or document for a target
project, create or reuse `_project-design/` at the root of that target project
only after the user has explicitly agreed to use the plugin for their project
specifications. A direct specialized-skill invocation must obtain this consent
before initializing a missing workspace; an existing workspace counts as a
prior project-level initialization but never as authorization to overwrite.
Never create this directory inside the installed plugin or Codex cache merely
because the skill is running from there.

The guided `project-design` workflow stores its non-business control state at
`_project-design/project-design-state.json`. Create and update it only through
the bundled state-machine script. It may contain consent, phase, choices,
input-presence flags, iteration counts, approval, delivery references, and
transition timestamps. It must never contain project descriptions, source
contents, question or answer text, Canvas statements, Decisions, or other
business knowledge. It also records whether the approved Canvas is frozen.

Use these stable default paths:

```text
_project-design/
├── project-design-state.json
├── project-canvas.md
├── functional-design.md
├── technical-design.md
├── product-backlog.md
└── documents/
    ├── project-canvas.md
    ├── functional-design.md
    ├── technical-design.md
    └── product-backlog.md
```

External document files use the same documentary directory, for example
`_project-design/documents/project-canvas.docx`. A native Google Doc remains in
Google Drive and is delivered by link; do not represent its link as a local
document file.

Only create files supported by an implemented skill and actually requested or
generated. Keep temporary notes, source copies, binaries, and confidential raw
inputs out of this directory. Store every durable Markdown output generated by
the plugin under `_project-design/`, including a Markdown source used as a
durable companion to an external-format document.

## Document Header

Every business artefact and every document generated under
`_project-design/` opens with the common header defined once in the
[Document Header Contract](../document-header/README.md): the header table
(title, subtitle, version, version date), the reference documents table, and
the version history table. A version is created only by the user's decision,
never by the skill, and never stored in the workflow state.

## Frozen Project Canvas

The Project Canvas is meant to be validated by the client. When the first
downstream step starts (for example `functional-design`), ask once whether to
freeze it and record the decision with the state-machine command
`set-canvas-freeze` when a guided state exists. The state stores only the
decision and its timestamp.

Once frozen, no skill modifies `_project-design/project-canvas.md` except on
the user's express request or after the user accepts a change proposed by a
skill. Scope then evolves in `_project-design/product-backlog.md` and in the
downstream artefacts. Unfreezing requires an explicit user decision
(`set-canvas-freeze --decision editable`).

## Source Workspace

Keep source intake separate from delivery. The centralized `_sources/`
workspace at the target project root is the default behavior: the guided
workflow creates it at start, together with `_project-design/`, once the user
has explicitly consented to use the plugin for the project. A direct
specialized-skill invocation without that consent never creates it. Keeping
sources at their original locations remains an optional opt-out that the user
may request; it is never a mandatory question and never deletes `_sources/`.

The source workspace has this stable structure:

```text
_sources/
├── source-index.md
├── links.md
└── …              # free organization: files and subdirectories chosen by the user
```

`source-index.md` and `links.md` are source-management metadata, not business
or documentary deliverables, and are therefore the only plugin-generated
Markdown exceptions to the `_project-design/` delivery rule. Add
`/_sources/` to the target project's `.gitignore` by default. Invite the user
to drop source documents anywhere in `_sources/`, organized freely in
subdirectories, or to provide links. Consider every document in `_sources/` and
its subdirectories and index each one in `source-index.md`. Copy a local file located
elsewhere only after explicit per-file approval, preserve its original, never
overwrite an existing destination, and record its original path and checksum.
Record Google Drive-native sources as links without exporting them unless the
user separately requests an export. The original source remains authoritative.

Do not overwrite an existing artefact or document silently. When the user is
explicitly revising the same deliverable, update it and preserve traceability.
Otherwise use a clear project-, baseline-, or version-qualified filename.

If the target project root is unavailable or not writable, deliver the content
through the active interface, state that `_project-design/` could not be
created, and provide the intended relative path. Do not claim that a file was
saved when it was not.
