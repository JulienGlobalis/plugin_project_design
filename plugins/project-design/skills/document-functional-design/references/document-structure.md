# Functional Design Document Structure

This is a documentary mapping of the Functional Design artefact, not a second
business contract: the artefact already carries its structure, and the
document reproduces it whole.

## Word and Google Docs Layout

Neutral presentation, built from the Markdown document: a cover page (title,
subtitle, version, date), a « Sources et versions » page with the two header
tables, then the whole artefact in the order of the Markdown. H2 and H3 are
headings, tables are tables, lists are lists. No colour except the marked words
of a difference table.

## Native Markdown Layout

The document `documents/functional-design/functional-design.md` is the artefact `.project-design/functional-design.md`, copied as a file, with one
line added:

1. the H1 and the header table (Titre, Sous-titre, Version, Date de la
   version), which stand for the cover page;
2. the inserted unnumbered heading `## Sources et versions` (EN: `## Sources
   and versions`), followed by one blank line;
3. the « Documents de référence » label and table, then the « Versions
   successives » label and table, as written in the artefact;
4. everything that follows in the artefact, in its order: « Contrôles de
   l'artefact » with the « Points en attente » and the change history, the
   numbered sections 1 to 4, and their subsections;
5. only when the user supplies a version difference table, the section
   « ## Différences V<N-1> – V<N> » (EN: `## Differences V<N-1> – V<N>`),
   appended after the business content, at the very end.

Insert the heading immediately above the line `**Documents de référence**`
(EN: `**Reference documents**`), in the artefact language. Insert nothing
else, apart from a supplied difference section at the end.

## Kept As Written

Nothing is left out in this version:

- the artefact controls, the resumption point, and the change history;
- the « Points en attente » and the questions still open;
- the statuses « Validé », « À confirmer », and « À décider »;
- the parts still marked « À rédiger »;
- the features marked « (retirée) »;
- the « Proposition (sans source projet) : » labels;
- the identifiers (US, PRC, RG, MSG, and others) and every reference to a
  source document, by its full name.

## Not Added

No table of contents, summary, readiness assessment, question count,
approval statement, confidentiality marking, or other narrative is added,
unless the user supplies it explicitly as document metadata. The readiness
for the next steps stays in the delivery message of `functional-design`.

## Version Difference Table

The document never builds a version difference table. It writes only a table handed over by the business skill (the one `functional-design` proposed and the user accepted) or supplied by the user, after the business content (or in a separate file of `documents/functional-design/` when the user asked for one), with its columns, cells, and bold marks
unchanged. A difference table found inside the artefact is not rendered from
there: return to `functional-design`, which reports it and proposes moving it
to a separate file.
