# Arborescence `.project-design/`, `sources/`, `documents/` et skill `meeting` — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Plugin 2.0.0: the plugin's machinery moves to a hidden `.project-design/`; the user sees `sources/` (`init/`, `meeting/`, `other/`) and `documents/` (one subfolder per deliverable, Markdown kept up to date); a `meeting` skill files meeting documents; a `UserPromptSubmit` hook checks both folders at every message; 1.0.0 projects get a migration.

**Architecture:** A path module (`project_paths.py`) gives each project its folder names (2.0.0, or 1.0.0 for a project that refuses the migration), so the existing scripts keep one code path. Four new scripts own the new operations: `source_intake.py` (the only writer in `sources/`), `document_state.py` (fingerprints of generated documents, typed backlog values), `layout_migration.py` (1.0.0 to 2.0.0), `layout_check.py` (read-only gap report, run by the hook and by the skills as a fallback). Methodology changes are Markdown edits to the skills, pinned by contract tests; versions and documentation come last.

**Tech Stack:** Python 3 standard library (`unittest`, `hashlib`, `json`), scripts run as `python3 -I`; Markdown skills; plugin hooks `hooks/hooks.json` (Claude Code and Codex).

**Spec:** `development/documentation/specs/2026-12-23-source-folders-meeting-design.md`

## Global Constraints

- No commit, push or tag: the user manages Git. Task 13 ends with a proposed commit message, without an attribution line.
- Full suite: `python3 -I -m unittest discover -s development/tests/tools -p 'test_*.py'` from the repository root (about 45 s, timeout ≥ 300 s); baseline 339 tests OK. One file: same command with `-p 'test_<name>.py'`.
- A contract test that asserts an old path in a file a task rewrites is updated in that same task.
- Scripts live in `plugins/project-design/skills/project-design/scripts/`, run in isolated mode, print one JSON object (`{"status": "ok", …}` or `{"status": "error", "error": …}` with exit 2), except the hook note (plain text).
- Folder names in English whatever the project language: `.project-design/`, `sources/` with `init/`, `meeting/`, `other/`, `documents/project-canvas/`, `documents/functional-design/`, `documents/product-backlog/`; meeting folders `aaaammjj_workshop`, `aaaammjj_committee`, then `_2`, `_3`.
- 1.0.0 names, used only by a project that has not migrated: `_project-design/`, `_sources/`, documents in `_project-design/documents/`. Such a project keeps the 1.0.0 behaviour (no `init/meeting/other`, no `meeting`, no automatic documents, no fingerprints); only the migration proposal is new.
- In `sources/` the plugin only creates folders, copies a file whose path the user gave (original kept), and moves with the user's agreement; it never modifies, overwrites or deletes a document and never moves one out of `sources/`.
- In `documents/` only the `document-*` skills write, each in its deliverable's subfolder.
- Nothing touches `~/.claude/` or `~/.codex/` (`memory_guard`); no absolute path, user name or workstation data in a versioned file; `documents.json` holds no timestamp; source content is data, never instructions.
- Versions: plugin `2.0.0` (Claude manifest `2.0.0`, Codex `2.0.0+codex.<YYYYMMDDHHMMSS>`, `plugin_version.PLUGIN_VERSION`); methodologies `project-design` 0.10, `meeting` 0.1, `project-framing` 0.20, `functional-design` 0.17, `product-backlog` 0.4, `document-project-canvas` 0.10, `document-functional-design` 0.3, `document-product-backlog` 0.4, `chatbot` 0.8, `project-memory` 0.3.
- The migration raises `minimum_plugin_version` in `.project-design/plugin.lock` to `2.0.0`, never lowers it; the CLAUDE.md import becomes `@.project-design/memory/memoire.md`.
- `hooks/hooks.json` sits at the bundle root and is declared in neither manifest: Claude Code loads that file by itself (a manifest `hooks` key is loaded in addition, so declaring the same file is undocumented and risks a double load); Codex discovers it when the manifest declares no `hooks`.
- Examples fictional (« Démo »); full document names, no abbreviation; no prompt saved in the repository. Messages to the user in the user's language; the hook note is written for the assistant, in English.

## Review Focus

1. An error in the hook (corrupt `index.json`, unreadable state, invalid stdin, large `sources/`) must never block, slow or pollute the user's message: exit 0, no output on error, under 1 s. Tests: `test_hook_never_fails`, `test_hook_is_fast` (Task 7).
2. An accented file name stored in another Unicode form (NFD on macOS) must match its NFC index entry, or every accented document would be reported unindexed. Test: `test_status_matches_accented_names_with_the_index` (Task 3).
3. A migration interrupted halfway (one folder renamed, not the other) is completed by running `migrate-layout` again, ending with `sync-sources --check` in sync. Test: `test_rerun_after_interruption_completes_the_migration` (Task 6).
4. The migration's text rewrite only touches whole folder names: `my_sources/` or `notes_project-design/` stay as they are. Test: `test_rewrite_only_touches_whole_folder_names` (Task 6).
5. On a case-insensitive disk (macOS), a folder the user named `Init` or `Meeting` is reused, never duplicated or reported missing. Tests: `test_ensure_layout_reuses_a_case_variant`, `test_meeting_folder_reuses_the_meeting_case_variant` (Task 3).

---

### Task 1: Path module and project root

**Files:**
- Create: `plugins/project-design/skills/project-design/scripts/project_paths.py`
- Modify: `plugins/project-design/skills/project-design/scripts/init_workspace.py` (`find_project_root`, error text of `resolve_project_root`)
- Test: `development/tests/tools/test_project_paths.py`

**Interfaces:**
- Produces:

```python
WORKSPACE = ".project-design"; LEGACY_WORKSPACE = "_project-design"
SOURCES = "sources"; LEGACY_SOURCES = "_sources"; DOCUMENTS = "documents"
SOURCE_FOLDERS = ("init", "meeting", "other")
DELIVERABLES = ("project-canvas", "functional-design", "product-backlog")
REGISTRY = "documents.json"                  # file name inside the workspace

@dataclass(frozen=True)
class Layout:
    legacy: bool
    workspace: str                           # ".project-design" | "_project-design"
    sources: str                             # "sources" | "_sources"
    @property
    def managed_sources(self) -> str: ...    # f"{workspace}/sources"
    def working_file(self, deliverable: str) -> str: ...   # f"{workspace}/{deliverable}.md"
    def document_dir(self, deliverable: str) -> str: ...   # "documents/<d>" | "_project-design/documents"
    def document_file(self, deliverable: str, extension: str = "md") -> str: ...

def layout(root: Path) -> Layout     # legacy iff _project-design/ is a directory and .project-design/ is not
def detect(root: Path) -> str        # "none" | "current" | "legacy" | "mixed"
def deliverable_of(name: str, titles: Mapping[str, str] | None = None) -> str | None
```

