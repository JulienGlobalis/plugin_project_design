# Product Backlog Structure

The artefact `.project-design/product-backlog.md` after its takeover by
`product-backlog`. Write headings, labels, and parameters in the language of
the Functional Design; the French labels below are the defaults.

## Layout

```markdown
# Product Backlog — <projet>

<document header of the shared Document Header Contract>

<preamble: a few sentences — managed since, the EPIC table and the User
Stories table, the user-owned columns>

**Paramètres**

| Paramètre | Valeur |
|---|---|
| Gestion | Géré par `product-backlog` depuis le <JJ/MM/AAAA> |
| Repère de synchronisation | <dernière ligne d'historique de la conception fonctionnelle reprise> |
| Périmètre | <MVP seul, ou MVP et Hors MVP> |
| Colonnes | <colonnes retenues de chaque tableau, dans l'ordre> |
| Colonnes masquables au rendu | <par défaut : Source ; l'utilisateur peut en ajouter> |
| Échelles | Effort : <échelle> ; Valeur : <échelle> ; Priorité : <échelle> |
| Ordre des profils | <liste> |
| Ordre des types d'implémentation | <liste fermée de la méthode, ou adaptée> |
| Ordre des sources | <documents seulement, la conception fonctionnelle d'abord, puis ordre de première citation> |
| Vues de restitution | <Détaillée, Par EPIC, Version client : celles demandées> |
| Publics cibles | <catégorie : profils ; …> |
| Documents connus du client | <documents de référence gardés dans la version client> |
| Colonnes de la version client | <liste> |
| Coefficients de charge | <seulement s'ils sont fournis> |
| Enveloppe | <seulement si elle est fournie, avec sa source> |
| Règles adaptées | <règle de la méthode désactivée ou adaptée, et comment> |
| Fonctionnalités non reprises | <US de l'inventaire 2.1 hors du backlog, par exemple les Hors MVP en « MVP seul »> |

## EPIC

<EPIC table>

## User Stories

<User Stories table>

## Valeurs à reporter

| ID | Effort | Valeur | Priorité |
|---|---|---|---|---|
```

The **Repère de synchronisation** names the last history row taken into
account by its date, its concerned identifiers, and its change type, since
several rows can share a date.

Omit a parameter row that has no value yet, except Gestion, Repère de
synchronisation, Périmètre, Colonnes, and Échelles. Write the « Valeurs à
reporter » section only while it has rows. The backlog never holds a version
difference table: an accepted one goes in the delivery message or in a
separate file under `documents/product-backlog/`.

## Columns

MVP and Hors MVP rows share the same two tables; the Périmètre column, after
Priorité, carries the scope of each row. Default column names, in this
order:

EPIC table:

| ID | Application | Module | EPIC | Description | User Stories | Source | Valeur | Effort | Priorité | Périmètre |
|---|---|---|---|---|---|---|---|---|---|---|---|

User Stories table:

| ID | EPIC | User Story | Critère d'acceptation | Informations complémentaires | Source | Valeur | Effort | Priorité | Périmètre |
|---|---|---|---|---|---|---|---|---|---|

- **ID:** `EPIC-nnn` in the EPIC table, `US-nnn` in the User Stories table.
- **Application, Module:** as in inventory 2.1 of the Functional Design.
- **EPIC (EPIC table):** the business objective inside a module, named with
  an infinitive verb, taken from the backlog seeded from the Canvas EPICs.
- **Description:** 2 to 5 `•` bullets naming the main capabilities of the
  EPIC.
- **User Stories:** the user stories of the EPIC, one bullet each, each
  bullet carrying its `US-nnn` and its name (`• US-012 Créer une demande`),
  in the order of the User Stories table.
- **EPIC (User Stories table):** the EPIC identifier and name
  (`EPIC-003 Gérer les demandes de réservation`).
