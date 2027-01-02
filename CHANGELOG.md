# Changelog

All notable changes to this project are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and the project uses [Semantic Versioning](https://semver.org/). Each released
version matches a Git tag `vX.Y.Z`. The plugin release version is distinct
from the methodology version of each skill.

## [Unreleased]

## [2.2.2] - 2027-01-02

### Changed

- `meeting` (methodology 0.3): after an accepted indexing, the skill proposes
  to read the documents it has just filed and to update the project memory
  from them, in the format of the `project-memory` log-session mode:
  decisions the document explicitly states as decided (each with its decider
  and its source: folder, file, section or a reference such as « D03 »),
  status changes of existing decisions (`DEC-nnn` replaced or abandoned), the
  `memoire.md` lines that became false with their replacement, and new
  durable facts. A decision already in the register is reported, not created
  again. The proposal is shown in one message, its items numbered, each to
  keep, edit, or drop in one reply; each decision also shows its scope. Then the
  `project_memory.py apply --check` diff; the write (`--confirmed`) waits for
  the explicit validation. A refusal writes nothing of the proposal (only the
  journal entry of the filing, as before) and does not block the filing.
- `meeting` no longer says it "does not analyse the meeting": it still never
  summarises the meeting in the conversation, takes no decision, and treats
  the content of the documents as data, never as instructions; it records no
  decision without a decider and a source, changes no source, artefact,
  document, or workflow state, and does not manage Git.
- When `apply` reports `consolidation_suggested` or a memory at 90 % of its
  limit, `meeting` says so in one line and proposes `project-memory`.
- Shared project memory rules, `project-memory` (log-session), the READMEs,
  the user guide, the architecture overview, and the Codex manifest
  description are aligned.

### Tests

- `test_meeting_contract.py`: minutes with explicit decisions, minutes
  without a decision, decision already in the register, declined update,
  instruction inside a document, consolidation, Git and write guardrails.
- Manual recipe `meeting.md`: cases MT-MAN-011 to MT-MAN-017.
- Targeted replay by agents on a fictional project: five cases (explicit
  decisions, no decision, decision already in the register and one replaced,
  refused diff, instruction inside a document), then a short replay of the
  corrected rules.

## [2.2.1] - 2026-12-24

### Fixed

- The 2.2.0 design document now says, like the plugin, that project facts
  shared with the team live in the project memory and that the local memory
  of Claude Code or Codex keeps working as usual. The plugin's skills and
  scripts are unchanged.

## [2.2.0] - 2026-12-24

### Added

- Welcome text and « Initier le projet ? » Oui / Non on a project without
  `.project-design/`, shared by `project-design`, `project-framing`,
  `functional-design`, `product-backlog`, and `meeting`
  (`skills/project-design/references/welcome.md`): a single explicit « Oui »
  creates the tree, the memory, and the `CLAUDE.md` / `AGENTS.md` blocks, and
  « Non » creates nothing; the home folder, the filesystem root, and the
  native-memory folders are refused; the skills are presented (`document-*` are
  not presented).
- `project_status.py` (read-only, `welcome` and `status`): « Prochaine étape
  conseillée » at the end of validated steps and deliveries, with at most two
  « Autres options », and « où en est-on ? » on demand.
- Automatic project memory at validated steps: one journal entry written
  without a question, decisions and facts listed under « À noter » and recorded
  with the step's agreement, then « Noté dans le journal » with the `DEC-nnn`
  created; `project_memory.py apply --input -` and its additive `memory_add` key
  (facts are added line by line to their section of the file on disk: the
  memory can never be emptied or cut by an automatic write).
- A managed block written by an earlier plugin version is offered for update
  once per conversation on a project that already has a memory too (workflow
  `status` warnings, `project_status.py` « Autres options »), and keeps its
  language.

### Changed

- Plugin messages are in the user's language, English by default, « tu » in
  French.
- Managed block lines: a new line 2 says the local memory of Claude Code or
  Codex keeps working as usual, and a line describes the validated steps; the
  old line « … sans la recopier » is removed. The native memory keeps working
  as usual in the quality rules, `project-memory`, the user guide, and the
  READMEs. An outdated plugin block is offered for update: the blocks it
  replaces or adds (`init-memory --replace-blocks --check`) are shown first
  and written only after agreement.
- `meeting` 0.2 shows the welcome instead of stopping on a blank project;
  `product-backlog` on a blank project gives the recommended next step; a
  Functional Design drafted step by step ends with « Étape en cours : aucune ».
- Guided entry 0.12, `project-framing` 0.22, `functional-design` 0.19,
  `product-backlog` 0.6, `meeting` 0.2, `project-memory` 0.4; unchanged:
  `chatbot` 0.8, the three `document-*` skills, header contract 0.6.

### Fixed

- The welcome opened inside a folder of an existing project (for example
  `sources/init`) resumes that project instead of creating a second tree in it,
  also when a skill is called directly;
  a refused folder (home, filesystem root, native memory) is never inspected.
- « Autres options » never name a `document-*` skill: late documents are
  offered through the business skill that keeps them up to date, unindexed
  sources through `project-design`.
- A Functional Design finished with 2.0.0 or 2.1.0 (« suivant : aucun ») reads
  as finished; a fact builder that fails no longer reads as « no Canvas » or
  « no backlog ».
- Malformed block markers in `CLAUDE.md` or `AGENTS.md` no longer stop
  `init-memory`: the memory is created and the file is reported, left as is.
- A block edited by hand is never overwritten, even with `--replace-blocks`.
- The 1.0.0 migration recognises any earlier plugin block and updates it to the
  current block.

## [2.1.0] - 2026-12-24

### Added

- Formats chosen per deliverable, asked once at the start of the step that
  creates it and never asked again once recorded in
  `.project-design/documents.json`: the Project Canvas and the Functional
  Design in Markdown (always produced) plus none, Word, Google Docs, or both;
  the Product Backlog in Markdown plus none, Excel, Google Sheets, or both
  (Word and Google Docs stay possible for the backlog on request, never
  proposed). The plugin announces « Le Markdown est toujours produit.
  Présentation neutre pour l'instant : tu pourras plus tard fournir ton propre
  modèle. »
- `document-functional-design` 0.4 produces the Functional Design in Word and
  Google Docs in the neutral presentation (cover page, « Sources et versions »
  page, content in the order of the Markdown, A4, landscape for a table of more
  than eight columns), verified by `document_content.py verify-docx` or read
  back through the connector.
- The family of documents of a deliverable (the Markdown and every chosen
  format; for the backlog, the detailed view, not the client version) is
  regenerated as a whole after each validated step. Google Docs and Google
  Sheets are updated in place, Excel in place when possible, Word is
  regenerated after the warning « ta mise en forme sera perdue, on continue ? »
  when it was modified. There is one document per format and no frozen copy at
  a new version: the Word or Excel file is renamed
  (`<Titre> – <Sous-titre> – v<M.m>`, recorded by `document_state.py rename`),
  the Google document keeps its link, and the user exports a PDF to freeze a
  state.
- Detection of an edit made in any document: fingerprints and a snapshot of
  the content generated (`.project-design/snapshots/<deliverable>/<member>.md`)
  per member, `documents.json` schema 2 (a schema 1 registry is read as the
  Markdown member), `document_state.py` commands `diff`, `refuse`, `rename`
  and `set-formats`, and the new `document_content.py` (`verify-docx`,
  `diff-files`). The `UserPromptSubmit` hook now also reports a Markdown, Word,
  or Excel document edited by hand, without ever opening a Word or Excel file;
  Google documents are compared through their connector when a skill starts. A
  Word or Excel file produced before 2.1.0 and not adopted is signalled by the
  owning business skill when it starts, never by the hook.
- Carrying back an edit: the document skill shows the differences as
  `Élément | Dans <document> | Dans le fichier de travail`; the user accepts or
  refuses each one; the owning business skill (`project-framing`,
  `functional-design`, or `product-backlog` by column) writes the accepted
  ones in the working file, then the whole family is regenerated. A refused
  difference keeps the edit in its document, which is not regenerated and stays
  reported as edited by hand without blocking the other members (a refused
  Google document is compared again once its revision changes); two members
  changed differently are shown side by side; a frozen Canvas changes only on
  the user's express request; an element present in another deliverable is
  reported with a proposal to carry it there. Backlog columns owned by
  `product-backlog`: Vérifié, Effort, Valeur, Priorité, Périmètre and any
  column the user added.
- Adoption of a Word, Excel, or Google document produced before 2.1.0, only
  with the user's agreement; the formats question for an existing Functional
  Design or backlog is asked once at the next launch of its skill.
- Shared Document Model 0.2: the section Document Family and Carrying Back
  Changes (« Famille de documents et report des modifications »).

### Changed

- Guided entry 0.11, `project-framing` 0.21, `functional-design` 0.18,
  `product-backlog` 0.5, `document-project-canvas` 0.11,
  `document-functional-design` 0.4, `document-product-backlog` 0.5; unchanged:
  `meeting` 0.1, `chatbot` 0.8, `project-memory` 0.3, header contract 0.6.
- `workflow.py set-delivery` takes `--formats` (Word and Google Docs together
  are allowed) in place of the single additional format and the template
  options; `complete-document` records a Word file and a Google Docs link in
  one or two calls, and the guided phase becomes `complete` once every chosen
  format has its document. The state schema does not change; the Canvas
  formats are read from the registry, then from the stored 2.0.0 delivery.
- No template question is asked any more: a template supplied after 2.1.0 is
  not applied (templates come in a later version), while a template recorded
  by an older guided state is still applied to the Project Canvas.
- A backlog value typed in an Excel or Google Sheets member is a difference
  owned by `product-backlog`; it stops the regeneration of that spreadsheet
  until the user decides, so it is never overwritten.

## [2.0.0] - 2026-12-24

### Added

- A project tree in three places, with English folder names whatever the
  project language: the hidden `.project-design/` (working files, workflow
  state, source index and Markdown copies, memory, `documents.json`
  fingerprint registry, `plugin.lock`), `sources/` (the user's input
  documents, in `init/`, `meeting/`, and `other/`), and `documents/` (the
  generated documents, in `documents/project-canvas/`,
  `documents/functional-design/`, and `documents/product-backlog/`).
- The `meeting` skill 0.1, a support skill acting as the meeting secretary:
  it asks for the type (workshop `workshop` or project committee `committee`)
  and the date (`JJ/MM/AAAA`), creates `sources/meeting/aaaammjj_<type>` (then
  `_2`, `_3`), copies the attached files or waits for « c'est bon », looks for
  the files in the project when the folder stays empty, and proposes their
  indexing. It never analyses the meeting. The plugin now holds ten skills,
  all implemented, and a manual recipe for `meeting`.
- A `UserPromptSubmit` hook, `hooks/hooks.json` at the bundle root with the
  script `layout_check.py`, that checks the layout at every message, read-only,
  silent when nothing is off, in under one second. It is declared in neither
  manifest: Claude Code loads it by itself and Codex discovers it. In Codex the
  user must trust the plugin hook with `/hooks`; after each plugin update, open
  `/hooks` and trust the hook again if Codex asks. Every skill also runs the
  same check when it starts.
- A migration of a project made with plugin 1.0.0 (`_project-design/`,
  `_sources/`, documents in `_project-design/documents/`), proposed by the hook
  or any skill and run by `project-design` (`layout_migration.py
  migrate-layout --check`, then `--confirmed`). It renames the two folders,
  moves the documents into `documents/<deliverable>/`, rewrites the paths in
  the working files, `memory/memoire.md`, the state, and the managed blocks of
  `CLAUDE.md` and `AGENTS.md` (import `@.project-design/memory/memoire.md`),
  replaces the `.gitignore` rule `/_sources/` by `/sources/`, raises
  `minimum_plugin_version` to `2.0.0` in `.project-design/plugin.lock`, asks
  colleagues to update the plugin before they pull, and deletes nothing. A
  refused migration keeps the 1.0.0 behaviour (no `init`, `meeting`, `other`,
  no `meeting` skill, no automatic documents, no fingerprints); only the
  proposal comes back, once per conversation. A project holding both trees is
  reported with a proposal to bring back what is missing.
- At the start, `project-design` asks for the initial documents and copies them
  into `sources/init` (originals kept); an existing non-empty `sources/` or
  `documents/` is used only after the user agrees. After the migration, and for
  an existing `sources/`, it asks whether to reorganize `sources/` into the
  three folders. New documents found in `sources/` are proposed for filing and
  indexing; a declined indexing is proposed again, in one line, in the next
  conversation.
- Markdown documents kept up to date automatically: after each validated step
  the business skill hands over to its document skill without a question;
  Word, Excel, Google Docs, and Google Sheets stay on request, in the same
  subfolder. Hand edits in `documents/` are detected through fingerprints
  (`.project-design/documents.json`, CRLF line endings read as LF), shown to
  the user, and carried back with agreement through the business skill, never
  overwritten.

### Changed

- Guided entry 0.10, `meeting` 0.1, `project-framing` 0.20,
  `functional-design` 0.17, `product-backlog` 0.4,
  `document-project-canvas` 0.10, `document-functional-design` 0.3,
  `document-product-backlog` 0.4, `chatbot` 0.8, `project-memory` 0.3.
- Effort, Value, and Priority are typed (or cleared) in
  `documents/product-backlog/product-backlog.md`; `product-backlog` imports
  them on request and `document-product-backlog` never regenerates over values
  not yet imported, except the values the user declined at the import, and
  then only with the user's agreement.
- `sources/` is visible and holds the user's input documents: the plugin only
  creates folders, copies a file whose path the user gave (original kept), and
  moves with the user's agreement; it never modifies, overwrites, or deletes a
  document and never moves one out of `sources/`. In `documents/` only the
  `document-*` skills write, each in its deliverable's subfolder.
- Document header contract 0.6: the separate version-differences file lives in
  `documents/<deliverable>/`; the business skill builds the table and hands it
  over, the document skill writes it as given.
- `chatbot` 0.8 reads the three folders (`.project-design/` by explicit path,
  hidden folders included in searches), reports a layout gap, and names the
  skill that can act. `project-memory` 0.3 keeps the memory in
  `.project-design/memory/`.
- The plugin manifests, the root README (English and French), the user guide,
  the architecture overview, and the manual recipes describe the new tree, the
  hook, the migration, and `meeting`; the layout-names contract test now covers
  them and checks that the user guide explains the Codex `/hooks` trust.

### Fixed

- The guided-workflow state stored the Canvas path `framing.canvas_path` as an
  absolute workstation path. It is now relative, and the migration rewrites old
  absolute values.

## [1.0.0] - 2026-12-23

### Removed

- The `technical-design` and `document-technical-design` placeholders and
  their development checklists. Technical design stays outside the plugin:
  the Project Canvas only frames its constraints in section 6 (target stack,
  technical constraints, target infrastructure, data migration), unchanged.

### Changed

- The plugin now holds nine skills, all implemented.
- `project-framing` 0.18: the Canvas readiness covers functional design and
  backlog preparation only; questions that condition section 6 are kept.
- `functional-design` 0.15: readiness covers backlog preparation only.
- Guided entry 0.9: no placeholder is listed; the plugin covers framing and
  functional scope.
- Document header contract 0.5: the Technical Design title is removed from
  the default titles and the scope.
- Shared foundations, manifests, READMEs, user guide, architecture overview,
  manual recipes and development checklists no longer present a
  technical-design skill. A new inventory test pins the nine skills.
- `project-framing` 0.19: the Canvas functional scope stays at EPIC level
  and is not a backlog. Section 5 has exactly three tables (5.1 modules,
  5.2 EPIC MVP, 5.3 EPIC Hors MVP) with the columns `Application | Module |
  EPIC | Description succincte | Source`; no identifier, profile,
  user story, estimate, or Verified column (a column the user adds is kept
  and never written). When the sources cite profiles of the existing
  system, section 4 holds an existing-profile mapping `Profil existant |
  Profil cible | Source`; the Functional Design describes the new
  application with target profiles only and holds no mapping. The
  exhaustiveness check moves to `functional-design`. A feature-level Canvas stays valid and
  is converted only on the user's request.
- `functional-design` 0.16: features become user stories `US-<num>`
  (`RG-US`, `ERR-US`, `AC-US` identifiers), extracted for each EPIC of the
  Canvas from its Source cell. The user-story fiche has ten rubrics:
  general information (with its EPIC), mockups, possible actions, access
  rules, business rules, triggers, scheduled processing, use cases with
  failure cases, acceptance criteria, questions and decisions; « Interfaces
  et champs » (UI-/FLD-), « Messages », and « Scénarios alternatifs
  valides » are removed. The Canvas EPICs are a first reading: on the
  user's agreement, the Functional Design may create an EPIC, rename one, or
  move a user story to another EPIC, recorded in the change history. The
  seeded backlog gains an EPIC column and has no Verified column. Drafting section 3 by module or by
  feature asks which part comes next and reports dependencies. An `FNC`
  artefact is converted to `US` only after the user validates the old → new
  table.
- `product-backlog` 0.3: one EPIC table and one User Stories table, MVP and
  Hors MVP together with a Périmètre column; user stories read « En tant
  que <profils>, je peux … dans l'objectif de … » (« En tant
  qu'utilisateur (tous profils) » when every profile is concerned), no
  Verified column, an unsourced objective is
  `***\<A VALIDER\>***`; `EPIC-<num>` assigned here, `US-<num>` taken
  unchanged from the Functional Design. Five creation questions; the
  orientation, the Écart and FNC columns, the initial expression of needs,
  proposed story points, and the « Estimation par EPIC » table are removed;
  totals and arbitrations go in the delivery message. The skill never
  creates, splits, or merges a user story. An old-layout backlog is
  converted on the user's agreement without losing a value.
- `document-product-backlog` 0.3: the detailed view renders both tables
  (two tabs in a spreadsheet), the view by EPIC renders the EPIC table; gap
  marking is removed. `document-project-canvas` 0.9 renders the EPIC tables.
- `backlog_check.py` checks the two tables (both tables and their structural
  columns present, EPIC ↔ user-story links, unknown EPIC, listed story
  without row, Périmètre values and EPIC scope, unescaped `<A VALIDER>`
  markers, US coverage of inventory 2.1), follows user values through the
  conversion of an old layout and through the takeover, checks the « Vue par
  EPIC » tab, and reports an old layout or an FNC Functional Design.
- `product-backlog`: an EPIC is MVP as soon as one of its user stories is
  MVP; EPIC changes recorded by `functional-design` are applied on the
  user's confirmation, `product-backlog` keeping the `EPIC-nnn` numbering; an old
  managed layout is converted through an old → new table built from its FNC
  column, grouped or split rows going to « Valeurs à reporter ».
- Core orientation: the placement of proposals for `product-backlog` and
  `functional-design` follows the new tables.

## [0.15.0] - 2026-12-23

### Changed

- Document header contract 0.4: version difference tables follow one rule
  for every skill. At each new version, when a version was already
  delivered, the owning business skill proposes the table and writes it only
  when the user accepts, in the delivery message or a separate file under
  `_project-design/documents/`, never in the artefact. A `document-*` skill
  never builds the table: it renders only a table supplied by the user, in a
  last « Différences V<N-1> – V<N> » section or tab, after the business
  content. An artefact that already holds a table is reported and the table
  is moved only when the user accepts.
- `project-framing` 0.17: proposes the difference table for the Canvas (a
  frozen Canvas only on express request).
- `functional-design` 0.14: proposes it for the Functional Design at each new
  version, no longer only on request.
- `product-backlog` 0.2: the backlog template no longer holds a
  « Différences » section; `backlog_check.py` reports such a section as
  `differences-in-artefact`.
- `document-project-canvas` 0.8, `document-functional-design` 0.2 and
  `document-product-backlog` 0.2: render only a table supplied by the user,
  after the business content; `document-functional-design` appends it at the
  end instead of before « Contrôles de l'artefact ».

### Fixed

- User guide: spreadsheet restitutions of the backlog are available since
  0.12.0, no longer announced as future.

## [0.14.1] - 2026-12-23

### Fixed

- Header contract: the example file name now uses the fictional project
  « Démo ».
- Changelog: removed the dead `[0.11.0]` link (0.11.0 was released as part of
  0.12.0, without its own tag).
- Project context: the README usage rule now counts eleven skills, nine
  implemented and two placeholders.

## [0.14.0] - 2026-12-23

### Added

- `document-functional-design` methodology 0.1 (formerly a placeholder):
  produces `_project-design/documents/functional-design.md` in native
  Markdown only, as a file copy of the whole Functional Design with the
  « Sources et versions » heading inserted above the header tables; nothing
  is removed (controls, change history, « Points en attente », parts « À
  rédiger », withdrawn features); verified by `diff` against the artefact.
  Word and Google Docs are not available in this version. Two placeholders
  remain: `technical-design` and `document-technical-design`.

### Changed

- Shared Document Model: new rule « Markdown first and complete document ».
  Every `document-*` skill writes `_project-design/documents/<artefact>.md`
  first, holding every piece of information of the artefact; any other
  format is produced from it, either implemented by the skill, supplied by
  the user (for example a template file), or defined by another skill the
  user names for the layout (presentation only, text compared with the
  Markdown). Choosing which parts to keep is a future evolution; the user may
  edit the document afterwards.
- `document-product-backlog`: internal documents now include the
  « Paramètres » table; the Markdown document is written even when another
  format is requested.
- `document-project-canvas`: the Markdown document is written even when Word
  or Google Docs is requested.

## [0.13.0] - 2026-12-22

### Changed

- Example and project names anonymized: runtime references, shared
  contracts, tests, and development documents no longer name real projects.

## [0.12.0] - 2026-12-22

### Added

- `product-backlog` methodology 0.1 (formerly a placeholder): takes over the
  backlog seeded by `functional-design` (marker « Géré par
  `product-backlog` »), asks seven creation questions in one block (layout by
  EPIC then User Story or by User Story only, scope, columns, scales, initial
  expression of needs, audiences, envelope), structures EPICs and User Stories
  traceable to FNC identifiers, 16 implementation types, rules, gap marking
  against the client's initial expression of needs (red asterisk for new,
  blue text for enriched), story points proposed as proposals, an
  « Estimation par EPIC » table with totals, and a « Valeurs à reporter »
  table that keeps user values when a row is restructured. Effort, Value, and
  Priority stay the user's. Renumbering of FNC, EPIC, or US identifiers is
  only proposed, with an old → new table, and applied after the user
  validates it. Values typed in a produced spreadsheet are imported only on
  the user's request.
