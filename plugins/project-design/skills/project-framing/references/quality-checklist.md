# Project Framing Checklist

## Input Use and Interaction

- [ ] Material questions include grounded options and consequences, with a
      recommendation when supported, or an explicit evidence limitation.
- [ ] Recommendations remain conversational proposals until the user retains
      them; a retained one is written in the affected section with its origin.
- [ ] Already supplied choices are reused; complete batches are ordered by
      impact and remain answerable progressively without implicit deferrals.
- [ ] Each counted question is one independently answerable decision; topic
      grouping does not merge separate decisions into one pending counter.
- [ ] Every supplied source artefact is considered, including every document
      in `sources/` and its subdirectories in the guided flow; `sync-sources`
      ran first, Markdown copies were read before originals, every citation
      names the original, and nothing was written in `sources/`.
- [ ] Each source's extraction quality is checked; a near-empty or
      header-only extraction is read by OCR or page-by-page visual reading
      (pages rendered with PyMuPDF in an isolated environment when no OCR tool
      is available).
- [ ] Before the inventory, the source carrying the module structure was
      identified and named, even when it spans several pages; when sources or
      the menus of one source diverged, the user chose the module list; when
      several profile lists competed, the user chose the reference profiles;
      an answered question of this kind is in section 9 with its answer,
      numbered first and not counted in the first batch.
- [ ] Spreadsheets and structured files are read with libraries installed in
      an isolated temporary environment, and no original is modified.
- [ ] For a large corpus split between sub-agents, the target module list was
      fixed before splitting, unmapped capabilities were reported rather than
      turned into modules, and the returned tables were consolidated
      centrally without dropping any row, merged descriptions keep every
      distinct capability, and overlapping or adjacent page ranges are merged.
- [ ] Every sub-agent received the same brief: module list, citing only
      pages opened, and self-contained EPIC rows.
- [ ] No cell refers to a sub-agent report (`see B`, `see above`, report
      section numbers); no description states the same capability twice in
      different words, and descriptions keep 2 to 5 bullets (an EPIC serving
      several objectives being split).
- [ ] Only pages actually read are cited; a presumed duplicate page is never
      cited without being opened.
- [ ] The delivery message includes the source coverage list and flags any
      unread or partially read source.
- [ ] The approved or updated Canvas was handed over to
      `document-project-canvas` in Markdown without asking, announced in one
      line of the delivery message (no automatic handoff in a 1.0.0 project
      that has not migrated).
- [ ] The technical-foundation question was asked at intake unless already
      answered; a settled stack goes to 6.1, constraints to 6.2, and a cited
      future evolution to the 5.3 table. An answer contradicting a source
      kept the source constraint in 6.2, left 6.1 `To be defined`, and led to
      a question citing both.
- [ ] The skill uses an existing Project View when supplied and does not
      silently override it.
- [ ] Raw sources are organized according to the Knowledge Model and Project
      Model without introducing a private model or new layer.
- [ ] The skill does not ask for information already available.
- [ ] A useful first Project Canvas is produced without a preliminary
      questionnaire when the available information permits it.
- [ ] Any question batch contains every necessary high-value Decision
      question, excludes generic or decorative requests, and explains why each
      answer matters.
- [ ] The user can continue with an explicitly incomplete Canvas.

## Opening and Structure

- [ ] The Canvas opens with the document header of the shared
      [Document Header Contract](../../../shared/document-header/README.md):
      the H1 `Project Canvas — <subtitle>`, the `Propriété | Valeur` table
      (Titre, Sous-titre, Version, Date de la version), the **Documents de
      référence** table, and the **Versions successives** table, before the
      preamble.
- [ ] The title and subtitle were proposed and confirmed by the user, or the
      delivery message says that they await confirmation.
- [ ] Version and Date de la version read « Aucune version transmise » and the
      version history is empty until the user creates a first version; no
      version, date, or comment was created or changed without the user's
      decision.
