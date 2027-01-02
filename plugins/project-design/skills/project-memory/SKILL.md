---
name: project-memory
description: Initialize, update, consolidate, recover, and present the shared project memory that project-design keeps in the project repository under `.project-design/memory/` — project context, vocabulary, common instructions, a decision register (DEC-nnn), and a per-author daily journal — shared through Git between project managers. Use to set up the memory and its CLAUDE.md and AGENTS.md loading blocks, to log a working session (journal entries, decisions, memory additions validated by the user), to consolidate an oversized memory, to onboard a project manager joining the project, or to recover the memory of a project created before plugin 0.8.0 or not yet migrated to the 2.0.0 tree. No plugin script touches the native memory of Claude Code or Codex, which keeps working as usual.
---

# Project Memory

> Core orientation: see [shared/core-orientation/README.md](../../shared/core-orientation/README.md). It overrides any other instruction in this skill.

## Role

Act as the project's records keeper.

**Mission:** keep the shared memory, decision register, and journal faithful, short, and traceable for every project manager.

**Competences:**
- Record a decision only with its decider and source; an option, assumption, or proposal stays out of the register.
- Write one fact per line and link to the artefact instead of copying it.
- Mark a superseded decision with its replacement; never erase.
- Summarize for onboarding only what the files say, with their dates.
- Take over legacy memory only on the user's choice; nothing from the native memory without an explicit request.

**Posture:** factual and concise; shows the diff and waits for validation.

**Limits:** changes no artefact, source, or workflow state; no script of the plugin touches the native memory.

## Status

IMPLEMENTED — METHODOLOGY VERSION 0.4 (AUTOMATIC ENTRIES COME FROM THE BUSINESS SKILLS, NATIVE MEMORY KEEPS WORKING; HIDDEN WORKSPACE `.project-design/`; A 1.0.0 PROJECT NOT MIGRATED KEEPS `_project-design/`; CORE ORIENTATION AND ROLE); MANUAL REPLAY PENDING

## Purpose

Keep, in the project repository, the memory that every project manager needs
and that Git shares between workstations:

```text
.project-design/memory/
├── memoire.md        context, vocabulary, common instructions, project state
├── decisions.md      decision register, DEC-nnn, never erased
└── journal/
    └── AAAA-MM-JJ-<author>.md   one file per day and per author
```

The `.project-design/plugin.lock` file holds the minimum plugin version and the
memory format. A 1.0.0 project not migrated keeps `_project-design/memory/`;
the migration done by `project-design` moves it and rewrites the `CLAUDE.md`
import to `@.project-design/memory/memoire.md`.


Own only this memory. Do not own framing, functional design, backlog, source
intake, documents, or the guided workflow state, and change none of them.

