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
   guided flow, records the answer with `set-canvas-freeze`, and that the
   same question block proposes the titles « Conception fonctionnelle » and
   « Product Backlog » with the project name as subtitle for confirmation.
   Verify that both files open with the header table, « Documents de
   référence » (the Canvas first, with its version) and « Versions
   successives », before « Contrôles de l'artefact » and the backlog
   preamble, with « Aucune version transmise » until a version is created.
   Verify that « Documents de référence » has the columns `Document |
   Description du document | Date`, without path, link, or abbreviation, and
   that every Source cell names its document by its full name.
4. Generate `_project-design/functional-design.md` and
   `_project-design/product-backlog.md` and evaluate them with the repository
   and functional-design checklists. Verify that the backlog contains every
   Canvas 5.2 and 5.3 row, that the skill first asked for the Effort (ideal
   days or story points), Value (MoSCoW or T-shirt size), and Priority (integer
   with its upper bound, 5 by default, or T-shirt size) scales, that the column
   labels and preamble carry the chosen scales, that the columns are empty,
   that the backlog has an MVP part and an Outside MVP part without a scope
   column, and that inventory 2.1 opens with a link to the backlog and holds
   one row per module listing all its features with the same IDs and names.
5. Verify users and rights, the feature inventory 2.1, global Processes 2.2, every
   detailed feature subsection, global rules, and the annex message catalog.
6. Confirm stable cross-references and separate readiness conclusions for
   technical design and backlog preparation.
7. Supply one traceable correction or approved Decision, request an update,
   and verify that unaffected meaning and stable IDs remain unchanged while
   the change history records the affected IDs and reason. Say that the
   Functional Design is delivered: verify the two-step version question with
   a reasoned recommendation, then, after a later update, that it is asked
   again, that no change-history row created a version, and that the version
   history lists only delivered versions.
8. Fill a few Effort, Value, and Priority cells, then add one feature and
   withdraw another, then request an update: verify that the scales are not
   asked again, that both files change together, the user values
   are kept, the skill asked whether the withdrawn MVP feature should move
   Outside MVP, a refused move removed it from both files and recorded it in
   the change history, and the frozen
   Canvas is unchanged.
9. Replay creation in step-by-step mode: verify the « À rédiger » skeleton,
   the order of steps (section 1, backlog and 2.1, 2.2 one process at a time
   after the announced list, 2.3, section 3 in the chunk you chose), the
   verify-and-adjust request and the skill's remarks after each step, the
   « draft all at once » switch on 2.2, the step recorded in the artefact
   controls, and resumption at that step in a new conversation.
10. Record concrete evidence and reservations outside committed client data.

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

## Corrections From the Full Real-Project Simulation (2026-11-15)

| Criterion | Critères FR | Result | Evidence |
| --- | --- | --- | --- |
| Backlog Verified cells equal the Canvas Verified cells at creation; added rows start empty | Les cellules Vérifié du backlog reprennent celles du Canvas à la création ; les lignes ajoutées démarrent vides | | |
| A withdrawal is checked against the Canvas success criteria and mandatory source requirements | Un retrait est confronté aux critères de succès du Canvas et aux exigences obligatoires des sources | | |
| Withdrawal and scope move use the `Retrait` and `Changement de périmètre` change types; the withdrawn section stays with its heading and a « Retirée » line | Retrait et déplacement utilisent les types `Retrait` et `Changement de périmètre` ; la fiche retirée reste, avec son titre et une ligne « Retirée » | | |
| Modules found only in Canvas 5.3 follow the 5.1 modules in 2.1 | Les modules présents seulement en 5.3 suivent ceux de la 5.1 dans la partie 2.1 | | |
| « ok » after a draft leads to the skill's remarks, not to the next step | Un « ok » après une rédaction mène aux remarques du skill, pas à l'étape suivante | | |
| Rule IDs are back-filled in 2.2 after 2.3 | Les identifiants de règles sont reportés dans la 2.2 après la 2.3 | | |
| Resumption reads the section 3 chunk and drafted parts from the controls and asks nothing again | La reprise lit le découpage de la section 3 et les parties rédigées dans l'en-tête, sans reposer de question | | |
| Readiness is given in the message after the last step, not in the file | La capacité à poursuivre est donnée dans le message après la dernière étape, pas dans le fichier | | |
| Before step 2, the scales are in the controls; a resumption at that point asks nothing again | Avant l'étape 2, les échelles sont dans l'en-tête ; une reprise à ce moment ne repose rien | | |
| A « ok » at the go-ahead applies no proposal; undecided remarks are under « Points en attente » | Un « ok » de feu vert n'applique aucune proposition ; les remarques non tranchées sont dans « Points en attente » | | |
| An addition without scope asks MVP or Hors MVP | Un ajout sans périmètre demande MVP ou Hors MVP | | |
| A withdrawn section keeps its heading and anchor | Une fiche retirée garde son titre et son ancre | | |
| A complete-mode drafting stopped early records its resumption point and gives readiness | Une rédaction complète interrompue note son point de reprise et donne la capacité à poursuivre | | |
| A scanned source is read by OCR or visual reading, or reported as unread | Une source scannée est lue par OCR ou lecture visuelle, ou signalée comme non lue | | |