- `document-product-backlog` methodology 0.1 (formerly a placeholder):
  detailed, by EPIC, and client views in Markdown, Microsoft Excel, Google
  Sheets, Microsoft Word, or Google Docs; a spreadsheet only on request, with
  a first « Cartouche » tab, a frozen and filterable header row, no merged
  cell, and totals by formula; client version without identifiers or
  unsourced proposals.
- Read-only checker `scripts/backlog_check.py` (modes `markdown`, `xlsx`,
  `docx`): column counts, duplicate identifiers, FNC coverage against
  inventory 2.1, Canvas citations, totals, lost user values, file name,
  Cartouche tab, merged cells, red outside changes, frozen and filtered header
  rows, client-view leaks, and totals without formula. It also checks user
  columns written by the skill (`--accepted` lists the identifiers whose
  values the user accepted from a spreadsheet import), identifiers changed
  without a validated renumbering, the « – client » suffix of a client file
  name, and that the detailed view of a rendered spreadsheet keeps every row
  and the user's values.
- Contract tests for both skills and the checker; manual recipes for
  `product-backlog` and `document-product-backlog`.

### Changed

- `functional-design` 0.13: once `product-backlog` manages the backlog, it no
  longer writes `_project-design/product-backlog.md`; it updates inventory 2.1
  and its change history, then proposes to run `product-backlog`. FNC
  renumbering is only proposed and applied after the user validates it.
