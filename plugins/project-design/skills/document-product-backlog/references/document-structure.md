# Product Backlog Document Structure

The artefact `_project-design/product-backlog.md` is the source of truth;
every view is generated from it. Use the language of the artefact.

## Order of a Document

1. The header: cover page and « Sources et versions » page (Word, Google
   Docs), or the « Cartouche » tab (Google Sheets, Excel: the header table,
   then each bold label on its own row above its table), or the H1, header
   table, and the « Sources et versions » heading with its two tables
   (native Markdown). In Word, Google Docs, and Markdown, the preamble of the
   artefact follows the header; a spreadsheet has no preamble.
2. The views the user asked for, recorded in the **Vues de restitution**
   parameter, in this order and under these headings or tab names: « Vue
   détaillée », « Vue par EPIC ». The « Version client » is always a separate
   file whose name ends with « – client » (for example `Product Backlog –
   Démo – v1.0 – client.xlsx`), never a tab of the internal file.
3. « Valeurs à reporter », internal files only, when the artefact has rows
   in it: a section or tab with the same table.
4. « Paramètres », internal files only: a section or tab with the
   **Paramètres** table of the artefact, unchanged, so that the document
   holds every piece of information of the artefact.
5. The « Différences V<N-1> – V<N> » section or tab, last, only when the user
   supplies a version difference table (the one `product-backlog` proposed and
   the user accepted); the document never builds one and never takes it from
   the backlog artefact. Red marks only the changed words of the V<N> column,
   never a Commentaire column. In a client file, its elements are named by
   their text, without identifier.

## View « Détaillée »

All the columns recorded in **Paramètres**, in their order, with the MVP
rows then the Hors MVP rows (a « Périmètre » column holding `MVP` or `Hors
MVP` is added in a spreadsheet right after ID, where parts cannot be
headings; it is derived from the part and is the only added column; in Word,
Google Docs, and Markdown, MVP and Hors MVP are two subheadings). The columns
of **Colonnes masquables au rendu** are hidden in a spreadsheet, never
deleted, so that it stays readable back by identifier; a text document (Word,
Google Docs) is never read back and simply omits them. Keep the bullets of a
cell as separate lines.

## View « Par EPIC »

One row per EPIC: Module, EPIC, its elements as bullets (user stories with
their identifier), « Nb d'éléments », the user's Effort, « Story points
proposés », « Justification », and « Hypothèses / commentaire », taken from
the « Estimation par EPIC » table and the detailed rows. Add the legend of
the gap marking (from **Légende des écarts**) below the table, or in the row
after the last data row of a spreadsheet. A Total row sums only numeric
columns.

## View « Version client »

Only the columns of **Colonnes de la version client**, plus a « Public
cible » column that replaces Profils by the categories of **Publics cibles**
(each row gets the categories of its profiles, in the recorded order). Never
include: an identifier (`EPIC-nnn`, `US-nnn`, `FNC-nnn`), an internal source
or working file, the Écart column, a cell or row that is only a proposal
(starting with « Proposition (sans source projet) : »), a rule identifier
(`RG-nnn`) or any other internal identifier. In short: no internal ID,
internal source, or unvalidated proposal. A proposal cell is left empty; a
row whose User Story or EPIC cell is only a proposal is left out and listed
in the delivery message. The gap marking and its legend are kept: they show
the client what is new or enriched compared to its own document. The
« Documents de référence » keep only the documents of **Documents connus du
client** (ask at the first client version, recommending the client's own
documents only; the Functional Design is internal unless the user says it
was delivered). The totals are at the bottom.

## Gap Marking

Apply the **Légende des écarts** to the rows marked `Nouveau` or `Enrichi`
(by default a red asterisk after the user story for `Nouveau`, blue text of
the user story for `Enrichi`), with the legend in each view that shows it. In
EPIC orientation, mark only the bullets the `Écart` cell names
(`US-012 : Nouveau`). Native Markdown keeps
the `Écart` column instead of colour.

## Totals

Totals are computed from the artefact, only for « Nb d'éléments » and the
Effort and story-point columns whose values are all numbers, never Priorité
or Valeur; no Total row
when no column qualifies. A spreadsheet carries totals by formula (`SUM`)
over the rows of the view; the legend comes after the Total row. The total of « Estimation par EPIC » is never added to the per-row
effort.