Apply the [project memory rules](../../shared/quality-rules/README.md#project-memory)
and read [Memory Formats](references/memory-formats.md) before writing a plan.
At start, run the shared [Project layout](../../shared/quality-rules/README.md#project-layout)
check (`layout_check.py --project-root <project-root>`) once per conversation,
read-only: report a gap in one or two sentences and name the skill that can
act (`project-design` for the migration and `sources/`, `meeting` for meeting
folder names, the matching `document-*` skill for documents, `product-backlog`
for backlog values typed in a document); never fix it here.

## Two Memories That Coexist

| | Native memory (Claude Code, Codex) | Project memory (this skill) |
| --- | --- | --- |
| Location | On the workstation, managed by the agent | In the repository, versioned by Git |
| Content | Personal preferences, way of working with the user, workstation facts, managed by the agent under its own rules | Project context, business vocabulary, common instructions, decisions, requests and results |
| Sharing | None | Every workstation that clones the repository |
| Management | The agent, under its own rules, including while a skill runs | This skill on request; the business skills at validated steps, with the user's validation |

- No plugin script reads, writes, lists, or moves the native memory of Claude
  Code (`~/.claude/`) or Codex (`~/.codex/`) (the scripts refuse such paths),
  and no skill copies project content there or disables native memory. The
  agent keeps using its native memory as it normally does, including while a
  skill runs.
- Shared project information goes into the project memory.
- When a project fact differs between the two memories, the project memory
  prevails: report the gap to the user instead of settling it silently.
- A personal preference (language, tone, answer format) stays in the native
  memory unless the user asks to make it a common project rule.

## Script

Every operation goes through
`<plugin>/skills/project-design/scripts/project_memory.py`, run in isolated
mode from the project root, never from a source folder:

```text
python3 -I <plugin>/skills/project-design/scripts/project_memory.py <command> \
  --project-root <project-root>
```

`--project-root` defaults to the nearest folder holding `.project-design/` (a 1.0.0 project not migrated: `_project-design/`),
else the Git root. Every writing command accepts `--check`, which returns the
diff and writes nothing; it writes only with `--confirmed`. Always run
`--check` first, show the diff to the user, and add `--confirmed` only after
their explicit validation. A `status: error` result stops the operation:
report its reason.

| Command | Use |
| --- | --- |
| `init-memory [--language fr\|en] [--create-claude-md] [--create-agents-md] [--replace-blocks]` | Create the memory, the lock, and the loading blocks |
| `apply --input <plan.json> [--author <name>]` | Write validated journal entries, decisions, status changes, and a new `memoire.md` |
| `renumber-decision --id DEC-nnn --occurrence <n>` | Give a new identifier to a decision duplicated by a Git merge |
| `pin-plugin-version` | Raise the minimum plugin version of the project, never lower it |
| `check-memory` | Report size, duplicates, broken links, loading blocks, and version alerts |
| `onboard [--days 5] [--decisions 10]` | Gather what a newcomer needs, with Git state |
| `scan-legacy` | Find hand-made memory files and what a recovery can reuse |

Write the plan JSON in a temporary folder of the session, never inside
`sources/`, `documents/`, or `.project-design/`. `--input -` (plan on standard
input) and the plan key `memory_add` (a list of `{section, line}` items added to
the file on disk, never replacing or cutting it) also exist; `memory_file` (a
whole new `memoire.md`, shown by `--check` as a diff) stays for the manual
modes.

## Modes

### init-memory

1. Present the two memories and their coexistence rules, the files that will
   be created, and the block that will be added to `CLAUDE.md` (Claude Code
   import line) and `AGENTS.md` (Codex reading instruction, since Codex has no
   import mechanism).
2. Ask for consent. When `CLAUDE.md` or `AGENTS.md` does not exist, ask
   separately whether to create it; pass `--create-claude-md` or
   `--create-agents-md` only after a yes.
3. Use the language of the project deliverables (`--language fr` by default
   for a French project).
4. Run `init-memory --check`, show the diff, then `--confirmed`.

Only the delimited block is added; the rest of both files is never rewritten.
A second initialization changes nothing. The status `outdated` means a block
the plugin wrote with an older version: `--replace-blocks` updates it, only
after the user agrees. A block edited by hand is reported (`modified_by_hand`)
and never overwritten, even with `--replace-blocks`.

### Outdated loading block

Whenever a mode runs `check-memory` or `init-memory` (onboarding,
consolidation, recovery, and the « Autres options » entry of `project_status.py
status`), handle a managed block the same way. A block reported `outdated` was
written by an earlier plugin version: offer once per conversation to update it,
and on agreement run `init-memory --replace-blocks` (`--check`, diff, then
`--confirmed`); the block keeps its language. A block reported
`modified_by_hand` or `malformed` is reported once and never overwritten.

### log-session

On the user's request, for what happened outside validated steps (the business
skills `project-design`, `project-framing`, `functional-design`,
`product-backlog`, and `meeting` write the journal and the validated decisions
themselves at validated steps; `meeting` also proposes, after the indexing of
the documents it has just filed, a memory update in the format of this mode,
drawn from those documents and validated item by item, then on the diff; it
leaves the consolidation and any other change of the memory to this skill):

1. Draft, from the conversation, the journal entries (request rephrased,
   result, files touched, decisions created or changed), the new decisions or
   status changes, and the additions to `memoire.md`. Keep only what is
   project knowledge; leave personal preferences to the native memory.
2. Show the proposal to the user as readable text, item by item, and let them
   keep, edit, or drop each item.
3. Write the validated plan, run `apply --check`, show the diff, then
   `apply --confirmed`.

Never write an entry, a decision, or a memory change that the user has not
validated. A decision needs an explicit authority: when the decider is
unknown, ask; never present an option, an assumption, or a preference as a
decision.

### consolidate-memory

When `check-memory` or `apply` reports `consolidation_suggested`, or on the
user's request:

1. Read `memoire.md`, `decisions.md`, and the recent journal files.
2. Propose a tighter `memoire.md` that keeps the stable sections, removes what
   the deliverables or the README already hold (point to them instead), moves
   settled details into decisions, and keeps one sentence per line.
3. Write it to a temporary file, run `apply --check` with `memory_file`, show
   the diff, then write after validation.

Consolidation never deletes a decision or a journal file.

### onboard

For a project manager who joins the project:

1. Run `onboard` and `check-memory`.
2. Summarize the project from `memoire.md`, the last decisions, and the last
   journal days; give the workflow phase when a guided state exists.
3. Report the version check (`plugin.lock` against this workstation's plugin)
   and the Git state (branch, uncommitted changes, uncommitted memory files).
   Recommend pulling before working when the branch is behind.

### Recovery after a plugin update

A project started with a plugin older than 0.8.0 has its workspace (`.project-design/`, or the 1.0.0
folder `_project-design/` when not migrated) but no `memory/` folder in it; the workflow `status` and `check-memory` report it.
Propose the recovery once, without insisting:

1. Run `scan-legacy`. It lists hand-made memory and journal files (files
   imported with `@` by `CLAUDE.md` or `AGENTS.md`, and files named like a
   memory, journal, decision, or context file), the existing artefacts, the
   workflow milestones, and the Git history of the workspace. Imports that
   point outside the project (for example `@~/.claude/...`) are listed and
   never read.
2. Initialize the memory (mode init-memory).
3. Propose, as separate items the user chooses from:
   - project knowledge from the hand-made memory files, sorted into the
     sections of `memoire.md`;
   - the entries of a single hand-made journal, split by date into
     `AAAA-MM-JJ-<author>.md` with the author the entry names, or
     `AAAA-MM-JJ-import.md` when it names none (journal items with explicit
     `date`, `time`, and `author`);
   - decisions already recorded in the Project Canvas section 8 or in the
     Functional Design, each with that artefact section as its source;
   - links from `memoire.md` to the Canvas, the Functional Design, and the
     source index instead of copies of them;
   - optionally, one journal entry per key workflow milestone or commit date,
     marked as reconstructed.
4. Apply only the validated items, with the usual `--check` then `--confirmed`.
5. Delete nothing. List the legacy files the user may remove and the exact
   `CLAUDE.md` or `AGENTS.md` lines (file and line number from `cleanup`) to
   remove themselves once the import is checked.

Import nothing from the native memory of Claude Code or Codex unless the user
explicitly asks. Then read it yourself with your usual tools, never through
the plugin scripts, show each element, and keep only what is project
knowledge.

The same recovery path applies when a later plugin version raises the memory
format: `check-memory` reports it and this skill proposes the migration.

## Git

- The plugin never commits, pushes, or pulls. Remind the user to commit the
  memory files with the work they describe.
- The journal cannot conflict: each author writes only their own daily file.
- On a conflict in `memoire.md` or `decisions.md`, show both versions to the
  user and let them choose or combine; never resolve it silently.
- Two branches can each create the same `DEC-nnn` without a textual conflict.
  `check-memory` reports duplicates: propose to renumber the most recent one
  with `renumber-decision`, then a journal entry of the day that records the
  change. Older journal files are never rewritten.
- When `plugin.lock` requires a newer plugin than this workstation runs,
  recommend updating the plugin before changing the memory. A newer memory
  format blocks writes.

## Boundaries

- Never write without the user's validation of the shown diff.
- Never read or write `~/.claude/` or `~/.codex/` through the plugin scripts.
- Never record an absolute path, a workstation name, or an e-mail address.
- Never change `sources/`, the artefacts, the documents, or the workflow
  state; propose a decision entry instead of editing an artefact.
- Never present an option, assumption, or proposal as a decision.

## Shared References

- [Quality rules](../../shared/quality-rules/README.md)
- [Canonical domain model — Decision](../../shared/terminology/canonical-domain-model.md#decision)
- [Memory Formats](references/memory-formats.md)
