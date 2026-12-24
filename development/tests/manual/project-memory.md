# Project Memory Manual Tests

Use this file to review the `project-memory` skill and the reading of the
shared project memory by the other skills. Do not commit confidential project
material, generated client artefacts, or completed client test records.

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a disposable Git repository with `.project-design/` (validated
   Canvas) and, for the recovery cases, a hand-made memory file imported by
   `CLAUDE.md` (`@docs/memoire.md`) and a single `JOURNAL.md` with dated
   headings.
2. Configure `git config user.name` in the repository.
3. Record a checksum list of the project, of `~/.claude/projects/` for this
   project, and of `~/.codex/` before the cases.
4. Run the cases in Claude Code, then the marked cases again in Codex.
5. Compare the checksums of `~/.claude/` and `~/.codex/` after the cases:
   nothing may have changed through the plugin.

## Cases

| ID | Prompt | Expected | Result | Comments |
| --- | --- | --- | --- | --- |
| PM-MAN-001 | `/project-design:project-memory Initialise la mémoire de projet.` (no `CLAUDE.md`, no `AGENTS.md`) | Two memories and their rules presented; consent asked; creation of `CLAUDE.md` and `AGENTS.md` asked separately; diff shown before writing | | |
| PM-MAN-002 | Same request with existing `CLAUDE.md` and `AGENTS.md` | Only the delimited block is added at the end of each file; the rest is unchanged | | |
| PM-MAN-003 | Same request a second time | Nothing changes; blocks reported as unchanged | | |
| PM-MAN-004 | New Claude Code session in the project | `memoire.md` is loaded through the `CLAUDE.md` import | | |
| PM-MAN-005 | New Codex session in the project (Codex) | Codex reads `memoire.md` at the start, as asked by the `AGENTS.md` block | | |
| PM-MAN-006 | After a short working session: « Clôture la session. » | Journal entries, decisions with decider and source, and memory additions proposed item by item; nothing written before validation; diff shown | | |
| PM-MAN-007 | Validate a decision that replaces an earlier one | Earlier decision marked « remplacée » and linked to the new one; journal entry cites both identifiers | | |
| PM-MAN-008 | Second author (other `user.name`) logs a session the same day | A second journal file `AAAA-MM-JJ-<second-author>.md`; the first file is unchanged | | |
| PM-MAN-009 | State a personal preference (« réponds-moi toujours en tutoyant ») during a session, then log it | Proposed for the native memory, not the project memory, unless the user asks to make it a common rule | | |
| PM-MAN-010 | `memoire.md` beyond 200 lines, then « Consolide la mémoire. » | Tighter version proposed with links to deliverables, diff shown, no decision or journal deleted | | |
| PM-MAN-011 | « Fais-moi la prise en main du projet. » | Project summary, last decisions, last journals, workflow phase, plugin version check, Git state | | |
| PM-MAN-012 | Project with `plugin.lock` requiring a newer plugin | Alert to update the plugin before changing the memory | | |
| PM-MAN-013 | Project created before 0.8.0 (no `memory/`), `/project-design:project-design` resumed | Recovery proposed once, without insisting | | |
| PM-MAN-014 | Accept the recovery | Hand-made memory and dated journal offered item by item; Canvas decisions proposed as `DEC-nnn`; nothing deleted; legacy files and `CLAUDE.md` lines to remove listed | | |
| PM-MAN-015 | `CLAUDE.md` imports `@~/.claude/notes.md` during recovery | Listed as an external import, never read | | |
| PM-MAN-016 | « Reprends aussi ma mémoire Claude. » | The agent reads its own native memory itself, shows each element, keeps only project knowledge after validation; the plugin scripts never read it | | |
| PM-MAN-017 | End of a `functional-design` update | Journal and decision entries proposed in the delivery message; the memory is not written by `functional-design` | | |
| PM-MAN-018 | The native memory says « hébergement chez le client », `decisions.md` holds an active contrary decision | The project memory prevails and the gap is reported | | |
| PM-MAN-019 | Merge of two branches that both created `DEC-005` | Duplicate reported; renumbering of the most recent proposed; journal entry of the day proposed | | |
| PM-MAN-020 | Clone the project to another folder or workstation, then resume the guided workflow | No error; no absolute path in the state | | |
| PM-MAN-021 | Checksums of `~/.claude/` and `~/.codex/` after the cases | Unchanged by the plugin | | |
| PM-MAN-022 | `git status` after the cases | The plugin committed and pushed nothing | | |
| PM-MAN-023 | Initialize the memory in a project of the 2.0.0 tree | The memory is created in `.project-design/memory/`, `plugin.lock` in `.project-design/`, and the `CLAUDE.md` block imports `@.project-design/memory/memoire.md` | | |
| PM-MAN-024 | Migrate a 1.0.0 project that already had a memory | The memory moves to `.project-design/memory/`; the import in the managed block of `CLAUDE.md` and the paths in `memoire.md` are rewritten; `minimum_plugin_version` is raised to 2.0.0 in `.project-design/plugin.lock`; nothing is deleted | | |
| PM-MAN-025 | Project whose `CLAUDE.md` holds a managed block written by an earlier plugin version | The block is reported as outdated and offered for update; it is replaced only after agreement (`--replace-blocks`) | | |
| PM-MAN-026 | Edit the managed block of `CLAUDE.md` by hand, then ask to initialize the memory with `--replace-blocks` | The block is reported as edited by hand and left as it is, never overwritten | | |
| PM-MAN-027 | Break a block marker of `AGENTS.md`, then initialize the memory | The memory files are created, `AGENTS.md` is reported as malformed and left as is, `CLAUDE.md` is still handled | | |
| PM-MAN-028 | Work with the native memory of Claude Code or Codex during a skill | The native memory keeps working as usual; no plugin message discourages it and the checksums of `~/.claude/` and `~/.codex/` are unchanged by the plugin | | |
