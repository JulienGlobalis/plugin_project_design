# Product Backlog Format Guidance

## Native Markdown

Save to `documents/product-backlog/product-backlog.md`: the H1 and header
table, the « Sources et versions » heading with its two tables, then the
views. The detailed view keeps the ## EPIC and ## User Stories headings and
the column labels of the working file, with no « Vue détaillée » wrapper
heading, so that values typed in the user columns can be read back by
`document_state.py`; the other views get one H2 each, after them (for example `## Vue par EPIC`), so that no table is read as part of the `## User Stories` section. No HTML, no colour:
marked words of a difference
table are in bold.

## Google Sheets and Microsoft Excel

A spreadsheet is produced when it is a format chosen for the backlog; the
client version is produced only on request and is not a family member.

- **File name:** `<Titre> – <Sous-titre> – v<M.m>` (without the version part
  while no version has been delivered).
- **First tab « Cartouche »:** the header table, an empty row, the reference
  documents table, an empty row, the version history table; each table with
  its own header row; no merged cell.
- **One tab per view**, named after the view: header row in row 1 frozen and
  filterable; the title and version are never repeated above it; text wrapped;
  bullets kept as line breaks inside the cell; no merged cell, ever.
- **Totals by formula** (`SUM` over the rows of the view), never typed
  numbers.
- **Colour:** the marked words of a difference tab in red `#C00000` as rich
  text, only in its last version column; no other colour.
- **Hidden columns:** hide (never delete) the traceability columns the user
  asked to hide, so that the sheet stays readable back by identifier.

**Google Sheets:** only when that format was chosen. Use the Google Sheets
connector: create the spreadsheet, write values, set `frozenRowCount: 1` and
a basic filter on each view tab, write formulas with `update_formulas`, and
use `textFormatRuns` for red words. An existing Google Sheet is updated in
place (same file, same link, same sharing): rewrite its tabs instead of
creating a new spreadsheet. Before that, compare its Effort, Valeur, and
Priorité cells, and those of any column the user added, with the artefact and hand over to `product-backlog` when
they differ. Read the spreadsheet back after writing.

**Microsoft Excel:** Excel is updated in place when possible (values rewritten
in the existing workbook, formatting kept); otherwise regenerate it after the
Word-style warning (« ta mise en forme sera perdue, on continue ? »). Use the platform's native spreadsheet tooling (for
example a spreadsheet skill or library available in the session); save under
`documents/product-backlog/`. Before regenerating an existing file, compare
its user cells the same way.

In Google Sheets, write colours as exact fractions of 255: red `#C00000` is
`{"red": 0.7529412}` (192/255); a shorter decimal is stored one step lower
(`#BF0000`).
A text run covering the whole cell is stored as the cell's text colour, which
is expected.

## Microsoft Word and Google Docs

Cover page (title, subtitle, version, version date), the « Sources et
versions » page with the two header tables, then one heading per view with
its table; no merged cell. A4 landscape pages when a table has more than
eight columns, body text at 8 pt or more; when the columns do not fit, omit
the columns of **Colonnes masquables au rendu** first and say so in the
delivery message. The « Différences V<N-1> – V<N> » section comes last, its marked
words in red `#C00000`. Google Docs only when that format was chosen; read the
document back after writing. Render and inspect every page of a Word file; when no renderer is available
(no Word, no LibreOffice), say so in the delivery message and rely on the
structural checks only.

## Verification Commands

- `python3 -I <plugin>/skills/project-design/scripts/backlog_check.py xlsx <file.xlsx> --backlog .project-design/product-backlog.md [--client]`
- `python3 -I <plugin>/skills/project-design/scripts/backlog_check.py docx <file.docx> --backlog .project-design/product-backlog.md [--client]`

For Google Sheets and Google Docs, perform the same checks by reading the
file back through its connector: tab order, frozen row, filter, absence of
merged cells, header cells, red runs, formulas.
