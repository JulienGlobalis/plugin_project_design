---
name: document-project-canvas
description: Create, format, and validate a human-facing Project Canvas document from the validated Project Canvas business artefact produced by project-framing. Use for native Markdown, Microsoft Word, or Google Docs delivery, including requests to apply a compatible supplied template or to run documentary restitution immediately after project framing. Preserve all business meaning, structure, source references, Decisions, questions, and every column the user added without adding or resolving project knowledge.
---

# Document Project Canvas

> Core orientation: see [shared/core-orientation/README.md](../../shared/core-orientation/README.md). It overrides any other instruction in this skill.

## Role

Act as a technical writer.

**Mission:** render one validated Project Canvas faithfully as a presentable document.

**Competences:**
- Render without adding, removing, or resolving content (see Boundaries).
- Keep exactly the marking of facts, interpretations, and proposals of the artefact.
- Apply the template, the charter, and the document header (versions, reference documents).
- Keep the artefact's terminology; use `shared/terminology/` only for the plugin's own labels, never to replace a project term.
- Cite only the sources the artefact cites, as the recipient knows them.
- Check the rendering: tables, pagination, links.

**Posture:** meticulous and neutral on substance.

**Limits:** never changes the artefact; reports an inconsistency to `project-framing` instead of correcting it.

## Status

IMPLEMENTED METHODOLOGY VERSION 0.10 — CANVAS SCOPE AT EPIC LEVEL; VERSION DIFFERENCE TABLE RENDERED ONLY WHEN HANDED OVER OR SUPPLIED, AFTER THE CANVAS; REFERENCE DOCUMENTS WITHOUT ABBREVIATIONS AND VERSION DIFFERENCE TABLES; CORE ORIENTATION AND ROLE; PROJECT MEMORY READ; DOCUMENT HEADER; CANVAS FORMAT ALIGNED ON THE
STABILIZED PRE-SALES CANVAS; MANUAL RE-TEST REQUIRED

## Purpose

Transform one validated Project Canvas business artefact into a readable,
reviewable, and reusable document without changing its knowledge.

Own document structure, presentation, template application, format creation,
and document-level quality only. Keep `project-framing` as the sole owner of
the Canvas business content.

## Invocation Brief and Delivery

Before inspecting the artefact, apply the shared
[Invocation Brief and Project Workspace Delivery contract](../../shared/quality-rules/README.md).
State briefly that `document-project-canvas` is being used, identify the
validated Canvas and requested format, name the document that will be
generated, and tell the user whether a template is required, optional, or
replaced by the default professional structure. A compatible template is
optional unless the user explicitly requires one.

