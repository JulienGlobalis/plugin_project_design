---
name: document-product-backlog
description: Create, format, and validate human-facing Product Backlog documents from the backlog artefact managed by product-backlog. Use for native Markdown, Google Sheets, Microsoft Excel, Microsoft Word, or Google Docs delivery of the detailed view, the view by EPIC for costing, or the client version, including updating an existing Google Sheet in place. Preserve every row, value, source, and header cell without adding, estimating, prioritizing, or resolving backlog content.
---

# Document Product Backlog

> Core orientation: see [shared/core-orientation/README.md](../../shared/core-orientation/README.md). It overrides any other instruction in this skill.

## Role

Act as a technical writer.

**Mission:** render one Product Backlog artefact faithfully as presentable views and documents.

**Competences:**
- Render without adding, removing, or resolving content (see Boundaries).
- Keep exactly the marking of facts, interpretations, and proposals of the artefact.
- Apply the template, the charter, and the document header (versions, reference documents).
- Keep the artefact's terminology; use `shared/terminology/` only for the plugin's own labels, never to replace a project term.
- Cite only the sources the artefact cites, as the recipient knows them.
- Check the rendering: tables, tabs, frozen rows, filters, formulas, links.

**Posture:** meticulous and neutral on substance.

**Limits:** never changes the artefact; reports an inconsistency to `product-backlog` instead of correcting it.

## Status

IMPLEMENTED METHODOLOGY VERSION 0.5 — WHOLE DOCUMENT FAMILY (MARKDOWN, EXCEL, GOOGLE SHEETS) KEPT IN STEP, EDITS CARRIED BACK THROUGH `product-backlog` AND `functional-design`, NEUTRAL PRESENTATION; THREE VIEWS (DETAILED: EPIC AND USER
STORIES TABLES; BY EPIC: EPIC TABLE; CLIENT) IN NATIVE MARKDOWN, GOOGLE SHEETS, MICROSOFT EXCEL, MICROSOFT WORD, AND GOOGLE
DOCS; FINGERPRINT CHECK AND TYPED VALUES BEFORE WRITING; VERSION DIFFERENCE TABLE RENDERED ONLY WHEN HANDED OVER OR SUPPLIED;
MANUAL RE-TEST REQUIRED

## Purpose

Transform `.project-design/product-backlog.md` into readable, reviewable,
and reusable documents without changing its knowledge. Own document
structure, presentation, format creation, and document-level quality only.
`product-backlog` stays the sole owner of the backlog content, as the
[Shared Document Model](../../shared/document-model/README.md) requires.

## Invocation Brief and Delivery

Before inspecting the artefact, apply the shared
[Invocation Brief and Project Workspace Delivery contract](../../shared/quality-rules/README.md).
State briefly that `document-product-backlog` is being used, name the
artefact, the requested views and formats, the documents that will be
generated, and that the neutral presentation is used, no template.

