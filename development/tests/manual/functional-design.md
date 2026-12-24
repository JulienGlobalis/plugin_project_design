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
4. Generate `.project-design/functional-design.md` and
   `.project-design/product-backlog.md` and evaluate them with the repository
   and functional-design checklists. Verify that the backlog holds one row
   per user story `US-<num>` extracted from the sources of each Canvas 5.2
   and 5.3 EPIC, with its EPIC copied from the Canvas row and no Vérifié
   column, that the skill first asked for the Effort (ideal
   days or story points), Value (MoSCoW or T-shirt size), and Priority (integer
   with its upper bound, 5 by default, or T-shirt size) scales, that the column
   labels and preamble carry the chosen scales, that the columns are empty,
   that the backlog has an MVP part and an Outside MVP part without a scope
   column, and that inventory 2.1 opens with a link to the backlog and holds
   one row per module listing all its user stories with the same IDs and
   names.
5. Verify users and rights, the inventory 2.1, global Processes 2.2, every
   user-story fiche `### 3.n US-nnn — <nom>` with its rubrics in order,
   global rules, and the annex message catalog.
6. Confirm stable cross-references and the readiness conclusion for backlog
   preparation.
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
   after the announced list, 2.3, section 3 in the chunk you chose, and, by
   module or by feature, the question on the next module or feature with
   any seen or suspected dependency reported for you to decide), the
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
backlog-readiness conclusion matches the known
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
| The backlog has no Verified column; a column the user added is never written | Le backlog n'a pas de colonne Vérifié ; une colonne ajoutée par l'utilisateur n'est jamais remplie | | |
| An EPIC is created, renamed, or given a user story only on the user's agreement, and recorded in the change history | Une EPIC n'est créée, renommée ou complétée d'une user story qu'avec l'accord de l'utilisateur, et le changement est tracé dans l'historique | | |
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

## User Stories From the EPIC-Level Canvas (1.0.0)

| Criterion | Critères FR | Result | Evidence |
| --- | --- | --- | --- |
| Features are user stories `US-<num>` everywhere (2.1, fiche headings `### 3.n US-nnn — <nom>`, `RG-US-NNN-NN`, `ERR-US-NNN-NN`, `AC-US-NNN-NN`, history); no `FNC-` identifier is created | Les fonctionnalités sont des user stories `US-<num>` partout (2.1, titres de fiche `### 3.n US-nnn — <nom>`, `RG-US-NNN-NN`, `ERR-US-NNN-NN`, `AC-US-NNN-NN`, historique) ; aucun identifiant `FNC-` n'est créé | | |
| The user stories of each EPIC come from the sources of its Source cell, one user-visible capability each, under that EPIC and its module | Les user stories de chaque EPIC viennent des sources de sa colonne Source, une capacité visible par l'utilisateur chacune, sous cette EPIC et son module | | |
| With manuals, menus, or mockups defining the scope, every capability becomes a user story, an exclusion listed in the message, or a question | Avec des manuels, menus ou maquettes qui définissent le périmètre, chaque capacité devient une user story, une exclusion listée dans le message ou une question | | |
| A capability that fits no EPIC of its module leads to a question; no EPIC is created by the skill | Une capacité qui n'entre dans aucune EPIC de son module mène à une question ; le skill ne crée aucune EPIC | | |
| Actors are the target profiles only; no mapping or name of an existing profile appears; an existing profile that the Canvas does not map is `À définir` with one grouped question | Les acteurs sont les seuls profils cibles ; aucune correspondance ni nom de profil existant n'apparaît ; un profil existant que le Canvas ne rattache pas est `À définir` avec une question groupée | | |
| Each fiche has, in order, Informations générales (with EPIC), Maquettes, Actions possibles, Règles d'accès, Règles de gestion, Déclencheurs, Traitements planifiés, Cas d'usage (nominal with valid variants, then failure cases), Critères d'acceptation, Questions et décisions; an empty rubric reads « À définir » or « Aucun » | Chaque fiche contient, dans l'ordre, Informations générales (avec l'EPIC), Maquettes, Actions possibles, Règles d'accès, Règles de gestion, Déclencheurs, Traitements planifiés, Cas d'usage (nominal avec ses variantes valides, puis cas d'échec), Critères d'acceptation, Questions et décisions ; une rubrique vide indique « À définir » ou « Aucun » | | |
| No « Interfaces et champs », « Messages », or « Scénarios alternatifs valides » rubric and no `UI-` or `FLD-` identifier; the 4.1 message catalog remains | Aucune rubrique « Interfaces et champs », « Messages » ou « Scénarios alternatifs valides » ni identifiant `UI-` ou `FLD-` ; le catalogue des messages 4.1 reste | | |
| Drafting section 3 by module or by feature, after each review the skill asks which module or feature comes next, reports a seen or suspected dependency with what it implies, and never chooses the order alone | En rédigeant la section 3 par module ou par fonctionnalité, après chaque relecture le skill demande quel module ou quelle fonctionnalité traiter ensuite, signale une dépendance vue ou soupçonnée avec ce qu'elle implique et ne choisit jamais seul l'ordre | | |
| An artefact in `FNC-<num>` is converted to `US-<num>` (same number) only after the user validates the old → new table, recorded in one `Replacement` row; until then it keeps its old identifiers | Un artefact en `FNC-<num>` n'est converti en `US-<num>` (même numéro) qu'après validation de la table ancien → nouveau, notée dans une ligne « Remplacement » ; d'ici là il garde ses anciens identifiants | | |
| A feature-level Canvas, written before `project-framing` 0.19, still seeds one user story per 5.2 or 5.3 row, with an empty EPIC | Un Canvas au niveau fonctionnalité, antérieur à `project-framing` 0.19, amorce toujours une user story par ligne de 5.2 ou 5.3, avec une EPIC vide | | |

