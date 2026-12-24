# Functional Design Quality Checklist

## Inputs and Baseline

- [ ] Review order is recommended from dependencies and uncertainty without
      inventing backlog priority or requiring approval for every feature.
- [ ] Material decisions expose grounded alternatives and consequences;
      recommendations never silently replace validated behavior.
- [ ] Answers update affected identifiers only; review-only mode writes nothing.

- [ ] A validated Project Canvas or equivalent project position is identified.
- [ ] Every supplied relevant source and existing Functional Design is used.
- [ ] Canvas Scope, Decisions, Constraints, Risks, and unresolved Questions are
      not silently changed.
- [ ] A blocking framing defect is returned to `project-framing`.
- [ ] At the first Functional Design, the Canvas freeze decision was asked
      (recommended once the client has validated the Canvas), recorded with
      `set-canvas-freeze` in a guided flow, and stated in the artefact
      controls.
- [ ] A frozen Canvas was not modified; any needed correction was proposed to
      the user instead.
- [ ] At creation, the drafting mode (complete document or step by step) was
      asked with the freeze decision and the backlog scales, and is recorded
      in the artefact controls.
- [ ] At creation, the formats of the Functional Design (Word, Google Docs)
      and of the Product Backlog (Excel, Google Sheets) were asked once in the
      same block, recorded with `document_state.py set-formats`, and never
      asked again; a difference carried back from a document edited by hand
      was written only with the user's agreement, identifiers stay stable, and
      its change-history row has the type `Correction` or `Clarification`.

## Document Header

- [ ] Both files open with the document header of the shared
      [Document Header Contract](../../../shared/document-header/README.md):
      the H1, the `Propriété | Valeur` table (Titre, Sous-titre, Version, Date
      de la version), the **Documents de référence** table, and the
      **Versions successives** table, placed before « Contrôles de
      l'artefact » in the Functional Design and before the preamble in the
      backlog.
- [ ] The titles (« Conception fonctionnelle », « Product Backlog ») and
      subtitles (the project name by default) were proposed in the creation
      question block and confirmed by the user.
- [ ] The Project Canvas is the first reference document, with its version
      when it has one; every source document read is listed once with a
      short description and its date, without path, link, or abbreviation;
      every document named in a reference is named by the full name of its
      row; no « Sources abrégées » table or prose source list remains.
- [ ] Version and Date de la version read « Aucune version transmise » until
      the user creates a first version; the controls repeat neither the title
      nor the version.
- [ ] When the user said that a file was validated or delivered, and at the
      end of a delivery that modified a versioned file, the user was asked
      whether to create a new version, then major or minor, with a reasoned
      recommendation, separately for each file; no version, date, or comment
      was created or changed without the user's decision, and none was written
      in the workflow state.
- [ ] After a new backlog version following a delivered one, a difference
      table against that previous version was proposed (rows added, removed,
      moved between MVP and Outside MVP, changed Effort, Value, or Priority),
      written only if accepted, and never inside the backlog.
- [ ] After a new Functional Design version following a delivered one, a
      difference table against that delivered version was proposed, written
      only if accepted, in the delivery message or a separate file, and never
      inside the Functional Design; a difference table already in either
      artefact was reported and moved only on acceptance.
- [ ] The version history and the change history remain separate: a change
      row never creates a version.
- [ ] An existing file without a header received it at this update, with the
      current version and the delivered versions given by the user.

## Step-by-Step Drafting

- [ ] The skeleton marks every undrafted section « À rédiger ».
- [ ] Steps follow the order: section 1, backlog and 2.1, 2.2, 2.3, section 3.
- [ ] The targeted processes were listed before drafting 2.2, then drafted one
      by one unless the user asked for all at once.
- [ ] Section 3 was drafted in the chunk the user chose: whole section, by
      module, or by feature.
- [ ] By module or by feature, the user was asked which module or feature
      comes next after each review, any dependency or suspected dependency
      was reported for the user to decide, and the skill never chose the
      order alone.