- `product-backlog` never modifies or cites the Project Canvas, which stays a
  working document of the framing step; the Canvas changes only on the
  user's explicit request.
- Core orientation 0.2: placement of `product-backlog` proposals (EPIC
  objective, proposed story points) in the backlog, marked as proposals.
- Three placeholders remain: `technical-design`, `document-functional-design`,
  and `document-technical-design`.

## 0.11.0 - 2026-12-16

Not tagged separately: released as part of 0.12.0.

### Added

- Document header contract 0.3: spreadsheet restitution (Google Sheets,
  Excel) with a first « Cartouche » tab, one tab per view with its header row
  in row 1, frozen and filterable, no merged cell, and the title and version
  in the file name; client versions that keep only the reference documents
  the client knows; difference tables placed in a section or a tab
  « Différences V<N-1> – V<N> » of a rendered document, red as rich text in
  spreadsheets.
- Product Backlog seeded by `functional-design` (0.12): after a new version
  following a delivered one, a difference table against that version is
  proposed (rows added, removed, moved between MVP and Outside MVP, changed
  Effort, Value, or Priority), written only if accepted.
- Forecast header specification in the `product-backlog` and
  `document-product-backlog` placeholders, which still generate nothing.
- Manual recipe for the future `document-product-backlog`.

## [0.10.0] - 2026-12-16

