# Document Functional Design Quality Checklist

Verify every item before delivery.

## Input and Boundary

- The input is the Functional Design artefact
  `.project-design/functional-design.md`, opening with its document header.
- A missing header was returned to `functional-design`, never invented.
- The artefact and `.project-design/product-backlog.md` were not modified.

## Content Preservation

- The check of `document_state.py` was run before writing (`edited`, `registered`); no hand edit was overwritten without the user's agreement, and the fingerprints were recorded afterwards.
- The Markdown document `documents/functional-design/functional-design.md` was written
  first and holds every piece of information of the artefact; any other
  format was produced from it.
- The document was built by file copy, not by retyping.
- `diff` between the artefact and the document shows only the inserted
  heading « Sources et versions » and its blank line, plus the appended
  « Différences V<N-1> – V<N> » section when one was supplied.
- A version difference table written in a separate file of `documents/functional-design/` is the table as given, and the document itself holds no section for it.
- A version difference table appears only when handed over by the business skill or supplied by the user, never built by the document and never taken from the artefact; it comes last,
  after the business content, with its cells and bold marks unchanged.
- The header table, the « Documents de référence » table, and the
  « Versions successives » table keep every row and cell; no version or date
  was created or changed.
- The controls, the change history, the « Points en attente », the parts « À
  rédiger », and the withdrawn features are present as written.

## Presentation

- Headings are in the artefact order and their numbering is unchanged.
- Every table keeps its delimiter row and the same number of columns on each
  row.
- Local links resolve from `documents/functional-design/`, or the broken link
  is reported to `functional-design` as an artefact defect.
- Nothing was added after section 4 except a supplied « Différences
  V<N-1> – V<N> » section: no readiness block, summary, or appendix.

## Word and Google Docs

- The whole family was checked before writing (`document_state.py diff`); no
  untreated difference was overwritten, and a refused difference left only its
  own member as it was.
- A Word file was verified with `document_content.py verify-docx` (every
  paragraph and cell of the Markdown, in the same order); a Google Docs was
  read back through its connector; each member was recorded.
- Both follow the neutral presentation: cover page, « Sources et versions »
  page, content in Markdown order, A4 (landscape for a table of more than eight
  columns), internal links kept when the format allows, nothing removed.

## Delivery Status

Classify the result as `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`. A
documentary check never implies business approval of the Functional Design.
