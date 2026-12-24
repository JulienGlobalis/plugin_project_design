---
name: document-functional-design
description: Create and verify the human-facing Functional Design document in native Markdown from the Functional Design artefact produced by functional-design. Use to deliver the functional specifications as `documents/functional-design/functional-design.md`, reproducing the whole artefact, its document header, controls, change history, sections, and annexes, without adding, removing, or resolving content. Microsoft Word and Google Docs are not available in this version.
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

IMPLEMENTED METHODOLOGY VERSION 0.3 — NATIVE MARKDOWN ONLY, WHOLE ARTEFACT
REPRODUCED, FINGERPRINT CHECK BEFORE WRITING, VERSION DIFFERENCE TABLE RENDERED ONLY WHEN HANDED OVER OR SUPPLIED;
MANUAL RE-TEST REQUIRED

## Purpose

Transform `.project-design/functional-design.md` into the functional
specifications document without changing its knowledge. Own document
structure, presentation, and document-level quality only.
`functional-design` stays the sole owner of the content, as the
[Shared Document Model](../../shared/document-model/README.md) requires.

In this version the document reproduces the whole artefact: nothing is
removed, summarized, or reordered. Options to leave out parts of the
artefact, other formats, and templates are future evolutions.

## Invocation Brief and Delivery

Before inspecting the artefact, apply the shared
[Invocation Brief and Project Workspace Delivery contract](../../shared/quality-rules/README.md).
State briefly that `document-functional-design` is being used, name the
artefact, state that the document is produced in native Markdown as
`documents/functional-design/functional-design.md`, and that no template is
used.

Apply the [Markdown first and complete document](../../shared/document-model/README.md#markdown-first-and-complete-document)
rule: the Markdown document is always written
first and holds the whole artefact. This version implements no other format:
Microsoft Word and Google Docs wait for a future version. When the user
supplies a format (for example a template file) or names another skill for
the layout, produce that format from the Markdown document as the shared rule
describes; otherwise say that this version produces native Markdown only and
deliver the Markdown document. Never simulate another format with renamed
Markdown or HTML.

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

- `edited` is true: stop. Show the user the change, meaning the passages of
  the document that differ from what the working file gives; when `stale` is
  also true, say that the comparison also shows the working file's own
  changes. Propose to carry the change into the working file through
  `functional-design`, with a trace in its history. Nothing is overwritten without the
  user's agreement.
- `registered` is false and the document exists (for example a document the
  migration moved): show the differences with the new rendering and ask.
- Otherwise write the document, then run
  `python3 -I <plugin>/skills/project-design/scripts/document_state.py record --deliverable functional-design`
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
is no presentation and no format question: write the Markdown document only,
check and record as above. The user's own call keeps the usual presentation.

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
