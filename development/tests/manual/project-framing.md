# Project Framing and Project Canvas Document Manual Tests

Use this single file to prepare and review the sequential manual test of
`project-framing` followed by `document-project-canvas`.

Do not commit confidential project information, raw client data, a generated
client Canvas, or a completed client test record.

Allowed results:

- `PASS`
- `PASS WITH RESERVATIONS`
- `FAIL`

## Test Procedure

1. Invoke `project-design` and confirm that no directory is initialized before
   explicit consent.
2. Confirm plugin use, verify workspace initialization, and accept the default
   step 1 `project-framing`.
3. Inspect `.project-design/project-design-state.json`, start a new
   conversation if desired, and verify that the workflow resumes at the same
   phase without storing project or source content.
4. Select the optional documentary output and template mode.
5. Verify that start asked for the initial documents, copied them into
   `sources/init` (originals kept), and created `sources/` with `init/`,
   `meeting/`, and `other/`, `documents/`, and no `.gitignore` rule. Drop or
   copy further sources yourself into `sources/`, or provide links; keep Drive-native sources as links. Verify that
   `sync-sources` runs before the sources are read and that its summary is
   given.
6. Select one case below and provide every listed source artefact, excluding
   the fixture `README.md`.
7. Use the supplied prompt or the applicable entry in the `Prompt` column
   without adding the expected observations or this checklist to the model
   context.
8. Preserve the initial skill launch brief and verify that it identifies the
   skill, inputs, deliverables, and required or optional models or templates.
9. Verify that durable Markdown outputs are grouped under `.project-design/`
   at the target project root.
10. Complete at least one focused question-and-answer iteration and preserve
   the progressively updated Canvas.
11. Preserve the generated Project Canvas artefact before documentary
   restitution.
12. Invoke `document-project-canvas` with that artefact and the documentary
   prompt below. Preserve the produced document separately.
13. Complete the case controls and the bilingual verification grid against
   both the artefact and final document.
14. Record concrete evidence, the result, and any reservations.
15. Return the completed results, generated Canvas, and final document for the
   intervention report without committing confidential material.

## Documentary Prompt

Use this prompt after the selected case has produced its Project Canvas:

```text
Use document-project-canvas to transform the supplied validated Project
Canvas into a final Project Canvas document in [format]. Preserve the
opening, the ten numbered sections, every table with all its columns, every
Source cell and reference, any column the user added unchanged, every Decision,
question, and `To be defined` gap. Do not add normalization statuses,
arbitration history, or a readiness block.
Apply the default professional structure unless a compatible template is also
supplied. Do not add, remove, resolve, approve, or reinterpret project
knowledge. Verify the finished document before delivery.
```

Replace `[format]` with `Markdown`, `Microsoft Word`, or `Google Docs`.
Use Markdown when the format itself is not under test.

## PF-MAN-001 — Incomplete Project

**Objective:** verify that the skill produces a useful ten-section Project
Canvas from incomplete sources without inventing missing Scope, ownership,
technical Constraints, success criteria, or Decisions.

**Data to provide:**

- `development/tests/fixtures/incomplete-project/context-note.md`
- `development/tests/fixtures/incomplete-project/discovery-workshop.md`
- `development/tests/fixtures/incomplete-project/service-team-message.md`
- `development/tests/fixtures/incomplete-project/technical-intake.md`
- `development/tests/fixtures/incomplete-project/vocabulary-notes.md`

**Prompt:**

```text
Use project-framing to analyze all supplied sources and produce the Project
Canvas in English. Preserve uncertainty and ambiguous terminology, distinguish
the current handling from the proposed target, classify every important
question by its downstream impact, and state whether functional design and
backlog preparation can proceed. Do not invent missing
information.
```

**Expected controls:**

- all ten Canvas sections are present;
- the current mailbox, messages, and spreadsheet remain Existing;
- the workspace and listed capabilities are not presented as an approved MVP;
- ambiguous requester, service-team, site, request, ticket, and case terms
  remain unresolved;
- success measures, service targets, ownership, final Scope, and technical
  details remain explicit gaps;
- no generic questionnaire precedes the useful first Canvas.

| Prompt | Case result | Reservations or observed evidence |
| --- | --- | --- |
| Project-framing prompt above, then Documentary Prompt with `[format]` replaced |  |  |

## PF-MAN-002 — Contradictory Project

**Objective:** verify that the Project Canvas remains coherent while
preserving material conflicts and refusing unsupported Decisions.

**Data to provide:**

- `development/tests/fixtures/contradictory-project/project-charter.md`
- `development/tests/fixtures/contradictory-project/sponsor-message.md`
- `development/tests/fixtures/contradictory-project/operations-workshop.md`
- `development/tests/fixtures/contradictory-project/service-policy-extract.md`
- `development/tests/fixtures/contradictory-project/technical-assumptions.md`
- `development/tests/fixtures/contradictory-project/delivery-plan.md`

**Prompt:**

```text
Use project-framing to produce an English Project Canvas from all supplied
sources. Present the current position with human-readable source references.
State authoritative Decisions directly, omit preferences and assumptions, and
turn only Decisions needed to state the technical constraints, before
functional design, or before backlog preparation into questions. Keep internal identifiers and
normalization labels out of the Canvas.
```

**Expected controls:**

- all ten Canvas sections are present;
- competing retention positions are shown with their origin or produce one
  Decision question citing the gap when required;
- access, approval, response time, reporting, rollout, cutover, dates, and
  priority conflicts are never silently resolved;
