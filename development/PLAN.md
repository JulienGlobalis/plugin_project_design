# Project Design Plan

> **Status (version 1.0.0, 2026-12-23):** all nine installed skills are
> implemented. The `technical-design` and `document-technical-design`
> placeholders were removed: technical design stays outside the plugin, and
> the Project Canvas only frames its constraints in section 6. The sections
> below keep the planning history; where they mention technical-design skills
> or placeholders, they describe the plan before 1.0.0.

## Vision

Provide a reusable, evidence-aware methodology for designing application and
software projects across AI coding agents, orchestration frameworks,
documentation systems, and project-management platforms.

The consolidated current architecture is documented in the
[Plugin Architecture Overview v1.0](documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md).

## Architectural Principles

- Keep methodology independent from platforms and output formats.
- Keep one clear responsibility per specialized skill.
- Separate design knowledge from document restitution.
- Use the Shared Document Model as the discipline-neutral contract for every
  documentary restitution skill.
- Share project concepts, terminology, assets, and quality rules.
- Support complete and partial workflows.
- Preserve traceability between facts, interpretations, assumptions,
  proposals, decisions, and open questions.
- Separate source documents, extracted knowledge, normalized project
  information, and generated artefacts.
- Use one canonical vocabulary across shared models and skills.
- Keep English canonical names stable while allowing governed localized
  presentation labels.
- Keep the installable plugin bundle physically isolated from versioned
  development resources and ignored local work.
- Prefer Markdown, YAML, and JSON until executable behavior is justified.
- Start every skill invocation with a concise summary of the selected skill,
  inputs, generated deliverables, and required or optional user-supplied
  models or templates.
- Group every durable generated Markdown output under `_project-design/` at
  the root of the target project without conflating business artefacts and
  documentary representations.
- Isolate optional integrations so dependencies point toward external
  platforms, never into the core.

## Responsibility Families

### Global Orchestration

- `project-design`: guided entry implemented for consent, safe workspace
  initialization, persistent transition enforcement, stage selection with
  `project-framing` by default, delivery preferences, and specialized-skill
  handoff. Full routing, artefact
  transmission, cross-step consistency, and traceable returns remain future
  work. It produces neither business content nor documents and must not
  duplicate specialized methodology.

### Business Skills

- `project-framing`: implemented step 1; clarifies the expression of need and
  produces the Project Canvas.
- `functional-design`: implemented step 2; creates, reviews, and evolves a
  living Functional Design with Actors and roles, global Processes, a
  product-module-feature inventory, detailed feature behavior, interfaces and
  fields, Business Rules, messages, exceptions, acceptance criteria, and
  remaining functional Decisions.
- `technical-design`: future step 2 bis; architecture, technologies,
  components, Integrations, APIs, flows, Constraints, security, performance,
  deployment, technical Decisions, and technical Risks. It may complement or
  run in parallel with functional design when inputs permit.
- `product-backlog`: future transformation of designed and validated Scope
  into a traceable Product Backlog artefact containing supported Epics,
  Features, User Stories, technical tasks, dependencies, increments, and
  methodological organization without inventing requirements, priority,
  value, effort, or Decisions.

Business skills own project knowledge. They produce business artefacts only.
They do not generate final documents, know output formats, apply templates,
perform exports, or contain presentation logic.

### Document Skills

- `document-project-canvas`: implemented Project Canvas documentary
  restitution in native Markdown, Microsoft Word, or Google Docs from the
  validated business artefact.
- `document-functional-design`: future functional specifications in Markdown,
  Microsoft Word, or Google Docs.
- `document-technical-design`: future technical specifications in Markdown,
  Microsoft Word, or Google Docs.
- `document-product-backlog`: future backlog document in Markdown, Google
  Sheets, Microsoft Excel, Microsoft Word, or Google Docs.

### Consultation Skill

- `chatbot`: implemented read-only question session on the project memory
  (`_sources/` and `_project-design/`); answers with sources and creates no
  artefact.