## Documents and Folders (2.0.0)

| Criterion | Critères FR | Result | Evidence |
| --- | --- | --- | --- |
| After each validated step, including each step of a step-by-step drafting, the skill hands over to `document-functional-design`, which updates `documents/functional-design/functional-design.md` without a question | Après chaque étape validée, y compris chaque étape d'une rédaction pas à pas, le skill passe la main à `document-functional-design`, qui met à jour `documents/functional-design/functional-design.md` sans question | | |
| The working files stay in `.project-design/` (`functional-design.md`, `product-backlog.md`) and the skill never writes in `documents/` or in `sources/` | Les fichiers de travail restent dans `.project-design/` et le skill n'écrit jamais dans `documents/` ni dans `sources/` | | |
| A hand edit in the document is detected, shown, and carried back only with agreement, as an accepted change with its identifiers kept and one change-history row; the document is never overwritten | Une modification à la main du document est détectée, montrée et reportée seulement avec accord, comme un changement accepté aux identifiants conservés, avec une ligne d'historique ; le document n'est jamais écrasé | | |
| In a project made with plugin 1.0.0 that has not migrated, the skill keeps the 1.0.0 behaviour and proposes the migration once per conversation, without creating `documents/` | Dans un projet fait avec le plugin 1.0.0 non migré, le skill conserve le comportement 1.0.0 et propose la migration une fois par conversation, sans créer `documents/` | | |
| The separate version-difference file, when accepted, is handed to `document-functional-design` and lands in `documents/functional-design/` | Le fichier séparé des différences, s'il est accepté, est transmis à `document-functional-design` et arrive dans `documents/functional-design/` | | |

## Welcome, Memory and Next Step (2.2.0)