Apply the [Markdown first and complete document](../../shared/document-model/README.md#markdown-first-and-complete-document)
rule: always write the Markdown document
`documents/product-backlog/product-backlog.md` first, with every piece of information of the artefact, even when another format is requested; it is the reference for that format. Save a local Excel file under `documents/product-backlog/` and a local Word file there too, each named `<Titre> – <Sous-titre> – v<M.m>` with its extension
(without the version part while no version has been delivered). Deliver a
native Google Sheet or Google Doc through its verified link. A spreadsheet
(Excel or Google Sheets) is produced when it is a format chosen for the backlog; the
client version is produced only on request.

## Check Before Writing

Run the shared [Project layout](../../shared/quality-rules/README.md#project-layout)
check (`layout_check.py --project-root <project-root>`) once per conversation;
do not repeat its rule here.

The document is `documents/product-backlog/product-backlog.md`. Before writing it, run
`python3 -I <plugin>/skills/project-design/scripts/document_state.py check --deliverable product-backlog`
(add `--project-root <project-root>` when the project root is not the
current folder) and read its JSON: `exists`, `working_exists`, `registered`,
`stale` (the working file changed since the last record), `edited` (the
document changed by hand since the last record), `values_pending` (the values typed or cleared in the user columns Effort, Valeur, and Priorité, and Verified when the user added it, of the document that the working file does not hold yet, as `{id, column, document, working}`, an empty `document` being a cleared cell, reported only while the document is registered and not stale; typed values and total rows are not hand edits).

- `values_pending` is not empty (values typed or cleared in the document that
  the working file does not hold yet): hand over to `product-backlog` and
  write nothing before its answer. When the user declines both the import and
  the restore, treat the Markdown document as refused: with the user's
  agreement, record `document_state.py refuse` on the Markdown member; the
  document stays as it is, and the other members are regenerated from a fresh
  rendering of the working file written to a temporary file outside the
  project, as for a refused Markdown member. One exception: when `product-backlog` hands over after an
  import with the user's agreement to put back the working file's value over
  the declined values and the values typed on rows the working file no longer
  has, naming those cells, regenerate and record the document although
  `values_pending` still lists those cells, as long as it lists no other cell;
  `edited` still stops, as below.
- The document has no snapshot: `registered` is false and the document
  exists (for example a document the migration moved), or `edited` is true
  and `diff` gives the error `no-snapshot` for the Markdown member (a
  document recorded by 2.0.0 and edited since). Stop: show the differences
  with the new rendering and ask, meaning the passages of the document that
  differ from what the working file gives; when `stale` is also true, say that
  the comparison also shows the working file's own changes. Propose to carry the change into the
  working file through `product-backlog`, with a trace in its history. Nothing is
  overwritten without the user's agreement.
- An edited document that has a snapshot follows the Document Family section
  below: each member is compared with its snapshot, never with the working
  file. A refused member is not presented again until its file changes again,
  or the user accepts the difference, or asks to cancel the edit: read its
  `refused` flag in `members` of `check` and in `diff`.
- Otherwise write the document, then run
  `python3 -I <plugin>/skills/project-design/scripts/document_state.py record --deliverable product-backlog --member markdown`
  so that the fingerprints of the working file and of the document are stored.

A file the user put directly in `documents/`, or one the migration left
there, is moved into the folder of its deliverable with
`python3 -I <plugin>/skills/project-design/scripts/document_state.py move --path <path> --confirmed`,
only after the user agrees. In a 1.0.0 project that has not migrated, the
command refuses: keep the 1.0.0 behaviour, that is
the 1.0.0 working file `_project-design/product-backlog.md` (1.0.0 layout) as input,
the 1.0.0 document in `_project-design/documents/` (1.0.0 layout),
with no check and no record, and only propose the migration.

**Called by a handoff.** When `product-backlog` hands over after a validated step, there
is no presentation and no format question: check the whole family, then
regenerate the Markdown document and every chosen format, as the Document
Family section below describes. The user's own call keeps the usual presentation.

## Required Input

Require the Product Backlog artefact `.project-design/product-backlog.md` managed by `product-backlog` (its
preamble carries « Géré par `product-backlog` depuis le … ») and the
requested views and formats. Reuse the views, client columns, « Public
cible » categories recorded in its **Paramètres** table without asking
again. A backlog still seeded by `functional-design` can be rendered as one
detailed view of its MVP and Hors MVP parts; propose the `product-backlog`
takeover for the other views. A backlog in the layout of an earlier version
of `product-backlog` (`backlog_check.py` reports `old-layout`) is rendered as
it is only on the user's request; otherwise return to `product-backlog`,
which converts it.

## Document Header

Reproduce, unchanged, the document header of the artefact as the shared
[Document Header Contract](../../shared/document-header/README.md#documentary-restitution)
defines it; never ask for, create, or change a version or a date:

- **Microsoft Word and Google Docs:** cover page (title, subtitle, version,
  version date), then the « Sources et versions » page, then the views.
- **Google Sheets and Microsoft Excel:** a first « Cartouche » tab, then one
  tab per view with its header row in row 1 frozen and filterable; no merged
  cell, in any tab; title and version in the file name.
- **Client version:** the same header, with only the reference documents the
  client knows; report a removed row in the delivery message.
- **Version differences:** never build a version difference table. Only a
table handed over by the business skill (the one `product-backlog` proposed
and the user accepted) or supplied by the user is written, as given and never
built or changed, in the separate file of `documents/product-backlog/` the
user asked for, or after the business content as a section (Markdown, Word,
Google
  Docs) or a tab (Google Sheets, Excel) « Différences V<N-1> – V<N> », its
  marked words in bold in Markdown and in red `#C00000` in the other formats,
  and nothing else in red. A difference
  table found inside the backlog artefact is not rendered from there: return
  to `product-backlog`, which reports it and proposes moving it.
- **Missing header:** never invent one; return to `product-backlog`.

## Workflow

### 1. Verify the Artefact Boundary

Confirm that the input is the Product Backlog artefact, opening with its
document header (H1, header table, « Documents de référence », « Versions
successives »), its preamble, and its **Paramètres** table. When the header
is missing, never invent one: return to `product-backlog` so that the user
supplies the missing values. Without the marker « Géré par
`product-backlog` », whether the file is still seeded or lost its marker,
return to `product-backlog`. Never ask for or create a version yourself.

The family check of the Document Family section reads every member, so an
Excel or Google Sheets difference is already known here. Before regenerating a spreadsheet that already exists (the latest file of
the same title and subtitle under `documents/product-backlog/`, whatever its version suffix), compare its Effort, Valeur, and Priorité cells, and those of
any column the user added,
with the artefact, in every tab that shows them: both tabs of the detailed
view and the « Vue par EPIC » tab. When they differ, follow the Document Family section: a value typed in the backlog document is a difference owned by `product-backlog`. Accepted, it is handed over to `product-backlog` for import;
refused, it is recorded with `document_state.py refuse` and that member is not
regenerated; never overwrite a typed value. When the EPIC tab of the
detailed view and the « Vue par EPIC » tab carry different values for the
same EPIC, report both to the user, who decides which one is kept.

### 2. Resolve the Documentary Request

Use native Markdown when no format is requested, saved as `documents/product-backlog/product-backlog.md` (delivered versions stay in the Git history), once the check above allows it. Otherwise produce, from the Markdown document, Google
Sheets, Microsoft Excel, Microsoft Word, or Google Docs, implemented in this
skill, or a format supplied by the user or defined by another skill the user
names for the layout, as the shared rule describes. Render the views the
user asks for among « Détaillée », « Par EPIC », and « Version client »,
defined in the [document structure](references/document-structure.md). Use a
supplied template only when it can represent every view, column, and header
cell; otherwise apply the default structure.

### 3. Build a Content-Preservation Map

Map every row, cell, user value, source, `***\<A VALIDER\>***` marker,
« Proposition (sans source projet) : » label, and header cell of the artefact to one document
location. Also map every non-structural sentence of the document back to the
artefact or to metadata the user supplied. The only derived content allowed
is the arithmetic of the totals and the « Public cible » column, both
computed from the artefact and its **Paramètres**.

### 4. Compose the Views

Apply the [document structure](references/document-structure.md): columns
and order as recorded, traceability columns hidden (never deleted) when the
user asked so, the EPIC and User Stories tables of the detailed view, the
EPIC table of the view by EPIC, and a client version without internal
identifiers. Rows excluded
from the client version are listed in the delivery message.

### 5. Produce the Requested Format

Follow the [format guidance](references/format-guidance.md). Use the
platform's native tooling; never simulate a format with renamed Markdown,
HTML, or CSV. When a format cannot be produced or verified here, say so and
offer the Markdown document.

### 6. Verify Content and Presentation

Run `python3 -I <plugin>/skills/project-design/scripts/backlog_check.py xlsx <file> --backlog .project-design/product-backlog.md`
or `backlog_check.py docx`, adding `--client` for a client restitution, and
fix every documentary issue. Read a Google Sheet or Google Doc back through
its connector. Apply the [quality checklist](references/quality-checklist.md).
Correct documentary defects only; return a content defect to
`product-backlog`.

### 7. Deliver

Deliver the files or links with: the formats and views produced, the
template or default structure used, the verification result, the rows left
out of the client version, and any documentary limitation. Do not present a
document as validated by the client because its format passed the checks.

## Document Family

Apply the [Document Family and Carrying Back Changes](../../shared/document-model/README.md#document-family-and-carrying-back-changes)
section of the Shared Document Model. The family of `product-backlog` is its Markdown
document, always produced first, and every format chosen for it: Microsoft Excel (`xlsx`) and Google Sheets (`google-sheets`), none, one or both; Microsoft Word and Google Docs stay possible on request only and are never proposed.
The formats are asked by `product-backlog`, never asked again once recorded; this skill
only reads them (`check` shows them in `formats`). It never writes the working
file, and it never opens a business artefact of another deliverable.

### Check the Whole Family Before Writing

Before writing any member, run `document_state.py check --deliverable product-backlog`
(see above) and read `members` (`exists`, `stale`, `edited`, `refused`) and
`unadopted`. Then:

1. For each active Google member, read its content through its connector at
   launch: Google Sheets, `get_values` for each tab, written as JSON `{"sheets": [{"name": "<tab>", "rows": [["cell", ...], ...]}]}`.
   Google Docs: Drive `download_file_content` with `exportMimeType: "text/markdown"`, base64
   decoded, the same call for `record --content` and `diff --google-docs`; if the connector refuses
   that export type, use Drive `read_file_content` with `includeComments: true` for both, and say so. Its revision marker is optional: when the marker
   changed or was never recorded, always compare the content with the
   snapshot. A Google member stays refused while its connector reports the
   revision recorded at the refusal; when the revision changed, read the
   content again and present the new differences: pass the connector's current revision to `diff` with `--google-docs-revision` or `--google-sheets-revision`. Without a connector, say so
   and do not regenerate that member.
2. Run `python3 -I <plugin>/skills/project-design/scripts/document_state.py diff --deliverable product-backlog`
   with `--google-docs <file>|-` and `--google-sheets <file>|-` for the
   Google content read. It reports, per member, the differences against the
   member's snapshot, merged across members with `all_values` and a
   `conflict` flag. A refused member is reported as refused; an unreadable or
   missing member (a Word or Excel file the user deleted or renamed) gives an
   error for that member only, which you report instead of guessing.
3. When a member holds a difference that was not refused, the difference is
   untreated: stop and present the differences, one row per element, in a table
   `Élément | Dans <document> | Dans le fichier de travail` (the identifier and the column of the row, with its value in the document and in the working file; for a written document, the section and passage).
   A difference outside the ID-keyed rows (the header or the « Cartouche »
   tab, « Paramètres », the preamble or other prose, a row without an ID, a
   table or tab present on one side only, a renamed column header) is shown
   with its section and passage, like a written document.
   When two members, or two tabs, hold different values for one element
   (`conflict`), show every value side by side (`all_values`). A difference
   showing a comment marker « [commentaire Cn] » or tracked-change braces
   `{--…--}{++…++}` is presented as such: read that comment or change in the
   Word, show it, and ask what to carry back; a marker or brace is never
   written into a working file. The user
   accepts or refuses each row (one block of agreement is possible); nothing
   is overwritten without the user's choice. Rule: regenerate no member while a
   difference is untreated.
4. Hand each accepted difference over to the business skill that owns its
   column; this skill never writes the working file. For the differences it owns, hand over to
   product-backlog (hand over to `product-backlog`):
   Vérifié, Effort, Valeur, Priorité, Périmètre and every column the user added
   (values typed in a cell of an Excel or Google Sheets member included, never
   overwritten by the regeneration). Any other column (identifier, application,
   module, EPIC, description, user story, acceptance criterion, additional
   information, source) goes first to `functional-design`, then
   `product-backlog` resynchronizes the backlog. A difference outside the
   ID-keyed rows is handed over to its owner (`owner`) like the others: a row
   without an ID, or a table with an ID column present on one side only, goes
   to `functional-design`; the header, « Paramètres », the prose, and a table
   or tab without an ID column go to the skill that writes the working file
   (`product-backlog` once it manages the backlog, `functional-design`
   before). Record
   each refused difference with
   `python3 -I <plugin>/skills/project-design/scripts/document_state.py refuse --deliverable product-backlog --member <member> [--revision <r>] --confirmed`:
   that member is not regenerated and stays flagged until its file changes
   again or the user accepts the difference or asks to cancel the edit. A
   refused difference blocks only its own member; the other members are
   regenerated.

### Regenerate the Whole Family

A validated step of the business skill decides the regeneration (the handoff
needs no presentation and no format question). Regenerate the Markdown
document first, in full, then each chosen format from it:

- Google Docs and Google Sheets are always updated in place: same file, same
  link, same sharing.
- Excel is updated in place when possible (values rewritten in the existing
  workbook, formatting kept); otherwise it is regenerated after the Word
  warning below.
- Word is regenerated. When the Word file was edited since its generation,
  even in its formatting only, warn first. The line before the question says
  that only the text and tables shown as differences can be carried back, and
  that comments, footnotes and text boxes added in the Word are lost with the
  formatting; then ask « ta mise en forme sera perdue, on continue ? ». On
  refusal, the Word stays as it is and stays flagged as late until the user
  decides.
- A Google member whose connector is not available: without a connector, say so and do not regenerate that member.

When the Markdown member is refused, the other members are produced from a
fresh rendering of the working file written to a temporary file outside the
project (never in `documents/`), and `document_content.py verify-docx` checks
the Word against that rendering; the refused Markdown document stays as it is.

There is one document per format and no frozen copy at a new version; to
freeze a state, the user exports a PDF, outside the plugin. At a new version
only the name changes, as the header contract names it
(`<Titre> – <Sous-titre> – v<M.m>.<ext>`): rename a Google document through its
connector (same link); rename a Word or Excel file with
`python3 -I <plugin>/skills/project-design/scripts/document_state.py rename --deliverable product-backlog --member <docx|xlsx> --to <name> --confirmed`
(the Markdown member is never renamed). A file named before 2.1.0 keeps its
name until the next new version renames it.

### Adding or Removing a Format on Request

When the user asks this skill directly for a format that is not recorded, say in one line
that it will now be kept up to date with the others, add it with
`python3 -I <plugin>/skills/project-design/scripts/document_state.py set-formats --deliverable product-backlog --formats <recorded list plus the new one>`,
then produce it as a family member. Removing a format on request works the same
way: a removed format only stops being updated. Asking the formats stays with
the business skills.

### Record Each Member

After writing a member, record it with
`python3 -I <plugin>/skills/project-design/scripts/document_state.py record --deliverable <d> --member <markdown|docx|google-docs|xlsx|google-sheets> [--location <path or link>] [--revision <r>] [--content <file>|-]`
(`<d>` is `product-backlog`): a Word or Excel member gives its path under `documents/product-backlog/`, a Google member
its link and the content read back by its connector (for Google Docs, with the same
`download_file_content` call as above). A removed format only
stops being updated: its member stays recorded as inactive, and its file or
Google document is never deleted.

### The Client Version

The client version is not a family member: it is produced only on request,
never regenerated automatically, and an edit made in it is not carried back.
The client version is the only document produced on request outside the family.
A Word or Google Docs backlog is a family member exactly when it is in the
recorded formats: written, recorded, regenerated (Word with the warning),
updated in place (Google Docs) and renamed like the others. Word and Google
Docs stay possible on request only, never proposed.

### Documents Produced before 2.1.0

`check` lists under `unadopted` the Word or Excel files of `documents/product-backlog/`
produced before 2.1.0 that no member records. They are never regenerated on
their own. At the first launch, signal them and propose to adopt them into the
family. Before adopting one, ask whether the file holds changes to take back;
if so, build a fresh rendering of the working file, of the same format as the old file
(a Word for a Word, an Excel for an Excel), written to a temporary file
outside the project (never in `documents/`), and compare it with
`python3 -I <plugin>/skills/project-design/scripts/document_content.py diff-files --deliverable product-backlog --base <fresh rendering> --current <old file>`.
Present the differences as above, and say that some may come from the working
file's own changes since that document was produced: a value of the old file is
taken back only on the user's choice for that row. Then record the adoption.
Without the user's agreement the file stays as it is and is signalled once per
conversation.

## Project Memory

Apply the [project memory rules](../../shared/quality-rules/README.md#project-memory). Before starting, read
`.project-design/memory/memoire.md` when it exists and is not already loaded,
and check `.project-design/memory/decisions.md` before relying on a decision.
When a fact of the memory differs from the sources, the artefacts, or the
native memory, the project memory prevails: report the gap to the user instead
of settling it silently. Apply the deliverable writing rules of its section `Règles de rédaction des livrables` (`Deliverable writing rules`) only to presentation choices; they never add, remove, or change business content. Never write the memory yourself: at the end of
the task, propose in the delivery message a journal entry, then suggest the
`project-memory` log-session mode to record it after the user's validation.

## Boundaries

- This skill never changes the artefact: no row, value, estimate, priority,
  source, or header cell is added, removed, or resolved.
- Never write, change, or clear a value in Effort, Valeur, Priorité, or a column the user added, in the artefact or over a value typed in a document or spreadsheet, except the declined values that `product-backlog` handed over with the user's agreement (see Check Before Writing).
- Never write outside `documents/product-backlog/`, nor in `.project-design/product-backlog.md`.
- Never merge cells, in any tab, the « Cartouche » tab included.
- Never reorder rows by priority.
- Never create a version or a date.
- Do not depend on development-only resources.
- Remain independently callable without the `project-design` orchestrator.

## References

- [Shared Document Model](../../shared/document-model/README.md)
- [Document Header Contract](../../shared/document-header/README.md)
- [Document structure](references/document-structure.md)
- [Format guidance](references/format-guidance.md)
- [Quality checklist](references/quality-checklist.md)
- [Quality rules](../../shared/quality-rules/README.md)
