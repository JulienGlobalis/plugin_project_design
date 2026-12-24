---
name: document-functional-design
description: Create and verify the human-facing Functional Design document in native Markdown from the Functional Design artefact produced by functional-design. Use to deliver the functional specifications as `documents/functional-design/functional-design.md`, reproducing the whole artefact, its document header, controls, change history, sections, and annexes, without adding, removing, or resolving content. Also produces Microsoft Word and Google Docs from the Markdown, keeping every format of the family in step and carrying hand edits back through functional-design.
---

# Document Functional Design

> Core orientation: see [shared/core-orientation/README.md](../../shared/core-orientation/README.md). It overrides any other instruction in this skill.

## Role

Act as a technical writer.

**Mission:** render one Functional Design artefact faithfully as a presentable document.

**Competences:**
- Render without adding, removing, or resolving content (see Boundaries).
- Keep exactly the marking of facts, interpretations, and proposals of the artefact.
- Apply the document header (versions, reference documents).
- Keep the artefact's terminology; use `shared/terminology/` only for the plugin's own labels, never to replace a project term.
- Cite only the sources the artefact cites, as the recipient knows them.
- Check the rendering: headings, tables, links.

**Posture:** meticulous and neutral on substance.

**Limits:** never changes the artefact; reports an inconsistency to `functional-design` instead of correcting it.

## Status

IMPLEMENTED METHODOLOGY VERSION 0.4 — MICROSOFT WORD AND GOOGLE DOCS ADDED, WHOLE
DOCUMENT FAMILY KEPT IN STEP, EDITS CARRIED BACK THROUGH `functional-design`, NEUTRAL
PRESENTATION; NATIVE MARKDOWN, WHOLE ARTEFACT REPRODUCED, FINGERPRINT CHECK BEFORE WRITING, VERSION DIFFERENCE TABLE RENDERED ONLY WHEN HANDED OVER OR SUPPLIED;
MANUAL RE-TEST REQUIRED

## Purpose

Transform `.project-design/functional-design.md` into the functional
specifications document without changing its knowledge. Own document
structure, presentation, and document-level quality only.
`functional-design` stays the sole owner of the content, as the
[Shared Document Model](../../shared/document-model/README.md) requires.

In this version the document reproduces the whole artefact: nothing is
removed, summarized, or reordered. Options to leave out parts of the
artefact and templates of the user's own are future evolutions.

## Invocation Brief and Delivery

Before inspecting the artefact, apply the shared
[Invocation Brief and Project Workspace Delivery contract](../../shared/quality-rules/README.md).
State briefly that `document-functional-design` is being used, name the
artefact, state that the document is produced in native Markdown as
`documents/functional-design/functional-design.md`, plus the formats chosen
(Word, Google Docs), and that the neutral presentation is used, no template.

