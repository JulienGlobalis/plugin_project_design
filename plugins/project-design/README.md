# Project Design Plugin Bundle

This directory is the isolated installable bundle for the `project-design`
plugin.

## Official Skill Architecture

```text
skills/
├── project-design
├── project-memory
├── chatbot
├── meeting
├── project-framing
├── functional-design
├── product-backlog
├── document-project-canvas
├── document-functional-design
└── document-product-backlog
```

`project-design` implements the guided entry into the plugin: it presents the
skills, obtains explicit consent, initializes the project tree
(`.project-design/`, `sources/`, `documents/`), proposes step 1
`project-framing` by default, captures document preferences, files the
initial documents in `sources/init/`, persists each required transition, and
hands work to an implemented specialized skill. It also migrates a project
made with plugin 1.0.0 to this tree and proposes to reorganize an existing
`sources/` folder. Complete cross-step orchestration remains future work.

`project-memory` keeps the shared project memory described below.

`meeting` acts as the meeting secretary: it asks for the type (workshop or
project committee) and the date of a meeting, files its documents in
`sources/meeting/aaaammjj_workshop` or `sources/meeting/aaaammjj_committee`,
and proposes their indexing. After an accepted indexing it reads the documents
it has just filed and proposes the project memory update they call for
(decisions explicitly stated, with decider and source; status changes of
existing decisions; `memoire.md` lines to change), written only after the
user validated each item and the diff. It never summarises the meeting.

`chatbot` runs a read-only question session on the project memory: it reads
`sources/`, `documents/`, and `.project-design/` (the shared project memory
included) and answers each question with the answer, its sources, and a
follow-up question when the answer is unclear. It produces no artefact and
changes no file.

The three specialized business skills (`project-framing`,
`functional-design`, `product-backlog`) produce format-neutral business
artefacts and own project knowledge. The three `document-` skills consume
their corresponding validated artefacts and apply document structure,
formatting, an optional template, and an output format without changing
business knowledge.

The mandatory naming convention is:

```text
<discipline>          -> business artefact
document-<discipline> -> corresponding document
```

## Invocation and Project Workspace

Every skill starts with a concise launch brief naming the selected skill,
available and missing inputs, expected deliverables, and any required or
optional user-supplied model or template.

The project tree shows two folders at the root of the target project and
keeps the plugin's machinery in a hidden one:

```text
<project>/
├── sources/              # input documents, owned by the user
│   ├── init/             # initial documentation
│   ├── meeting/          # one folder per meeting, aaaammjj_workshop or aaaammjj_committee
│   └── other/            # other documents, such as client feedback
├── documents/            # generated documents, one folder per deliverable
│   ├── project-canvas/
│   ├── functional-design/
│   └── product-backlog/
└── .project-design/      # working files, workflow state, source index, memory
```

Business skills keep their working files in `.project-design/`, for example
`.project-design/project-canvas.md`. After each validated step, including the
step-by-step drafting of the functional design, they hand over to their
document skill, which updates the Markdown document in
`documents/<deliverable>/`, for example
`documents/project-canvas/project-canvas.md`, without asking. The formats
besides the Markdown (Word or Google Docs for the Canvas and the Functional
Design, Excel or Google Sheets for the backlog) are chosen once per
deliverable at the start of the step that creates it, and the whole family of
documents of a deliverable is kept up to date together. A document edited by
hand is never overwritten without the user's agreement: the fingerprints and a
snapshot of each generation are recorded in `.project-design/documents.json`
and `.project-design/snapshots/`, an edit in any member is shown as a
difference and carried back into the working file by the owning business skill
with the user's agreement (see the Shared Document Model). This is a storage
convention only and does not change artefact ownership or merge business and
document responsibilities. `project-design` asks for explicit confirmation
before its idempotent initialization creates the tree; refusal creates
nothing, and an existing non-empty `sources/` or `documents/` is used only
after the user agrees. Its state machine stores the current phase and
non-business choices in `.project-design/project-design-state.json`, rejects
skipped transitions, and allows a new conversation to resume from the
recorded next action.

