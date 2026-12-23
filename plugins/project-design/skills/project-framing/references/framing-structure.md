# Project Canvas Artefact Structure Reference

Use this reference to organize the required Project Canvas business content.
The content contract remains defined by
[the Project Canvas reference](project-canvas.md).

## Structure Principles

- Open with the document header (H1, header table, reference documents,
  version history), then the preamble and the ten-part list.
- Represent all ten required sections as numbered H2 headings `1.` to `10.`,
  in the required order, with numbered H3 subsections `1.1`, `1.2`…
- Write `To be defined` when a section or required subsection has no usable
  content.
- Keep Existing, Target, and Transition visibly distinct for modernization or
  replacement.
- Keep MVP, explicit removals and exclusions, options, evolutions, and
  deferred systems distinct.
- Identify proposals and orientations through the Source column rather than
  presenting them as source requirements.
- Show human-readable source references; keep internal identifiers,
  normalization labels, and arbitration history outside the Canvas.
- Use the mandatory tables; keep the other content in short paragraphs,
  bullets, and bold group labels.
- Avoid repeating the same fact across sections; use a `(question N)` or
  section pointer instead.

## Document Opening

Start with:

1. the document header of the
   [Document Header Contract](../../../shared/document-header/README.md): the
   H1 `Project Canvas — <subtitle>` (the subtitle is the project name by
   default), the `Propriété | Valeur` table (Titre, Sous-titre, Version, Date
   de la version), the **Documents de référence** table, and the **Versions
   successives** table;
2. a short preamble: the document is the identity card of the Project, the
   context in which it is written, and its objective, without a source list;
3. "The document has ten parts:" followed by a numbered list of the ten
   parts, each with its bold name and a one-line description.

Do not publish a maturity, completeness, or reliability percentage. The
preamble must not introduce project information absent from the ten sections.

## Section Organization

| Section | Organization |
| --- | --- |
| 1. Business Context | H3 subsections according to the sources: organization; activity and volumes; central business notion; existing system; confirmed issues; regulatory and contractual constraints; completed phases |
| 2. Objectives and Expected Value | Bullets |
| 3. Project Stakeholders | Bold group labels followed by bullets |
| 4. Users | 4.1 Populations table, then, when described: responsibilities; validation-circuit functions; rights organization; access rules; target profiles and rights matrix; existing-profile mapping |
| 5. Functional Scope | Exactly three tables, one row per EPIC in 5.2 and 5.3, not a backlog: 5.1 Module list; 5.2 MVP; 5.3 Outside MVP with its two introductory paragraphs |
| 6. Technical Constraints | 6.1 Target technical stack; 6.2 Technical constraints to respect, by bold theme; 6.3 Target infrastructure; 6.4 Data migration with Source environment and Scope blocks |
| 7. Risks | `Risk \| Impact \| Solution` table |
| 8. Decisions | `Topic \| Decision` table of Decisions actually taken; the italic Sprint 0 note and an empty table when none has been taken |
| 9. Questions | `No. \| Application \| Module \| Question \| Answers provided` table with stable numbering |
| 10. Success Criteria | Bullets, optionally followed by the line on quantitative indicators to be defined; end of the document |

Keep Stakeholders and Users as separate sections. Keep Risks separate from
confirmed Issues, which belong in Business Context.

## Registers and Tables

The columns of every mandatory table are defined in the
[Project Canvas reference](project-canvas.md#tabular-sections-mandatory-format).
The Source column is mandatory in 5.2 and 5.3; there is no Verified column,
and a column the user added is never written. Never create columns for
normalization status, evidence identifiers, authority history,
contradictions, or arbitration history.

## Question Classification

Use these meanings internally to decide whether a question belongs in the
Canvas; do not display the classification label:

- **Blocking further progress:** a reliable shared frame or any responsible
  next design work cannot continue without the answer.
- **Required before functional design:** Actors, Needs, Processes, Scope,
  Business Rules, functional data, or detailed behavior cannot be designed
  responsibly without the answer.
- **Required to state the technical constraints:** the target stack, the
  technical constraints, the target infrastructure, or the data migration of
  section 6 cannot be stated without the answer. Technical design itself is
  done outside the plugin.
- **Required before backlog preparation:** validated Scope, ordering inputs,
  or traceability is insufficient for backlog transformation.
- **Deferrable:** omit it from the Canvas because it does not currently
  change a framing or downstream decision.

A question may affect more than one stage. It may cite the context needed to
understand it, such as a page, a mockup, or a gap between two documents.

## Readiness Statement

Never add a readiness block or an eleventh section to the Canvas. Give the
two stage-specific conclusions for functional design and backlog preparation
in the delivery message, with blocking and non-blocking
questions distinguished and referenced by their stable question number.

## Status and Language

Use internal English canonical references for reasoning. Present natural
labels in the requested output language.

Use `Established`, `Provisional`, and `Unresolved` internally when normalizing
information. Never display these labels, or their French equivalents `Établi`,
`Provisoire`, and `Non résolu`, in the Canvas. Express the current meaning in
natural business language with its source references.

Never translate a project-specific Domain Term without source or approved
glossary authority.
