# Product Backlog Method

Default rules of `product-backlog`. The user may disable or adapt any of
them; record the change in the **Règles adaptées** parameter.

## Hierarchy

Application > Module > EPIC > FNC > US.

- An **EPIC** is a « super feature » grouping the features of one business
  object or one goal inside a module, named with an infinitive verb
  (« Gérer les demandes »).
- A **FNC** is a feature of inventory 2.1 of the Functional Design.
- A **US** is a user story derived from one FNC, named with an infinitive
  verb. One user story per FNC by default; several only when the FNC combines
  distinct actions, or when the sources show different profiles or
  objectives (INVEST: independent, negotiable, valuable, estimable, small,
  testable). Never a user story without a source FNC, never a new feature.

## Typical Modules

Propose, never impose: Accueil, Connexion, Éléments transverses, the business
modules, Administration, and a technical takeover module (data migration,
existing-system takeover). The modules stay those of inventory 2.1; a new
module is a feature change and goes to `functional-design`.

## Order Inside an EPIC

Keep a constant order: list and filters, detail, create, modify (including
status changes), delete or archive, then other actions.

## Implementation Types

Every element projects onto a screen, an action, or an automatic processing.
Its type comes from this closed list, in this order:

1. `navigation`
2. `liste/filtre`
3. `écran de consultation`
4. `écran de saisie`
5. `action sur une sélection`
6. `changement de statut`
7. `suppression`
8. `import`
9. `export`
10. `génération de document`
11. `envoi de courriel`
12. `notification dans l'application`
13. `traitement automatique planifié ou déclenché`
14. `tableau de bord`
15. `recherche`
16. `reprise de données`

Write them in the Informations complémentaires cell as `Type : <types>`, in
this order. A type outside the list is a proposal to the user, never a
silent addition.

## Business Rules

A business rule is never a backlog row: it goes under « Règles : » in the
Informations complémentaires of the user stories it constrains, with its
`RG-nnn` identifier when the Functional Design has one.

## Detail Level

Stay macroscopic on complex modules (one user story per significant
capability, details in Informations complémentaires); detail the screens,
actions, and automatic processing as bullets.

## Sources of the Informations Complémentaires

Take rules, acceptance criteria, screens, and fields from section 3 of the
Functional Design when it details the feature, otherwise from the cited
sources. Write nothing without a source; a useful idea without a source is a
proposal starting with « Proposition (sans source projet) : ».

## Constant Order of Lists

Profiles, implementation types, and sources keep the order recorded in the
**Paramètres** table in every cell and every row.

## Traceability

Cite every source by its full document name with its section, page, or
meeting minute, as `<Document> (§x p.y)`. The Functional Design is a source,
cited as `Conception fonctionnelle (§x)`. A « (question N) » pointer copied
from the Canvas is replaced by the Functional Design section that records
the answer or by the written record of the exchange; an exchange with no
written record is cited as « échange avec le client du <JJ/MM/AAAA> » and
never listed among the reference documents. An element supported only by the
Project Canvas is reported to the user, who either removes it or keeps it as
a marked proposal; the Canvas itself is never cited. A citation error found
in the Functional Design is reported to the user and fixed by
`functional-design`.

## Gaps With the Initial Expression of Needs

When the user named the initial expression of needs, mark in the `Écart`
column every element absent from it (`Nouveau`) or enriched compared to it
(`Enrichi`: the need is there, but the backlog adds a rule, a field, a screen,
an action, or a profile it does not state), with the source that justifies
it. A rewording alone is not a gap. The marking applies to the user story: in
rendered documents, the asterisk follows the user story text and the blue
colours that text (the bullet in EPIC orientation). The rendered marking (colour,
asterisk) follows the **Légende des écarts** parameter and appears only in
rendered documents.

## Estimation

- **Story points:** proposed per EPIC only, on the modified Fibonacci scale
  1, 2, 3, 5, 8, 13, 20 (20 is the cap; split a larger EPIC). At the first
  proposal, ask the user which element is worth 1 point, recommending the
  simplest one (a list and a form). Give a justification per EPIC.
- **Proposals:** every proposed figure and justification starts with
  « Proposition (sans source projet) : » until the user adopts it; the
  argument goes in the Justification cell, or after the proposal in the same
  cell for an Objectif; it never
  goes into Valeur, Effort, or Priorité.
- **Totals:** sum only « Nb d'éléments » and the user's numeric Effort
  (ideal days or story points); never Priorité or Valeur, and no total for
  T-shirt sizes or MoSCoW. A development
  total is in ideal days. A charge total (management, testing, deployment)
  only with coefficients the user supplies, recorded in **Paramètres**.
- **Envelope:** when the user or a source gives a budget envelope and the
  total exceeds it, propose argued arbitrations (exchange of scope, move to
  Hors MVP, simplification) for the user to decide; never apply one alone.

## Numbering

Identifiers stay stable. A renumbering (for example when the order is lost
after many changes) is only proposed, with an old → new table, and applied
after the user validates it; the delivery message repeats the table.
