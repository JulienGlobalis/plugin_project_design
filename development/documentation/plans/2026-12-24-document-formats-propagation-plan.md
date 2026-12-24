# Formats des documents et report des modifications — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Plugin 2.1.0: each deliverable has a family of documents (Markdown always, plus the formats the user chose at the start of its step, in a neutral presentation); any edit made in one of them is detected, shown, carried back through the working file by the owning business skill, then the whole family is regenerated, without ever losing a typed value.

**Architecture:** `document_state.py` grows from one Markdown fingerprint per deliverable to a schema-2 registry of members (one per format) with a snapshot of each member's content as generated. A new pure module, `document_content.py`, turns any member (Markdown, Word, Excel, Google Docs text, Google Sheets values) into the same normalized Markdown and compares it with its snapshot: block by block for a written document, identifier by column for the backlog. The hook adds edited and late Word or Excel files to its report; the guided route records the Canvas formats in the registry. Skills learn the family rules from a new Shared Document Model section; business skills never learn a format.

**Tech Stack:** Python 3 standard library only (`zipfile`, `xml.etree`, `difflib`, `hashlib`, `json`, `unittest`); scripts run as `python3 -I`; Markdown skills.

**Spec:** `development/documentation/specs/2026-12-24-document-formats-propagation-design.md`

## Global Constraints

