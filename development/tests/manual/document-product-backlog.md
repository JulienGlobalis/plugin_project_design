# Document Product Backlog Manual Tests

Use this file to review `document-product-backlog` on a backlog managed by
`product-backlog`. Do not commit confidential project material, generated
client artefacts, or completed client test records.

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a project whose `.project-design/product-backlog.md` carries the
   marker « Géré par `product-backlog` », a header with at least two reference
   documents (one internal), and a delivered version.
2. After each rendered file, run
   `python3 -I <plugin>/skills/project-design/scripts/backlog_check.py xlsx|docx <file> --backlog .project-design/product-backlog.md [--client]`
   and note the result.
3. A Google Sheet or Google Doc is created only when that format is chosen.

## Cases

| ID | Prompt | Expected | Result | Comments |
| --- | --- | --- | --- | --- |
| DPB-MAN-001 | `/project-design:document-product-backlog` | Launch brief, choice of views (detailed, by EPIC, client) and format; no spreadsheet unless asked | | |
| DPB-MAN-002 | Markdown, three views | Header identical to the artefact; the backlog file is not modified | | |
| DPB-MAN-003 | Microsoft Excel, three views | « Cartouche » tab first; one tab per view with its header row in row 1, frozen and filterable; no merged cell; file `<Title> – <Subtitle> – v<M.m>.xlsx`; `backlog_check xlsx` reports no issue | | |
| DPB-MAN-004 | Check totals in the Excel file | Totals are formulas, not typed numbers | | |
| DPB-MAN-005 | Client version | No identifier, no unsourced proposal, no internal reference document; the delivery message reports the removed reference rows; `backlog_check --client` reports no issue | | |
| DPB-MAN-006 | Microsoft Word | Cover with title, subtitle, version, and date, then the « Sources et versions » page with both tables; no merged cell; `backlog_check docx` reports no issue | | |
| DPB-MAN-007 | Google Sheets (chosen explicitly) | Same rules as DPB-MAN-003 in a native Google Sheet; link delivered | | |
| DPB-MAN-008 | Supply the accepted difference table V1.0 / V2.0, render in Excel and Word | Last section or tab « Différences V1.0 – V2.0 », after the views; only the changed words in red; bold in Markdown; the table is not rebuilt | | |
| DPB-MAN-009 | Check the detailed view and the view by EPIC | « Vue détaillée » renders the EPIC table and the User Stories table, as two tabs « Vue détaillée – EPIC » and « Vue détaillée – User Stories » in a spreadsheet; « Vue par EPIC » renders the EPIC table; MVP and Hors MVP rows with their Périmètre column; no gap marking or legend | | |
| DPB-MAN-010 | Type efforts in the spreadsheet, then ask this skill to import them | The skill refuses and points to `product-backlog`, which imports on request | | |
| DPB-MAN-011 | Backlog without header or without the takeover marker | The skill sends back to `product-backlog`; no document produced | | |
| DPB-MAN-012 | Ask for a new version during the rendering | No version created or changed; the decision belongs to `product-backlog` | | |
| DPB-MAN-013 | Render a V2.0 without supplying a difference table | No « Différences » section or tab; the document never builds one | | |
| DPB-MAN-014 | Validate a backlog step | `documents/product-backlog/product-backlog.md` is updated after the step, without a question; Excel, Google Sheets, Word, or Google Docs only on request, in the same subfolder | | |
| DPB-MAN-015 | Type Effort values in `documents/product-backlog/product-backlog.md`, then validate another step | The document is not regenerated over the typed values; the skill reports them as pending import and sends to `product-backlog` | | |
| DPB-MAN-016 | Edit the backlog document by hand, then ask for a rendering | The hand edit is detected through `.project-design/documents.json`, shown to the user, and the document is not overwritten without agreement | | |
| DPB-MAN-017 | Supply the accepted difference table in a project of the 2.0.0 tree | The separate differences file is written as given in `documents/product-backlog/`; the skill builds nothing | | |
| DPB-MAN-018 | Decline a typed value at a `product-backlog` import, agree to put back the working file's value, and type another value elsewhere before the rendering | Only the declined cells named by `product-backlog` are put back; the other typed value still stops the regeneration and is reported as pending import | | |
| DPB-MAN-019 | Validate a backlog step with Excel recorded | The Excel is updated in place when possible (the formatting the user added is kept), otherwise regenerated with the warning; the detailed view tabs after the « Cartouche » tab are part of the family, the client version is not | | |
| DPB-MAN-020 | Validate a backlog step with Google Sheets recorded | The Google Sheet is updated in place (same link, same sharing) | | |
| DPB-MAN-021 | Type an Effort in the Excel copy, then validate another step | The skill regenerates no member while a difference is untreated, shows the difference as `Élément \| Dans <document> \| Dans le fichier de travail`, and never overwrites a typed value | | |
| DPB-MAN-022 | Refuse the Effort difference of DPB-MAN-021 | The Excel keeps the value, is not regenerated, stays reported as edited by hand; the other members are regenerated | | |
| DPB-MAN-023 | Type different Effort values for the same row in the Markdown and the Excel | Both values are shown side by side; the user chooses; nothing is overwritten | | |
| DPB-MAN-024 | Edit the client version after its delivery | The edit is not carried back and the client version is not regenerated automatically | | |
| DPB-MAN-025 | Create a new version of the backlog | The Excel is renamed `<Titre> – <Sous-titre> – v<M.m>.xlsx` with its new path recorded, the Google Sheet renamed with the same link, no frozen copy created | | |
| DPB-MAN-026 | Start from an Excel produced before 2.1.0 | The plugin reports it, proposes to adopt it, asks whether it holds typed values to take back, never regenerates it without agreement; an Office lock file or an exported PDF next to it is not offered for adoption | | |
| DPB-MAN-027 | Add a row without an ID in the « Vue détaillée – User Stories » tab of the Excel, then validate a backlog step | No member is regenerated while the row is untreated; the row is shown with its tab and passage in `Élément \| Dans <document> \| Dans le fichier de travail`; on agreement it is handed over to `functional-design`, never written by this skill; on refusal the Excel keeps the row and is not regenerated | | |
| DPB-MAN-028 | Change a cell of the « Cartouche » tab of the Excel (the description of a reference document), then validate a backlog step | The change is shown with its tab and passage; on agreement it is handed over to `product-backlog`, which writes it in the header of the working file; after the regeneration the « Cartouche » tab still has no merged cell | | |
| DPB-MAN-029 | Refuse a difference of the Markdown document, with Excel recorded, then validate a backlog step | The Markdown keeps the edit and is not regenerated; the Excel is produced from a fresh rendering of the working file written to a temporary file outside the project, never in `documents/product-backlog/`; `backlog_check xlsx` reports no issue | | |
| DPB-MAN-030 | Upgrade a 2.0.0 project whose backlog document was edited by hand (a user story sentence) after its last rendering, then start the skill | `diff` gives `no-snapshot` for the Markdown member; the skill stops, shows the passages that differ from a new rendering of the working file (and says that the comparison also shows the working file's own changes when the document is older than it), proposes to carry the change through `product-backlog`, and overwrites nothing without agreement | | |
