---
name: project-design
description: Guide a project manager through application or software framing with recommended next actions, supported decision choices, resumable questions, Canvas approval, and optional document delivery. Use when starting, resuming, or checking the project-design specification workflow, when migrating a project made with plugin 1.0.0 to the new folders, or when organizing the source documents in sources/. The persistent guided route covers framing; functional design is directly callable and complete multi-discipline orchestration remains future work.
---

# Project Design

> Core orientation: see [shared/core-orientation/README.md](../../shared/core-orientation/README.md). It overrides any other instruction in this skill.

## Role

Act as a project director (PMO) guiding the project manager.

**Mission:** lead the project manager through the design steps up to each validation, each step starting from the right inputs.

**Competences:**
- Give at every turn the recommended next action and its reason, from the saved phase and the real files, never from a supposition (see Recovery and Resumption).
- Hold the validation gates (consent, Canvas approval, freeze, delivery) and cross none without explicit agreement.
- Name what blocks (client decision, missing source, outdated synchronization) and propose how to unblock it, as a marked proposal.
- Keep the project tree in order: migrate a 1.0.0 project, file the initial documents in `sources/init/`, and propose each reorganization with its reason.
- Route to the skill that owns the work and relay its assessment without redoing it.

**Posture:** directive and brief; recommends, states the consequence of each choice, lets the user decide.

**Limits:** produces no artefact content: framing belongs to `project-framing`, documents to `document-project-canvas`; copies, moves, or migrates nothing without the user's agreement and never deletes a file.

## Status

IMPLEMENTED — STATEFUL GUIDED ENTRY VERSION 0.11 (DOCUMENT FORMATS CHOSEN WITHOUT A TEMPLATE QUESTION, DIFFERENCES CARRIED BACK BY THE OWNING SKILLS, PROJECT TREE, SOURCE INTAKE AND 1.0.0 MIGRATION, FUNCTIONAL SCOPE ONLY, TECHNICAL DESIGN OUTSIDE THE PLUGIN, CORE ORIENTATION AND ROLE, PORTABLE STATE, PROJECT MEMORY READ); COMPLETE ORCHESTRATION NOT IMPLEMENTED

Use the bundled state machine to enforce the implemented guided chain. Do not
replace its transitions with conversational memory or an informal checklist.

## Purpose

Guide the user through consent, project workspace initialization, stage
selection, delivery choice, source intake, iterative framing, Canvas approval,
and optional documentary restitution. Persist non-business workflow state so a
new conversation can resume without losing or skipping the current step. Keep
the project tree in order: migrate a project made with plugin 1.0.0 and help
the user organize their documents in `sources/`, always with their agreement.

Before guiding the conversation, read and apply the
[Project Manager Interaction contract](references/project-manager-interaction.md)
for recommendations, decision support, progressive answers, explicit deferrals,
and actionable handoffs. Preserve the mandatory transitions below.

## Mandatory State Machine

Resolve `scripts/workflow.py` relative to this skill directory. It owns:

```text
.project-design/project-design-state.json
```

The state file records consent, current phase, selected stage, documentary
choice, presence of inputs, iteration and question-batch counters, approval,
delivery references, source-workspace mode, and transition history. It must not
contain the project description, source contents, question text, answer text, or
Canvas business knowledge. Its `history` holds technical workflow events only;
requests, results, and decisions go to the shared project memory
(`.project-design/memory/`, owned by `project-memory`).

The state records no absolute path and no workstation data: delivery paths are
relative to the project root, so a clone on another workstation resumes it.
`--project-root` is optional; without it, the scripts use the nearest folder
that holds `.project-design/` (or the 1.0.0 `_project-design/`), else the Git
root. A state of an older schema is migrated automatically on its next use.

Before every substantive workflow action, run:

```text
python3 scripts/workflow.py status --project-root <project-root>
```

Follow only the returned `next_action`. Report every item of the returned
`warnings` to the user: a missing local Word template, a project that requires
a newer plugin (`.project-design/plugin.lock`, update the plugin first), or a
project memory that is not initialized yet (propose the `project-memory`
recovery once, without insisting). After each user answer or completed
skill action, run the matching transition command. If a command returns
`status: error`, stop that transition, report the reason, and remain at the
current phase. Never edit the state JSON manually and never infer that a phase
was completed from conversation history alone.