- **User Story:** the sentence
  « En tant que <profils>, je peux <action> dans l'objectif de <objectif> ».
  The profiles are the actors of
  the user story's fiche, in the constant profile order, joined by « ou »
  (« En tant que Gestionnaire ou Agent ») and with « qu' » before a vowel
  (« En tant qu'Agent »); when every profile of the project is concerned,
  write « En tant qu'utilisateur (tous profils) »; the action is the user story
  name, an infinitive verb; the objective comes from the fiche or the cited
  sources. An objective with no source is written `***\<A VALIDER\>***`
  (bold italic, the angle brackets escaped so that Markdown renderers keep
  them), with no proposal in its place; a proposal goes in the delivery
  message.
- **Critère d'acceptation:** the acceptance criteria `AC-US-nnn-nn` of the
  fiche, one `•` bullet each, without their identifiers; `***\<A
  VALIDER\>***` when the fiche has none.
- **Informations complémentaires:** `Type : <types>`, then `Règles :` with
  the `RG-US` and `RG` rules of the fiche, the triggers and scheduled
  processing, as bullets separated by `<br>`.
- **Source:** the cited sources by full document name followed by the
  location in brackets, as the Document Header Contract writes it
  (`• <Document> (§x p.y)`); the Functional Design is cited as
  `• Conception fonctionnelle (§3.1)`, its section of the user story; an
  exchange without a written record as « échange avec le client du
  <JJ/MM/AAAA> »; never the Project Canvas or a « (question N) » pointer.
- **No Verified column:** neither table has one. The user may add one, as
  any column the user added, never written by the skill.
- **Valeur, Effort, Priorité:** user-owned, the scale in the label (for
  example `Effort (jours idéaux)`), in both tables. The EPIC table values are
  the user's EPIC-level estimates, created empty; they are never computed
  from the user-story values, and user-story values never go on an EPIC row.
- **Périmètre:** `MVP` or `Hors MVP` (EN `Outside MVP`). An EPIC is MVP as
  soon as one of its user stories is MVP, otherwise Hors MVP; a user story
  may keep another scope than its EPIC. In « MVP seul », the Hors MVP user
  stories and the EPICs left without an MVP user story are left out.
- **Column added by the user:** user-owned and empty unless the user gives
  the rule to fill it (recorded in **Règles adaptées**), placed where the
  user says, otherwise before Valeur.

The ID and Source columns are mandatory in the Markdown. A rendered document
may hide Source: it is hidden, never deleted, so that a spreadsheet stays
readable back by identifier. The client version has no identifier.

Escape a `|` inside a cell as `\|`; separate lines inside a cell with `<br>`.

## Row Order

EPIC rows: the MVP rows first, then Hors MVP, each in the module order of
inventory 2.1, then in the order of the EPICs within a module. User Stories
rows follow the order of the EPIC table, then the order of the user stories
within an EPIC. A row added later goes after the last row of its EPIC (user
story) or of its module and scope (EPIC). Rows are never reordered by
priority.

## Valeurs à reporter

Each row is keyed by the identifier that carried the values before: the
`US-nnn` or `FNC-nnn` of the seeded file, or the `US-nnn` or `EPIC-nnn` of a
managed backlog. A row of a backlog in the old layout that grouped several
features, or a feature spread over several rows, is keyed by its old
identifier followed by its features, for example `US-008 (FNC-002,
FNC-003)`: its new user story is not known, and the user places its values. A row of the table holds a value that no cell can carry,
for example the values of a user story left out by « MVP seul »; a column
the user added that no table keeps is added to this table. When a later change lets a row carry a
reported value again (for example a switch from « MVP seul » to MVP and Hors
MVP), move the value back to that row, remove it from this table, and list
the move in the delivery message; otherwise a row is removed only on the
user's indication.

## Identifiers

`EPIC-nnn` is assigned by `product-backlog`, one per EPIC, stable, and never
reused, even after a removal. `US-nnn` is the identifier of the Functional
Design, taken unchanged: this skill never assigns, splits, or merges a user
story. A renumbering is only proposed, with an old → new table, and applied
after the user validates it, numbering the MVP rows first, then Hors MVP, in
table order; a US renumbering is applied by `functional-design`.

## Takeover Marker

The preamble sentence « Géré par `product-backlog` depuis le <JJ/MM/AAAA> »
and the **Gestion** parameter tell `functional-design` that it must no
longer write this file.