- Commit, tag and push happen only once, at the end of the chantier, under the user's step 6 (commit only this chantier's files, tag `v2.1.0`, push `main` and the tag to `origin` only). No task commits.
- Full suite: `python3 -I -m unittest discover -s development/tests/tools -p 'test_*.py'` from the repository root (about 60 s, timeout ≥ 300 s); baseline 478 tests OK (3 skipped without `pypdf`). One file: same command with `-p 'test_<name>.py'`.
- Scripts live in `plugins/project-design/skills/project-design/scripts/`, run in isolated mode, use the standard library only, and print one JSON object (`{"status": "ok", …}`, or `{"status": "error", "error": …}` with exit 2); the hook note stays plain text. Every new script joins the list in `test_isolated_mode.py`.
- Members and their names: `markdown`, `docx`, `google-docs`, `xlsx`, `google-sheets`. Formats proposed (spec §1): Project Canvas and Functional Design → Word (`docx`), Google Docs (`google-docs`); Product Backlog → Excel (`xlsx`), Google Sheets (`google-sheets`); Word and Google Docs stay possible for the backlog on request, never proposed. Markdown is always produced and always first.
- Exact user-facing texts (spec, in French; English or the user's language elsewhere): « Le Markdown est toujours produit. Présentation neutre pour l'instant : tu pourras plus tard fournir ton propre modèle. » and « ta mise en forme sera perdue, on continue ? ».
- Report table header (spec §7): `Élément | Dans <document> | Dans le fichier de travail`.
- Neutral presentation (spec §3): cover page (title, subtitle, version, date), « Sources et versions » page with the two header tables, then the content in Markdown order; no colour except the marked words of a difference table; spreadsheets keep the « Cartouche » tab, one tab per view, header row frozen and filterable, no merged cell; A4, landscape for a table of more than eight columns.
- A document skill never writes a working file; a business skill never reads or writes a Word, Excel or Google file. A frozen Canvas changes only on the user's express request.
- No file or Google document is ever deleted; a removed format only stops being updated. The client version of the backlog is never a family member.
- Registry `.project-design/documents.json` and snapshots `.project-design/snapshots/<deliverable>/<member>.md` are written through `ManagedWriter`, JSON with `indent=2, sort_keys=True, ensure_ascii=False` and a final newline, no timestamp, no absolute path, no user name.
- Versions: plugin `2.1.0` (Claude manifest `2.1.0`, Codex `2.1.0+codex.<YYYYMMDDHHMMSS>`, `plugin_version.PLUGIN_VERSION`); methodologies `project-design` 0.11, `project-framing` 0.21, `functional-design` 0.18, `product-backlog` 0.5, `document-project-canvas` 0.11, `document-functional-design` 0.4, `document-product-backlog` 0.5; Shared Document Model 0.2. Unchanged: `meeting` 0.1, `chatbot` 0.8, `project-memory` 0.3, header contract 0.6.
- Examples are fictional (« Démo »); no real client or project name; no prompt saved in the repository.

## Review Focus

1. An Office lock file (`~$Démo.docx`) or a PDF the user exported next to the Word must never be listed as a document to adopt, nor make the hook speak. Test: `test_unadopted_lists_old_word_and_excel_files_only` (Task 3).
2. A registry written by 2.0.0 (schema 1) on a colleague's workstation must keep its fingerprints: same `stale` and `edited` answers before and after the upgrade, rewritten as schema 2 only at the next write. Test: `test_schema_one_registry_is_read_as_the_markdown_member` (Task 1).
3. A Word or Excel file that is not a readable OOXML package (a `.doc` renamed `.docx`, a half-synchronized file) gives a clean `unreadable` result for that member, never a crash of `diff`, and the hook still answers by fingerprint. Tests: `test_unreadable_docx_is_a_clean_error` (Task 2), `test_unreadable_member_is_reported_not_raised` (Task 3).
4. A registered Word or Excel file the user deleted or renamed is reported missing, not edited, and its record is kept. Test: `test_missing_member_file_is_reported_not_edited` (Task 3).
5. A value typed in the Excel copy of the backlog (Effort) is a difference owned by `product-backlog` and stops the regeneration of that workbook until the user decides, so it is never overwritten. Tests: `test_excel_typed_value_is_a_product_backlog_difference` (Task 3), `test_backlog_skill_never_regenerates_over_a_spreadsheet_difference` (Task 8).

## Spec gaps and rulings (decided by the controller while the user is away)

- **R-formats-registry.** The guided route records the Canvas formats in `documents.json` only (spec, "Choix du concepteur"); `workflow.py` reads them back through `document_state.formats` to decide whether `awaiting_document` is needed. The state keeps its 2.0.0 `delivery` fields for an older project, read as the Canvas formats when the registry has none (spec §2, Compatibility; §8). No state schema change.
- **R-two-formats.** The 2.0.0 route accepts one extra format; the spec allows Word and Google Docs together. `complete-document` records each chosen document (one call or two) and the phase becomes `complete` once every chosen format has its document.
- **R-template-gone.** `set-delivery` loses `--additional-format`, `--template-mode` and `--template-reference` for `--formats`; an older state keeps its stored template, and `document-project-canvas` keeps applying it (spec §2, Compatibility).
- **R-snapshot-form.** The snapshot of a member is its content extracted, right after generation, by the same reader used later (Markdown as written; Word through `source_convert.WordReader`; Excel and Google Sheets as one Markdown table per tab; Google Docs as the Markdown its connector returns). Comparing a member with a snapshot of its own format isolates the user's change from presentation (cover page, tabs) (spec "Laissé au constructeur": emplacement et forme de l'instantané).
- **R-google-revision.** The Sheets connector returns no revision identifier: a Google member records the marker its connectors give (Docs `revisionId`, Sheets the Drive file's last revision or modified time), optional; the skill always compares the content with the snapshot when the marker changed or is missing (spec §6 already requires the content comparison).
- **R-refused-state.** A refused difference is recorded on the member (`refused_sha256`, or `refused_revision` for Google) so that it blocks only that member, not the whole family, until the file changes again or the user accepts or cancels (spec §5 and §7).
- **R-backlog-owners.** Backlog columns owned by `product-backlog`: Vérifié/Verified, Effort, Valeur/Value, Priorité/Priority, Périmètre/Scope and any column the user added; every other column (ID, Application, Module, EPIC, Description, User Stories, User Story, Critère d'acceptation, Informations complémentaires, Source) goes to `functional-design` first (spec §7.3). This widens the 2.0.0 import (added columns were hand edits) as the spec decides.
- **R-word-name.** A Word or Excel member is named after the header contract, `<Titre> – <Sous-titre>[ – v<M.m>].<ext>` (`backlog_check.expected_file_name`); an existing `project-canvas.docx` keeps its name until the next new version renames it (spec §5).
- **R-register.** The spec's two French messages use « tu »; they are written as quoted. Existing French messages keep « vous » until 2.2.0, which moves every message to « tu » (2.2.0 spec §1).
- **R-model-section.** The Shared Document Model is written in English (canonical language): the new section is `## Document Family and Carrying Back Changes`, naming the spec's « Famille de documents et report des modifications » once.

---

### Task 1: Registry schema 2 and formats per deliverable

**Files:**
- Modify: `plugins/project-design/skills/project-design/scripts/document_state.py`
- Test: `development/tests/tools/test_document_state.py`

**Interfaces:**
- Consumes: `project_paths` (`DELIVERABLES`, `WORKSPACE`, `REGISTRY`, `layout`); workflow state file `.project-design/project-design-state.json` read as JSON (no import of `workflow`).
- Produces:

```python
SCHEMA_VERSION = 2
MEMBERS = ("markdown", "docx", "google-docs", "xlsx", "google-sheets")   # canonical order
ALLOWED = {"project-canvas": ("docx", "google-docs"), "functional-design": ("docx", "google-docs"),
           "product-backlog": ("xlsx", "google-sheets", "docx", "google-docs")}
PROPOSED = {"project-canvas": ("docx", "google-docs"), "functional-design": ("docx", "google-docs"),
            "product-backlog": ("xlsx", "google-sheets")}
def read_registry(root: Path) -> dict                 # {deliverable: entry}, schema-1 entries converted in memory
def formats(root: Path, deliverable: str) -> dict     # {"formats": list[str] | None, "source": "registry" | "workflow-state" | None, "template": {"mode", "reference"} | None}
def set_formats(root: Path, deliverable: str, chosen: list[str]) -> dict   # {"deliverable", "formats"}
```

- Schema-2 entry: `{"working_file": ".project-design/<d>.md", "formats": [...] (absent until asked), "members": {"markdown": {"location", "document_sha256", "working_sha256", "content_sha256" (backlog only), "snapshot": null | path, "active": true, "refused_sha256": null}}}`. A schema-1 entry `{document, document_sha256, working_file, working_sha256, content_sha256?}` becomes `members.markdown` with `location = document`, `snapshot: null`, no `formats`.
- `formats` for `project-canvas` with no registry choice falls back to the workflow state when its history holds `delivery_selected`: `["markdown"]` plus `delivery.additional_format` (`docx` or `google-docs`) when set; `template = {"mode": delivery.template_mode, "reference": delivery.template_reference}` when a mode is set.
- `set_formats` stores `["markdown", *chosen in MEMBERS order]`; refuses a member outside `ALLOWED[d]`; a member present in the registry but no longer chosen gets `"active": false` (its file untouched); a chosen member already registered is reactivated.
- `document_status` keeps all its 2.0.0 keys and adds `"formats"` (the list or `None`).
- CLI: `set-formats --deliverable <d> --formats none|<m>[,<m>]`.

- [ ] **Step 1: Write the failing tests** in `test_document_state.py`:
  - `test_schema_one_registry_is_read_as_the_markdown_member`: write the 2.0.0 registry by hand (schema 1, Canvas recorded), assert `document_status` gives the same `stale`/`edited` as before a document edit and after it; after `record`, the file holds `"schema_version": 2` and `documents["project-canvas"]["members"]["markdown"]["document_sha256"]` equals the old value.
  - `test_set_formats_records_markdown_first_in_canonical_order`: `set_formats(root, "functional-design", ["google-docs", "docx"])` → `formats(...)["formats"] == ["markdown", "docx", "google-docs"]`, `source == "registry"`.
  - `test_set_formats_refuses_a_format_not_allowed`: `("project-canvas", ["xlsx"])` → `WorkspaceError`; `("product-backlog", ["docx"])` accepted.
  - `test_removed_format_deactivates_its_member_and_keeps_its_file`: register a `docx` member entry by hand, then `set_formats(..., [])` → `members["docx"]["active"] is False`, file still on disk, `formats == ["markdown"]`.
  - `test_formats_not_asked_yet`: `formats(root, "product-backlog") == {"formats": None, "source": None, "template": None}`.
  - `test_canvas_formats_fall_back_to_the_workflow_state`: state with `delivery = {"additional_format": "docx", "template_mode": "local", "template_reference": "modeles/canvas.docx", …}` and a `delivery_selected` event → `{"formats": ["markdown", "docx"], "source": "workflow-state", "template": {"mode": "local", "reference": "modeles/canvas.docx"}}`; without the event → `formats None`.
  - `test_set_formats_cli`: `set-formats --deliverable product-backlog --formats xlsx` then `--formats none` → `["markdown", "xlsx"]` then `["markdown"]`; two identical calls leave identical bytes.
- [ ] **Step 2: Run** `-p 'test_document_state.py'` — FAIL (`AttributeError`/unknown command).
- [ ] **Step 3: Implement** the schema conversion in `read_registry`, `formats`, `set_formats`, the `set-formats` command, and make `record` write schema 2.
- [ ] **Step 4: Run** `-p 'test_document_state.py'` and `-p 'test_layout_check.py'` — PASS.

### Task 2: `document_content.py`, normalized content and differences

**Files:**
- Create: `plugins/project-design/skills/project-design/scripts/document_content.py`
- Modify: `development/tests/tools/source_fixtures.py` (builders), `development/tests/tools/test_isolated_mode.py`
- Test: `development/tests/tools/test_document_content.py`

**Interfaces:**
- Consumes: `source_convert.Package`, `WordReader`, `W`; `backlog_check.parse_tables`, `parse_header`, `column_name`, `user_column`, `is_total`, `read_workbook`.
- Produces:

```python
class DocumentContentError(Exception): ...
@dataclass(frozen=True)
class Block:
    section: str   # text of the nearest heading above ("" before the first)
    kind: str      # "heading" | "paragraph" | "item" | "row"
    text: str      # normalized
def normalize(text: str) -> str            # strips **, *, _, `…`, [text](url) → text, \| → |, \< → <, collapses spaces
def member_markdown(member: str, data: bytes) -> str
def markdown_blocks(markdown: str) -> list[Block]
def written_differences(base: str, current: str) -> list[dict]   # [{"section", "before", "after"}]
def backlog_differences(base: str, current: str) -> list[dict]   # [{"id", "column", "before", "after", "owner"}]
def column_owner(label: str) -> str        # "product-backlog" | "functional-design" (R-backlog-owners)
def differences(deliverable: str, base: str, current: str) -> list[dict]   # backlog → backlog_differences, else written_differences
def merge_members(deliverable: str, per_member: dict[str, list[dict]]) -> list[dict]
def missing_in_docx(markdown: str, docx: bytes) -> list[str]
```

- `member_markdown`: `markdown`/`google-docs` → UTF-8 text with CRLF read as LF; `docx` → `WordReader(...).blocks(body)` joined by blank lines, without the file-title line, comments or tracked-change tables; `xlsx` → for each sheet in workbook order `## <sheet name>` then a Markdown table, first row as header (`|` escaped `\|`, line breaks as `<br>`); `google-sheets` → JSON `{"sheets": [{"name": str, "rows": [[str, …], …]}]}` rendered exactly like `xlsx`. Raises `DocumentContentError` for an unreadable package or JSON.
- `written_differences`: `difflib.SequenceMatcher(None, base_keys, current_keys, autojunk=False)` on `(kind, text)` of `markdown_blocks`; a `replace` pairs blocks one to one (extra blocks become insertions or deletions); `before`/`after` is `None` for an insertion/deletion; `section` is the current block's (the base block's for a deletion).
- `backlog_differences`: tables whose header has an `ID` column, rows keyed by `(ID, column_name(label))`; total rows and tables under a heading starting « Différences »/« Differences » are ignored; a row present on one side only gives `{"column": None, "before": "row" | None, "after": "row" | None, "owner": "functional-design"}`.
- `merge_members` groups by `(section, before)` for a written deliverable (an insertion keys on its `after`) and by `(id, column)` for the backlog; each element: `{"key", "before", "values": {member: after}, "conflict": bool}` plus `section` or `id`/`column`/`owner`; `conflict` when two members give different `after`.
- `missing_in_docx`: the normalized texts of the Markdown (headings, paragraphs, list items, every table cell), skipping the H1 and the `Propriété | Valeur` / `Property | Value` table, must appear in the same order among the Word's texts (extra Word texts allowed); each header value of `parse_header` (title, subtitle, version, date) must appear somewhere; returns what is missing, in Markdown order.
- CLI: `verify-docx --markdown <path> --docx <path>` → `{"status": "ok", "missing": []}` exit 0, or `{"status": "mismatch", "missing": [...]}` exit 1; `diff-files --deliverable <d> --base <path> --current <path>` (member from the extension: `.md` markdown, `.docx`, `.xlsx`, `.json` google-sheets) → `{"status": "ok", "differences": [...]}`.
- Fixture builders: `docx_with(path: Path, blocks: list) -> Path` (a block is `("h1"|"h2"|"h3", text)`, a `str` paragraph, or `list[list[str]]` table; optional `bold=True` variant for formatting-only edits) and `xlsx_with(path: Path, sheets: dict[str, list[list[str]]]) -> Path`, both with `write_zip`.

- [ ] **Step 1: Write the failing tests** in `test_document_content.py`:
  - `test_normalize_strips_markup_but_keeps_words`: `"**Gras** [lien](https://x) `code` a\\|b"` → `"Gras lien code a|b"`.
  - `test_markdown_blocks_assign_sections_and_kinds`: `## 3. Périmètre` then a paragraph, `- point`, a table → kinds `heading`, `paragraph`, `item`, `row` (row text `"a | b"`), section `"3. Périmètre"`; separator rows skipped.
  - `test_docx_member_markdown_has_no_title_comments_or_changes`.
  - `test_xlsx_member_markdown_renders_each_sheet_and_round_trips_pipes`: a cell `"a|b"` and a cell with a line break come back unchanged through `backlog_check.parse_tables`.
  - `test_google_sheets_values_render_like_xlsx`: same values as JSON and as `.xlsx` → equal strings.
  - `test_written_difference_reports_section_and_passage`: one paragraph changed under `## 2. Objectifs` → `[{"section": "2. Objectifs", "before": "…", "after": "…"}]`.
  - `test_formatting_only_change_gives_no_difference`: `docx_with` the same blocks with and without `bold=True` → `differences("project-canvas", …) == []`.
  - `test_backlog_difference_by_identifier_column_and_owner`: US-001 Effort `""` → `"3"` (`product-backlog`), US-001 `User Story` reworded (`functional-design`), Périmètre `MVP` → `Hors MVP` (`product-backlog`), added column `Commentaire client` (`product-backlog`); a total row change gives nothing.
  - `test_backlog_row_added_or_removed_goes_to_functional_design`.
  - `test_merge_members_flags_two_members_changed_differently`: Markdown Effort `3`, Excel Effort `5` → one element, `conflict True`, `values == {"markdown": "3", "xlsx": "5"}`; same value → `conflict False`.
  - `test_verify_docx_finds_every_paragraph_and_cell_in_order`: a Markdown FD sample (header tables, sections, a table with « À rédiger » and « (retirée) » rows) against a Word with cover page then the content → `[]`; a Word missing one cell → that cell; two paragraphs swapped → reported.
  - `test_verify_docx_requires_the_header_values`: a Word without the version `1.0` → `"1.0"` in the result.
  - `test_unreadable_docx_is_a_clean_error`: bytes `b"not a zip"` → `DocumentContentError`; `verify-docx` CLI exit 2 with `"status": "error"`.
  - `test_diff_files_cli`: two Markdown files → `status ok`, one difference.
- [ ] **Step 2: Run** `-p 'test_document_content.py'` — FAIL (`ModuleNotFoundError`).
- [ ] **Step 3: Implement** `document_content.py` and the two builders; add `document_content.py` to `test_isolated_mode.py`.
- [ ] **Step 4: Run** `-p 'test_document_content.py'` and `-p 'test_isolated_mode.py'` — PASS.

### Task 3: Members, snapshots, refusal, renaming and adoption

**Files:**
- Modify: `plugins/project-design/skills/project-design/scripts/document_state.py`
- Test: `development/tests/tools/test_document_state.py`

**Interfaces:**
- Consumes: Task 1 (`formats`, schema 2), Task 2 (`member_markdown`, `differences`, `merge_members`, `DocumentContentError`); `source_sync.ManagedWriter`.
- Produces:

```python
SNAPSHOTS = "snapshots"     # .project-design/snapshots/<deliverable>/<member>.md
def record(root: Path, deliverable: str, member: str = "markdown", location: str | None = None,
           revision: str | None = None, content: bytes | None = None) -> dict
def member_status(root: Path, deliverable: str) -> dict[str, dict]
def refuse(root: Path, deliverable: str, member: str, revision: str | None = None, confirmed: bool = False) -> dict
def rename_member(root: Path, deliverable: str, member: str, name: str, confirmed: bool = False) -> dict
def unadopted_documents(root: Path, deliverable: str) -> list[str]
def diff(root: Path, deliverable: str, google_docs: bytes | None = None, google_sheets: bytes | None = None) -> dict
```

- `record`: `markdown` keeps its 2.0.0 behaviour (default location `documents/<d>/<d>.md`); `docx`/`xlsx` need `location`, an existing file under `documents/<d>/` with that suffix, `document_sha256` = SHA-256 of the raw bytes; `google-docs` needs a location starting `https://docs.google.com/document/`, `google-sheets` one starting `https://docs.google.com/spreadsheets/`, both need `content` (the connector's read), `revision` optional. Every record writes the snapshot `member_markdown(member, bytes)` (Markdown member: the document text), stores `working_sha256`, `"active": true`, clears `refused_sha256`/`refused_revision`. A non-Markdown member must be among `formats(root, d)["formats"]`, else `WorkspaceError("format not chosen: run set-formats first")`.
- `member_status` per registered member: `{"location", "active", "exists"` (local; `None` for Google), `"stale"` (working SHA-256 ≠ the member's; `None` without working file), `"edited"` (local hash ≠ recorded, the backlog Markdown keeping its `content_sha256` rule; `None` for Google or a missing file), `"refused"` (local hash equals `refused_sha256`; Google: `refused_revision` set), `"snapshot"` (path or `None`)}`.
- `document_status` adds `"members": member_status(...)` and `"unadopted": unadopted_documents(...)`.
- `unadopted_documents`: `.docx`/`.xlsx` files of `documents/<d>/` not registered as any member location, skipping hidden files, `~$` lock files and the client version (name containing ` – client.`); for `project-canvas`, also the workflow state's `document.url` when no `google-docs` member is registered. Sorted relative paths (then the URL).
- `refuse` needs `confirmed`; local: `refused_sha256` = current hash; Google: `refused_revision` = `revision` (required).
- `rename_member`: local members only (a Google member raises "rename it through its connector; its link stays the same"); `name` is a bare file name with the member's suffix; never overwrites; moves through `ManagedWriter` inside `documents/<d>/`; updates `location`.
- `diff`: for each active member with a snapshot — a local member whose file changed since its record, a Google member whose content is given — `differences(d, snapshot, member_markdown(member, current))`; a member without snapshot gives `{"error": "no-snapshot"}`, a missing file `{"error": "missing"}`, an unreadable one `{"error": "unreadable: <message>"}`. Result: `{"deliverable", "members": {member: {"location", "differences" | "error"}}, "elements": merge_members(...)}`.
- CLI: `record --deliverable <d> [--member <m>] [--location <l>] [--revision <r>] [--content <path>|-]`, `refuse --deliverable <d> --member <m> [--revision <r>] --confirmed`, `rename --deliverable <d> --member <m> --to <name> --confirmed`, `diff --deliverable <d> [--google-docs <path>|-] [--google-sheets <path>|-]`.

- [ ] **Step 1: Write the failing tests** in `test_document_state.py`:
  - `test_record_markdown_writes_its_snapshot`.
  - `test_record_docx_hashes_bytes_and_snapshots_its_content` (snapshot equals `member_markdown("docx", bytes)`).
  - `test_record_refuses_a_format_not_chosen`.
  - `test_record_google_docs_needs_a_native_link_and_its_content` (wrong URL → error; CLI `--content -` from stdin works).
  - `test_word_formatting_change_is_edited_without_difference`: re-write the docx with `bold=True` → `members["docx"]["edited"] is True`, `diff(...)["members"]["docx"]["differences"] == []`.
  - `test_word_change_is_found_against_its_snapshot_after_the_working_file_changed`: record, change the working file (member `stale True`), change one Word paragraph → exactly that paragraph is reported.
  - `test_excel_typed_value_is_a_product_backlog_difference`: backlog workbook, Effort typed on US-001 → element `owner "product-backlog"`, `id "US-001"`, `column "Effort"`.
  - `test_two_members_changed_differently_are_one_conflict` (Markdown and Excel of the backlog).
  - `test_refused_member_stays_edited_and_refused_until_it_changes_again`.
  - `test_rename_member_moves_the_file_and_never_overwrites`.
  - `test_unadopted_lists_old_word_and_excel_files_only`: ignores `~$Démo.docx`, `.md`, `Démo – client.xlsx`, a `.pdf`, a registered member.
  - `test_canvas_google_docs_link_of_the_workflow_state_is_unadopted`.
  - `test_missing_member_file_is_reported_not_edited`: `exists False`, `edited None`, `diff` error `missing`, record kept.
  - `test_unreadable_member_is_reported_not_raised`: a registered `.docx` replaced by text → `diff` gives `unreadable: …`.
  - `test_inactive_member_is_not_compared`.
- [ ] **Step 2: Run** `-p 'test_document_state.py'` — FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `-p 'test_document_state.py'`, `-p 'test_layout_check.py'`, `-p 'test_isolated_mode.py'` — PASS.

### Task 4: The hook reports edited and late Word and Excel documents

**Files:**
- Modify: `plugins/project-design/skills/project-design/scripts/layout_check.py`
- Test: `development/tests/tools/test_layout_check.py`

**Interfaces:**
- Consumes: Task 3 `document_status(...)["members"]`.
- Produces: gap `edited-documents` with `LINES["edited-documents"] = ("documents were edited by hand since their generation", "propose the deliverable's document skill to show the changes and the owning business skill to carry them back; an item marked refused was already declined: mention it once per conversation")`; items are member locations of active local members (`markdown`, `docx`, `xlsx`) with `edited True`, suffixed ` (refused)` when refused. `stale-documents` now lists every active local member with `stale True`. Hashes only: the hook never opens a Word or Excel package.

- [ ] **Step 1: Write the failing tests**: `test_hook_reports_an_edited_word_document`, `test_hook_reports_an_edited_excel_document`, `test_hook_marks_a_refused_edit`, `test_hook_reports_a_late_word_document` (working file changed after the Word record), `test_hook_ignores_inactive_members`, `test_hook_stays_silent_when_every_member_is_up_to_date`, `test_hook_does_not_open_office_packages` (a registered `.docx` replaced by random bytes: `edited` reported, no error, exit 0).
- [ ] **Step 2: Run** `-p 'test_layout_check.py'` — FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** `-p 'test_layout_check.py'` — PASS, including the existing speed and never-fail tests.

### Task 5: The guided route records the Canvas formats

**Files:**
- Modify: `plugins/project-design/skills/project-design/scripts/workflow.py`
- Test: `development/tests/tools/test_workflow.py`, `test_workflow_resumption.py` (calls of `set-delivery` move to `--formats`)

**Interfaces:**
- Consumes: Task 1 `document_state.formats`, `set_formats`.
- Produces:

```python
def set_delivery(root: Path, state: dict, chosen: list[str]) -> None     # chosen ⊆ ("docx", "google-docs"); [] = Markdown only
def external_formats(root: Path) -> list[str]                            # Canvas formats other than "markdown"
def complete_document(root: Path, state: dict, document_file: str | None, document_url: str | None) -> None
```

- CLI `set-delivery --formats none|docx|google-docs|docx,google-docs` (R-template-gone); it writes the registry through `document_state.set_formats(root, "project-canvas", chosen)`, leaves the state's `delivery` fields as they are, moves to `awaiting_sources` and appends `delivery_selected`.
- `approve_canvas` → `awaiting_document` when `external_formats(root)` is not empty, else `complete`.
- `complete-document` records a given `--document-file` (Word checks of 2.0.0 unchanged) and/or `--document-url` (Google Docs URL check unchanged); an argument for a format not chosen is an error; the phase becomes `complete` once every external format has its record in `state["document"]` (R-two-formats).
- `next_action`: `awaiting_delivery` → "Reuse an explicit formats choice already supplied; otherwise ask which formats to produce besides the Markdown, which is always produced: none, Word, Google Docs or both, and announce « Le Markdown est toujours produit. Présentation neutre pour l'instant : tu pourras plus tard fournir ton propre modèle. » in the user's language. Never ask for a template." `awaiting_document` → "Use document-project-canvas for each recorded format besides the Markdown (Word, Google Docs), verify each native result, then record each one with complete-document."

- [ ] **Step 1: Write the failing tests** in `test_workflow.py`:
  - `test_set_delivery_records_the_canvas_formats_in_the_registry`: `--formats docx,google-docs` → `document_state.formats(root, "project-canvas")["formats"] == ["markdown", "docx", "google-docs"]`, phase `awaiting_sources`, `state["delivery"]["template_mode"] is None`.
  - `test_markdown_only_goes_straight_to_complete`: `--formats none` … `approve-canvas` → `complete`.
  - `test_both_formats_need_both_documents`: after approval, `complete-document --document-file …docx` → still `awaiting_document`; then `--document-url https://docs.google.com/document/d/x` → `complete`.
  - `test_a_document_for_a_format_not_chosen_is_refused`.
  - `test_older_word_choice_keeps_its_template`: a state saved by 2.0.0 (`additional_format "docx"`, `template_mode "local"`, `template_reference`, `delivery_selected` event) → approval leads to `awaiting_document`, completion with a `.docx` works, `delivery` unchanged, `state_warnings` unchanged.
  - `test_template_options_are_gone`: `set-delivery --additional-format docx` → exit 2.
  - `test_delivery_next_action_announces_the_markdown_and_no_template`.
- [ ] **Step 2: Run** `-p 'test_workflow.py'` — FAIL.
- [ ] **Step 3: Implement**; update every `set-delivery` call of `test_workflow.py` and `test_workflow_resumption.py` to `--formats`.
- [ ] **Step 4: Run** `-p 'test_workflow.py'`, `-p 'test_workflow_resumption.py'`, `-p 'test_layout_migration.py'` — PASS.

### Task 6: Shared Document Model 0.2 — document family

**Files:**
- Modify: `plugins/project-design/shared/document-model/README.md`
- Test: `development/tests/tools/test_document_family_contract.py` (create)

- [ ] **Step 1: Write the failing test** `test_shared_document_model_defines_the_document_family`: `Version: 0.2`; heading `## Document Family and Carrying Back Changes`; « Famille de documents et report des modifications »; phrases: `Markdown is always produced`, `The client version of the backlog is not a family member`, `the whole family is regenerated`, `Google Docs and Google Sheets are always updated in place`, `Excel is updated in place when possible`, `Word is regenerated`, `one document per format`, `export a PDF`, `snapshot`, `The document skill never writes the working file`, `the owning business skill writes the accepted differences`, `A refused difference`, `Two members changed differently`, `another deliverable`, `A frozen Canvas`, `before 2.1.0`; the report header `Élément | Dans <document> | Dans le fichier de travail`.
- [ ] **Step 2: Run** `-p 'test_document_family_contract.py'` — FAIL.
- [ ] **Step 3: Write the section** from spec §3 and §5 to §8, with the scripts (`document_state.py check`, `diff`, `record`, `refuse`, `rename`, `set-formats`; `document_content.py verify-docx`, `diff-files`); version 0.2.
- [ ] **Step 4: Run** the file — PASS.

### Task 7: Business skills ask the formats and carry back the differences

**Files:**
- Modify: `skills/project-design/SKILL.md`; `skills/project-framing/SKILL.md` (+ `references/quality-checklist.md`); `skills/functional-design/SKILL.md` (+ `references/functional-design.md`, `references/product-backlog.md`, `references/quality-checklist.md` where they name the creation questions); `skills/product-backlog/SKILL.md` (+ `references/quality-checklist.md`)
- Test: `test_document_family_contract.py` (business part), `test_guided_framing_contract.py`, `test_project_canvas_contract.py`, `test_functional_design_contract.py`, `test_product_backlog_contract.py` (updated where they assert 2.0.0 wording this task replaces)

- [ ] **Step 1: Write the failing tests** (one `subTest` per skill in `test_business_skills_follow_the_document_family`): a link to `shared/document-model/README.md#document-family-and-carrying-back-changes`; `never asked again once recorded`; the methodology versions `0.11`, `0.21`, `0.18`, `0.5`. Then per skill:
  - `project-design`: `set-delivery --formats`, `Le Markdown est toujours produit`, `none, Word, Google Docs or both`, `never ask for a template`; no `--template-mode`.
  - `project-framing`: `document_state.py set-formats --deliverable project-canvas` (direct call when `formats` is `None`), `none, Word, Google Docs or both`, `A frozen Canvas changes only on the user's express request`, `refuse the difference and say so`, `Correction` or `Clarification`; the old template question (`supplied local template, a Google Drive template link`) is gone.
  - `functional-design`: in the creation question block, `formats of the Functional Design (Word, Google Docs)` and `formats of the Product Backlog (Excel, Google Sheets)`, both recorded with `set-formats`; `asked once at the next launch` for a deliverable created before 2.1.0; `history` type `Correction` or `Clarification`; `identifiers stay stable`.
  - `product-backlog`: `every member of the family (Markdown, Excel, Google Sheets)`, `Périmètre`, `columns the user added`, `goes first to functional-design`, `backlog_check.py --functional-design`; the 2.0.0 sentence "a value typed in any other column they added is a hand edit" is gone.
- [ ] **Step 2: Run** the five files — FAIL.
- [ ] **Step 3: Write the content** (spec §2, §7, §8): formats question in the existing blocks (all current questions kept), announcement text, record with `set-formats` (or `set-delivery --formats` on the guided route), never asked twice; carrying back from the report table, by owner; other deliverables signalled with the report proposed through their owner; frozen Canvas untouched without an express request.
- [ ] **Step 4: Run** the five files — PASS.

### Task 8: Document skills keep the whole family in step

**Files:**
- Modify: `skills/document-project-canvas/SKILL.md` and references; `skills/document-functional-design/SKILL.md` and references; `skills/document-product-backlog/SKILL.md` and references (`format-guidance.md`, `document-structure.md`, `quality-checklist.md` where they contradict)
- Test: `test_document_family_contract.py` (document part), `test_document_skills_contract.py`, `test_document_functional_design_contract.py`, `test_document_product_backlog_contract.py` (updated where they assert wording this task replaces)

- [ ] **Step 1: Write the failing tests** (`test_document_skills_keep_the_family_in_step`, one `subTest` per skill): the model link; versions `0.11`, `0.4`, `0.5`; `document_state.py diff --deliverable`; `document_state.py record --deliverable <d> --member`; `document_state.py refuse`; `Élément | Dans <document> | Dans le fichier de travail`; `never writes the working file`; `ta mise en forme sera perdue, on continue ?`; `same file, same link, same sharing`; `without a connector, say so and do not regenerate`; `unadopted`; `document_state.py rename`; `no frozen copy`. Plus:
  - `document-functional-design`: `Microsoft Word`, `Google Docs`, `document_content.py verify-docx`, `landscape for a table of more than eight columns`, `A4`, `internal links are kept when the format allows`, `everything is kept: controls, history, « Points en attente », « À rédiger » parts and « (retirée) » fiches`; the refusal "Microsoft Word and Google Docs wait for a future version" is gone.
  - `document-product-backlog`: `The client version is not a family member`, `Excel is updated in place when possible`, `hand over to product-backlog` for a difference it owns, and `test_backlog_skill_never_regenerates_over_a_spreadsheet_difference`: the skill text says `regenerate no member while a difference is untreated`.
  - `document-project-canvas`: `the template recorded before 2.1.0 is still applied`, `neutral presentation`.
- [ ] **Step 2: Run** the four files — FAIL.
- [ ] **Step 3: Write the content** (spec §3 to §8): check the family before writing (`check`, then `diff`, with the Google content read by its connector at launch); stop and present the differences when one is untreated; record each member after writing; refusal recorded; Word warning; Excel in place or regeneration after the warning; Google in place; renaming at a new version; adoption of a document produced before 2.1.0 only with agreement, after asking whether it holds changes to take back (compared with `document_content.py diff-files` against a fresh rendering), signalled once per conversation otherwise.
- [ ] **Step 4: Run** the four files — PASS.

### Task 9: Version 2.1.0 and documentation

**Files:**
- Modify: `plugins/project-design/.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `skills/project-design/scripts/plugin_version.py`; `README.md`; `development/documentation/USER_GUIDE.md`; `development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md`; `CHANGELOG.md`; `development/PROJECT_CONTEXT.md`; `plugins/project-design/README.md`; `development/tests/manual/project-framing.md`, `functional-design.md`, `product-backlog.md`, `document-functional-design.md`, `document-product-backlog.md`
- Test: `test_plugin_version.py`, `test_layout_names_contract.py`, `test_document_family_contract.py` (`test_user_documentation_explains_formats_and_edits`)

- [ ] **Step 1: Write the failing test** `test_user_documentation_explains_formats_and_edits`: the USER_GUIDE and both README languages name the formats per deliverable, `Le Markdown est toujours produit` (FR parts), Word warning, `PDF`, refusal; the CHANGELOG has `## [2.1.0] - 2026-12-24` with its link; PROJECT_CONTEXT has a dated 2.1.0 section and a durable bullet. Bump the version expectations in `test_plugin_version.py`.
- [ ] **Step 2: Run** the three files — FAIL.
- [ ] **Step 3: Write** versions (Global Constraints), documentation, recipes (formats question for the three deliverables, Word edit carried back, Excel edit, refusal, two members, frozen Canvas, adoption of an older Word or Excel).
- [ ] **Step 4: Run** the full suite — PASS; `claude plugin validate plugins/project-design` — passes; each skill passes `quick_validate.py`.

### Targeted replay (controller, after the final review)

Short, on the fixtures only (spec §10): choice of formats for the three deliverables; one edit in a Word then in an Excel, carried back and the family regenerated; one refusal; a frozen Canvas. Word and Excel files are built with the standard library (`source_fixtures` builders), no Google file is created. Raw outputs under `.local/test-runs/2026-12-24-document-formats/`, no prompt saved.