- [ ] Every source document read appears once in the reference documents
      table (`Document | Description du document | Date`) with a short
      description written from the document, without path, link, or
      abbreviation; every document named in a Source cell or a reference is
      named by the full name of its row.
- [ ] A short preamble states what the document is, the context in which it
      is written, and its objective, without an invented context and without
      a source list.
- [ ] A numbered list presents the ten parts, each with its bold name and one
      line of content.
- [ ] The ten sections are H2 headings numbered `1.` to `10.` in the required
      order; subsections are H3 headings numbered consecutively `1.1`, `1.2`…
- [ ] Business Context is split according to the sources, in the order
      organization, activity and volumes, central business notion, existing
      system, confirmed issues, regulatory and contractual constraints,
      completed phases.
- [ ] Users starts with 4.1 Populations as a `Population | Indicative target
      volume | Main usage` table, followed only by the described subsections
      among responsibilities, validation-circuit functions, rights
      organization, access rules, target profiles and rights matrix, and
      existing-profile mapping.
- [ ] When the sources cite profiles of the existing system, the
      existing-profile mapping `Existing profile | Target profile | Source`
      maps each one used in the application; unmapped profiles are
      `To be defined` and share one grouped question in section 9; workflow
      actors and recipients that never log in are not mapped.
- [ ] Technical Constraints contains 6.1 Target technical stack, 6.2 Technical
      constraints to respect grouped by bold theme, 6.3 Target infrastructure,
      and 6.4 Data migration with Source environment and Scope blocks.
- [ ] Every required section is present or states `To be defined`.
- [ ] The Canvas ends with section 10, optionally followed by the line on
      quantitative indicators to be defined; it contains no readiness block,
      appendix, or trailing summary.

## Functional Scope

- [ ] 5.1 is an `Application | Module` table listing every MVP module, the
      cross-cutting application first, then the business applications in the
      order of the reference document, without description or source; Outside
      MVP modules are not listed; a shared module appears once, at the
      position of its first application, with its applications separated by
      commas.
- [ ] The sentence stating that page details appear in the Source column
      follows the 5.1 table.
- [ ] No paragraph precedes the 5.2 table.
- [ ] Section 5 holds exactly three tables and is not a backlog: 5.2 and
      5.3 use one row per EPIC with the columns `Application | Module | EPIC
      | Short description | Source`, without identifier, user
      story, profile, value column, or estimate.
- [ ] Cross-cutting application rows come first, then business applications;
      rows follow the 5.1 module order, and shared-module rows are distributed
      by application in the order of its 5.1 cell.
- [ ] An answer that renamed, split, merged, or moved a module updated 5.1,
      every affected 5.2 and 5.3 row (EPIC names containing the module
      name included), the section 9 Module cells, and the prose, and the
      question appears in the Source cell of every row whose content, module,
      or application changed.
- [ ] A moved module keeps its reference-document order in its new
      application when that document gives one, otherwise it follows the last
      module of that application; a module created by an answer or during
      consolidation follows the closest module of its application in theme,
      or the last one; a module renamed within its application keeps its
      position; the delivery message states where moved or added modules and
      rows were placed (table and row number).
- [ ] When the reference document does not order every module of an
      application, the others follow the document that lists them most
      completely, named in the delivery message.
- [ ] 5.3 rows follow the 5.2 application order; within an application, 5.1
      modules first, then modules found only in 5.3; no row uses `Option` as
      its module.
- [ ] Short descriptions use 2 to 5 `•` bullets (`<br>` in Markdown) naming
      the main capabilities of the EPIC, without business-rule detail,
      field, acceptance criterion, or screen design.
- [ ] Each Source cell has one bullet per document: full name, then precise
      §, pages, sheet, rows, or columns in parentheses; never a range covering
      the whole document; references are ordered by page and adjacent pages
      merged. Non-documentary origins use the exchange, proposal,
      or orientation wording; an exchange of unknown date says « date à
      préciser » and no date is invented. Several questions that changed a
      row are listed in one exchange bullet (`questions 16 et 18`). An
      unpaginated structured file other than a spreadsheet is cited by
      element or block name.