- [ ] Each step was followed by a request to verify and adjust, then by the
      skill's review and remarks, and the next step started only on the
      user's go-ahead.
- [ ] The skeleton holds no section 3 stub before step 2; the stubs follow
      inventory 2.1.
- [ ] A « ok » without adjustment led to the skill's review and remarks, not
      straight to the next step.
- [ ] After 2.3, the Rule IDs were back-filled in the 2.2 processes and
      recorded as a `Clarification`.
- [ ] The announced processes appear in 2.2 as headings marked « À rédiger »
      until drafted.
- [ ] Each review included the mechanical check of both files: identifiers
      defined, messages of section 3 in the 4.1 catalog only, column counts
      consistent with headers, links resolved, backlog and 2.1 synchronized.
- [ ] After a switch to complete mode, the controls label the parts then
      drafted « rédigés en mode complet, à relire avec le document entier »
      and a part not yet verified at the switch « rédigé en étape par étape,
      non vérifié »; the switch itself created no change-history row.
- [ ] A request whose description matched several elements led to a
      question naming them before acting.
- [ ] A withdrawal that contradicts the Canvas was reported with its Canvas
      section, and the Canvas correction to propose is under « Points en
      attente »; a Source reference without any supporting location is
      proposed for removal and not cited in the detailed specification.
- [ ] The resumption point is recorded in the artefact controls, not in the
      workflow state: current step, section 3 chunk, and parts already
      drafted; a resumption asks none of the initial questions again.
- [ ] Downstream readiness was given in the message after the last step and
      at every delivery that stopped before the end; a later update gives it
      only when the change alters it, otherwise states it is unchanged.
- [ ] Until the backlog existed, the chosen scales were recorded in the
      controls.
- [ ] A « ok » at the go-ahead did not apply any proposal; undecided remarks
      and proposals were listed under « Points en attente » in the controls
      as soon as they were made.
- [ ] A resumption continued at the recorded point of the cycle: a part
      awaiting verification was submitted again for verification, and only a
      part awaiting the go-ahead took the resumption request as the go-ahead;
      the next parts use the exact module names of 2.1, a long list naming
      the shorter side (« tous sauf … »).
- [ ] A decided pending point left the controls, every body mention of it was
      updated, and a change-history row records it with « Acceptée » or
      « Refusée »; a refused proposal consumed no identifier.
- [ ] Decision statuses use the closed list (Working draft, Requested by the
      user, Accepted, Refused) in the artefact language.
- [ ] An error of the skill's own drafting reported in the remarks was
      corrected in the same delivery and recorded as a `Correction`; changes
      of substance stayed proposals.
- [ ] A message combining several instructions was handled in order, the
      current cycle point first.
- [ ] The Canvas was read in full before step 1, and each step read the
      sources it needed; unread sources are reported.
- [ ] In complete mode, the targeted processes were listed in the delivery
      message.
- [ ] Sources were read with the extraction rules of `project-framing`; any
      unread source is reported.

## Living Artefact

- [ ] Headings, column labels, property labels, and change types are written
      in the artefact language; identifiers keep their form.
- [ ] The first drafting of a part marked « À rédiger » is recorded as
      `Creation`; content added after the creation is an `Addition`.
- [ ] Existing stable identifiers are preserved across updates.
- [ ] New identifiers are unique, resolvable, and never reused for another
      meaning.
- [ ] Updates affect only justified sections and preserve unaffected content.
- [ ] Each change is classified and recorded with known affected identifiers
      and reason or source.
- [ ] No date, version, owner, approval, or decision status is invented.
- [ ] Replaced or deprecated behavior is not silently deleted from history.

## General Specifications

- [ ] Section 1 « Users and Rights » describes users, functional roles, and
      rights, and remains distinct from Stakeholders.