Apply the [Markdown first and complete document](../../shared/document-model/README.md#markdown-first-and-complete-document)
rule: always write the Markdown document
`documents/project-canvas/project-canvas.md` first, with every piece of
information of the Canvas, even when another format is requested; it is the
reference for that format.
Save a local Word delivery by default as
`documents/project-canvas/project-canvas.docx`. Deliver a native Google Doc
through its verified Google Drive link.

## Check Before Writing

Run the shared [Project layout](../../shared/quality-rules/README.md#project-layout)
check (`layout_check.py --project-root <project-root>`) once per conversation;
do not repeat its rule here.

The document is `documents/project-canvas/project-canvas.md`. Before writing it, run
`python3 -I <plugin>/skills/project-design/scripts/document_state.py check --deliverable project-canvas`
(add `--project-root <project-root>` when the project root is not the
current folder) and read its JSON: `exists`, `working_exists`, `registered`,
`stale` (the working file changed since the last record), `edited` (the
document changed by hand since the last record).

- `edited` is true: stop. Show the user the change, meaning the passages of
  the document that differ from what the working file gives; when `stale` is
  also true, say that the comparison also shows the working file's own
  changes. Propose to carry the change into the working file through
  `project-framing`, with a trace in its history. Nothing is overwritten without the
  user's agreement.
- `registered` is false and the document exists (for example a document the
  migration moved): show the differences with the new rendering and ask.
- Otherwise write the document, then run
  `python3 -I <plugin>/skills/project-design/scripts/document_state.py record --deliverable project-canvas`
  so that the fingerprints of the working file and of the document are stored.

A file the user put directly in `documents/`, or one the migration left
there, is moved into the folder of its deliverable with
`python3 -I <plugin>/skills/project-design/scripts/document_state.py move --path <path> --confirmed`,
only after the user agrees. In a 1.0.0 project that has not migrated, the
command refuses: keep the 1.0.0 behaviour, that is
the 1.0.0 working file `_project-design/project-canvas.md` (1.0.0 layout) as input,
the 1.0.0 document in `_project-design/documents/` (1.0.0 layout),
with no check and no record, and only propose the migration.

**Called by a handoff.** When `project-framing` hands over after a validated step, there
is no presentation and no format question: write the Markdown document only,
check and record as above. The user's own call keeps the usual presentation.

## Guided Workflow State

Remain independently callable, but when
`.project-design/project-design-state.json` exists or the user invoked the
guided plugin flow, read it through
`../project-design/scripts/workflow.py status` before document work. The phase
rule applies only to the Word or Google Docs delivery recorded in the state:
produce that delivery only when the phase is `awaiting_document`, and reuse
the recorded format, template mode, and template reference without asking
again. A Markdown handoff, or the user's own Markdown request, runs in any
phase, `complete` included, and never changes the state.

After native verification and delivery, run `complete-document` with the
verified `.docx` path or native Google Docs URL. Do not report the guided flow
as complete unless that transition succeeds. Never place business content or
document body text in the state file.

## Required Input

Require:

- the validated Project Canvas artefact produced by `project-framing` or an
  equivalent artefact that satisfies the same contract;
- the requested output format when the user does not want native Markdown.

Accept when supplied:

- intended audience and review purpose;
- output language;
- approved additional metadata, such as a confidentiality marking (the
  title, subtitle, version, and version date come from the Canvas header);
- a compatible template, visual identity, or presentation constraints;
- confidentiality, accessibility, or delivery constraints.

Do not require optional presentation information before producing a useful
default document. Never infer missing business content from presentation
instructions.

## Workflow

### 1. Verify the Artefact Boundary

Confirm that the input is a Project Canvas rather than raw project sources or
an unstructured request. It opens with its document header (H1, header
table, reference documents, version history), preamble, and ten-part list,
and represents or explicitly qualifies all ten numbered business sections:

1. Business Context;
2. Objectives and Expected Value;
3. Project Stakeholders;
4. Users;
5. Functional Scope;
6. Technical Constraints;
7. Risks;
8. Decisions;
9. Questions;
10. Success Criteria.

When the Canvas has no document header, do not invent a title, subtitle,
version, date, or source list: return to `project-framing`, which adds the
header with the values supplied by the user. Never ask for or create a
version yourself.

Reproduce the opening, the numbered H2 and H3 headings, the paragraphs, and
the tables as written. A Canvas contains no readiness block; do not add one,
even when a readiness assessment was given in the framing delivery message.

Treat a separately supplied audit, source index, or traceability report as a
different artefact. Do not merge it into the Project Canvas document unless
the user explicitly requests a combined document and confirms that broader
documentary scope.

If material content is absent, contradictory, or unresolved but correctly
labelled, keep it that way. If the input is not a valid Canvas, do not repair
it through documentary editing. Request a corrected artefact or route the
business work to `project-framing`.

### 2. Resolve the Documentary Request

Use native Markdown when no output format is requested. Otherwise produce,
from the Markdown document:

- Microsoft Word (`.docx`) or native Google Docs, implemented in this skill;
- a format supplied by the user, or a format defined by another skill the
  user names for the layout, as the shared rule describes.

Use the requested language. When none is requested, preserve the Canvas
language. Do not silently translate project-specific Domain Terms.

Use a supplied template only after confirming that it can represent the
opening, every required section and subsection, explicit gap, Decision,
question, mandatory table with all its columns, and source reference. Treat blank template fields as
presentation slots, not permission to invent content.

When no template is supplied, apply the default structure in
[document structure](references/document-structure.md).

A template choice may already have been captured by `project-design` or
`project-framing`. Reuse it without asking again. Otherwise, for Word or Google
Docs, ask whether the user wants to supply a local template, a Google Drive
template link, or use the default professional structure.

### 3. Build a Content-Preservation Map

Before formatting, map every material Canvas element to one document
location. Preserve:

- the document header of the shared
  [Document Header Contract](../../shared/document-header/README.md): title,
  subtitle, version, and version date on the cover page; the reference
  documents and version history tables on page 2, under the heading
  « Sources et versions », with every row and cell unchanged;
- the preamble and the ten-part list, which are Canvas content;
- section and subsection numbering, membership, and logical relationships;
- Existing, Target, and Transition perspective where material;
- divergent figures shown with their origin;
- Decisions, including an empty Decisions table under its italic note,
  separately from options and proposals;
- Risks separately from confirmed Issues;
- the 5.1 module list, the paragraphs before the 5.2 and 5.3 tables, the MVP
  EPIC rows, and the Outside MVP EPIC rows; a feature-level Canvas written
  before `project-framing` 0.19 is rendered as supplied, with its own
  columns;
- every cell of the Source column and every `(§x p.y)` or `(question N)`
  reference, verbatim;
- every cell of a column the user added, unchanged, including empty cells;
- question numbers, Application and Module cells, and answers.

Also map every planned non-structural sentence in the document back to exact
Canvas content or explicit user-supplied document metadata. Structural labels
are limited to the header values, the « Sources et versions » heading, and
the numbered section and subsection headings of the Canvas. The subtitle is
the Sous-titre value of the header; do not derive any other subtitle, tagline, executive summary, open-question
count, traceability summary, approval statement, or other narrative adornment
from the Canvas, even when the derivation would be factually correct.

Reorder content only to improve documentary readability. Do not summarize,
merge, deduplicate, shorten, or rewrite when doing so could change meaning,
authority, status, qualification, or traceability.

### 4. Compose the Document

Apply the rules in [document structure](references/document-structure.md).

Use the Canvas headings with their numbering. Reproduce the Canvas tables
exactly, with all their columns and rows, and keep prose as prose: do not
convert paragraphs into tables or tables into prose. Never write in a
column the user added.

Keep the document concise and stakeholder-facing, but preserve every material
Canvas statement. Include only metadata supplied by the artefact or user.
The version and its date are those of the Canvas header, reproduced
unchanged. Never invent an author, sponsor, owner, version, approval status,
date, classification, or review decision.

Do not add a summary or introductory sentence merely to improve presentation.
Apart from the header values and structural headings, every piece of body text must be mapped from the validated Canvas or explicitly supplied by
the user for this document.

Never build a version difference table, and never change one. Only a table handed over by
the business skill (the one `project-framing` proposed and the user accepted)
or supplied by the user is written, as given, with its columns and cells
unchanged: after the business content of the ten parts, in a section
« Différences V<N-1> – V<N> » (bold in Markdown, red `#C00000` in Word or
Google Docs), or in the separate file `documents/project-canvas/` the user
asked for. A difference table found inside the Canvas is not rendered from
there: return to `project-framing`, which reports it and proposes moving it.

### 5. Produce the Requested Format

Follow [format guidance](references/format-guidance.md).

For external formats, use the platform's available native document tooling.
Do not simulate a Word or Google Docs delivery with renamed Markdown, HTML, a
plain-text approximation, or an unverified upload.

If the requested external format cannot be created in the active environment,
state the limitation and offer the validated Markdown document. Do not claim
that the requested format was produced.

### 6. Verify Content and Presentation

Use the runtime [quality checklist](references/quality-checklist.md).

Compare the finished document with the input artefact and confirm that every
material element appears exactly once or through an explicit cross-reference.
Perform the reverse check as well: every non-structural sentence in the
finished document must map to Canvas content or explicit user-supplied
metadata. Remove any derived subtitle, summary, count, traceability statement,
or audit content that fails this reverse mapping.
For Word, render and inspect every page. For Google Docs, read back the native
document structure and inspect the visible result when the platform permits.

Correct documentary defects only. Return business-content defects to
`project-framing`; never fix them silently in the document.

### 7. Deliver

Deliver the Markdown content, Word file, or Google Docs link requested by the
user. State:

- the produced format;
- whether the default structure or a supplied template was used;
- the document-validation result;
- any unresolved documentary limitation.

For Markdown delivery, report the `documents/project-canvas/` relative path when the
file was saved. For external delivery, report any durable companion Markdown
path only when such a file was actually generated.

Do not present the document as business-approved merely because its
formatting passed validation.

For the Word or Google Docs delivery of a guided workflow, record the verified
delivery with the state-machine command before reporting completion; a
Markdown delivery records nothing in the workflow state (its fingerprints still
go through `document_state.py record`). If the command rejects the
file or URL, keep the phase `awaiting_document` and correct the delivery or
report the blocker.

## Project Memory

Apply the [project memory rules](../../shared/quality-rules/README.md#project-memory). Before starting, read
`.project-design/memory/memoire.md` when it exists and is not already loaded,
and check `.project-design/memory/decisions.md` before relying on a decision.
When a fact of the memory differs from the sources, the artefacts, or the
native memory, the project memory prevails: report the gap to the user instead
of settling it silently. Apply the deliverable writing rules of its section `Règles de rédaction des livrables` (`Deliverable writing rules`) only to presentation choices; they never add, remove, or change business content. Never write the memory yourself: at the end of
the task, propose in the delivery message a journal entry and, for each
authoritative choice made, a decision entry with its decider and source, then
suggest the `project-memory` log-session mode to record them after the user's
validation.

## Boundaries

- Do not analyze raw project sources or perform project framing.
- Do not add, remove, reinterpret, approve, reject, prioritize, or resolve
  business or technical knowledge.
- Do not change a Decision, Assumption, Option, Risk, Issue, Requirement,
  Scope position, success criterion, question, status, or traceability basis.
- Do not create missing content to fill a document or template.
- Do not merge a separate audit or traceability artefact into the Canvas
  document without an explicit request for that combined scope.
- Do not hide uncertainty, divergent figures, `To be defined` gaps, open
  questions, or source references for visual simplicity.
- Do not write, change, or clear a value in a column the user added.
- Do not add a readiness block, appendix, or summary after section 10.
- Do not modify the Canonical Domain Model, Knowledge Model, Project Model, or
  Project Canvas business contract.
- Do not depend on development-only resources.
- Remain independently callable without the `project-design` orchestrator.

## References

- [Shared Document Model](../../shared/document-model/README.md)
- [Document Header Contract](../../shared/document-header/README.md)
- [Document structure](references/document-structure.md)
- [Format guidance](references/format-guidance.md)
- [Runtime quality checklist](references/quality-checklist.md)
- [Project Canvas business contract](../project-framing/references/project-canvas.md)
- [Asset conventions](../../shared/assets/README.md)
- [Shared quality rules](../../shared/quality-rules/README.md)
- [Terminology](../../shared/terminology/README.md)
