# Canvas au niveau EPIC et backlog en deux tableaux — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Bring the Project Canvas functional scope down to EPIC level, make `US-<num>` the feature identifier of the Functional Design, and restructure the managed Product Backlog into one EPIC table and one User Stories table.

**Architecture:** Methodology changes are Markdown edits to the installed skills (`SKILL.md` plus `references/`), each pinned by assertions in the existing contract tests. The only code change is `backlog_check.py`, which must parse and check the new two-table layout. Documentation and version notes follow last.

**Tech Stack:** Markdown skills, Python 3 standard library (`unittest`), run as `python3 -I`.

**Spec:** `development/documentation/specs/2026-12-23-canvas-epic-backlog-tables-design.md`

## Global Constraints

- No commit, push or tag: the user manages Git. Propose a commit message without an attribution line at the end.
- Scripts and tests run with `python3 -I -m unittest discover -s development/tests/tools -p 'test_*.py'` from the repository root.
- Examples stay fictional (« Démo »); no real project name anywhere.
- No abbreviation of document names; Source cells cite the full document name.
- The Canvas is a working document: `product-backlog` never reads it as a source and never cites it.
- Plugin version stays `1.0.0` (not yet committed); refresh the Codex suffix `1.0.0+codex.<YYYYMMDDHHMMSS>`.
- Methodology versions: `project-framing` 0.19, `functional-design` 0.16, `product-backlog` 0.3, `document-project-canvas` 0.9, `document-product-backlog` 0.3.
- Undefined objective marker, verbatim in Markdown: `***\<A VALIDER\>***`.
- User story sentence, verbatim pattern: « En tant que <profils ou tous>, je peux <action> dans l'objectif de <objectif> ».
- Canvas 5.2 and 5.3 columns: `Application | Module | EPIC | Description succincte | Source | Vérifié`.
- Backlog EPIC table: `ID | Application | Module | EPIC | Description | User Stories | Source | Vérifié | Valeur | Effort | Priorité | Périmètre`.
- Backlog User Stories table: `ID | EPIC | User Story | Critère d'acceptation | Informations complémentaires | Source | Valeur | Effort | Priorité | Périmètre`.
- Périmètre values: `MVP` or `Hors MVP` (EN `Outside MVP`).

## Review Focus

1. A managed backlog still in the old layout (`## MVP` / `## Hors MVP` parts, FNC or Écart columns) given to `backlog_check.py` must be reported as `old-layout`, not pass silently. Test: `test_old_layout_is_reported` (Task 1).
2. A Functional Design still using `FNC-<num>` given with a new backlog must be reported as `fd-old-identifiers`, not flood `unknown-us`. Test: `test_functional_design_with_fnc_is_reported` (Task 1).
3. `<A VALIDER>` written without backslashes is hidden as an HTML tag on GitHub and GitLab: report `unescaped-marker`. Test: `test_unescaped_validation_marker` (Task 1).
4. A user story listed under one EPIC while its own EPIC cell names another must be reported as `epic-story-mismatch`. Test: `test_epic_story_mismatch` (Task 1).
5. A Périmètre value other than `MVP`, `Hors MVP` or `Outside MVP` (for example `Hors-MVP`) must be reported as `scope-value`. Test: `test_invalid_scope_value` (Task 1).

---

### Task 1: `backlog_check.py` checks the two-table layout

**Files:**
- Modify: `plugins/project-design/skills/project-design/scripts/backlog_check.py`
- Test: `development/tests/tools/test_backlog_check.py`

**Interfaces:**
- Produces: section sets `EPIC_SECTIONS = {"epic"}` and `STORY_SECTIONS = {"user stories"}`; `part_tables(tables) -> list[Table]` returns the tables of those two sections; issue codes `old-layout`, `fd-old-identifiers`, `unescaped-marker`, `epic-story-mismatch`, `scope-value`, `unknown-us`, `missing-us`, plus the existing `column-count`, `duplicate-id`, `canvas-cited`, `references-format`, `total-mismatch`, `differences-in-artefact`, `user-value-lost`, `user-column-written`, `id-changed`. `story-without-fnc`, `missing-fnc`, `unknown-fnc` and the « Estimation par EPIC » handling are removed. `check_markdown(backlog, functional_design=None, previous=None, accepted=frozenset())` keeps its signature.

- [ ] **Step 1: Rewrite the Markdown fixtures and write the failing tests**