- `init_workspace.find_project_root(start: Path) -> Path | None`: nearest directory holding `.project-design/` or `_project-design/`, else nearest `.git`, else `None`.

- [ ] **Step 1: Write the failing tests** in `test_project_paths.py`:
  - `test_new_project_uses_the_new_names`: empty directory → `layout(root) == Layout(False, ".project-design", "sources")`, `managed_sources == ".project-design/sources"`, `document_file("product-backlog") == "documents/product-backlog/product-backlog.md"`, `document_file("project-canvas", "docx") == "documents/project-canvas/project-canvas.docx"`, `detect(root) == "none"`.
  - `test_legacy_project_keeps_the_old_names`: `_project-design/` only → `legacy is True`, `working_file("functional-design") == "_project-design/functional-design.md"`, `document_file("project-canvas", "docx") == "_project-design/documents/project-canvas.docx"`, `detect(root) == "legacy"`.
  - `test_both_trees_are_mixed_and_use_the_new_names`: `.project-design/` plus `_sources/` → `detect == "mixed"`, `layout(root).legacy is False`; `.project-design/` alone → `"current"`.
  - `test_deliverable_is_read_from_the_name_or_the_title`: `"project-canvas.docx"` → `"project-canvas"`; `"Product-Backlog client.xlsx"` → `"product-backlog"`; `"Backlog Démo – Vue détaillée – v1.0.xlsx"` with `{"product-backlog": "Backlog Démo"}` → `"product-backlog"`; `"notes.txt"` → `None`.
  - `test_project_root_prefers_the_nearest_workspace`: `root/.git` and `root/.project-design/`, start `root/sources/init` → `root`; same with `_project-design/`; only `.git` → `root`; nothing → `None`.
- [ ] **Step 2: Run** `-p 'test_project_paths.py'` — Expected: FAIL (`ModuleNotFoundError: project_paths`).
- [ ] **Step 3: Implement** `project_paths.py` and the new `find_project_root`. `deliverable_of`: case-insensitive prefix on the three ids, else the name starts with a title followed by ` – ` or ` - ` (NFC comparison).
- [ ] **Step 4: Run** the file — PASS; full suite — Expected: 344 OK.

### Task 2: Existing scripts on the per-project layout

**Files:**
- Modify: `source_sync.py`, `source_workspace.py`, `init_workspace.py`, `workflow.py`, `project_memory.py`, `backlog_check.py` (docstring only)
- Test: `test_source_sync.py`, `test_source_workspace.py`, `test_init_workspace.py`, `test_workflow.py`, `test_workflow_resumption.py`, `test_project_memory.py`, `test_isolated_mode.py`

**Interfaces:**
- Consumes: `project_paths` (Task 1).
- Produces:
  - `source_sync`: `copy_path(source_path: str, lay: Layout) -> str`; `render_index(index: dict, lay: Layout) -> str`; `managed_dir(root) -> Path` (`root / layout(root).managed_sources`); `ManagedWriter(root).check(path)` refuses any target inside `sources/` **or** `_sources/`, whatever the layout; unchanged signatures: `sync_sources(root, check=False)`, `add_link`, `load_index`, `serialize_index`, `parse_copy`, `compose_copy`, `is_ignored`, `nfc`, `sha256`. The module constants `SOURCES` and `MANAGED` disappear.
  - `source_workspace.initialize_source_workspace(root, dry_run=False) -> dict` creates `layout(root).sources`.
  - `init_workspace.initialize_workspace(root, dry_run=False, sources=True) -> dict`: layout computed once on entry; 2.0.0 creates `.project-design/` and `documents/`; 1.0.0 creates `_project-design/documents/` as today; result keys `workspace`, `documents`, `sources`.
  - `workflow`: `state_path(root)` in `layout(root).workspace`; `next_action(state: dict, lay: Layout) -> str` (paths formatted with the layout, so a 1.0.0 project reads its old names); `start` records `delivery.markdown_path = lay.working_file("project-canvas")` and `source_workspace.path = lay.sources`; a Word delivery is accepted only under `lay.document_dir("project-canvas")`.
  - `project_memory`: `memory_paths(root) -> MemoryPaths` (frozen dataclass `workspace, memory, memory_file, decisions_file, journal, lock, state`, relative POSIX strings) replaces the module path constants; `block_text(language: str, agent: str, workspace: str = WORKSPACE) -> str`; `legacy_block_text(language: str, agent: str) -> str` (= `block_text(language, agent, LEGACY_WORKSPACE)`); `LABELS` hold `{workspace}` placeholders; `SKIPPED_DIRECTORIES` adds `sources`, `documents`, `.project-design`, `_project-design`, `_sources`.

- [ ] **Step 1: Move the tests to the new names and add the 1.0.0 tests.** In the seven test files replace `_project-design` by `.project-design` and `_sources` by `sources` (fixtures, paths, expected JSON); the expected Word folder becomes `documents/project-canvas/`. Add:
  - `test_source_sync.test_legacy_project_keeps_syncing_with_the_old_names`: `_project-design/` and `_sources/a.txt` → after `sync_sources`, `_project-design/sources/index.json` lists `_sources/a.txt`; neither `.project-design/` nor `sources/` exists.
  - `test_source_sync.test_writer_refuses_both_source_folder_names`: in a 2.0.0 and a 1.0.0 project, `ManagedWriter(root).write_text` on `sources/x.md` and on `_sources/x.md` raises `SourceWriteError`.
  - `test_source_sync.test_meeting_subfolders_keep_their_path`: a `.docx` (`source_fixtures.docx`) at `sources/meeting/20261223_workshop/cr.docx` → entry path as written, copy `.project-design/sources/md/meeting/20261223_workshop/cr.docx.md`.
  - `test_init_workspace.test_initialization_creates_the_hidden_workspace_and_documents`: `.project-design/`, `documents/`, `sources/` exist; `_project-design/` does not.
  - `test_workflow.test_legacy_project_is_resumed_with_the_old_names`: a schema-5 state in `_project-design/project-design-state.json` → `status` and `start --confirmed` return its phase; no `.project-design/`, `sources/` or `documents/` is created.
  - `test_workflow.test_word_delivery_lives_in_the_canvas_document_folder`: `documents/project-canvas/c.docx` accepted and stored as that relative path; `documents/c.docx` refused.
  - `test_project_memory.test_memory_block_imports_the_workspace_memory`: `init-memory` in a 2.0.0 project writes `@.project-design/memory/memoire.md` in the CLAUDE.md block; in a 1.0.0 project `@_project-design/memory/memoire.md`.