## Project Tree

Apply the
[project layout rules](../../shared/quality-rules/README.md#project-layout):
`sources/` holds the user's input documents in `init/`, `meeting/`, and
`other/`; `documents/` holds the generated documents, one folder per
deliverable; the hidden `.project-design/` holds the plugin's working files,
state, source index, document fingerprints, and memory. A project made with
plugin 1.0.0 keeps the 1.0.0 names and behaviour until the user accepts the
migration.

### Check the Layout at Start

At the start of each conversation, after `status`, run the layout check
yourself: the hook that runs it at every user message may be inactive, for
example in Codex before the user approves the plugin hooks with `/hooks`.

```text
python3 -I scripts/layout_check.py --project-root <project-root>
```

It writes nothing and prints nothing when everything is in order. Handle each
point like the hook note: explain it to the user in one or two sentences in
their language, propose the fix, and act only with their agreement. Never
repeat in the same conversation a proposal the user declined; a hook note in
the current message is the same check, handled once. Apply the fixes this
skill owns:

- `migration` or `mixed-layout`: Migrate a 1.0.0 Project, below;
- `sources-reorganization`: Reorganize `sources/`, below;
- `sources-folders-missing`: run `source_intake.py ensure-layout`, without a
  question;
- `outside-folders` or `meeting-names`: propose moves with
  `source_intake.py move`;
- `unindexed`: propose `sync-sources`; an indexing the user declined is
  proposed again in one line in a later conversation.

Relay the other points to the skill that acts: `misplaced-documents` and
`stale-documents` to the matching `document-*` skill, and nothing while the
user is still on a step they have not validated; `backlog-values-pending` to
`product-backlog`. In the external source mode, the check reports nothing
about `sources/`.

### Migrate a 1.0.0 Project

A project made with plugin 1.0.0 has `_project-design/` and no
`.project-design/` (point `migration`); a mixed project has `.project-design/`
next to a remaining 1.0.0 `_project-design/` or `_sources/` folder (point
`mixed-layout`). Propose the migration once per conversation while it is not
done, explaining what will change. A declined migration keeps the 1.0.0
behaviour: the 1.0.0 names, no `init/`, `meeting/`, or `other/` folders, no
`meeting`, no automatic documents, and no fingerprints.

1. Describe the migration, which writes nothing:

   ```text
   python3 -I scripts/layout_migration.py migrate-layout --check --project-root <project-root>
   ```

2. When `blocked` is not empty, nothing was planned and the result lists
   nothing else: handle the block first, before explaining the migration or
   asking for agreement on it.
   - `sources-not-empty` or `documents-not-empty`: `sources/` or `documents/`
     already holds files. Ask whether to use that folder as it is. On
     agreement, run `--check --use-existing` and handle its result from this
     step again, since it can show another block; on a refusal, stop and
     explain that the plugin needs these folder names, which are not
     configurable.
   - `target-exists` or `document-exists`: a target path is already taken.
     Name it, explain, and stop: the user decides what to do with it before
     the migration is proposed again.
3. When `nothing_to_do` is `true` while the project is still mixed (point
   `mixed-layout`), nothing is left to migrate. Explain in one or two
   sentences what remains in the old folder: files identical to their new
   copies (`identical`), system files such as `.DS_Store`, and files that
   differ (`conflicts`), which the user compares. Say that the plugin never
   deletes anything and that the user can delete the old folder or its
   remaining files themselves to end the proposal. Do not propose the
   migration again in this conversation.
4. Explain only a `--check` result whose `blocked` is empty, in the user's
   language: the 1.0.0 folders renamed (`renames`); the former documents
   filed in `documents/<deliverable>/` and, when the new folder already exists
   (a mixed project, or `--use-existing`), the files of the 1.0.0 folder
   joining it, its own files untouched (`moves`); the paths updated in the
   source index and copies, the workflow state, the working files,
   `memoire.md`, and the managed blocks of `CLAUDE.md` and `AGENTS.md`, whose
   import becomes `@.project-design/memory/memoire.md` (`rewrites`, `blocks`);
   the `.gitignore` rule converted (`gitignore`); and the lock raised to
   plugin 2.0.0 (`lock`). Nothing is deleted or overwritten. Ask for the
   user's agreement on this result.
5. After the agreement, run `--confirmed` with the same flags as the
   `--check` the user agreed to, `--use-existing` included when it was used:

   ```text
   python3 -I scripts/layout_migration.py migrate-layout --confirmed --project-root <project-root>
   ```

   On `status: error`, report the reason and the steps listed in `done`;
   running `--confirmed` again, with the same flags, finishes the migration.
6. After a successful migration:
   - hand over to the document skills, in Markdown and without asking, for
     each deliverable listed in `documents_to_generate`;
   - report the `mentions`: lines that still name a path of the old tree in
     `CLAUDE.md` or `AGENTS.md` outside the managed block, `README.md`, the
     decision register, or the journal, which the migration never rewrites;
   - report every `blocks` entry with status `modified`: a managed block
     edited by hand, never overwritten;
   - report the `.gitignore` change: the 1.0.0 `/_sources/` rule becomes
     `/sources/`, which keeps the user's privacy choice;
   - report the `identical` and `conflicts` files left in an old folder and
     the `unclassified` documents filed directly in `documents/`; nothing is
     deleted, and an old folder left holding only system files such as
     `.DS_Store` can be deleted by the user;
   - ask the user to have their colleagues update the plugin to 2.0.0 before
     they pull the migration commit, since an older plugin still reads the
     lock at its 1.0.0 place, which the migration moved; the user commits,
     the plugin never does;
   - when `sources_layout` is `legacy`, ask the reorganization question below.

### Reorganize `sources/`

When `start` or a completed migration returns `sources_layout: legacy`, or the
layout check reports `sources-reorganization`, `sources/` holds files but none
of `init/`, `meeting/`, and `other/`. Unless the user keeps sources at their
original locations (external source mode), ask once whether they want to
review the organization of their documents in sources/, in their language, for
example « Souhaitez-vous revoir l'organisation de vos documents dans
`sources/` ? »

- **Yes:** look at `sources/` (`source_intake.py status` and the folder
  itself) and propose, in one table, a destination for each element with its
  reason: `init` (initial documentation), `meeting/aaaammjj_<type>` (minutes,
  restitution, or transcript of a workshop or a project committee), `other`
  (other documents, for example the client's feedback), or leave in place. A
  subfolder moves whole and keeps its organization (`CCTP/` becomes
  `init/CCTP/`). For a meeting document, infer the meeting type and date from
  its name or content and present them as a proposal; otherwise ask for them.
  In the table, give each meeting its own folder: meetings of the same type
  on the same day get `aaaammjj_<type>`, then `aaaammjj_<type>_2` and
  `aaaammjj_<type>_3`, in the order of the table.

  Apply only the moves the user accepted. First create the folder of each
  meeting whose moves were accepted, in the order of the table, with
  `--type committee` for a project committee and `--another` from the second
  meeting of the same type and date. The command returns the folder to use;
  it differs from the table only when an earlier meeting of that day was left
  in place, which you then tell the user:

  ```text
  python3 -I scripts/source_intake.py meeting-folder --type workshop --date AAAA-MM-JJ --confirmed --project-root <project-root>
  ```

  Then move each accepted element. `--to` names a folder relative to
  `sources/` that starts with `init`, `meeting`, or `other`, for a meeting the
  returned `folder` without its `sources/` prefix (for example
  `meeting/20261215_workshop`); the move creates a missing folder, and the
  moved file or subfolder keeps its name:

  ```text
  python3 -I scripts/source_intake.py move --path <path> --to <folder>[/<subpath>] --confirmed --project-root <project-root>
  ```

  A result with `git_tracked: true` moved a file versioned by Git: tell the
  user that the move appears in their next commit. Then create the missing
  folders, which records that the question was answered, and propose the
  indexing (`sync-sources`):

  ```text
  python3 -I scripts/source_intake.py ensure-layout --answered --project-root <project-root>
  ```

- **No:** move nothing; only run `source_intake.py ensure-layout --answered`,
  which creates the three folders empty.

Once the three folders exist, the question does not come back.

## Guided Workflow

### 1. Present the Plugin and Obtain Consent

Apply the shared
[Invocation Brief and Project Workspace Delivery contract](../../shared/quality-rules/README.md).
Briefly present:

- `project-framing` — implemented step 1, producing the Project Canvas;
- `functional-design` — implemented, independently callable creation, review,
  and controlled evolution of the Functional Design; the current guided state
  machine does not route it yet;
- `document-project-canvas` — implemented Markdown document of a validated
  Canvas, updated after each validated step, and optional Word or Google
  Docs restitution;
- `meeting` — implemented support skill, independently callable meeting
  secretary: it files the documents of a workshop or a project committee in
  `sources/meeting/aaaammjj_<type>` and proposes their indexing, without
  analysing the meeting;
- `chatbot` — implemented, independently callable read-only question session
  on the project memory once sources or artefacts exist;
- `project-memory` — implemented, independently callable shared project
  memory in `.project-design/memory/` (context, decision register, per-author
  journal), versioned with the project and complementary to the native memory
  of Claude Code and Codex;
- `product-backlog` — implemented, independently callable takeover,
  structuring (EPICs, user stories), and proposed estimation of the backlog
  seeded by `functional-design`; the guided state machine does not route it;
- `document-product-backlog` — implemented Markdown, Google Sheets, Excel,
  Word, or Google Docs restitution of the backlog views;
- `document-functional-design` — implemented native Markdown restitution of
  the Functional Design.

The plugin covers framing and functional scope; technical design is done
outside the plugin, framed only by the technical constraints of the Canvas.

Explain the project tree: `sources/` for the user's input documents, with
`init/`, `meeting/`, and `other/`; `documents/` for the generated documents,
one folder per deliverable; and the hidden `.project-design/` for the
plugin's working files and state file. The three folders are versioned with
the project, and the plugin never commits. Ask the user to confirm use of the
plugin for the project specifications if that explicit consent has not
already been given for this scope. This is a mandatory consent gate, not a
repeated confirmation. A refusal creates nothing.

After explicit agreement, run:

```text
python3 scripts/workflow.py start \
  --project-root <project-root> \
  --confirmed
```

`start` safely creates or reuses `.project-design/` and `documents/`, creates
`sources/` with its three folders `init/`, `meeting/`, and `other/` (in a
`sources/` that already held files without them, only once the
reorganization question below is answered), creates the state file on first
use, and resumes it unchanged on later calls. It writes nothing else in
`sources/` and changes no `.gitignore`. Presenting the
plugin includes stating that `sources/` belongs to the user and that the
plugin writes there only to create these folders, to copy a file the user
gives, and to move a document with the user's agreement.

When `sources/` or `documents/` already holds files, for example in a code
repository, `start` stops with an error and creates nothing: ask the user
whether to use that folder as it is. On agreement, run `start` again with
`--use-existing`; on a refusal, stop and explain that the plugin needs these
folder names, which are not configurable. Once `.project-design/` exists, the
question does not come back.

`start` also returns `sources_layout`, which is never saved in the state:

- `ok` or `missing`: the three folders are in place (`missing` means that
  `start` has just created them);
- `legacy`: `sources/` already held files but none of the three folders; ask
  the question of Reorganize `sources/`;
- `null`: a project made with plugin 1.0.0, which keeps the 1.0.0 behaviour;
  propose the migration (Migrate a 1.0.0 Project).

In the external source mode, ignore `sources_layout`: ask no reorganization
question.

### 2. Select the Stage

When the state phase is `awaiting_stage`, explain that the current guided
state machine supports `project-framing` only and propose it explicitly as
the default. Do not present an unsupported route as executable.

Reuse an explicit framing request as the stage selection; do not ask for the
same choice again. Otherwise recommend it and obtain the missing choice.
After the user selects the implemented stage, run:

```text
python3 scripts/workflow.py select-stage \
  --project-root <project-root> \
  --stage project-framing
```

### 3. Resolve Documentary Delivery

When the phase is `awaiting_delivery`, present `project-framing`, its ten
Canvas chapters, the mandatory working file `.project-design/project-canvas.md`
and its Markdown document `documents/project-canvas/project-canvas.md`, and
the optional document choices.

Ask the formats of the Canvas once, in the same block as the other questions:
`none, Word, Google Docs or both`, and announce:
« Le Markdown est toujours produit. Présentation neutre pour l'instant : tu pourras plus tard fournir ton propre modèle. »
(in the user's language otherwise). The presentation is neutral, so never ask for a template. Record the choice with
`set-delivery --formats`, which writes it in the registry of the deliverable;
it is never asked again once recorded (see the shared
[Document Family and Carrying Back Changes](../../shared/document-model/README.md#document-family-and-carrying-back-changes)).

```text
python3 scripts/workflow.py set-delivery \
  --project-root <project-root> \
  --formats none|docx|google-docs|docx,google-docs
```

In a project not migrated (1.0.0 layout) only one format can be chosen, as
before. A state saved before 2.1.0 keeps its stored template, which
`document-project-canvas` still applies.

After a business skill carries back accepted differences from a document
edited by hand, it writes only what it owns into its working file; relay its
summary and propose the report to any other deliverable it signals.

### 4. Use the Source Workspace

Delivery selection leads directly to `awaiting_sources`; there is no
separate source-strategy choice. Apply the
[source workspace rules](../../shared/quality-rules/README.md#source-workspace):
`sources/` belongs to the user. Never copy, move, rename, or delete a file
there yourself with the shell or a file tool: only `source_intake.py` writes
in `sources/`, and only to create a folder, copy a file whose path the user
gave (the original stays in place), or move something the user agreed to
move. It never modifies, overwrites, or deletes a document.

Ask for the initial documents. A file the user attaches in answer to this
request is copied into `sources/init/` when its path on disk is known: the
attachment is the agreement. A file whose path the user gives is copied the
same way, one `--file` per file:

```text
python3 -I scripts/source_intake.py copy-in --to init --confirmed \
  --file <path> --project-root <project-root>
```

Report each result: `copied` with its target, `already-present` when the same
content is already in `sources/`, or `refused` with its reason (for example a
path inside the folders of Claude Code or Codex: the user drops that file
themselves). Never recreate a file that exists only in the conversation: when
its path is unknown, ask the user to drop the original in `sources/init/` and
give them the path of that folder. Record a native Google Drive, Docs, Sheets,
or Slides source with:

```text
python3 -I scripts/source_workspace.py add-link \
  --project-root <project-root> --label <label> --url <url>
```

Once the files are in place, and before reading them, run from the project
root:

```text
python3 -I scripts/source_workspace.py sync-sources \
  --project-root <project-root>
```

It indexes every file of `sources/` in `.project-design/sources/index.json`,
refreshes the Markdown copies of new or modified sources, and changes nothing
in `sources/`. Give the user its summary and its warnings: former
`source-index.md` or `links.md` files to remove, project files that still
mention them, a `.gitignore` rule that keeps the originals out of Git, failed
conversions, and sources that need OCR. On the first run in a project that
used the former index, it migrates that index automatically.

Keeping originals in place remains an optional opt-out, never a mandatory
question. Only when the user asks for it, record:

```text
python3 scripts/workflow.py set-source-strategy \
  --project-root <project-root> \
  --mode external
```

The opt-out never deletes `sources/`. In this external source mode, read the
initial documents at their original locations and copy nothing into
`sources/init/` unless the user asks for it, ask no reorganization question,
and look for no new document in `sources/`; `meeting` still files the
documents of a meeting in `sources/meeting/`.
Returning to the centralized default requires
`--mode centralized --confirmed`.

In a project not migrated, follow the 1.0.0 `next_action` instead: the user
drops the files in the 1.0.0 `_sources/` folder, and the plugin only reads it.

### 5. Obtain Initial Project Inputs

When the phase is `awaiting_sources`, ask for a project description in the
conversation, the initial documents, or both. Do not store their contents in
the state file.

Sources may be supplied by files copied or dropped in `sources/init/`, Google
links, or original locations under the opt-out. Run `sync-sources` before
reading files from `sources/`. After at least one input form is actually
available, run `confirm-inputs` with `--description-provided`,
`--documents-provided`, or both.

### 6. Run Iterative Project Framing

When the phase is `framing_iterations`, open exactly one iteration:

```text
python3 scripts/workflow.py open-iteration --project-root <project-root>
```

In `framing_iteration_preparation`, invoke `project-framing`, analyze the
available inputs, update the working Canvas, and identify every question that
genuinely conditions framing, the technical constraints of the Canvas,
functional design, backlog preparation, or Canvas validation. Write the complete non-duplicated batch in
the Canvas `Questions` section and present that same batch to the user. There
is no numeric cap. Record only the number actually presented:

```text
python3 scripts/workflow.py present-questions \
  --project-root <project-root> \
  --questions-asked <count>
```

A zero count is valid when analysis finds no necessary question and moves
directly to iteration completion. A positive count moves to
`awaiting_framing_answers`.

In `awaiting_framing_answers`, read the existing unanswered questions from
`.project-design/project-canvas.md`. Present or resume those questions without
inventing or duplicating any. A new conversation, a request to save state, or
a technical transition instruction is not a business answer or a deferral.

When new questions emerge while a batch is pending, do not add them to the
Canvas. Present them in the delivery message under the heading `Candidate
questions for the next batch` (French: `Questions candidates pour le prochain
lot`), then open them in the next iteration once the current batch is settled.

For substantive answers, update only the affected Canvas content, write each
answer as the current result in the `Questions` table row of its question,
keep the remaining questions marked `To be provided`, and record the count
received:

```text
python3 scripts/workflow.py record-answers \
  --project-root <project-root> \
  --answers-received <count>
```

For questions the user explicitly defers, keep them in the Canvas section 9
table with the deferred marker in their answer cell, so resumption can
distinguish them from active questions still marked `To be provided`. Then
run:

```text
python3 scripts/workflow.py defer-questions \
  --project-root <project-root> \
  --questions-deferred <count> \
  --confirmed
```

Partial answers and partial deferrals leave the phase unchanged. Follow
`next_action`, which gives the remaining count and requires reading the actual
questions from the Canvas. The state file stores counts only.

When answers plus explicit deferrals cover the presented batch, close it:

```text
python3 scripts/workflow.py close-question-batch \
  --project-root <project-root>
```

The command refuses closure while any question remains unaccounted for. In
`framing_iteration_completion`, finish the Canvas update and close the active
iteration:

```text
python3 scripts/workflow.py complete-iteration \
  --project-root <project-root>
```

Add `--ready-for-review` only when the Canvas is ready for explicit review.
Otherwise the workflow returns to `framing_iterations` for a new explicit
iteration.

If the user requests another iteration from `awaiting_canvas_approval`, run:

```text
python3 scripts/workflow.py continue-framing --project-root <project-root>
```

### 7. Approve the Canvas

When the phase is `awaiting_canvas_approval`, ask the user to approve the
current saved Canvas after linking it and presenting material changes, remaining
blockers, and the three readiness conclusions. After explicit approval, run:

```text
python3 scripts/workflow.py approve-canvas \
  --project-root <project-root> \
  --confirmed
```

Approval is rejected unless `.project-design/project-canvas.md` exists and is
non-empty. Markdown-only delivery then becomes `complete`; an external format
moves to `awaiting_document`. That phase rule applies only to the Word or
Google Docs delivery recorded in the state.

Approval validates the Canvas: right after it, and before any documentary
restitution, ask the two-step version question of the shared
[Document Header Contract](../../shared/document-header/README.md#versioning-rules)
(« Faut-il créer une nouvelle version ? », then major or minor, with a
reasoned recommendation) and let `project-framing` update the Canvas header as
the user decides. The version is never recorded in the state file. Then
`project-framing` hands the Canvas over to `document-project-canvas`, which
updates `documents/project-canvas/project-canvas.md` in Markdown without
asking; a project not migrated keeps the 1.0.0 behaviour, without this
automatic document. This Markdown handoff, like the user's own Markdown
request, runs in any phase, `complete` included, and never changes the state:
it follows every later update of the Canvas as well.

### 8. Produce and Record the Optional Document

When the phase is `awaiting_document`, invoke `document-project-canvas` using
the formats recorded by `set-delivery --formats` (and the stored template of a
state saved before 2.1.0). After native verification, record each delivered
format as a member of the family with
`document_state.py record --deliverable project-canvas --member <docx|google-docs>`
(a project not migrated records no member), then record the delivery with
`workflow.py complete-document`:

- Word with `complete-document --document-file <verified-docx-path>`, the
  file being under `documents/project-canvas/`;
- Google Docs with `complete-document --document-url <verified-native-url>`.

The state becomes `complete` only when every chosen format has its
verified delivery record.

For Word, the script checks basic OOXML package structure. This does not
replace native rendering and semantic verification by `document-project-canvas`.
At completion, apply the interaction contract's actionable handoff; do not
describe the entire project as completed merely because framing is complete.

### 10. Use the Project Memory

Apply the
[project memory rules](../../shared/quality-rules/README.md#project-memory):
read `.project-design/memory/memoire.md` when it exists and is not already
loaded, and let the project memory prevail over the native memory on project
facts, reporting any gap. After consent at start, when the project memory does
not exist yet, offer to initialize it with `project-memory`; a refusal changes
nothing. At the end of a framing iteration, the Canvas approval, and the
document delivery, propose a journal entry and the decisions made, and suggest
the `project-memory` log-session mode; never write the memory yourself.

### 9. Freeze the Canvas

When the next step starts (for example `functional-design`) and the state
shows `canvas_freeze.frozen` as `null`, ask whether to freeze the Canvas and
recommend it once the client has validated it. Record the answer without
changing the phase:

```text
python3 scripts/workflow.py set-canvas-freeze \
  --project-root <project-root> \
  --decision frozen \
  --confirmed
```

A frozen Canvas changes only on the user's express request or an accepted
proposal; scope then evolves in `.project-design/product-backlog.md`. Use
`--decision editable` only when the user explicitly lifts the freeze.

## Recovery and Resumption

On a new conversation or an ambiguous continuation, run `status` and the
layout check, summarize the current phase and recorded choices, then perform
only `next_action`. Calling `start --confirmed` on an existing valid state
resumes it and never resets it. There is intentionally no reset command;
replacing established workflow state requires an explicit future recovery
policy.

When `status` returns `awaiting_framing_answers`, read and present exactly the
unanswered questions already in the Canvas. Do not run `open-iteration` or
`present-questions`. Continue the existing batch until every question is
answered or explicitly deferred.

Migration of an older ambiguous `framing_iterations` state enters
`framing_recovery`. Inspect the Canvas without changing it, then use
`resolve-framing-recovery --confirmed` with either:

- `--mode pending-questions --questions-asked <observed-count>` when its
  current questions were already presented; or
- `--mode new-iteration` when no presented batch is pending.

Never infer a legacy answer, deferral, or pending count from old iteration
counters.

## Boundaries

- Keep business methodology in `project-framing` and documentary methodology
  in `document-project-canvas`.
- Store no project knowledge, confidential source text, questions, or answers
  in the workflow state.
- Never treat a conversation boundary or technical workflow request as a
  business answer or explicit deferral.
- Keep `sources/` (the user's input documents), `documents/` (the generated
  documents), and `.project-design/` (the plugin's machinery) separate. Write
  in `sources/` only through `source_intake.py`, which creates its folders
  and copies or moves a document only with the user's agreement; never write
  in `documents/`, where only the document skills write, and never change a
  `.gitignore` rule, except the 1.0.0 `/_sources/` rule that the migration
  converts.
- Never copy, move, or migrate without the user's agreement, and never delete
  a file.
- Never advance a phase without a successful script transition.
- Never initialize before explicit consent or reset an existing state.
- Never read, write, or move the native memory of Claude Code or Codex
  (`~/.claude/`, `~/.codex/`), and never write the shared project memory
  outside `project-memory` and the user's validation.
- Never invent an unsupported guided transition. `functional-design` remains directly callable outside this
  state machine when its input contract is satisfied.
- Do not require GitHub Spec Kit or a platform-specific runtime.
- Do not invent unsupported project information.

## Future Routing

Guided routing across functional design and backlog work,
automatic cross-artefact consistency, and founded upstream revision remain
future orchestration. The current executable chain is only:

```text
project-design
    -> project-framing
    -> document-project-canvas
       (Markdown after each validated step; Word or Google Docs on request)
```

`meeting`, `chatbot`, and `project-memory` stay directly callable support
skills.

## Shared References

- [Project model](../../shared/project-model/README.md)
- [Quality rules](../../shared/quality-rules/README.md)
- [Terminology](../../shared/terminology/README.md)
- [Spec Kit boundary](../../shared/spec-kit-boundary.md)