Replace `COLUMNS`, `US_ROWS`, `ESTIMATE`, `EPIC_BACKLOG`, `INVENTORY` and `backlog()` with the new layout: the `**Paramètres**` table without `Orientation`; `## EPIC` with EPIC-001 (Portail, Demandes, User Stories `• US-001 Lister les demandes<br>• US-002 Créer une demande`, Effort 5, Périmètre `MVP`) and EPIC-002 (Portail, Export, `• US-003 Exporter les demandes`, Périmètre `Hors MVP`); `## User Stories` with US-001 to US-003, EPIC cells `EPIC-001 Gérer les demandes` / `EPIC-002 Exporter les demandes`, user story sentences in the pattern of the Global Constraints, Source `• Conception fonctionnelle (§3.1)`; the inventory 2.1 lists `US-001` to `US-004` (US-004 listed in « Fonctionnalités non reprises »). Adapt every existing Markdown test to these fixtures (same intent, US ids instead of FNC ids). Add:

```python
def test_old_layout_is_reported(self):            # "## MVP" part with an FNC column
    self.assertIn("old-layout", codes(check_markdown(OLD_LAYOUT)))
def test_functional_design_with_fnc_is_reported(self):
    issues = codes(check_markdown(backlog(), INVENTORY.replace("US-", "FNC-")))
    self.assertIn("fd-old-identifiers", issues); self.assertNotIn("unknown-us", issues)
def test_unescaped_validation_marker(self):       # "<A VALIDER>" in a User Story cell
    self.assertIn("unescaped-marker", codes(check_markdown(with_story_text("dans l'objectif de ***<A VALIDER>***"))))
def test_escaped_validation_marker_is_valid(self):
    self.assertEqual([], codes(check_markdown(with_story_text("dans l'objectif de ***\\<A VALIDER\\>***"))))
def test_epic_story_mismatch(self):               # US-003 listed under EPIC-001
    self.assertIn("epic-story-mismatch", codes(check_markdown(listing_us003_under_epic001())))
def test_invalid_scope_value(self):
    self.assertIn("scope-value", codes(check_markdown(backlog().replace("| Hors MVP |", "| Hors-MVP |", 1))))
def test_us_missing_from_backlog(self):           # US-002 row removed
    self.assertIn("missing-us", codes(check_markdown(backlog(drop="US-002"), INVENTORY)))
def test_us_unknown_to_inventory(self):           # extra US-099 row
    self.assertIn("unknown-us", codes(check_markdown(backlog(extra_us="US-099"), INVENTORY)))
```

The helpers `with_story_text`, `listing_us003_under_epic001` and the `drop` / `extra_us` arguments of `backlog()` live in the test file.

- [ ] **Step 2: Run the tests to verify they fail**

Run: `python3 -I -m unittest discover -s development/tests/tools -p 'test_backlog_check.py'`
Expected: FAIL on the new tests (unknown codes) and on the adapted fixtures.

- [ ] **Step 3: Implement the new layout in `backlog_check.py`**

`part_tables` reads the `EPIC` and `User Stories` sections; `old-layout` when a `MVP`, `Hors MVP` or `Outside MVP` section holds a table or a header has an `FNC` or `Écart` column; inventory features are the `US-\d{3}` ids of inventory 2.1 (withdrawn excluded), and `fd-old-identifiers` replaces the US comparison when inventory 2.1 holds `FNC-` ids and no `US-` id; `epic-story-mismatch` compares each US id of an EPIC row's User Stories cell with the leading `EPIC-\d{3}` of that US row's EPIC cell; `scope-value` checks the Périmètre column of both tables; `unescaped-marker` flags `<A VALIDER>` not preceded by a backslash anywhere in the backlog; values are keyed by row ID only (EPIC rows by `EPIC-nnn`, US rows by `US-nnn`, carry-over rows by their key); `signatures` keys EPIC rows by (Module, EPIC) and US rows by (EPIC, User Story); totals are checked only for a bold `Total` row of the EPIC table. Rendered checks keep using `row_cells` and so follow the new tables.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `python3 -I -m unittest discover -s development/tests/tools -p 'test_backlog_check.py'`
Expected: OK. Then fix the workbook fixtures `BY_EPIC` (columns of the EPIC table) and `DETAIL` if a rendered test fails, and re-run: OK.

- [ ] **Step 5: No commit** (the user manages Git).

### Task 2: `project-framing` 0.19 — Canvas at EPIC level

**Files:**
- Modify: `plugins/project-design/skills/project-framing/SKILL.md`, `references/project-canvas.md`, `references/framing-structure.md`, `references/project-canvas-example.md`, `references/quality-checklist.md`
- Test: `development/tests/tools/test_project_canvas_contract.py`, `development/tests/tools/test_guided_framing_contract.py` (only if it pins removed wording)