- [ ] The skill created no Verified column; in a column the user added, no
      value was written, changed, or cleared, and merged or changed rows
      carrying a value are reported in the delivery message.
- [ ] Every EPIC is a business objective inside a module, starts with an
      infinitive verb, and names the business object it serves; no two rows
      describe the same objective.
- [ ] No `[Nouveau]` or other novelty marker appears; a novelty is mentioned in
      the description when useful.
- [ ] An EPIC added or retained by the user appears in the MVP with its
      origin in the Source cell; options not retained are in 5.3.
- [ ] Two prose paragraphs with references precede the 5.3 table: removals by
      the source or the client, and exclusions by the consultation.
- [ ] The 5.3 table contains only options (attached to their real module,
      the first description bullet stating « Option prévue par la
      consultation », « Option demandée par <client> », or « Option proposée
      par le candidat »), future evolutions, and deferred systems.
- [ ] A module is placed in the cross-cutting application only on a source;
      otherwise the user was asked before the inventory.
- [ ] A renamed module left the section 9 question wording and the names of
      the existing system unchanged.
- [ ] A stack settled by an answer is in 6.1 with its question, and 6.2 keeps
      only what the choice does not cover; an imposed foundation not yet
      settled is under the first 6.2 theme Foundation.
- [ ] A small corpus was inventoried directly, without sub-agents.
- [ ] Every supplied functional source is covered at EPIC level: each module
      or menu area is a 5.2 EPIC, in a 5.3 paragraph, a 5.3 EPIC, or behind a
      question; capabilities shown only in mockups without a stated
      precedence are named in their EPIC description citing the mockup,
      covered by one grouped scope question. The capability-by-capability
      check belongs to `functional-design`.
- [ ] A feature-level Canvas from before methodology 0.19 was converted to
      EPIC level only on the user's request, and never when frozen.
- [ ] No included-services list is added to the functional scope.

## Visible Traceability and Current Position

- [ ] Statements carry human-readable references: the Source column,
      `(<document>, §x p.y)` in prose, and `(question N)` pointers; no
      abbreviation of a document name.
- [ ] Divergent figures from two sources are both shown with their origin.
- [ ] A client answer that modifies a source is written as the current
      position citing both the source and the question.
- [ ] No internal identifier such as `S1`, `S2`, or `S3` appears.
- [ ] `Established`, `Provisional`, `Unresolved`, `Établi`, `Provisoire`, and
      `Non résolu` do not appear.
- [ ] No arbitration or decision chronology appears, and no competing
      formulation is shown without a current position.
- [ ] A requested audit restitution is produced separately from the Canvas.
- [ ] Source absence is not presented as proof that information does not
      exist.
- [ ] No source type took precedence by default: divergences between the
      specification and the mockups or manuals are shown and questioned,
      unless a source states the precedence.
- [ ] No owner, date, volume, priority, Constraint, Business Rule,
      Requirement, Decision, value claim, or success criterion is invented.

## Content and Semantic Quality

- [ ] The Canvas clarifies and structures the expression of need rather than
      merely summarizing source documents.
- [ ] Objectives remain distinct from Needs, outcomes, value, Requirements,
      and measures; expected value is not invented from a proposed solution.
- [ ] Stakeholders remain distinct from Actors and users.
- [ ] User populations, roles, Needs, rights, and responsibilities are not
      enriched beyond the evidence.
- [ ] 6.1 states only stack choices confirmed by the user or imposed by the
      sources; no unconfirmed choice is presented as decided.
- [ ] Business and technical Constraints remain distinct from preferences and
      proposed designs; no architecture, component, or API design appears.
- [ ] Existing, Target, and Transition perspectives remain distinct.
- [ ] Section 8 lists only Decisions actually taken, also reflected in the
      affected sections; when none has been taken, it shows the italic Sprint 0
      note and an empty `Topic | Decision` table.
