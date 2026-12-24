# Answer Format

Every answer of a `chatbot` session uses the blocks below, in this order, with
the labels in the language of the question.

```markdown
**Réponse**

<concise answer>

**Source**

- <source 1>
- <source 2>

**Question complémentaire**

<one question>
```

English labels: `**Answer**`, `**Source**`, `**Follow-up question**`.

When the session stays open after a « non » to a request to create or change
something, one line precedes the blocks, for example:

```markdown
Cette session n'écrit rien : `functional-design` fera ce changement après la
session.

**Réponse**

US-251 figure actuellement dans le périmètre MVP du Product Backlog.
```

For a value of a user-owned column (Effort, Valeur, Priorité, or a column the
user added), the
line names the user instead of a skill, for example: « Cette session n'écrit
rien : la colonne Priorité se remplit directement dans `product-backlog.md`,
aucun skill ne l'écrit. »

## Answer

- Answer the question directly, in a few sentences or short bullets.
- State the current position first. When a validated artefact and a source,
  or two sources, diverge, add the divergence after the position, each side
  with its source.
- When the memory holds nothing on the subject, write:
  « Aucune information trouvée dans la mémoire du projet. »
  (EN: "No information found in the project memory.") Never fill the gap
  with general knowledge.
- When nothing directly answers but related facts exist, start with
  « Aucune réponse directe dans la mémoire du projet. » (EN: "No direct
  answer in the project memory."), then give the related facts with their
  sources.
- When the memory holds only part of the answer, start with that part, as
  any answer, then say in one sentence what the memory does not give. Never
  open a partial answer with the no-information sentence.
- When the user asks for a recommendation (« que recommandes-tu ? »), first
  give what the memory holds on the subject, or the no-information sentence,
  then the recommendation as a proposal of the
  [core orientation](../../../shared/core-orientation/README.md): it starts
  with « Proposition (sans source projet) : », names its basis, its
  confidence, what would confirm it, and who decides (the client authority
  or the skill that would record the choice). Never give a proposal to
  answer a factual question the memory does not answer.

## Source

One bullet per source actually used, never a source that was not read.
Cite the original source path (in `sources/`) even when its Markdown copy under
`.project-design/sources/md/` was read. A
source document reached through an artefact is cited only after reading it,
an image-only page included; otherwise cite only the artefact:

| Source type | Citation |
| --- | --- |
| Document | Full document name, then § and page in parentheses: `Cahier des clauses techniques particulières (§4.2 p.12)`; for a spreadsheet: sheet and rows or columns: `Bordereau des prix unitaires (feuille Lot 1, l. 14-20)` |
| Meeting transcript | Meeting name or purpose and date, then minute `hh:mm:ss` when the transcript is timestamped: `Réunion de lancement du 12/11/2026 (00:14:32)`; otherwise the line number of the transcript file: `Réunion de lancement du 12/11/2026 (l. 248)` |
| Meeting minutes | Minutes name and date, then § or line number: `Compte rendu COPIL du 05/11/2026 (§3)` |
| Meeting known only through an artefact | The artefact location, then the meeting it names: `project-canvas.md (§9, question 2 — échange du 02/11/2026)`; never cite a meeting record that is not in `sources/` |
| Generated artefact | File and section, and the question number when relevant: `project-canvas.md (§5.2, question 4)`, `functional-design.md (US-012)`, `product-backlog.md (US-012)` |
| Project memory | `Mémoire de projet (§ Vocabulaire)` (EN: `Project memory (§ Vocabulary)`) |
| Decision | Identifier with its status when it is not active: `Décision DEC-004`, `Décision DEC-001 (remplacée par DEC-004)` |
| Journal | Day, author, and time of the entry: `Journal du 16/12/2026 (julie-martin, 14:32)` |
| Remote link not read | Link name, followed by « non lu » (EN: "not read") |

Name a document as the reference documents table of an artefact names it;
otherwise by its title, or by its file name when it has no title. Never use
an abbreviation of a document name. Never use a
range covering a whole document, except for a count or a list that spans the
whole document, cited with the columns or fields used (for example `Liste des
activités (colonnes Code et Catégorie)`).

## Follow-up Question

Add the block only when one of these applies, and otherwise omit it entirely:

- the question is ambiguous and the answer depends on its meaning;
- the answer is partial, or no information was found;
- the sources diverge without a current position;
- the answer reveals a gap worth recording in an artefact, with the skill
  that can record it.

Ask one concrete question that would make the next answer precise, for
example « Parles-tu du circuit de validation des factures ou des commandes ? ».