`sources/` belongs to the user. The plugin writes there only through
`source_intake.py`: it creates the folders, copies a file whose path the user
gave (the original stays in place), and moves a document with the user's
agreement; it never modifies, overwrites, or deletes a source and adds no
`.gitignore` rule, so the originals can be versioned. `sync-sources` indexes
every file in `.project-design/sources/index.json` (with a generated
`index.md`) and keeps Markdown copies of PDF, Word, PowerPoint, Excel, and CSV
sources under `.project-design/sources/md/`; the skills read these copies
first and cite the originals. PDF conversion uses the optional `pypdf`
package. Drive-native documents remain links, and keeping originals in place
remains an optional opt-out.

A `UserPromptSubmit` hook, `hooks/hooks.json`, checks the tree at every user
message without writing anything and adds a short note for the assistant only
when something is out of order: a migration to do, documents to file or
index, a document older than its working file, a document edited by hand
(Markdown, Word, or Excel), or backlog values typed in the backlog document. A
Word or Excel file produced before 2.1.0 and not adopted is signalled by the
owning business skill when it starts, never by the hook. Codex enables plugin hooks only after the user approves
them with `/hooks`; after each plugin update, open `/hooks` and trust the hook
again if Codex asks. Every skill also runs the same check, `layout_check.py`,
when it starts.

A project made with plugin 1.0.0 keeps the 1.0.0 names `_project-design/` and
`_sources/`, and the 1.0.0 behaviour, until the user accepts the migration,
which `project-design` proposes once per conversation: it renames the folders,
files the former documents in `documents/<deliverable>/`, updates the paths,
and deletes nothing. It raises the minimum plugin version of the project to
2.0.0, so colleagues update their plugin before they pull the migration.

The workflow state records no absolute path: a clone of the project on another
workstation resumes it, and `--project-root` defaults to the nearest folder
holding `.project-design/`, else the Git root.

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
  technical writer, documentalist, meeting secretary, records keeper), its
  mission, observable competences, posture, and limits.

## Welcome, Automatic Memory and Next Step

- On a folder without `.project-design/`, the first of `project-design`,
  `project-framing`, `functional-design`, `product-backlog`, and `meeting`
  shows the shared welcome
  ([`welcome.md`](skills/project-design/references/welcome.md)): what the
  plugin does, what a Yes creates (`sources/` with `init/`, `meeting/`, and
  `other/`; `documents/`; `.project-design/` with the memory; the delimited
  blocks of `CLAUDE.md` and `AGENTS.md`), the guarantee « Rien n'est jamais
  supprimé ni écrasé sans ton accord », then "Initialize the project?"
  (« Initier le projet ? ») with Yes and No. An explicit Yes is required and No
  creates nothing; a single Yes creates everything, and a non-empty `sources/`
  or `documents/` keeps its own question right after the Yes. The home folder,
  the filesystem root, and the native-memory folders are refused. Skills are
  presented as `project-framing`, `functional-design`, `product-backlog`, then
  `meeting`, `chatbot`, and `project-memory`; the `document-*` skills are not
  presented.
- Messages are in the user's language, English by default, « tu » in French.
- At each validated step the business skills write one journal entry without a
  question, and the decisions and facts listed under « À noter » ("To record")
  before the step's agreement are recorded with it, through
  `project_memory.py apply --input -`; the skill then says "Noted in the
  journal" (« Noté dans le journal ») with the `DEC-nnn` created. A decision
  the user has not seen is not written. `chatbot` and the `document-*` skills
  never write the memory.
- At the end of a validated step or a delivery (not at each message) the skill
  gives a "Recommended next step" (« Prochaine étape conseillée ») line with
  at most two other options; "where do we stand?" (« où en est-on ? ») gives
  the status at any time. Both come from the read-only `project_status.py`
  (`welcome` and `status`, JSON, never writes).

## Two Memories That Coexist

The plugin adds a **project memory**, stored in the project repository and
shared through Git between project managers, to the **native memory** of
Claude Code and Codex. It does not replace the native memory and never
touches it.

