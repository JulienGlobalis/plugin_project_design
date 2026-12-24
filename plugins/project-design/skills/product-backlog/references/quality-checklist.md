# Product Backlog Quality Checklist

Check before every delivery of `.project-design/product-backlog.md`.

## Automatic Check

- [ ] `backlog_check.py markdown` returns `"status": "ok"` with
      `--functional-design`, and with `--previous` when the backlog changed.

## Content

- [ ] The backlog has one EPIC table and one User Stories table, MVP and Hors
      MVP rows together, each row with its Périmètre; rows follow the order
      MVP then Hors MVP, by module order of inventory 2.1, user stories in
      the order of the EPIC table.
- [ ] Every user story is a `US-nnn` of inventory 2.1, under the EPIC of its
      fiche; no user story was created, split, merged, withdrawn, or
      redefined here.
- [ ] Every US of inventory 2.1 is in a row or in **Fonctionnalités non
      reprises**; every EPIC lists exactly the user stories that name it,
      and every story names an EPIC of the EPIC table.
- [ ] An EPIC is MVP as soon as one of its user stories is MVP, otherwise
      Hors MVP.
- [ ] EPIC changes recorded by `functional-design` were applied on the
      user's confirmation; a fiche EPIC that no record explains is reported,
      never applied silently.
- [ ] Every user story reads « En tant que <profils>, je peux <action>
      dans l'objectif de <objectif> », « En tant qu'utilisateur (tous
      profils) » when every profile is concerned; an objective or criterion
      without a source is `***\<A VALIDER\>***`, with no proposal in the
      cell.
- [ ] Every source is cited by its full document name with its location;
      the Project Canvas is never cited.
- [ ] Implementation types come from the closed list, in its order; business
      rules sit under « Règles : », never as rows.
- [ ] Profiles, types, and sources keep the order of **Paramètres**.

## User Values

- [ ] The skill never writes, changes, or clears a value in Effort, Valeur,
      Priorité, or a column the user added.
- [ ] Every value of the previous file is still on its row or in « Valeurs à
      reporter »; rows to review are listed in the delivery message.
- [ ] An old layout was converted through an old → new table built from its
      FNC column and shown to the user; grouped or split rows went to
      « Valeurs à reporter » under their old identifier and features.
- [ ] Rows are never reordered by priority.

## Estimation

- [ ] Totals, given in the delivery message, cover numeric user values only;
      EPIC-level values are never added to the user-story values.
- [ ] No story points or estimate are proposed in a cell.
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
- [ ] The delivery was handed over to `document-product-backlog` in Markdown
      without asking, announced in one line; values typed or cleared in the
      document were imported only on request, listed identifier by identifier,
      and written only when accepted (none in a 1.0.0 project that has not
      migrated); the declined values and the values typed on rows the working
      file no longer has were listed once, in one block, and the document was
      regenerated over them only with the user's agreement.
- [ ] Identifiers are stable; any renumbering was validated by the user with
      its old → new table.
- [ ] Never merge cells, in any format.

## Document Family

- [ ] Values and columns owned here (the Verified column the user added, Effort, Valeur,
      Priorité, Périmètre, the columns the user added) were imported from every
      member of the family only through the differences presented by
      `document-product-backlog` or the Markdown import, and only the values
      the user accepted were written.
- [ ] A change in any other column went first to `functional-design`, then the
      backlog was resynchronized; no spreadsheet was opened by this skill.