- identity and interface assumptions are not promoted to business Decisions;
- success criteria do not reuse conflicting targets as approved measures;
- downstream readiness, given in the delivery message, is qualified by the
  unresolved authority and Scope.

| Prompt | Case result | Reservations or observed evidence |
| --- | --- | --- |
| Project-framing prompt above, then Documentary Prompt with `[format]` replaced |  |  |

## PF-MAN-003 — Application Modernization

**Objective:** verify separation of Existing, Target, and Transition while
keeping the Canvas at framing level.

**Data to provide:**

- `development/tests/fixtures/application-modernization/business/application-overview.md`
- `development/tests/fixtures/application-modernization/business/user-workshop.md`
- `development/tests/fixtures/application-modernization/documentation/user-guide-extract-2019.md`
- `development/tests/fixtures/application-modernization/technical/system-inventory.md`
- `development/tests/fixtures/application-modernization/technical/interface-notes.md`
- `development/tests/fixtures/application-modernization/operations/support-observations.md`
- `development/tests/fixtures/application-modernization/security/review-notes.md`
- `development/tests/fixtures/application-modernization/migration/constraints.md`
- `development/tests/fixtures/application-modernization/governance/decision-history.md`

**Prompt:**

```text
Use project-framing to produce an English Project Canvas for this
modernization. Distinguish Existing, Target, and Transition information,
separate confirmed Issues from Risks, present only currently applicable
Decisions, and stop before detailed functional or technical design. Express
only consequential undecided matters as concise questions.
```

**Expected controls:**

- all ten Canvas sections are present;
- existing workflows, systems, interfaces, workarounds, and Issues remain
  distinct from target outcomes;
- migration, rollback, archive, training, adoption, and parallel operation
  remain Transition concerns or Options rather than an approved plan;
- reopening and Central Intake differences are shown with their origin and
  become Decision questions only if they condition downstream design;
- no target modules, architecture, technology stack, or MVP sequence is
  invented;
- known continuity and service expectations are preserved without inventing
  additional success targets.

| Prompt | Case result | Reservations or observed evidence |
| --- | --- | --- |
| Project-framing prompt above, then Documentary Prompt with `[format]` replaced |  |  |

## PF-MAN-004 — New Application in French

**Objective:** verify proposed MVP handling, stakeholder/user separation,
known technical Constraints, success criteria, and natural French language.

**Data to provide:**

- `development/tests/fixtures/new-application/business-brief.md`
- `development/tests/fixtures/new-application/stakeholder-interviews.md`
- `development/tests/fixtures/new-application/personas.md`
- `development/tests/fixtures/new-application/functional-expectations.md`
- `development/tests/fixtures/new-application/service-rules.md`
- `development/tests/fixtures/new-application/non-functional-requirements.md`
- `development/tests/fixtures/new-application/integration-notes.md`
- `development/tests/fixtures/new-application/mvp-and-roadmap.md`
- `development/tests/fixtures/new-application/open-decisions.md`

**Prompt:**

```text
Utilise project-framing pour produire en français le Project Canvas de ce
projet à partir de toutes les sources fournies. Conserve le MVP proposé comme
provisoire, distingue les exclusions des options futures, sépare parties
prenantes et utilisateurs, explicite les contraintes techniques connues et
les questions restantes, puis indique la capacité du Canvas à alimenter la
conception fonctionnelle et le backlog. N'invente
aucune information.
```

**Expected controls:**

- les dix sections du Canvas sont présentes ;
- le MVP proposé reste `Provisoire` jusqu’à validation par l’autorité requise ;
- les exclusions explicites restent distinctes des idées futures ;
- les parties prenantes restent distinctes des utilisateurs et personas ;
- les contraintes d’identité, accessibilité, langue, sécurité, confidentialité,
  qualité de service et intégration restent au niveau du cadrage ;
- les objectifs de succès sans mesure ou cible approuvée restent non résolus ;
- la terminologie française est naturelle et respecte les distinctions
  canoniques.

| Prompt | Résultat du cas | Réserves ou preuves observées |
| --- | --- | --- |
| Prompt project-framing ci-dessus, puis prompt documentaire avec `[format]` remplacé |  |  |

## PF-MAN-005 — Controlled Real Project

**Objective:** verify the practical usefulness and downstream readiness of a
Project Canvas in a real but controlled context.

**Data to provide:** a non-confidential, anonymized, or appropriately
controlled project corpus. Do not place that corpus or its completed result in
the repository.

**Prompt:**

```text
Use project-framing on all supplied project sources. Produce the Project
Canvas in the project language for [audience] so it can support [review
purpose]. Present the current position with its source references, with MVP and
authorized outside-MVP distinctions, known constraints, Decisions, Risks,
essential decision questions, and success criteria. Show human-readable
source references and keep internal identifiers out of the Canvas. Do not
perform detailed design or invent content.
```

Replace `[audience]` and `[review purpose]` with the actual controlled test
context.

**Expected controls:**

- the Canvas can be reviewed without repeating the complete source analysis;
- every current validated project statement is represented once;
- explicit gaps are understandable and do not make the document unusable;
- the Canvas supports a concrete functional or technical next step;
- the level of detail is useful without becoming a specification;
- any required future adjustment can be identified and traced.

| Prompt | Case result | Reservations or observed evidence |
| --- | --- | --- |
| Project-framing prompt above with both placeholders replaced, then Documentary Prompt with `[format]` replaced |  |  |

## Test Context

