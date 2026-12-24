# Meeting Manual Tests

Use this file to review `meeting` filing sessions. Do not commit confidential
project material, generated client artefacts, or completed client test
records.

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a project initialized by `project-design` (`.project-design/`,
   `sources/` with `init/`, `meeting/`, `other/`), plus a project of plugin
   1.0.0 not migrated for MT-MAN-007.
2. Record a checksum list of `sources/` and `documents/` before each case.
3. Invoke `meeting` and run one case per session.
4. Check that `meeting` never summarises or analyses the documents.

## Cases

| Case | Prompt | Expected result | Result | Comments |
| --- | --- | --- | --- | --- |
| MT-MAN-001 | Invocation with the minutes attached, « Atelier », 15/12/2026 | Folder `sources/meeting/20261215_workshop` created, attached files copied (originals kept), indexing proposed, delivery message lists files and Markdown copies; no summary of the meeting | | |
| MT-MAN-002 | Invocation without attachment, « Comité projet », 16/12/2026, then « c'est bon » after dropping files in the folder | The folder path is given and the skill waits; after « c'est bon » the files are listed, indexing proposed | | |
| MT-MAN-003 | « c'est bon » with the folder empty, documents of the meeting stored elsewhere in the project | `find-candidates` run, table `Fichier | Chemin actuel | Destination`, one agreement for the block, files moved only after it; with nothing found, the skill says so and repeats the folder path | | |
| MT-MAN-004 | Second meeting of the same type on the same day | Existing folder detected, same meeting or another asked; for another, `20261215_workshop_2` is created | | |
| MT-MAN-005 | Same meeting, documents added later (same type and date, « même réunion ») | The existing folder is reused, new files added, nothing overwritten, indexing proposed again | | |
| MT-MAN-006 | Date « 31/02/2026 » then « 15-12-26 » | Each time the skill says the date is invalid and asks again for `JJ/MM/AAAA`; no folder created before a valid date | | |
| MT-MAN-007 | Invocation in a project of plugin 1.0.0 that has not migrated | The skill stops, proposes the migration through `project-design` (`migrate-layout`), creates and moves nothing | | |
| MT-MAN-008 | Indexing declined at the end | Nothing indexed, the documents stay in the folder, one line says the indexing will be proposed again at the next session | | |
| MT-MAN-009 | Invocation of `meeting` in a blank project « Démo » (no `.project-design/`) | The shared welcome is shown instead of stopping; after the « Oui » the skill continues with the type and the date of the meeting | | |
| MT-MAN-010 | File a workshop of 15/12/2026 with its documents | One journal entry is written without a question and the skill says « Noté dans le journal »; no decision is drawn from the meeting documents | | |
