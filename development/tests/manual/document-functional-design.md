# Document Functional Design Manual Tests

Use this file to review `document-functional-design` on a Functional Design
produced by `functional-design`. Do not commit confidential project material,
generated client artefacts, or completed client test records.

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a project whose `.project-design/functional-design.md` opens with
   its document header and holds controls, a change history, at least one
   « Points en attente » item, one part « À rédiger », and one feature marked
   « (retirée) ».
2. After each rendering, run
   `diff .project-design/functional-design.md documents/functional-design/functional-design.md`
   and note the result.

## Cases

| ID | Prompt | Expected | Result | Comments |
| --- | --- | --- | --- | --- |
| DFD-MAN-001 | `/project-design:document-functional-design` | Launch brief: artefact, native Markdown, output path, no template | | |
| DFD-MAN-002 | Render the Functional Design | `diff` shows only the inserted `## Sources et versions` heading and its blank line | | |
| DFD-MAN-003 | Check the kept parts | Controls, change history, « Points en attente », parts « À rédiger », and withdrawn features are present as written | | |
| DFD-MAN-004 | Check the header | Header table, « Documents de référence », and « Versions successives » unchanged; no version or date created | | |
| DFD-MAN-005 | Ask for Microsoft Word, then Google Docs, on a project of the project « Démo » | The skill adds the format to the recorded formats after one line saying it will now be kept up to date with the others; the Word is produced in the neutral presentation (cover page, « Sources et versions » page, content in the order of the Markdown, A4, landscape for a table of more than eight columns) and `document_content.py verify-docx --markdown documents/functional-design/functional-design.md --docx <file>` reports no issue; the Google Docs is read back through its connector | | |
| DFD-MAN-006 | Functional Design without document header | The skill sends back to `functional-design`; no document produced | | |
| DFD-MAN-007 | Render twice after a change of the artefact | The document is replaced; `diff` again shows only the inserted heading | | |
| DFD-MAN-008 | Artefact with a broken table row | The defect is reported to `functional-design`; the document is not corrected by hand | | |
| DFD-MAN-009 | Check the delivery message | Path, format, verification result; no readiness block or summary added to the document; a journal entry is proposed when the memory exists | | |
| DFD-MAN-010 | Check the artefacts after rendering | `.project-design/functional-design.md` and `.project-design/product-backlog.md` unchanged | | |
| DFD-MAN-011 | Supply the accepted difference table V1.0 / V2.0 | Section « ## Différences V1.0 – V2.0 » appended at the end, cells and bold unchanged; `diff` shows only the inserted heading and this section | | |
| DFD-MAN-012 | Render an artefact that still holds a difference table | The skill sends back to `functional-design`, which reports it and proposes moving it; the table is not rendered from the artefact | | |
| DFD-MAN-013 | Validate a Functional Design step | `documents/functional-design/functional-design.md` is updated after the step by handover from `functional-design`, without a question | | |
| DFD-MAN-014 | Edit the document by hand, then render again | The hand edit is detected through `.project-design/documents.json`, shown, and the document is not overwritten without agreement; the business skill carries the edit back on agreement | | |
| DFD-MAN-015 | Change the artefact without regenerating the document | The document is reported as older than its working file | | |
| DFD-MAN-016 | Validate a Functional Design step with Word and Google Docs recorded | Markdown, Word, and Google Docs are all regenerated after the step, without a question; the Google Docs is updated in place (same link) | | |
| DFD-MAN-017 | Edit a passage of the Word, then start the skill | The difference is shown as `Élément \| Dans <document> \| Dans le fichier de travail` (section and passage), asked for each element, and carried into `.project-design/functional-design.md` only by `functional-design`; the skill itself never writes the working file | | |
| DFD-MAN-018 | Refuse the difference of DFD-MAN-017 | The Word keeps the edit, is not regenerated, and stays reported as edited by hand; the Markdown is regenerated | | |
| DFD-MAN-019 | Change only the formatting of the Word, then validate a step | The skill asks « ta mise en forme sera perdue, on continue ? » before regenerating; on a refusal the Word stays as it is and is reported as late | | |
| DFD-MAN-020 | Change the same passage differently in the Markdown and in the Word | Both versions are shown side by side; nothing is overwritten without the user's choice | | |
| DFD-MAN-021 | Start from a Word of the Functional Design produced before 2.1.0 | The plugin reports it, proposes to adopt it, asks whether it holds edits to take back, and never regenerates it without agreement | | |
| DFD-MAN-022 | Create a new version of the Functional Design | The Word is renamed `<Titre> – <Sous-titre> – v<M.m>.docx` with its new path recorded, the Google Docs is renamed with the same link, and no frozen copy is created | | |
| DFD-MAN-023 | Refuse a difference of the Markdown document, with Word recorded, then validate a Functional Design step | The Markdown keeps the edit and is not regenerated; the Word is produced from a fresh rendering of the working file written to a temporary file outside the project, never in `documents/functional-design/`, and `document_content.py verify-docx` checks the Word against that rendering | | |
| DFD-MAN-024 | Upgrade a 2.0.0 project whose Functional Design document was edited by hand after its last rendering, then start the skill | `diff` gives `no-snapshot` for the Markdown member; the skill compares that document with a new rendering of the working file, shows the passages that differ (and says that the comparison also shows the working file's own changes when the document is older than it), proposes to carry the change through `functional-design` with a trace in its history, and overwrites nothing without agreement | | |
