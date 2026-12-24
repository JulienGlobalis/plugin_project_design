# Project Canvas Document Structure

Use this default structure (the neutral presentation) unless a template recorded
before 2.1.0 in a guided state applies.
This is a documentary mapping of the validated Canvas, not a second business
contract: the Canvas already carries its structure, and the document
reproduces it.

## Cover Page and Sources and Versions

Reproduce the Canvas document header as defined by the shared
[Document Header Contract](../../../shared/document-header/README.md#documentary-restitution),
without changing any value:

- **cover page:** the Titre, Sous-titre, Version, and Date de la version
  values of the header table (`Aucune version transmise` stays as written);
- **page 2**, under the heading « Sources et versions » (EN: `Sources and
  versions`): the « Documents de référence » table, then the « Versions
  successives » table, with the same columns, rows, order, and cells; an
  empty version history keeps its header row.

The header is taken from the Canvas only. Never ask for, create, or change a
version or a date in the document. When the Canvas has no header, return to
`project-framing` instead of inventing one.

## Opening

After the « Sources et versions » page, reproduce, verbatim and in this order:

- the Canvas preamble;
- the Canvas list of the ten parts.

Add other supplied document metadata only when the user explicitly provides
it, such as a review context or a confidentiality marking. Omit unsupported
metadata rather than displaying invented placeholders.

Do not add another subtitle, tagline, executive summary, open-question count,
traceability summary, approval statement, or other introductory narrative
beyond the Canvas opening unless the user explicitly supplies it as document
metadata. Do not synthesize such text from otherwise accurate Canvas content.

## Required Sections

Represent the ten Canvas sections with their numbered headings and their
numbered subsections, as written in the Canvas:

1. Business Context, with its subsections;
2. Objectives and Expected Value;
3. Project Stakeholders, with its bold group labels;
4. Users, with 4.1 Populations and the following subsections;
5. Functional Scope: 5.1 Module list, 5.2 MVP, 5.3 Outside MVP;
6. Technical Constraints: 6.1 to 6.4, with their bold themes and blocks;
7. Risks;
8. Decisions;
9. Questions;
10. Success Criteria.

Keep explicit `To be defined` gaps in their section. Keep the paragraphs that
precede the 5.2 and 5.3 tables before those tables. The document ends with
section 10 and its optional line on quantitative indicators.

## Mandatory Tables

The Canvas tables are mandatory business content. Reproduce each with the
same columns, rows, order, and cell content:

- 4.1 `Population | Volume cible indicatif | Usage principal`;
- 5.1 `Application | Module`;
- 5.2 and 5.3 `Application | Module | EPIC | Description succincte | Source`,
  one row per EPIC (a feature-level Canvas keeps its own columns);
- 7 `Risque | Impact | Solution`;
- 8 `Thème | Décision`, including an empty table under its italic note;
- 9 `N° | Application | Module | Question | Réponses apportées`.

Use the English or other-language column labels written in the Canvas. Never
add, remove, merge, or reorder a column. Never split a table into lists or
repeated subsections. Reproduce a column the user added as it is, including
empty cells; never write in it.

## Source References

The Canvas carries its traceability in the Source column, in `(<document>,
§x p.y)` references in prose, and in `(question N)` pointers, naming each
document by its full name. Reproduce them verbatim
in place. Do not move them to footnotes, endnotes, or a final traceability
section, and do not add a second traceability layer.

When traceability belongs to a separate audit artefact rather than the Canvas,
do not add it to this document unless the user explicitly requests a combined
document.

## No Readiness Block

The Canvas contains no downstream-readiness block. Do not add one after
section 10, even when a readiness assessment exists in the framing delivery
message.

## Version Difference Table

The document never builds a version difference table. It renders only a table
handed over by the business skill (the one `project-framing` proposed and the
user accepted) or supplied by the user, after the business content of the ten
parts, in a last section « Différences V<N-1> – V<N> » (or in the separate
file of `documents/project-canvas/` the user asked for), with its
`Élément | V<N-1> | V<N>` columns and cells unchanged. A difference table found inside the Canvas is not rendered
from there: return to `project-framing`.

## Presentation Hierarchy

Use one document title, one heading level for the ten numbered sections, and
the next level for the numbered subsections. Keep heading levels sequential
and the Canvas numbering unchanged.

Use restrained emphasis. Keep the Canvas bold group labels and the italic
note of section 8. Do not use color as the only carrier of meaning. Keep
repeated labels and table columns consistent throughout the document.
