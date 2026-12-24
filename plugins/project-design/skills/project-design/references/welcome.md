# Welcome and Project Initialization

Shared by `project-design`, `project-framing`, `functional-design`,
`product-backlog`, and `meeting`: the same welcome and the same initialization
whichever skill is called first on a project without `.project-design/`. Every
message is written in the user's language, deduced from their messages (English
when it cannot be deduced); in French, address the user with « tu ». Folder
names stay in English.

Commands run from the project root, as
`python3 -I <plugin>/skills/project-design/scripts/<script> ... --project-root <project-root>`.

Run first, writing nothing:

```text
python3 -I <plugin>/skills/project-design/scripts/project_status.py welcome --project-root <project-root>
```

The result holds `project_root`, the folder the plugin will really work in. When
it differs from the folder you passed (the session was opened inside a project,
for example in `sources/init`), use it as `<project-root>` from then on and say
so to the user in one line.

Follow `action`: `welcome` → this file; `resume` → the status path of
`project-design`; `migrate` → the 1.0.0 migration proposal; `refuse` → say the
folder is not a valid target and stop. Nothing is created, moved, or written
before an explicit « Oui ».

## Welcome Text

Show a short text that promises nothing beyond what exists. It says:

- what the plugin does: it frames and specifies an application project — the
  Project Canvas (the project's identity card), the functional design, the
  backlog — up to the documents to hand over;
- what will be created:
  - `sources/`: the user's input documents, filed in `init`, `meeting`, and
    `other`; the plugin only reads them (it writes there only to create these
    folders, to copy a file the user gives, and to move a document with the
    user's agreement);
  - `documents/`: the deliverables, always kept up to date in Markdown, plus
    the formats chosen at each step;
  - `.project-design/` (hidden folder): the project memory — Markdown copies of
    the sources, working files, decisions, and the journal of sessions;
    versioned with the project, it is shared through Git (the user commits and
    pushes; the plugin never commits), so that another team member can resume
    where the user stopped;
  - a delimited block in `CLAUDE.md` and `AGENTS.md` that loads this memory
    (the files are created when missing);
- where: the target folder, by its name and its path (`project_root`), so that
  a user who opened the session in the wrong place sees it before saying yes;
- the three folders `sources/`, `documents/`, and `.project-design/` are
  versioned with the project; the plugin never commits;
- the guarantee: nothing is ever deleted or overwritten without the user's
  agreement.

Say nothing that discourages, replaces, or disables the native memory of
Claude Code or Codex: the project memory complements it.

When `existing_folders` lists `sources` or `documents`, say so in the text: a
folder of that name already holds files, and the « Oui » does not stand for
agreement to use it (see Initialize on Yes). When `instruction_files` shows
`CLAUDE.md` or `AGENTS.md` as present, say that its content is kept and only
the delimited block is added.

Memory language: French when the user writes in French, English otherwise. For
another language the memory is created in English and the welcome says so; no
silent fallback. On an existing project, the memory language is the language of
the existing deliverables (Canvas, Functional Design, backlog), else the user's
language; pass it with `--language`.

Then ask « Initier le projet ? » with two choices, Oui and Non (English:
"Initialize the project?" Yes / No). Use the native choice component when the
platform offers one (for example in Claude Code); otherwise ask in text. An
explicit « Oui » (Yes) is required: silence or an ambiguous reply is not
agreement; create nothing and ask the question again.

Short examples (fictional):

- French: « Ce plugin cadre et spécifie un projet applicatif : Project Canvas,
  conception fonctionnelle, backlog, jusqu'aux documents à transmettre. Je vais
  créer `sources/` (tes documents d'entrée : `init`, `meeting`, `other`),
  `documents/` (les livrables), `.project-design/` (la mémoire du projet,
  partagée par Git) et un bloc dans `CLAUDE.md` et `AGENTS.md`, dans le dossier
  `demo` (`/Users/jeanne/projets/demo`). Les trois dossiers sont versionnés
  avec le projet ; le plugin ne commite jamais. Rien n'est jamais supprimé ni
  écrasé sans ton accord. Initier le projet ? Oui / Non »
- English: "This plugin frames and specifies an application project: Project
  Canvas, functional design, backlog, up to the documents to hand over. I will
  create `sources/` (your input documents: `init`, `meeting`, `other`),
  `documents/` (the deliverables), `.project-design/` (the project memory,
  shared through Git) and a block in `CLAUDE.md` and
  `AGENTS.md`, in the folder `demo` (`/Users/jane/projects/demo`). The three
  folders are versioned with the project; the plugin never commits. Nothing is
  ever deleted or overwritten without your agreement. Initialize the project?
  Yes / No"

**No:** create nothing and say in one sentence how to come back later (call
`project-design` again).

**Yes:** run Initialize on Yes.

## Initialize on Yes

The single « Oui » covers exactly what the welcome announced, in this order:

1. When the welcome check listed `existing_folders`, ask first, right after the
   « Oui » and before `start`, the dedicated question: use that folder as it
   is? On agreement run `start` with `--use-existing`; on a refusal stop,
   create nothing, and explain that the plugin needs these folder names, which
   are not configurable.
2. Run the tree creation (`--use-existing` only after that agreement):

   ```text
   python3 -I <plugin>/skills/project-design/scripts/workflow.py start --project-root <project-root> --confirmed
   ```

   It creates or reuses `.project-design/`, `documents/`, `sources/` with
   `init/`, `meeting/`, and `other/`, and the state file; it writes nothing
   else in `sources/` and changes no `.gitignore`. It returns `sources_layout`,
   which is never saved in the state: `ok` or `missing` (the three folders are
   in place; `missing` means `start` just created them); `legacy` (`sources/`
   held files but none of the three folders: ask the question of Reorganize
   `sources/` in `project-design`, unless the user keeps sources at their
   original locations, the external source mode, where the question is not
   asked); `null` (a project made with plugin 1.0.0, which keeps the 1.0.0
   behaviour: propose the migration instead).
3. Initialize the memory, always passing the create flags (they act only on a
   missing file, and the welcome announced those files); no `--check` step and
   no second question:

   ```text
   python3 -I <plugin>/skills/project-design/scripts/project_memory.py init-memory --project-root <project-root> --language <fr|en> --create-claude-md --create-agents-md --confirmed
   ```

   `--language` is `fr` or `en` as set in the Welcome Text.
4. Report: what was created, what existed and was reused, then the situations
   of Non-Empty Project to handle. For each instruction file, `init-memory`
   reports `file_created`, `block_added`, `unchanged`, `block_replaced`,
   `outdated: rerun with --replace-blocks after agreement` (a block an older
   plugin version wrote: offer to update it; on agreement rerun `init-memory`
   with `--replace-blocks`), or `modified_by_hand: left as is` (a block edited
   by hand: report it and leave it, never overwrite it), or
   `malformed: left as is` (the block markers are broken: the file was left as
   is and the user can fix the markers by hand; the memory files and the other
   instruction file are still handled).

Then present the skills (Skills Presentation).

## Non-Empty Project

After the initialization, handle each situation found, one proposal at a time;
each states what the user would do and why, and nothing is moved or taken over
without agreement.

| Situation | Conduct |
| --- | --- |
| `.project-design/` exists | No welcome: resume with `status` and its `next_action` |
| Project made with plugin 1.0.0 (`_project-design/`) | Propose the migration (`layout_migration.py migrate-layout --check`) instead of the welcome |
| `sources/` or `documents/` exists, non-empty, not made by the plugin | The welcome says so; the « Oui » is not agreement to use it: the dedicated question comes right after, then `start --confirmed --use-existing` on agreement |
| Loose documents in the project | After the initialization, run `scan-legacy` first, then `source_intake.py find-candidates`; propose filing in `sources/init` only the candidates outside `sources/` (`in_sources: false`) that `scan-legacy` does not list as hand-made memory (moved on agreement) |
| Hand-made memory (`CLAUDE.md`, notes, imports) | After the initialization, propose taking it over (`project_memory.py scan-legacy`); the files it lists go to this proposal only, never to `sources/init` |

## Skills Presentation

After the initialization (and the situations above), a short message in the
user's language:

1. **`project-framing`** — the Project Canvas, the identity card that defines
   the project's outline. Recommended to begin: drop the initial documentation
   in `sources/init`.
2. **`functional-design`** — the user stories of each EPIC, detailed.
3. **`product-backlog`** — structuring and estimation of the backlog.

In parallel:

- **`meeting`** — file the documents of a meeting;
- **`chatbot`** — ask questions about the project;
- **`project-memory`** — present the memory to a new team member, consolidate
  it, or take it over; it keeps itself up to date.

Do not present the `document-*` skills: the plugin launches them itself. End
with one line reminding the user that they can ask « où en est-on ? » (EN
"where do we stand?") at any time.

## Existing Project Without Memory

A project made with 2.0.0 or 2.1.0, migrated from 1.0.0, or whose memory was
refused has `.project-design/` but no `memory/`. At the first end of a validated
step of the conversation, explain that the memory keeps itself up to date and
ask whether it may be created, with the blocks of `CLAUDE.md` and `AGENTS.md`.
On agreement run Initialize on Yes step 3 (`init-memory`). On refusal, write
nothing (no file, no journal entry, no decision) and ask again at most once
per conversation.

A managed block reported `outdated` is updated the same way on agreement:
run `init-memory --replace-blocks --check` first and show its list (the blocks
it replaces and any block it would add to a file that has none), then
`--confirmed`; a block edited by hand is reported and never overwritten
(`modified_by_hand: left as is`).

## Existing Project With Memory

When the memory exists, the `workflow.py status` warnings and
`project_status.py status` can still show a managed block of `CLAUDE.md` or
`AGENTS.md` as `outdated` (written by a plugin from 0.8.0 to 2.1.0). Offer the
update once per conversation, at a validated step. Run
`init-memory --replace-blocks --check` first and show its list in the
proposal: the blocks it replaces and any block it would add to a file that has
none (the agreement covers that whole list); on agreement run
`init-memory --replace-blocks --confirmed` (the block keeps its language). A
block edited by hand, or with malformed markers, is reported once and never
overwritten.
