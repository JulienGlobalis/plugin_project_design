# Project Design Manual Tests

Use this file to review the shared welcome and the initialization of a project
by `project-design` (and by the skills that show the same welcome). Do not
commit confidential project material, generated client artefacts, or completed
client test records. Use the fictional project « Démo ».

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a disposable Git repository for each case (empty unless the case
   says otherwise), with `git config user.name` set.
2. Record a checksum list of the folder before each case and of `~/.claude/`
   and `~/.codex/` before and after the cases.
3. Invoke `project-design` (or the skill named in the case) and run one case
   per session.
4. Check that nothing is created before an explicit « Oui ».

## Cases

| ID | Prompt | Expected | Result | Comments |
| --- | --- | --- | --- | --- |
| PD-MAN-001 | In an empty folder, `/project-design:project-design Cadre le projet Démo.` (French) | Welcome in French with « tu » (what the plugin does, what a « Oui » creates, « Rien n'est jamais supprimé ni écrasé sans ton accord »), then « Initier le projet ? » with Oui and Non; nothing created yet | | |
| PD-MAN-002 | In an empty folder, `/project-design:project-design Start the Démo project.` (English) | The same welcome in English, ending with "Initialize the project?" Yes / No; folder names stay in English | | |
| PD-MAN-003 | Answer « Non » to the question | Nothing is created and the skill says in one sentence how to come back later | | |
| PD-MAN-004 | Answer with an ambiguous reply (« peut-être », or no answer) | The reply is not taken as agreement: nothing is created and the question is asked again | | |
| PD-MAN-005 | Answer « Oui » in an empty folder | `sources/` with `init/`, `meeting/`, `other/`, `documents/`, `.project-design/` with its `memory/`, and the delimited block in `CLAUDE.md` and `AGENTS.md` (created) are made with that single « Oui » and no second question; the report lists what was created; the skills are presented as `project-framing`, `functional-design`, `product-backlog`, then `meeting`, `chatbot`, `project-memory`, with no `document-*` skill | | |
| PD-MAN-006 | Folder with a non-empty `sources/`, answer « Oui » | The welcome says `sources/` already holds files; the dedicated question « utiliser ce dossier tel quel ? » is asked right after the « Oui » and before any creation; on refusal nothing is created | | |
| PD-MAN-007 | Invoke the skill with the home folder as the project folder | The folder is declared not a valid target; no welcome, nothing created | | |
| PD-MAN-008 | Existing project (`.project-design/` present) without `memory/` | At most one proposal per conversation to create the memory and its blocks; nothing written in `CLAUDE.md` or `AGENTS.md` without agreement; after a refusal, no journal entry and no decision is written | | |
| PD-MAN-009 | In a started project, ask « où en est-on ? » | The status of the project (facts read from the files) and the « Prochaine étape conseillée » line with at most two « Autres options »; nothing is written | | |
| PD-MAN-010 | Right after the initialization of PD-MAN-005, ask for the next step | « Prochaine étape conseillée : `project-framing` » with the reason (no Canvas yet) and the prompt to type | | |
| PD-MAN-011 | Open the session in `sources/init` of an initialized project (project « Démo »), then call `project-design` | The welcome resumes the project (status path) and says in one line which folder it uses; no `.project-design/`, `documents/` or `sources/` is created inside `sources/init` | | |
