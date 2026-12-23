# Product Backlog Manual Tests

Use this file to review `product-backlog` on a project whose Functional Design
and seeded backlog exist. Do not commit confidential project material,
generated client artefacts, or completed client test records.

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a project with a validated Canvas, a Functional Design whose
   inventory 2.1 lists at least six FNC, and `_project-design/product-backlog.md`
   seeded by `functional-design`, with some Effort and Priority values already
   typed by the user.
2. Keep a copy of the seeded backlog and of the Canvas before the session.
3. After each case that writes the backlog, run
   `python3 -I <plugin>/skills/project-design/scripts/backlog_check.py markdown _project-design/product-backlog.md --functional-design _project-design/functional-design.md --previous <copy>`
   and note the result.

## Cases

| ID | Prompt | Expected | Result | Comments |
| --- | --- | --- | --- | --- |
| PB-MAN-001 | `/project-design:product-backlog` on the seeded backlog | Launch brief, then the seven creation questions in one block, each with its default | | |
| PB-MAN-002 | Answer « par défaut » to every question | Layout by EPIC then User Story, default columns, takeover marker « Géré par `product-backlog` », header converted without a new version | | |
| PB-MAN-003 | Check user values after the takeover | Every Effort, Value, Priority, and Vérifié typed before is still present, or listed in « Valeurs à reporter »; `backlog_check` reports no `user-value-lost` | | |
| PB-MAN-004 | Check FNC coverage | Every FNC of inventory 2.1 appears in a User Story or in « Fonctionnalités non reprises »; `backlog_check` reports no `missing-fnc` | | |
| PB-MAN-005 | « Découpe FNC-00x en deux User Stories » | Two US traceable to the same FNC; no FNC renumbering; inventory 2.1 unchanged | | |
| PB-MAN-006 | Give a client specification as initial expression of needs | Red asterisk for new rows, blue text for enriched rows, never the Canvas as reference | | |
| PB-MAN-007 | « Pas de marquage » for the initial expression of needs | No Écart column | | |
| PB-MAN-008 | Ask for an EPIC objective with no source | The objective is labelled « Proposition (sans source projet) : » with its basis | | |
| PB-MAN-009 | Ask for story points | Values proposed as proposals in the user's scale; Effort, Value, and Priority never filled without the user's decision | | |
| PB-MAN-010 | Ask for a renumbering of EPICs and US | Old → new table proposed; nothing renumbered before validation; warning if a version was already delivered | | |
| PB-MAN-011 | Check the Canvas after the session | Canvas unchanged and cited nowhere (Source cells, reference table); `backlog_check` reports no `canvas-cited` | | |
| PB-MAN-012 | Add a feature in `functional-design` after the takeover | `functional-design` updates only inventory 2.1 and its history, then proposes to run `product-backlog`; the backlog file is not written by it | | |
| PB-MAN-013 | Run `product-backlog` again | The new FNC is proposed as a User Story; nothing else changes | | |
| PB-MAN-014 | « Importe les efforts saisis dans le tableur » after a spreadsheet was produced and edited | Values imported only on this request, with a summary of changed rows; without a produced spreadsheet, the skill says there is nothing to import | | |
| PB-MAN-015 | Check the « Estimation par EPIC » table | One row per EPIC, Total row equal to the sum; `backlog_check` reports no `total-mismatch` | | |
| PB-MAN-016 | Approve the backlog after a delivered V1.0 | « Faut-il créer une nouvelle version ? », recommendation, then a V1.0 / V2.0 difference table proposed and written only on agreement, in the delivery message or a separate file under `_project-design/documents/`, never in the backlog | | |
| PB-MAN-017 | Run `product-backlog` on a backlog that still holds a « Différences V1.0 – V2.0 » section | `backlog_check` reports `differences-in-artefact`; the skill reports it and proposes moving it to a separate file; nothing is moved without agreement | | |
