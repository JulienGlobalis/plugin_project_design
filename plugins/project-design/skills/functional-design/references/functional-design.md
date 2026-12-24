# Functional Design Artefact Structure

Use this structure for `.project-design/functional-design.md`. Preserve the
business meaning and stable identifiers when adapting labels or omitting a
meaningless hierarchy level.

Write every heading, column label, property label, and control label in the
artefact language. The English labels of this reference are translated, for
example in French: `Artefact Controls` « Contrôles de l'artefact », `Change
History` « Historique des modifications », `Property | Value` « Propriété |
Valeur », `Stable ID` « Identifiant », `Actor ID` « ID acteur », `Rule ID`
« ID règle », `Message ID` « ID message », `Case ID` « ID cas »; the
section 3 rubrics are « Informations générales », « Maquettes », « Actions
possibles », « Règles d'accès », « Règles de gestion », « Déclencheurs »,
« Traitements planifiés », « Cas d'usage », « Critères d'acceptation », and
« Questions et décisions ». Identifiers keep their form; change types use their
names in the artefact language (see below).

## Document Header

Open the artefact with the document header of the shared
[Document Header Contract](../../../shared/document-header/README.md), before
« Contrôles de l'artefact »:

- the H1 `<Title> — <Subtitle>`, by default `Conception fonctionnelle —
  <project>` (EN: `Functional Design — <project>`);
- the `Propriété | Valeur` table: Titre (« Conception fonctionnelle » by
  default), Sous-titre (the project name by default), Version, and Date de la
  version, both « Aucune version transmise » until the user creates a first
  version;
- the **Documents de référence** table: the Project Canvas first, with its
  version when it has one (for example `Project Canvas — Démo (version
  1.0)`), then every source document read for the artefact, each with a
  short description and its date, without path, link, or abbreviation; every
  reference in the body names the document by the full name of its row;
- the **Versions successives** table, empty until the first delivered
  version.

Propose the title and the subtitle in the creation question block (with the
freeze decision, the backlog scales, the drafting mode, and the formats of
the two deliverables) and have the user
confirm them. The « Documents de référence » table is the only list of
sources: never add a separate table of abbreviated sources (such as
« Sources abrégées »). The « Versions successives » table lists delivered
versions only; the change history below keeps tracing the changes made
between versions. The two never merge. The change history is not a
[version difference table](../../../shared/document-header/README.md#version-difference-tables)
and keeps its own columns. At each new version of the Functional Design, when
a version was already delivered, propose a
[version difference table](../../../shared/document-header/README.md#version-difference-tables)
between the current version and the delivered version it started from, read
from the delivered version itself (document, commit, or tag), otherwise asked
of the user: sections, user stories (US), processes (PRC), rules (RG), and
messages (MSG) added, removed, or changed, each item named by its identifier.
It is written only when the user accepts, in the delivery message or, when the
user asks, in a separate file under `documents/functional-design/`; never in the
Functional Design itself.

## Identifier Formats

Use these stable identifier forms, numbered with at least three digits for
project-wide identifiers and two digits for feature-local ones:

| Element | Form | Example |
| --- | --- | --- |
| Actor | `ACT-NNN` | ACT-001 |
| User story (feature) | `US-NNN` | US-001 |
| Global process | `PRC-NNN` | PRC-001 |
| Global business rule | `RG-NNN` | RG-001 |
| Message | `MSG-NNN` | MSG-001 |
| User-story business rule | `RG-US-NNN-NN` | RG-US-001-01 |
| Failure case | `ERR-US-NNN-NN` | ERR-US-001-01 |
| Acceptance criterion | `AC-US-NNN-NN` | AC-US-001-01 |

A feature is a user story: `US-NNN` is the feature identifier of the
Functional Design, and `product-backlog` takes it over unchanged. Screens and
fields carry no identifier: the mockups, which the user produces separately,
hold their detail. An artefact written before methodology 0.16 uses
`FNC-NNN` (and `R-FNC`, `ERR-FNC`, `AC-FNC`, `UI-`, `FLD-`): convert it only
as the skill states, never silently.

Keep a project-provided identifier vocabulary when one already exists. An
identifier is attributed only when its element is written in the artefact: a
proposal refused by the user consumes no identifier, and the change-history
row names it without one.

## Status Values

Every Status column and the functional maturity of a feature use a closed
list, written in the artefact language:

- actors (section 1), global rules (2.3), user-story maturity:
  `Validated`, `To be confirmed`, or `To be decided` (« Validé », « À
  confirmer », « À décider »), plus, for a rule replaced by another,
  `Replaced by <ID> on <date>` (« Remplacée par <ID> le <date> »). These
  labels show the internal Established, Provisional, and Unresolved statuses
  in the client's language: Established is « Validé », Provisional « À
  confirmer », Unresolved « À décider ». Never display « Établi »,
  « Provisoire », or « Non résolu », as in the Canvas;
- messages of the annex catalog: `Approved` (exact wording approved by the
  user or the client), `To be validated` (wording quoted from a source, not
  approved), or `To be defined` (wording not written yet) (« Approuvé »,
  « À valider », « À définir »).

A rule, access rule, or acceptance criterion that no source, answer, or
Decision supports is written only as a proposal of the
[core orientation](../../../shared/core-orientation/README.md): status « À
confirmer » where the table has one, and its reference cell (Decision or
evidence reference, Source, or the criterion text itself) starts
with « Proposition (sans source projet) : » followed by its basis in a few
words. Record it in « Points en attente » with its full argument until the
user decides; a proposal the user accepts takes the user's answer as its
reference. The functional maturity of a feature is never « Validé » while its
sheet holds a proposal or an element « À confirmer » or « À décider »: it
takes the least settled of these statuses.

## Evolution Controls

After the document header, start with concise artefact controls before the
numbered business sections. The title, the version, and the version date live
in the document header only; never repeat them in the controls.

- artefact review status when supplied;
- applicable Project Canvas or Project View baseline, stating whether the
  Canvas is frozen and since when (for example « Canvas de référence : figé le
  <date> »); its version appears in the « Documents de référence » table;
- the linked Product Backlog file `.project-design/product-backlog.md`;
- the drafting mode (« Document complet » or « Étape par étape ») and the
  resumption point, in step-by-step mode and whenever drafting stops before
  the end: the current step, and the parts already drafted within it (for
  example « Étape en cours : 2.2 Processus
  globaux — rédigés : PRC-001, PRC-002 » or « Étape en cours : 3.
  Spécifications détaillées, par module — rédigés et relus : Stocks,
  Honorabilité ; suivant : Licences : prise de licence »); the label is
  « Étape en cours » (EN: Current step), followed by a colon;
  when the last part is drafted and reviewed, the resumption point reads
  « Étape en cours : aucune » (EN: Current step: none);
- in step-by-step mode, until the Product Backlog exists, the chosen backlog
  scales;
- when the user switches from step-by-step to complete mode, the parts
  already drafted and reviewed, the part drafted but not yet verified when
  the switch happened, labelled « rédigé en étape par étape, non vérifié »
  (EN: drafted step by step, not verified), then the parts drafted in
  complete mode, labelled « rédigés en mode complet, à relire avec le
  document entier » (EN: drafted in complete mode, to review with the whole
  document);
- « Points en attente » (EN: Pending points): the remarks and proposals still awaiting the user's
  decision, with the identifiers concerned, recorded as soon as they are made
  and removed once decided;
- change history.

Do not invent a version, owner, approval, or date. A change-history row never
creates a version: versions follow the
[versioning rules](../../../shared/document-header/README.md#versioning-rules)
of the document header. The change history uses:

| Date | Affected IDs | Change type | Reason or source | Decision status |
| --- | --- | --- | --- | --- |

Allowed change types are `Creation`, `Addition`, `Clarification`,
`Correction`, `Deprecation`, `Replacement`, `Withdrawal`, and `Scope move`
(French « Création », « Ajout », « Clarification », « Correction »,
« Dépréciation », « Remplacement », « Retrait »,
« Changement de périmètre »), localized
naturally when needed. `Creation` records the first artefact and, in
step-by-step mode, the first drafting of each part marked « À rédiger »;
content added once the creation is complete is an `Addition`. `Withdrawal` removes a feature from the backlog and
inventory 2.1; `Scope move` moves it between the MVP and Outside MVP parts of
the backlog. Use a project-provided vocabulary instead when one already
exists. A row recording a decided point of « Points en attente » takes the
change type of the proposed change (for example `Addition` for a proposal
that adds a subsection, `Replacement` for one that replaces a rule) and the
decision status « Acceptée » or « Refusée ». Replacing plain-words rule names
with Rule IDs in 2.2 or section 3 once 2.3 exists is a `Clarification`.

The decision status uses a closed list, written in the artefact language:

- `Working draft` (« Brouillon de travail »): content written by the skill;
- `Requested by the user` (« Demandée par l'utilisateur »): a change the user
  asked for explicitly, such as an addition, a withdrawal, or a scope move;
- `Accepted` or `Refused` (« Acceptée », « Refusée »): a decided point of
  « Points en attente ».

A row keeps its status; the review state of each part lives in the
resumption point of the controls. A change of drafting mode creates no
change-history row: the controls record it.

The current body describes the current applicable design. The change history
records why it evolved; it does not duplicate the complete evidence trail.

## User Story Extraction

At creation, for each EPIC of the Canvas 5.2 and 5.3 tables, read the
sources cited by its Source cell, at the cited § and pages, and write its
user stories:

- one user-visible capability per user story, named with an infinitive verb
  and generic terms (FR: Lister…, Filtrer…, Rechercher…, Créer…, Éditer…,
  Visualiser le détail d'un…, Supprimer…, Archiver…, Valider…, Exporter…,
  Importer…, Générer…, Paramétrer…, Notifier…, Relancer…); group the
  elementary operations on a simple referential into one user story
  (« Gérer <référentiel> »);
- each user story belongs to one EPIC and to the module of that EPIC; write
  one user story per capability, whatever the profile, manual, or mockup it
  comes from, with every concerned actor in its fiche;
- exhaustiveness: when user manuals, legacy menus, or mockups are supplied
  and the expression of need states that they define the scope, every
  capability they describe becomes a user story, an exclusion listed in the
  delivery message with its source for the user to decide, or a question in
  « Points en attente ». It is never silently dropped;
- a capability shown only in the mockups, without a stated precedence or
  scope role, is still source-supported: write its user story with the
  mockup as its traceability and ask one grouped question listing these user
  stories so that the client confirms their scope;
- a capability that fits no EPIC of its module: list the EPICs of the module
  and ask which one, or propose a new EPIC (name starting with an infinitive
  verb, module, scope, and the reason), created only on the user's agreement.

The Canvas EPICs are only a first reading of the project: the Functional
Design amends and enriches them. On the user's agreement, it may create an
EPIC, rename one, or move a user story to another EPIC of the same module;
each change is written in the fiches concerned and recorded in the change
history (`Addition` for a new EPIC, `Clarification` for a rename or a move).
The Canvas itself is never changed for that reason.

The Functional Design describes the new application: actors are the target
profiles of the reference document and of section 4 of the Project Canvas
(section 1), and the Functional Design never contains a mapping of existing
profiles, nor the name of an existing profile. When a source, for example a
user manual of the existing system, uses an existing profile, read it through
the existing-profile mapping of the Project Canvas; when the Canvas does not
map it, write `To be defined` and ask one grouped question, proposing to
complete the Canvas mapping with `project-framing`. Only profiles that use
the application are actors: recipients of a message and participants of a
circuit or an event are not; name them in the Triggers rubric.

A feature-level Canvas, written before `project-framing` 0.19, already lists
features in its 5.2 and 5.3 tables: each row becomes one user story, as
before, and the EPIC stays empty.

## 1. Users and Rights

French heading: « Utilisateurs et droits ». Describe the users and functional
roles, their responsibilities, and their rights, rather than project
governance. Keep Actors distinct from Stakeholders.

Recommended table when several actors share comparison dimensions:

| Actor ID | Actor or role | Responsibilities | Main interactions | Known rights or limits | Status |
| --- | --- | --- | --- | --- | --- |

Do not invent permissions. Link personas to an Actor rather than creating a
separate identity when they describe the same functional role.

## 2. General Specifications

### 2.1 Product, Module, and Feature Inventory

French heading: « Produits, modules et fonctionnalités ». Open the subsection
with one sentence linking the Product Backlog, for example: « La liste
détaillée des fonctionnalités, leur périmètre (MVP ou hors MVP), leur effort,
leur valeur et leur priorité figurent dans le Product Backlog
(`product-backlog.md`), qui sert de base au découpage du projet. »

Then give one table with one row per module, as in the Canvas module list:

| Application | Module | Features |
| --- | --- | --- |

French column labels: `Application | Module | Fonctionnalités`. The
Features cell lists every feature of the module, one per bullet, with its
stable ID linked to its detailed section, using the Canvas cell conventions:
`• [US-012](#…) — Générer les fichiers de prélèvement<br>• …`. When the
Canvas gives a module several applications, list them separated by commas in
the Application cell, as in the Canvas 5.1 list. For a module found only in
the Canvas 5.3 table, take its applications from its 5.3 rows, in their
order of appearance. When a 5.3 row names a module of the 5.1 list with an
application absent from that module's 5.1 cell, append that application
after the 5.1 applications in the same Application cell, in order of
appearance, and report it in the delivery message. The Application cell of each backlog row names one of
the applications of its module's 2.1 row. The link
target is the anchor of the feature's detailed heading as generated by the
Markdown renderer (for example `#31-us-001--déposer-une-demande` for
« 3.1 US-001 — Déposer une demande »). Order modules as in the Canvas module
list 5.1, then append the modules that appear only in the Canvas 5.3 table, in
their order of appearance, then the modules created later. A feature added
later is appended at the end of its module's cell; a module created later
takes a new row at the end of the table.

The table holds nothing else: no description, objective, actor, scope,
dependency, effort, value, or priority. These live in the detailed sections or
in the backlog. The table lists exactly the features of the MVP and Outside
MVP parts of the backlog, with the same IDs, applications, modules, and
names; apply the
[synchronization rules](product-backlog.md#synchronization-with-the-functional-design).

Every listed feature must have one detailed section or an explicit justified
deferral. Every detailed section must occur in the inventory,
except a section marked withdrawn: a withdrawn feature keeps its detailed
section, which keeps its heading unchanged so that its anchor and links still
resolve; its body is reduced to one line, « **Retirée** — voir l'historique
des modifications (<date>) ».

### 2.2 Global Processes

Describe target end-to-end Processes at a level that connects actors,
features, rules, and outcomes. Give each represented process a stable ID.
When 2.2 or section 3 is drafted before 2.3, name the global rules a process
or feature needs in plain words, then replace them with their Rule IDs once
2.3 exists. Once the targeted processes are announced, write each one in 2.2
as its heading followed by « À rédiger » (EN: To be drafted) until it is drafted, so that a
resumption finds them.

Write each process as a level-4 heading followed by labelled bullets, and
omit a bullet that has no supported content:

```markdown
#### PRC-001 — <Process name>

- **Déclencheur et objectif :** …
- **Acteurs :** ACT-001, ACT-002
- **Étapes :**
  1. …
  2. …
- **Résultat :** …
- **Fonctionnalités :** US-001, US-002
- **Règles globales :** RG-001 (or the rule in plain words before 2.3)
- **Variantes et points ouverts :** …
```

English bullet labels: Trigger and objective, Actors, Stages, Outcome,
Features, Global rules, Variants and open points.

Keep Existing and Transition processes separate when they materially qualify
the target design.

### 2.3 Global Business Rules

Centralize rules that apply across several Processes, modules, or features:

| Rule ID | Rule | Applies to | Status | Decision or evidence reference |
| --- | --- | --- | --- | --- |

User-story business rules remain in their user story section. A feature references
a global Rule ID instead of restating it.

## 3. Detailed Functional Specifications

Create one subsection per inventory user story, headed by its stable ID and
name. Number subsections in creation order: a user story added later takes
the next number at the end of section 3, and subsections are
never renumbered, so that anchors stay stable. When the subsections are created
together, at step 2 of step-by-step mode or in complete mode, follow
inventory 2.1: modules in 2.1 order, features in ID order within a module.

Write the rubrics below in this order. A rubric without supported content
reads `To be defined` (« À définir »), or `None` (« Aucun ») when the sources
state explicitly that there is none; never drop a rubric and never invent
content to fill one.

### 3.x `<US ID>` — `<User story name>`

#### General Information

| Property | Value |
| --- | --- |
| Stable ID | |
| Name | |
| Product / module | |
| EPIC | |
| Objective | |
| Target actors | |
| Functional maturity | |
| Prerequisites | |
| Dependencies | |
| Traceability | |

The EPIC row names the EPIC of the user story: the Canvas EPIC at creation,
or the EPIC created or amended on the user's agreement (empty for a
feature-level Canvas). For an option of the backlog, the Traceability row
states it with the first bullet of its backlog description (for example
« Option prévue par la consultation »). Do not use a missing value as a
reason to invent a question.

#### Mockups

The references of the screens that show the user story, each with its
source (document and page, or mockup file and screen name). Describe no
field and no layout: the mockups hold them.

#### Possible Actions

The actions the user can perform in the user story, one per bullet, with an
infinitive verb (« Créer une demande », « Annuler une demande »).

#### Access Rules

| Action | Authorized profiles | Condition |
| --- | --- | --- |

French column labels: `Action | Profils autorisés | Condition`. One row per
action of Possible Actions; the Condition cell states the business condition
(for example « demande à l'état Soumise ») or `None`. Do not invent
permissions.

#### Business Rules

| ID | Rule | Field or action concerned | Moment | Source |
| --- | --- | --- | --- | --- |

French column labels: `ID | Règle | Champ ou action concerné | Moment |
Source`. Constraints on fields (required, format, length, allowed values)
and checks made at validation, with IDs `RG-US-NNN-NN`. The Moment cell says
when the rule applies (« À la saisie », « À la validation », « À
l'enregistrement »…). Do not duplicate a global rule: reference its
`RG-NNN` in the Rule cell and state only the local qualification. When a
global rule later replaces a user-story rule, keep the row with « Remplacée
par RG-NNN le <date> » in the Rule cell so that its identifier still
resolves, and point every reference to the global rule. A rule without a
source follows the proposal format of the
[status values](#status-values).

#### Triggers

| Event | Sending | Recipients | Message |
| --- | --- | --- | --- |

French column labels: `Événement | Envoi | Destinataires | Message`. The
notifications, e-mails, and SMS sent by the user story; the Sending cell
names the channel and the Message cell the `MSG-NNN` of the annex catalog.

#### Scheduled Processing

| Processing | Frequency | Effect | Source |
| --- | --- | --- | --- |

French column labels: `Traitement | Fréquence | Effet | Source`. Processing
run on a schedule that belongs to the user story (reminders, purges,
automatic closures). Do not invent a frequency.

#### Use Cases

The nominal case as numbered observable steps, each naming the acting Actor
or solution behavior, the action, and the resulting functional state; valid
variants that still reach a valid outcome are written as steps or short
lists after the nominal case. Avoid technical mechanisms. Then the failure
cases:

| ID | Condition | Handling | Visible feedback | Message |
| --- | --- | --- | --- | --- |

French column labels: `ID | Condition | Traitement | Retour visible |
Message`, with IDs `ERR-US-NNN-NN`. Keep business rejection, validation
error, unavailable dependency, user cancellation, and exceptional recovery
distinct when the project evidence does so.

#### Acceptance Criteria

Give each criterion a stable ID `AC-US-NNN-NN`. Express observable
conditions and outcomes; prefer a clear `Given / When / Then` form only when
it improves testability. `product-backlog` takes these criteria into the
« Critère d'acceptation » column of the user story. Do not invent values,
thresholds, performance targets, priorities, or test data. Link criteria to
the use case, rule, trigger, or message they verify.

#### Questions and Decisions

Retain only questions that materially affect the user story or downstream
use, with the expected authority when known, and the Decisions already taken
with their source. Never hide a conflict inside a provisional behavior.

## 4. Annexes

### 4.1 Global Message Catalog

Define each transactional e-mail, SMS, notification, or in-application message
once:

| Message ID | Name | Channel | Trigger | Recipient or audience | Functional content or exact approved wording | Dynamic information | Conditions | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

Do not invent marketing or legal wording. When exact wording is not approved,
state the required information and mark the wording as `To be defined`. A
wording taken from the mockups or another source is not an approval: quote it
with its source and mark it « À valider ».

### 4.2 Optional Shared Annexes

Add only when they reduce ambiguity or duplication:

- functional glossary;
- shared functional data dictionary;
- cross-reference index for rules, user stories, and messages;
- explicitly requested traceability matrix.

Do not add a technical data model, API contract, architecture diagram,
backlog, release plan, or document-format instructions.

## Readiness in the Delivery Message

Qualify backlog-preparation readiness in the delivery message, not in the artefact, as for the Project Canvas. In
step-by-step mode, give it after the last step, at every delivery that stops
before the end, and whenever the user asks. A later update gives it only when
the change alters it; otherwise one line says it is unchanged.
Identify blockers and non-blocking reservations from the current artefact. Do
not calculate a percentage or claim universal completeness.