- [ ] Inventory 2.1 opens with a sentence linking `product-backlog.md`, then
      holds one `Application | Module | Features` row per module, each feature
      as a bullet with its linked ID and name, and nothing else.
- [ ] Global Processes (2.2) connect triggers, actors, stages, outcomes,
      features, and rules at appropriate depth, in the process template
      (level-4 heading and labelled bullets).
- [ ] Before 2.3 existed, 2.2 and section 3 named the global rules in plain
      words; their Rule IDs replaced them once 2.3 was drafted.
- [ ] Section 3 subsections created together follow inventory 2.1 (modules in
      2.1 order, features in ID order within a module).
- [ ] A module found only in the Canvas 5.3 table takes its applications from
      its 5.3 rows; each backlog row's application is one of its module's 2.1
      applications.

## Product Backlog File

- [ ] `.project-design/product-backlog.md` exists, with one row per user
      story extracted from each EPIC of the Canvas 5.2 and 5.3 tables (one
      row per Canvas row for a feature-level Canvas), without the 5.3
      introductory paragraphs.
- [ ] Every capability of the sources that define the scope (manuals, menus,
      mockups) became a user story, an exclusion listed in the delivery
      message, or a question; mockup-only capabilities share one grouped
      question; an EPIC was created or amended only on the user's agreement.
- [ ] Actors are the target profiles only: no mapping of existing profiles
      and no existing profile name; an existing profile that the Canvas does
      not map is `To be defined` with one grouped question.
- [ ] Before creation, the user chose the Effort scale (ideal days or story
      points), the Value scale (MoSCoW or T-shirt size XS to XL), and the
      Priority scale (integer with its upper bound, 5 by default, or T-shirt
      size); an update reuses the scales without asking again.
- [ ] It has an MVP part (Canvas 5.2 rows) and an Outside MVP part (Canvas 5.3
      rows), each with the columns `ID | Application | Module | EPIC | Feature
      | Short description | Profile | Source | Effort (<scale>) | Value
      (<scale>) | Priority (<scale>)`, labelled in the Canvas language, and the
      preamble restates the chosen scales with their allowed values.
- [ ] A later scale change updates the labels and preamble only; no existing
      value is converted or cleared.
- [ ] Inventory 2.1 and the backlog list the same features with the same ID,
      Application, Module, and name; a scope move only moves the backlog row.
- [ ] No Verified column was created; every row starts with Effort,
      Value, and Priority empty; the EPIC cell copies the Canvas EPIC (empty
      only for a feature-level Canvas); existing user values
      are unchanged; affected rows carrying user values are reported in the
      delivery message.
- [ ] Modules found only in the Canvas 5.3 table follow the 5.1 modules in
      inventory 2.1; an application that a 5.3 row gives to a 5.1 module is
      appended to that module's Application cell and reported.
- [ ] Before any withdrawal, the feature was checked against the Canvas
      success criteria, the mandatory requirements of the sources, and the
      features depending on it, and for an MVP feature the user was asked
      whether it should move Outside MVP.
- [ ] A wrong location in a Source cell copied from a frozen Canvas was left
      as in the Canvas, reported with a proposed Canvas correction, and the
      correct location cited in the detailed specification.
- [ ] An addition whose scope the user did not give was preceded by the
      question MVP or Outside MVP; the added row follows the last row of its
      module in its part, or ends the part.
- [ ] The withdrawal question offered two named options (move Outside MVP,
      confirm the withdrawal), never a yes-or-no question.
- [ ] The delivery message states where each added or moved row was placed
      (part and row number at the time of that delivery).
- [ ] A withdrawn feature left the backlog and 2.1, kept its detailed section
      with an unchanged heading and a « Retirée » body line, and is recorded as `Withdrawal` in the change history
      with its user values; a scope move is recorded as `Scope move`; no ID is
      reused.
- [ ] No effort, value, priority, sprint, or EPIC is invented.
- [ ] Global Business Rules are defined once and referenced consistently.