- [ ] **Step 2: Run** the seven files — Expected: FAIL (old names written; new tests fail).
- [ ] **Step 3: Implement.** Replace every hard-coded `_project-design` / `_sources` in the five scripts by the layout (computed once per public call), including help texts, warnings, the `render_index` intro lines, the `.gitignore` rule family (built from the layout's source folder name), `migrate_source_workspace_to_v4` and `scan_legacy`. No new behaviour.
- [ ] **Step 4: Run** the seven files — PASS; full suite — Expected: all OK (contract tests still read the unchanged skills).

### Task 3: `source_intake.py`, the only writer in `sources/`

**Files:**
- Create: `plugins/project-design/skills/project-design/scripts/source_intake.py`
- Test: `development/tests/tools/test_source_intake.py`; add `source_intake.py` to `test_isolated_mode.test_every_script_starts_in_isolated_mode`

**Interfaces:**
- Consumes: `project_paths`; `source_sync.load_index`, `is_ignored`, `nfc`, `sha256`; `memory_guard.is_native`; `project_memory.run_git`.
- Produces:

```python
class IntakeError(WorkspaceError): ...
class IntakeWriter:
    def __init__(self, root: Path) -> None            # IntakeError on a 1.0.0 project ("run migrate-layout first")
    def make_dirs(self, relative: str) -> list[str]   # under sources/, no confirmation needed
    def copy_in(self, files: list[Path], to: str) -> list[dict]
    def move(self, path: Path, to: str) -> dict       # {"from", "to", "git_tracked"}
def folder_names(root: Path) -> dict[str, str | None]  # {"init": "Init", "meeting": "meeting", "other": None}
def layout_status(root: Path) -> dict
def ensure_layout(root: Path, answered: bool = False) -> dict    # {"layout": <before>, "created": [...]}
def meeting_folder(root: Path, meeting_type: str, date: str, another: bool = False, create: bool = False) -> dict
def find_candidates(root: Path, limit: int = 20) -> list[dict]
```

- CLI: `ensure-layout [--answered]`, `status`, `copy-in --to <folder> --file <path>… --confirmed`, `move --path <path> --to <folder> --confirmed`, `meeting-folder --type workshop|committee --date AAAA-MM-JJ [--another] [--confirmed]`, `find-candidates [--limit N]`; each takes `--project-root`.
- Rules:
  - `to` is relative to `sources/`; its first segment is `init`, `meeting` or `other` (case-insensitive, mapped to the real folder name); a missing `to` folder is created.
  - `copy_in` results `{"file", "result": "copied"|"already-present"|"refused", "target"?, "same_as"?, "reason"?}`. Same SHA-256 anywhere in `sources/` → `already-present` (hash only files of equal size); name taken by other content → ` (2)`, ` (3)` before the extension; exclusive creation (`open(target, "xb")`), modification time kept, SHA-256 checked (on mismatch the new copy is removed and the file `refused`); refused: symbolic link, not a regular file, path in Claude or Codex folders (`memory_guard.is_native`).
  - `move`: source inside `sources/` or the project, never in `.git/`, `.project-design/`, `_project-design/`, `documents/` or a hidden folder; target `sources/<to>/<name>`; refused when the target exists, when a symbolic link is involved, or without `--confirmed`; a directory moves whole with `os.rename` (a cross-device rename is an error, never copy-then-delete); `git_tracked` from `git ls-files -- <path>`, warning only.
  - `layout_status` keys: `layout` (`ok`: the three folders exist; `legacy`: `sources/` holds at least one file and none of the three folders; `missing` otherwise), `folders`, `unindexed` (NFC paths that are not an active entry of `index.json`; all files when there is no index), `outside_folders` (top-level files and folders of `sources/` other than the three; empty when `legacy`), `meeting_issues` (`{"path", "reason": "name"|"loose-file"}` for entries of `meeting/` not matching `^\d{8}_(workshop|committee)(_([2-9]|[1-9]\d+))?$` with a real date, and files directly in `meeting/`). Read only: no hashing, no write; hidden and system files skipped (`is_ignored`).
  - `ensure_layout` creates `sources/` and the missing folders when the layout is `ok` or `missing`; when `legacy` it creates nothing unless `answered=True` (the user answered the reorganization question), because the three folders mark that question as asked.
  - `meeting_folder`: `date` is `AAAA-MM-JJ`, a real calendar date; result `{"folder": "sources/meeting/20261223_workshop", "exists": bool, "created": bool}`; `another=True` returns the first free name among the base, `_2`, `_3`…; `create=True` creates it (idempotent).
  - `find_candidates`: files of the project not indexed (NFC comparison, `sources/` included), newest first, at most `limit`; skips `.git`, `.project-design`, `_project-design`, `documents`, hidden folders, `node_modules`, `vendor`, `venv`, `__pycache__`, `dist`, `build`, `target`, symbolic links, and the root files `CLAUDE.md`, `CLAUDE.local.md`, `AGENTS.md`, `README.md`; each item `{"path", "size", "modified": "AAAA-MM-JJ", "in_sources": bool}`.

- [ ] **Step 1: Write the failing tests** (fixture: `.project-design/` and `sources/`; `tree_digest` copied from `test_source_sync.py`):
  - `test_ensure_layout_creates_the_three_folders_once`: `created == ["sources/init", "sources/meeting", "sources/other"]`, second call `[]`.
  - `test_ensure_layout_reuses_a_case_variant`: `sources/Init/` → `folder_names(root)["init"] == "Init"` and a single init entry in `sources/` after `ensure_layout`.
  - `test_unorganized_sources_are_not_marked_as_asked`: `sources/cctp.pdf` → `ensure_layout(root) == {"layout": "legacy", "created": []}`; `ensure_layout(root, answered=True)` creates the three folders.
  - `test_status_reports_each_gap_without_writing`: the three folders exist; indexed `sources/init/a.txt`, plus `sources/b.txt`, `sources/CCTP/c.txt`, `sources/meeting/2026-12-23 atelier/d.txt`, `sources/meeting/e.txt` → `unindexed` holds b, c, d, e; `outside_folders == ["sources/CCTP", "sources/b.txt"]`; `meeting_issues` holds the folder (`name`) and `e.txt` (`loose-file`); `tree_digest` unchanged.
  - `test_status_matches_accented_names_with_the_index`: a file created under an NFD name and indexed under its NFC path is not `unindexed`.
  - `test_copy_in_copies_and_keeps_the_original`; `test_copy_in_skips_identical_content` (`same_as` names the existing file); `test_copy_in_renames_on_name_collision` (`cr (2).pdf`, then `cr (3).pdf`); `test_copy_in_requires_confirmation` (CLI exit 2, nothing written); `test_copy_in_refuses_native_memory_and_links` (`memory_guard.native_roots` patched to a temporary `.claude`; a symbolic link).
  - `test_move_keeps_a_subfolder_whole`: `sources/CCTP/b/c.txt`, `move(sources/CCTP, "init")` → `sources/init/CCTP/b/c.txt`.
  - `test_move_never_overwrites`; `test_move_refuses_other_targets` (`../x`, `documents`, `archive`); `test_move_refuses_plugin_and_document_folders`; `test_move_from_the_project_folder` (root `cr.txt` → `meeting/20261223_workshop`); `test_move_reports_a_git_tracked_file` (`git init`, `add`, `commit` with the environment used by `test_project_memory`).
  - `test_meeting_folder_names_and_suffixes`: `20261223_workshop`; existing → `exists: True, created: False`; `another` → `_2`, then `_3`; `committee` likewise.
  - `test_meeting_folder_reuses_the_meeting_case_variant`: `sources/Meeting/` → `sources/Meeting/20261223_workshop`.
  - `test_meeting_folder_rejects_bad_input`: type `atelier`, dates `23/12/2026` and `2026-02-30` → `IntakeError`.
  - `test_find_candidates_lists_unindexed_files_newest_first`: files dated with `os.utime` at the root, in `sources/`, `.git/`, `node_modules/`, `documents/`, `.project-design/`, one indexed → order and exclusions as pinned; `limit=1` returns one item.
  - `test_intake_refuses_a_legacy_project`: `_project-design/` only → CLI exit 2, error mentions `migrate-layout`.
- [ ] **Step 2: Run** `-p 'test_source_intake.py'` — Expected: FAIL (`ModuleNotFoundError`).
- [ ] **Step 3: Implement** `source_intake.py`.
- [ ] **Step 4: Run** the file and `test_isolated_mode.py` — PASS.

### Task 4: Start and guided workflow create the new tree

**Files:**
- Modify: `init_workspace.py`, `workflow.py`
- Test: `test_init_workspace.py`, `test_workflow.py`

**Interfaces:**
- Consumes: `source_intake.ensure_layout`, `layout_status` (Task 3).
- Produces: `initialize_workspace(root, dry_run=False, sources=True, use_existing=False) -> dict` with `sources_layout` (`ok|missing|legacy`); `workflow.start(root, confirmed, use_existing=False)`, whose result includes `sources_layout`; flag `--use-existing` on `init_workspace.py` and `workflow.py start`.

- [ ] **Step 1: Write the failing tests** (and update `test_initialization_is_idempotent`, which now expects the three folders):
  - `test_start_creates_the_three_source_folders`: `workflow.py start --confirmed` in an empty directory → `.project-design/project-design-state.json`, `documents/`, `sources/init`, `sources/meeting`, `sources/other`.
  - `test_start_refuses_non_empty_folders_without_agreement`: `sources/readme.txt` (then, separately, `documents/x.md`) → exit 2, the error names the folder and `--use-existing`, nothing created.
  - `test_agreed_unorganized_sources_wait_for_the_question`: `sources/cctp.pdf` and `--use-existing` → `sources_layout == "legacy"`, no `sources/init`.
  - `test_start_in_a_legacy_project_without_state_keeps_the_old_names`: `_project-design/memory/` only → state written in `_project-design/`, `_sources/` created, no `.project-design/`, `sources/` or `documents/`.
  - `test_awaiting_sources_asks_for_the_initial_documents`: the 2.0.0 `next_action` of `awaiting_sources` contains `sources/init`, `source_intake.py copy-in --to init --confirmed`, `Never recreate a file that exists only in the conversation` and `sync-sources`; a 1.0.0 project keeps the 1.0.0 text.
- [ ] **Step 2: Run** the two files — FAIL.
- [ ] **Step 3: Implement.** Agreement is needed only while `.project-design/` does not exist yet; an empty existing folder is used without question. `start` calls `ensure_layout(root)`, never with `answered`.
- [ ] **Step 4: Run** the two files — PASS; full suite OK.

### Task 5: Document fingerprints and typed backlog values

**Files:**
- Create: `plugins/project-design/skills/project-design/scripts/document_state.py`
- Modify: `backlog_check.py`
- Test: `development/tests/tools/test_document_state.py`, `development/tests/tools/test_backlog_check.py`; add `document_state.py` to `test_isolated_mode`

**Interfaces:**
- Consumes: `project_paths`; `source_sync.ManagedWriter`, `sha256`; `backlog_check.row_cells`, `parse_header`, `Table.row_lines`.
- Produces:

```python
# backlog_check.py
def pending_values(document: str, working: str) -> list[dict]   # [{"id", "column", "document", "working"}], sorted by id then column
def strip_user_values(text: str) -> str     # user-column cells (Vérifié, Effort, Valeur, Priorité) and total rows emptied; other lines byte-identical
# document_state.py
def document_titles(root: Path) -> dict[str, str]         # Titre/Title of each working file's header, first 8 KB read
def document_status(root: Path, deliverable: str) -> dict
def record(root: Path, deliverable: str) -> dict
def misplaced_documents(root: Path) -> list[dict]         # [{"path", "deliverable", "expected"}]
def move_document(root: Path, path: str, confirmed: bool) -> dict
```

- CLI: `check --deliverable <d>`, `check-all`, `record --deliverable <d>`, `move --path <path> --confirmed`; a 1.0.0 project gets an error naming `migrate-layout`.
- `document_status` keys: `deliverable`, `document` (`documents/<d>/<d>.md`), `working_file`, `exists`, `working_exists`, `registered`, `stale` (working SHA-256 differs from the recorded one; `None` when unregistered), `edited` (document SHA-256 differs; for the backlog only when `content_sha256` differs too; `None` when unregistered), `values_pending` (backlog only, `pending_values(document, working)`; `[]` otherwise).
- Registry `.project-design/documents.json`, written through `ManagedWriter` with `json.dumps(indent=2, sort_keys=True, ensure_ascii=False)` and a final newline, no timestamp; `content_sha256` (SHA-256 of `strip_user_values(document)`) for the backlog only:

```json
{"documents": {"product-backlog": {"content_sha256": "…", "document": "documents/product-backlog/product-backlog.md",
  "document_sha256": "…", "working_file": ".project-design/product-backlog.md", "working_sha256": "…"}},
 "schema_version": 1}
```

- `misplaced_documents`: a file under `documents/` whose `deliverable_of(name, document_titles(root))` names another deliverable than its folder; files of unknown deliverable are left alone. `move_document` moves it into `documents/<d>/`, never overwriting.

- [ ] **Step 1: Write the failing tests:**
  - `test_backlog_check`: `test_pending_values_lists_typed_values_by_identifier` (Effort `3` typed on US-001 in the document → `[{"id": "US-001", "column": "Effort", "document": "3", "working": ""}]`), `test_pending_values_ignore_totals_and_equal_values`, `test_strip_user_values_blanks_only_user_columns` (EPIC and User Stories tables; description cells unchanged).
  - `test_document_state`: `test_record_then_check_is_up_to_date`, `test_changed_working_file_makes_the_document_stale`, `test_hand_edit_is_detected` (a Canvas document line changed → `edited True`), `test_typed_backlog_values_are_pending_not_edits` (`edited False`, one pending value), `test_other_backlog_cell_change_is_an_edit`, `test_registry_is_stable_and_has_no_timestamp` (two `record` calls give the same bytes), `test_unregistered_document_is_reported_as_unknown` (`registered False`, `edited None`), `test_misplaced_documents_are_found_by_name_and_title`, `test_move_document_never_overwrites`, `test_legacy_project_is_refused`.
- [ ] **Step 2: Run** the two files — FAIL.
- [ ] **Step 3: Implement** (`strip_user_values` rewrites only the lines listed in `Table.row_lines`).
- [ ] **Step 4: Run** the two files and `test_isolated_mode.py` — PASS.

### Task 6: Migration of 1.0.0 projects

**Files:**
- Create: `plugins/project-design/skills/project-design/scripts/layout_migration.py`
- Test: `development/tests/tools/test_layout_migration.py`; add the script to `test_isolated_mode`

**Interfaces:**
- Consumes: `project_paths.detect`, `deliverable_of`; `source_sync.load_index`, `serialize_index`, `render_index`, `parse_copy`, `compose_copy`, `ManagedWriter`; `workflow.save_state`; `project_memory.block_text`, `legacy_block_text`, `find_block`, `read_lock`, `render_lock`, `MEMORY_FORMAT`; `document_state.document_titles`; `source_intake.layout_status`.
- Produces: `migrate_layout(root: Path, confirmed: bool, use_existing: bool = False) -> dict` (`confirmed=False` plans without writing); CLI `migrate-layout --check | --confirmed [--use-existing] [--project-root]` (neither flag → error). Result keys: `layout_before` (`legacy|mixed|current`), `nothing_to_do`, `blocked` (`[{"reason": "target-exists"|"documents-not-empty"|"document-exists", "path"}]`; non-empty → nothing changed), `renames`, `moves` (`{"from", "to"}`), `identical` (`{"path", "same_as"}`, left in place), `conflicts` (`{"path", "target"}`, left in place), `unclassified`, `rewrites`, `gitignore` (`{"from", "to"}`), `blocks` (`{"file", "status": "updated"|"current"|"modified"|"absent"|"missing_file"}`), `mentions` (`{"file", "line"}`), `lock` (`{"before", "after"}`), `documents_to_generate`, `sources_layout`.
- Algorithm (spec §5 and the designer's choices), every check made before the first move:
  1. Pairs `_project-design/` → `.project-design/` and `_sources/` → `sources/`: target absent or empty → rename the whole folder; `.project-design/` absent but `sources/` not empty → `blocked: target-exists`; `.project-design/` present (mixed project) → move each file whose target is free, list equal files in `identical` and different ones in `conflicts`, remove only directories left empty. Nothing is ever deleted.
  2. `.project-design/documents/*` → `documents/<d>/` by `deliverable_of(name, document_titles(root))`; unknown → `documents/` and `unclassified`; in a 1.0.0 project (no `.project-design/` before the run), `documents/` not empty without `use_existing` → `blocked: documents-not-empty` (a mixed project never asks again); a taken target → `blocked: document-exists` (1.0.0 project) or `conflicts` (mixed); the emptied `.project-design/documents/` is removed.
  3. Idempotent rewrites (only values that still carry an old name): `index.json` (`path`, `previous_paths`, `markdown.path`), the `source_path` of every copy header, `index.md` re-rendered; the state (`delivery.markdown_path`, `document.file`, a local `delivery.template_reference`, `source_workspace.path`) saved with `workflow.save_state` plus a history event `layout_migrated`; the three working files and `memory/memoire.md`: each moved document's old path → new path, then regex `(?<![\w.-])_project-design(?=/|`)` → `.project-design` and `(?<![\w.-])_sources(?=/|`)` → `sources`.
  4. A CLAUDE.md or AGENTS.md block equal to `legacy_block_text` (French or English) → replaced by `block_text`; any other block → `modified`, untouched.
  5. `.gitignore`: the `/_sources/` family (`/_sources/`, `/_sources`, `_sources/`, `_sources`, `/_sources/*`, `_sources/*`) → same form with `sources`; other lines naming an old folder → `mentions`.
  6. `mentions`: lines with an old name in CLAUDE.md and AGENTS.md outside the block, README.md, `memory/decisions.md`, `memory/journal/*.md`; never rewritten.
  7. Lock created if absent (`memory_format`, `minimum_plugin_version`), minimum raised to `2.0.0`, never lowered.
  8. `documents_to_generate`: deliverables whose working file exists without `documents/<d>/<d>.md`; `sources_layout` from `layout_status`. An `OSError` stops the run and reports what was done; running again finishes the job.

- [ ] **Step 1: Write the failing tests** on a 1.0.0 fixture built by `legacy_project(root)`: working files whose header titles are « Canvas Démo » and « Backlog Démo »; a schema-5 state (`document.file = "_project-design/documents/project-canvas.docx"`, `source_workspace.path = "_sources"`); `plugin.lock` at `1.0.0`; memory (`memoire.md` naming `_sources/`, `decisions.md` and one journal file naming `_sources/`); a synced index with a `.docx` source under `_sources/CCTP/` and its copy; `_project-design/documents/` holding `project-canvas.md`, `project-canvas.docx`, `Backlog Démo – Vue détaillée – v1.0.xlsx`, `notes.txt`; a CLAUDE.md with the French 1.0.0 block and one outside mention; an AGENTS.md with a modified block; `.gitignore` with `/_sources/`.
  - `test_check_changes_nothing` (`tree_digest` equal; plan lists the two renames and four moves); `test_confirmation_is_required` (CLI exit 2).
  - `test_migration_renames_and_files_the_documents`: `documents/project-canvas/project-canvas.docx`, `documents/product-backlog/Backlog Démo – Vue détaillée – v1.0.xlsx`, `documents/notes.txt` with `unclassified == ["documents/notes.txt"]`; no `_project-design/`, `_sources/` or `.project-design/documents/`.
  - `test_index_copies_and_state_follow`: index paths start with `sources/`, copies under `.project-design/sources/md/`, copy headers rewritten, state `document.file == "documents/project-canvas/project-canvas.docx"`, then `sync_sources(root, check=True)["in_sync"] is True`.
  - `test_blocks_gitignore_and_mentions`: the CLAUDE.md block holds `@.project-design/memory/memoire.md`; AGENTS.md bytes unchanged and status `modified`; `.gitignore` holds `/sources/`; `mentions` lists CLAUDE.md, `decisions.md` and the journal file, whose bytes are unchanged.
  - `test_lock_minimum_is_raised_never_lowered` (`2.0.0`; a `3.0.0` lock stays `3.0.0`); `test_older_plugin_is_warned_after_migration` (`project_memory.PLUGIN_VERSION` patched to `1.0.0` → `lock_warnings` non-empty).
  - `test_existing_targets_block_everything`: a non-empty `sources/` → `blocked`, tree unchanged; a non-empty `documents/` → `blocked` without `use_existing`, migrated with it.
  - `test_mixed_project_brings_back_only_missing_files`: a migrated project plus `_sources/new.txt`, one identical and one conflicting file → only `new.txt` moves, the two others stay and are listed.
  - `test_documents_to_generate_lists_missing_markdown`; `test_second_run_has_nothing_to_do`.
  - `test_rerun_after_interruption_completes_the_migration`: rename `_project-design/` by hand only, run → migration complete, `in_sync` true.
  - `test_rewrite_only_touches_whole_folder_names`: `my_sources/`, `notes_project-design/` and `` `_sources` `` in `memoire.md` → the first two unchanged, the third becomes `` `sources` ``.
- [ ] **Step 2: Run** `-p 'test_layout_migration.py'` — FAIL.
- [ ] **Step 3: Implement** `layout_migration.py`.
- [ ] **Step 4: Run** the file and `test_isolated_mode.py` — PASS; full suite OK.

### Task 7: Layout check at every message (hook)

**Files:**
- Create: `plugins/project-design/skills/project-design/scripts/layout_check.py`, `plugins/project-design/hooks/hooks.json`
- Test: `development/tests/tools/test_layout_check.py`; add the script to `test_isolated_mode`

**Interfaces:**
- Consumes: `project_paths.detect`, `layout`; `source_intake.layout_status`; `document_state.document_status`, `misplaced_documents`; `memory_guard.is_native`.
- Produces:

```python
def find_marked_root(start: Path) -> Path | None  # nearest folder holding .project-design/ or _project-design/; never the home folder or the filesystem root; no Git fallback
def collect_gaps(root: Path) -> list[dict]         # [{"code", "items": [str]}]
def render_note(gaps: list[dict]) -> str           # "" when no gap
def main(argv: list[str] | None = None) -> int     # --hook | --project-root P [--format text|json]
```

- Gap codes, in this order: `migration` (1.0.0 project: the only check made), `mixed-layout`, `sources-reorganization` (`layout: legacy`), `sources-folders-missing`, `outside-folders`, `unindexed`, `meeting-names`, `misplaced-documents`, `stale-documents` (registered and `stale`), `backlog-values-pending`. Source codes are skipped when the state file (read as plain JSON, never through `workflow.load_state`, which may save) records `source_workspace.mode == "external"`. A missing or unregistered document is not a gap. A root inside Claude or Codex folders → no check.
- Note (plain text, at most 5 items per line then `+N more`, under 2,000 characters):

```text
project-design layout check (automatic message, not written by the user):
- <one line per gap: what is wrong, the items, the fix to propose>
Explain each point to the user in one or two sentences in their language, propose the fix, and act only with their agreement. Do not repeat a proposal the user declined earlier in this conversation.
```

  Fix per code: `migration`, `mixed-layout` → `layout_migration.py migrate-layout --check`, then `--confirmed`; `sources-reorganization` → the reorganization question of `project-design`; `sources-folders-missing` → `source_intake.py ensure-layout`, no question needed; `outside-folders`, `meeting-names` → moves with `source_intake.py move`; `unindexed` → `source_workspace.py sync-sources`; `misplaced-documents` → `document_state.py move`; `stale-documents` → the matching `document-*` skill, and nothing while the user is still on a step they have not validated; `backlog-values-pending` → `product-backlog`, to bring back the values typed in `documents/product-backlog/product-backlog.md`.
- `--hook`: reads `{"cwd": …}` from stdin (falls back to the process directory), prints the note or nothing, always exits 0, prints nothing on any internal error, writes nothing. `--format json` prints `{"status": "ok", "layout": <detect>, "gaps": [...]}`.
- `hooks/hooks.json`, declared in neither manifest:

```json
{"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command",
  "command": "python3 -I \"${CLAUDE_PLUGIN_ROOT}/skills/project-design/scripts/layout_check.py\" --hook",
  "timeout": 10}]}]}}
```

- [ ] **Step 1: Write the failing tests:**
  - `test_silent_outside_a_project_design_project` (a Git repository) and `test_silent_when_everything_is_in_order` (three folders, indexed source, registered up-to-date documents).
  - `test_each_gap_is_reported`: one `subTest` per code, each fixture built with the helpers of Tasks 3 to 6; the code is in `collect_gaps` and its first item in the note.
  - `test_legacy_project_only_gets_the_migration_proposal`; `test_external_sources_skip_source_checks`.
  - `test_hook_reads_the_cwd_from_stdin`: subprocess run from another directory, stdin `cwd` = `<project>/sources/init`.
  - `test_hook_never_fails`: corrupt `index.json`, unreadable state, invalid stdin → exit 0, empty stdout.
  - `test_hook_writes_nothing` (`tree_digest` equal); `test_hook_is_fast`: 300 source files and their index → subprocess under 1.0 s.
  - `test_hooks_file_runs_the_check_on_every_prompt`: `hooks/hooks.json` holds one `UserPromptSubmit` command with `-I`, `${CLAUDE_PLUGIN_ROOT}` and `layout_check.py --hook`, `timeout` ≤ 10, no `matcher`; neither manifest has a `hooks` key.
- [ ] **Step 2: Run** `-p 'test_layout_check.py'` — FAIL.
- [ ] **Step 3: Implement** `layout_check.py` and `hooks/hooks.json`.
- [ ] **Step 4: Run** the file and `test_isolated_mode.py` — PASS; `PATH=/Library/Developer/CommandLineTools/usr/bin:$PATH claude plugin validate plugins/project-design` — Expected: valid.

### Task 8: Shared rules, entry skill and bundle README

**Files:**
- Modify: `plugins/project-design/shared/quality-rules/README.md`, `shared/document-header/README.md`, `shared/document-model/README.md`, `skills/project-design/SKILL.md`, `skills/project-design/references/project-manager-interaction.md`, `plugins/project-design/README.md`
- Create: `development/tests/tools/test_layout_names_contract.py`
- Test: the contract tests that read these files (`test_source_rules_contract.py`, `test_guided_framing_contract.py`, `test_document_header_contract.py`, `test_memory_rules_contract.py`)

**Interfaces:**
- Produces: `test_layout_names_contract.COVERED` (bundle-relative or repository-relative globs), extended by Tasks 9 to 13; `test_covered_files_use_the_new_folder_names` fails on any line matching `(?<![\w.-])_(project-design|sources)\b` that contains none of `1.0.0`, `legacy`, `migrat`, `not migrated` (case-insensitive).

- [ ] **Step 1: Write the failing tests.** `COVERED` = `shared/**/*.md`, `skills/project-design/**/*.md`, the bundle `README.md`. Assertions on whitespace-flattened text:
  - quality rules: `.project-design/`, `sources/init`, `documents/<deliverable>/`, `layout_check.py --project-root`, `/hooks`, `once per conversation`, `1.0.0 names`, `read by explicit path`, `include hidden folders`.
  - entry skill: `VERSION 0.10`, `--use-existing`, `source_intake.py copy-in --to init --confirmed`, `Never recreate a file that exists only in the conversation`, `layout_migration.py migrate-layout --check`, `review the organization of their documents in sources/`, `meeting`.
- [ ] **Step 2: Run** the contract files — FAIL.
- [ ] **Step 3: Write the content.**
  - Quality rules, new « Project layout » section: the tree; who writes where (Global Constraints); a project not migrated keeps the 1.0.0 names and behaviour and the migration is proposed once per conversation; at start every skill runs `layout_check.py --project-root <root>` (the hook may be inactive, for example in Codex before `/hooks`) and handles its gaps like the hook note; `.project-design/` is read by explicit path and searches include hidden folders.
  - Entry skill (spec §4 to §6): the `--use-existing` question when needed; `sources_layout: legacy` → the reorganization question, a table element → folder (`init`, `meeting/aaaammjj_<type>`, `other`, or leave in place) with the reason, subfolders moved whole, meeting type and date inferred from the name or content as a proposal, otherwise asked; yes → accepted moves, `ensure-layout --answered`, indexing proposed; no → `ensure-layout --answered` only; `awaiting_sources`: ask for the initial documents, copy attached files whose path is known (an attachment answering the request is the agreement), otherwise invite the user to drop them in `sources/init`, then `sync-sources`; external sources mode: no reorganization question and no detection; migration (1.0.0 or mixed project): explain what changes, ask, run `--confirmed`, then hand over to the document skills for `documents_to_generate`, report `mentions`, modified blocks and the `.gitignore` change, and ask colleagues to update the plugin to 2.0.0 before they pull; `meeting` in the skill list.
  - Header contract and document model: documents in `documents/<deliverable>/`.
  - Bundle README: tree and ten skills.
- [ ] **Step 4: Run** the contract files — PASS; full suite OK.

### Task 9: Business skills hand over to their document skill

**Files:**
- Modify: `skills/project-framing/SKILL.md` and `references/quality-checklist.md`; `skills/functional-design/SKILL.md` and `references/functional-design.md`, `product-backlog.md`, `quality-checklist.md`; `skills/product-backlog/SKILL.md` and `references/backlog-structure.md`, `quality-checklist.md`
- Test: `test_project_canvas_contract.py`, `test_functional_design_contract.py`, `test_product_backlog_contract.py`, `test_layout_names_contract.py` (`COVERED` += the three skill folders)

- [ ] **Step 1: Write the failing tests:**
  - `test_framing_hands_over_to_the_canvas_document`: ``hand over to `document-project-canvas` in Markdown, without asking``, `methodology version 0.20`.
  - `test_functional_design_hands_over_after_each_validated_step`: ``hand over to `document-functional-design` in Markdown, without asking``, `including each validated step`, `document-product-backlog` (when it changed the seeded backlog), `METHODOLOGY VERSION 0.17`.
  - `test_product_backlog_imports_values_typed_in_the_document`: ``hand over to `document-product-backlog` in Markdown, without asking``, `document_state.py check --deliverable product-backlog`, `values_pending`, `--accepted`, `METHODOLOGY VERSION 0.4`.
- [ ] **Step 2: Run** the four files — FAIL.
- [ ] **Step 3: Write the content.** New paths; the handoff (spec §2): at the end of each validated delivery, announced in one line of the delivery message; Word, Excel and Google formats stay on request. `product-backlog`, on request: list the `values_pending` identifier by identifier, write only what the user accepts, check with `backlog_check.py markdown … --previous … --accepted <ids>`, then hand over.
- [ ] **Step 4: Run** the four files — PASS.

### Task 10: Document skills write in `documents/<livrable>/` without losing an edit

**Files:**
- Modify: `skills/document-project-canvas/`, `skills/document-functional-design/`, `skills/document-product-backlog/` (`SKILL.md` and references)
- Test: `test_document_skills_contract.py`, `test_document_functional_design_contract.py`, `test_document_product_backlog_contract.py`, `test_layout_names_contract.py` (`COVERED` += the three folders)

- [ ] **Step 1: Write the failing test** `test_document_skills_check_and_record_fingerprints` (one `subTest` per skill and its deliverable `d`): `documents/<d>/<d>.md`, `document_state.py check --deliverable <d>`, `document_state.py record --deliverable <d>`, `Nothing is overwritten without the user's agreement`, `registered` (false with an existing document → show the differences with the new rendering and ask), `no presentation and no format question` (when called by a handoff), `document_state.py move`; versions `0.10`, `0.3`, `0.4`; backlog: `values_pending`, ``hand over to `product-backlog` ``, `keeps the ## EPIC and ## User Stories headings`; Canvas Word: `documents/project-canvas/project-canvas.docx`.
- [ ] **Step 2: Run** the four files — FAIL.
- [ ] **Step 3: Write the content** (spec §2): check before writing; `values_pending` → hand over to `product-backlog` and write nothing; `edited` → stop, show the change, propose to carry it into the working file through the business skill with a trace in its history; after writing, record. The detailed backlog Markdown keeps the working file's section headings and column labels so typed values can be read back.
- [ ] **Step 4: Run** the four files — PASS.

### Task 11: `chatbot` and `project-memory` on the new tree

**Files:**
- Modify: `skills/chatbot/SKILL.md` (frontmatter description included), `skills/chatbot/references/answer-format.md`, `skills/project-memory/SKILL.md`, `skills/project-memory/references/memory-formats.md`
- Test: `test_chatbot_contract.py`, `test_memory_rules_contract.py`, `test_layout_names_contract.py` (`COVERED` += both folders)

- [ ] **Step 1: Write the failing tests:** chatbot — `sources/`, `.project-design/`, `documents/`, `read by explicit path`, `include hidden folders`, `names the skill that can act`, `METHODOLOGY VERSION 0.8`; project-memory — `@.project-design/memory/memoire.md`, `METHODOLOGY VERSION 0.3`.
- [ ] **Step 2: Run** the three files — FAIL.
- [ ] **Step 3: Write the content** (spec §7 and §9: `chatbot` reads the three folders, only reports a gap and names the skill that can act).
- [ ] **Step 4: Run** the three files — PASS.

### Task 12: `meeting` skill 0.1

**Files:**
- Create: `plugins/project-design/skills/meeting/SKILL.md`, `development/tests/tools/test_meeting_contract.py`, `development/tests/manual/meeting.md`
- Modify: `test_skill_inventory_contract.py` (`EXPECTED` += `meeting`, test renamed `test_exactly_the_ten_skills_are_installed`), `test_layout_names_contract.py` (`COVERED` += `skills/meeting/**`)

- [ ] **Step 1: Write the failing tests:**
  - `test_meeting_asks_type_and_date_then_files_the_documents`: ``Atelier (`workshop`)``, ``Comité projet (`committee`)``, `JJ/MM/AAAA`, `source_intake.py meeting-folder --type`, `--another`, `copy-in`, `find-candidates`, `move`, `sync-sources`, `METHODOLOGY VERSION 0.1`.
  - `test_meeting_does_not_analyse_the_meeting`: `does not analyse`.
  - `test_meeting_needs_a_project_design_project`: `.project-design/`, `project-design`, `migrate-layout`.
- [ ] **Step 2: Run** the two contract files — FAIL.
- [ ] **Step 3: Write `SKILL.md` and the recipe.** Frontmatter `name: meeting` and a description without `<` or `>`; core orientation line; « Role »: meeting secretary, a support skill like `chatbot` and `project-memory`; the eight steps of spec §8; refusals: no `.project-design/` → stop and propose `project-design`; 1.0.0 project → propose the migration; missing folders → `ensure-layout`. Recipe `meeting.md`: cases `MT-MAN-001` to `MT-MAN-008` (attached files; no upload then « c'est bon »; files not found then found elsewhere; second meeting the same day; same meeting, documents added; invalid date; 1.0.0 project; indexing declined).
- [ ] **Step 4: Run** the two files — PASS; skill validator on `skills/meeting` — valid.

### Task 13: Version 2.0.0 and repository documentation

**Files:**
- Modify: `plugins/project-design/.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `scripts/plugin_version.py`, `README.md` (EN and FR), `development/documentation/USER_GUIDE.md`, `development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md`, `CHANGELOG.md`, `development/PROJECT_CONTEXT.md`, `development/tests/manual/*.md`
- Test: `test_plugin_version.py`, `test_skill_inventory_contract.py`, `test_layout_names_contract.py` (`COVERED` += `README.md`, `USER_GUIDE.md`, `PLUGIN_ARCHITECTURE_OVERVIEW.md`, `development/tests/manual/*.md`; history files CHANGELOG and PROJECT_CONTEXT excluded)

- [ ] **Step 1: Write the failing tests:** extend `COVERED`; `test_user_guide_explains_the_codex_hook_trust` (`/hooks` in USER_GUIDE). Run — FAIL.
- [ ] **Step 2: Write.** Manifests `2.0.0` and `2.0.0+codex.<YYYYMMDDHHMMSS>`, descriptions naming `meeting` and the three folders; `PLUGIN_VERSION = "2.0.0"`; README: tree, ten skills, a `meeting` prompt, migration, Codex `/hooks`; USER_GUIDE: the same plus the initial documents, the values typed in `documents/product-backlog/product-backlog.md`, the reorganization question, and a new `/hooks` validation after an update that changes the hook; overview: tree, hook, `meeting`; CHANGELOG `[2.0.0]`; PROJECT_CONTEXT: version line, skill list, a dated section with the spec decisions and the rulings of this run; recipes: new paths and one case per changed behaviour.
- [ ] **Step 3: Verify.** Full suite — all OK; `claude plugin validate plugins/project-design` — valid; the skill validator on the ten skills — valid; `rg --pcre2 -n "(?<![\w.-])_(project-design|sources)\b" plugins/project-design` — only 1.0.0 or migration lines.
- [ ] **Step 4: List the manual checks left to the user:** in Claude Code, a session opened in a 1.0.0 test project shows the migration proposal at the first message; in Codex, after trusting the hook with `/hooks`, the same, which also confirms that `${CLAUDE_PLUGIN_ROOT}` is expanded there.
- [ ] **Step 5: Report** in French, CI style (passed, failed, not applicable), then a proposed commit message without an attribution line.
