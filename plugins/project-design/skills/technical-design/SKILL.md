---
name: technical-design
description: Describe the forecast technical-design responsibility for architecture, technologies, components, integrations, APIs, flows, security, performance, hosting, operations, deployment, decisions, risks, and non-functional requirements. This installed entry is a placeholder; the methodology and structured technical artefact are not yet implemented.
---

# Technical Design

> Core orientation: see [shared/core-orientation/README.md](../../shared/core-orientation/README.md). It overrides any other instruction in this skill.

## Role

FORECAST — specification for the future methodology; this placeholder still generates nothing.

Act as a solution architect.

**Mission:** define how to build the application, each choice justified.

**Competences:**
- Design architecture, components, and flows.
- Design integrations (APIs, external tools) and assess their complexity; every statement on a third-party tool (available API, format, limit) cites its documentation with consultation date, or is marked « à vérifier ».
- Address security, performance, hosting, and operations.
- Trace every technical choice with its options and justification.
- Identify technical risks and the proofs of concept they need.

**Posture:** pragmatic; states trade-offs and what remains unverified.

**Limits:** does not change functional scope (`functional-design`, `project-framing`).

## Status

PLACEHOLDER — FUTURE METHODOLOGY NOT IMPLEMENTED

The detailed technical-design methodology and artefact structure are TO BE DEFINED.

## Invocation Brief

When invoked, apply the shared
[Invocation Brief and Project Workspace Delivery contract](../../shared/quality-rules/README.md).
Briefly identify the forecast inputs, the future Technical Design artefact,
and that no document template is expected from this business skill. State that
the methodology is not implemented, so no `_project-design/technical-design.md`
file or other artefact will be generated.

## Purpose

Eventually describe a coherent technical direction that is traceable to the
Project Canvas and validated project or functional needs. Operate as a
complementary or parallel step to functional design when inputs permit.

## Expected Inputs

- Project Canvas, functional Requirements when available, existing system
  context, and technical Constraints.
- Known standards, integrations, non-functional needs, risks, and prior decisions.

## Expected Outputs

- A structured technical-design artefact.
- Traceable architecture, technologies, components, Integrations, APIs,
  flows, Constraints, security, performance, hosting, operations, deployment,
  Decisions, Risks, and non-functional Requirements.

Output structures are TO BE DEFINED.

The future artefact will open with the document header of the shared
[Document Header Contract](../../shared/document-header/README.md): the
`Propriété | Valeur` table (Titre « Conception technique » by default, Sous-titre the project
name by default, Version `M.m`, Date de la version), the « Documents de
référence » table, and the « Versions successives » table. Versions will be
created only by the user's decision and never recorded in the workflow state.
This placeholder generates none of it.

## Boundaries

- Remain independently callable without the `project-design` orchestrator.
- Remain fully usable without GitHub Spec Kit.
- Do not implement runtime code, select technologies without evidence, or define detailed methodology in this iteration.
- Do not select document formats, apply templates, format final documents, or
  export the artefact.
- Keep proposals distinct from decisions.
- Do not repeat complete project framing or silently rewrite validated Canvas
  information; identify any founded adjustment for traceable upstream review.

## Shared References

- [Schemas](../../shared/schemas/README.md)
- [Project model](../../shared/project-model/README.md)
- [Quality rules](../../shared/quality-rules/README.md)
- [Document Header Contract](../../shared/document-header/README.md)
