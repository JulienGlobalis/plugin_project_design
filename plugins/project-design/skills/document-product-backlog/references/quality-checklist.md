# Product Backlog Document Quality Checklist

## Fidelity

- [ ] The Markdown document `_project-design/documents/product-backlog.md`
      was written first and holds every piece of information of the
      artefact, the « Paramètres » table included; any other format was
      produced from it.
- [ ] Every row, cell, user value, source, and proposal label of the
      artefact appears in the detailed view; nothing was added except the
      totals, the derived « Périmètre » column of a spreadsheet, and the
      « Public cible » column.
- [ ] No Vérifié, Effort, Valeur, or Priorité value was written, changed, or
      cleared; an existing spreadsheet with different user values was handed
      over to `product-backlog` before regeneration.
- [ ] Rows keep the order of the artefact; never reordered by priority.

## Header

- [ ] The header is identical to the artefact in every format (checked by
      `backlog_check.py xlsx` or `docx`, or read back for Google files).
- [ ] The client version keeps only the reference documents the client
      knows, and the removed rows are listed in the delivery message.
- [ ] A difference section or tab exists only when a difference table was
      supplied by the user, never built by the document; it comes after the
      business content; bold in Markdown, red only on its marked words.

## Spreadsheets

- [ ] « Cartouche » is the first tab; then one tab per view.
- [ ] Row 1 of each view tab is frozen and filterable; no merged cell in any
      tab.
- [ ] Totals are formulas; the file name follows `<Titre> – <Sous-titre> –
      v<M.m>`.
- [ ] A Google Sheet was updated in place, with its link and sharing kept.

## Client Version

- [ ] No internal ID, internal source, or unvalidated proposal; rows left
      out are listed in the delivery message.
- [ ] « Public cible » groups the profiles as recorded in **Publics cibles**.
