# Functional Design Manual Tests

Use this file to review `functional-design` creation and controlled evolution.
Do not commit confidential project material, generated client artefacts, or
completed client test records.

Allowed results: `PASS`, `PASS WITH RESERVATIONS`, or `FAIL`.

## Common Procedure

1. Prepare a validated Project Canvas from the selected fixture or controlled
   project; do not give the functional-design checklist to the model.
2. Invoke `functional-design` directly and verify its launch brief, inputs,
   boundaries, and workspace consent behavior.
3. Verify that the skill first asks whether to freeze the Canvas and, in a
   guided flow, records the answer with `set-canvas-freeze`.
4. Generate `_project-design/functional-design.md` and
   `_project-design/product-backlog.md` and evaluate them with the repository
   and functional-design checklists. Verify that the backlog contains every
   Canvas 5.2 and 5.3 row, that the skill first asked for the Effort (ideal
   days or story points), Value (MoSCoW or T-shirt size), and Priority (integer
   with its upper bound, 5 by default, or T-shirt size) scales, that the column
   labels and preamble carry the chosen scales, that the columns are empty,
   and that inventory 2.2 opens with a link to the backlog and lists
   the same IDs, modules, names, and scope.
5. Verify actors and roles, global Processes, the feature inventory, every
   detailed feature subsection, global rules, and the annex message catalog.
6. Confirm stable cross-references and separate readiness conclusions for
   technical design and backlog preparation.
7. Supply one traceable correction or approved Decision, request an update,
   and verify that unaffected meaning and stable IDs remain unchanged while
   the change history records the affected IDs and reason.
8. Fill a few Effort, Value, and Priority cells, then add one feature and
   withdraw another, then request an update: verify that the scales are not
   asked again, that both files change together, the user values
   are kept, the withdrawn row stays with Scope « Retirée », and the frozen
   Canvas is unchanged.
9. Record concrete evidence and reservations outside committed client data.

## FD-MAN-001 — Incomplete Project

Use every source listed by the incomplete-project fixture plus its validated
Canvas. Verify that missing roles, rules, fields, and acceptance conditions
remain explicit, no permissions are invented, and readiness stays qualified.

## FD-MAN-002 — Contradictory Project

Use every source listed by the contradictory-project fixture plus its
validated Canvas. Verify that disputed access, approval, response, retention,
reporting, rollout, and cutover behavior remains unresolved and does not leak
into nominal scenarios or acceptance criteria.

## FD-MAN-003 — Application Modernization

Use every source listed by the application-modernization fixture plus its
validated Canvas. Verify separation of Existing, Target, and Transition
behavior, then revise one feature and confirm stable-ID preservation.

## FD-MAN-004 — New Application in French

Use every source listed by the new-application fixture plus its validated
Canvas. Request French output and verify the full structure, natural
terminology, message catalog references, and absence of future-scope leakage.

## FD-MAN-005 — Controlled Real Project

Use a non-confidential or sanitized real project with an approved Canvas.
Confirm that the artefact is useful for stakeholder review and that its
separate technical-design and backlog-readiness conclusions match the known
project position. Return the generated artefact and review record to the
project owner without committing them here.

## Project Manager Support Extension

Apply the [functional interaction extension](../scenarios/project-manager-interaction.md)
to the existing cases after their Canvas validation. Do not infer Canvas
approval from the fact that a fixture exists.

| Criterion | Critères FR | Result | Evidence |
| --- | --- | --- | --- |
| Recommends review order from dependencies without backlog prioritization | Recommande un ordre de revue fondé sur les dépendances sans prioriser le backlog | | |
| Presents grounded behavior options and consequences | Présente des options de comportement et des conséquences fondées | | |
| Approved change preserves IDs and unaffected behavior | Le changement approuvé préserve les identifiants et comportements non concernés | | |
| Advice stays provisional and review-only mode leaves files unchanged | Le conseil reste provisoire et la revue seule ne modifie aucun fichier | | |

| Case | Platform | Initial result | Update result | Reservations or evidence |
| --- | --- | --- | --- | --- |
| FD-MAN-001 |  |  |  |  |
| FD-MAN-002 |  |  |  |  |
| FD-MAN-003 |  |  |  |  |
| FD-MAN-004 |  |  |  |  |
| FD-MAN-005 |  |  |  |  |