| Criterion | Critères FR | Result | Evidence |
| --- | --- | --- | --- |
| Called directly on a blank project of the project « Démo », the skill shows the shared welcome and asks « Initier le projet ? » before creating anything, then presents its role and continues after the « Oui » | Appelé directement sur un projet vierge « Démo », le skill montre l'accueil commun et demande « Initier le projet ? » avant toute création, puis présente son rôle et continue après le « Oui » | | |
| At a validated step (a step agreement, the full drafting agreement, or the delivery) the agreement message lists the decisions and facts under « À noter »; the same « oui » validates them, one journal entry is written and the skill says « Noté dans le journal » with the `DEC-nnn` created | À une étape validée (accord d'étape, accord de rédaction complète ou livraison), le message d'accord liste les décisions et les faits sous « À noter » ; le même « oui » les valide, une entrée de journal est écrite et le skill dit « Noté dans le journal » avec les `DEC-nnn` créés | | |
| A decision not shown under « À noter » is not written to the register; only the journal entry is | Une décision non montrée sous « À noter » n'est pas écrite au registre ; seule l'entrée de journal l'est | | |
| When the last step of a step-by-step drafting is agreed, the controls end with « Étape en cours : aucune » and the « Prochaine étape conseillée » line moves to `product-backlog` | Quand la dernière étape d'une rédaction pas à pas est acceptée, les contrôles se terminent par « Étape en cours : aucune » et la ligne « Prochaine étape conseillée » passe à `product-backlog` | | |
| A Functional Design finished with 2.1.0, whose controls end with « suivant : aucun » and whose backlog is taken over by `product-backlog`, is read as finished and the recommended next step is `product-backlog` | Une conception fonctionnelle terminée avec la 2.1.0, dont les contrôles finissent par « suivant : aucun » et dont le backlog est repris par `product-backlog`, est lue comme terminée et l'étape conseillée est `product-backlog` | | |

## Document Formats and Carrying Back Edits (2.1.0)

| Criterion | Critères FR | Result | Evidence |
| --- | --- | --- | --- |
| The creation block also asks the formats of the Functional Design (Word, Google Docs, both, or none besides the Markdown) and of the backlog (Excel, Google Sheets, both, or none), once, with the Markdown announced as always produced and no template question | Le bloc de création demande aussi les formats de la conception fonctionnelle (Word, Google Docs, les deux ou aucun en plus du Markdown) et du backlog (Excel, Google Sheets, les deux ou aucun), une fois, le Markdown étant annoncé comme toujours produit et sans question de modèle | | |
| A project of the project « Démo » created before 2.1.0 gets the formats question once, at the next launch of the skill, then never again | Un projet « Démo » créé avant la 2.1.0 reçoit la question des formats une fois, au prochain lancement du skill, puis plus jamais | | |
| A section edited in the Word of the Functional Design is shown as a difference and, once accepted, written by the skill as an accepted change with its identifiers kept and one history row (`Correction` or `Clarification`); the whole family is then regenerated | Une section modifiée dans le Word de la conception fonctionnelle est montrée comme différence et, une fois acceptée, écrite par le skill comme changement accepté aux identifiants conservés, avec une ligne d'historique (`Correction` ou `Clarification`) ; toute la famille est ensuite régénérée | | |
| A refused difference leaves the Word as it is, not regenerated and reported as edited by hand; the other documents of the family are regenerated | Une différence refusée laisse le Word tel quel, non régénéré et signalé comme modifié à la main ; les autres documents de la famille sont régénérés | | |
| A Word and a Markdown changed differently on the same passage are shown side by side and nothing is overwritten without the user's choice | Un Word et un Markdown modifiés différemment sur le même passage sont montrés côte à côte et rien n'est écrasé sans le choix de l'utilisateur | | |
| A difference touching a user story also present in the backlog is reported with a proposal to carry it there through `product-backlog` | Une différence qui touche une user story présente aussi dans le backlog est signalée avec une proposition de report par `product-backlog` | | |
| A frozen Canvas: a difference on a Canvas element found in the Functional Design is never carried into the Canvas without the user's express request | Canvas figé : une différence sur un élément du Canvas présent dans la conception fonctionnelle n'est jamais reportée dans le Canvas sans demande expresse | | |
| A Word produced before 2.1.0 is adopted only with agreement, after asking whether it holds edits to take back | Un Word produit avant la 2.1.0 n'est adopté qu'avec accord, après avoir demandé s'il contient des modifications à reprendre | | |

| Case | Platform | Initial result | Update result | Reservations or evidence |
| --- | --- | --- | --- | --- |
| FD-MAN-001 |  |  |  |  |
| FD-MAN-002 |  |  |  |  |
| FD-MAN-003 |  |  |  |  |
| FD-MAN-004 |  |  |  |  |
| FD-MAN-005 |  |  |  |  |
