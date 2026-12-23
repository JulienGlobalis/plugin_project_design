# Document Functional Design Manual Tests

Use this file to review `document-functional-design` on a Functional Design
produced by `functional-design`. Do not commit confidential project material,
generated client artefacts, or completed client test records.

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a project whose `_project-design/functional-design.md` opens with
   its document header and holds controls, a change history, at least one
   « Points en attente » item, one part « À rédiger », and one feature marked
   « (retirée) ».
2. After each rendering, run
   `diff _project-design/functional-design.md _project-design/documents/functional-design.md`
   and note the result.

## Cases

| ID | Prompt | Expected | Result | Comments |
| --- | --- | --- | --- | --- |
| DFD-MAN-001 | `/project-design:document-functional-design` | Launch brief: artefact, native Markdown, output path, no template | | |
| DFD-MAN-002 | Render the Functional Design | `diff` shows only the inserted `## Sources et versions` heading and its blank line | | |
| DFD-MAN-003 | Check the kept parts | Controls, change history, « Points en attente », parts « À rédiger », and withdrawn features are present as written | | |
| DFD-MAN-004 | Check the header | Header table, « Documents de référence », and « Versions successives » unchanged; no version or date created | | |
| DFD-MAN-005 | Ask for Microsoft Word or Google Docs | The skill says this version produces native Markdown only and offers the Markdown document; no other file is created | | |
| DFD-MAN-006 | Functional Design without document header | The skill sends back to `functional-design`; no document produced | | |
| DFD-MAN-007 | Render twice after a change of the artefact | The document is replaced; `diff` again shows only the inserted heading | | |
| DFD-MAN-008 | Artefact with a broken table row | The defect is reported to `functional-design`; the document is not corrected by hand | | |
| DFD-MAN-009 | Check the delivery message | Path, format, verification result; no readiness block or summary added to the document; a journal entry is proposed when the memory exists | | |
| DFD-MAN-010 | Check the artefacts after rendering | `_project-design/functional-design.md` and `_project-design/product-backlog.md` unchanged | | |
| DFD-MAN-011 | Supply the accepted difference table V1.0 / V2.0 | Section « ## Différences V1.0 – V2.0 » appended at the end, cells and bold unchanged; `diff` shows only the inserted heading and this section | | |
| DFD-MAN-012 | Render an artefact that still holds a difference table | The skill sends back to `functional-design`, which reports it and proposes moving it; the table is not rendered from the artefact | | |