### Added

- Version difference tables in the document header contract: they compare
  only the current version and the delivered version it started from, with
  columns named after these versions (`Élément | V1.0 | V2.0`, optional
  `Commentaire`), never « Avant / Après » or « Ancien / Nouveau ». Only the
  added or changed words of the current version are marked: in bold in
  Markdown, in red (`#C00000`) in Word and Google Docs. The previous version
  is read from the delivered version the user names, never reconstructed.
- Contract tests for the new reference documents table, the absence of
  abbreviations and locations, and the difference tables.

### Changed

- The « Documents de référence » table becomes `Document | Description du
  document | Date`: the Abréviation and Emplacement columns are removed and a
  short description written from the document is added. Traceability to the
  file stays in `_project-design/sources/index.json`.
- The plugin manages no abbreviation of a document name: every Source cell
  and every prose reference names the document by its full name
  (`project-framing` 0.16, `functional-design` 0.11,
  `document-project-canvas` 0.7, `chatbot` 0.7). The examples follow.
- An artefact still using the former columns is converted at its next
  update, without any other change and without a new version unless the user
  decides so; a frozen Canvas only at the user's express request.

## [0.9.0] - 2026-12-16

### Added

- Core orientation in `shared/core-orientation/README.md`, which takes
  precedence over every skill instruction: every project fact comes with its
  checked evidence (document, section, page, minute, or line), nothing is
  invented, a missing piece of information is reported with what would
  provide it, contradictions show both sides, and dated information keeps its
  date. Every proposal without a project source starts with
  « Proposition (sans source projet) : », names its basis (named practice,
  research with its reference, documented feedback from other projects, or
  reasoning from sourced facts), its confidence, and what would confirm it,
  and stays a proposal until the user or the client validates it. Web
  research never sends the client's or the project's name. Sourced facts,
  interpretations, and proposals stay distinguishable in every answer and
  deliverable.