| | Native memory (Claude Code, Codex) | Project memory (plugin) |
| --- | --- | --- |
| Location | On the workstation, managed by the agent | `.project-design/memory/`, versioned by Git |
| Content | Personal preferences, way of working with the user, workstation facts | Project context, business vocabulary, common instructions, decisions, requests and results |
| Sharing | None | Every workstation that clones the repository |
| Management | The agent, by its own rules | The business skills at validated steps (journal automatic; decisions and facts with the step's agreement); `project-memory` for the manual modes |

```text
.project-design/
├── plugin.lock          # minimum plugin version and memory format
└── memory/
    ├── memoire.md       # context, vocabulary, common instructions, state
    ├── decisions.md     # decision register DEC-nnn, never erased
    └── journal/
        └── AAAA-MM-JJ-<author>.md   # one file per day and per author
```

- No plugin script reads, writes, lists, or moves `~/.claude/` or
  `~/.codex/`; the scripts refuse such paths.
- Shared project information goes into the project memory. The local memory of
  Claude Code or Codex keeps working as usual, next to the project memory
  shared through Git, including while a skill runs. A personal preference stays
  native unless the user makes it a common rule.
- On a project fact, the project memory prevails: the agent reports a gap
  instead of settling it.
- `project-memory init-memory` adds one delimited block to `CLAUDE.md`
  (Claude Code import `@.project-design/memory/memoire.md`) and to `AGENTS.md`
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
- The other skills read the project memory; `project-design`,
  `project-framing`, `functional-design`, `product-backlog`, and `meeting`
  also keep it up to date at validated steps (see above). `chatbot` and the
  `document-*` skills never write it.
- A project started before 0.8.0 gets a one-time recovery proposal: hand-made
  memory or journal files, decisions already in the artefacts, and links to
  the deliverables are offered for import, item by item; nothing is deleted.

## Current Status

The guided `project-design` entry, the `project-framing` and
`functional-design` and `product-backlog` business methodologies, the
`document-project-canvas`, `document-functional-design`, and
`document-product-backlog` documentary methodologies, `meeting`, `chatbot`,
and `project-memory` are implemented. The first framing/document manual
replay identified corrections and its focused re-test remains pending.
Functional-design fixture and manual replay are pending, as are the manual
replays of the two backlog skills, of `document-functional-design`
(Markdown, Word, and Google Docs), of `meeting`, of the document family and the
carrying back of edits, and of the project tree (start,
migration, reorganization of `sources/`). Complete orchestration is also
pending. Technical design stays outside the plugin: the Canvas only frames
its constraints in section 6 (target stack, constraints, infrastructure, data
migration).

Formats are chosen per deliverable at the start of each step, and the
Markdown is always produced: the Project Canvas and the Functional Design in
native Markdown, plus Word or Google Docs, none, one, or both; the Product
Backlog in native Markdown, plus Excel or Google Sheets (Word and Google Docs
remain possible on request, never proposed). The presentation is neutral: a
cover page, a « Sources et versions » page with the two header tables, then
the content in the order of the Markdown; a spreadsheet keeps a « Cartouche »
tab and one tab per view. Templates come in a later version; a template
recorded by an older guided state (before 2.1.0) is still applied to the
Project Canvas. The backlog has
the detailed view (the EPIC and User Stories tables), the view by EPIC for
costing, and a client version: a view in the family's workbook is a member of
the family, while the client version is a delivery on request, outside the
family.
There is one document per format and no frozen copy at a new version: Word and
Excel files are renamed at a new version, Google documents keep their link,
and the user exports a PDF to freeze a state.

Every document of a deliverable is regenerated together after each validated
step. Google Docs and Google Sheets are updated in place; Excel is updated in
place when possible; a Word that was modified is regenerated only after the
warning « ta mise en forme sera perdue, on continue ? ». An edit made in any
document is shown by element (`Élément | Dans <document> | Dans le fichier de
travail`) and carried back into the working file by the owning business skill
with the user's agreement; a refusal keeps that document as it is and blocks
only that member. A frozen Canvas changes only on the user's express request.
A Word or Excel file produced before 2.1.0 is adopted only with the user's
agreement. `backlog_check.py` verifies the Markdown artefact and the `.xlsx` or
`.docx` files, and `document_content.py` verifies a Word against its Markdown.

## Shared Foundations

All skills use the bundle-owned [Project Model](shared/project-model/README.md),
[Knowledge Model](shared/knowledge-model/README.md),
[Shared Document Model](shared/document-model/README.md),
[quality rules](shared/quality-rules/README.md), and
[terminology](shared/terminology/README.md). The bundle has no runtime
dependency on repository development material.
