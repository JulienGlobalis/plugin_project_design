# Product Backlog File Reference

`functional-design` creates `.project-design/product-backlog.md` alongside
`.project-design/functional-design.md` and keeps both synchronized. The
backlog is the living list of user stories `US-<num>`, grouped by the Canvas
EPICs, that serves as the basis for splitting the project. The
`product-backlog` skill takes it over, on the user's agreement, for its EPIC
and user-story tables, harmonization, and estimation support; until then, `functional-design` seeds and synchronizes
it.

## Purpose

Once the Project Canvas is frozen, the Canvas no longer changes. Scope then
evolves in the backlog: features added, clarified, split, moved between MVP and
Outside MVP, or withdrawn are recorded here and in Functional Design inventory
2.1, never silently in the Canvas.

## Estimation Scales

Before creating the backlog, ask the user to choose the three scales in one
question block, presented with the Canvas freeze question and the formats question of the
two deliverables (Excel, Google Sheets for the backlog). Recommend nothing
beyond the defaults stated here; never infer a scale from silence.

| Column | Options | Column label (FR / EN) | Allowed values |
| --- | --- | --- | --- |
| Effort | Ideal days | `Effort (jours idéaux)` / `Effort (ideal days)` | Positive number |
| Effort | Story points | `Effort (story points)` / `Effort (story points)` | Number from the team's sequence |
| Value | MoSCoW | `Valeur (MoSCoW)` / `Value (MoSCoW)` | `Must`, `Should`, `Could`, `Won't` |
| Value | T-shirt size | `Valeur (taille T-shirt)` / `Value (T-shirt size)` | `XS`, `S`, `M`, `L`, `XL` |
| Priority | Integer | `Priorité (1 à N)` / `Priority (1 to N)` | Integer from 1 to N; 1 is the highest priority |
| Priority | T-shirt size | `Priorité (taille T-shirt)` / `Priority (T-shirt size)` | `XS`, `S`, `M`, `L`, `XL` |

When the user chooses an integer priority, ask for the upper bound N; the
default is 5 when the user accepts it. Write the chosen N in the column label
(for example `Priorité (1 à 5)`). 1 is always the highest priority; the
preamble states it.

Once created, the backlog file is the only record of the chosen scales (in
step-by-step mode, the Functional Design controls hold them until step 2
creates the backlog): the column labels
carry them and the preamble restates them with their allowed values. In an
update, read the scales from the existing backlog and never ask again. When the
user later changes a scale, update the column label and the preamble only;
never convert, clear, or rewrite an existing value, and list the rows already
carrying a value in the delivery message for the user to review.

## Structure

```markdown
# Product Backlog — <projet>

| Propriété | Valeur |
|---|---|
| Titre | Product Backlog |
| Sous-titre | <projet> |
| Version | Aucune version transmise |
| Date de la version | Aucune version transmise |

**Documents de référence**

| Document | Description du document | Date |
|---|---|---|
| Project Canvas — <projet> (version <M.m>) | <description courte> | <JJ/MM/AAAA> |
| Conception fonctionnelle — <projet> | <description courte> | <JJ/MM/AAAA ou Aucune version transmise> |

**Versions successives**

| Version | Date de livraison | Commentaire |
|---|---|---|

<preamble>

## MVP

| ID | Application | Module | EPIC | Fonctionnalité | Description succincte | Profil | Source | Effort (<échelle>) | Valeur (<échelle>) | Priorité (<échelle>) |
|---|---|---|---|---|---|---|---|---|---|---|

## Hors MVP

| ID | Application | Module | EPIC | Fonctionnalité | Description succincte | Profil | Source | Effort (<échelle>) | Valeur (<échelle>) | Priorité (<échelle>) |
|---|---|---|---|---|---|---|---|---|---|---|
```

The file opens with the document header of the shared
[Document Header Contract](../../../shared/document-header/README.md): title
« Product Backlog », subtitle the project name by default, both proposed with
the other creation questions of `functional-design` and confirmed by the user;
version and version date « Aucune version transmise » until the user creates
a first version. The « Documents de référence » table lists the Project Canvas
(with its version when it has one) and the Functional Design (with its
version, or `Aucune version transmise` in the Date cell when it has none
yet), then any other source document cited in the backlog, each with a short
description and its date. The Source cells name each document by the full
name of its row, never by an abbreviation. The Source cells copied from the
Canvas keep their content; when the Canvas still uses an abbreviation, the
copied cell takes the full name given by the Canvas « Documents de
référence » table, without modifying the Canvas. The backlog version is independent
of the Functional Design version: ask the version question for each file
that a delivery modifies.

