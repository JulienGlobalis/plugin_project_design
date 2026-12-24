# Product Backlog Document Quality Checklist

## Fidelity

- [ ] The check of `document_state.py` was run before writing (`edited`,
      `registered`, `values_pending`); a typed or cleared value was handed
      over to `product-backlog`, and overwritten only when it was a declined
      value that `product-backlog` handed over with the user's agreement; no
      hand edit was overwritten without the user's agreement, and the
      fingerprints were recorded afterwards.
- [ ] The Markdown document `documents/product-backlog/product-backlog.md`
      was written first and holds every piece of information of the
      artefact, the « Paramètres » table included; any other format was
      produced from it.
- [ ] Every row, cell, user value, source, and proposal label of the
      artefact appears in the detailed view (EPIC and User Stories tables);
      nothing was added except the totals and the « Public cible » column.
- [ ] No Effort, Valeur, Priorité, or user-added column value was written, changed, or
      cleared, except the declined values that `product-backlog` handed over
      with the user's agreement; an existing spreadsheet with different user
      values was handed over to `product-backlog` before regeneration.
- [ ] Rows keep the order of the artefact; never reordered by priority.

## Header

- [ ] The header is identical to the artefact in every format (checked by
      `backlog_check.py xlsx` or `docx`, or read back for Google files).
- [ ] The client version keeps only the reference documents the client
      knows, and the removed rows are listed in the delivery message.
- [ ] A difference section or tab exists only when a difference table was
      handed over by the business skill or supplied by the user, never built
by the document; it comes after the
      business content; bold in Markdown, red only on its marked words.

## Spreadsheets

- [ ] « Cartouche » is the first tab; then one tab per view, the detailed
      view in two tabs « Vue détaillée – EPIC » and « Vue détaillée – User
      Stories ».
- [ ] Row 1 of each view tab is frozen and filterable; no merged cell in any
      tab.
- [ ] Totals are formulas; the file name follows `<Titre> – <Sous-titre> –
      v<M.m>`.
- [ ] The whole family was checked before writing (`document_state.py diff`); no member was regenerated while a difference was untreated, and each member was recorded.
- [ ] A Google Sheet was updated in place, with its link and sharing kept.

## Client Version

- [ ] No internal ID, internal source, or unvalidated proposal; rows left
      out are listed in the delivery message.
- [ ] « Public cible » groups the profiles as recorded in **Publics cibles**.