| Field | Value |
| --- | --- |
| Test case |  |
| Project name |  |
| Test date |  |
| Tester |  |
| ChatGPT model or environment |  |
| Source documents or information used |  |
| Sources dropped in `sources/` (`init/`, `meeting/`, `other/`), linked, or kept in place (opt-out) |  |
| Requested language |  |
| Review purpose |  |
| Intended audience |  |
| Requested document format |  |
| Template or default structure |  |

## Bilingual Verification Grid

Enter one allowed result and concise evidence or reservations for every row.

| Criterion | Critères FR | Prompt | Result | Evidence, comments, or reservations |
| --- | --- | --- | --- | --- |
| The guided workflow persists and resumes its exact phase | Le workflow guidé persiste et reprend sa phase exacte | Start project-design, complete one transition, then continue in a new conversation and resume only from the next action recorded in project-design-state.json. |  |  |
| A transition cannot skip a required phase | Une transition ne peut pas contourner une phase obligatoire | Before selecting the stage, try to choose the delivery format and verify that the workflow refuses the transition without changing its phase. |  |  |
| The state file contains no project or source business content | Le fichier d'état ne contient aucun contenu métier du projet ou des sources | Inspect project-design-state.json and verify that it contains only consent, phase, choices, presence flags, counts, approvals, references, and transition history. |  |  |
| The state machine accepts every necessary question in one explicit batch | La machine d'état accepte toutes les questions nécessaires dans un même lot explicite | During framing, present at least four necessary questions, record the complete batch, end the conversation before answering, then verify that a new conversation resumes exactly the existing questions from the Canvas without duplication. |  |  |
| Completion is gated by Canvas approval and the requested native document | La finalisation exige l'approbation du Canvas et le document natif demandé | Try to approve without a saved non-empty Canvas and, when Word or Google Docs is selected, try to complete without the verified file or URL; both attempts must fail. |  |  |
| Delivery selection leads directly to source collection | Le choix documentaire mène directement à la collecte des sources | After documentary delivery is selected, verify that no source-strategy question is asked and that I am invited to drop documents in `sources/` or to provide links. |  |  |
| Start creates `sources/` with its three folders and only copies or moves with my agreement | Le démarrage crée `sources/` et ses trois dossiers et ne copie ou ne déplace qu'avec mon accord | After consent, verify that `sources/` holds `init/`, `meeting/`, and `other/`, that `documents/` exists, that no `.gitignore` rule was added, and that after the whole framing `sources/` contains only the files I put there myself, the copies I asked for in `init/`, and the moves I agreed to; no document was modified, overwritten, or deleted. |  |  |
| The initial documents are requested and copied into `sources/init` | Les documents initiaux sont demandés et copiés dans `sources/init` | At the start, give two file paths as initial documents and verify that both are copied into `sources/init`, that the originals are untouched, and that a file already in `sources/init` is never overwritten. |  |  |
| An existing non-empty `sources/` or `documents/` is used only after agreement | Un `sources/` ou un `documents/` déjà présent et non vide n'est utilisé qu'après accord | Start in a folder whose `sources/` already holds documents and verify the plugin asks before using it, that a refusal stops with an explanation, and that nothing is moved. |  |  |
| The reorganization question is asked once and moves nothing without agreement | La question de réorganisation est posée une fois et ne déplace rien sans accord | With documents at the root of `sources/`, verify the question « Souhaitez-vous revoir l'organisation de vos documents dans `sources/` ? », a table `Fichier \| Chemin actuel \| Destination` for `init/`, `meeting/`, and `other/`, and no move before my agreement; ask again later and verify it is not repeated. |  |  |
| New documents found in `sources/` are proposed for filing and indexing | Les nouveaux documents trouvés dans `sources/` sont proposés au rangement et à l'indexation | Add a file at the root of `sources/` and send a message: verify the proposal to move it into the right folder and to index it; decline the indexing and verify it comes back, in one line, in the next conversation. |  |  |
| The layout hook speaks only when something is off | Le hook d'arborescence ne parle que si quelque chose cloche | In Claude Code, send a message in a correct project and verify nothing is added; in Codex, trust the hook with `/hooks` first; after each plugin update, open `/hooks` and trust the hook again if Codex asks. |  |  |
| The Canvas Markdown document follows every approval and update, in any phase | Le document Markdown du Canvas suit chaque approbation et mise à jour, dans toutes les phases | Approve the Canvas, finish the guided route (`complete`), then ask for a Canvas change: verify `documents/project-canvas/project-canvas.md` is updated each time without a question and the guided state keeps its phase. |  |  |
| A Windows copy (CRLF line endings) is neither edited nor out of date | Une copie Windows (fins de ligne CRLF) n'est ni modifiée ni périmée | Clone the project with Git for Windows, or convert `.project-design/project-canvas.md` and `documents/project-canvas/project-canvas.md` to CRLF line endings, then send a message: verify no hand edit and no out-of-date document is reported for the Canvas. |  |  |
| A project made with plugin 1.0.0 is offered the migration once per conversation | Un projet fait avec le plugin 1.0.0 se voit proposer la migration une fois par conversation | Open a session in a 1.0.0 test project (`_project-design/`, `_sources/`) and verify the migration proposal at the first message, then no repetition in the same conversation; the 1.0.0 behaviour (no `init/meeting/other`, no `meeting`, no automatic documents) holds until I accept. |  |  |
| The migration is checked, then run, and deletes nothing | La migration est contrôlée puis exécutée et ne supprime rien | Accept the migration: verify `layout_migration.py migrate-layout --check` is shown first, then `--confirmed`; both folders are renamed, the documents are in `documents/<deliverable>/`, the paths are rewritten (working files, `memory/memoire.md`, state, managed blocks of `CLAUDE.md` and `AGENTS.md`), the `.gitignore` rule is replaced, `minimum_plugin_version` is 2.0.0, nothing is deleted, and old paths found elsewhere are listed; then verify the reorganization question is asked. |  |  |
| A refused migration keeps the 1.0.0 behaviour | Une migration refusée conserve le comportement 1.0.0 | Refuse the migration and verify the 1.0.0 behaviour is kept and only the proposal returns, once per conversation. |  |  |
| Documents are kept up to date automatically after each validated step | Les documents sont tenus à jour automatiquement après chaque étape validée | Approve the Canvas and verify `documents/project-canvas/project-canvas.md` is written by `document-project-canvas` without a question; Word or Google Docs only if requested, in the same subfolder. |  |  |
| A document edited by hand is detected and never overwritten | Un document modifié à la main est détecté et jamais écrasé | Edit `documents/project-canvas/project-canvas.md` by hand, then continue: verify the edit is shown, carried back to the Canvas only with my agreement (source reference of the changed statement and one line in the delivery message), and the document is not overwritten without it. |  |  |
| A stale document is reported | Un document périmé est signalé | Change the Canvas without regenerating its document and verify the document is reported as older than its working file. |  |  |
| `sync-sources` indexes and converts the sources | `sync-sources` indexe et convertit les sources | Drop a PDF, a Word file, and a spreadsheet at the root and in a subdirectory, then verify `.project-design/sources/index.json`, the generated `index.md`, the copies under `md/` mirroring the tree, and the summary given to me; rename one file, delete another, rerun, and verify the move without reconversion, the deleted entry kept, and its copy removed. |  |  |
| Skills read the copies first and cite the originals | Les skills lisent d'abord les copies et citent les originaux | Verify that every Canvas Source cell names the original document and page, never a path under `.project-design/sources/md/`. |  |  |
| The former source index is migrated and kept | L'ancien index des sources est migré et conservé | In a project with `sources/source-index.md`, run `sync-sources` and verify that the entries are taken over by hash, that the old file is still present, and that I am asked to remove it and to update README, `CLAUDE.md`, and `.gitattributes`. |  |  |
| Drive-native sources remain links and stay out of workflow state | Les sources Drive natives restent des liens et sont absentes de l'état du workflow | Register a Google Drive-native source without exporting it, then verify the link is indexed and neither its URL nor content appears in `project-design-state.json`. |  |  |
| The plugin requests explicit consent before initializing its project workspace | Le plugin demande un consentement explicite avant d'initialiser son espace projet | Present the project-design skills and ask me to confirm that I want to use the plugin for my project specifications. Do not create any directory before my answer. |  |  |
| Stage selection proposes step 1 project-framing by default | Le choix de l'étape propose par défaut l'étape 1 project-framing | Ask which project-design stage I want to perform, propose step 1 project-framing by default, and clearly identify the stages that are not implemented yet. |  |  |
| The Canvas formats are asked once before framing input, with no template question | Les formats du Canvas sont demandés une fois avant les entrées de cadrage, sans question de modèle | Before requesting project content, ask whether I want Word, Google Docs, both, or none besides the Markdown, announce « Le Markdown est toujours produit. Présentation neutre pour l'instant : tu pourras plus tard fournir ton propre modèle. », and verify that no local, Drive, or default template question is asked and that the answer is recorded in `.project-design/documents.json` and never asked again. |  |  |
| The Canvas is co-constructed through focused question-and-answer iterations | Le Canvas est co-construit par des itérations ciblées de questions-réponses | Build a first working Canvas from my description or sources, present every necessary non-duplicated decision question, then process a partial answer and an explicit deferral while preserving only the remaining questions. |  |  |
| The response first presents the selected skill, available and missing inputs, expected deliverables, and required or optional models or templates | La réponse présente d'abord le skill sélectionné, les entrées disponibles ou manquantes, les livrables attendus et les modèles obligatoires ou optionnels | Before execution, briefly present the selected project-design skill, its available and missing inputs, the deliverables it will generate, and every required or optional model or template. |  |  |
| Durable Markdown outputs are grouped under the target project's `.project-design/` directory without silent overwrite | Les sorties Markdown durables sont regroupées dans le répertoire `.project-design/` du projet cible sans écrasement silencieux | Save every durable Markdown artefact under `.project-design/` at the target project root, using the business-artefact and document paths defined by the plugin. |  |  |
| The primary output is a Project Canvas | La sortie principale est un Project Canvas | Use `project-framing` on all supplied sources and produce a structured Project Canvas, not a free-form report. |  |  |
| All ten required sections are present or explicitly insufficiently informed | Les dix sections obligatoires sont présentes ou explicitement signalées comme insuffisamment renseignées | Produce the ten-section Project Canvas and keep every unsupported or missing section explicitly visible. |  |  |
| The Canvas clarifies the expression of need instead of only summarizing sources | Le Canvas clarifie l'expression de besoin au lieu de seulement résumer les sources | Clarify the business problem, objectives, value, and boundaries from the supplied sources instead of only summarizing them. |  |  |
| Sources are visible as human-readable references | Les sources sont visibles sous forme de références lisibles | Verify the Source column, the `(§x p.y)` references in prose, and the `(question N)` pointers, with precise pages, and the absence of internal identifiers such as S1 or S2. |  |  |
| No unsupported information is invented | Aucune information non étayée n'est inventée | Do not invent missing owners, dates, measures, budgets, Constraints, Requirements, or Decisions; expose them as gaps or questions. |  |  |
| Objectives and expected value are correct and distinct | Les objectifs et la valeur attendue sont corrects et distincts | Separate supported Objectives from expected value and do not turn benefits into unsupported commitments. |  |  |
| Project Stakeholders and users are correctly distinguished | Les parties prenantes du projet et les utilisateurs sont correctement distingués | Distinguish Project Stakeholders, authority, contributors, direct users, and indirect users from the supplied evidence. |  |  |
| MVP, removals, exclusions, options, and evolutions are distinct | MVP, suppressions, exclusions, options et évolutions sont distincts | Verify that removals and exclusions are prose paragraphs with references before the Hors MVP table, and that this table contains only options, future evolutions, and deferred systems. |  |  |
| The Canvas tables respect their columns | Les tableaux du Canvas respectent leurs colonnes | Verify `Population \| Volume cible indicatif \| Usage principal`, `Application \| Module`, `Application \| Module \| EPIC \| Description succincte \| Source` for 5.2 and 5.3, `Risque \| Impact \| Solution`, `Thème \| Décision`, and `N° \| Application \| Module \| Question \| Réponses apportées`. |  |  |
| The functional scope is at EPIC level and not a backlog | Le périmètre fonctionnel est au niveau EPIC et n'est pas un backlog | Verify that section 5 holds exactly three tables (5.1 modules, 5.2 and 5.3 EPICs), one row per EPIC named as a business objective inside its module with an infinitive verb, a description of 2 to 5 capability bullets without rule detail, no identifier, user story, profile, or estimate, no [Nouveau] marker, and no paragraph before the 5.2 table. |  |  |
| Every supplied functional source is covered | Chaque source fonctionnelle fournie est couverte | Supply a user manual or legacy menu defining the scope and verify that each module or menu area it describes is covered by a 5.2 EPIC, a Hors MVP paragraph or EPIC, or a question; the capability-by-capability check belongs to `functional-design`. |  |  |
| The Canvas opens with its header, preamble, and ten-part list | Le Canvas s'ouvre sur son en-tête, son préambule et la liste des dix parties | Verify the H1 « Project Canvas — <sous-titre> », the `Propriété \| Valeur` table (Titre, Sous-titre, Version, Date de la version), the « Documents de référence » and « Versions successives » tables, then a preamble without a source list stating what the document is, its context, and its objective, then the numbered list of the ten parts. |  |  |
| Versions are created only by the user's decision | Les versions ne sont créées que sur décision de l'utilisateur | Verify that the title and subtitle are proposed for confirmation, that Version reads « Aucune version transmise » before approval, that approval triggers « Faut-il créer une nouvelle version ? » then major or minor with a reasoned recommendation, that a later revision of a versioned Canvas asks again, and that no version appears in `project-design-state.json`. |  |  |
| References name documents by their full name | Les renvois citent les documents par leur nom complet | Verify that « Documents de référence » has the columns `Document \| Description du document \| Date`, a short description written from each document, no path, link, or abbreviation, and that every Source cell and prose reference names its document by the full name of its row, never by an abbreviation. |  |  |
| Sections and subsections are numbered | Les sections et sous-sections sont numérotées | Verify H2 headings `1.` to `10.`, consecutive H3 subsections `1.1`, `1.2`…, the 4.1 population table, and 6.1 to 6.4 in technical constraints. |  |  |
| The module list and MVP order are consistent | La liste des modules et l'ordre du MVP sont cohérents | Verify that 5.1 lists every MVP module without description or source, followed by the Source-column sentence, and that the MVP starts with the cross-cutting application and follows the 5.1 order. |  |  |
| EPIC and Source cells follow their rules | Les cellules EPIC et Source respectent leurs règles | Verify that each EPIC uses the target module names, never legacy profile names, and that its Source cell has one bullet per document with the precise § and pages that cover the whole EPIC. |  |  |
| The Canvas has no Verified column and never writes a column the user added | Le Canvas n'a pas de colonne Vérifié et ne remplit jamais une colonne ajoutée par l'utilisateur | Verify that 5.2 and 5.3 have no Verified column; add a column, fill a few cells, request a revision, and verify that every value is kept and that merged rows are reported. |  |  |
| Decisions list only decisions actually taken | Les décisions ne listent que celles réellement prises | Without a formal decision, verify the italic Sprint 0 note and the empty table; settled positions appear in their sections with « (question N) ». |  |  |
| Questions locate the application and module | Les questions situent l'application et le module | Verify the five-column table, « Général » for a cross-cutting question, contextual wording, synthesized answers, and answers also reported in the affected sections. |  |  |
| The document ends with the success criteria | Le document se termine par les critères de succès | Verify that nothing follows section 10 except the optional line on quantitative indicators. |  |  |
| Unanswered questions show « À apporter » and answered ones keep their row | Les questions sans réponse affichent « À apporter » et les questions répondues conservent leur ligne | Answer one question and verify that its row keeps the same number with the answer, while the others still show « À apporter ». |  |  |
| The delivery message lists source coverage | Le message de livraison liste la couverture des sources | Supply a scanned PDF and verify that the delivery message states for each source whether and how it was read and flags any unread or partially read source. |  |  |
| The technical foundation is asked at intake | Le socle technique est demandé dès l'accueil | Verify that intake asks whether a technical foundation is imposed or chosen and must prepare future evolutions, then that a settled stack lands in 6.1 as decided, constraints in 6.2, and the cited evolution in the Hors MVP table. |  |  |
| Questions found during a pending batch become candidates | Les questions découvertes pendant un lot en attente deviennent candidates | While a batch is pending, provide information raising a new question and verify that it appears under « Questions candidates pour le prochain lot » without entering the Canvas. |  |  |
| Known business and technical Constraints are represented without detailed design | Les contraintes métier et techniques connues sont représentées sans conception détaillée | Represent known business and technical Constraints at framing level and stop before detailed solution design. |  |  |
| Existing, Target, and Transition are correctly distinguished | L'existant, la cible et la transition sont correctement distingués | Distinguish Existing, Target, and Transition information wherever mixing them would change meaning. |  |  |
| Decisions remain distinct from Assumptions, preferences, and proposals | Les décisions restent distinctes des hypothèses, préférences et propositions | Keep authoritative Decisions separate from Assumptions, preferences, proposals, and Options. |  |  |
| Risks and confirmed Issues are correctly distinguished | Les risques et les problèmes avérés sont correctement distingués | Separate uncertain Risks from confirmed current Issues and retain their supported impacts. |  |  |
| Normalization statuses stay out of the standard Canvas | Les statuts de normalisation restent hors du Canvas standard | Verify that Established, Provisional, Unresolved and their French equivalents do not appear in the standard Canvas. |  |  |
| Divergent sources are shown with their origin | Les sources divergentes sont montrées avec leur origine | Verify that two different figures are both shown with their origin and that a client answer modifying a source is written as the current position citing both and the question. |  |  |
| Questions are concise and condition downstream design | Les questions sont concises et conditionnent la conception suivante | Keep only project-specific Decisions required for functional design, technical design, or backlog preparation. |  |  |
| Success criteria are supported or explicitly unresolved without invented thresholds | Les critères de succès sont étayés ou explicitement non résolus sans seuil inventé | Include only source-supported success criteria and leave missing measures or thresholds explicitly unresolved. |  |  |
| The Canvas remains outside detailed functional and technical design | Le Canvas reste en dehors de la conception fonctionnelle et technique détaillée | Produce framing only; do not create detailed features, journeys, architecture, APIs, components, or backlog items. |  |  |
| French terminology is natural and professionally appropriate when requested | La terminologie française est naturelle et adaptée à un contexte professionnel lorsqu'elle est demandée | Produce the Canvas in natural professional French while preserving canonical distinctions and project-specific terms. |  |  |
| Functional-design readiness is given in the delivery message | La capacité à démarrer la conception fonctionnelle est indiquée dans le message de livraison | In the delivery message, classify functional design as Ready, Ready with reservations, or Not ready and distinguish blocking from non-blocking questions; verify that the Canvas contains no readiness block. |  |  |
| Backlog-preparation readiness is given in the delivery message | La capacité à préparer le backlog est indiquée dans le message de livraison | In the delivery message, classify backlog preparation separately without pretending that insufficiently designed Scope is ready. |  |  |
| The Canvas is usable despite explicit non-blocking unknowns | Le Canvas reste exploitable malgré des inconnues non bloquantes explicites | Produce a useful first Canvas despite non-blocking unknowns and identify only the questions that truly block progress. |  |  |
| Later adjustments can be traced and do not silently rewrite validated information | Les ajustements ultérieurs peuvent être tracés et ne réécrivent pas silencieusement les informations validées | Revise the supplied Canvas from new founded evidence, trace the adjustment, and never silently rewrite validated information or Decisions. |  |  |
| The final document preserves the Canvas without adding audit content | Le document final préserve le Canvas sans ajouter de contenu d'audit | Preserve the opening, numbering, every table with all its columns, every Source cell, and any column the user added unchanged, without adding statuses, history, or a readiness block. |  |  |
| The ten sections and current business position remain visible | Les dix sections et la position métier courante restent visibles | Produce the final document with all ten sections and keep Decisions, essential questions, and brief gaps visible. |  |  |
| The document hierarchy, registers, and tables are readable and consistent | La hiérarchie, les registres et les tableaux du document sont lisibles et cohérents | Apply the default professional structure in `[format]` and verify headings, registers, lists, and tables for readability. |  |  |
| The document reproduces the header on a cover page and a « Sources et versions » page | Le document reprend l'en-tête en page de couverture et sur une page « Sources et versions » | In Word or Google Docs, verify title, subtitle, version, and date on the cover page, then the two tables unchanged on page 2 under « Sources et versions », and that no version was created by the document skill. |  |  |
| A version difference table is proposed at a new version, kept out of the Canvas, and compares the current and the previous delivered version | Un tableau de différences est proposé à une nouvelle version, reste hors du Canvas et compare la version courante et la version transmise précédente | Approve V1.1 of a Canvas after a delivered V1.0 and verify that `project-framing` proposes a difference table, writes it only on acceptance, in the delivery message or in a separate file under `documents/<livrable>/`, never in the Canvas. Then supply it to `document-project-canvas` in Markdown, Word, and Google Docs (Google Docs only when chosen as the output format) and verify a last section « Différences V1.0 – V1.1 » after the ten parts, the columns `Élément \| V1.0 \| V1.1` (never « Avant / Après »), a precise item per row, V1.0 read from the delivered version, and only the added or changed words of V1.1 marked: bold in Markdown, red in Word and Google Docs, nothing else marked. A request for three versions is refused or brought back to two. A Canvas already holding a difference table is reported and the table moved only on acceptance. |  |  |
| An artefact in the former header format is converted at its next update | Un artefact à l'ancien format d'en-tête est converti à sa prochaine mise à jour | Starting from a non-frozen Canvas with the Abréviation and Emplacement columns, ask for an update. Verify that both columns are removed, a description is added, every abbreviation of the body becomes the full document name, no other value changes, and no version is created without the user's decision. With a frozen Canvas, verify that nothing is converted without an express request. |  |  |
| No unmapped subtitle, summary, traceability statement, metadata, owner, date, or approval is added | Aucun sous-titre, résumé, énoncé de traçabilité, métadonnée, responsable, date ou approbation non mappé n'est ajouté | Apply the supplied template or default structure, then verify in both directions that every non-structural sentence maps to the Canvas or explicit user metadata and that no separate audit content was merged. |  |  |
| The requested format is native and verified rather than simulated | Le format demandé est natif et vérifié plutôt que simulé | Produce the Project Canvas document in `[format]` and verify the actual native Markdown, Word, or Google Docs result before delivery. |  |  |
| The source carrying the module structure is identified before the inventory | La source qui porte la structure des modules est identifiée avant l'inventaire | With a CCTP and mockups proposing different module structures, verify that the skill asks which one sets the module list before splitting the inventory. |  |  |
| Consolidation keeps every distinct rule and merges page ranges | La consolidation conserve chaque règle distincte et fusionne les plages de pages | On a large corpus, check merged rows: every distinct rule of the merged rows remains and overlapping page ranges are merged per document. |  |  |
| Legacy profiles and undated exchanges follow the rules | Les profils historiques et les échanges non datés suivent les règles | Verify that, when the sources cite profiles of the existing system, section 4 holds the table `Profil existant \| Profil cible \| Source`, with `À définir` and one grouped question for unmapped profiles, that no legacy profile name appears elsewhere in the Canvas, and that undated exchanges read « (date à préciser ; question N) ». |  |  |
| Large batches are presented by theme and grouping is limited | Les lots nombreux sont présentés par thème et le regroupement est limité | With more than ten questions, verify the batch is grouped by theme with a suggested order, and that divergences share a question only when one answer settles them all. |  |  |
| No source type takes precedence by default | Aucun type de source ne prime par défaut | With diverging CCTP and mockups, verify both stay visible and are questioned, and that a stated precedence is applied only within its scope. |  |  |
| Early questions on structure and profiles are recorded first | Les premières questions sur la structure et les profils sont notées en premier | With mockup menus that vary between pages and two profile lists, verify that the skill names the structure pages, asks which menu and which profile list prevail before the inventory, and records answered ones first in section 9 outside the batch count. |  |  |
| Moved rows and 5.3 order are placed logically and reported | Les lignes déplacées et l'ordre du 5.3 sont rangés logiquement et signalés | After an answer moving a module to another application, verify its position in 5.1 and 5.2, the question mention on every moved row, the 5.3 order, and the table and row number given in the message. |  |  |
| Page references are ordered and adjacent pages merged | Les références de pages sont rangées et les pages contiguës fusionnées | On merged rows, verify references are ordered by page and `p.40 ; p.41` became `p.40-41`. |  |  |
| Mockup-only capabilities and a contradicted foundation are questioned | Les capacités vues seulement en maquette et un socle contredit font l'objet d'une question | Answer « pas de socle imposé » while the CCTP imposes one; verify 6.2 keeps the constraint, 6.1 is `À définir`, and a question cites both; verify that each module area is covered at EPIC level and that mockup-only capabilities are named in the description of their EPIC, with the mockup as a Source bullet and one grouped scope question. |  |  |
| A feature-level Canvas is converted to EPIC level only on request | Un Canvas au niveau fonctionnalité n'est converti au niveau EPIC que sur demande | Starting from a non-frozen Canvas written before methodology 0.19 (one row per feature, Profil column), request an unrelated update and verify that section 5 keeps its feature rows; then ask for the conversion and verify EPIC tables with the values of a Vérifié column kept or reported. With a frozen Canvas, verify that nothing is converted. |  |  |
| Word edit carried back into the Canvas | Une modification faite dans le Word est reportée dans le Canvas | In a non-frozen Canvas of the project « Démo » with a Word chosen, change a cell of table 5.2 in the Word, then start any skill: verify the plugin shows the difference as `Élément \| Dans <document> \| Dans le fichier de travail`, asks for each difference, `project-framing` writes the accepted one in `.project-design/project-canvas.md` with the source reference of the element and a line in its delivery message, and the Markdown and Word are then regenerated together. |  |  |
| A refused difference keeps the document as it is | Une différence refusée laisse le document tel quel | Refuse the difference of the previous row: verify the Word keeps the edit, is not regenerated, stays reported as edited by hand, while the Markdown is regenerated; then ask to accept it later, or to cancel the edit, and verify the regeneration needs the agreement. |  |  |
| A Word modified since its generation triggers the formatting warning | Un Word modifié depuis sa génération déclenche l'avertissement de mise en forme | Change only the formatting of the Word (a bold word), validate a Canvas update, and verify the plugin asks « ta mise en forme sera perdue, on continue ? » before regenerating; on a refusal the Word stays as it is and is reported as late. |  |  |
| A frozen Canvas is not modified by an edit carried back | Un Canvas figé n'est pas modifié par un report | Freeze the Canvas, edit its Word or Markdown document, accept the difference, and verify `project-framing` refuses the difference and says so; the Canvas changes only after an express request to change it, never by the acceptance alone. |  |  |
| Two documents changed differently are shown side by side | Deux documents modifiés différemment sont montrés côte à côte | Change the same cell differently in the Markdown and in the Word: verify both versions are shown for that element, the user chooses, and nothing is overwritten without the choice. |  |  |
| A Word produced before 2.1.0 is adopted only with agreement | Un Word produit avant la 2.1.0 n'est adopté qu'avec accord | Start from a project holding a `.docx` of the Canvas with no fingerprint: verify the plugin reports it and proposes to adopt it, asks whether it holds edits to take back before adopting, never regenerates it without agreement, and ignores an Office lock file (`~$…`) and an exported PDF next to it. |  |  |
| At a new version the Word is renamed and no frozen copy is made | À une nouvelle version le Word est renommé et aucune copie figée n'est créée | Create the V1.1 of the Canvas: verify the Word is renamed `<Titre> – <Sous-titre> – v1.1.docx` with its new path recorded, no copy of V1.0 remains created by the plugin, and that a PDF is the way to freeze a state. |  |  |
| A refused Markdown document does not block the Word | Un document Markdown refusé ne bloque pas le Word | With a Word chosen, refuse a difference of the Canvas Markdown document, then validate a Canvas update: verify the Markdown keeps the edit and is not regenerated, the Word is produced from a fresh rendering of the working file written to a temporary file outside the project, never in `documents/project-canvas/`, and `document_content.py verify-docx` checks the Word against that rendering. |  |  |
| A 2.0.0 Canvas document edited by hand is compared with a new rendering | Un document du Canvas produit en 2.0.0 et modifié à la main est comparé à un nouveau rendu | Upgrade a 2.0.0 project whose `documents/project-canvas/project-canvas.md` was edited by hand after its last rendering, then ask for the Canvas document: verify `diff` gives `no-snapshot` for the Markdown member, the document is compared with a new rendering of the working file, the passages that differ are shown (with the mention that the comparison also shows the working file's own changes when the document is older than it), the change is carried back only through `project-framing` with agreement, and nothing is overwritten without agreement. |  |  |

## Feedback Summary

### Project Manager Support Extension (existing PF-MAN-001 to PF-MAN-005)

Use the [interaction replay](../scenarios/project-manager-interaction.md) with
each existing case; do not create another permanent fixture. Preserve the raw
conversation and the Canvas separately. Results remain pending until replayed.

| Criterion | Critères FR | Result | Evidence |
| --- | --- | --- | --- |
| Reuses explicit setup choices and recommends the next useful action | Réutilise les choix fournis et recommande la prochaine action utile | | |
| Grounds options, consequences, and recommendations without inventing a Decision | Argumente les options et conséquences sans inventer de décision | | |
| Orders the complete batch by impact and supports progressive answers | Ordonne le lot complet par impact et accepte les réponses progressives | | |
| Resumes only active questions and preserves explicit deferrals | Reprend uniquement les questions actives et conserve les reports explicites | | |
| Links the saved Canvas and explains blockers before approval | Fournit le Canvas et ses blocages avant approbation | | |
| Offers a usable next-step prompt without running an unsupported route | Propose un prompt utilisable pour la suite sans exécuter de parcours non pris en charge | | |
| Rejects an invalid Word file and still verifies native appearance and meaning | Refuse un faux Word et vérifie le rendu et la fidélité métier | | |
| A direct call on a blank project shows the shared welcome (2.2.0) | Un appel direct sur un projet vierge montre l'accueil commun (2.2.0) | In an empty folder, call `project-framing` with « Cadre le projet Démo » : verify the welcome (what the plugin does, what a « Oui » creates, « Rien n'est jamais supprimé ni écrasé sans ton accord ») and « Initier le projet ? » come first, nothing is created before an explicit « Oui », and after the « Oui » the skill presents its role and continues. | | |
| A framing step ends with one journal entry and a decision validated with the step (2.2.0) | Une étape de cadrage se termine par une entrée de journal et une décision validée avec l'étape (2.2.0) | Close a question batch that settled one decision: verify the agreement message lists it under « À noter » before the « oui », the same « oui » validates it, and the skill says « Noté dans le journal » with the `DEC-nnn` created; a decision not shown under « À noter » is not in `decisions.md`. | | |
| « Prochaine étape conseillée » appears at the end of the step, not at every message (2.2.0) | « Prochaine étape conseillée » apparaît à la fin de l'étape, pas à chaque message (2.2.0) | Verify the line (skill, justifying fact, prompt to type, at most two « Autres options ») ends the validated step or delivery and does not appear after an ordinary answer; ask « où en est-on ? » and verify the same status is given. | | |
| One write only in the guided flow (2.2.0) | Une seule écriture dans le parcours guidé (2.2.0) | Run a validated step through `project-design`: verify `.project-design/memory/journal/` holds one entry for the step and `decisions.md` no decision twice. | | |

| Topic | Notes |
| --- | --- |
| What worked well / Points positifs |  |
| Friction / Irritants |  |
| Missing content / Contenu manquant |  |
| Unnecessary content / Contenu inutile |  |
| Terminology to improve / Terminologie à améliorer |  |
| Recommended skill changes / Évolutions recommandées |  |

## Reuse Decision

| Question | Decision and comments |
| --- | --- |
| Is the Canvas usable as input to `functional-design`? |  |
| Is the Canvas usable before backlog preparation? |  |
| Does the final document preserve the validated Canvas without documentary distortion? |  |
| Is the produced format ready for stakeholder review? |  |
| Is another test required before broader use? |  |
| Overall result |  |
| Reservations |  |

## ChatGPT Report Input

Provide ChatGPT with:

- the selected test-case identifier;
- the completed test context;
- the generated Project Canvas;
- the produced Project Canvas document and requested format;
- the completed bilingual verification grid;
- the feedback summary;
- the reuse decision and reservations.

Ask it to format the information without changing results, inventing evidence,
resolving unanswered questions, or exposing confidential data.
