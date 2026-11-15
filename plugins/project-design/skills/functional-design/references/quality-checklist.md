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

## Living Artefact

- [ ] Existing stable identifiers are preserved across updates.
- [ ] New identifiers are unique, resolvable, and never reused for another
      meaning.
- [ ] Updates affect only justified sections and preserve unaffected content.
- [ ] Each change is classified and recorded with known affected identifiers
      and reason or source.
- [ ] No date, version, owner, approval, or decision status is invented.
- [ ] Replaced or deprecated behavior is not silently deleted from history.

## General Specifications

- [ ] Actors and roles describe functional participation and remain distinct
      from Stakeholders.
- [ ] Global Processes connect triggers, actors, stages, outcomes, features,
      and rules at appropriate depth.
- [ ] The inventory distinguishes products, modules, and features only when
      those hierarchy levels have project meaning.
- [ ] The inventory remains a coverage index and opens with a sentence linking
      `product-backlog.md`.

## Product Backlog File

- [ ] `_project-design/product-backlog.md` exists and was created from every
      row of the Canvas 5.2 and 5.3 tables, without the 5.3 introductory
      paragraphs.
- [ ] Before creation, the user chose the Effort scale (ideal days or story
      points), the Value scale (MoSCoW or T-shirt size XS to XL), and the
      Priority scale (integer with its upper bound, 5 by default, or T-shirt
      size); an update reuses the scales without asking again.
- [ ] Its columns are `ID | Scope | Application | Module | Feature | Short
      description | Profile | Source | Verified | Effort (<scale>) | Value
      (<scale>) | Priority (<scale>)`, labelled in the Canvas language, and the
      preamble restates the chosen scales with their allowed values.
- [ ] A later scale change updates the labels and preamble only; no existing
      value is converted or cleared.
- [ ] Inventory 2.2 and the backlog list the same features with the same ID,
      Application, Module, name, and Scope.
- [ ] Verified, Effort, Value, and Priority are empty for new rows and
      unchanged for existing ones; affected rows carrying user values are
      reported in the delivery message.
- [ ] Withdrawn features keep their row with Scope `Withdrawn`; no row is
      deleted and no ID is reused.
- [ ] No effort, value, priority, sprint, epic, or user story is invented.
- [ ] Global Business Rules are defined once and referenced consistently.

## Feature Specifications

- [ ] Every inventory feature has one detailed section or a justified
      deferral, and every detail maps to the inventory.
- [ ] General information preserves supported objectives, actors,
      prerequisites, postconditions, dependencies, maturity, and traceability.
- [ ] Nominal behavior is observable and independent from implementation.
- [ ] Alternative valid scenarios remain distinct from errors and exceptions.
- [ ] Errors and exceptions state supported triggers, handling, resulting
      states, and feedback without inventing recovery behavior.
- [ ] Acceptance criteria are observable, testable, traceable, and contain no
      invented threshold or test data.
- [ ] Open Questions are material, actionable, and not disguised proposals.

## Interfaces, Fields, Rules, and Messages

- [ ] Interfaces describe functional purpose, actors, actions, outcomes, and
      states without prescribing visual or technical design.
- [ ] Field definitions distinguish expected information, requirement,
      editability, visibility, source or default, validation, and behavior.
- [ ] Field-level rules reference stable Rule and Message IDs where relevant.
- [ ] Feature-specific rules do not duplicate or contradict global rules.
- [ ] Every message is defined once in the global catalog and referenced by
      affected features.
- [ ] Exact message wording is used only when supplied or approved.

## Semantics and Traceability

- [ ] Needs, Capabilities, Processes, Requirements, Business Rules, features,
      and acceptance criteria are not conflated.
- [ ] Established, Provisional, and Unresolved information remains
      distinguishable.
- [ ] Existing, Target, and Transition behavior remains distinguishable.
- [ ] Material statements trace to the Canvas, Project View, Decision, or
      supporting evidence.
- [ ] Conflicting behavior remains unresolved until authoritative resolution.
- [ ] No unsupported actor, permission, requirement, rule, behavior, value,
      owner, priority, date, or Decision is invented.

## Boundaries and Delivery

- [ ] The artefact contains no architecture, API design, database schema,
      framework, component, infrastructure, or deployment choice.
- [ ] The Functional Design contains no epic, user story, task, priority,
      estimate, sprint, or release plan.
- [ ] The skill owns no document template, layout, export, or external format.
- [ ] Founded Canvas adjustments are reported for upstream review rather than
      silently applied.
- [ ] Technical-design and backlog-preparation readiness are assessed
      separately without a completeness score.
- [ ] The artefact is saved under `_project-design/functional-design.md` and
      the backlog under `_project-design/product-backlog.md` only after
      workspace consent and without silent overwrite.
- [ ] The skill remains independently callable and Spec Kit independent.
