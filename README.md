# Globalis Project Design

[English](#english) · [Français](#français)

---

## English

Globalis marketplace providing the `project-design` plugin for Codex and
Claude Code.

The plugin structures the design of application and software projects:
framing with a Project Canvas, a living Functional Design, then documentary
restitution in Markdown, Microsoft Word, or Google Docs (Excel or Google Sheets for the backlog). Its `chatbot` skill
turns the repository into the project memory: ask any question and get a
sourced answer. Its `project-memory` skill keeps a memory shared through Git
between project managers (context, decisions, journal), alongside the native
memory of Claude Code and Codex. Its `meeting` skill files the documents of
workshops and project committees. The plugin keeps project knowledge separate
from its formatting, creates nothing without explicit consent, and organizes a
project in three places: your documents in `sources/`, the generated
documents in `documents/<deliverable>/`, and its working files in the hidden
folder `.project-design/`.

### Contents

- [Installation](#installation)
- [Update and removal](#update-and-removal)
- [Usage](#usage)
- [Available skills](#available-skills)
- [What the plugin writes in a project](#what-the-plugin-writes-in-a-project)
- [Project tree, migration and the Codex hook](#project-tree-migration-and-the-codex-hook)
- [Resuming and next steps](#resuming-and-next-steps)
- [Verification commands](#verification-commands)
- [Repository structure](#repository-structure)
- [Maintainer validation](#maintainer-validation)

### Installation

The GitLab repository is private: installing directly from GitLab requires
valid access to the `globalis-ms` group and an SSH key registered on GitLab.

For non-technical users in a ChatGPT/Codex workspace, an administrator can
install this plugin and publish it to the workspace for selected roles. Users
then install it from the graphical plugin directory.

The marketplace and the plugin are both named `project-design`, so the
installation identifier is `project-design@project-design`.

**Claude Code**

```bash
claude plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
claude plugin install project-design@project-design
```

The same can be done from `/plugin` or from the Claude Code Desktop plugin
browser. Restart Claude Code before first use.

**Codex**

```bash
codex plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
codex plugin add project-design@project-design
```

The plugin can also be installed from the application's plugin directory.
Start a new conversation before first use.

### Update and removal

| Action | Claude Code | Codex |
|---|---|---|
| Update | `claude plugin marketplace update project-design` then `claude plugin update project-design@project-design` | `codex plugin marketplace upgrade project-design` then `codex plugin add project-design@project-design` |
| Check installed version | `claude plugin list` | `codex plugin list` |
| Uninstall | `claude plugin uninstall project-design@project-design` | `codex plugin remove project-design@project-design` |
| Remove the marketplace | `claude plugin marketplace remove project-design` | `codex plugin marketplace remove project-design` |

Refresh the marketplace before updating the plugin, otherwise the former copy
stays installed. Restart Claude Code or start a new Codex conversation after
an update.

### Usage

#### Running a skill

| Assistant | Invocation |
|---|---|
| Claude Code | `/project-design:<skill>`, for example `/project-design:project-design` or `/project-design:project-framing` |
| Codex | Name the skill in the request, for example `Use project-design for /path/to/my-project.` |

The skills also trigger on a natural request, such as "frame my project".
Start the assistant from the root of the target project.

#### Complete walkthrough

The guided workflow is launched once with `project-design`; the following
steps are plain answers in the same conversation. Commands are given for
Claude Code; in Codex, name the skill in the sentence instead
(`Use project-design for …`).

**Step 1 — Start and consent**

- Command: `/project-design:project-design`
- Example prompt:

  ```text
  /project-design:project-design Guide the specification of the application
  in /path/to/my-project.
  ```

- The plugin presents the skills and the folders it will create, then asks:
  "Do you agree to use the plugin for this project?"
- Your answer: `Yes, I agree.` A refusal creates nothing.
- The plugin then asks for the initial documents and copies them into
  `sources/init` (the originals stay where they are).
- Result: `.project-design/` (hidden: working files, state, index, memory),
  `sources/` with `init/`, `meeting/`, and `other/`, and `documents/` with one
  folder per deliverable. A non-empty `sources/` or `documents/` that already
  exists is used only after you agree. `sources/` belongs to you: the plugin
  only creates folders, copies a file whose path you gave, and moves a
  document with your agreement; it adds no `.gitignore` rule.

**Step 2 — Stage**

- Question: "Which stage should be run?" `project-framing` is proposed by
  default, the only stage routed by the guided workflow.
- Your answer: `Start with framing.`

**Step 3 — Delivery format**

- The Markdown Canvas is always produced. The plugin says so: « Le Markdown
  est toujours produit. Présentation neutre pour l'instant : tu pourras plus
  tard fournir ton propre modèle. »
- Question: "Word, Google Docs, both, or none besides the Markdown?" The
  question is asked once for the Canvas and never again once recorded; there
  is no template question, the presentation is neutral.
- Example answers: `Markdown only.` or `Also a Word document.`

**Step 4 — Sources and technical foundation**

- The plugin invites you to drop or copy documents yourself into
  `sources/` (the initial documentation goes in `sources/init`), to provide
  links, or to describe the project in the conversation. New documents found
  elsewhere in `sources/` are proposed for filing in the right folder and for
  indexing. It then runs `sync-sources`, which indexes the files and keeps
  Markdown copies of them under `.project-design/sources/`, and gives you its
  summary.
- Question asked in the same message: "Is a technical foundation imposed or
  already chosen? Must it prepare future evolutions, for example other
  channels or other applications?"
- Example answer:

  ```text
  I dropped the brief and the old user manual into sources/init.
  The manual defines the scope to take over. No technical foundation is
  imposed, but the tool must later open to a mobile application.
  ```

- Optional opt-out: `Keep my sources at their original location.`
- With documents already in `sources/` before the start, the plugin may ask
  once: "Do you want to review the organization of your documents in
  `sources/`?" and proposes the move into `init/`, `meeting/`, and `other/`.

**Step 5 — Analysis and first Canvas**

- No input is needed. The plugin reads every source completely and writes
  `.project-design/project-canvas.md`: document header (title, subtitle,
  version, reference documents, version history), preamble, list of parts, then
  ten numbered sections; the module list, the MVP and Outside MVP EPICs (with
  a Source column), Risks, Decisions, and Questions are tables,
  and every element cites its source.
- The delivery message lists how each source was read, flags any unread
  source, and states which Risk solutions are proposals awaiting validation.

**Step 6 — Question batches**

- The plugin presents every necessary decision question, numbered, with
  options, consequences, and a recommendation.
- Example answer:

  ```text
  1: online reservation is in the MVP. 2: loans last 14 days.
  I defer question 5.
  ```

- Unanswered questions show `To be provided`; answered ones keep their number
  and answer. New questions found during a pending batch are proposed as
  candidates for the next batch. Batches continue until the Canvas is ready.

**Step 7 — Canvas approval**

- The plugin links the Canvas, summarizes the changes and remaining blockers,
  then asks: "Do you approve the Canvas, or do you want another iteration?"
- Example answers: `I approve the Canvas.` or
  `Another iteration: clarify the scope of the notifications module.`

**Step 8 — Final document (only if requested in step 3)**

- No input is needed: `document-project-canvas` is called automatically and
  produces `documents/project-canvas/` documents in each chosen format (a Word
  file, a native Google Docs link), then verifies them. The Markdown document
  `documents/project-canvas/project-canvas.md` is kept up to date after each
  validated step, without a question.
- To produce or redo the document outside the guided run:

  ```text
  /project-design:document-project-canvas Turn the validated Canvas into a
  professional Word document with the default structure.
  ```

**Step 9 — Next stage: Functional Design**

- The guided workflow ends after framing and recommends the next action.
  `functional-design` is not routed by the workflow: call it directly.

  ```text
  /project-design:functional-design Build the Functional Design from the
  validated .project-design/project-canvas.md, without technical architecture.
  ```

- First questions: "Do you want to freeze the Canvas?" (recommended once the
  client has validated it; a frozen Canvas no longer changes unless you
  expressly ask), then the backlog scales: effort in ideal days or story
  points, value in MoSCoW or T-shirt size (XS to XL), priority as an integer
  (1 to 5 by default, or up to the bound you give; 1 is the highest) or T-shirt size,
  the formats of the Functional Design (Word, Google Docs, both, or none
  besides the Markdown) and of the backlog (Excel, Google Sheets, both, or
  none), and the drafting mode: complete document, or step by step (users and
  rights, backlog and 2.1, processes, global rules, detailed specifications),
  with your review and the skill's remarks after each step.
- Output: `.project-design/functional-design.md`, whose 2.1 lists each module
  with all its user stories (`US-<num>`, extracted from the sources of each
  Canvas EPIC), and `.project-design/product-backlog.md`, with one row per
  user story under its EPIC in an MVP part and an Outside MVP part, and empty Effort,
  Value, and Priority columns, labelled with your scales, that you fill. Both
  files stay synchronized.
- Restitution: `document-functional-design` keeps the functional
  specifications up to date after each validated step in
  `documents/functional-design/`: the Markdown
  `functional-design.md`, a copy of the whole artefact under its document
  header, and the Word or Google Docs chosen.

**Step 3: structure and estimate the backlog**

  ```text
  /project-design:product-backlog Take over the backlog seeded by
  functional-design and structure it into EPICs and user stories.
  ```

- First questions, in one block with a recommendation each: columns, scope
  (MVP only or MVP and Outside MVP), restitution views, and the title and
  subtitle when the file has none. The scales of the seeded file are reused.
- Output: `.project-design/product-backlog.md`, managed by `product-backlog`
  from then on: an EPIC table and a User Stories table, MVP and Outside MVP
  rows together with a Périmètre column, each user story written « En tant
  que …, je peux … dans l'objectif de … » with its acceptance criteria and
  sources, and your Effort, Value, and Priority values kept. The delivery
  message gives the totals of your numeric values. `functional-design` then
  updates only its inventory 2.1.
- Your values: type Effort, Value, and Priority directly in
  `documents/product-backlog/product-backlog.md`; `product-backlog` imports
  them on request (a value you clear in the document is reported too), and
  `document-product-backlog` never regenerates over values not yet imported,
  except values you declined at the import, and then only with your
  agreement.
- Restitution: the Markdown backlog document is kept up to date
  automatically with the Excel or Google Sheets chosen at the start of
  `functional-design` (an Excel is updated in place when possible, a Google
  Sheets always); `/project-design:document-product-backlog` also renders
  the view by EPIC (a tab of the family's workbook, kept up to date with it)
  or the client version (a delivery on request, outside the family), and Word
  or Google Docs on request: once asked for, they join the family like the
  other formats.

**Resuming in a new conversation**

```text
/project-design:project-design Resume the workflow in /path/to/my-project.
```

The plugin reads the recorded step and continues exactly there; pending
questions are presented again without duplication.

#### Which command for which need

| Need | Command (Claude Code) |
|---|---|
| Start or resume the guided workflow | `/project-design:project-design` |
| Frame a project directly, outside the guided workflow | `/project-design:project-framing` |
| Build or update the Functional Design | `/project-design:functional-design` |
| Produce the Canvas document (Markdown, Word, Google Docs) | `/project-design:document-project-canvas` |
| Structure, estimate, or resynchronize the backlog | `/project-design:product-backlog` |
| Produce the backlog views (Markdown, Google Sheets, Excel, Word, Google Docs) | `/project-design:document-product-backlog` |
| Produce the functional specifications (Markdown) | `/project-design:document-functional-design` |
| File the documents of a workshop or a project committee | `/project-design:meeting` |
| Ask questions about the project (sourced answers, read-only) | `/project-design:chatbot` |
| Set up, log, consolidate, or recover the shared project memory; onboard a newcomer | `/project-design:project-memory` |

#### Typical requests

Commands below are for Claude Code. In Codex, drop the `/project-design:<skill>`
prefix and name the skill in the sentence. Requests may be written in any
language.

| Goal | Command |
|---|---|
| Start the guided workflow | `/project-design:project-design Guide the specification of the application in /path/to/my-project. Ask for my consent before creating .project-design/.` |
| Resume after a conversation change | `/project-design:project-design Resume the workflow in /path/to/my-project from the recorded next action.` |
| Frame directly from sources | `/project-design:project-framing Build a Project Canvas in English from docs/brief.md and docs/workshop-notes.md for /path/to/my-project.` |
| Create the Functional Design | `/project-design:functional-design Build the Functional Design from the validated .project-design/project-canvas.md, with stable identifiers and the synchronized Product Backlog, without technical architecture.` |
| Produce the Word document of the Canvas | `/project-design:document-project-canvas Turn the validated Canvas into a professional Word document with the default structure and verify it before delivery.` |
| Take over the backlog | `/project-design:product-backlog Take over .project-design/product-backlog.md, one EPIC table and one User Stories table, MVP and Outside MVP, and give the totals of my Effort values.` |
| Produce the backlog in Excel | `/project-design:document-product-backlog Produce the detailed view, the view by EPIC, and the client version in Excel and verify the file before delivery.` |
| File a meeting | `/project-design:meeting File the documents of the workshop of 15/12/2026; the minutes are attached.` |
| Question the project memory | `/project-design:chatbot` then ask questions one after another; say "done" to end the session |
| Set up the shared project memory | `/project-design:project-memory Initialize the project memory in /path/to/my-project and show me the CLAUDE.md and AGENTS.md blocks before writing.` |
| Log the session | `/project-design:project-memory Log this session: propose the journal entries and decisions, I will validate them.` |
| Join a project | `/project-design:project-memory Onboard me: state of the project, last decisions, last journals, plugin version, and Git state.` |

The more the request says (sources, language, format, decisions already
made), the fewer questions the plugin asks.

### Available skills

| Skill | Status | Role | Deliverable |
|---|---|---|---|
| `project-design` | Implemented | Guided entry: consent, initialization, initial documents, stage choice, resumption across conversations, migration of a 1.0.0 project, reorganization of `sources/` | `.project-design/project-design-state.json` (control state only) |
| `project-framing` | Implemented | Step 1: framing and ten-section Project Canvas | `.project-design/project-canvas.md` |
| `functional-design` | Implemented | Step 2: living Functional Design and synchronized Product Backlog from a validated Canvas | `.project-design/functional-design.md`, `.project-design/product-backlog.md` |
| `meeting` | Implemented | Support skill, meeting secretary: files the documents of a workshop or a project committee in `sources/meeting/aaaammjj_<type>` and proposes their indexing, then the project memory update the filed documents call for (explicit decisions, status changes, memory lines), written only after your validation; never summarises the meeting | `sources/meeting/aaaammjj_workshop` or `aaaammjj_committee` |
| `document-project-canvas` | Implemented | Documentary restitution of the validated Canvas, every document kept up to date together | `documents/project-canvas/` (Markdown, `.docx`, or Google Docs link) |
| `chatbot` | Implemented | Read-only question session on the project memory (`sources/`, `documents/`, and `.project-design/`): answer, sources, follow-up question when unclear; reports a layout gap | None (answers in the conversation) |
| `project-memory` | Implemented | Shared project memory versioned with the project, complementary to the native memory of Claude Code and Codex: context, decision register, per-author journal; initialization, session logging, consolidation, onboarding, recovery | `.project-design/memory/`, `.project-design/plugin.lock`, delimited blocks in `CLAUDE.md` and `AGENTS.md` |
| `product-backlog` | Implemented | Step 3: takeover of the backlog, EPICs, user-story sentences, and totals of your values | `.project-design/product-backlog.md` |
| `document-functional-design` | Implemented | Functional specifications in Markdown, Word, or Google Docs, the whole Functional Design under its header | `documents/functional-design/functional-design.md`, `.docx`, or a Google Docs link |
| `document-product-backlog` | Implemented | Backlog views in Markdown, Google Sheets, Excel, Word, or Google Docs | `documents/product-backlog/product-backlog.md`, `.xlsx`, `.docx`, or a Google link |

Each specialized skill stays directly callable. Technical design stays outside
the plugin: the Canvas only frames its constraints in section 6 (target stack,
technical constraints, target infrastructure, data migration).

### What the plugin writes in a project

Only after consent, and only what was requested:

| File | Purpose |
|---|---|
| `.project-design/project-design-state.json` | Guided workflow control state: phase, choices, counters, history; never business content |
| `.project-design/project-canvas.md` | Project Canvas: current validated position of the project |
| `.project-design/project-canvas-audit.md` | Traceability audit, only when explicitly requested |
| `.project-design/functional-design.md` | Living Functional Design, when the skill is called |
| `.project-design/product-backlog.md` | Backlog seeded from the Canvas by `functional-design`, then managed by `product-backlog` (EPIC table and User Stories table); Effort, Value, and Priority filled by the user |
| `documents/<deliverable>/` | Generated documents, one folder per deliverable: `documents/project-canvas/`, `documents/functional-design/`, `documents/product-backlog/`; Markdown always, plus the formats chosen for each deliverable, kept up to date together; written by the `document-*` skills only |
| `.project-design/documents.json` | Fingerprints of the generated documents, to detect a hand edit; never edited by hand |
| `.project-design/snapshots/<deliverable>/` | Snapshot of the content generated for each document of the deliverable, to show a hand edit by element; never edited by hand |
| `sources/` (`init/`, `meeting/`, `other/`) | Your source documents; the plugin only creates the folders, copies a file whose path you gave, and moves a document with your agreement; originals stay authoritative |
| `.project-design/sources/` (`index.json`, `index.md`, `md/`) | Source index and Markdown copies written by `sync-sources`; read first by the skills, never edited by hand; PDF conversion needs `pypdf` |
| `.project-design/memory/` (`memoire.md`, `decisions.md`, `journal/`) | Shared project memory: the journal is written automatically at each validated step, decisions and facts to remember are recorded with the step's agreement after « À noter », and `project-memory` handles the manual modes; one journal file per day and per author |
| `.project-design/plugin.lock` | Minimum plugin version required by the project; an older workstation gets an alert |
| Delimited block in `CLAUDE.md` and `AGENTS.md` | Loads the project memory at startup (Claude Code import, Codex reading instruction); the rest of the files is never rewritten |

The project memory complements the native memory of Claude Code and Codex,
which keeps working as usual, including while a skill runs; the plugin never
reads, writes, lists, or moves it. Shared project facts go into the project
memory, personal preferences stay in the native memory. The plugin never
commits or pushes.

### Welcome, automatic memory and next step

On a folder without `.project-design/`, the first skill called
(`project-design`, `project-framing`, `functional-design`, `product-backlog`, or
`meeting`) shows the same welcome: what the plugin does, what a "Yes" creates
(`sources/` with `init/`, `meeting/`, and `other/`; `documents/`; the hidden
`.project-design/` with the project memory; a delimited block in `CLAUDE.md` and
`AGENTS.md`), the guarantee « Rien n'est jamais supprimé ni écrasé sans ton
accord », then "Initialize the project?" (« Initier le projet ? ») with Yes and
No. An explicit Yes is required: silence or an ambiguous answer is not
agreement, and No creates nothing. A single Yes creates the tree, the memory,
and the blocks; a non-empty `sources/` or `documents/` keeps its own question,
asked right after the Yes and before any creation. The skills are then
presented in this order: `project-framing`, `functional-design`,
`product-backlog`, alongside `meeting`, `chatbot`, and `project-memory`; the
`document-*` skills are launched by the plugin and not presented. Messages are
in your language (English by default, « tu » in French).

At each validated step, the skill writes one journal entry without asking; the
decisions and facts of the step are listed under « À noter » ("To record")
before the step's agreement and recorded with that agreement, then the skill
says "Noted in the journal" (« Noté dans le journal ») with the `DEC-nnn`
created. A decision you have not seen under « À noter » is not written.
`chatbot` and the `document-*` skills never write the memory; `project-memory`
keeps its manual modes (session close, consolidation, onboarding, recovery). On
an existing project without memory, or with a block from an earlier version, at
most one proposal is made per conversation and nothing is written in `CLAUDE.md`
or `AGENTS.md` without agreement; a block edited by hand is reported and never
overwritten.

At the end of a validated step or a delivery (never at each message), the skill
ends with a "Recommended next step" (« Prochaine étape conseillée ») line and at
most two other options; "where do we stand?" (« où en est-on ? ») gives the same
status at any time. Both come from the read-only script `project_status.py`.

### Project tree, migration and the Codex hook

```text
<project>/
├── sources/              # your input documents
│   ├── init/             # initial documentation
│   ├── meeting/          # one folder per meeting: aaaammjj_workshop, aaaammjj_committee
│   └── other/            # other documents, such as client feedback
├── documents/            # generated documents
│   ├── project-canvas/
│   ├── functional-design/
│   └── product-backlog/
└── .project-design/      # working files, state, source index, memory, fingerprints
```

Folder names stay in English whatever the language of the project.

- **Documents kept up to date.** After each validated step, the business skill
  hands over to its `document-*` skill, which updates every document of the
  deliverable (the Markdown, always, and the Word, Excel, Google Docs, or
  Google Sheets chosen at the start of the step) without asking. The Markdown
  is always produced; the presentation is neutral, and your own template comes
  in a later version. There is one document per format and no frozen copy at a
  new version: Word and Excel files are renamed, and you export a PDF to
  freeze a state.
- **Hand edits.** A document edited by hand (Markdown, Word, Excel, or Google
  document) is detected through the fingerprints in
  `.project-design/documents.json` and the snapshots in
  `.project-design/snapshots/<deliverable>/`, shown to you by element
  (`Élément | Dans <document> | Dans le fichier de travail`), and carried back
  to the working file through the owning business skill only with your
  agreement; it is never overwritten. If you refuse a difference, that
  document keeps your edit and is not regenerated until you decide. Before a
  modified Word is regenerated, the plugin asks: « ta mise en forme sera
  perdue, on continue ? ». A Word or Excel produced before 2.1.0 is adopted
  only with your agreement.
- **New documents in `sources/`.** The plugin proposes to file them in the
  right folder and to index them; a declined indexing is proposed again, in
  one line, in the next conversation.
- **A check at every message.** A `UserPromptSubmit` hook
  (`hooks/hooks.json` at the bundle root, script `layout_check.py`) checks the
  tree at every message, read-only and under one second, and says nothing when
  nothing is off. Claude Code loads it by itself. **In Codex, trust the hook
  with `/hooks`**; after each plugin update, open `/hooks` and trust the hook
  again if Codex asks. Until then, every skill runs the same check when it
  starts.
- **Migrating a 1.0.0 project.** A project made with plugin 1.0.0 keeps the
  1.0.0 folders (`_project-design/`, `_sources/`, documents in
  `_project-design/documents/`) and the 1.0.0 behaviour until you accept the
  migration, proposed once per conversation by the hook or any skill and run
  by `project-design` (`layout_migration.py migrate-layout --check`, then
  `--confirmed`). It renames the two folders, files the documents in
  `documents/<deliverable>/`, rewrites the paths in the working files, the
  state, `memory/memoire.md`, and the managed blocks of `CLAUDE.md` and
  `AGENTS.md`, replaces the 1.0.0 `.gitignore` rule `/_sources/` by `/sources/`, and
  raises `minimum_plugin_version` to `2.0.0` in `.project-design/plugin.lock`.
  It deletes nothing and lists the old paths it found elsewhere. Ask your
  colleagues to update the plugin before they pull the migrated project. A
  refused migration keeps the 1.0.0 behaviour.

### Resuming and next steps

- A new conversation resumes from the recorded step; pending questions are
  presented again exactly, without duplication. There is no reset command.
- A conversation change or a technical request is never treated as an answer
  or a deferral.
- At the end of framing, the plugin recommends the next useful action, usually
  `functional-design`, which is called directly: the guided workflow does not
  route it yet.

The step-by-step journey, questions, inputs, and outputs are described in the
[user guide](development/documentation/USER_GUIDE.md) (French).

### Verification commands

| Check | Command |
|---|---|
| Installed plugin | `claude plugin list` or `codex plugin list` |
| Current workflow step | `python3 plugins/project-design/skills/project-design/scripts/workflow.py status --project-root <project>` |
| Plugin tests | `python3 -m unittest discover -s development/tests/tools -q` |

### Repository structure

```text
.
├── .agents/plugins/marketplace.json     # Codex marketplace
├── .claude-plugin/marketplace.json      # Claude Code marketplace
├── plugins/
│   └── project-design/                  # Installable bundle
│       ├── .codex-plugin/plugin.json
│       ├── .claude-plugin/plugin.json
│       ├── README.md
│       ├── hooks/hooks.json             # UserPromptSubmit layout check
│       ├── shared/                      # Models, terminology, quality rules
│       └── skills/
│           ├── project-design/          # SKILL.md, references/, scripts/
│           ├── meeting/                 # Meeting secretary
│           ├── project-framing/
│           ├── functional-design/
│           ├── document-project-canvas/
│           ├── chatbot/                 # Read-only project memory questions
│           ├── project-memory/          # Shared project memory, decisions, journal
│           ├── product-backlog/         # EPICs, user stories, estimation
│           ├── document-product-backlog/
│           └── document-functional-design/
├── development/                         # Tests, fixtures, context, docs (not installed)
├── integrations/                        # Platform notes
├── AGENTS.md
├── CLAUDE.md
├── CHANGELOG.md
└── CONTRIBUTING.md
```

The `plugins/project-design/skills/` folder is the single source of the
skills. Both plugins and both marketplaces use it; `development/` is versioned
but never installed. The full architecture is described in the
[architecture overview](development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md).

### Maintainer validation

Before each release, run the tests, validate each modified skill, the Codex
plugin, and the Claude Code plugin and marketplace
(`claude plugin validate plugins/project-design`, `claude plugin validate .`),
follow the [test strategy](development/tests/TESTING.md), and update the
[CHANGELOG](CHANGELOG.md) and the user guide. Increment the version in
`plugins/project-design/.claude-plugin/plugin.json` for each release: Claude
Code does not detect an update when the version is unchanged. Then check a
real installation from the marketplace and test in a new conversation or
session. The full checklist is in [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Français

Marketplace Globalis fournissant le plugin `project-design` pour Codex et
Claude Code.

Le plugin structure la conception de projets applicatifs et logiciels :
cadrage et Project Canvas, conception fonctionnelle vivante, puis restitution
documentaire en Markdown, Microsoft Word ou Google Docs (Excel ou Google Sheets pour le backlog). Son skill `chatbot`
fait du dépôt la mémoire du projet : toute question reçoit une réponse
sourcée. Son skill `project-memory` tient une mémoire partagée par Git entre
chefs de projet (contexte, décisions, journal), à côté de la mémoire native de
Claude Code et de Codex. Son skill `meeting` range les documents des ateliers
et des comités projet. Le plugin sépare la connaissance projet de sa mise en
forme, ne crée rien sans consentement explicite et organise un projet en trois
endroits : vos documents dans `sources/`, les documents générés dans
`documents/<livrable>/` et ses fichiers de travail dans le dossier caché
`.project-design/`.

### Sommaire

- [Installation](#installation-1)
- [Mise à jour et désinstallation](#mise-à-jour-et-désinstallation)
- [Utilisation](#utilisation)
- [Skills disponibles](#skills-disponibles)
- [Ce que le plugin écrit dans un projet](#ce-que-le-plugin-écrit-dans-un-projet)
- [Arborescence, migration et hook Codex](#arborescence-migration-et-hook-codex)
- [Reprise et suite](#reprise-et-suite)
- [Commandes de vérification](#commandes-de-vérification)
- [Structure du dépôt](#structure-du-dépôt)
- [Validation pour les mainteneurs](#validation-pour-les-mainteneurs)

### Installation

Le dépôt GitLab est privé : chaque installation directe depuis GitLab nécessite
un accès valide au groupe `globalis-ms` et une clé SSH enregistrée sur GitLab.

Pour des utilisateurs non techniques dans un workspace ChatGPT/Codex, un
administrateur peut installer ce plugin puis le publier dans le workspace en
sélectionnant les rôles autorisés. Les utilisateurs l'installent ensuite depuis
le répertoire graphique des plugins.

La marketplace et le plugin portent tous deux le nom `project-design` :
l'identifiant d'installation est donc `project-design@project-design`.

**Claude Code**

```bash
claude plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
claude plugin install project-design@project-design
```

La même opération peut être réalisée depuis `/plugin` ou depuis le navigateur
de plugins de Claude Code Desktop. Redémarrer Claude Code avant la première
utilisation.

**Codex**

```bash
codex plugin marketplace add git@gitlab.com:globalis-ms/marketplace/llm_plugin_project_design.git
codex plugin add project-design@project-design
```

Le plugin peut aussi être installé depuis le répertoire des plugins de
l'application. Démarrer une nouvelle conversation avant la première
utilisation.

### Mise à jour et désinstallation

| Action | Claude Code | Codex |
|---|---|---|
| Mettre à jour | `claude plugin marketplace update project-design` puis `claude plugin update project-design@project-design` | `codex plugin marketplace upgrade project-design` puis `codex plugin add project-design@project-design` |
| Vérifier la version installée | `claude plugin list` | `codex plugin list` |
| Désinstaller | `claude plugin uninstall project-design@project-design` | `codex plugin remove project-design@project-design` |
| Retirer la marketplace | `claude plugin marketplace remove project-design` | `codex plugin marketplace remove project-design` |

Rafraîchir la marketplace avant la mise à jour du plugin, sinon l'ancienne
copie reste installée. Redémarrer Claude Code ou démarrer une nouvelle
conversation Codex après une mise à jour.

### Utilisation

#### Lancer un skill

| Assistant | Invocation |
|---|---|
| Claude Code | `/project-design:<skill>`, par exemple `/project-design:project-design` ou `/project-design:project-framing` |
| Codex | Nommer le skill dans la demande, par exemple `Utilise project-design pour /chemin/vers/mon-projet.` |

Les skills se déclenchent aussi sur une demande formulée naturellement, par
exemple « cadre mon projet ». Lancer l'assistant depuis la racine du projet
cible.

#### Parcours complet

Le parcours guidé se lance une seule fois avec `project-design` ; les étapes
suivantes sont de simples réponses dans la même conversation. Les commandes
sont données pour Claude Code ; dans Codex, nommer le skill dans la phrase
(`Utilise project-design pour …`).

**Étape 1 — Démarrage et accord**

- Commande : `/project-design:project-design`
- Exemple de prompt :

  ```text
  /project-design:project-design Guide la spécification de l'application
  située dans /chemin/vers/mon-projet.
  ```

- Le plugin présente les skills et les dossiers qu'il va créer, puis demande :
  « Acceptes-tu que j'utilise le plugin pour ce projet ? »
- Votre réponse : `Oui, j'accepte.` Un refus ne crée rien.
- Le plugin demande ensuite les documents initiaux et les copie dans
  `sources/init` (les originaux restent où ils sont).
- Résultat : `.project-design/` (caché : fichiers de travail, état, index,
  mémoire), `sources/` avec `init/`, `meeting/` et `other/`, et `documents/`
  avec un dossier par livrable. Un `sources/` ou un `documents/` déjà présent
  et non vide n'est utilisé qu'après votre accord. `sources/` vous appartient :
  le plugin crée seulement les dossiers, copie un fichier dont vous avez donné
  le chemin et déplace un document avec votre accord ; il n'ajoute aucune
  règle `.gitignore`.

**Étape 2 — Étape à lancer**

- Question : « Quelle étape lancer ? » `project-framing` est proposé par
  défaut ; c'est la seule étape routée par le parcours guidé.
- Votre réponse : `Commence par le cadrage.`

**Étape 3 — Format de livraison**

- Le Canvas Markdown est toujours produit. Le plugin l'annonce : « Le Markdown
  est toujours produit. Présentation neutre pour l'instant : tu pourras plus
  tard fournir ton propre modèle. »
- Question : « Word, Google Docs, les deux, ou aucun en plus du Markdown ? »
  Elle est posée une fois pour le Canvas et jamais redemandée une fois
  enregistrée ; il n'y a pas de question de modèle, la présentation est
  neutre.
- Exemples de réponse : `Markdown seul.` ou `Aussi un document Word.`

**Étape 4 — Sources et socle technique**

- Le plugin vous invite à déposer ou copier vous-même vos documents dans
  `sources/` (la documentation initiale va dans `sources/init`), à fournir des
  liens ou à décrire le projet dans la conversation. Les nouveaux documents
  trouvés ailleurs dans `sources/` sont proposés au rangement dans le bon
  dossier et à l'indexation. Il lance ensuite `sync-sources`, qui indexe les
  fichiers et en range des copies Markdown sous `.project-design/sources/`, et
  vous en donne le résumé.
- Question posée dans le même message : « Un socle technique est-il imposé ou
  déjà choisi ? Doit-il préparer des évolutions futures, par exemple d'autres
  canaux ou d'autres applications ? »
- Exemple de réponse :

  ```text
  J'ai déposé le brief et le manuel utilisateur de l'ancien outil dans
  sources/init. Le manuel définit le périmètre à reprendre. Aucun socle
  technique n'est imposé, mais l'outil devra s'ouvrir plus tard à une
  application mobile.
  ```

- Retrait optionnel : `Conserve mes sources à leur emplacement d'origine.`
- Si des documents sont déjà dans `sources/` avant le démarrage, le plugin peut
  poser une seule fois la question : « Souhaitez-vous revoir l'organisation de
  vos documents dans `sources/` ? » et propose le rangement dans `init/`,
  `meeting/` et `other/`.

**Étape 5 — Analyse et premier Canvas**

- Aucune saisie n'est nécessaire. Le plugin lit intégralement chaque source
  et rédige `.project-design/project-canvas.md` : en-tête (titre, sous-titre,
  version, documents de référence, versions successives), préambule, liste des
  parties, puis dix sections numérotées ; la liste des modules, les EPIC du
  MVP et du Hors MVP (avec une colonne Source), les risques, les
  décisions et les questions sont en tableaux, et chaque élément cite sa
  source.
- Le message de livraison indique comment chaque source a été lue, signale
  toute source non lue et précise quelles solutions aux risques sont des
  propositions à valider.

**Étape 6 — Lots de questions**

- Le plugin présente toutes les questions de décision nécessaires,
  numérotées, avec options, conséquences et recommandation.
- Exemple de réponse :

  ```text
  1 : la réservation en ligne fait partie du MVP. 2 : un prêt dure 14 jours.
  Je reporte la question 5.
  ```

- Une question sans réponse affiche « À apporter » ; une question répondue
  garde son numéro et sa réponse. Les nouvelles questions apparues pendant un
  lot en attente sont proposées comme candidates pour le lot suivant. Les
  lots se succèdent jusqu'à ce que le Canvas soit prêt.

**Étape 7 — Validation du Canvas**

- Le plugin donne le lien du Canvas, résume les changements et les blocages
  restants, puis demande : « Approuves-tu le Canvas, ou veux-tu une nouvelle
  itération ? »
- Exemples de réponse : `J'approuve le Canvas.` ou
  `Nouvelle itération : précise le périmètre du module notifications.`

**Étape 8 — Document final (seulement si demandé à l'étape 3)**

- Aucune saisie n'est nécessaire : `document-project-canvas` est appelé
  automatiquement, produit les documents de `documents/project-canvas/` dans
  chaque format choisi (un fichier Word, un lien Google Docs natif), puis les
  vérifie. Le document Markdown
  `documents/project-canvas/project-canvas.md` est tenu à jour après chaque
  étape validée, sans question.
- Pour produire ou refaire le document hors du parcours guidé :

  ```text
  /project-design:document-project-canvas Transforme le Canvas validé en
  document Word professionnel avec la structure par défaut.
  ```

**Étape 9 — Étape suivante : conception fonctionnelle**

- Le parcours guidé s'arrête après le cadrage et recommande la prochaine
  action. `functional-design` n'est pas routé par le parcours : l'appeler
  directement.

  ```text
  /project-design:functional-design Construis le Functional Design à partir du
  Canvas validé .project-design/project-canvas.md, sans architecture technique.
  ```

- Première question : « Souhaitez-vous figer le Canvas ? » (recommandé une fois
  le Canvas validé par le client). Un Canvas figé ne change plus sauf demande
  expresse. Puis les échelles du backlog : effort en jours idéaux ou en story
  points, valeur en MoSCoW ou en taille de T-shirt (XS à XL), priorité en entier
  (de 1 à 5 par défaut, ou jusqu'au nombre indiqué ; 1 est la plus haute) ou en taille de T-shirt,
  les formats de la conception fonctionnelle (Word, Google Docs, les deux ou
  aucun en plus du Markdown) et du backlog (Excel, Google Sheets, les deux ou
  aucun), et le mode de rédaction : document complet, ou étape par étape (utilisateurs
  et droits, backlog et 2.1, processus, règles globales, spécifications
  détaillées), avec votre relecture et les remarques du skill à chaque étape.
- Extrants : `.project-design/functional-design.md`, dont la partie 2.1 liste
  chaque module avec toutes ses user stories (`US-<num>`, extraites des
  sources de chaque EPIC du Canvas), et `.project-design/product-backlog.md`,
  une ligne par user story sous son EPIC, en deux parties MVP et Hors MVP,
  avec les colonnes Effort, Valeur et Priorité
  vides, intitulées selon vos échelles, que vous remplissez. Les deux fichiers
  restent synchronisés.
- Restitution : `document-functional-design` tient à jour les spécifications
  fonctionnelles après chaque étape validée dans `documents/functional-design/` :
  le Markdown `functional-design.md`, copie de tout l'artefact sous son
  cartouche, et le Word ou le Google Docs choisi.

**Étape 3 : structurer et estimer le backlog**

  ```text
  /project-design:product-backlog Reprends le backlog amorcé par
  functional-design et structure-le en EPIC et user stories.
  ```

- Premières questions, en un bloc, chacune avec une recommandation :
  colonnes, périmètre (MVP seul ou MVP et Hors MVP), vues de restitution, et
  titre et sous-titre si le fichier n'en a pas. Les échelles du fichier amorcé
  sont reprises.
- Extrant : `.project-design/product-backlog.md`, géré dès lors par
  `product-backlog` : un tableau des EPIC et un tableau des User Stories, MVP
  et Hors MVP dans les mêmes tableaux avec une colonne Périmètre, chaque user
  story rédigée « En tant que …, je peux … dans l'objectif de … » avec ses
  critères d'acceptation et ses sources, et vos valeurs Effort, Valeur et
  Priorité conservées. Le message de livraison donne les totaux de vos
  valeurs numériques. `functional-design` ne met plus à jour que son
  inventaire 2.1.
- Vos valeurs : saisissez Effort, Valeur et Priorité directement dans
  `documents/product-backlog/product-backlog.md` ; `product-backlog` les
  importe sur demande (une valeur effacée dans le document est signalée
  aussi), et `document-product-backlog` ne régénère jamais par dessus des
  valeurs pas encore importées, sauf celles que vous avez refusées à l'import,
  et seulement avec votre accord.
- Restitution : le document Markdown du backlog est tenu à jour
  automatiquement avec l'Excel ou le Google Sheets choisi au début de
  `functional-design` (un Excel est mis à jour sur place quand c'est possible,
  un Google Sheets toujours) ; `/project-design:document-product-backlog`
  produit aussi la vue par EPIC (un onglet du classeur de la famille, tenu à
  jour avec lui) ou la version client (une livraison sur demande, hors de la
  famille), et Word ou Google Docs sur demande : une fois demandés, ils
  rejoignent la famille comme les autres formats.

**Reprendre dans une nouvelle conversation**

```text
/project-design:project-design Reprends le workflow dans /chemin/vers/mon-projet.
```

Le plugin lit l'étape enregistrée et reprend exactement là ; les questions en
attente sont reposées à l'identique, sans doublon.

#### Quelle commande pour quel besoin

| Besoin | Commande (Claude Code) |
|---|---|
| Démarrer ou reprendre le parcours guidé | `/project-design:project-design` |
| Cadrer directement un projet, hors parcours guidé | `/project-design:project-framing` |
| Créer ou faire évoluer la conception fonctionnelle | `/project-design:functional-design` |
| Produire le document du Canvas (Markdown, Word, Google Docs) | `/project-design:document-project-canvas` |
| Ranger les documents d'un atelier ou d'un comité projet | `/project-design:meeting` |
| Poser des questions sur le projet (réponses sourcées, lecture seule) | `/project-design:chatbot` |
| Initialiser, journaliser, consolider ou récupérer la mémoire de projet partagée ; prendre en main un projet | `/project-design:project-memory` |
| Structurer, estimer ou resynchroniser le backlog | `/project-design:product-backlog` |
| Produire les vues du backlog (Markdown, Google Sheets, Excel, Word, Google Docs) | `/project-design:document-product-backlog` |
| Produire les spécifications fonctionnelles (Markdown) | `/project-design:document-functional-design` |

#### Demandes types

Les commandes ci-dessous sont données pour Claude Code. Dans Codex, retirer le
préfixe `/project-design:<skill>` et nommer le skill dans la phrase.

| Objectif | Commande |
|---|---|
| Démarrer le parcours guidé | `/project-design:project-design Guide la spécification de l'application située dans /chemin/vers/mon-projet. Demande mon accord avant de créer .project-design/.` |
| Reprendre après un changement de conversation | `/project-design:project-design Reprends le workflow dans /chemin/vers/mon-projet à partir de la prochaine action enregistrée.` |
| Cadrer directement à partir de sources | `/project-design:project-framing Construis un Project Canvas en français à partir de docs/brief.md et docs/notes-atelier.md pour /chemin/vers/mon-projet.` |
| Créer la conception fonctionnelle | `/project-design:functional-design Construis le Functional Design à partir du Canvas validé .project-design/project-canvas.md, avec des identifiants stables et le Product Backlog synchronisé, sans architecture technique.` |
| Produire le document Word du Canvas | `/project-design:document-project-canvas Transforme le Canvas validé en document Word professionnel avec la structure par défaut et vérifie-le avant livraison.` |
| Reprendre le backlog | `/project-design:product-backlog Reprends .project-design/product-backlog.md, un tableau des EPIC et un tableau des User Stories, MVP et Hors MVP, et donne les totaux de mes valeurs d'effort.` |
| Produire le backlog en Excel | `/project-design:document-product-backlog Produis la vue détaillée, la vue par EPIC et la version client en Excel et vérifie le fichier avant livraison.` |
| Ranger une réunion | `/project-design:meeting Range les documents de l'atelier du 15/12/2026 ; le compte rendu est joint.` |
| Interroger la mémoire du projet | `/project-design:chatbot` puis poser ses questions l'une après l'autre ; dire « terminé » pour sortir de la session |
| Initialiser la mémoire de projet | `/project-design:project-memory Initialise la mémoire de projet dans /chemin/vers/mon-projet et montre-moi les blocs de CLAUDE.md et AGENTS.md avant d'écrire.` |
| Clore la session | `/project-design:project-memory Clôture la session : propose les entrées de journal et les décisions, je les valide.` |
| Arriver sur un projet | `/project-design:project-memory Fais-moi la prise en main : état du projet, dernières décisions, derniers journaux, version du plugin et état Git.` |

Plus la demande contient d'informations (sources, langue, format, décisions
déjà prises), moins le plugin pose de questions.

### Skills disponibles

| Skill | Statut | Rôle | Livrable |
|---|---|---|---|
| `project-design` | Implémenté | Entrée guidée : consentement, initialisation, documents initiaux, choix d'étape, reprise entre conversations, migration d'un projet 1.0.0, réorganisation de `sources/` | `.project-design/project-design-state.json` (état de contrôle uniquement) |
| `project-framing` | Implémenté | Étape 1 : cadrage et Project Canvas en dix sections | `.project-design/project-canvas.md` |
| `functional-design` | Implémenté | Étape 2 : conception fonctionnelle vivante et Product Backlog synchronisé à partir d'un Canvas validé | `.project-design/functional-design.md`, `.project-design/product-backlog.md` |
| `meeting` | Implémenté | Skill de support, secrétaire de réunion : range les documents d'un atelier ou d'un comité projet dans `sources/meeting/aaaammjj_<type>` et propose leur indexation, puis la mise à jour de la mémoire du projet tirée des documents classés (décisions explicites, statuts, lignes de mémoire), écrite seulement après votre validation ; ne résume jamais la réunion | `sources/meeting/aaaammjj_workshop` ou `aaaammjj_committee` |
| `document-project-canvas` | Implémenté | Restitution documentaire du Canvas validé, tous les documents tenus à jour ensemble | `documents/project-canvas/` (Markdown, `.docx` ou lien Google Docs) |
| `chatbot` | Implémenté | Session de questions en lecture seule sur la mémoire du projet (`sources/`, `documents/` et `.project-design/`) : réponse, sources, question complémentaire si besoin ; signale un écart d'arborescence | Aucun (réponses dans la conversation) |
| `project-memory` | Implémenté | Mémoire de projet partagée, versionnée avec le projet, complémentaire de la mémoire native de Claude Code et Codex : contexte, registre des décisions, journal par auteur ; initialisation, clôture de session, consolidation, prise en main, récupération | `.project-design/memory/`, `.project-design/plugin.lock`, blocs délimités dans `CLAUDE.md` et `AGENTS.md` |
| `product-backlog` | Implémenté | Étape 3 : reprise du backlog, EPIC, rédaction des user stories et totaux de vos valeurs | `.project-design/product-backlog.md` |
| `document-functional-design` | Implémenté | Spécifications fonctionnelles en Markdown, Word ou Google Docs, toute la conception fonctionnelle sous son cartouche | `documents/functional-design/functional-design.md`, `.docx` ou lien Google Docs |
| `document-product-backlog` | Implémenté | Vues du backlog en Markdown, Google Sheets, Excel, Word ou Google Docs | `documents/product-backlog/product-backlog.md`, `.xlsx`, `.docx` ou lien Google |

Chaque skill spécialisé reste appelable directement. La conception technique
reste hors du plugin : le Canvas en cadre seulement les contraintes dans sa
section 6 (stack cible, contraintes techniques, infrastructure cible, reprise
de données).

### Ce que le plugin écrit dans un projet

Uniquement après consentement, et seulement ce qui a été demandé :

| Fichier | Rôle |
|---|---|
| `.project-design/project-design-state.json` | État de contrôle du parcours guidé : phase, choix, compteurs, historique ; jamais de contenu métier |
| `.project-design/project-canvas.md` | Project Canvas : position courante validée du projet |
| `.project-design/project-canvas-audit.md` | Audit de traçabilité, uniquement sur demande explicite |
| `.project-design/functional-design.md` | Conception fonctionnelle vivante, quand le skill est appelé |
| `.project-design/product-backlog.md` | Backlog amorcé à partir du Canvas par `functional-design`, puis géré par `product-backlog` (tableau des EPIC et tableau des User Stories) ; Effort, Valeur et Priorité remplis par l'utilisateur |
| `documents/<livrable>/` | Documents générés, un dossier par livrable : `documents/project-canvas/`, `documents/functional-design/`, `documents/product-backlog/` ; Markdown toujours, plus les formats choisis pour chaque livrable, tenus à jour ensemble ; écrits par les skills `document-*` seulement |
| `.project-design/documents.json` | Empreintes des documents générés, pour détecter une modification à la main ; jamais modifié à la main |
| `.project-design/snapshots/<livrable>/` | Instantané du contenu généré pour chaque document du livrable, pour montrer une modification à la main élément par élément ; jamais modifié à la main |
| `sources/` (`init/`, `meeting/`, `other/`) | Vos documents sources ; le plugin crée seulement les dossiers, copie un fichier dont vous avez donné le chemin et déplace un document avec votre accord ; les originaux font foi |
| `.project-design/sources/` (`index.json`, `index.md`, `md/`) | Index des sources et copies Markdown écrits par `sync-sources` ; lus en premier par les skills, jamais modifiés à la main ; la conversion des PDF requiert `pypdf` |
| `.project-design/memory/` (`memoire.md`, `decisions.md`, `journal/`) | Mémoire de projet partagée : le journal est écrit automatiquement à chaque étape validée, les décisions et faits à retenir sont enregistrés avec l'accord de l'étape après « À noter », et `project-memory` sert aux modes manuels ; un fichier de journal par jour et par auteur |
| `.project-design/plugin.lock` | Version minimale du plugin exigée par le projet ; un poste plus ancien reçoit une alerte |
| Bloc délimité dans `CLAUDE.md` et `AGENTS.md` | Charge la mémoire de projet au démarrage (import pour Claude Code, consigne de lecture pour Codex) ; le reste des fichiers n'est jamais réécrit |

La mémoire de projet s'ajoute à la mémoire native de Claude Code et de Codex,
qui continue de fonctionner comme d'habitude, y compris pendant un skill ; le
plugin ne la lit, ne l'écrit, ne la liste ni ne la déplace jamais. Les faits
partagés du projet vont dans la mémoire de projet ; les préférences
personnelles restent dans la mémoire native. Le plugin ne commite ni ne pousse
jamais.

### Accueil, mémoire automatique et étape suivante

Sur un dossier sans `.project-design/`, le premier skill appelé
(`project-design`, `project-framing`, `functional-design`, `product-backlog` ou
`meeting`) montre le même accueil : ce que fait le plugin, ce qu'un « Oui » crée
(`sources/` avec `init/`, `meeting/` et `other/` ; `documents/` ; le dossier
caché `.project-design/` avec la mémoire du projet ; un bloc délimité dans
`CLAUDE.md` et `AGENTS.md`), la garantie « Rien n'est jamais supprimé ni écrasé
sans ton accord », puis « Initier le projet ? » avec Oui et Non. Un « Oui »
explicite est exigé : le silence ou une réponse ambiguë ne vaut pas accord, et
« Non » ne crée rien. Un seul « Oui » crée l'arborescence, la mémoire et les
blocs ; un `sources/` ou un `documents/` déjà présent et non vide garde sa
question dédiée, posée juste après le « Oui » et avant toute création. Les
skills sont ensuite présentés dans cet ordre : `project-framing`,
`functional-design`, `product-backlog`, à côté `meeting`, `chatbot` et
`project-memory` ; les skills `document-*` sont lancés par le plugin et ne sont
pas présentés. Les messages sont dans votre langue (anglais par défaut, « tu »
en français).

À chaque étape validée, le skill écrit une entrée de journal sans poser de
question ; les décisions et les faits de l'étape sont listés sous « À noter »
avant l'accord de l'étape et enregistrés avec cet accord, puis le skill dit
« Noté dans le journal » avec les `DEC-nnn` créés. Une décision que vous n'avez
pas vue sous « À noter » n'est pas écrite. `chatbot` et les skills `document-*`
n'écrivent jamais la mémoire ; `project-memory` garde ses modes manuels
(clôture de session, consolidation, prise en main, récupération). Sur un projet
existant sans mémoire, ou dont le bloc vient d'une version précédente, le plugin
fait au plus une proposition par conversation et n'écrit rien dans `CLAUDE.md`
ou `AGENTS.md` sans accord ; un bloc modifié à la main est signalé et jamais
écrasé.

À la fin d'une étape validée ou d'une livraison (jamais à chaque message), le
skill termine par une ligne « Prochaine étape conseillée » et au plus deux
autres options ; « où en est-on ? » donne le même état à tout moment. Les deux
viennent du script en lecture seule `project_status.py`.

### Arborescence, migration et hook Codex

```text
<projet>/
├── sources/              # vos documents d'entrée
│   ├── init/             # documentation initiale
│   ├── meeting/          # un dossier par réunion : aaaammjj_workshop, aaaammjj_committee
│   └── other/            # autres documents, par exemple retours du client
├── documents/            # documents générés
│   ├── project-canvas/
│   ├── functional-design/
│   └── product-backlog/
└── .project-design/      # fichiers de travail, état, index des sources, mémoire, empreintes
```

Les noms de dossiers restent en anglais quelle que soit la langue du projet.

- **Documents tenus à jour.** Après chaque étape validée, le skill métier passe
  la main à son skill `document-*`, qui met à jour tous les documents du
  livrable (le Markdown, toujours, et le Word, l'Excel, le Google Docs ou le
  Google Sheets choisis au début de l'étape) sans poser de question. Le
  Markdown est toujours produit ; la présentation est neutre et votre propre
  modèle viendra dans une version ultérieure. Il y a un seul document par
  format et aucune copie figée à une nouvelle version : les fichiers Word et
  Excel sont renommés, et vous exportez un PDF pour figer un état.
- **Modifications à la main.** Un document modifié à la main (Markdown, Word,
  Excel ou document Google) est détecté grâce aux empreintes de
  `.project-design/documents.json` et aux instantanés de
  `.project-design/snapshots/<livrable>/`, vous est montré élément par élément
  (`Élément | Dans <document> | Dans le fichier de travail`), puis reporté dans
  le fichier de travail par le skill métier propriétaire seulement avec votre
  accord ; il n'est jamais écrasé. Si vous refusez une différence, ce document
  garde votre modification et n'est pas régénéré tant que vous n'avez pas
  décidé. Avant de régénérer un Word modifié, le plugin demande : « ta mise en
  forme sera perdue, on continue ? ». Un Word ou un Excel produit avant la
  2.1.0 n'est adopté qu'avec votre accord.
- **Nouveaux documents dans `sources/`.** Le plugin propose de les ranger dans
  le bon dossier et de les indexer ; une indexation refusée est reproposée, en
  une ligne, à la conversation suivante.
- **Une vérification à chaque message.** Un hook `UserPromptSubmit`
  (`hooks/hooks.json` à la racine du bundle, script `layout_check.py`) vérifie
  l'arborescence à chaque message, en lecture seule et en moins d'une seconde,
  et ne dit rien quand tout est en ordre. Claude Code le charge de lui-même.
  **Dans Codex, faites confiance au hook avec `/hooks`** ; après chaque mise à
  jour du plugin, ouvrez `/hooks` et faites de nouveau confiance au hook si
  Codex le demande. D'ici là, chaque skill lance la même vérification à son
  démarrage.
- **Migration d'un projet 1.0.0.** Un projet fait avec le plugin 1.0.0 garde
  les dossiers 1.0.0 (`_project-design/`, `_sources/`, documents dans
  `_project-design/documents/`) et le comportement 1.0.0 jusqu'à ce que vous
  acceptiez la migration, proposée une fois par conversation par le hook ou
  par un skill et exécutée par `project-design` (`layout_migration.py
  migrate-layout --check`, puis `--confirmed`). Elle renomme les deux dossiers,
  range les documents dans `documents/<livrable>/`, réécrit les chemins des
  fichiers de travail, de l'état, de `memory/memoire.md` et des blocs gérés de
  `CLAUDE.md` et `AGENTS.md`, remplace la règle `.gitignore` 1.0.0 `/_sources/` par
  `/sources/` et relève `minimum_plugin_version` à `2.0.0` dans
  `.project-design/plugin.lock`. Elle ne supprime rien et liste les anciens
  chemins trouvés ailleurs. Demandez à vos collègues de mettre le plugin à
  jour avant de récupérer le projet migré. Une migration refusée conserve le
  comportement 1.0.0.

### Reprise et suite

- Une nouvelle conversation reprend à l'étape enregistrée ; les questions en
  attente sont reposées à l'identique, sans doublon. Il n'existe pas de
  commande de réinitialisation.
- Un changement de conversation ou une demande technique n'est jamais
  considéré comme une réponse ou un report.
- À la fin du cadrage, le plugin recommande la prochaine action utile,
  généralement `functional-design`, qui s'appelle directement : le parcours
  guidé ne la route pas encore.

Le parcours pas à pas, les questions posées, les intrants et les extrants sont
décrits dans le [guide utilisateur](development/documentation/USER_GUIDE.md).

### Commandes de vérification

| Vérifier | Commande |
|---|---|
| Plugin installé | `claude plugin list` ou `codex plugin list` |
| Étape courante du parcours | `python3 plugins/project-design/skills/project-design/scripts/workflow.py status --project-root <projet>` |
| Tests du plugin | `python3 -m unittest discover -s development/tests/tools -q` |

### Structure du dépôt

L'arborescence est identique à celle de la [section anglaise](#repository-structure).
Le dossier `plugins/project-design/skills/` est l'unique source des skills.
Les deux plugins et les deux marketplaces utilisent cette même source ;
`development/` reste versionné mais n'est jamais installé. L'architecture
complète est décrite dans la
[vue d'ensemble de l'architecture](development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md).

### Validation pour les mainteneurs

Avant chaque publication, lancer les tests, valider chaque skill modifié, le
plugin Codex, puis le plugin et la marketplace Claude Code
(`claude plugin validate plugins/project-design`, `claude plugin validate .`),
suivre la [stratégie de test](development/tests/TESTING.md) et mettre à jour le
[CHANGELOG](CHANGELOG.md) et le guide utilisateur. Incrémenter la version de
`plugins/project-design/.claude-plugin/plugin.json` à chaque publication :
Claude Code ne détecte pas une mise à jour si la version reste identique.
Vérifier ensuite une installation réelle depuis la marketplace et tester dans
une nouvelle conversation ou session. La liste complète est dans
[CONTRIBUTING.md](CONTRIBUTING.md).