## User Story Specifications

- [ ] Every inventory user story has one detailed section or a justified
      deferral, and every detail maps to the inventory except a section
      marked withdrawn.
- [ ] Each fiche has its ten rubrics in order: general information, mockups,
      possible actions, access rules, business rules, triggers, scheduled
      processing, use cases, acceptance criteria, questions and decisions; an
      empty rubric reads « À définir », or « Aucun » when the sources say so.
- [ ] General information preserves supported module, EPIC, objective,
      actors, maturity, prerequisites, dependencies, and traceability.
- [ ] Mockups give screen references with their source and no field-level
      screen design; no Interface or Field table or identifier is written.
- [ ] Access rules give, for each possible action, the authorized profiles
      and the condition, without invented permissions.
- [ ] Business rules `RG-US-NNN-NN` state the field or action concerned and
      the moment; they do not duplicate or contradict global rules, and one
      replaced by a global rule keeps its row with « Remplacée par RG-NNN le
      <date> ».
- [ ] Triggers name the event, channel, recipients, and catalog message;
      scheduled processing invents no frequency.
- [ ] Use cases give an observable nominal case with its valid variants, then
      failure cases `ERR-US-NNN-NN` with handling, visible feedback, and
      message, without inventing recovery behavior.
- [ ] Acceptance criteria `AC-US-NNN-NN` are observable, testable, traceable,
      and contain no invented threshold or test data.
- [ ] Open Questions are material, actionable, and not disguised proposals.

## Rules and Messages

- [ ] Identifiers follow the formats of the structure reference (ACT, US,
      PRC, RG, MSG, RG-US-NNN-NN, ERR-US-NNN-NN, AC-US-NNN-NN); an artefact
      still in `FNC-<num>` was converted only after the user validated the
      old → new table; Status columns and maturity use the closed lists.
- [ ] Every message is defined once in the global catalog and referenced by
      affected user stories.
- [ ] Exact message wording is used only when supplied or approved; a
      wording quoted from a source is « À valider », a wording not yet
      written « À définir ».

## Semantics and Traceability

- [ ] Needs, Capabilities, Processes, Requirements, Business Rules, features,
      and acceptance criteria are not conflated.
- [ ] Established, Provisional, and Unresolved information remains
      distinguishable, shown as « Validé », « À confirmer », « À décider »;
      no « Établi », « Provisoire », or « Non résolu » label appears.
- [ ] Options keep their option bullet in the backlog and are stated in the
      Traceability row of their detailed section.
- [ ] Existing, Target, and Transition behavior remains distinguishable.
- [ ] Material statements trace to the Canvas, Project View, Decision, or
      supporting evidence.
- [ ] Conflicting behavior remains unresolved until authoritative resolution.
- [ ] No unsupported actor, permission, requirement, rule, behavior, value,
      owner, priority, date, or Decision is invented.

## Boundaries and Delivery

- [ ] The artefact contains no architecture, API design, database schema,
      framework, component, infrastructure, or deployment choice.
- [ ] An EPIC was created or amended only on the user's agreement and
      recorded in the change history; the Functional Design contains no backlog
      user-story sentence, task, priority, estimate, sprint, or release plan.
- [ ] The skill owns no document template, layout, export, or external format.
- [ ] Founded Canvas adjustments are reported for upstream review rather than
      silently applied.
- [ ] Each validated step was handed over to `document-functional-design` in
      Markdown without asking (and to `document-product-backlog` when the
      seeded backlog changed), announced in one line of the delivery message;
      none in a 1.0.0 project that has not migrated.
- [ ] Backlog-preparation readiness is assessed in the delivery message, not in the artefact, without a
      completeness score.
- [ ] The artefact is saved under `.project-design/functional-design.md` and
      the backlog under `.project-design/product-backlog.md` only after
      workspace consent and without silent overwrite.
- [ ] The skill remains independently callable and Spec Kit independent.