At each new backlog version, when a previous version was delivered, propose a
[version difference table](../../../shared/document-header/README.md#version-difference-tables)
against that previous version: rows added, rows removed, rows moved between
the MVP and Outside MVP parts, and changed Effort, Value, or Priority values,
each item named by its ID. It is written only when the user accepts, in the
delivery message or, when the user asks, in a separate file under
`documents/product-backlog/`; never in the backlog itself.

English headings and column labels: `## MVP`, `## Outside MVP`, and `ID |
Application | Module | EPIC | Feature | Short description | Profile | Source |
Effort (<scale>) | Value (<scale>) | Priority (<scale>)`. Write the
headings and labels in the Canvas language. The part carries the scope: there
is no scope column. There is no Verified column: the user adds one if
wanted, and a column the user added is never written by the skill. Keep both parts even when one is empty.

The preamble states in a few sentences that the backlog was created from
the EPICs of section 5 of the Project Canvas and the user stories of the
Functional Design on `<date>`, that it is synchronized with
inventory 2.1 of the Functional Design, that the Effort, Value, and
Priority columns are filled by the user, and the chosen scales with their
allowed values.

## Creation From the Canvas

- Write one row per user story extracted from each Canvas EPIC: the user
  stories of a 5.2 EPIC go to the MVP part and those of a 5.3 EPIC to the
  Outside MVP part, in the order of the EPICs, then of the user stories
  within an EPIC. The 5.3 introductory paragraphs (removals and exclusions)
  never become rows.
- Copy the Application, Module, and EPIC cells from the Canvas row of the
  EPIC. Feature is the user story name; Short description gives its main
  capabilities in `•` bullets; Profile lists the actors of its fiche, one per
  bullet; Source cites the sources of the user story, with the same `<br>`,
  `•`, and `&nbsp;&nbsp;◦` conventions as the Canvas, never an abbreviation.
- A feature-level Canvas, written before `project-framing` 0.19, seeds as
  before: one row per 5.2 or 5.3 row, Application, Module, Feature, Short
  description, Profile, and Source cells copied unchanged, the EPIC cell
  empty.
- Keep the
  first description bullet of an option (« Option proposée par le
  candidat », « Option prévue par la consultation », « Option demandée par
  <client> ») in every later revision,
  so that the estimate can price options separately; remove it only when the
  user decides the feature is no longer an option.
- **ID:** assign one stable user-story identifier per row (`US-001`,
  `US-002`…), numbered across both parts. It is the same identifier as in
  Functional Design inventory 2.1 and the detailed specification.
- **Effort, Value, Priority:** always created empty, with the chosen scales in
  their column labels.

## User-Owned Columns

Effort, Value, Priority, and every column the user added (for example a
Verified column, including the one of a backlog seeded before methodology
0.16) belong to the user. The skill never writes, changes, or clears a value
in them: every row starts with these columns empty. When a row carrying
user values is split, merged, or materially changed, keep the values on the
row that keeps the identifier and report the affected rows in the delivery
message for the user to review.

## Synchronization With the Functional Design

The backlog and inventory 2.1 of the Functional Design always list the same
user stories with the same ID, Application, Module, and Feature name, and
each backlog row carries the EPIC of its fiche; the backlog part carries the
scope.
Every change applies to both files in the same update, with one change-history
record in the Functional Design:

- **Addition:** a user story validated during functional design gets a new
  `US-<num>`, an EPIC of its module (ask which one when several fit, or propose a new
  EPIC, created only on the user's agreement), a new row in both files (when the user does not say where, ask whether it belongs to the MVP or the Outside MVP part), and a Source cell stating its origin (for example
  `Échange avec <client> du <date>` or `Proposition du candidat, non décrite
  dans les documents fournis`). User-owned columns stay empty. The row goes
  after the last row of its module in its part, or at the end of the part
  when the module has no row there.
- **Clarification or correction:** update the description, profile, or source
  in the backlog when the feature definition changes; keep the ID. When the
  Canvas is frozen and a Source cell copied from it cites a wrong location
  (for example a row range shifted by one), leave the cell as in the Canvas,
  report the discrepancy, propose the Canvas correction, and cite the
  correct location in the detailed specification. When no location of the
  source supports the cell, propose removing that reference from the Canvas,
  record the proposal under « Points en attente », and cite in the detailed
  specification only the sources that do support the feature.
- **Scope move:** a feature moved between MVP and Outside MVP on the user's
  decision moves its row to the other part, with its ID and user values, at
  the end of that part's rows for its module, or at the end of the part when
  the module has no row there; inventory 2.1 is unchanged and the frozen
  Canvas is not changed. Record it with the change type `Scope move`.
- **Split:** keep the original ID on one row and give new IDs to the others.
- **Withdrawal:** before withdrawing a feature, check it against the Canvas
  objectives and success criteria and against the sources; search the sources themselves, not only the
  documents cited in its Source cell: when the feature
  meets a mandatory requirement of the sources (for example a requirement of
  the tender documents) or a success criterion, say so with its reference.
  Also name the features that depend on it and would lose their purpose (for
  example consulting a journal whose recording is withdrawn), so that the
  user can decide on them too. When the withdrawal contradicts the Canvas (a
  constraint, a risk, or a success criterion that requires the feature), say
  so with the Canvas section; after the user confirms, record under
  « Points en attente » the Canvas correction to propose to `project-framing`,
  applied only on the user's express request when the Canvas is frozen.
  Before withdrawing an MVP feature, always
  ask whether it should move to the Outside MVP part instead. Ask it as a
  choice between two named options, never as a yes-or-no question, for
  example: « Que faire de US-106 ? 1. La passer en Hors MVP ; 2. Confirmer
  son retrait du projet. » For a feature already Outside MVP, ask only option
  2 as a confirmation.
  - On option 1, move the row to Outside MVP with its ID and user values, as
    a scope move; after the takeover by `product-backlog`, record the scope
    move in the change history only and let `product-backlog` move the row.
  - On option 2, remove the row from the
    backlog (before the takeover only) and the feature from inventory 2.1. Record it with the change type
    `Withdrawal` in the Functional Design change history, with the ID, name,
    and any user value it carried (Effort, Value, Priority, or a column the user added), and mark its
    detailed section as withdrawn.

Never reuse an ID, even after a withdrawal.

The delivery message states where each added or moved row was placed: the
part and the row number within it (for example « US-251 ajoutée en Hors MVP,
ligne 9 »). The row number is the one at the time of that delivery; a later
addition, move, or withdrawal in the same part may shift it.

Never reorder rows by priority, and never invent an effort, value, priority,
sprint, release, or EPIC.

Identifiers stay stable. When the order of the US identifiers is lost after
many changes, propose a renumbering with an old → new table and apply it only
after the user validates it, in inventory 2.1, the detailed specification,
the change history, and, before the takeover, the backlog; warn when a
version was already delivered.

## After Takeover by product-backlog

Once `product-backlog` manages the backlog (marker « Géré par `product-backlog` »), never write `.project-design/product-backlog.md`. The marker is the preamble sentence « Géré par `product-backlog`
depuis le <date> » and the **Gestion** parameter of the backlog. From then
on:

- record every feature change (addition, clarification, correction,
  withdrawal, split) only in inventory 2.1, the detailed specification, and
  the change history;
- do not apply scope moves: the MVP and Outside MVP parts belong to
  `product-backlog`; a move the user chose during a withdrawal (option 1) is
  recorded as `Scope move` in the change history, and `product-backlog`
  applies it after asking the user;
- an EPIC created, renamed, or given a user story on the user's agreement is
  recorded in the fiches and the change history only; `product-backlog`
  applies it to the backlog at its next run, with its `EPIC-nnn` number;
- end the delivery by proposing to run `product-backlog`, which
  resynchronizes the backlog from the change-history records after its
  **Repère de synchronisation**;
- a US renumbering validated by the user is recorded in the change history
  with its old → new table, so that `product-backlog` applies it.
