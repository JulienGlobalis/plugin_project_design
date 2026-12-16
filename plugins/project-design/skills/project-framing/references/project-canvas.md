# Project Canvas Reference

Use this reference whenever `project-framing` creates or revises its primary
output.

## Contents

- [Purpose and role](#purpose-and-role)
- [Document opening](#document-opening)
- [Required structure](#required-structure)
- [Filling rules](#filling-rules)
- [Visible traceability](#visible-traceability)
- [Semantic safeguards](#semantic-safeguards)
- [Missing and contradictory information](#missing-and-contradictory-information)
- [Tabular sections (mandatory format)](#tabular-sections-mandatory-format)
- [Functional scope tables](#functional-scope-tables)
- [Feature formulation rules](#feature-formulation-rules)
- [Downstream readiness](#downstream-readiness)
- [Later adjustments](#later-adjustments)

## Purpose and Role

The Project Canvas is the primary `project-framing` artefact: the identity
card of the Project. It transforms the available expression of need into a
shared project understanding that is reliable enough to support functional and
technical design without repeating the complete framing effort.

It is not a requirements specification, technical architecture, backlog,
document template, or document-format conversion. Its logical structure is
format-neutral; final document formatting belongs to
`document-project-canvas`.

The intended 80-90% reliability is a qualitative business expectation. Never
calculate, display, or infer a percentage. Reliability means that the Canvas:

- presents the current project position and shows where each element comes
  from;
- makes project boundaries understandable;
- identifies proposals, options, and orientations as such rather than as
  requirements of the sources;
- identifies the unresolved Decisions that condition a downstream stage;
- can be consumed by decision-makers and the next design steps without
  rereading the complete source corpus.

The Canvas shows human-readable source references. Internal assertion or
source identifiers (`S1`, `S2`…), Normalization Status labels, and arbitration
history stay in the internal analysis or in a separate audit deliverable
explicitly requested by the user.

## Document Opening

Before section 1, write:

1. **Document header:** the H1, the header table, the reference documents
   table, and the version history table of the
   [Document Header Contract](../../../shared/document-header/README.md).
   Title: `Project Canvas` (FR: « Project Canvas »); subtitle: the project
   name by default, for example `Démo`. Propose both with the first Canvas
   and have the user confirm them. The H1 is `<Title> — <Subtitle>`, for
   example `Project Canvas — Démo`. Every document named in a Source cell or
   a prose reference is named by the full name of its row in the reference
   documents table, never by an abbreviation.
2. **Preamble:** one or two short paragraphs stating:
   - what the document is: the identity card of the Project, gathering in one
     place what is known from the available inputs;
   - the context in which it is written, for example pre-sales work to be
     enriched if the project is won, or project initiation;
   - its objective, for example making the teams operational at kick-off
     without rereading the whole source corpus.
   State only a context supported by the user or the sources; do not invent a
   commercial situation. Do not list the sources in the preamble: the
   reference documents table lists them.
3. **Ten-part list:** the sentence "The document has ten parts:" (FR: « Le
   document comprend dix parties : ») followed by a numbered list, one line per
   part: the part name in bold, a colon, then a one-line description of what
   that part contains for this Project. The header tables are not parts.

## Required Structure

Represent every section below, in this order, as H2 headings numbered `1.` to
`10.`. Number subsections as H3 headings `1.1`, `1.2`, and so on. Include a
subsection only when the sources or the user inform it; number the included
subsections consecutively without gaps. When a section has no usable
information, keep its heading and write `To be defined` (FR: `À définir`).

Bold group labels inside a section or subsection (for example in sections 3,
6.2, and 6.4) are allowed and are not numbered.

### 1. Business Context

Split according to the sources, in this order, keeping only the subsections
they inform:

1. **Organization** (FR: `Organisation`): the client organization, its
   structure, hierarchy, and mission;
2. **Activity and volumes** (FR: `Activité et volumes`, optionally qualified
   by the reference period): the key business volumes and notable trends;
3. **Central business notion**, titled with the notion's own name (for
   example FR `Notion de licence`): definitions, rules, rates, calendar, and
   prerequisites that structure the activity;
4. **Existing system** (FR: `Système existant`): applications, exchanges, and
   operating practices, keeping Existing distinct from Target and Transition;
5. **Confirmed issues** (FR: `Problèmes avérés`);
6. **Regulatory and contractual constraints** (FR: `Contraintes
   réglementaires et contractuelles`);
7. **Completed phases** (FR: `Phases réalisées`): prior studies, design, or
   delivery phases and their coverage.

Do not place technical solution choices here.

### 2. Objectives and Expected Value

Validated Objectives, desired results, and supported business, user, or
organizational value, as bullets. Include measurable Objectives only when an
authorized position justifies the measure or target. Do not convert a
proposed solution or metric into an Objective.

### 3. Project Stakeholders

Group stakeholders under bold labels, for example the contracting authority,
the client project team, other services, validation bodies, affiliated
structures, external organizations involved in exchanges, and current
providers. Do not infer system interaction from stakeholder status.

### 4. Users

- **4.1 Populations** (FR: `Populations`): an optional introductory sentence
  on the population and on the origin of the volumes, then the table
  `Population | Indicative target volume | Main usage`
  (FR: `Population | Volume cible indicatif | Usage principal`).
- Then, only when the sources describe them, in this order:
  responsibilities (FR: `Responsabilités`); validation-circuit functions (FR:
  `Fonctions des circuits de validation`); rights organization (FR:
  `Organisation des droits`); access rules (FR: `Règles d'accès`); target
  profiles and rights matrix (FR: `Profils cibles et matrice des droits`).

Do not invent personas or enrich sparse user information into unsupported
profiles.

### 5. Functional Scope

Three subsections, defined in [Functional scope tables](#functional-scope-tables):

- **5.1 Module list** (FR: `Liste des modules`);
- **5.2 MVP**, optionally qualified by the target product and release (FR
  example: `MVP : <produit> V1`);
- **5.3 Outside MVP** (FR: `Hors MVP`).

### 6. Technical Constraints

Four subsections, each with `To be defined` when uninformed:

- **6.1 Target technical stack** (FR: `Stack technique cible`): the stack
  choices settled by the user or imposed by the sources, written as decided
  (back end, front end, database, openness to other channels or applications,
  tooling policy, maintainability expectations). When the user asks, state a
  settled choice without referring to the consultation. Never present an
  unconfirmed choice as decided. When the user's answer contradicts a source
  (for example « no imposed foundation » while the specification imposes a
  framework), keep the source constraint in 6.2, write `To be defined` here,
  and ask one question citing both. Once an answer settles the stack, write it
  here with its question and remove from 6.2 the constraint it now satisfies;
  keep in 6.2 only what the choice does not cover (for example a version or
  hosting requirement).
- **6.2 Technical constraints to respect** (FR: `Contraintes techniques à
  respecter`): constraints grouped under bold themes, in this order when
  informed: Security and sovereignty (FR: `Sécurité et souveraineté`), Access
  (FR: `Accès`), Interface (FR: `Interface`), Exchanges (FR: `Échanges`),
  Operations (FR: `Exploitation`). A framework or technical foundation
  imposed by the sources and not yet settled goes under a first theme
  Foundation (FR: `Socle`). Omit an uninformed theme.
- **6.3 Target infrastructure** (FR: `Infrastructure cible`): hosting
  location, deployment package, certificates, domains, and related options.
- **6.4 Data migration** (FR: `Reprise de données`), with two bold blocks:
  Source environment (FR: `Environnement source`) and Scope (FR:
  `Périmètre`).

Do not design an architecture, component model, API contract, or deployment
solution.

### 7. Risks

The `Risk | Impact | Solution` table. Preserve known impacts and responses
from the sources. When the sources define no response, the Solution cell
holds a proposed response that starts with
« Proposition (sans source projet) : » (EN: "Proposal (no project source):"),
as the [core orientation](../../../shared/core-orientation/README.md)
requires; the delivery message gives the basis of each proposal and states
that these solutions are proposals awaiting validation. A response the user
retains loses the label. Keep confirmed Issues in Business Context; never
recast them as uncertain Risks. Do not invent probability, severity, or owner.

### 8. Decisions

The `Topic | Decision` table holds the Decisions actually taken by the
competent authority, each stated directly with its result. Reflect each
Decision's result in the affected sections as well.

When no Decision has been taken yet, typically during framing or pre-sales,
write the italic note "This section will be completed during the Sprint 0
elaboration phase." (FR: « *Cette partie sera complétée lors de la phase
d'élaboration du Sprint 0.* ») followed by the empty `Topic | Decision` table.

Positions settled during framing through question answers are written
directly in the affected sections with their `(question N)` reference, for
example the stack in 6.1 or an abandonment in 5.3. Add them to the table only
when they constitute a formal Decision of the competent authority. Keep
preferences, proposals, Assumptions, and unresolved Options out of this
section.

### 9. Questions

The `No. | Application | Module | Question | Answers provided` table
(FR: `N° | Application | Module | Question | Réponses apportées`):

- **Application** and **Module** locate the question; use `General` (FR:
  `Général`) with a thematic module label (for example `Périmètre`, `Reprise
  des données`, `Hébergement`) for a cross-cutting question, and list several
  applications separated by commas when needed.
- **Question** may cite the context needed to understand it (page, mockup,
  gap between two documents) and may span several lines.
- **Answers provided** synthesizes what the client answered, on several lines
  when needed. An unanswered question shows `To be provided` (FR:
  `À apporter`); an explicitly deferred one shows `Deferred` (FR:
  `Reportée`).
- Numbering is stable: never renumber. Other sections refer to a question as
  `(question N)`.
- The questions asked before the inventory (which source sets the module
  list, which document sets the reference profiles) take the first numbers.
  When answered at once, they appear with their answer and are not counted in
  the first batch; otherwise they join it.
- Report every answer in the affected sections as well.

Retain only project-specific questions whose answer conditions the Project
definition, `functional-design`, `technical-design`, or backlog preparation.
The workflow state may count these questions but never contains their
wording. Resume only the rows marked `To be provided` and reconcile them with
the pending count. Questions discovered while a guided batch is still pending
never enter this table; present them in the delivery message as candidate
questions for the next batch.

### 10. Success Criteria

Source-supported project or MVP success criteria as bullets. Do not invent
numeric thresholds, baselines, measures, or targets. When quantitative
indicators are not defined, end with one line such as "Quantitative adoption,
satisfaction, and service-quality indicators: to be defined." (FR:
« Indicateurs quantitatifs d'adoption, de satisfaction et de qualité de
service : à définir. »).

The document ends with section 10 and this optional line. Never add a
downstream-readiness block, an appendix, or a trailing summary.

## Filling Rules

1. Normalize project meaning rather than copying each document statement.
2. Never display `Established`, `Provisional`, `Unresolved`, `Établi`,
   `Provisoire`, or `Non résolu`.
3. Use `Existing`, `Target`, and `Transition` whenever mixing them could
   change meaning.
4. Show human-readable source references as defined in
   [Visible traceability](#visible-traceability); never display internal
   identifiers such as `S1`, `S2`, or `S3`.
5. Include all material supplied information once, in the section where it
   best supports review; cross-reference it elsewhere with a short pointer.
6. State a meaningful gap concisely; do not populate it with generic advice.
7. Keep the Canvas autonomous and understandable without the source corpus
   open beside it.
8. Use the mandatory tables; keep the other content in short paragraphs,
   bullets, and bold group labels. Never add a table or column for
   normalization status, evidence identifiers, or arbitration history.
9. Keep model mechanics out of stakeholder-facing prose.
10. Preserve the requested language and governed terminology.

## Visible Traceability

The Canvas displays its sources so that every reader can check them:

- the **Source** column of the 5.2 and 5.3 tables;
- references in prose, written `(<document>, §x p.y)` or `(<document>, §x
  p.y ; §z p.w)` after the statement they support, where `<document>` is the
  full name of the document; `(<document>, §x)` for a document without
  pages, such as meeting minutes; when the sentence itself already designates
  the document without ambiguity (« le cahier des charges prévoit… »), the
  parentheses give only the location, `(§x p.y)`, and never repeat the name;
- `(question N)` pointers to section 9.

These references name each document by the full name of its row in the
reference documents table of the
[document header](../../../shared/document-header/README.md), which lists
each source document once with a short description and its date. The Canvas
uses no abbreviation of a document name.

Rules:

- When two sources give different figures, show both with their origin, for
  example "about 426 clubs according to the technical specifications (428
  active clubs in 2025-2026)", each figure with its reference.
- When a client answer modifies a source, write the current position and cite
  both, for example "The client reduced to five years the six years planned
  in the technical specifications (question 13)".
- Cite precise pages, never a range covering the whole document.

Still forbidden in the Canvas: internal assertion or source identifiers,
Normalization Status labels, competing-formulation narratives that do not
state a current position, and arbitration or decision chronology.

## Semantic Safeguards

Preserve these distinctions:

- Stakeholder versus Actor or user;
- Need versus Requirement;
- Objective versus expected value or measure;
- Constraint versus preference;
- Assumption versus established information;
- Option or proposal versus Decision;
- Risk versus confirmed Issue;
- proposed or optional Scope versus approved Scope;
- Existing versus Target versus Transition.

The Functional Scope feature inventory is expected; detailed feature
behavior, exception flows, field specifications, full journeys, functional
data models, and acceptance criteria belong downstream. Architecture,
components, API contracts, data flows, deployment design, and security design
belong downstream; the settled target stack belongs in 6.1.

## Missing and Contradictory Information

- Treat source absence as a scoped gap, not proof that information does not
  exist.
- Keep a required section visible with a brief `To be defined` statement when
  its information is missing.
- Do not choose the newest, most detailed, or most confidently worded source
  without sufficient authority.
- Show divergent figures side by side with their origin.
- When an answer or authorized Decision resolves a conflict, write the current
  position and cite the sources and question concerned.
- When no answer resolves an indispensable conflict, ask one question in
  section 9; it may cite the gap between the documents.
- No source type takes precedence by default: neither the specification (for
  example the CCTP) over the mockups or user manuals, nor the reverse, unless
  a source states the precedence (for example a CCTP declaring its mockups
  illustrative). When they diverge on scope or behavior, keep both visible
  and ask one question citing both. Group divergences of the same nature in
  one question only when one answer settles them all; otherwise, ask one
  question per independently answerable decision. A stated precedence applies
  only within the scope the source gives it: for example « the manuals
  prevail » for the functional scope does not settle a behavior divergence;
  when the scope of the precedence is unclear, ask. A capability shown only in the mockups or manuals follows
  the exhaustiveness rule of the
  [Feature Formulation Rules](#feature-formulation-rules).

## Tabular Sections (Mandatory Format)

Column labels are written in the Canvas language. The FR / EN pairs are given
below.

| Section | Columns (EN) | Columns (FR) |
| --- | --- | --- |
| 4.1 Populations | `Population \| Indicative target volume \| Main usage` | `Population \| Volume cible indicatif \| Usage principal` |
| 5.1 Module list | `Application \| Module` | `Application \| Module` |
| 5.2 MVP and 5.3 Outside MVP | `Application \| Module \| Feature \| Short description \| Profile \| Source \| Verified` | `Application \| Module \| Fonctionnalité \| Description succincte \| Profil \| Source \| Vérifié` |
| 7 Risks | `Risk \| Impact \| Solution` | `Risque \| Impact \| Solution` |
| 8 Decisions | `Topic \| Decision` | `Thème \| Décision` |
| 9 Questions | `No. \| Application \| Module \| Question \| Answers provided` | `N° \| Application \| Module \| Question \| Réponses apportées` |

- Multi-line cells use `<br>` between lines. Bullets use `•`; a sub-bullet is
  written `&nbsp;&nbsp;◦` after a `<br>`.
- No table contains an internal identifier, a Normalization Status, or an
  arbitration history.
- The Decisions table may be empty under its italic note (see section 8).
  Any other tabular section without content keeps its heading and states
  `To be defined` instead of an empty table.

## Functional Scope Tables

### 5.1 Module List

- Two columns only: `Application | Module`, listing every MVP module.
  Outside MVP modules (options, evolutions, deferred systems) are not listed.
  No description and no source.
- Application: a module belongs to the cross-cutting application only when a
  source places it there (for example a source calling it cross-cutting or
  showing it in the shared header). When no source settles which application
  a module belongs to, ask it with the module-structure question before the
  inventory.
- Order: the modules of the cross-cutting application first, then those of
  the business applications, each application in the order of the reference
  document. When the reference document does not order every module of an
  application (for example an overview page listing only some cross-cutting
  services), order the others as the document that lists them most
  completely does (for example the table of contents of the specification),
  and name that document in the delivery message. The 5.2 table follows this
  order.
- A module shared by several applications appears once, at the position of
  its first application, and lists them separated by commas, for example
  `App A, App B | Statistics`.
- A module that an answer moves to another application, the cross-cutting
  application included, keeps its relative order in the reference document
  when that document places it among the modules of its new application;
  otherwise it goes after the last module of its new application. A module
  created by an answer or during consolidation goes after the module of the
  same application closest to it in theme, or after the last module of its
  application when none is close. A module renamed within its application
  keeps its position. Its rows move with it in 5.2 and 5.3. The delivery
  message states where each moved or created module and its rows were placed
  (table and row number).
- Under the table, write: "The page details of each feature appear in the
  Source column of the following tables." (FR: « Le détail des pages de chaque
  fonctionnalité figure dans la colonne Source des tableaux suivants. »).

### Paragraphs Before the 5.2 Table

Before the MVP table, explain in short paragraphs:

- the **Verified** column: rows checked against the sources by the team, with
  `Yes`, `No`, or `Partial` when a verified row was merged with an unverified
  one (FR: `Oui`, `Non`, `Partiel`);
- the **Profile** column: the reference document from which the profiles come
  (with its precise reference), the fact that read-only profiles appear only
  on consultation features, and who manages the parameters;
- the groupings actually used, without inventing a module: parameters and
  referentials are centralized in an
  "Administration and settings" module (FR: « Administration et
  paramétrage »); features of the same business object are grouped in
  "<Object>: …" modules (FR: « <Objet> : … »); simple exports are integrated
  into the corresponding list row, while an export with several states or
  formats has its own row.

### 5.2 MVP and 5.3 Outside MVP Columns

- **Application:** the target application of the module. Rows of the
  cross-cutting application come first, then those of the business
  applications. A shared module has its rows distributed by application,
  grouped in the order of its applications in its 5.1 cell, within the
  module's position.
- **Module:** in 5.2, a module of the 5.1 list, rows following the 5.1 order;
  in 5.3, the real module of the option, evolution, or deferred system: a
  module of the 5.1 list when it belongs to one, otherwise a module named
  after its business domain. Never use `Option` as a module.
- **Row order in 5.3:** the same application order as 5.2 (cross-cutting
  application first, then the business applications in the 5.1 order); within
  an application, the rows of the 5.1 modules in the 5.1 order, then the rows
  of the modules found only in 5.3, each group in the order of appearance in
  the sources.
- **Feature:** see [Feature formulation rules](#feature-formulation-rules).
- **Short description:** `•` bullets and `◦` sub-bullets carrying the
  business rules, states, filters, exports, and notable novelties. Exclude
  acceptance criteria, field specifications, and screen design.
- **Profile:** one profile per bullet, taken from the technical profiles of
  the reference document (for example the CCTP), in that document's order.
  The reference profiles are the target profiles that this document defines;
  names it cites only to describe the existing system are legacy names. When
  several documents propose a profile list and none states which is the
  reference, ask which one is before composing the inventory (see
  [section 9](#9-questions)).
  Use `Automatic processing` (FR: `Traitement automatique`) for scheduled
  processing and automatic notifications, and `To be defined` (FR:
  `À définir`) when the profile is unknown. Read-only profiles appear only on
  consultation features. When a source uses a profile that the reference
  document does not define (for example a legacy profile of a user manual),
  write the reference profile that the sources show carrying the same rights;
  when no source supports the mapping, write `To be defined` and ask
  one grouped question in section 9 covering every unmapped profile. Legacy profile names never appear in the Profile cell. When a
  row joins mapped and unmapped profiles, list the mapped profiles, then `To be defined` as the last bullet.
- **Source:** one bullet per document: the full document name of its row
  in the reference documents table, then its precise references in
  parentheses, for example `• Cahier des clauses techniques particulières
  (§4.1.2.2 p.24 ; §4.2.1 p.25-26)` or `• Manuel utilisateur du référentiel
  (p.8-10)`; never an abbreviation. Order the references of a
  bullet by page; a page-only reference takes its page position among the §
  references, and a § reference without page follows the paginated ones in
  document order. Merge overlapping or adjacent pages of the same reference
  into one range (`p.40 ; p.41` becomes `p.40-41`). Cite only pages actually
  read. For an unpaginated spreadsheet, cite the sheet, rows, or columns; for
  another unpaginated structured file (XML, JSON, configuration file), cite
  the element or block name, for example `• Fichier SEPA (bloc PmtInf)`. For origins outside documents, write `Échange avec
  <client> du <date>` (EN: `Exchange with <client> on <date>`), or, when the
  date is unknown, `Échange avec <client> (date à préciser)` (EN: `Exchange
  with <client> (date to be confirmed)`), never invent a date; `Proposition
  du candidat, non décrite dans les documents fournis` (EN: `Proposal from the
  bidder, not described in the supplied documents`), or `Orientation du
  candidat, non issue des documents fournis` (EN: `Orientation from the
  bidder, not taken from the supplied documents`). When a question changed
  the row, add its number in the parentheses of the exchange: `• Échange avec
  <client> du <date> (question 4)` or `• Échange avec <client> (date à préciser ; question 4)`.
  When several questions changed the row, keep one exchange bullet and list
  them in ascending order: `• Échange avec <client> (date à préciser ;
  questions 16 et 18)` (EN: `questions 16 and 18`). Cite
  precise pages, never a range covering the whole document.
- **Verified:** always created empty. Only the user fills it (`Yes`, `No`,
  `Partial`). The skill never writes, changes, or clears a value in it. When a
  revision merges or materially changes a row that carries a value, keep the
  cell as it is and report the row in the delivery message for the user to
  review.

### 5.2 MVP Content

The validated feature inventory of the first useful target. Features do not
depend only on the sources: a feature added or retained by the user enters
the MVP, and its Source cell states its origin (proposal or orientation from
the bidder, or exchange with the client). Do not include proposed or optional
features that the user has not retained; place an option in 5.3.

When an answer renames, splits, merges, or moves a module, update the 5.1
list, the module of every affected 5.2 and 5.3 row (including feature names
that contain the module name, such as « Notifier les événements de
<module> »), the section 9 Module cells, and the prose in the same revision,
and add the question to the Source cell of every row whose content, module,
or application changed. Keep unchanged the wording of the questions in
section 9 and the names of the existing system presented as such (for
example a legacy menu entry): they record what was asked or what exists.

### 5.3 Outside MVP Content

Before the table, write two prose paragraphs with their references (§, page,
or question number):

1. the features explicitly removed by the source or by the client;
2. the elements that the consultation excludes or places out of scope.

These elements never become table rows. The table contains only:

- options, attached to their real module, the first bullet of the Short
  description stating that the row is an option and who carries it:
  `• Option prévue par la consultation` (EN: `• Option provided for by the
  consultation`) when the consultation documents provide it,
  `• Option demandée par <client>` (EN: `• Option requested by <client>`)
  when the client asked for it in an exchange, or `• Option proposée par le
  candidat` (EN: `• Option proposed by the bidder`); this bullet keeps the
  option visible for the estimate in every downstream copy;
- future evolutions cited by the user or the sources;
- systems deferred to a later phase.

Keep explicit exclusions distinct from options and deferred work. Never infer
that an idea is outside MVP merely because it is not listed in the MVP.

## Feature Formulation Rules

- **Feature** starts with an infinitive verb and uses generic terms. Examples:
  - EN: List…, Filter…, Search…, Create…, Edit…, View the details of…,
    Delete…, Archive…, Duplicate…, Validate…, Close…, Export…, Import…,
    Generate…, Configure…, Delegate…, Notify…, Remind…
  - FR: Lister…, Filtrer…, Rechercher…, Créer…, Éditer…, Visualiser le détail
    d'un…, Supprimer…, Archiver…, Dupliquer…, Valider…, Clôturer…,
    Exporter…, Importer…, Générer…, Paramétrer…, Déléguer…, Notifier…,
    Relancer…
- Standard formulations: "List and filter the …" (FR: « Lister et filtrer les
  … »), "View the record / the details of a …" (FR: « Visualiser la fiche / le
  détail d'un … »).
- One row "Notify the events of <module>" (FR: « Notifier les événements de
  <module> »), with the `Automatic processing` profile, groups the automatic
  notifications of a module.
- Write one user-visible capability per row. Group the elementary operations
  on a simple referential into one row ("Manage <referential>").
- **Module** uses the module names of the target product, not those of
  legacy profiles. When target modules are not yet defined, use neutral
  business-domain names.
- Deduplicate across profiles: one row per capability, with every concerned
  profile in the Profile cell.
- Do not tag novelties with a marker; mention a novelty in the description
  when useful.
- Exhaustiveness: when user manuals, legacy menus, or mockups are supplied and
  the expression of need states that they define the scope, every capability
  they describe appears in one of these places:
  - a 5.2 row;
  - a 5.3 introductory paragraph, as removed or excluded;
  - a 5.3 row, as an option, evolution, or deferred system;
  - behind a question in section 9.
  It is never silently dropped.
- Mockups without a stated precedence or scope role: a capability shown only
  in the mockups is still source-supported. Write it in 5.2 with the mockup
  as its Source, and ask one grouped question in section 9 listing these
  capabilities so that the client confirms their scope.

## Downstream Readiness

The Canvas never contains a readiness block. The delivery message qualifies
functional design, technical design, and backlog preparation separately as
`Ready`, `Ready with reservations`, or `Not ready` (natural equivalents in
the requested language), gives a concise evidence-based reason for each, and
cites the blocking questions by number, distinguishing non-blocking
reservations.

A stage is sufficiently supported when the material current information
relevant to it is represented, boundaries are understandable, no unsupported
content fills a gap, and questions identify what the stage must resolve. Do
not declare universal completeness or calculate a readiness score.

## Later Adjustments

Functional or technical design, or Sprint 0, may reveal reliable new
information. Revise the Canvas only when the change is:

- supported by a new or corrected source, answer, or Decision;
- justified as an enrichment, clarification, or correction;
- limited to the affected statements and rows;
- reflected as the new current position, with its source reference.

The Canvas shows the current position with its references, not a change log.
A revision never changes the version, the version date, or the version history
of the document header on its own: at the end of a delivery that modifies a
Canvas that already has a version, and when the user approves or delivers the
Canvas, ask the two-step version question of the
[Document Header Contract](../../../shared/document-header/README.md#versioning-rules).
On a frozen Canvas, adding the header or changing its version requires the
user's express request.
Preserve change history in the internal Project View or a separately
requested audit deliverable. Preserve every value of the Verified column. An
approved or amended Canvas re-enters the information cycle as a source
artefact before a later Project View is normalized.