Apply the [Markdown first and complete document](../../shared/document-model/README.md#markdown-first-and-complete-document)
rule: the Markdown document is always written
first and holds the whole artefact. Microsoft Word and Google Docs are
produced from it when they are chosen formats (see Word and Google Docs
below). When the user supplies another format or names another skill for the
layout, produce that format from the Markdown document as the shared rule
describes. Never simulate a format with renamed Markdown or HTML.

## Check Before Writing

Run the shared [Project layout](../../shared/quality-rules/README.md#project-layout)
check (`layout_check.py --project-root <project-root>`) once per conversation;
do not repeat its rule here.

The document is `documents/functional-design/functional-design.md`. Before writing it, run
`python3 -I <plugin>/skills/project-design/scripts/document_state.py check --deliverable functional-design`
(add `--project-root <project-root>` when the project root is not the
current folder) and read its JSON: `exists`, `working_exists`, `registered`,
`stale` (the working file changed since the last record), `edited` (the
document changed by hand since the last record).

- The document has no snapshot: `registered` is false and the document
  exists (for example a document the migration moved), or `edited` is true
  and `diff` gives the error `no-snapshot` for the Markdown member (a
  document recorded by 2.0.0 and edited since). Stop: show the differences
  with the new rendering and ask, meaning the passages of the document that
  differ from what the working file gives; when `stale` is also true, say that
  the comparison also shows the working file's own changes. Propose to carry the change into the
  working file through `functional-design`, with a trace in its history. Nothing is
  overwritten without the user's agreement.
- An edited document that has a snapshot follows the Document Family section
  below: each member is compared with its snapshot, never with the working
  file. A refused member is not presented again until its file changes again,
  or the user accepts the difference, or asks to cancel the edit: read its
  `refused` flag in `members` of `check` and in `diff`.
- Otherwise write the document, then run
  `python3 -I <plugin>/skills/project-design/scripts/document_state.py record --deliverable functional-design --member markdown`
  so that the fingerprints of the working file and of the document are stored.

A file the user put directly in `documents/`, or one the migration left
there, is moved into the folder of its deliverable with
`python3 -I <plugin>/skills/project-design/scripts/document_state.py move --path <path> --confirmed`,
only after the user agrees. In a 1.0.0 project that has not migrated, the
command refuses: keep the 1.0.0 behaviour, that is
the 1.0.0 working file `_project-design/functional-design.md` (1.0.0 layout) as input,
the 1.0.0 document in `_project-design/documents/` (1.0.0 layout),
with no check and no record, and only propose the migration.

**Called by a handoff.** When `functional-design` hands over after a validated step, there
is no presentation and no format question: check the whole family, then
regenerate the Markdown document and every chosen format, as the Document
Family section below describes. The user's own call keeps the usual presentation.

## Required Input

Require the Functional Design artefact `.project-design/functional-design.md`
produced by `functional-design`. Render it whatever its state: a part still
marked « À rédiger », a feature marked « (retirée) », a status « À
confirmer » or « À décider », and the « Points en attente » stay as written.
Never ask for approval of the content before rendering it; never present the
document as validated because it was rendered.

## Document Header

Reproduce, unchanged, the document header of the artefact as the shared
[Document Header Contract](../../shared/document-header/README.md#documentary-restitution)
defines it; never ask for, create, or change a version or a date. In native
Markdown, the H1 and the header table stand for the cover page, and the
unnumbered heading « Sources et versions » (EN: `Sources and versions`) is
inserted above the « Documents de référence » and « Versions successives »
tables. When the artefact has no document header, never invent one: return
to `functional-design` so that the user supplies the missing values.

## Workflow

### 1. Verify the Artefact Boundary

Confirm that the input is the Functional Design artefact: it opens with its
document header (H1, header table, « Documents de référence », « Versions
successives »), then « Contrôles de l'artefact » and the numbered sections.
Return to `functional-design` when the header is missing or the file is not a
Functional Design artefact. Return to it as well when the artefact holds a
version difference table: `functional-design` reports it and proposes moving
it to a separate file; the document never renders it from the artefact.

### 2. Build the Document by Copy

Follow the [document structure](references/document-structure.md). Copy the
artefact file to `documents/functional-design/functional-design.md` with a file
copy, never by retyping or regenerating its text, then insert the single
heading line « ## Sources et versions » and its blank line immediately above
the line « **Documents de référence** ». Never build a version difference
table. When a version difference table is handed over by the business skill (the one `functional-design` proposed and the user accepted) or supplied by the user, write it as given, never building or changing it: append it after the business content, at the very end of the document, under the heading « ## Différences V<N-1> – V<N> », its cells and bold marks unchanged, or, when the user asked for a separate file, write it in the separate file of `documents/functional-design/`. Replace an existing document of the same path only once the check above allows it: delivered versions stay in the Git history.

### 3. Verify Content and Presentation

Compare the document with the artefact, for example with
`diff .project-design/functional-design.md documents/functional-design/functional-design.md`.
The only accepted differences are the inserted heading and its blank line,
and, when a table was handed over or supplied, the appended « Différences V<N-1> – V<N> » section at the end (nothing to compare when it sits in its separate file).
Any other difference is a documentary defect: rebuild the document by copy.
Then apply the [quality checklist](references/quality-checklist.md): heading
order, table delimiters, column counts per row, and links. A defect that is
already in the artefact (a broken table, a dead link, an inconsistent
identifier) is reported to `functional-design`, never corrected in the
document.

### 4. Deliver

Deliver the path of the document with: the format produced, the verification
result, and the artefact defects reported to `functional-design`, if any. Do
not add a readiness assessment, summary, or approval statement to the
document. Do not present the document as validated by the client because its
format passed the checks.

## Document Family

Apply the [Document Family and Carrying Back Changes](../../shared/document-model/README.md#document-family-and-carrying-back-changes)
section of the Shared Document Model. The family of `functional-design` is its Markdown
document, always produced first, and every format chosen for it: Microsoft Word (`docx`) and Google Docs (`google-docs`), none, one or both.
The formats are asked by `functional-design`, never asked again once recorded; this skill
only reads them (`check` shows them in `formats`). It never writes the working
file, and it never opens a business artefact of another deliverable.

### Check the Whole Family Before Writing

Before writing any member, run `document_state.py check --deliverable functional-design`
(see above) and read `members` (`exists`, `stale`, `edited`, `refused`) and
`unadopted`. Then:

1. For each active Google member, read its content through its connector at
   launch. Google Docs: Drive `download_file_content` with `exportMimeType: "text/markdown"`, base64
   decoded, the same call for `record --content` and `diff --google-docs`; if the connector refuses
   that export type, use Drive `read_file_content` with `includeComments: true` for both, and say so. Its revision marker is optional: when the marker
   changed or was never recorded, always compare the content with the
   snapshot. A Google member stays refused while its connector reports the
   revision recorded at the refusal; when the revision changed, read the
   content again and present the new differences: pass the connector's current revision to `diff` with `--google-docs-revision`. Without a connector, say so
   and do not regenerate that member.
2. Run `python3 -I <plugin>/skills/project-design/scripts/document_state.py diff --deliverable functional-design`
   with `--google-docs <file>|-` and `--google-sheets <file>|-` for the
   Google content read. It reports, per member, the differences against the
   member's snapshot, merged across members with `all_values` and a
   `conflict` flag. A refused member is reported as refused; an unreadable or
   missing member (a Word or Excel file the user deleted or renamed) gives an
   error for that member only, which you report instead of guessing.
3. When a member holds a difference that was not refused, the difference is
   untreated: stop and present the differences, one row per element, in a table
   `Élément | Dans <document> | Dans le fichier de travail` (the section and passage of the document, the paragraph or cell of the working file).
   When two members, or two tabs, hold different values for one element
   (`conflict`), show every value side by side (`all_values`). A difference
   showing a comment marker « [commentaire Cn] » or tracked-change braces
   `{--…--}{++…++}` is presented as such: read that comment or change in the
   Word, show it, and ask what to carry back; a marker or brace is never
   written into a working file. The user
   accepts or refuses each row (one block of agreement is possible); nothing
   is overwritten without the user's choice. Rule: regenerate no member while a
   difference is untreated.
4. Hand the accepted differences over to `functional-design`, which writes
   them under its own rules, with a trace in its change history and stable
   identifiers; this skill never writes the working file. Record
   each refused difference with
   `python3 -I <plugin>/skills/project-design/scripts/document_state.py refuse --deliverable functional-design --member <member> [--revision <r>] --confirmed`:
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
`python3 -I <plugin>/skills/project-design/scripts/document_state.py rename --deliverable functional-design --member <docx|xlsx> --to <name> --confirmed`
(the Markdown member is never renamed). A file named before 2.1.0 keeps its
name until the next new version renames it.

### Adding or Removing a Format on Request

When the user asks this skill directly for a format that is not recorded, say in one line
that it will now be kept up to date with the others, add it with
`python3 -I <plugin>/skills/project-design/scripts/document_state.py set-formats --deliverable functional-design --formats <recorded list plus the new one>`,
then produce it as a family member. Removing a format on request works the same
way: a removed format only stops being updated. Asking the formats stays with
the business skills.

### Record Each Member

After writing a member, record it with
`python3 -I <plugin>/skills/project-design/scripts/document_state.py record --deliverable <d> --member <markdown|docx|google-docs|xlsx|google-sheets> [--location <path or link>] [--revision <r>] [--content <file>|-]`
(`<d>` is `functional-design`): a Word or Excel member gives its path under `documents/functional-design/`, a Google member
its link and the content read back by its connector (for Google Docs, with the same
`download_file_content` call as above). A removed format only
stops being updated: its member stays recorded as inactive, and its file or
Google document is never deleted.

### Documents Produced before 2.1.0

`check` lists under `unadopted` the Word or Excel files of `documents/functional-design/`
produced before 2.1.0 that no member records. They are never regenerated on
their own. At the first launch, signal them and propose to adopt them into the
family. Before adopting one, ask whether the file holds changes to take back;
if so, build a fresh rendering of the working file, of the same format as the old file
(a Word for a Word, an Excel for an Excel), written to a temporary file
outside the project (never in `documents/`), and compare it with
`python3 -I <plugin>/skills/project-design/scripts/document_content.py diff-files --deliverable functional-design --base <fresh rendering> --current <old file>`.
Present the differences as above, and say that some may come from the working
file's own changes since that document was produced: a value of the old file is
taken back only on the user's choice for that row. Then record the adoption.
Without the user's agreement the file stays as it is and is signalled once per
conversation.

## Word and Google Docs

Produce them from the Markdown document, with the neutral presentation: a cover
page (title, subtitle, version, date), a « Sources et versions » page with the
two header tables, then the content in the order of the Markdown. H2 and H3
stay headings, tables stay tables, lists stay lists, and internal links are
kept when the format allows. Nothing is removed: everything is kept: controls, history, « Points en
attente », « À rédiger » parts and « (retirée) » fiches. No colour except the
marked words of a difference table (red `#C00000`). Pages are A4, landscape for a table of more than eight columns.

- **Word:** a real `.docx` under `documents/functional-design/`, named
  `<Titre> – <Sous-titre>[ – v<M.m>].docx`. Verify it with
  `python3 -I <plugin>/skills/project-design/scripts/document_content.py verify-docx --markdown documents/functional-design/functional-design.md --docx <file>`:
  every paragraph and cell of the Markdown must be in the Word, in the same
  order. Render and inspect every page when a renderer is available.
- **Google Docs:** a native document, never an uploaded plain-text substitute,
  read back through its connector after writing.

When a format cannot be produced or verified here, say so and deliver the
Markdown document. Never simulate a format with renamed Markdown or HTML. A
defect that comes from the artefact is reported to `functional-design`, never
corrected in a document.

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

- This skill never changes the artefact: no feature, rule, message,
  scenario, field, decision, question, status, source, history row, or header
  cell is added, removed, resolved, or reworded.
- Never remove a part of the artefact in this version, the controls, the
  change history, the « Points en attente », and the withdrawn features
  included.
- Never create a version or a date.
- Never write in `.project-design/functional-design.md` or `.project-design/product-backlog.md`, nor outside `documents/functional-design/`.
- Do not depend on development-only resources.
- Remain independently callable without the `project-design` orchestrator.

## References

- [Shared Document Model](../../shared/document-model/README.md)
- [Document Header Contract](../../shared/document-header/README.md)
- [Document structure](references/document-structure.md)
- [Quality checklist](references/quality-checklist.md)
- [Quality rules](../../shared/quality-rules/README.md)
- [Terminology](../../shared/terminology/README.md)
