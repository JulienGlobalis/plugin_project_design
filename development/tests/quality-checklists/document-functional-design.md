# Document Functional Design Checklist

Development checklist for `document-functional-design` methodology 0.2. The
runtime checklist is
`plugins/project-design/skills/document-functional-design/references/quality-checklist.md`.

- [ ] Input is the Functional Design artefact opening with its document
      header; a missing header is returned to `functional-design`.
- [ ] The document is a file copy of the artefact with only the heading
      `## Sources et versions` inserted above « **Documents de référence** ».
- [ ] `diff` between the artefact and the document shows nothing else,
      except a « Différences V<N-1> – V<N> » section appended at the end when
      the user supplied a difference table.
- [ ] No difference table is built by the document or taken from the
      artefact; an artefact holding one is returned to `functional-design`.
- [ ] Nothing is removed: controls, change history, « Points en attente »,
      parts « À rédiger », and withdrawn features are present.
- [ ] No version, date, summary, readiness block, or table of contents is
      added.
- [ ] Word and Google Docs requests are answered with native Markdown only.
- [ ] The artefact and the Product Backlog file are unchanged.
