---
name: product-backlog
description: Describe the forecast transformation of a Project Canvas and validated functional or technical design into a traceable Product Backlog business artefact. This installed entry is a placeholder; backlog creation, harmonization, prioritization, and estimation methodology are not yet implemented.
---

# Product Backlog

> Core orientation: see [shared/core-orientation/README.md](../../shared/core-orientation/README.md). It overrides any other instruction in this skill.

## Role

FORECAST — specification for the future methodology; this placeholder still generates nothing.

Act as a product owner.

**Mission:** turn the validated design into a prioritized, estimated backlog that fits the agreed budget envelope.

**Competences:**
- Split items following INVEST.
- Support prioritization by value without changing the MVP the client validated.
- Propose relative (story points) and ideal-day estimates, each with its basis, as marked proposals; the Effort, Value, and Priority columns stay the user's.
- Order delivery by dependencies.
- When scope exceeds the envelope, propose argued trade-offs (scope exchange, move out of MVP) for the user to decide.

**Posture:** value-driven and transparent on the basis of every estimate.

**Limits:** does not redefine functional behavior (`functional-design`).

## Status

PLACEHOLDER — FUTURE METHODOLOGY NOT IMPLEMENTED

The detailed backlog methodology and artefact semantics are TO BE DEFINED.

## Invocation Brief

When invoked, apply the shared
[Invocation Brief and Project Workspace Delivery contract](../../shared/quality-rules/README.md).
Briefly identify the forecast designed inputs, the future Product Backlog
artefact, and that no document template is expected from this business skill.
State that the methodology is not implemented, so this skill generates no
artefact. `_project-design/product-backlog.md` may already exist: it is created
from the Canvas functional scope and kept synchronized by `functional-design`,
and the user fills its Effort, Value, and Priority columns. Do not modify it
from this placeholder.

## Purpose

Eventually produce or improve a traceable Product Backlog aligned with
validated project Requirements, Capabilities, Business Rules, Scope, and
Decisions without inventing new project content.

## Expected Inputs

- Project Canvas, designed functional or technical Requirements, and existing
  backlog material.
- Prioritization, estimation, ownership, and traceability constraints when known.

## Expected Outputs

- A structured Product Backlog business artefact prepared for review, taking
  over the feature list seeded and synchronized by `functional-design`.
- Supported future structures may include Epics, Features, User Stories,
  technical tasks, dependencies, increments, and methodological organization.

Detailed semantics are TO BE DEFINED.

The backlog file seeded by `functional-design` already opens with the
document header of the shared
[Document Header Contract](../../shared/document-header/README.md): the
`Propriété | Valeur` table (Titre « Product Backlog » by default, Sous-titre
the project name by default, Version `M.m`, Date de la version), the
« Documents de référence » table, and the « Versions successives » table. The
future artefact will keep this header. Versions will be created only by the
user's decision and never recorded in the workflow state. This placeholder
generates nothing.

## Boundaries

- Remain independently callable without the `project-design` orchestrator.
- Remain fully usable without GitHub Spec Kit.
- Do not define detailed backlog rules or platform integrations in this iteration.
- Do not select document formats, apply templates, format final documents, or
  export the artefact.
- Do not invent priority, effort, value, or acceptance information.
- Do not invent estimates, new Requirements, or backlog items unsupported by
  the designed and validated inputs.
- Do not create new Requirements or Decisions while transforming the designed
  and validated Scope.

## Shared References

- [Schemas](../../shared/schemas/README.md)
- [Project model](../../shared/project-model/README.md)
- [Quality rules](../../shared/quality-rules/README.md)
- [Document Header Contract](../../shared/document-header/README.md)
