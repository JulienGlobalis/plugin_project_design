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

IMPLEMENTED METHODOLOGY VERSION 0.4 — THREE VIEWS (DETAILED: EPIC AND USER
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
generated, and whether a template is required, optional, or replaced by the
default structure.

Apply the [Markdown first and complete document](../../shared/document-model/README.md#markdown-first-and-complete-document)
rule: always write the Markdown document
`documents/product-backlog/product-backlog.md` first, with every piece of information of the artefact, even when another format is requested; it is the reference for that format. Save a local Excel file under `documents/product-backlog/` and a local Word file there too, each named `<Titre> – <Sous-titre> – v<M.m>` with its extension
(without the version part while no version has been delivered). Deliver a
native Google Sheet or Google Doc through its verified link. A spreadsheet
(Google Sheets or Excel) is produced only on request.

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
  write nothing. One exception: when `product-backlog` hands over after an
  import with the user's agreement to put back the working file's value over
  the declined values and the values typed on rows the working file no longer
  has, naming those cells, regenerate and record the document although
  `values_pending` still lists those cells, as long as it lists no other cell;
  `edited` still stops, as below.
- `edited` is true: stop. Show the user the change, meaning the passages of
  the document that differ from what the working file gives; when `stale` is
  also true, say that the comparison also shows the working file's own
  changes. Propose to carry the change into the working file through
  `product-backlog`, with a trace in its history. Nothing is overwritten without the
  user's agreement.
- `registered` is false and the document exists (for example a document the
  migration moved): show the differences with the new rendering and ask.
- Otherwise write the document, then run
  `python3 -I <plugin>/skills/project-design/scripts/document_state.py record --deliverable product-backlog`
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
is no presentation and no format question: write the Markdown document only,
check and record as above. The user's own call keeps the usual presentation.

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

Before regenerating a spreadsheet that already exists (the latest file of
the same title and subtitle under `documents/product-backlog/`, whatever its version suffix), compare its Effort, Valeur, and Priorité cells, and those of
any column the user added,
with the artefact, in every tab that shows them: both tabs of the detailed
view and the « Vue par EPIC » tab. When they differ, stop and hand over to
`product-backlog`, which lists the differences and imports only the values
the user accepts; never overwrite a typed value. When the EPIC tab of the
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
