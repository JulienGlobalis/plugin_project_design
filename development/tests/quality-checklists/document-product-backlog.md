# Document Product Backlog Checklist

Development checklist for `document-product-backlog` methodology 0.3. The
runtime checklist is
`plugins/project-design/skills/document-product-backlog/references/quality-checklist.md`.

- [ ] Input is the Product Backlog artefact managed by `product-backlog`; a
      missing header or takeover marker is returned to `product-backlog`.
- [ ] The Markdown document is written first and holds every piece of
      information of the artefact; other formats come from it.
- [ ] Output adds, removes, prioritizes, estimates, or reinterprets no backlog
      knowledge; every row, value, source, and header cell is preserved.
- [ ] « Vue détaillée » renders the EPIC table and the User Stories table
      (two tabs in a spreadsheet) and « Vue par EPIC » the EPIC table; no gap
      marking is rendered.
- [ ] A version difference table is rendered only when supplied by the user,
      after the business content.
- [ ] `backlog_check.py` reports no issue on the produced `.xlsx` or `.docx`.
