# Functional Design Checklist

Use this checklist with the repository-wide checklist for every
`functional-design` run.

## Inputs and Evolution

- [ ] A validated Project Canvas or equivalent baseline is identified.
- [ ] Existing functional content and every supplied change input are used.
- [ ] Stable identifiers are preserved; new identifiers are unique and are
      never reused for another meaning.
- [ ] The current body states the applicable behavior and the concise change
      history identifies affected IDs, change type, and known reason.
- [ ] No version, date, owner, approval, status, or Decision is invented.
- [ ] Unaffected sections survive an update unchanged in meaning.

## General Specifications

- [ ] Actors and functional roles remain distinct from project Stakeholders.
- [ ] Global Processes connect triggers, Actors, stages, outcomes, features,
      and applicable rules at a useful depth.
- [ ] The product-module-feature inventory uses only meaningful hierarchy
      levels and remains a coverage index rather than a backlog.
- [ ] Global Business Rules are defined once and referenced from features.

## Detailed User Stories

- [ ] Features are user stories `US-<num>`, extracted from the sources cited
      by each Canvas EPIC, one user-visible capability each, under one EPIC
      and its module; no EPIC is created by the skill.
- [ ] When manuals, menus, or mockups define the scope, every capability
      became a user story, an exclusion listed in the delivery message, or a
      question.
- [ ] Every inventory user story has one fiche `### 3.n US-nnn — <nom>` or a
      justified deferral, and every fiche occurs in the inventory.
- [ ] Each fiche has, in order: general information (with its EPIC),
      mockups, possible actions, access rules, business rules
      `RG-US-NNN-NN`, triggers, scheduled processing, use cases (nominal case
      with its valid variants, then failure cases `ERR-US-NNN-NN`),
      acceptance criteria `AC-US-NNN-NN`, and questions and Decisions; an
      empty rubric reads « À définir » or « Aucun ».
- [ ] No « Interfaces et champs », « Messages », or « Scénarios alternatifs
      valides » rubric and no `UI-` or `FLD-` identifier: the mockups hold
      field detail, without visual design, widgets, database types, APIs, or
      implementation.
- [ ] Valid variants are not mislabeled as failure cases.
- [ ] Failure cases preserve supported condition, handling, visible
      feedback, and message references.
- [ ] Acceptance criteria are observable, testable, traceable, and contain no
      invented threshold or test data.
- [ ] User-story rules do not duplicate global rules.

## Messages, Semantics, and Traceability

- [ ] Every message is defined once in the global catalog and referenced by a
      stable ID from affected triggers or failure cases.
- [ ] Exact message wording is used only when supplied or approved.
- [ ] Needs, Capabilities, Processes, Requirements, Business Rules, features,
      and acceptance criteria are not conflated.
- [ ] Established, Provisional, and Unresolved content remains distinct.
- [ ] Existing, Target, and Transition behavior remains distinct.
- [ ] Material behavior traces to the Canvas, Project View, Decision, or
      supporting evidence.
- [ ] Contradictions remain unresolved until authoritative resolution.

## Boundaries and Delivery

- [ ] No unsupported Actor, permission, requirement, behavior, value,
      priority, estimate, date, owner, or Decision is invented.
- [ ] Framing defects are returned to `project-framing` rather than silently
      changing the Canvas.
- [ ] The artefact contains no architecture, API design, database schema,
      technology, component, infrastructure, deployment choice, new EPIC,
      task, sprint, estimate, priority, or release plan.
- [ ] Documentary format and layout remain outside this skill.
- [ ] Backlog-preparation readiness is assessed without a completeness score.
- [ ] The output is `_project-design/functional-design.md`, created only after
      workspace consent and never silently overwritten.
- [ ] The skill remains independently callable and Spec Kit independent.

## Project Manager Support

- [ ] Apply the interaction criteria in the skill runtime quality checklist.
- [ ] Run the [interaction replay](../scenarios/project-manager-interaction.md)
      and distinguish executed phases from pending manual validation.
