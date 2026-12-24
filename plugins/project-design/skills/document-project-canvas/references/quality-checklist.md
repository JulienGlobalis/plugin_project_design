# Document Project Canvas Runtime Quality Checklist

Verify every applicable item before delivery.

## Input and Boundary

- The input is a validated Project Canvas artefact, not raw project sources.
- The Canvas opens with its document header; the document skill did not
  invent a missing header.
- The Canvas opening and all ten numbered sections are present or explicitly
  qualified.
- Documentary work has not repaired, enriched, or re-decided business content.

## Content Preservation

- The Markdown document `documents/project-canvas/project-canvas.md` was written
  first and holds every piece of information of the artefact; any other
  format was produced from it.
- The cover page shows the title, subtitle, version, and version date of the
  Canvas header, unchanged.
- Page 2, titled « Sources et versions », holds the « Documents de
  référence » and « Versions successives » tables with every row and cell of
  the Canvas; no version or date was created or changed.
- The check of `document_state.py` was run before writing (`edited`, `registered`);
  no hand edit was overwritten without the user's agreement, and the
  fingerprints were recorded afterwards.
- The Canvas H1, preamble, and ten-part list are reproduced verbatim.
- Section and subsection numbering is unchanged.
- Every material Canvas statement appears once or through an explicit
  cross-reference.
- Meaning, lifecycle perspective, authority, and qualification are unchanged.
- Divergent figures remain shown with their origin.
- Stakeholders remain distinct from users.
- The 5.1 module list, the paragraphs before the 5.2 and 5.3 tables, the MVP
  rows, and the Outside MVP rows remain distinct and complete.
- The 5.2 and 5.3 tables keep their columns (six in an EPIC-level Canvas), and the Questions table its
  five columns, with every row and cell.
- Every Source cell and every prose or `(question N)` reference is
  identical to the Canvas.
- The « Documents de référence » table keeps its `Document | Description du
  document | Date` columns and cells; no path, link, or abbreviation was
  added.
- A version difference table appears only when handed over by the business
  skill or supplied by the user, never
  built by the document and never taken from the Canvas; it comes last, after
  the business content, in a section « Différences V<N-1> – V<N> », and keeps
  its `Élément | V<N-1> | V<N>` columns and cells; only the words marked in
  its Markdown version are marked, in bold in Markdown and in red in Word or
  Google Docs.
- A column the user added is unchanged, including empty cells; nothing was
  written in it.
- Decisions remain distinct from options and proposals; an empty Decisions
  table keeps its italic note.
- Risks remain distinct from confirmed Issues.
- Question numbers and answers are unchanged.
- Success criteria contain no invented baseline, measure, or target.
- No readiness block, appendix, or summary follows section 10.

## Documentary Quality

- The title and subtitle are the header values, and added metadata contains
  only information explicitly supplied by the user.
- No other subtitle, summary, question count, traceability statement, approval
  statement, or other derived narrative appears unless it was supplied in the
  Canvas or explicitly by the user.
- Every non-structural sentence maps back to exact Canvas content or explicit
  user-supplied document metadata.
- Separate audit or traceability artefacts have not been merged without an
  explicit request for a combined document.
- Heading hierarchy is complete, sequential, and consistent.
- Tables remain readable; multi-line cells keep their bullets and
  sub-bullets.
- Missing information is visible without decorative filler.
- The language and project-specific terminology are preserved correctly.
- A template recorded before 2.1.0 has not introduced stale content or removed a required
  role or column.

## Format Verification

- Markdown syntax, headings, tables, column counts, links, and fences are
  valid when used.
- The whole family was checked before writing (`document_state.py diff`) and each member recorded.
- Word output is a real `.docx` and every rendered page has been inspected.
- Google Docs output is native and has been read back after writing.
- The delivered link or file is the verified output.
- Any unsupported or unverified format limitation is stated explicitly.

## Delivery Status

Classify the document result as `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.
Documentary validation never implies business approval of the Canvas.
