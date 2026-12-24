# Product Backlog Document Structure

The artefact `.project-design/product-backlog.md` is the source of truth;
every view is generated from it. Use the language of the artefact.

## Order of a Document

1. The header: cover page and « Sources et versions » page (Word, Google
   Docs), or the « Cartouche » tab (Google Sheets, Excel: the header table,
   then each bold label on its own row above its table), or the H1, header
   table, and the « Sources et versions » heading with its two tables
   (native Markdown). In Word, Google Docs, and Markdown, the preamble of the
   artefact follows the header; a spreadsheet has no preamble.
2. The views the user asked for, recorded in the **Vues de restitution**
   parameter, in this order, named « Vue détaillée » and « Vue par EPIC » in a spreadsheet and in Word or Google Docs. In Markdown the detailed view has no wrapper heading: its tables stay directly under the `## EPIC` and `## User Stories` headings of the working file; a « Vue par EPIC » in the same Markdown file comes after them under its own `## Vue par EPIC` heading. Spreadsheet tab names are unchanged. The « Version client » is always a separate
   file whose name ends with « – client » (for example `Product Backlog –
   Démo – v1.0 – client.xlsx`), never a tab of the internal file.
3. « Valeurs à reporter », internal files only, when the artefact has rows
   in it: a section or tab with the same table.
4. « Paramètres », internal files only: a section or tab with the
   **Paramètres** table of the artefact, unchanged, so that the document
   holds every piece of information of the artefact.
5. The « Différences V<N-1> – V<N> » section or tab, last, only when a version
   difference table is handed over by the business skill (the one
   `product-backlog` proposed and the user accepted) or supplied by the user;
   the document never builds one and never takes it from
   the backlog artefact. Red marks only the changed words of the V<N> column,
   never a Commentaire column. In a client file, its elements are named by
   their text, without identifier.

## View « Détaillée »

« Vue détaillée » renders the EPIC table and the User Stories table of the
artefact, with all the columns recorded in **Paramètres**, in their order,
the Périmètre column included, rows in the order of the artefact. In Word,
Google Docs, and Markdown, the two tables follow each other under the
subheadings « EPIC » and « User Stories »; in Markdown the view keeps the ## EPIC and ## User Stories headings and the column labels of the working file, so that the values the user types in Effort, Valeur, and Priorité can be read back (`values_pending`). A spreadsheet has one header row
per tab, so the view takes two tabs, « Vue détaillée – EPIC » and « Vue
détaillée – User Stories ». The columns of **Colonnes masquables au rendu**
are hidden in a spreadsheet, never deleted, so that it stays readable back by
identifier; a text document (Word, Google Docs) is never read back and simply
omits them. Keep the bullets of a cell as separate lines.

## View « Par EPIC »

« Vue par EPIC » renders the EPIC table of the artefact, for costing: every
column recorded for it, its user stories as bullets with their identifier,
and the user's EPIC-level Valeur, Effort, and Priorité. A Total row sums only
numeric columns.

## View « Version client »

Only the columns of **Colonnes de la version client**, plus a « Public
cible » column that replaces the profiles of the user-story sentence by the
categories of **Publics cibles** (each row gets the categories of its
profiles, in the recorded order). Never include: an identifier (`EPIC-nnn`,
`US-nnn`), an internal source or working file, a cell or row that is only a
proposal (starting with « Proposition (sans source projet) : »), a rule
identifier (`RG-nnn`, `RG-US-nnn-nn`) or any other internal identifier. In
short: no internal ID, internal source, or unvalidated proposal. A proposal
cell is left empty; a row whose User Story or EPIC cell is only a proposal is
left out and listed in the delivery message. A `***\<A VALIDER\>***` marker
is kept as written: it shows the client what remains to validate. The EPIC
cell of a user story keeps the EPIC name without its identifier. The
« Documents de référence » keep only the documents of **Documents connus du
client** (ask at the first client version, recommending the client's own
documents only; the Functional Design is internal unless the user says it
was delivered). The totals are at the bottom.

## Totals

Totals are computed from the artefact, only for the Effort columns whose
values are all numbers, never Priorité or Valeur; no Total row when no column
qualifies. A spreadsheet carries totals by formula (`SUM`) over the rows of
the view. The EPIC-level Effort and the user-story Effort are totalled in
their own table, never added together.