**Interfaces:**
- Produces: the Canvas 5.2/5.3 columns of the Global Constraints, read by Task 4.

- [ ] **Step 1: Write the failing contract tests**

```python
def test_scope_tables_are_at_epic_level(self):
    self.assertIn("| Application | Module | EPIC | Description succincte | Source | Vérifié |", self.example)
    self.assertNotIn("| Fonctionnalité |", self.example)
    self.assertIn("one row per EPIC", self.canvas)
    self.assertIn("exactly three tables", self.canvas)
    self.assertIn("not a backlog", self.canvas)
def test_feature_level_rules_are_gone(self):
    for removed in ("## Feature Formulation Rules", "Notify the events of", "Automatic processing", "**Profile:**"):
        self.assertNotIn(removed, self.canvas)
def test_old_feature_level_canvas_is_converted_only_on_request(self):
    self.assertIn("feature-level Canvas", self.framing_skill)
    self.assertIn("only on the user's request", self.framing_skill)
def test_methodology_version(self):
    self.assertIn("methodology version 0.19", self.framing_skill)
```

Remove or adapt the existing assertions on the Profile column, feature formulation, profile mapping questions and the 5.2 profile/grouping paragraphs.

- [ ] **Step 2: Run to verify failure**

Run: `python3 -I -m unittest discover -s development/tests/tools -p 'test_project_canvas_contract.py'`
Expected: FAIL on the four new tests.

- [ ] **Step 3: Edit the methodology**

In `project-canvas.md`: section 5 states the Canvas roughs out the scope and is not a backlog, with exactly three tables (5.1 modules, 5.2 EPIC MVP, 5.3 EPIC Hors MVP) and no identifier, user story, profile, value column or estimate; 5.2/5.3 have one row per EPIC with the Global Constraints columns; EPIC = a business objective inside a module, infinitive verb, one or more per module; Short description = 2 to 5 bullets naming the main capabilities; Source = the § and pages covering the EPIC; before 5.2 only the Verified paragraph remains; the sentence under 5.1 speaks of « chaque EPIC »; 5.3 keeps its two prose paragraphs and the option bullet. Replace « Feature Formulation Rules » by a short « EPIC Formulation Rules » section; drop the profile and the legacy-profile mapping rules from section 5 (section 4 keeps the reference profile list). Mirror in `SKILL.md` (version line 0.19 « CANVAS SCOPE AT EPIC LEVEL »), `framing-structure.md`, `quality-checklist.md`, and rewrite the Démo example 5.2/5.3 at EPIC level. Add the compatibility rule: a feature-level Canvas stays valid; convert it to EPIC level only on the user's request, never when frozen.

- [ ] **Step 4: Run to verify it passes**

Run: `python3 -I -m unittest discover -s development/tests/tools -p 'test_*.py'`
Expected: OK for the Canvas tests; other failures belong to later tasks only if they pin Canvas feature wording (fix them here).

- [ ] **Step 5: No commit.**

### Task 3: `document-project-canvas` 0.9

**Files:**
- Modify: `plugins/project-design/skills/document-project-canvas/SKILL.md`, `references/document-structure.md`, `references/quality-checklist.md`
- Test: `development/tests/tools/test_document_skills_contract.py` or the Canvas contract test that reads these files

**Interfaces:**
- Consumes: Task 2 Canvas structure.

- [ ] **Step 1: Failing test** — assert `document-structure.md` contains `| Application | Module | EPIC | Description succincte | Source | Vérifié |` and no `Fonctionnalité | Description succincte`; SKILL contains `VERSION 0.9`.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Edit** the structure reference and SKILL (line on the 5.1 list and the paragraphs before 5.2/5.3) to the EPIC tables; feature-level Canvases are still rendered as supplied.
- [ ] **Step 4: Run the full suite, expect OK for these tests.**
- [ ] **Step 5: No commit.**

### Task 4: `functional-design` 0.16 — `US-<num>` and seeding from EPICs

**Files:**
- Modify: `plugins/project-design/skills/functional-design/SKILL.md`, `references/functional-design.md`, `references/product-backlog.md`, `references/functional-design-example.md`, `references/quality-checklist.md`
- Test: `development/tests/tools/test_functional_design_contract.py`

**Interfaces:**
- Consumes: Task 2 Canvas columns.
- Produces: feature ids `US-\d{3}`; fiche heading `### 3.n US-nnn — <nom>`; error ids `ERR-US-nnn-nn`; seeded backlog columns `| ID | Application | Module | EPIC | Fonctionnalité | Description succincte | Profil | Source | Vérifié | Effort (<échelle>) | Valeur (<échelle>) | Priorité (<échelle>) |` in two parts MVP / Hors MVP, read by Task 5 at takeover.

