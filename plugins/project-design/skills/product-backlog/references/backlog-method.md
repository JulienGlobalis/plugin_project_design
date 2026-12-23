# Product Backlog Method

Default rules of `product-backlog`. The user may disable or adapt any of
them; record the change in the **Règles adaptées** parameter.

## Hierarchy

Application > Module > EPIC > US.

- An **EPIC** is a business objective inside a module, named with an
  infinitive verb (« Gérer les demandes de réservation »). The EPICs of the
  Canvas are the starting EPICs: the backlog seeded by `functional-design`
  carries them, and this skill manages them from the takeover on (identifier,
  description, order, new EPIC on the user's decision).
- A **US** is a user story of inventory 2.1 of the Functional Design,
  identified `US-nnn` there. This skill never creates, splits, or merges a
  user story: such a change goes to `functional-design`, which follows INVEST
  (independent, negotiable, valuable, estimable, small, testable).

## Typical Modules

The modules stay those of inventory 2.1; a new module is a feature change
and goes to `functional-design`.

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

Write them in the Informations complémentaires cell of the User Stories
table as `Type : <types>`, in this order. A type outside the list is a proposal to the user, never a
silent addition.

## Business Rules

A business rule is never a backlog row: it goes under « Règles : » in the
Informations complémentaires of the user stories it constrains, with its
`RG-US-nnn-nn` or `RG-nnn` identifier from the Functional Design.

## Detail Level

Stay macroscopic: the detail of a user story lives in its fiche of the
Functional Design; the backlog keeps its types, rules, triggers, and
scheduled processing as short bullets.

## Sources of the Cells

Take the profiles, the objective, the acceptance criteria, the rules, the
triggers, and the scheduled processing from the fiche of the user story in
section 3 of the Functional Design, otherwise from the cited sources. Write
nothing without a source: an objective or an acceptance criterion without a
source is `***\<A VALIDER\>***`, and a useful idea is proposed in the
delivery message, starting with « Proposition (sans source projet) : »,
never written in a cell.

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

## Estimation

- **Totals:** in the delivery message, sum only the user's numeric Effort
  values (ideal days or story points), per EPIC and per scope, and only when
  they are all numbers; never Priorité or Valeur, and no total for T-shirt
  sizes or MoSCoW. A charge total (management, testing, deployment) only with
  coefficients the user supplies, recorded in **Paramètres**. The EPIC-level
  Effort typed by the user and the sum of its user stories are shown side by
  side, never added together.
- **Envelope:** when the user or a source gives a budget envelope and the
  total exceeds it, propose argued arbitrations (exchange of scope, move to
  Hors MVP, simplification) in the delivery message for the user to decide;
  never apply one alone.
- No figure is proposed in a cell: this skill proposes no story points and no
  estimate.

## Numbering

Identifiers stay stable. A renumbering (for example when the order is lost
after many changes) is only proposed, with an old → new table, and applied
after the user validates it; the delivery message repeats the table.