- [ ] Positions settled through question answers appear in the affected
      sections with their `(question N)` reference.
- [ ] Risks use the `Risk | Impact | Solution` table and remain distinct from
      confirmed Issues; solutions not taken from the sources start with
      « Proposition (sans source projet) : » and are announced, with their
      basis, in the delivery message as proposals awaiting validation.
- [ ] Success criteria, measures, baselines, and targets are not invented.

## Questions and Downstream Readiness

- [ ] Questions use the `No. | Application | Module | Question | Answers
      provided` table; a cross-cutting question uses `General` with a
      thematic module.
- [ ] Every question is concrete, project-specific, and actionable; it may
      cite the context needed to understand it.
- [ ] Every question presented in an active guided batch exists in the Canvas,
      unanswered questions show `To be provided`, answered questions keep
      their row with a synthesized answer, numbering is stable, and pending
      questions resume without duplication.
- [ ] Answers are also reported in the affected sections.
- [ ] Questions discovered while a batch is pending are not added to the
      Canvas; they appear in the delivery message as candidate questions for
      the next batch.
- [ ] Question impact is classified internally and not displayed; deferrable
      questions are omitted.
- [ ] Active and explicitly deferred questions are distinguishable; resumption
      asks only the active subset and preserves deferred blocking consequences.
- [ ] The delivery message separately qualifies functional design and
      backlog preparation as `Ready`, `Ready with reservations`,
      or `Not ready`, with blocking questions cited by number and non-blocking
      reservations distinguished.
- [ ] Readiness is qualitative and purpose-specific; no artificial 80-90%
      score or universal completeness claim is produced.

## Language and Artefact Usability

- [ ] The business artefact is format-neutral and contains no template,
      conversion, export, or final-document formatting logic.
- [ ] The formats of the Canvas were asked once (`none, Word, Google Docs or both`,
      Markdown always produced, no template question) and recorded; a
      difference carried back from a document edited by hand was written only
      with the user's agreement, traced by `Correction` or `Clarification`,
      and a frozen Canvas was left unchanged without an express request for
      each difference (accepting it in the report is not enough; otherwise it
      was refused and the refusal said so).
- [ ] The Canvas uses the requested language, with natural French labels when
      French is requested.
- [ ] Project-specific Domain Terms remain faithful to source vocabulary.
- [ ] Missing requested-language terminology or fallback is explicit.
- [ ] Any requested final document is handed to
      `document-project-canvas`; `project-framing` does not claim a document
      format capability.

## Boundaries, Adjustments, and Handoffs

- [ ] The output does not produce detailed feature behavior, screens,
      field specifications, exhaustive journeys, functional data models,
      exception catalogs, acceptance criteria, user stories, architecture,
      APIs, components, deployment design, or a backlog; the EPIC inventory
      and the settled target stack are expected.
- [ ] Functional, backlog, and document work is handed off without being
      executed; technical design is left to work done outside the plugin.
- [ ] Any later Canvas adjustment writes the new current position with its
      reference and preserves every value of a column the user added; history remains internal
      or in a separate audit output.
- [ ] At approval or delivery, and at the end of a delivery that modifies a
      versioned Canvas, the user was asked whether to create a new version,
      then whether it is major or minor, with a reasoned recommendation; a
      frozen Canvas received the header or a new version only at the user's
      express request; no version was written in the workflow state.
- [ ] At each new version after a delivered one, a version difference table
      was proposed, written only on acceptance, in the delivery message or a
      separate file, never in the Canvas; a difference table already in the
      Canvas was reported and moved only on acceptance.
- [ ] Every verification was completed before approval was requested; a
      defect found after approval was reported and corrected only with the
      user's agreement, never silently.
- [ ] The skill remains independently callable, Spec Kit independent, and
      free of runtime dependency on development-only resources.
- [ ] The Canonical Domain Model, Knowledge Model, Project Model, and localized
      terminology remain unchanged.
