# Project Canvas Format Guidance

## Native Markdown

- Use the Canvas H1 as the single title, followed by the header table, which
  stands for the cover page; then an unnumbered H2 « Sources et versions »
  with the « Documents de référence » and « Versions successives » tables;
  then H2 headings for the ten numbered sections and H3 headings for the
  numbered subsections.
- Reproduce every mandatory Canvas table as a standard Markdown table, even
  when it is wide. Never replace a mandatory table with lists or repeated
  subsections.
- Keep the multi-line cell convention of the Canvas: `<br>` between lines,
  `•` for a bullet, and `&nbsp;&nbsp;◦` for a sub-bullet.
- Keep an empty Decisions table valid: its header and delimiter rows, without
  body rows, under the italic note.
- Keep local or source links intact when they are valid for the delivery
  context.
- In a version difference table, keep the marked words in bold (`**…**`),
  without HTML and without color.
- Check heading order, table delimiters, column counts per row, local links,
  and code-fence balance.

Markdown is the default when the user does not request another format.

## Microsoft Word

The Word file sits in `documents/project-canvas/`, next to the Markdown
document, named after the header contract, `<Titre> – <Sous-titre>[ – v<M.m>].docx`.
An existing `project-canvas.docx` keeps its name until the next new version renames it.

- Produce a real `.docx` file with semantic title, heading, paragraph, list,
  and table styles.
- Page 1 is a cover page holding the title, the subtitle, the version, and
  the version date of the Canvas header; page 2, titled « Sources et
  versions », holds the « Documents de référence » and « Versions
  successives » tables; the preamble starts on page 3. Use page breaks, not
  blank paragraphs, between them.
- Verify the file with `document_content.py verify-docx --markdown <md> --docx <docx>`
  (every paragraph and cell of the Markdown, in the same order). A4 pages.
- When the Word file was edited since its generation, warn before regenerating
  it: « ta mise en forme sera perdue, on continue ? ».
- Use the template recorded before 2.1.0 in a guided state when there is one; preserve its page
  size, margins, headers, footers, approved styles, and branding unless the
  user requests a change.
- Without a template, use the neutral presentation: a restrained professional layout with readable
  typography, consistent spacing, accessible contrast, and page numbers when
  the document spans multiple pages.
- Convert each `<br>` of a cell into a line break inside the same cell. Keep
  the `•` and `◦` characters, and render `&nbsp;&nbsp;◦` as an indented
  sub-bullet line.
- Place the 5.2 and 5.3 tables in a landscape section when they
  would otherwise be unreadable; keep the other sections in portrait.
- Repeat table header rows, keep a column the user added as supplied, and
  avoid unreadable column widths.
- Keep the italic note of section 8 and its empty table.
- In a version difference table, render each word marked in bold in its
  Markdown version as red text (`C00000`) not in bold, and nothing else in
  red.
- Avoid orphaned headings and prevent important rows from becoming visually
  ambiguous across page breaks.
- Render the document to pages and inspect every page for clipping, overlap,
  blank pages, broken tables, inconsistent headings, and footer collisions.

Do not claim Word delivery until the `.docx` opens and the rendered result has
been inspected.

## Google Docs

- Update an existing Google Docs in place (same file, same link, same sharing); otherwise
  produce a native Google Docs document, not an uploaded plain-text
  substitute.
- Use native title, heading, paragraph, list, and table structures.
- Apply the same cover page and « Sources et versions » page as for Word,
  separated by native page breaks.
- Apply the same cell conventions as for Word: line breaks inside cells,
  `•` and `◦` characters kept, cells of a column the user added as supplied.
- In a version difference table, render each word marked in bold in its
  Markdown version as red text (`#C00000`) not in bold, and nothing else in
  red; this red marking is required by the document header contract.
- Apply the Google Docs template recorded before 2.1.0 in a guided state when there is one, preserving
  its supported layout and branding without carrying stale project facts.
- Without a template, use the same restrained hierarchy as the native
  Markdown structure.
- Preserve document accessibility and avoid color-only encoding.
- Read back the document after writing to verify section order, table
  columns and content, source references, links, and material text. Inspect
  the visible result when available.

Do not claim Google Docs delivery until the native document exists and its
content has been verified.

## Template Compatibility

Only a template recorded before 2.1.0 in a guided state is applied; a template the
user supplies now is not applied (templates will come later). That template is
compatible only when it can represent the cover page, the
« Sources et versions » page with its two tables, the Canvas opening, all
numbered sections and subsections, every mandatory table with all its columns,
including Source and any column the user added, the source references, and the open questions
without deleting, merging, or inventing content.

If a template omits a required role, extend it consistently when authorized.
If protected controls, fixed topology, or user instructions forbid the needed
extension, stop and report the incompatibility rather than dropping content.