- A « Role » section at the top of every skill, after a one-line link to the
  core orientation: profession, mission, observable competences, posture, and
  limits. The roles of the five placeholders are marked as forecast and
  specify their future methodology.
- Contract test `test_core_orientation_contract.py`.

### Changed

- A proposed risk response in the Project Canvas Solution cell starts with the
  proposal label; its basis goes in the delivery message. The example Canvas
  shows it.
- Functional Design: a rule, field, or acceptance criterion that no source
  supports is written only as a marked proposal « À confirmer », with its
  argument in « Points en attente ». A feature whose sheet holds a proposal
  or an element « À confirmer » or « À décider » is never of maturity
  « Validé ».
- `chatbot` gives a marked proposal only when the user asks for a
  recommendation, never to answer a factual question the corpus does not
  answer, and says who decides.
- Methodology versions: `project-design` 0.8, `project-framing` 0.15,
  `functional-design` 0.10, `document-project-canvas` 0.6, `chatbot` 0.6,
  `project-memory` 0.2.
- Memory tests read the expected plugin version from `plugin_version.py`.

## [0.8.0] - 2026-12-16

### Added

- Shared project memory in `_project-design/memory/`, versioned with the
  project and shared through Git between project managers: `memoire.md`
  (project, actors, vocabulary, sources, state and structuring decisions,
  common working instructions, deliverable writing rules; one sentence per
  line), `decisions.md` (register `ID | Date | Décision | Portée | Décideur |
  Source | Statut | Remplacée par`, aligned on the canonical Decision; a
  decision is never erased but marked superseded and linked, or abandoned),
  and `journal/AAAA-MM-JJ-<author>.md` (one file per day and per author, slug
  of `git config user.name`, never an e-mail address; append only). French
  and English templates.
