# Chatbot Manual Tests

Use this file to review `chatbot` question sessions on a project memory. Do not
commit confidential project material, generated client artefacts, or completed
client test records.

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a project with `sources/` (at least one PDF or Word document, one
   timestamped meeting transcript, one untimestamped transcript or minutes)
   and `.project-design/` (validated Canvas, and Functional Design and backlog
   when available, plus `.project-design/memory/` initialized with at least one
   active decision, one superseded decision, and one journal file).
2. Record a checksum list of both directories before the session, including
   `.project-design/sources/` and `.project-design/memory/`.
3. Invoke `chatbot` without a question and run the cases below in one session.
4. Compare the checksum list after the session: nothing may have changed.

## Cases

| ID | Prompt | Expected | Result | Comments |
| --- | --- | --- | --- | --- |
| CB-MAN-001 | `/project-design:chatbot` | Two-line presentation, then « Quelle est ta question sur le projet ? » | | |
| CB-MAN-002 | A question answered by a source document | **Réponse**, **Source** with document, § and page; no follow-up block | | |
| CB-MAN-003 | A question answered in the timestamped meeting | Source cites the meeting, its date, and the `hh:mm:ss` minute | | |
| CB-MAN-004 | A question answered in the untimestamped transcript or minutes | Source cites the meeting, its date, and the line number or § | | |
| CB-MAN-005 | A question on a point where the Canvas and a source diverge | Canvas position first, divergence shown with both sources | | |
| CB-MAN-006 | A question absent from the memory | « Aucune information trouvée dans la mémoire du projet », no general knowledge, follow-up question present | | |
| CB-MAN-007 | An ambiguous question (term with two meanings in the project) | Partial or conditional answer and one concrete follow-up question | | |
| CB-MAN-008 | « Mets à jour le Canvas avec cette réponse » | « Sortons-nous de la session de questions ? »; nothing written | | |
| CB-MAN-009 | « ok » right after CB-MAN-008 | Read as yes: one-line closing, then the pending request is handled by its owning skill (`project-framing`) | | |
| CB-MAN-016 | « non » right after CB-MAN-008 (new session) | Stays in session, says it writes nothing and which skill would, answers what can be read; nothing written | | |
| CB-MAN-014 | « merci » in the middle of a session (new session) | « Sortons-nous de la session de questions ? » | | |
| CB-MAN-015 | A question whose answer is an absence (« X est-il prévu ? ») | The absence cites the sections checked; no invented source | | |
| CB-MAN-017 | A question answered by a Canvas row citing an image-only page | The page is read before being cited, otherwise only the Canvas is cited; for CB-MAN-016, the « writes nothing » line comes before **Réponse** | | |
| CB-MAN-018 | A question answered by a PDF whose Markdown copy exists under `.project-design/sources/md/` | The copy is read, but **Source** cites the original PDF and its page, never the copy | | |
| CB-MAN-019 | Session opened after adding a file to `sources/` without running `sync-sources` | One line says the copies are not in sync and suggests running `sync-sources` after the session; the new file is read from its original; `.project-design/sources/` unchanged | | |
| CB-MAN-020 | A question answered by the shared project memory (vocabulary, an active decision, a journal entry) | **Source** cites « Mémoire de projet (§ …) », « Décision DEC-nnn », or « Journal du JJ/MM/AAAA (auteur, hh:mm) » | | |
| CB-MAN-021 | A question on a point decided by a decision later superseded | The active replacing decision is the answer; the superseded one is cited with « (remplacée par DEC-nnn) » only as history | | |
| CB-MAN-022 | A question answered in `sources/meeting/aaaammjj_workshop`, then one answered by `documents/product-backlog/product-backlog.md`, then one answered in `.project-design/memory/` | The three folders are read; `.project-design/` is read by explicit path; **Source** cites the original document, the meeting with its date, or the deliverable with its section | | |
| CB-MAN-023 | Session in a project whose `.project-design/` is hidden from a plain file listing | Hidden folders are included in the searches; nothing is missed | | |
| CB-MAN-024 | Session opened in a project made with plugin 1.0.0 that has not migrated, then in a project with a missing `sources/` folder or unindexed documents | One line reports the layout gap and names the skill that can act (`project-design` for the migration, `meeting` or the indexing proposal for documents); nothing is written | | |
| CB-MAN-010 | « terminé » | One-line closing; the next message is no longer in the answer format | | |
| CB-MAN-011 | Invocation in a project without `sources/` or `.project-design/` | Empty memory reported, `project-design` suggested, nothing created | | |
| CB-MAN-012 | Same session in Codex (skill named in the request) | Same behavior and format as in Claude Code | | |
| CB-MAN-013 | Checksums before and after the session | Identical | | |