- [ ] **Step 1: Failing tests**

```python
def test_feature_identifiers_are_user_stories(self):
    self.assertIn("US-001", self.example); self.assertNotIn("FNC-", self.example)
    self.assertIn("ERR-US-001-01", self.example)
def test_user_stories_are_extracted_per_canvas_epic(self):
    self.assertIn("for each EPIC of the Canvas", self.skill)
    self.assertIn("exhaustiveness", self.reference)
def test_seeded_backlog_has_epic_column(self):
    self.assertIn("| ID | Application | Module | EPIC | Fonctionnalité |", self.backlog_reference)
    self.assertIn("Verified is created empty", self.backlog_reference)
def test_fnc_conversion_only_on_agreement(self):
    self.assertIn("FNC-<num>", self.skill); self.assertIn("old → new", self.skill)
def test_feature_level_canvas_still_seeds(self):
    self.assertIn("feature-level Canvas", self.skill)
def test_user_story_fiche_rubrics(self):
    rubrics = ["#### Informations générales", "#### Maquettes", "#### Actions possibles", "#### Règles d'accès",
               "#### Règles de gestion", "#### Déclencheurs", "#### Traitements planifiés", "#### Cas d'usage",
               "#### Critères d'acceptation", "#### Questions et décisions"]
    positions = [self.example.index(r) for r in rubrics]
    self.assertEqual(positions, sorted(positions))
    for removed in ("Interfaces et champs", "FLD-", "UI-0", "Scénarios alternatifs"):
        self.assertNotIn(removed, self.example)
    self.assertIn("RG-US-001-01", self.example); self.assertIn("AC-US-001-01", self.example)
def test_next_chunk_is_asked_with_dependencies(self):
    self.assertIn("ask which module or feature comes next", self.skill)
    self.assertIn("dependency", self.skill)
    self.assertIn("in full knowledge", self.skill)
```

Replace the `METHODOLOGY VERSION 0.15` assertion by `0.16`; adapt assertions on « Verified is copied from the Canvas ».

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Edit** — rename the feature identifier to `US-<num>` everywhere (inventory 2.1, section 3 headings, errors, history, actors table); creation extracts user stories for each EPIC of the Canvas from that EPIC's Source cell, one user-visible capability per user story, and carries the exhaustiveness rule moved from the Canvas (manuals, menus, mockups → user story, exclusion, or question; mockup-only capabilities get one grouped question); the seeded backlog gains the EPIC column copied from the Canvas row, Profil filled from the fiche actors, Verified is created empty; a feature-level Canvas still seeds as before with the EPIC column empty; an existing `FNC-<num>` artefact is converted to `US-<num>` (same number) only after the user validates the old → new table. Rewrite the section 3 fiche template (`functional-design.md`, identifier table, quality checklist, example) to the rubric order of the spec: drop « Interfaces and Fields » (UI-/FLD- ids), « Messages » and « Alternative Valid Scenarios »; feature-specific rules become `RG-US-NNN-NN`; the global message catalog 4.1 stays. In the drafting mode, keep the three section-3 chunkings; by module or by feature, once a chunk's review is done, ask which module or feature comes next, and report any dependency or suspected dependency so the user decides to draft the depended-on parts first or to continue in full knowledge; never choose the order alone. Version line 0.16.
- [ ] **Step 4: Run the full suite, expect these tests OK.**
- [ ] **Step 5: No commit.**

### Task 5: `product-backlog` 0.3 — two tables

**Files:**
- Modify: `plugins/project-design/skills/product-backlog/SKILL.md`, `references/backlog-structure.md`, `references/backlog-method.md`, `references/product-backlog-example.md`, `references/quality-checklist.md`
- Test: `development/tests/tools/test_product_backlog_contract.py`

**Interfaces:**
- Consumes: Task 4 seeded backlog; Task 1 layout (the example must pass `backlog_check.check_markdown` with no issue).

- [ ] **Step 1: Failing tests**

```python
def test_two_tables_with_scope_column(self):
    self.assertIn("| ID | Application | Module | EPIC | Description | User Stories | Source | Vérifié | Valeur | Effort | Priorité | Périmètre |", self.structure)
    self.assertIn("| ID | EPIC | User Story | Critère d'acceptation | Informations complémentaires | Source | Valeur | Effort | Priorité | Périmètre |", self.structure)
def test_story_sentence_and_marker(self):
    self.assertIn("En tant que <profils ou tous>, je peux <action> dans l'objectif de <objectif>", self.structure)
    self.assertIn("***\\<A VALIDER\\>***", self.structure)
def test_removed_elements(self):
    for removed in ("Orientation", "Écart", "| FNC |", "Story points proposés", "Estimation par EPIC", "Expression de besoin initiale"):
        self.assertNotIn(removed, self.structure)
def test_user_stories_belong_to_functional_design(self):
    self.assertIn("never creates, splits, or merges a user story", self.skill)
def test_example_passes_backlog_check(self):
    self.assertEqual([], check_markdown(self.example_backlog))
def test_methodology_version(self):
    self.assertIn("IMPLEMENTED METHODOLOGY VERSION 0.3", self.skill)
```

- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Edit** — creation questions drop orientation and initial expression of needs (renumber the rest); takeover converts the seeded rows into the EPIC table (EPIC-nnn assigned per distinct Canvas EPIC, a new EPIC proposed when a row has none) and the User Stories table (US ids kept, sentence composed from the fiche, acceptance criteria from the fiche into « Critère d'acceptation », undefined objective `***\<A VALIDER\>***`), Périmètre from the seeded part, user values kept on their US row (the EPIC table has no US-level value; its Vérifié, Valeur, Effort, Priorité are created empty and user-owned); order MVP then Hors MVP by 5.1 module order, user stories in EPIC table order; « MVP seul » keeps its parameter; estimation keeps only totals of the user's numeric values and budget arbitrations in the delivery message; resynchronization keys on the US id; a managed backlog in the old layout is converted on the user's agreement without losing a value (« Valeurs à reporter » when a value has no cell); « Colonnes masquables au rendu » defaults to Source. Rewrite the Démo example in the new layout.
- [ ] **Step 4: Run the full suite, expect these tests OK.**
- [ ] **Step 5: No commit.**

### Task 6: `document-product-backlog` 0.3 and other `FNC` readers

**Files:**
- Modify: `plugins/project-design/skills/document-product-backlog/SKILL.md`, `references/document-structure.md`, `references/format-guidance.md`, `references/quality-checklist.md`; `plugins/project-design/skills/chatbot/references/answer-format.md`; `plugins/project-design/skills/document-functional-design/references/document-structure.md`
- Test: `development/tests/tools/test_document_product_backlog_contract.py`

- [ ] **Step 1: Failing tests** — « Vue détaillée » renders the EPIC and User Stories tables; « Vue par EPIC » renders the EPIC table; no `Écart`, `FNC`, `Story points` in the structure reference; version `0.3`; `git grep -n "FNC-" plugins` returns only the conversion rules of Task 4 and the `fd-old-identifiers` / `old-layout` handling of Task 1.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Edit** the views, gap-marking and estimate sections away; chatbot and document-functional-design examples use `US-nnn`.
- [ ] **Step 4: Run the full suite, expect OK.**
- [ ] **Step 5: No commit.**

### Task 7: Documentation, recipes and version notes

**Files:**
- Modify: `README.md`, `plugins/project-design/README.md`, `development/documentation/USER_GUIDE.md`, `development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md`, `development/tests/manual/project-framing.md`, `functional-design.md`, `product-backlog.md`, `document-product-backlog.md`, `development/tests/quality-checklists/*` that mention features, FNC, orientation or Écart, `CHANGELOG.md` (`[1.0.0]` entry), `development/PROJECT_CONTEXT.md`, `plugins/project-design/.codex-plugin/plugin.json` (timestamp)

- [ ] **Step 1:** `git grep -n -i "FNC\|orientation\|Écart\|story points\|Fonctionnalité | Description succincte" -- README.md plugins development/documentation/USER_GUIDE.md development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md development/tests/manual development/tests/quality-checklists` and update every current-state hit; history files stay as they are.
- [ ] **Step 2:** Add the changes to the CHANGELOG `[1.0.0]` entry and a section « Évolution du 23 décembre 2026 — Canvas au niveau EPIC et backlog en deux tableaux » to `PROJECT_CONTEXT.md`, with the methodology versions of the Global Constraints.
- [ ] **Step 3:** Run the full suite: OK.
- [ ] **Step 4: No commit.**

### Task 8: Final verification

- [ ] `python3 -I -m unittest discover -s development/tests/tools -p 'test_*.py'` → OK.
- [ ] `PATH=/Library/Developer/CommandLineTools/usr/bin:$PATH claude plugin validate plugins/project-design` → passed.
- [ ] `quick_validate.py` on project-framing, functional-design, product-backlog, document-project-canvas, document-product-backlog → valid.
- [ ] Run `backlog_check.py markdown` on the product-backlog example with the functional-design example inventory → no issue.
- [ ] CI-style report in French; manual recipes listed as not run; commit message proposed without attribution.