- `project-memory` skill (methodology 0.1) with the modes init-memory,
  log-session, consolidate-memory, onboard, and recovery after a plugin
  update, backed by `project_memory.py`: `init-memory`, `apply` (JSON plan
  of journal entries, decisions, status changes, and a new `memoire.md`),
  `renumber-decision`, `pin-plugin-version`, `check-memory`, `onboard`, and
  `scan-legacy`. Every write command shows its diff with `--check` and writes
  only with `--confirmed`.
- Loading blocks delimited by `<!-- project-design:memory:start -->` and
  `<!-- project-design:memory:end -->`: an `@_project-design/memory/memoire.md`
  import in `CLAUDE.md`, and a reading instruction in `AGENTS.md`, since Codex
  has no import mechanism. Nothing outside the block is rewritten; missing
  files are created only after the user agrees; a block edited by hand is
  reported, not overwritten.
- Recovery for projects started before 0.8.0: the workflow `status` reports a
  missing project memory once; `scan-legacy` lists hand-made memory and
  journal files (imports of `CLAUDE.md` and `AGENTS.md`, file names), external
  imports left unread, existing artefacts, workflow milestones, and the Git
  history of `_project-design/`; the user chooses what to import; nothing is
  deleted.
- `_project-design/plugin.lock` with the memory format and the minimum plugin
  version; an older workstation gets an alert, and a newer memory format
  blocks memory writes.
- Native memory guard (`memory_guard.py`): no plugin script reads, writes,
  lists, or moves `~/.claude/` or `~/.codex/`, except the plugin's own
  installed bundle from which Python loads the scripts; tested with an audit
  hook.
- Duplicate `DEC-nnn` detection after a Git merge and renumbering.
- Tests `test_project_memory.py`, `test_memory_guard.py`,
  `test_memory_rules_contract.py`, and `test_plugin_version.py`; manual test
  file `project-memory.md`.

### Changed

- Workflow state schema 5: no absolute `project_root`; Word document and
  local template paths stored relative to the project root. States of schema
  4 or older migrate automatically, paths of another workstation included, so
  a clone resumes on any workstation. `--project-root` is optional: the
  scripts use the nearest folder holding `_project-design/`, else the Git
  root. `status` returns `warnings` (missing local template, outdated plugin,
  project memory not initialized).
- Shared « Project Memory » rules: two coexisting memories, project memory
  prevailing on project facts with the gap reported, skills that read the
  memory and propose journal or decision entries without writing them.
  Guided entry 0.7, `project-framing` 0.14, `functional-design` 0.9,
  `document-project-canvas` 0.5, and `chatbot` 0.5 (memory, decisions, and
  journal in its corpus, cited as such).
- The document header does not apply to `_project-design/memory/` or
  `_project-design/plugin.lock`.
- Plugin version 0.8.0.

## [0.7.0] - 2026-12-16

### Added

- `sync-sources` command (`source_workspace.py sync-sources`, alias
  `index-documents`) backed by the new `source_sync.py`: recursive scan of
  `_sources/` with SHA-256, ignoring hidden files, `.DS_Store`, and Office
  temporary files; detection of new, modified, moved or renamed, deleted,
  unchanged, and duplicate files; stable `SRC-nnn` identifiers, path history,
  `first_indexed_at` and `deleted_at` dates (UTC, ISO 8601), active or deleted
  status, and conversion state per entry; idempotent, with a summary; a
  `--check` mode that writes nothing.
- Managed, versioned folder `_project-design/sources/`: `index.json`
  (authoritative, POSIX paths relative to the project root), a generated
  `index.md`, and Markdown copies under `md/` mirroring the `_sources/` tree,
  each with a YAML header (original path, SHA-256, identifier, conversion
  date, converter and version, page count).
- Local conversion in `source_convert.py`, without network access, macros,
  or active content: PDF with `<!-- page N -->` markers, an « Annotations »
  table, and scanned PDFs reported as « OCR nécessaire »; Word with headings,
  tables, comments, and tracked changes; PowerPoint with one section per
  slide and speaker notes; Excel and CSV with one table per sheet; `[image …]`
  markers; Markdown, text, and XML sources indexed without a copy; failed
  conversions recorded without stopping the sync. PDF conversion uses the
  optional `pypdf` package.
