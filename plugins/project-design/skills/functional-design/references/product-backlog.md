# Product Backlog File Reference

`functional-design` creates `_project-design/product-backlog.md` alongside
`_project-design/functional-design.md` and keeps both synchronized. The
backlog is the living list of features that serves as the basis for splitting
the project. The future `product-backlog` skill will take it over for
decomposition into epics and stories, harmonization, and prioritization
support; until then, `functional-design` only seeds and synchronizes it.

## Purpose

Once the Project Canvas is frozen, the Canvas no longer changes. Scope then
evolves in the backlog: features added, clarified, split, moved between MVP and
Outside MVP, or withdrawn are recorded here and in the Functional Design
inventory, never silently in the Canvas.

## Estimation Scales

Before creating the backlog, ask the user to choose the three scales in one
question block, presented with the Canvas freeze question. Recommend nothing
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

The backlog file is the only record of the chosen scales: the column labels
carry them and the preamble restates them with their allowed values. In an
update, read the scales from the existing backlog and never ask again. When the
user later changes a scale, update the column label and the preamble only;
never convert, clear, or rewrite an existing value, and list the rows already
carrying a value in the delivery message for the user to review.

## Structure

```markdown
# Product Backlog — <project>

<preamble>

| ID | Périmètre | Application | Module | Fonctionnalité | Description succincte | Profil | Source | Vérifié | Effort (<échelle>) | Valeur (<échelle>) | Priorité (<échelle>) |
|---|---|---|---|---|---|---|---|---|---|---|---|
```

English column labels: `ID | Scope | Application | Module | Feature | Short
description | Profile | Source | Verified | Effort (<scale>) | Value (<scale>) |
Priority (<scale>)`. Write the labels in the Canvas language.

The preamble states in a few sentences that the backlog was created from
section 5 of the Project Canvas on `<date>`, that it is synchronized with
inventory 2.2 of the Functional Design, that the Verified, Effort, Value, and
Priority columns are filled by the user, and the chosen scales with their
allowed values.

## Creation From the Canvas

- Copy every row of the Canvas 5.2 MVP table, then every row of the 5.3 Outside
  MVP table, in their order. The 5.3 introductory paragraphs (removals and
  exclusions) never become rows.
- Keep the Application, Module, Feature, Short description, Profile, Source,
  and Verified cells exactly as in the Canvas, with the same `<br>`, `•`, and
  `&nbsp;&nbsp;◦` conventions.
- **ID:** assign one stable feature identifier per row (`FNC-001`,
  `FNC-002`…). It is the same identifier as the Functional Design inventory
  row and detailed specification.
- **Scope:** `MVP` for a 5.2 row, `Hors MVP` (EN: `Outside MVP`) for a 5.3 row.
- **Effort, Value, Priority:** always created empty, with the chosen scales in
  their column labels.

## User-Owned Columns

Verified, Effort, Value, and Priority belong to the user. The
skill never writes, changes, or clears a value in them. When a row carrying
user values is split, merged, or materially changed, keep the values on the
row that keeps the identifier and report the affected rows in the delivery
message for the user to review.

## Synchronization With the Functional Design

The backlog and inventory 2.2 of the Functional Design always list the same
features with the same ID, Application, Module, Feature name, and Scope.
Every change applies to both files in the same update, with one change-history
record in the Functional Design:

- **Addition:** a feature validated during functional design gets a new ID, a
  new row in both files, and a Source cell stating its origin (for example
  `Échange avec <client> du <date>` or `Proposition du candidat, non décrite
  dans les documents fournis`). User-owned columns stay empty.
- **Clarification or correction:** update the description, profile, or source
  in the backlog when the feature definition changes; keep the ID.
- **Scope move:** a feature moved between MVP and Outside MVP on the user's
  decision changes its Scope cell in both files; the frozen Canvas is not
  changed.
- **Split:** keep the original ID on one row and give new IDs to the others.
- **Withdrawal:** set Scope to `Retirée` (EN: `Withdrawn`) and keep the row,
  so its history and user values remain visible. Never delete a row or reuse
  an ID.

Never reorder rows by priority, and never invent an effort, value, priority,
sprint, release, epic, or user story.
