# Project Design Plugin Bundle

This directory is the isolated installable bundle for the `project-design`
plugin.

## Official Skill Architecture

```text
skills/
├── project-design
├── chatbot
├── project-framing
├── functional-design
├── technical-design
├── product-backlog
├── document-project-canvas
├── document-functional-design
├── document-technical-design
└── document-product-backlog
```

`project-design` implements the guided entry into the plugin: it presents the
skills, obtains explicit consent, initializes `_project-design/`, proposes
step 1 `project-framing` by default, captures document preferences and the
source-storage strategy, persists each required transition, and hands work to
an implemented specialized skill.
Complete cross-step orchestration remains future work.

`chatbot` runs a read-only question session on the project memory: it reads
`_sources/` and `_project-design/` and answers each question with the answer,
its sources, and a follow-up question when the answer is unclear. It produces
no artefact and changes no file.

The four specialized business skills produce format-neutral business
artefacts and own project knowledge. The four `document-` skills
consume their corresponding validated artefacts and apply document structure,
formatting, an optional template, and an output format without changing
business knowledge when their methodology is implemented.

The mandatory naming convention is:

```text
<discipline>          -> business artefact
document-<discipline> -> corresponding document
```

## Invocation and Project Workspace

Every skill starts with a concise launch brief naming the selected skill,
available and missing inputs, expected deliverables, and any required or
optional user-supplied model or template. Placeholder skills explicitly state
that they cannot generate their forecast output.

Durable Markdown outputs are grouped under `_project-design/` at the root of
the target project. Business artefacts use stable top-level names such as
`_project-design/project-canvas.md`; documentary Markdown outputs use
`_project-design/documents/`. This is a storage convention only and does not
change artefact ownership or merge business and document responsibilities.
`project-design` asks for explicit confirmation before its idempotent
initialization script creates this workspace and `documents/`; refusal creates
nothing. Its state machine stores the current phase and non-business choices in
`_project-design/project-design-state.json`, rejects skipped transitions, and
allows a new conversation to resume from the recorded next action.

The same consented start also creates the empty `_sources/` folder when it
is missing. `_sources/` belongs to the user, who drops or copies documents
anywhere in it, organized freely in subdirectories; the plugin only reads it
and never adds a `.gitignore` rule, so the originals can be versioned.
`sync-sources` indexes every file in `_project-design/sources/index.json`
(with a generated `index.md`) and keeps Markdown copies of PDF, Word,
PowerPoint, Excel, and CSV sources under `_project-design/sources/md/`; the
skills read these copies first and cite the originals. PDF conversion uses the
optional `pypdf` package. Drive-native documents remain links, and keeping
originals in place remains an optional opt-out.

## Current Status

The guided `project-design` entry, the `project-framing` and
`functional-design` business methodologies, and the `document-project-canvas`
documentary methodology are implemented. The first framing/document manual
replay identified corrections and its focused re-test remains pending.
Functional-design fixture and manual replay are pending. The other five skill
entries are explicit placeholders; complete orchestration is also pending.

Current Project Canvas document formats are native Markdown, Microsoft Word,
and Google Docs. The methodology uses a default professional structure or a
compatible supplied template and verifies the native result without changing
Canvas knowledge.

Future formats for the remaining document placeholders are:

- Functional design and technical design: native Markdown, Microsoft Word,
  or Google Docs.
- Product Backlog: native Markdown, Google Sheets, Microsoft Excel, Microsoft
  Word, or Google Docs.

These remaining formats are forecast scope, not currently available
capabilities.

## Shared Foundations

All skills use the bundle-owned [Project Model](shared/project-model/README.md),
[Knowledge Model](shared/knowledge-model/README.md),
[Shared Document Model](shared/document-model/README.md),
[quality rules](shared/quality-rules/README.md), and
[terminology](shared/terminology/README.md). The bundle has no runtime
dependency on repository development material.