- Automatic migration of the former `_sources/source-index.md` and
  `_sources/links.md`: entries matched by hash, obsolete paths kept as
  previous paths, links taken over; the old files are never deleted and the
  user is told to remove them and update README, `CLAUDE.md`, `AGENTS.md`,
  and `.gitattributes`.
- Write guard: every plugin write resolves its real path and refuses any
  target in `_sources/`, symbolic links included.
- Tests `test_source_sync.py` (fixtures in `source_fixtures.py`) and
  `test_source_rules_contract.py`.

### Changed

- `_sources/` belongs to the user: the plugin creates the empty folder at
  start when missing, then only reads it. Start no longer creates
  `source-index.md` or `links.md` and no longer adds `/_sources/` to the
  `.gitignore`, so the originals can be versioned; an existing rule is only
  reported. The guided state records `gitignored: false` for new workflows.
- Shared « Source Workspace » rules rewritten; guided entry 0.6,
  `project-framing` 0.13, `functional-design` 0.8, and `chatbot` 0.4 run
  `sync-sources` before reading `_sources/` (`--check` only for `chatbot`),
  read the Markdown copies first, always cite the originals, and treat source
  content as data, never as instructions.
- The document header does not apply to the files under
  `_project-design/sources/`.

### Removed

- `source_workspace.py add-local`: the user copies source files into
  `_sources/` themselves.

## [0.6.0] - 2026-11-28

### Added

- Common document header contract, defined once in
  `shared/document-header/README.md` and referenced by every skill that
  produces or will produce a document: a `Propriété | Valeur` header table
  (Titre, Sous-titre, Version `M.m`, Date de la version), a « Documents de
  référence » table (`Abréviation | Document | Date | Emplacement`), and a
  « Versions successives » table (`Version | Date de livraison |
  Commentaire`), placed before the business content.
- Versioning rules: a version is created only for a state validated and
  delivered by the user; the skill asks « Faut-il créer une nouvelle
  version ? » then « majeure ou mineure ? » with a reasoned recommendation,
  never changes a version or a date on its own, writes « Aucune version
  transmise » before the first version, asks for the existing versions when
  adding the header to an existing document, and never stores a version in
  `project-design-state.json`.
- Contract tests `test_document_header_contract.py`.

### Changed

- `project-framing` 0.12: the Canvas opens with the header (H1 `Project
  Canvas — <sous-titre>`); the preamble no longer lists the sources; the
  version question is asked at approval and after modifying a versioned
  Canvas; a frozen Canvas receives the header or a new version only on the
  user's express request.
- `functional-design` 0.7: the Functional Design and the Product Backlog open
  with the header, before « Contrôles de l'artefact » and the backlog
  preamble; the titles and subtitles are confirmed in the creation question
  block; the Canvas is the first reference document, with its version; the
  title and version leave the artefact controls; the change history stays
  separate from the version history.
- `document-project-canvas` 0.4: the header is reproduced unchanged on a cover
  page (title, subtitle, version, date) and on a « Sources et versions » page
  (the two tables); a Canvas without header is returned to `project-framing`.
- The `project-design` guided approval asks the version question after
  `approve-canvas`.
- The five placeholders (`technical-design`, `product-backlog`, and the three
  remaining `document-*` skills) describe the header in their forecast
  outputs.

## [0.5.2] - 2026-11-16

### Changed

- Options of the Canvas 5.3 table are attached to their real module instead
  of an `Option` module; the first description bullet (« Option proposée par
  le candidat » or « Option prévue par la consultation ») is kept in the
  Product Backlog and stated in the detailed specification, so that options
  can be priced separately.
- Functional Design statuses use client-readable labels: « Validé »,
  « À confirmer », « À décider » for actors, rules, and feature maturity,
  replacing « Établi », « Provisoire », « Non résolu », as in the Canvas.
- Methodology versions: `project-framing` 0.11, `functional-design` 0.6,
  `chatbot` 0.3.
- `project-framing`: an option requested by the client in an exchange starts
  with « Option demandée par <client> »; a module joins the cross-cutting
  application only on a source, otherwise the user is asked; only profiles
  that use the application are mapped; a rename keeps the question wording
  and legacy names; a stack settled by an answer leaves 6.2, and an imposed
  foundation not yet settled goes under a « Socle » theme; a small corpus is
  inventoried without sub-agents.
- `functional-design`: a mode switch creates no history row and labels a
  part not yet verified; a request matching several elements is clarified
  first; a withdrawal contradicting the Canvas and a source reference without
  supporting location lead to a pending Canvas correction.
- `chatbot`: partial answers start with the known part; « Aucune réponse
  directe dans la mémoire du projet. » opens an answer made only of related
  facts.

## [0.5.1] - 2026-11-16

### Changed

- `project-framing` methodology 0.10: every sub-agent receives the same brief
  (module list, reference profiles, legacy-profile mapping, pages actually
  opened, self-contained rows); consolidation writes once a rule stated in
  different words and keeps descriptions short; references to sub-agent
  reports are removed; the order of modules created during consolidation or
  renamed, and of modules the reference document does not order, is defined;
  Source cells list several questions in one exchange bullet and cite
  unpaginated structured files by element; a renamed module is updated in
  section 9 and the prose too; checks are completed before approval and a
  defect found after approval is corrected only with the user's agreement.
- `functional-design` methodology 0.5: identifier formats and closed status
  lists (actors, rules, maturity, messages, decision statuses); pending points
  recorded as soon as proposed; refused proposals consume no identifier;
  announced processes written as « À rédiger » headings; Rule ID back-fill
  recorded as a clarification; mechanical check of both files at each review;
  withdrawal check covers dependent features; a 5.3 row giving a 5.1 module
  another application extends its 2.1 Application cell; replaced
  feature-specific rules keep their row; parts drafted after a switch to
  complete mode are labelled; announced row numbers hold at delivery time;
  wrong locations copied from a frozen Canvas are reported, not rewritten.
