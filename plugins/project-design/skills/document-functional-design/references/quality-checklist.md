# Document Functional Design Quality Checklist

Verify every item before delivery.

## Input and Boundary

- The input is the Functional Design artefact
  `_project-design/functional-design.md`, opening with its document header.
- A missing header was returned to `functional-design`, never invented.
- The artefact and `_project-design/product-backlog.md` were not modified.

## Content Preservation

- The Markdown document `_project-design/documents/functional-design.md` was written
  first and holds every piece of information of the artefact; any other
  format was produced from it.
- The document was built by file copy, not by retyping.
- `diff` between the artefact and the document shows only the inserted
  heading « Sources et versions » and its blank line, plus the appended
  « Différences V<N-1> – V<N> » section when one was supplied.
- A version difference table appears only when supplied by the user, never
  built by the document and never taken from the artefact; it comes last,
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
- Local links resolve from `_project-design/documents/`, or the broken link
  is reported to `functional-design` as an artefact defect.
- Nothing was added after section 4 except a supplied « Différences
  V<N-1> – V<N> » section: no readiness block, summary, or appendix.

## Delivery Status

Classify the result as `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`. A
documentary check never implies business approval of the Functional Design.
