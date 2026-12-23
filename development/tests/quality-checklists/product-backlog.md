# Product Backlog Checklist

Development checklist for `product-backlog` methodology 0.3. The runtime
checklist is
`plugins/project-design/skills/product-backlog/references/quality-checklist.md`.

## Current Contract

- [ ] The backlog has one EPIC table and one User Stories table, MVP and Hors
      MVP rows together with a Périmètre column after Priorité.
- [ ] Every EPIC `EPIC-<num>` comes from the seeded backlog (Canvas EPICs) and
      every user story keeps its `US-<num>` from the Functional Design; the
      skill never creates, splits, or merges a user story.
- [ ] Each user story reads « En tant que <profils>, je peux <action>
      dans l'objectif de <objectif> » (« En tant qu'utilisateur (tous
      profils) » when every profile is concerned), with its acceptance criteria from the
      fiche; an objective or criterion without a source is only
      `***\<A VALIDER\>***`.
- [ ] Every backlog item traces to the validated Functional Design and the
      project sources; the Project Canvas is never cited or modified.
- [ ] Effort, Valeur, Priorité, and any column the user added are never invented or changed;
      a value no cell can carry goes to « Valeurs à reporter ».
- [ ] No story point, estimate, or « Estimation par EPIC » table is proposed;
      totals of the user's numeric values and budget arbitrations appear only
      in the delivery message.
- [ ] No new Requirement or Decision is introduced during backlog
      transformation.
- [ ] A backlog in the old layout is converted only on the user's agreement,
      without losing a value.
- [ ] `backlog_check.py markdown` reports no issue.
- [ ] The output remains a backlog deliverable rather than general functional
      design, and document formatting stays with `document-product-backlog`.
- [ ] The skill remains independently callable and Spec Kit independent.