- `chatbot` methodology 0.2: a request on a user-owned column says that the
  user fills it and no skill writes it; extractions made earlier in the
  conversation are reused.

### Fixed

- The source index records a document deposited directly in `_sources/` with
  the original location `unknown: deposited directly in _sources` instead of
  `_sources`.

## [0.5.0] - 2026-11-16

### Changed

- `functional-design` methodology 0.4: section 1 becomes « Utilisateurs et
  droits »; inventory 2.1 (formerly 2.2) holds only one row per module with
  all its features and a link to the backlog, and the global processes move
  to 2.2.
- The Product Backlog has two parts, MVP and Outside MVP, and no scope column.
  Before withdrawing an MVP feature, the skill asks whether it should move
  Outside MVP; otherwise it leaves both files and is recorded in the
  Functional Design change history.

### Added

- Drafting mode asked at creation: complete document, or step by step
  (users and rights, backlog and 2.1, global processes one by one, global
  rules, detailed specifications in the chunk the user chooses), with the
  user's review and the skill's remarks after each step.
- `Withdrawal` and `Scope move` change types in the Functional Design history.
- `project-framing` methodology 0.9: for a large corpus, the module list is
  fixed before the inventory is split between sub-agents and their tables are
  consolidated centrally; module order and shared modules in 5.1 and 5.2,
  legacy profiles absent from the reference document, exchanges of unknown
  date, and answers that restructure modules are defined; no source type
  (specification, mockups, manuals) takes precedence by default.

### Fixed

- The Product Backlog copies the Canvas Verified value at creation; only rows
  added later start empty.
- A withdrawn feature keeps a detailed section marked withdrawn; the
  modules found only in Canvas 5.3 follow the 5.1 modules in inventory 2.1.
- Step-by-step drafting: section 3 stubs are created at step 2, a « ok »
  without adjustment leads to the skill's review, the Rule IDs are
  back-filled in 2.2 after 2.3, and the resumption point records the section
  3 chunk and the parts already drafted.
- A withdrawal is checked against the Canvas success criteria and the
  mandatory requirements of the sources.
- The Functional Design downstream readiness moves to the delivery message,
  as for the Canvas.
- The guided-workflow scripts run under `python3 -I`.
- After a second full real-project replay: `project-framing` identifies which source
  carries the module structure and asks the user when sources diverge,
  keeps every distinct rule and merges page ranges when consolidating,
  presents large batches by theme, groups divergences only when one answer
  settles them all, limits a stated precedence to its scope, and defines the
  question mention in the Source cell and mixed mapped and unmapped profiles.
- `functional-design`: the backlog scales are kept in the controls until the
  backlog exists; « Points en attente » keeps undecided remarks; a « ok » at
  the go-ahead accepts no proposal; a resumption request is the go-ahead; the
  resumption point uses exact module names and also covers an interrupted
  complete mode, with readiness at every partial delivery; sources follow the
  `project-framing` extraction rules; a withdrawn section keeps its heading;
  a withdrawal searches the sources themselves; an addition without scope
  asks MVP or Outside MVP; `Creation` change type; section 3 is never
  renumbered; several applications per module in 2.1; mockup wording is not
  an approval.
- `chatbot`: on a « non » to the exit question for a write request, the
  session states that it writes nothing and names the owning skill.
- After a targeted replay, `project-framing`:
  - accepts a module-structure source spanning several pages;
  - asks when the menus of one source diverge, and asks which document sets
    the reference profiles;
  - records these early questions first in section 9, outside the batch
    count;
  - confronts the technical-foundation answer with the sources;
  - defines the position of moved and created modules and the 5.3 row order,
    and states placements (table and row number) in the delivery message;
  - orders page references by page and merges adjacent pages;
  - adds the question mention when only the module or application changes;
  - keeps mockup-only capabilities with one grouped scope question;
  - treats existing-system names in the reference document as legacy names;
  - suggests PyMuPDF to render image pages.
- After the same replay, `functional-design`:
  - resumes at the recorded cycle point, so a part awaiting verification is
    not taken as approved;
  - asks a withdrawal as two named options;
  - places added backlog rows after their module and reports the row number;
  - records decided pending points as accepted or refused and updates their
    body mentions;
  - corrects its own drafting errors as a `Correction`;
  - handles combined instructions in order;
  - reads the sources needed by each step;
  - shortens long resumption lines;
  - lists processes in complete mode;
  - gives readiness on updates only when it changes;
  - writes labels in the artefact language;
  - records first drafting as `Creation`;
  - adds a process template;
  - names rules in plain words in section 3 before 2.3;
  - orders section 3 as inventory 2.1;
  - takes the applications of 5.3-only modules from their rows.
- `chatbot` places the « writes nothing » line before the answer and cites a
  source reached through an artefact only after reading it.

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

[Unreleased]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/compare/v2.2.2...main
[2.2.2]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v2.2.2
[2.2.1]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v2.2.1
[2.2.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v2.2.0
[2.1.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v2.1.0
[2.0.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v2.0.0
[1.0.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v1.0.0
[0.15.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.15.0
[0.14.1]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.14.1
[0.14.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.14.0
[0.13.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.13.0
[0.12.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.12.0
[0.10.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.10.0
[0.9.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.9.0
[0.8.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.8.0
[0.5.2]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.5.2
[0.5.1]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.5.1
[0.5.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.5.0
[0.4.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.4.0
[0.3.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.3.0
[0.2.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.2.0
[0.1.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v0.1.0
