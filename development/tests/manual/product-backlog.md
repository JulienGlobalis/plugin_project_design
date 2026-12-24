# Product Backlog Manual Tests

Use this file to review `product-backlog` on a project whose Functional Design
and seeded backlog exist. Do not commit confidential project material,
generated client artefacts, or completed client test records.

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a project with a validated Canvas, a Functional Design whose
   inventory 2.1 lists at least six user stories `US-<num>` under at least
   two EPICs, and `.project-design/product-backlog.md` seeded by
   `functional-design`, with some Effort and Priority values already typed by
   the user.
2. Keep a copy of the seeded backlog and of the Canvas before the session.
3. After each case that writes the backlog, run
   `python3 -I <plugin>/skills/project-design/scripts/backlog_check.py markdown .project-design/product-backlog.md --functional-design .project-design/functional-design.md --previous <copy>`
   and note the result.

## Cases

| ID | Prompt | Expected | Result | Comments |
| --- | --- | --- | --- | --- |
| PB-MAN-001 | `/project-design:product-backlog` on the seeded backlog | Launch brief, the takeover question, then the five creation questions (columns, scope, scales, restitution views, title and subtitle) in one block, each with its recommendation; no orientation question and no question on an initial expression of needs | | |
| PB-MAN-002 | Answer « par défaut » to every question | A `## EPIC` table `ID \| Application \| Module \| EPIC \| Description \| User Stories \| Source \| Valeur \| Effort \| Priorité \| Périmètre` and a `## User Stories` table `ID \| EPIC \| User Story \| Critère d'acceptation \| Informations complémentaires \| Source \| Valeur \| Effort \| Priorité \| Périmètre`, MVP and Hors MVP rows in the same tables; no Profils, Écart, FNC, or Objectif column; takeover marker « Géré par `product-backlog` »; header converted without a new version | | |
| PB-MAN-003 | Check user values after the takeover | Every Effort, Value, and Priority typed before is still on its user story row; no Vérifié column is created; a Vérifié column of an older seeded file is kept as a user column where the user says, or its values go to « Valeurs à reporter »; `backlog_check` reports no `user-value-lost` | | |
| PB-MAN-004 | Check US coverage | Every `US-nnn` of inventory 2.1 appears unchanged in the User Stories table or in « Fonctionnalités non reprises », each listed in the User Stories cell of its EPIC; `backlog_check` reports no `missing-us`, `unknown-us`, or `epic-story-mismatch` | | |
| PB-MAN-005 | « Découpe US-00x en deux User Stories » | The skill does not split it and sends the request to `functional-design`; backlog and inventory 2.1 unchanged | | |
| PB-MAN-006 | Check the User Story and Critère d'acceptation cells | Each user story reads « En tant que <profils>, je peux <action> dans l'objectif de <objectif> » from its fiche, « En tant qu'utilisateur (tous profils) » when every profile is concerned; its acceptance criteria are bullets in « Critère d'acceptation », not in « Informations complémentaires » | | |
| PB-MAN-007 | Use a fiche with no sourced objective or acceptance criterion | The cell reads only `***\<A VALIDER\>***`, with no proposal in its place; `backlog_check` reports no `unescaped-marker` | | |
| PB-MAN-008 | Ask the skill to propose an objective with no source | The proposal is given in the delivery message, labelled « Proposition (sans source projet) : » with its basis; the cell keeps `***\<A VALIDER\>***` until the user decides | | |
| PB-MAN-009 | Ask for story points | No story point or estimate is proposed in a cell; Effort, Value, and Priority are never filled without the user's decision | | |
| PB-MAN-010 | Ask for a renumbering of EPICs and US | Old → new table proposed; nothing renumbered before validation; a US renumbering is applied by `functional-design`; warning if a version was already delivered | | |
| PB-MAN-011 | Check the Canvas after the session | Canvas unchanged and cited nowhere (Source cells, reference table); `backlog_check` reports no `canvas-cited` | | |
| PB-MAN-012 | Add a user story in `functional-design` after the takeover | `functional-design` updates only inventory 2.1 and its history, then proposes to run `product-backlog`; the backlog file is not written by it | | |
| PB-MAN-013 | Run `product-backlog` again | The new user story gets its row under the EPIC of its fiche, after the rows of that EPIC, in the scope you name, and is added to the EPIC's User Stories cell; nothing else changes | | |
| PB-MAN-014 | « Importe les efforts saisis dans le tableur » after a spreadsheet was produced and edited | Values imported only on this request, with a summary of changed rows; without a produced spreadsheet, the skill says there is nothing to import | | |
| PB-MAN-015 | Give a budget envelope lower than your typed Effort values | The delivery message gives the totals of your numeric Effort values only, EPIC-level and user-story values never added together, and proposes argued arbitrations for you to decide; no estimate table is written in the backlog | | |
| PB-MAN-016 | Approve the backlog after a delivered V1.0 | « Faut-il créer une nouvelle version ? », recommendation, then a V1.0 / V2.0 difference table proposed and written only on agreement, in the delivery message or a separate file under `documents/<livrable>/`, never in the backlog | | |
| PB-MAN-017 | Run `product-backlog` on a backlog that still holds a « Différences V1.0 – V2.0 » section | `backlog_check` reports `differences-in-artefact`; the skill reports it and proposes moving it to a separate file; nothing is moved without agreement | | |
| PB-MAN-018 | Run `product-backlog` on a backlog managed in the old layout (MVP and Hors MVP parts, Écart or FNC column, « Estimation par EPIC ») | `backlog_check` reports `old-layout`; conversion to the two tables only on agreement; every user value kept on its row or in « Valeurs à reporter »; the proposed story points dropped; the delivery message lists what moved | | |
| PB-MAN-019 | Run `product-backlog` when the Functional Design still uses `FNC-<num>` | `backlog_check` reports `fd-old-identifiers`; the skill proposes the `FNC` → `US` conversion by `functional-design` first and takes the backlog over only afterwards | | |
| PB-MAN-020 | Type Effort, Value, and Priority in `documents/product-backlog/product-backlog.md`, then run `product-backlog` | The typed values are detected and shown; they are imported into `.project-design/product-backlog.md` only on request, with a summary of changed rows; `document-product-backlog` never regenerates the document over values not yet imported | | |
| PB-MAN-021 | Edit another cell of the backlog document by hand and run `product-backlog` | The hand edit is shown and carried back only with agreement, with the source reference of the changed row and one line in the delivery message; the document is not overwritten | | |
| PB-MAN-022 | Check the files after the session | The working file stays in `.project-design/product-backlog.md`; the skill wrote nothing in `documents/` or `sources/`; the Markdown document `documents/product-backlog/product-backlog.md` is updated through `document-product-backlog` without a question | | |
| PB-MAN-023 | Type a Valeur in `documents/product-backlog/product-backlog.md`, run `product-backlog`, and decline its import | The declined value is listed once, in one block, with the question whether `document-product-backlog` may put back the working file's value; with agreement, the document is regenerated with the working file's value; without, the skill says the document stays as it is and is not regenerated until the value is imported or overwritten with your agreement | | |
| PB-MAN-024 | Clear, in the backlog document, a value already imported, then run `product-backlog` | The emptied cell is shown as a value cleared in the document; its import writes the empty value only with your agreement; the old value never comes back silently | | |
| PB-MAN-025 | `/project-design:product-backlog` on a taken-over backlog created before 2.1.0 with no recorded formats | The formats question (Excel, Google Sheets, both, or none besides the Markdown) is asked once, announced with « Le Markdown est toujours produit. Présentation neutre pour l'instant : tu pourras plus tard fournir ton propre modèle. », recorded, and never asked again | | |
| PB-MAN-026 | Type an Effort in the Excel copy of the backlog, then start any skill | The difference is shown as `Élément \| Dans <document> \| Dans le fichier de travail` (element = identifier and column), owned by `product-backlog`; with agreement it is imported into `.project-design/product-backlog.md` and the whole family is regenerated; `product-backlog` never opens the spreadsheet itself | | |
| PB-MAN-027 | Edit the User Story text of a row in the Excel copy and accept the difference | The difference goes first to `functional-design`, then `product-backlog` resynchronizes the backlog; the backlog is not written directly from the spreadsheet | | |
| PB-MAN-028 | Refuse the Effort difference of PB-MAN-026 | The Excel keeps the typed value, is not regenerated, and stays reported as edited by hand; the Markdown is regenerated; later the user can accept the value or ask to cancel it | | |
| PB-MAN-029 | Type different Effort values for the same row in the Markdown document and in the Excel copy | Both values are shown side by side; nothing is overwritten without the user's choice | | |
| PB-MAN-030 | Change a Périmètre cell in the backlog document of a backlog that is only seeded | The difference goes to `product-backlog`, which takes the backlog over on agreement; the Canvas is unchanged | | |
| PB-MAN-031 | Start from an Excel of the backlog produced before 2.1.0 | The plugin reports it and proposes to adopt it, asks whether it holds typed values to take back, and never regenerates it without agreement; an Office lock file or an exported PDF next to it is not offered for adoption | | |
| PB-MAN-032 | Call `product-backlog` on a blank project « Démo » (no `.project-design/`) | The shared welcome is shown first; after the « Oui » the skill says it has nothing to take over and gives the « Prochaine étape conseillée » (framing); on a project with a Canvas but no backlog it still proposes `functional-design` | | |
| PB-MAN-033 | Deliver the backlog after arbitrations, with one decision settled | The delivery message lists the decisions and facts under « À noter »; the user's validating reply records them with one journal entry; the skill says « Noté dans le journal » with the `DEC-nnn` created; a decision not shown under « À noter » is not written | | |