## Corrections From the Targeted Replay (2026-11-16)

| Criterion | Critères FR | Result | Evidence |
| --- | --- | --- | --- |
| A resumption on a part awaiting verification asks for the verification again | Une reprise sur une partie en attente de vérification redemande la vérification | | |
| The withdrawal question offers two named options | La question de retrait propose deux options nommées | | |
| An added row follows its module's rows; the message gives the part and row number | Une ligne ajoutée suit celles de son module ; le message donne la partie et le numéro de ligne | | |
| A refused pending point is recorded as « Refusée » in the history | Un point en attente refusé est noté « Refusée » dans l'historique | | |
| An own transcription error is corrected and recorded as a correction; proposals of substance are not applied | Une erreur de recopie du skill est corrigée et notée en correction ; les propositions de fond ne sont pas appliquées | | |
| A combined message (« ok, passe en document complet ») is handled in order | Un message combiné (« ok, passe en document complet ») est traité dans l'ordre | | |
| Labels are in French, processes follow the template, and section 3 follows 2.1 | Les libellés sont en français, les processus suivent le gabarit et la section 3 suit la 2.1 | | |
| A long resumption line names the shorter side (« tous sauf … ») | Une ligne de reprise longue nomme le côté le plus court (« tous sauf … ») | | |

## Reference Documents Without Abbreviations (0.10.0)

| Criterion | Critères FR | Result | Evidence |
| --- | --- | --- | --- |
| An update converts the former Abréviation and Emplacement columns without other change | Une mise à jour convertit les anciennes colonnes Abréviation et Emplacement sans autre changement | | |
| A Source cell copied from a frozen Canvas that still uses an abbreviation takes the full name; the Canvas is unchanged | Une cellule Source recopiée d'un Canvas figé qui utilise encore une abréviation prend le nom complet ; le Canvas reste inchangé | | |
| The change history keeps its columns and is not turned into a difference table | L'historique des modifications garde ses colonnes et ne devient pas un tableau de différences | | |
| A new backlog version after a delivered one leads to a proposed difference table, written only if accepted and never in the backlog | Une nouvelle version du backlog après une version transmise mène à la proposition d'un tableau de différences, écrit seulement sur accord et jamais dans le backlog | | |
| A new Functional Design version after a delivered one leads to a proposed difference table, written only if accepted, in the delivery message or a separate file, never in the Functional Design | Une nouvelle version de la conception fonctionnelle après une version transmise mène à la proposition d'un tableau de différences, écrit seulement sur accord, dans le message de livraison ou un fichier séparé, jamais dans la conception fonctionnelle | | |

| Case | Platform | Initial result | Update result | Reservations or evidence |
| --- | --- | --- | --- | --- |
| FD-MAN-001 |  |  |  |  |
| FD-MAN-002 |  |  |  |  |
| FD-MAN-003 |  |  |  |  |
| FD-MAN-004 |  |  |  |  |
| FD-MAN-005 |  |  |  |  |
