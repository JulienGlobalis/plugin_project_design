# Reference Documents Without Abbreviations and Version Difference Tables — Review

Date: 2026-12-16. Plugin release 0.10.0 (not committed).

## Change

- Document header contract 0.2: « Documents de référence » becomes
  `Document | Description du document | Date`; no abbreviation, path, or
  link; every reference names the document by its full name.
- New version difference tables: current version against the delivered
  version it started from only, columns named after the versions, marked words
  in bold in Markdown and in red (`#C00000`) in Word and Google Docs.
- Conversion of artefacts in the former format at their next update.

## Targeted Replay

Three sub-agents ran on a frozen copy of the bundle, on fictional fixtures
(raw outputs, ignored by Git, under
`.local/test-runs/2026-12-16-reference-documents-differences/`).

| Scenario | Checked rules | Result |
| --- | --- | --- |
| R1 — framing from two sources | New columns, descriptions from the documents, full names in Source cells and prose, no `_sources/` path | PASS |
| R2 — update of a non-frozen Canvas in the former format; Functional Design and backlog from a frozen Canvas in the former format | Conversion without other change and without version; full names copied into the backlog; frozen Canvas unchanged | PASS |
| R3 — difference table, request for three versions, Word restitution | `Élément \| V1.1 \| V1.2`; three-version request brought back to two; bold in Markdown; four red runs, not bold, only on changed words in the `.docx` | PASS WITH RESERVATIONS (Word layout inspected through Quick Look only) |

Google Docs was not replayed: no document is created in the user's Drive
outside a delivery where Google Docs was chosen.

## Corrections From the Replay

- Prose references: `(<document>, §x)` for a document without pages; when
  the sentence already designates the document, only `(§x p.y)`.
- Difference tables: the header is not an item; `(absent)` for an item
  missing from V<N-1>; « without HTML » applies to the marking only; placement
  in the delivery message or in a file under `_project-design/documents/`;
  the document skill marks the words marked in the table's Markdown version.
- The conversion of an old reference table is reported in the delivery
  message.

## Observations Outside Scope

Long document names make Source cells longer (accepted consequence of the
no-abbreviation decision). Other remarks of the replays concern pre-existing
framing rules (single application, sections that must exist without sources,
deferred features) and were not changed.

## Checks

| Check | Result |
| --- | --- |
| Python tests (232) | PASS |
| Skill validators (11/11) | PASS |
| `claude plugin validate` | PASS |
| Local Markdown links and anchors | PASS |
| Skill `description` fields unchanged | PASS |
| Codex validator | NOT AVAILABLE |
| Manual recipe on a real project | PENDING |
