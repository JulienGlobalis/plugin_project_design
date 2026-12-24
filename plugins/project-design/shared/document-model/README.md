# Shared Document Model

- Version: 0.2
- Status: Defined
- Scope: Common contract for documentary restitution

## Purpose

The Shared Document Model defines the discipline-neutral contract between a
business artefact and its documentary representations. It is the common
foundation for every `document-<discipline>` skill.

The model establishes responsibilities and invariants only. It does not define
a business methodology, a discipline-specific artefact structure, a document
template, an executable generator, a storage model, or a platform integration.

## Core Flow

```text
Business artefact
        |
        v
Document skill
        |
        v
Document
```

This flow is one-way. A document skill transforms an existing business
artefact into a documentary representation. It does not create or revise the
business artefact.

After each validated step, including the step-by-step drafting of the
functional design, the business skill hands the artefact over to its document
skill, which updates the Markdown document without asking; the document then
shows the parts still marked « À rédiger », like the working file. The other
formats are chosen per deliverable and kept up to date with the Markdown (see
[Document Family and Carrying Back Changes](#document-family-and-carrying-back-changes)).
A business skill records the chosen formats but never produces or reads a
document format: it only hands over. In a project not migrated, the 1.0.0
behaviour applies: documents are produced only on request and no fingerprint
is kept.

## Business Artefact

### Definition

A business artefact is the structured, versionable, format-neutral result of
a business skill. It represents project knowledge for a declared scope and
baseline independently of any document format or page layout.

Examples include:

- Project Canvas;
- Functional Design;
- Product Backlog.

### Responsibilities

The business artefact owns:

- the project meaning and discipline-specific structure;
- the distinction between established, provisional, and unresolved content;
- Decisions, contradictions, questions, and other knowledge states;
- relationships and useful traceability to normalized project information,
  extracted knowledge, and sources;
- the business validation state and readiness for downstream use, whether
  stated in the artefact or in its delivery message.

It does not own typography, branding, pagination, office-file behavior, or any
other presentation concern.

### Producer and Lifecycle

The corresponding business skill produces and revises the artefact. For
example, `project-framing` produces the Project Canvas. A document skill is
never its producer or owner.

An artefact may be drafted, reviewed, validated, revised from new or corrected
evidence, or superseded by a later baseline. Every material revision remains
under the business skill's rules and authority. Formatting a document,
approving its appearance, or converting it to another format does not change
the artefact lifecycle or silently validate its business content.

When stakeholders amend or approve information through a document review,
that feedback must return through the applicable evidence and business-skill
workflow before it becomes a revised business artefact. The document skill
must not apply the business change itself.

## Document

### Definition

A document is a human-facing representation of one business artefact for
reading, distribution, validation, and sharing.

A document may improve navigation and presentation, but it does not become
the business source of truth. The business artefact remains authoritative for
its meaning, structure, status, Decisions, contradictions, questions, and
traceability.

### Documentary Lifecycle

A document is generated from an identified artefact baseline. It may be
rendered, inspected, distributed, reviewed, or regenerated in another format.
A changed artefact requires a newly generated or explicitly revised document;
documentary edits must never become an untracked substitute for an artefact
revision.

Corrections limited to layout, styling, navigation, or faithful formatting
remain documentary changes. Any correction that changes business meaning is a
business-content issue and must be returned to the producing business skill.

## Documentary Generation

A document skill may:

- map artefact elements to document locations;
- apply a readable document structure without changing the business
  structure;
- apply presentation rules or a compatible template;
- produce the requested supported format;
- verify content preservation and the native result.

A document skill must never:

- modify, complete, reinterpret, approve, or reject business content;
- create new project knowledge;
- resolve a contradiction or an Open Question;
- make or alter a Decision;
- conceal uncertainty, status, authority, or non-readiness;
- repair an invalid artefact through documentary editing.

Reordering, summarizing, deduplicating, or rewriting is permitted only when it
preserves meaning, authority, qualification, structure, and traceability.

## Document Formats

A document format is a delivery support, never a semantic layer. Examples
include:

- Markdown;
- Microsoft Word;
- Google Docs;
- Google Sheets;
- Microsoft Excel;
- PDF.

Markdown is the native format of the plugin and the first document every
document skill writes (see
[Markdown First and Complete Document](#markdown-first-and-complete-document)).
Each document skill declares the additional formats it actually supports; a
format listed here is not by itself an implemented capability.

Changing format must not change business content. External formats may require
a compatible user-supplied template and native platform tooling. A document
skill must not claim an external format unless the actual native result was
created and verified. If the requested format is unavailable, it must state
the limitation and may offer a validated Markdown representation.

## Markdown First and Complete Document

Every document skill applies these two rules, whatever the format requested.

**Markdown first.** The document skill always writes the Markdown document
first, as `documents/<deliverable>/<deliverable>.md`, in the folder of its
deliverable, where every other format of the same document is written too;
only the document skills write in `documents/`. In a project not migrated
yet, the 1.0.0 path `_project-design/documents/<deliverable>.md` still
applies. The Markdown document defines the content of the document and is the
reference for any other format. Another format is produced from it in one of
three ways only:

1. a format the document skill itself declares as implemented; the other
   formats wait for a future version of the skill;
2. a format supplied by the user, for example a template file, applied only
   when the platform can produce and verify the result;
3. a format defined by another skill that the user names for the layout: the
   document skill hands it the Markdown document with the instruction to
   change the presentation only, never a word, then compares the text of the
   result with the Markdown document before delivering it.

When none of the three is possible, the document skill states the limitation
and delivers the Markdown document.

**Complete by default.** The document holds every piece of information of
the artefact: nothing is left out, summarized, or merged by default. Asking
the user which parts to keep is a future evolution. Only a view the user
requests explicitly, such as a client version, leaves out what that view is
defined to leave out. The document is a starting point: the user may then
edit it as they wish. The artefact remains the source of truth. Before a
later rendering replaces the document, the document skill compares it with
the fingerprints recorded at the previous rendering in
`.project-design/documents.json`: a document edited by hand is never
overwritten without the user's agreement, and the edit can be carried into
the artefact by its business skill; values typed in the backlog document are
first brought back by `product-backlog`. A replaced document keeps its
previous state in the Git history. The family of documents, its regeneration,
and the carrying back of an edit are defined in
[Document Family and Carrying Back Changes](#document-family-and-carrying-back-changes).

## Document Family and Carrying Back Changes

This section (« Famille de documents et report des modifications ») is the
single reference for the family of documents of a deliverable, its
regeneration, the detection of hand edits, and the way an edit is carried back
into the artefact without the document skill ever writing the working file.
Each deliverable (`project-canvas`, `functional-design`, `product-backlog`)
has one hidden working file, written only by its business skill, and one
family of documents in `documents/<deliverable>/`, written only by its document
skill.

### Family

The family of a deliverable is the set of the documents produced for it: the
Markdown document of `documents/<deliverable>/` and every format chosen for
it. Markdown is always produced and always comes first; a format is a member
of the family under one name: `markdown`, `docx`, `google-docs`, `xlsx` or
`google-sheets`. For the backlog, a spreadsheet holds by default the detailed
view (the EPIC and User Stories tabs, after the « Cartouche » tab); another
view requested in the same file is part of the family.
The client version of the backlog is not a family member: it is a delivery,
produced only on request, never regenerated automatically, and an edit made
in it is not carried back.

The neutral presentation is the default structure of every document skill: a
cover page (title, subtitle, version, date), a « Sources et versions » page
with the two header tables, then the content in the order of the Markdown; no
colour except the marked words of a difference table; for a spreadsheet, the
« Cartouche » tab, one tab per view, a frozen and filterable header row and no
merged cell.

Each member is recorded in `.project-design/documents.json` (one record per
format, through `document_state.py`), with its location (path or link), the
fingerprint of the working file, and the fingerprint of the document (local
file) or its revision marker (Google document). A snapshot of its content as
generated is kept in `.project-design/snapshots/<deliverable>/<member>.md`:
the content extracted by the same reader used later to read the member (the
Markdown as written; Word through its text; Excel and Google Sheets as one
Markdown table per tab; Google Docs as the Markdown its connector returns).
The snapshot is the reference for what the user changed, even when the working
file has evolved since. `document_state.py set-formats --deliverable <d>
--formats none|docx|google-docs|xlsx|google-sheets|<list>` records the
formats chosen besides the Markdown. No file or Google document is ever
deleted: a removed format only stops being updated. Its member stays recorded
as inactive, and its file or Google document is left untouched.

### Regeneration

At each regeneration decided by a validated step,
the whole family is regenerated, not only the Markdown. Before regenerating any member, the
document skill checks the whole family (see below). If an edit has not been
dealt with, it stops and hands over to the carrying back; nothing is
regenerated until the edit is dealt with. A refused difference counts as dealt
with: a refused difference blocks only its own member, never the rest of the
family (see "Carrying Back an Edit").

- Google Docs and Google Sheets are always updated in place (same file, same
  link, same sharing).
- Excel is updated in place when possible (values rewritten in the existing
  workbook, formatting kept); otherwise it is regenerated with the warning
  below.
- Word is regenerated. If it was modified since its generation, even in its
  formatting only, the skill warns first:
  « ta mise en forme sera perdue, on continue ? ». If the user refuses, the Word stays as it is and is reported
  as stale until the user decides.

There is one document per format, always up to date: no frozen copy is created
at a new version, because the deliverable evolves. To freeze a state, the user
may export a PDF, outside the plugin. At a new version, only the name follows
the header contract (`<Titre> – <Sous-titre> – v<M.m>`): the Google document is
renamed (same link); the Word or Excel file is renamed with
`document_state.py rename --deliverable <d> --member <m> --to <name>
--confirmed`, which records its new path. For a difference table, the version
N-1 is read as the header contract provides, from the delivered version (Git
commit or tag, or Google revision history), otherwise asked.

`document_content.py verify-docx --markdown <md> --docx <docx>` verifies that
every paragraph and cell of the Markdown is in the Word, in the same order. A
Google document is read back through its connector. A member recorded after
being written goes through `document_state.py record --deliverable <d>
--member <m> [--location <l>] [--revision <r>] [--content <path>|-]`; a
Google member needs its link and the content read back by its connector.

### Finding Hand Edits

`document_state.py check --deliverable <d>` (or `check-all`) gives the status
of each member: `stale` (older than the working file), `edited` (changed by
hand since its record; for the backlog Markdown, the values typed in the user
columns are pending values, not edits), `refused`, `exists`, and `unadopted`
(Word or Excel files of `documents/<d>/` that no member records, and, for the
Canvas, a Google Docs link recorded only in the guided state).

- Local files (Markdown, Word, Excel): the `UserPromptSubmit` hook compares
  the fingerprints at each message and reports a member that is stale or
  edited, without reading its content: it never opens a Word or Excel file.
  Skills run the same check when they start, in case the hook is not active
  (Codex).
- Google Docs and Google Sheets: when a skill of the plugin that touches the
  deliverable starts, and before any regeneration, the skill compares the
  current revision with the recorded one through the connector. Without a
  connector, it says so and does not regenerate that document. For a Google member
  the revision marker is optional: the connectors do not always give one (Docs gives a
  `revisionId`; Sheets gives the last revision or modified time of the Drive
  file). When the marker changed or was never recorded, the skill reads the
  content through the connector and compares it with the snapshot
  (`document_state.py diff --google-docs` / `--google-sheets`); it never
  concludes that nothing changed from a missing marker.

A changed fingerprint is not enough: the document skill extracts the content
of the member and compares it with its snapshot. Only a difference of content
is an edit to carry back. A difference of formatting only is not carried back;
it counts only for the Word warning. `document_state.py diff --deliverable <d>
[--google-docs <path>|-] [--google-sheets <path>|-]` gives the differences of
each changed member against its snapshot and `elements`, the differences
merged across members, with `conflict` when two members (or two tabs) hold
different values for the same element and `all_values` listing every value;
for the backlog, each difference carries its owner (see below).

### Carrying Back an Edit

1. The document skill extracts the differences and presents them by element:
   `Élément | Dans <document> | Dans le fichier de travail`. For the backlog,
   the element is the identifier and the column; for a written document, the
   section and the passage. A backlog difference outside the ID-keyed rows
   (the header, « Paramètres », prose, a row without an ID, a table or tab
   present on one side only) is shown by its section and passage too.
2. The user accepts or refuses each difference (a block agreement is
   possible).
3. Once the user has decided, the owning business skill writes the accepted differences
   into the working file, under its usual rules: a trace in the change history (type
   `Correction` or `Clarification`), stable identifiers, the user's reserved
   columns (Effort, Value, Priority, added columns) taken over as typed by the
   user. The document skill never writes the working file.
   - `project-framing` owns the Canvas. A frozen Canvas changes only on the
     user's express request; otherwise the difference is refused and the skill
     says so.
   - `functional-design` owns the Functional Design.
   - For the backlog, each column goes to its owner. `product-backlog` owns
     Vérifié, Effort, Valeur, Priorité, Périmètre and every column the user
     added, and writes them through its existing import, extended to every
     member of the family (Markdown, Excel, Google Sheets). Any other column
     (identifier, application, module, EPIC, description, user story,
     acceptance criterion, additional information, source) goes first to
     `functional-design`, then `product-backlog` resynchronizes the backlog.
     Outside the ID-keyed rows, a row without an ID or a table with an ID
     column present on one side only goes to `functional-design`; the header,
     « Paramètres », prose, and a table or tab without an ID column go to the
     skill that writes the backlog working file (`product-backlog` once its
     takeover marker « Géré par `product-backlog` » is there).
4. The whole family is regenerated and the fingerprints and snapshots are
   updated.

A refused difference blocks only its own member: the document keeps the edit,
is not regenerated, and stays reported as edited by hand, while the other
members of the family are still regenerated.
`document_state.py refuse --deliverable <d> --member <m> [--revision <r>]
--confirmed` records it on that member only, so it blocks that member and not
the whole family until the file changes again or the user accepts it or asks
to cancel the edit (which regenerates the document with the user's agreement).
A Google member stays refused while its connector reports the revision
recorded at the refusal; when the revision has changed, the document skill
reads the content again and shows the new differences.

Two members changed differently: the two versions are shown side by side for
each element concerned and the user chooses. Nothing is overwritten without
the user's choice.

When an accepted difference touches an element present in another deliverable
(a user story renamed in the backlog and in the Functional Design, an EPIC of
the Canvas), the skill reports it and proposes carrying it back through the
business skill that owns that other deliverable, which applies its own rules.
A frozen Canvas is never touched without an express request.

### Projects Created before 2.1.0

A Word, Excel, or Google document produced before 2.1.0 has no fingerprint and
no snapshot: it is never regenerated on its own initiative. When the owning
business skill first starts, the plugin reports it and proposes adopting it
into the family. Before the adoption, the skill asks whether the file holds
edits to carry back and, if so, compares them with the working file as in
"Carrying Back an Edit"; `document_content.py diff-files --deliverable <d>
--base <file> --current <file>` compares two files of the same kind, the
document and a fresh rendering. Without agreement, the file stays as it is and
is reported once per conversation. For a deliverable whose creation step is
past (functional design, backlog), the question of formats is asked once, when
its owning skill next starts, then recorded. The Canvas choice already
recorded in the guided state is taken over as is into `documents.json`.

## Templates

A template is a presentation constraint applied to a document. It may change:

- visual presentation and styles;
- headers and footers;
- logos and colors;
- pagination;
- tables of contents;
- annex presentation.

A template must never change:

- business meaning or discipline-specific structure;
- Decisions or their authority;
- contradictions or unresolved questions;
- knowledge or normalization statuses;
- lifecycle perspectives;
- traceability.

Blank fields are presentation slots, not permission to invent content. A
template is compatible only when it can represent every material artefact
element and qualification. If it cannot, the document skill must reject it,
request an authorized adaptation, or use a compatible default structure; it
must not omit or distort business content to fit the template.

## Traceability and Content Preservation

Every generated document must preserve the useful traceability carried by its
business artefact, including:

- Decisions and their known authority;
- questions and their classification;
- contradictions and opposing positions;
- material statuses and lifecycle perspectives;
- references needed for review or audit;
- readiness qualifications and explicit gaps.

Before generation, the document skill creates a content-preservation mapping
between material artefact elements and document locations. After generation,
it compares the result with that mapping. Every material element must appear
once or through an explicit cross-reference.

Traceability must survive format conversion. A visual simplification, template
limitation, cell layout, pagination rule, or export constraint never justifies
dropping a reference or qualification.

## Common Contract for Document Skills

Every `document-<discipline>` skill:

- consumes one validated business artefact governed by its corresponding
  business skill;
- produces one document representing that artefact, written first in
  Markdown and complete by default;
- writes only in the folder of its deliverable, `documents/<deliverable>/`,
  and never overwrites a document edited by hand without the user's
  agreement;
- declares its supported formats and format-specific verification;
- applies only documentary structure, presentation, compatible templates,
  format generation, and document-level quality control;
- preserves all material meaning, status, Decisions, contradictions,
  questions, readiness, and traceability;
- reproduces the artefact header, unchanged, on the cover page and on a
  « Sources et versions » page, as defined by the
  [Document Header Contract](../document-header/README.md);
- reports business-content defects to the corresponding business skill;
- never produces a new business artefact;
- never replaces the business skill;
- never becomes the owner or source of project knowledge;
- remains independently callable without global orchestration.

Discipline-specific document skills may add stricter structure, formatting,
template-compatibility, and verification rules. They may not weaken or
redefine this common contract.

## Dependency Boundary

The dependency direction is:

```text
Shared Document Model
        ^
        |
Document skills
```

This model may use the shared terminology, project-model, asset, and quality
contracts. It does not depend on a particular business discipline, artefact,
or document skill. Document skills reference this model and their applicable
business-artefact contract. This one-way dependency prevents competing models
and circular documentary architecture.

## Related Shared Contracts

- [Minimal Normalized Project Model](../project-model/README.md)
- [Shared quality rules](../quality-rules/README.md)
- [Document Header Contract](../document-header/README.md)
- [Shared assets](../assets/README.md)
- [Shared terminology](../terminology/README.md)
