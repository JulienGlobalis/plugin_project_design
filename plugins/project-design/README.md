# Project Design Plugin Bundle

This directory is the isolated installable bundle for the `project-design`
plugin.

## Official Skill Architecture

```text
skills/
├── project-design
├── project-memory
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

`project-memory` keeps the shared project memory described below.

`chatbot` runs a read-only question session on the project memory: it reads
`_sources/` and `_project-design/` (the shared project memory included) and
answers each question with the answer,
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

The workflow state records no absolute path: a clone of the project on another
workstation resumes it, and `--project-root` defaults to the nearest folder
holding `_project-design/`, else the Git root.

## Core Orientation and Roles

The [core orientation](shared/core-orientation/README.md) takes precedence
over every other instruction of every skill: back every project fact with its
evidence, invent nothing, and mark and argue every proposal without a project
source.

- Facts carry their reference (document, section, page, minute, or line),
  checked in the passage itself; contradictions show both sides; dated
  information keeps its date.
- A missing piece of information is reported as such, with what would
  provide it (a client question, a missing document).
- A proposal starts with « Proposition (sans source projet) : », names its
  basis (named practice, research with its reference, documented feedback, or
  reasoning from sourced facts), its confidence, and what would confirm it.
  It stays a proposal until the user or the client validates it.
- Every skill opens with a short « Role » section: the profession it embodies
  (project director, framing consultant, business analyst, product owner,
  solution architect, technical writer, documentalist, records keeper), its
  mission, observable competences, posture, and limits. The placeholders'
  roles are forecast and specify their future methodology.

## Two Memories That Coexist

The plugin adds a **project memory**, stored in the project repository and
shared through Git between project managers, to the **native memory** of
Claude Code and Codex. It does not replace the native memory and never
touches it.

| | Native memory (Claude Code, Codex) | Project memory (plugin) |
| --- | --- | --- |
| Location | On the workstation, managed by the agent | `_project-design/memory/`, versioned by Git |
| Content | Personal preferences, way of working with the user, workstation facts | Project context, business vocabulary, common instructions, decisions, requests and results |
| Sharing | None | Every workstation that clones the repository |
| Management | The agent, by its own rules | `project-memory`, after the user's validation |

```text
_project-design/
├── plugin.lock          # minimum plugin version and memory format
└── memory/
    ├── memoire.md       # context, vocabulary, common instructions, state
    ├── decisions.md     # decision register DEC-nnn, never erased
    └── journal/
        └── AAAA-MM-JJ-<author>.md   # one file per day and per author
```

- No plugin script reads, writes, lists, or moves `~/.claude/` or
  `~/.codex/`; the scripts refuse such paths.
- Shared project information goes into the project memory; the native memory
  may point to it without copying it. A personal preference stays native
  unless the user makes it a common rule.
- On a project fact, the project memory prevails: the agent reports a gap
  instead of settling it.
- `project-memory init-memory` adds one delimited block to `CLAUDE.md`
  (Claude Code import `@_project-design/memory/memoire.md`) and to `AGENTS.md`
  (Codex, which has no import, is asked to read the file at the start of each
  session); nothing else in those files is rewritten, and they are created
  only after the user agrees.
- The journal has one file per day and per author (slug of
  `git config user.name`), so two project managers never write the same file.
  On a conflict in `memoire.md` or `decisions.md`, the agent shows both
  versions to the user. The plugin never commits or pushes.
- `log-session` proposes journal entries, decisions, and memory additions
  from the conversation and writes only what the user validated;
  `consolidate-memory` proposes a tighter `memoire.md` beyond 200 lines or
  16 KiB; `onboard` summarizes the project for a newcomer with the plugin
  version check and the Git state.
- The other skills read the project memory and propose journal or decision
  entries at the end of a task, without writing them.
- A project started before 0.8.0 gets a one-time recovery proposal: hand-made
  memory or journal files, decisions already in the artefacts, and links to
  the deliverables are offered for import, item by item; nothing is deleted.

## Current Status

The guided `project-design` entry, the `project-framing` and
`functional-design` and `product-backlog` business methodologies, the
`document-project-canvas`, `document-functional-design`, and
`document-product-backlog` documentary methodologies, `chatbot`, and `project-memory` are implemented. The first framing/document manual
replay identified corrections and its focused re-test remains pending.
Functional-design fixture and manual replay are pending, as are the manual
replays of the two backlog skills and of `document-functional-design`
(native Markdown only). The other two skill entries (`technical-design`,
`document-technical-design`) are explicit placeholders; complete orchestration is also pending.

Current Project Canvas document formats are native Markdown, Microsoft Word,
and Google Docs. The methodology uses a default professional structure or a
compatible supplied template and verifies the native result without changing
Canvas knowledge.

Current Product Backlog document formats are native Markdown, Google Sheets,
Microsoft Excel, Microsoft Word, and Google Docs, for three views: detailed,
by EPIC for costing, and client version. A spreadsheet is produced only on
request; `backlog_check.py` verifies the Markdown artefact and the `.xlsx` or
`.docx` files.

The Functional Design document is produced in native Markdown only, as a
copy of the whole artefact under its document header. Microsoft Word and
Google Docs for the Functional Design, and every format of the remaining
`document-technical-design` placeholder, are forecast scope, not currently
available capabilities.

## Shared Foundations

All skills use the bundle-owned [Project Model](shared/project-model/README.md),
[Knowledge Model](shared/knowledge-model/README.md),
[Shared Document Model](shared/document-model/README.md),
[quality rules](shared/quality-rules/README.md), and
[terminology](shared/terminology/README.md). The bundle has no runtime
dependency on repository development material.