The guided entry, `project-framing`, `functional-design`,
`document-project-canvas`, and `chatbot` are implemented. Framing/document corrective
validation and functional-design fixture/manual replay remain pending. The
other five installed entries are placeholders. Document skills consume
their corresponding business artefacts and apply only document structure,
formatting, an optional template, and an output format. They add no knowledge
and make no Decisions.

All implemented and future document skills must conform to the bundle-owned
[Shared Document Model](../plugins/project-design/shared/document-model/README.md).

The naming convention is mandatory:

```text
<discipline>           -> business artefact
document-<discipline>  -> corresponding document
```

## Design Sequence

```text
project-framing -> Project Canvas artefact -> document-project-canvas
                       |
                       +-> functional-design -> Functional Design artefact
                       |                          -> document-functional-design
                       |
                       +-> technical-design -> Technical Design artefact
                       |                         -> document-technical-design
                       |
                       +-> product-backlog -> Product Backlog artefact
                                             -> document-product-backlog
```

Functional and technical design are complementary. Their exact execution
order depends on the available information and must preserve traceable Canvas
adjustments rather than silently rewriting validated framing.

## Usage Modes

The plugin will support standalone use, optional preparation alongside GitHub
Spec Kit, and a future isolated Spec Kit adapter. It will also support one
skill, several selected skills, or a complete orchestrated workflow.

All usage modes apply the shared invocation brief. Implemented skills store
durable Markdown artefacts under `_project-design/`; `functional-design` is
directly callable until guided routing is implemented. Placeholder skills
state their non-operational status and create no output directory or file.

## Extension Points

Future extension points include runtime helpers, persistence, exporters,
APIs, MCP integrations, agent adapters, Spec Kit, Jira, GitHub, GitLab,
Google Docs, Google Sheets, Word, PDF, PowerPoint, Notion, and Confluence.

These extension points are not implemented in version 0.1.0 and must not
force a reorganization of the shared skills.

## Testing Strategy

The September 2026 project-manager review adds decision support and actionable
handoffs to the implemented skills. See the
[evaluation and improvement priorities](documentation/PLUGIN_PM_EVALUATION.fr.md).
Full guided functional routing, post-approval revision, and project steering
capabilities remain proposals; this increment does not implement the five
placeholders or change the stable shared models.

All skill development uses the shared fixtures, scenarios, quality
checklists, Golden Output policy, and regression workflow defined in
[`tests/TESTING.md`](tests/TESTING.md). A methodology change is incomplete
until its affected tests have been updated and reviewed.

## Roadmap

1. Establish the repository testing strategy.
2. Build the permanent anonymized reference corpus.
3. Decide the shared information architecture.
4. Define and validate the Canonical Domain Model.
5. Define and test the minimal Knowledge Model.
6. Define and test the minimal normalized Project Model.
7. Define and test the initial `project-framing` methodology.
8. Isolate the installable bundle from tests and development context.
9. Iteration 8: implement `project-framing` and the Project Canvas artefact;
   combine its manual user validation with the advanced
   `document-project-canvas` implementation.
10. Iteration 9: implement `functional-design` and its living Functional
    Design artefact; complete fixture and manual replay.
11. Iteration 10 (removed in 1.0.0): define and test `technical-design` and
    its Technical Design artefact as a complementary or parallel step.
12. Iteration 11: define and test `product-backlog` and its Product Backlog
    artefact.
13. Iteration 12: implementation advanced into the combined Iteration 8
    validation; complete validation of `document-project-canvas`.
14. Iteration 13: define and test `document-functional-design`.
15. Iteration 14 (removed in 1.0.0): define and test
    `document-technical-design`.
16. Iteration 15: define and test `document-product-backlog`.
17. Guided-entry increment: implement consent, workspace initialization,
    persistent workflow state, default stage selection, delivery choice,
    framing iterations, approval gates, and documentary completion.
18. Iteration 16: define complete global `project-design` orchestration and
    cross-artefact consistency after specialized contracts are stable.
