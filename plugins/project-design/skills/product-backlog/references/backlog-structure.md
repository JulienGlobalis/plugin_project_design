# Product Backlog Structure

The artefact `_project-design/product-backlog.md` after its takeover by
`product-backlog`. Write headings, labels, and parameters in the language of
the Functional Design; the French labels below are the defaults.

## Layout

```markdown
# Product Backlog — <projet>

<document header of the shared Document Header Contract>

<preamble: a few sentences — managed since, sources of the rows, user-owned
columns, what the « Estimation par EPIC » table is>

**Paramètres**

| Paramètre | Valeur |
|---|---|
| Gestion | Géré par `product-backlog` depuis le <JJ/MM/AAAA> |
| Repère de synchronisation | <dernière ligne d'historique de la conception fonctionnelle reprise, ou sa date> |
| Orientation | <EPIC ou US> |
| Périmètre | <MVP seul, ou MVP et Hors MVP> |
| Colonnes | <colonnes retenues, dans l'ordre> |
| Colonnes masquables au rendu | <par défaut : Écart, FNC, Source ; l'utilisateur peut en ajouter, Vérifié compris> |
| Échelles | Effort : <échelle> ; Valeur : <échelle> ; Priorité : <échelle> |
| Ordre des profils | <liste> |
| Ordre des types d'implémentation | <liste fermée de la méthode, ou adaptée> |
| Ordre des sources | <documents seulement, la conception fonctionnelle d'abord, puis ordre de première citation> |
| Expression de besoin initiale | <nom complet du document du client, ou « pas de marquage »> |
| Légende des écarts | <par défaut : astérisque rouge = Nouveau ; texte bleu = Enrichi> |
| Élément de référence (1 point) | <seulement après la première proposition de story points> |
| Vues de restitution | <Détaillée, Par EPIC, Version client : celles demandées> |
| Publics cibles | <catégorie : profils ; …> |
| Documents connus du client | <documents de référence gardés dans la version client> |
| Colonnes de la version client | <liste> |
| Coefficients de charge | <seulement s'ils sont fournis> |
| Enveloppe | <seulement si elle est fournie, avec sa source> |
| Règles adaptées | <règle de la méthode désactivée ou adaptée, et comment> |
| Fonctionnalités non reprises | <FNC de l'inventaire 2.1 hors du backlog, par exemple les Hors MVP en « MVP seul »> |

## MVP

<detailed table>

## Hors MVP

<detailed table, only when the scope keeps it>

## Estimation par EPIC

| Module | EPIC | Nb d'éléments | Effort (<échelle>) | Story points proposés | Justification | Hypothèses / commentaire |
|---|---|---|---|---|---|---|
| **Total** | | **<somme>** | **<somme si l'échelle est numérique>** | | | |

## Valeurs à reporter

| FNC/US | Vérifié | Effort | Valeur | Priorité |
|---|---|---|---|---|
```

The **Repère de synchronisation** names the last history row taken into
account by its date, its concerned identifiers, and its change type, since
several rows can share a date.

Omit a parameter row that has no value yet, except Gestion, Repère de
synchronisation, Orientation, Périmètre, Colonnes, and Échelles. Write the
« Valeurs à reporter » section only while it has rows. The backlog never holds
a version difference table: an accepted one goes in the delivery message or in
a separate file under `_project-design/documents/`.

## Columns

Default columns, in this order:

| ID | Application | Module | EPIC | Profils | User Story | Objectif | Informations complémentaires | Écart | FNC | Source | Valeur | Effort | Priorité |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

- **ID:** `US-nnn` in US orientation, `EPIC-nnn` in EPIC orientation.
- **Application, Module:** as in inventory 2.1 of the Functional Design.
- **EPIC:** the « super feature » named with an infinitive verb.
- **Profils:** the « En tant que », in the constant profile order.
- **User Story:** the « je veux », an infinitive verb; in EPIC orientation,
  one bullet per user story, each bullet carrying its `US-nnn`
  (`• US-012 Créer une fiche`).
- **Objectif:** the « afin de », taken from the sources; without a source,
  it starts with « Proposition (sans source projet) : ».
- **Informations complémentaires:** `Type : <types>`, then `Règles :`,
  acceptance criteria, screens, actions, and automatic processing, as
  bullets separated by `<br>`.
- **Écart:** empty, `Nouveau` (absent from the initial expression of needs),
  or `Enrichi` (enriched compared to it); the justifying source is in Source.
  In EPIC orientation, one line per marked bullet (`US-012 : Nouveau`),
  unmarked bullets omitted. Absent when the user chose « pas de marquage »
  or named no initial expression of needs.
- **FNC:** the source feature identifiers, `<br>`-separated in EPIC
  orientation.
- **Source:** the cited sources by full document name followed by the
  location in brackets, as the Document Header Contract writes it
  (`• <Document> (§x p.y)`), or `Conception fonctionnelle (§x)`; an exchange
  without a written record as « échange avec le client du <JJ/MM/AAAA> »;
  never the Project Canvas or a « (question N) » pointer.
- **Vérifié:** kept, user-owned, only when the seeded file has it, placed
  after Source and before Valeur.
- **Valeur, Effort, Priorité:** user-owned, the scale in the label (for
  example `Effort (jours idéaux)`). The default order replaces the order of
  the seeded file unless the user keeps it (creation question 2). In EPIC
  orientation they carry the user's EPIC-level values: values the seeded
  file held per FNC never go on an EPIC row, even an EPIC with a single FNC;
  they go to « Valeurs à reporter ».
- **Column added by the user:** user-owned and empty unless the user gives
  the rule to fill it (recorded in **Règles adaptées**), placed where the
  user says, otherwise before Valeur.

The traceability columns ID, FNC, Source, and Écart are mandatory in the
Markdown. A rendered document may hide Écart, FNC, and Source: they are
hidden, never deleted, so that a spreadsheet stays readable back by
identifier. The client version has no identifier.

Escape a `|` inside a cell as `\|`; separate lines inside a cell with `<br>`.

## Valeurs à reporter

Each row is keyed by the identifier that carried the values before: the
`FNC-nnn` of the seeded file, or the `US-nnn` or `EPIC-nnn` of a managed
backlog. When a later change lets a row carry a reported value again (for
example a switch from EPIC to US orientation), move the value back to that
row, remove it from this table, and list the move in the delivery message;
otherwise a row is removed only on the user's indication.

## Identifiers

`EPIC-nnn` and `US-nnn` are assigned by `product-backlog`, stable, and never
reused, even after a removal; a renumbering the user validated is the only
exception, numbering the MVP rows first, then Hors MVP, in table order. `FNC-nnn` are those of `functional-design`. A
renumbering is only proposed, with an old → new table, and applied after the
user validates it.

## Estimation par EPIC

One row per EPIC, in the order of the detailed table. « Nb d'éléments » is
the number of user stories (US orientation) or of user-story bullets (EPIC
orientation). « Effort » is the user's EPIC-level estimate; it is never added
to the per-row effort, and the preamble says so. The user types it in one
place only: this table in US orientation; the EPIC row in EPIC orientation,
which this table repeats. « Story points proposés »
and « Justification » carry the skill's proposals, each starting with
« Proposition (sans source projet) : » until the user adopts it. Write the
bold Total row only for columns whose values are all numbers.

## Takeover Marker

The preamble sentence « Géré par `product-backlog` depuis le <JJ/MM/AAAA> »
and the **Gestion** parameter tell `functional-design` that it must no
longer write this file.
