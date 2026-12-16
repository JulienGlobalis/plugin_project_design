# Memory Formats

Formats of the shared project memory written by
`skills/project-design/scripts/project_memory.py`. Labels follow the language
of the memory (French or English); the examples below are French.

## memoire.md

Stable sections, in this order, one sentence per line:

```markdown
# Mémoire du projet

## Projet
## Acteurs
## Vocabulaire
## Sources
## État et décisions structurantes
## Consignes de travail communes
## Règles de rédaction des livrables
```

English: Project, Actors, Vocabulary, Sources, State and structuring
decisions, Common working instructions, Deliverable writing rules.

- Point to the deliverables (`../project-canvas.md`,
  `../functional-design.md`, `../sources/index.md`) and to the README instead
  of copying them.
- `État et décisions structurantes` points to `decisions.md` and states only
  the decisions that frame the whole project.
- Size threshold: 200 lines or 16 KiB. Beyond it, suggest
  `consolidate-memory`.

## decisions.md

```markdown
| ID | Date | Décision | Portée | Décideur | Source | Statut | Remplacée par |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DEC-001 | 2026-12-10 | Héberger la solution chez le client. | Projet | Comité de pilotage | Réunion du 2026-12-10 | remplacée | DEC-004 |
| DEC-004 | 2026-12-15 | Héberger la solution sur le cloud de l'éditeur. | Projet | Comité de pilotage | Compte rendu du 2026-12-15 | active |  |
```

- A Decision is an authoritative choice that establishes, changes, confirms,
  rejects, or defers a project direction, made or owned by an identified
  decider ([canonical model](../../../shared/terminology/canonical-domain-model.md#decision)).
- Identifiers are sequential and never reused; rows stay sorted by
  identifier. Dates use `AAAA-MM-JJ`.
- Statuses: `active`, `remplacée` (`superseded`), `abandonnée` (`abandoned`).
- A decision is never erased: a change marks it superseded and links it to
  the new decision; a dropped decision is marked abandoned.
- Source: a meeting, a document (with its `_sources/` path or artefact
  section), or a user request.

## Journal

One file per day and per author: `journal/AAAA-MM-JJ-<author>.md`, the author
being a slug of `git config user.name` (`Éric Dupont` → `eric-dupont`). Entries
are only appended at the end of the file:

```markdown
# Journal du 2026-12-16 — julie-martin

## 14:32

- Demande : Retirer l'export PDF du MVP.
- Résultat : Fonctionnalité déplacée en Hors MVP dans le backlog.
- Fichiers : `_project-design/product-backlog.md`, `_project-design/functional-design.md`
- Décisions : DEC-007 (créée)
```

## Plan JSON for apply

```json
{
  "decisions": [
    {"decision": "…", "scope": "…", "decider": "…", "source": "…",
     "date": "AAAA-MM-JJ", "supersedes": "DEC-002"}
  ],
  "status_changes": [
    {"id": "DEC-003", "status": "abandoned"},
    {"id": "DEC-005", "status": "superseded", "by": "NEW-1"}
  ],
  "journal": [
    {"request": "…", "result": "… or a list", "files": ["…"],
     "decisions": ["NEW-1 (créée)", "DEC-002 (remplacée)"],
     "date": "AAAA-MM-JJ", "time": "HH:MM", "author": "…"}
  ],
  "memory_file": "path to the complete new memoire.md"
}
```

- Every key is optional. `NEW-1`, `NEW-2`… name the decisions of the plan in
  order and are replaced by their assigned identifiers.
- `decision`, `scope`, `decider`, and `source` are required for a new
  decision; `date` defaults to today.
- A journal entry needs `request`. `date` and `time` default to now; `author`
  defaults to the current author and is set explicitly only for a recovery
  or an import.
- `memory_file` replaces `memoire.md` entirely: run `--check` to show the
  diff.
- The plan is written in a temporary folder of the session, never in
  `_sources/` or `_project-design/`.

## plugin.lock

```json
{
  "memory_format": 1,
  "minimum_plugin_version": "0.8.0"
}
```

Written by `init-memory`; the minimum is raised only by `pin-plugin-version`
and never lowered.

## Loading blocks

`init-memory` appends one delimited block to `CLAUDE.md` and one to
`AGENTS.md`:

```markdown
<!-- project-design:memory:start -->
## Mémoire de projet (project-design)

@_project-design/memory/memoire.md

- Cette mémoire de projet est partagée par Git entre les chefs de projet : …
<!-- project-design:memory:end -->
```

The Claude Code block imports `memoire.md` with `@`. Codex has no import
mechanism in `AGENTS.md`, so its block asks to read `memoire.md` at the start
of every session. Both blocks restate the coexistence rules. Nothing outside
the markers is ever rewritten.
