# product-backlog and document-product-backlog — Review

Date: 2026-12-18. Plugin release to be numbered (not committed).

## Change

- `product-backlog` 0.1 and `document-product-backlog` 0.1, formerly
  placeholders; `functional-design` 0.13 stops writing the backlog after the
  takeover; core orientation 0.2.
- Read-only checker `skills/project-design/scripts/backlog_check.py`
  (`markdown`, `xlsx`, `docx`).

## Fictional Replay

Two sub-agents ran on a fictional project (« Démo », municipal sports-hall
booking). Raw outputs, ignored by Git, are under
`.local/test-runs/2026-12-18-product-backlog/`.

| Scenario | Checked rules | Result |
| --- | --- | --- |
| S1 — takeover of a seeded file (old header with abbreviations, user values), EPIC layout, defaults | Seven questions in one block, header converted, user values kept or reported | PASS |
| S1-us, S2, S2-us — US layout, FNC split into two user stories | Values on the first user story, traceability by FNC | PASS |
| S3 — gaps against the client's specifications | `Nouveau` and `Enrichi` with justifying source, Canvas never cited | PASS |
| S4, S5 — objective without source, story points | Proposal label, Effort, Valeur, and Priorité left empty | PASS |
| S6 — custom columns | Added column and hidden column recorded | PASS WITH RESERVATIONS (hidden Vérifié and user-added column were undefined, now fixed) |
| S7 — FNC added by `functional-design` after the takeover | Backlog untouched by `functional-design`, new FNC proposed by `product-backlog` | PASS |
| S8 — renumbering | Old → new table proposed, applied after « ok » | PASS |
| S9 — V2.0 after a delivered V1.0 | Version question, V1.0 / V2.0 difference table in bold | PASS |
| R1–R3 — Excel, three views, US layout, V2.0 with differences | Cartouche first, row 1 frozen and filtered, no merge, totals by formula, red only on asterisks and changed words, blue on enriched stories | PASS |
| R4, R5 — Word, internal and client | Cover then « Sources et versions », client without identifiers | PASS WITH RESERVATIONS (no Word or LibreOffice renderer; Quick Look page 1 only) |
| R6 — Markdown restitution | Same content as the artefact | PASS |
| R7, R8 — import request to the renderer, file without takeover marker | Refused and sent back to `product-backlog` | PASS |
| G1 — one test Google Sheet (four tabs), read back, then moved to the Drive trash | Tab order, frozen row, filters, no merge, `SUM` formula, rich-text runs | PASS WITH RESERVATIONS (red written as 0.7529 stored as `#BF0000`; exact fractions now in the guidance) |

The checker ran on every Markdown, `.xlsx`, and `.docx` output: no issue on
the correct outputs after the corrections below.

## Corrections From the Replay

Checker (each test watched failing first):

- « (question N) » pointers reported as Canvas citations;
- values held only in the previous « Valeurs à reporter » now checked;
- `user-column-written` when an empty user column is filled;
- `id-changed` when an EPIC or user story changes identifier (expected after a
  validated renumbering);
- detailed view compared with the artefact (`row-missing`,
  `user-value-mismatch`);
- client file name ending with « – client », any internal identifier
  (`RG-001`) and the differences tab checked in a client file;
- red allowed in the last version column of a differences table followed by
  a Commentaire column;
- Word: file name and client leaks.

Instructions:

- defaults of the seven creation questions, takeover question, items 4 and 6
  stated as confirmations, every answer changeable later;
- header converted at the takeover (abbreviation and location columns),
  « (question N) » replaced by the Functional Design section or the written
  record of the exchange;
- Vérifié after Source; EPIC-row values never inherited from a FNC;
  « Valeurs à reporter » keyed by the previous identifier and emptied when a
  row can carry the value again;
- `Écart` per bullet in EPIC layout; threshold of `Enrichi`; marker on the
  user story text;
- source format `<Document> (§x p.y)`; Markdown sources read directly; the
  Functional Design is a source;
- synchronization marker with identifiers and change type; placement of a new
  FNC; renumbering order; items of the difference table;
- renderer: client version as a separate file, documents known to the
  client, gap marking kept in the client version, « Valeurs à reporter »
  rendered in internal files only, Paramètres never rendered, totals only on
  Effort and story points, Word page size and fallback without renderer.

## Deferred

- The checker does not detect an abbreviation left in a Source cell, nor
  implementation types out of order, nor blue marking, nor a Markdown
  restitution.
- Renaming an EPIC reports its Estimation effort as lost (the value is
  keyed by module and EPIC name).
- The cartouche of a rendered spreadsheet is compared as exact text: header
  cells must be written as text (numbers, dates, `|`, `<br>`).
- The frozen-row and filter check also applies to the « Valeurs à
  reporter » tab; a Total label outside column A is not checked; an
  internal-identifier pattern may flag a legitimate token such as NF-525.
- The example backlog still differs slightly from the structure reference
  (Source bullets, reference element parameter, Functional Design version).

## Final Review

A fresh reviewer read the whole change. Fixed in one pass:

- seeded feature values copied onto an EPIC row were not detected
  (`test_seeded_values_copied_onto_an_epic_row`, RED then GREEN);
- values accepted from a spreadsheet import were reported as written by the
  skill: new `--accepted` option (`test_accepted_import_is_not_reported`,
  RED then GREEN);
- a scope move recorded by `functional-design` after the takeover had no
  owner: it is now recorded in the history only and applied by
  `product-backlog` after asking the user;
- four contradictory instructions: path of the Markdown restitution
  (`_project-design/documents/product-backlog.md`), list of totals, whole-cell
  red in the header contract, boundary wording on user columns.

## CI Report

| Check | Result |
| --- | --- |
| `python3 -m unittest discover -s development/tests/tools -p 'test_*.py'` | PASS (292) |
| `quick_validate.py` on the 11 skills | PASS |
| `claude plugin validate plugins/project-design` | PASS |
| Fictional replay, both skills | PASS WITH RESERVATIONS (see above) |
| Google Sheet read back | PASS WITH RESERVATIONS (colour rounding) |
| Manual recipe on a real project | NOT RUN |
