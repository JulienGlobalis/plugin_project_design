# Product Backlog Quality Checklist

Check before every delivery of `_project-design/product-backlog.md`.

## Automatic Check

- [ ] `backlog_check.py markdown` returns `"status": "ok"` with
      `--functional-design`, and with `--previous` when the backlog changed.

## Content

- [ ] Every user story derives from a FNC of inventory 2.1; no feature was
      created, withdrawn, or redefined here.
- [ ] Every FNC of inventory 2.1 is in a row or in **Fonctionnalités non
      reprises**.
- [ ] Every source is cited by its full document name with its location;
      the Project Canvas is never cited.
- [ ] Every objective, criterion, or rule has a source, or starts with
      « Proposition (sans source projet) : ».
- [ ] Implementation types come from the closed list, in its order; business
      rules sit under « Règles : », never as rows.
- [ ] The order inside each EPIC is constant; profiles, types, and sources
      keep the order of **Paramètres**.
- [ ] The `Écart` column marks only what the initial expression of needs
      lacks or what enriches it, with the justifying source.

## User Values

- [ ] The skill never writes, changes, or clears a value in Vérifié, Effort,
      Valeur, or Priorité.
- [ ] Every value of the previous file is still on its row or in « Valeurs à
      reporter »; rows to review are listed in the delivery message.
- [ ] Rows are never reordered by priority.

## Estimation

- [ ] Story points are proposed per EPIC only, on 1, 2, 3, 5, 8, 13, 20,
      with a justification and the reference element at 1 point.
- [ ] Totals cover numeric user values only; the EPIC table total is never
      added to the per-row effort.
- [ ] Arbitrations are proposed only against a known envelope, for the user
      to decide.

## Header, Versions, Identifiers

- [ ] The header follows the Document Header Contract; references are
      `Document | Description du document | Date`, by full name, without
      the Project Canvas.
- [ ] No version was created without the user's decision; a difference table
      was proposed at each new version after a delivered one, written only on
      acceptance, in the delivery message or a separate file, never in the
      backlog; a table already in the backlog was reported, not rewritten.
- [ ] Identifiers are stable; any renumbering was validated by the user with
      its old → new table.
- [ ] Never merge cells, in any format.
