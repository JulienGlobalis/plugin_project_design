# Onboarding Tutorial and Automatic Memory Implementation Plan (plugin 2.2.0)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** On a new project, `project-design` (or any business skill called
directly) shows a short welcome in the user's language and asks « Initier le
projet ? Oui / Non »; « Oui » initializes the tree and the project memory in
one go; every validated step then writes its journal entry alone, saves the
decisions the user validated with the step, and ends with a « Prochaine étape
conseillée » line computed by a read-only state script.

**Architecture:** One new read-only script, `project_status.py`, answers two
questions: what the project folder looks like before any write (`welcome`)
and where the project stands with the recommended next step (`status`). The
welcome text and the initialization steps are written once, in
`skills/project-design/references/welcome.md`, and linked by the five skills
that can meet a blank project. The memory rules move from "propose, never
write" to "write at validated steps" in the shared quality rules;
`project_memory.py` gets the new managed-block lines and recognises its own
previous block so it can update it without touching a hand-edited one.

**Tech Stack:** Python 3.9+ standard library (scripts run as `python3 -I`),
Markdown skills, `unittest` contract and unit tests.

**Spec:** `development/documentation/specs/2026-12-24-onboarding-tutorial-memory-design.md`

## Global Constraints

- Plugin `2.2.0`; methodologies incremented: `project-design` 0.11 → 0.12,
  `project-framing` 0.21 → 0.22, `functional-design` 0.18 → 0.19,
  `product-backlog` 0.5 → 0.6, `meeting` 0.1 → 0.2, `project-memory`
  0.3 → 0.4. `chatbot` and the `document-*` skills keep their version.
- « Tous les messages du plugin sont dans la langue de l'utilisateur, déduite
  de ses messages ; en anglais quand elle ne peut pas être déduite […]. En
  français, le plugin tutoie l'utilisateur. Les noms de dossiers restent en
  anglais. »
- Anti-goals, verbatim: « un fichier ou un dossier créé avant le « Oui », ou
  après un « Non » » ; « un texte d'accueil qui annonce ce que le plugin ne
  fait pas réellement » ; « une proposition d'étape suivante à chaque
  message » ; « une décision inscrite au registre sans que l'utilisateur
  l'ait vue et validée » ; « une écriture dans `~/.claude` ou `~/.codex` ».
- « Un « Oui » explicite est exigé : le silence ou une réponse ambiguë ne vaut
  pas accord. »
- The welcome question: « Initier le projet ? » with the two choices Oui and
  Non (English: "Initialize the project?" Yes / No); native choice component
  when the platform has one, text otherwise.
- `document-*` skills are never presented to the user.
- The plugin never commits; memory only in `.project-design/memory/`;
  register never erased; consolidation proposed at the threshold;
  `plugin.lock` respected.
- Native memory (ruling R-native-memory, user request of 2026-12-24): plugin
  scripts never read, write, list or move `~/.claude/` or `~/.codex/`, and no
  skill copies project content there or disables native memory; the agent
  keeps using its native memory as it normally does, including while a skill
  runs.
- New scripts run under `python3 -I` with Python 3.9 (`from __future__ import
  annotations`) and are listed in `development/tests/tools/test_isolated_mode.py`.
- Fictional examples only (« Démo »); no prompt saved in the repository; no
  commit, tag or push by any task (the controller commits at the end of the
  chantier).

## Review Focus

1. The welcome check run in the user's home folder, the filesystem root, or
   a folder full of unrelated files: it writes nothing and says the folder is
   not a valid target instead of welcoming (same guard as `start`).
2. A « Oui » when `CLAUDE.md` already holds a managed block edited by hand or
   malformed markers: the tree is still created, the memory files are
   created, and the block is reported, never overwritten (Task 2 and Task 3
   tests).
3. The state script on half-built projects: Canvas without section 9,
   Functional Design without its controls, backlog without marker, missing
   state file, unreadable registry. It never raises and still returns a
   recommendation with the facts it could read (Task 1 tests).
4. Two validated steps the same day by the same author: the second journal
   entry is appended to the same file, nothing is overwritten (Task 5 test
   through `apply`).
5. Memory not initialized and the user refused it in this conversation: no
   journal entry and no decision is written at the next validated steps
   (Task 4 contract phrase and Task 5 test of the rule text).

## Rulings Taken While Planning

- R-native-memory — the managed block says where project facts live without
  discouraging native memory (see Task 2 lines); the shared rule and the
  `project-design` never-list are reworded (Task 5).
- R-state-script — a new script `project_status.py` rather than an extension
  of `workflow.py status`, because `status` needs a state file and the
  welcome check runs before any state exists.
- R-welcome-location — the shared welcome lives in
  `skills/project-design/references/welcome.md`, following the precedent of
  `project-manager-interaction.md`, shared by several skills.
- R-replace-blocks — `--replace-blocks` replaces only a block the plugin
  recognises as its own (the current or the 2.0.0–2.1.0 template, current or
  legacy workspace); a block matching no known version is reported
  `modified_by_hand` and never overwritten, as the spec says.
- R-memory-language — the skill always passes `--language` to
  `init-memory`: `fr` for a French-speaking user, `en` otherwise, and says
  so when the user writes another language; the script default is
  unchanged.
- R-chatbot-unchanged — `chatbot` is outside the spec's version list and
  keeps its text.
- R-log-session-kept — `project-memory` keeps its manual `log-session` mode;
  automatic entries come from the business skills.

---

### Task 1: Read-only state script `project_status.py`

**Files:**
- Create: `plugins/project-design/skills/project-design/scripts/project_status.py`
- Create: `development/tests/tools/test_project_status.py`
- Modify: `development/tests/tools/test_isolated_mode.py` (list the script)
- Modify: `plugins/project-design/skills/functional-design/references/functional-design.md:131-147` (give the English labels the parser reads)

**Interfaces:**
- Consumes: `project_paths.detect(root) -> "none"|"current"|"legacy"|"mixed"`,
  `project_paths.WORKSPACE`, `DELIVERABLES`; `source_sync.IGNORED_NAMES`;
  `document_state.document_status(root, deliverable)` for each name of
  `project_paths.DELIVERABLES` (what `check-all` returns);
  `layout_check.collect_gaps(root)`; `backlog_check.parse_tables(text)`; `project_memory.memory_initialized(root)`
  and `project_memory.check_memory(root)`; `document_content.backlog_writer(text)`.
  Read the state file `.project-design/project-design-state.json` as JSON
  directly: never call a function that migrates or writes it.
- Produces:
  - `welcome_check(root: Path) -> dict` with keys `layout`, `action`
    (`"welcome"`, `"resume"`, `"migrate"` or `"refuse"`), `reason` (str or
    None), `existing_folders` (sorted list among `"sources"`,
    `"documents"`), `instruction_files` (`{"CLAUDE.md": bool, "AGENTS.md":
    bool}`).
  - `project_status(root: Path) -> dict` with keys `layout`, `facts`, `next`
    (`{"skill": str, "reason": str, "because": list[str]}`) and `others`
    (list of at most two such dicts).
  - CLI: `project_status.py welcome --project-root R` and
    `project_status.py status --project-root R`; one JSON object on stdout,
    exit 0; an error prints `{"status": "error", "error": "..."}`, exit 2.

- [ ] **Step 1: Write the failing tests** in `test_project_status.py`:

```python
def test_welcome_on_an_empty_folder_writes_nothing(self):
    before = snapshot_tree(self.root)
    result = project_status.welcome_check(self.root)
    self.assertEqual(result["action"], "welcome")
    self.assertEqual(result["layout"], "none")
    self.assertEqual(result["existing_folders"], [])
    self.assertEqual(snapshot_tree(self.root), before)

def test_welcome_reports_non_empty_sources_and_documents_but_ignores_system_files(self):
    (self.root / "sources").mkdir(); (self.root / "sources" / "cahier.pdf").write_bytes(b"x")
    (self.root / "documents").mkdir(); (self.root / "documents" / ".DS_Store").write_bytes(b"x")
    self.assertEqual(project_status.welcome_check(self.root)["existing_folders"], ["sources"])

def test_welcome_routes_existing_and_legacy_projects(self):
    # .project-design/ -> "resume"; _project-design/ only -> "migrate"; both -> "migrate"

def test_welcome_refuses_home_and_root(self):
    self.assertEqual(project_status.welcome_check(Path.home())["action"], "refuse")

def test_welcome_reports_instruction_files(self):
    (self.root / "CLAUDE.md").write_text("# Notes\n", encoding="utf-8")
    self.assertEqual(project_status.welcome_check(self.root)["instruction_files"],
                     {"CLAUDE.md": True, "AGENTS.md": False})

def test_status_recommends_framing_without_canvas(self):
    init_project(self.root)  # start --confirmed through workflow.start
    result = project_status.project_status(self.root)
    self.assertEqual(result["next"]["skill"], "project-framing")
    self.assertEqual(result["next"]["reason"], "no-canvas")

def test_status_counts_open_canvas_questions_and_keeps_framing(self):
    # Canvas with section 9 holding 3 rows, 1 answered; state canvas_approved False
    self.assertEqual(result["facts"]["canvas"]["questions_open"], 2)
    self.assertEqual(result["next"]["reason"], "canvas-not-approved")
    self.assertIn("canvas.questions_open=2", result["next"]["because"])

def test_status_after_approval_recommends_functional_design(self): ...
def test_status_reads_drafting_in_progress(self):
    # Functional Design with « Étape en cours : 2.2 Processus globaux » and two « À rédiger »
    self.assertEqual(result["facts"]["functional_design"]["to_draft"], 2)
    self.assertEqual(result["next"]["reason"], "drafting-in-progress")
def test_status_reads_backlog_takeover(self):
    # seeded backlog -> reason "backlog-seeded"; with « Géré par `product-backlog` » -> "backlog-managed"
def test_status_lists_document_and_source_gaps_in_others(self):
    # a stale recorded document -> an entry with reason "documents-stale"; at most two others
def test_status_on_half_built_project_never_raises(self):
    # Canvas without section 9, no state file, registry not JSON: facts hold None, next is given
def test_status_and_welcome_write_nothing(self):
    # snapshot_tree before/after both calls on a populated project
def test_cli_prints_one_json_object(self):
    # subprocess python3 -I project_status.py status --project-root R -> json.loads(stdout)["next"]
```

`snapshot_tree` maps every path under the root to its bytes (helper in the
test file). `init_project` calls `workflow.start(root, confirmed=True)` or the
CLI the existing `test_workflow.py` uses.

- [ ] **Step 2: Run them and watch them fail**

Run: `python3 -I -m unittest development.tests.tools.test_project_status -v` (or
`discover -s development/tests/tools -p test_project_status.py`)
Expected: FAIL / ERROR with `ModuleNotFoundError: project_status`.

- [ ] **Step 3: Implement `project_status.py`**

- `welcome_check`: `action` is `"refuse"` (reason `"not a valid target"`)
  for the filesystem root or the home folder, as
  `init_workspace.py:59-60`; else from `project_paths.detect`: `none` →
  `"welcome"`, `current` → `"resume"`, `legacy` or `mixed` → `"migrate"`. A
  folder counts in `existing_folders` when it exists and holds at least one
  entry whose name is not in `source_sync.IGNORED_NAMES`.
- `project_status` facts, each `None` when it cannot be read:
  - `canvas`: `exists`; `approved` = True when the state says
    `framing.canvas_approved` or the Canvas « Versions successives » /
    "Version history" table lists a delivered version (not « Aucune version
    transmise » / "No version delivered", see
    `shared/document-header/README.md:30-66`), False when the state says
    False and no version is delivered, None when neither can be read;
    `frozen` = state `canvas_freeze.frozen`; `questions_open` = rows of the
    first table under the heading matching `^#{2,3} 9\.` whose last cell is
    empty (`backlog_check.parse_tables` or an equivalent reader).
  - `functional_design`: `exists`; `to_draft` = lines containing « À
    rédiger » or "To be drafted"; `step` = text after « Étape en cours : » or
    "Current step: "; `pending_points` = True when the « Points en attente »
    or "Pending points" entry holds at least one item.
  - `backlog`: `exists`; `managed` = `backlog_writer(text) == "product-backlog"`;
    `values_pending` = count from the backlog `check`.
  - `documents`: `stale`, `edited`, `missing` lists of document paths, from
    `check-all`.
  - `sources`: `unindexed` count, from `layout_check.collect_gaps` code
    `unindexed`.
  - `memory`: `initialized`, and the block status of `CLAUDE.md` and
    `AGENTS.md` from `check-memory`.
- `next`, the first rule that applies: layout `none` → (`project-design`,
  `not-initialized`); `legacy`/`mixed` → (`project-design`, `migration`); no
  Canvas → (`project-framing`, `no-canvas`); Canvas not approved →
  (`project-framing`, `canvas-not-approved`); no Functional Design →
  (`functional-design`, `no-functional-design`); `to_draft > 0` or `step` set
  → (`functional-design`, `drafting-in-progress`); backlog absent →
  (`functional-design`, `no-backlog`); backlog not managed →
  (`product-backlog`, `backlog-seeded`); else (`product-backlog`,
  `backlog-managed`). `because` lists the facts used, as `"<group>.<key>=<value>"`.
- `others`, in this order, at most two: edited documents →
  (owning business skill, `documents-edited`); stale documents →
  (`document-<deliverable>`, `documents-stale`); unindexed sources →
  (the `next` skill, `sources-unindexed`).
- In `functional-design.md:131-147`, add the English labels next to the
  French ones: « Étape en cours » (EN: Current step), « À rédiger » (EN: To be
  drafted), « Points en attente » (EN: Pending points).

- [ ] **Step 4: Run the new tests, then the full suite**

Run: the Step 2 command, then `python3 -I -m unittest discover -s development/tests/tools -p 'test_*.py'`
Expected: all PASS.

---

### Task 2: Managed block lines and recognised previous blocks

**Files:**
- Modify: `plugins/project-design/skills/project-design/scripts/project_memory.py:86-182` (LABELS rules), `:396-434` (block text and status), `:656-701` (`init_memory`)
- Modify: `plugins/project-design/skills/project-memory/SKILL.md` (init-memory mode: `outdated`, `--replace-blocks` meaning)
- Test: `development/tests/tools/test_project_memory.py`

**Interfaces:**
- Produces: `block_status(...)` may now return `"outdated"` (a block equal to
  a recognised previous template); `init_memory(..., replace_blocks=True)`
  replaces only `outdated` blocks and reports `"block_replaced"`; a block
  that is neither current nor recognised is reported
  `"modified_by_hand: left as is"`, with or without `--replace-blocks`;
  `check-memory` shows `outdated` in its block statuses. Task 1 and Task 4
  read these statuses.

- [ ] **Step 1: Write the failing tests**

```python
def test_new_block_lines_say_where_project_facts_live(self):
    for language in ("fr", "en"):
        text = project_memory.block_text(language, "claude")
        self.assertIn(NATIVE_LINE[language], text)
        self.assertIn(VALIDATED_STEPS_LINE[language], text)
        self.assertNotIn("pas dans la mémoire locale", text)

def test_previous_plugin_block_is_outdated_and_replaced_on_agreement(self):
    # CLAUDE.md holds the 2.1.0 block (PREVIOUS_RULES, current workspace)
    self.assertEqual(status_of("CLAUDE.md"), "outdated")
    result = init(replace_blocks=True, confirmed=True)
    self.assertEqual(result["blocks"]["CLAUDE.md"], "block_replaced")
    self.assertIn(NATIVE_LINE["fr"], read("CLAUDE.md"))

def test_legacy_workspace_previous_block_is_outdated_too(self): ...

def test_hand_edited_block_is_never_overwritten_even_with_replace_blocks(self):
    # the 2.1.0 block with "fait foi" replaced by "prime"
    result = init(replace_blocks=True, confirmed=True)
    self.assertTrue(result["blocks"]["CLAUDE.md"].startswith("modified_by_hand"))
    self.assertEqual(read("CLAUDE.md"), before)
```

The exact lines (FR, then EN), replacing rules lines 2 and 5 of each
language; lines 1, 3 and 4 are unchanged:

- line 2, FR: `- Les faits du projet vivent dans cette mémoire du dépôt ; ta mémoire locale de Claude Code ou de Codex continue de fonctionner comme d'habitude, pour tes préférences et les informations propres au poste.`
- line 2, EN: `- Project facts live in this repository memory; your local Claude Code or Codex memory keeps working as usual, for your preferences and workstation-specific information.`
- line 5, FR: `- La mémoire de projet se tient à jour aux étapes validées : le journal est noté seul, les décisions et faits à retenir sont enregistrés avec l'accord de l'étape ; un fait appris en conversation attend la prochaine étape validée.`
- line 5, EN: `- The project memory keeps itself up to date at validated steps: the journal is written on its own, decisions and facts to remember are saved with the step's agreement; a fact learned in conversation waits for the next validated step.`

`PREVIOUS_RULES` holds the 2.1.0 rules lines of each language exactly as
they are at `project_memory.py:151-157` and the English equivalent today.

- [ ] **Step 2: Run them and watch them fail**

Run: `python3 -I -m unittest discover -s development/tests/tools -p test_project_memory.py`
Expected: FAIL on the missing lines and on `"modified"` instead of `"outdated"`.

- [ ] **Step 3: Implement**: `previous_block_texts(language, agent, workspace) -> list[str]`
  built from `PREVIOUS_RULES`; `block_status` returns `"outdated"` when the
  located block equals one of them; `init_memory` replaces a block only when
  its status is `outdated` and `replace_blocks` is set; the `modified_by_hand`
  message no longer suggests `--replace-blocks`. In `project-memory/SKILL.md`,
  say that `--replace-blocks` updates a block the plugin wrote with an older
  version, after agreement, and never a block edited by hand.

- [ ] **Step 4: Run the file, then the full suite** — Expected: PASS.

---

### Task 3: Shared welcome, language rule and the `project-design` start

**Files:**
- Create: `plugins/project-design/skills/project-design/references/welcome.md`
- Modify: `plugins/project-design/skills/project-design/SKILL.md:264-340` (start), `:207-212` (the « vous » question), `:611-621` (memory offer), description and Status line (0.12)
- Modify: `plugins/project-design/shared/quality-rules/README.md` (new section « Language and Tone »)
- Create: `development/tests/tools/test_welcome_contract.py`

**Interfaces:**
- Consumes: `project_status.py welcome` and `status` (Task 1);
  `workflow.py start --confirmed [--use-existing]`;
  `project_memory.py init-memory --language <fr|en> [--create-claude-md]
  [--create-agents-md] --confirmed` and its block statuses (Task 2);
  `source_intake.py find-candidates`; `project_memory.py scan-legacy`.
- Produces: `welcome.md` sections, linked by Tasks 4 and 5:
  `## Welcome Text`, `## Initialize on Yes`, `## Non-Empty Project`,
  `## Skills Presentation`, `## Existing Project Without Memory`.

- [ ] **Step 1: Write the failing contract tests** (`test_welcome_contract.py`):
  - `welcome.md` holds « Initier le projet ? » and "Initialize the project?";
    names `sources/` with `init`, `meeting`, `other`, `documents/`,
    `.project-design/`, the managed block of `CLAUDE.md` and `AGENTS.md`;
    the guarantee « rien n'est jamais supprimé ni écrasé » and "nothing is
    ever deleted or overwritten"; « Un « Oui » explicite est exigé »; the
    Non sentence on how to come back later.
  - `## Initialize on Yes` names, in this order, `workflow.py start
    --confirmed`, then `project_memory.py init-memory` with `--language`,
    `--create-claude-md`, `--create-agents-md`, `--confirmed`, then the
    report (created, reused, situations).
  - `## Non-Empty Project` covers the five situations of spec section 4 with
    `--use-existing`, `migrate-layout`, `find-candidates`, `scan-legacy`.
  - `## Skills Presentation` names `project-framing` before
    `functional-design` before `product-backlog`, then `meeting`, `chatbot`,
    `project-memory`; no `document-` name in that section; the line about «
    où en est-on ? ».
  - `project-design/SKILL.md` links `references/welcome.md`, runs
    `project_status.py welcome` before any write, answers « où en est-on ? »
    with `project_status.py status`, and holds no « vous », « votre » or
    « vos ».
  - `welcome.md` gives the memory language: French or English as the user
    writes; another language gets an English memory and the welcome says so.
  - `test_yes_sequence_creates_tree_memory_and_blocks`: on an empty folder,
    `workflow.py start --confirmed` then `project_memory.py init-memory
    --language fr --create-claude-md --create-agents-md --confirmed` (both as
    `python3 -I` subprocesses) create `.project-design/`, `sources/init`,
    `sources/meeting`, `sources/other`, `documents/`,
    `.project-design/memory/memoire.md`, `decisions.md`, and the managed block
    in `CLAUDE.md` and `AGENTS.md`.
  - `test_yes_with_a_hand_edited_block_still_initializes` (Review Focus 2):
    with a `CLAUDE.md` holding a hand-edited managed block, the same sequence
    creates the tree and the memory files, leaves `CLAUDE.md` byte for byte
    unchanged and reports `modified_by_hand`.
  - `shared/quality-rules/README.md` holds the language rule: user's
    language deduced from their messages, English when it cannot be
    deduced, « tu » in French, folder names in English.

- [ ] **Step 2: Run and watch them fail** — Expected: FAIL (file missing).

- [ ] **Step 3: Write `welcome.md` and rewire `project-design`**: the welcome
  text follows spec section 2 point by point, with one short example in
  French and one in English, both promising nothing beyond what exists;
  the question uses the native choice component when available, text
  otherwise; « Non » creates nothing and says in one sentence how to come
  back; « Oui » runs the section 3 sequence and its report, then the
  section 4 situations (an existing non-empty `sources/` or `documents/`
  keeps its dedicated 2.0.0 question after the « Oui »), then the skills
  presentation of section 5. Replace `project-design` section 1 by a link
  to `welcome.md` after `project_status.py welcome`; `resume` keeps the
  current `status` path; `migrate` keeps the migration proposal. Remove the
  separate memory offer of section 10 (it is part of the « Oui »). Rewrite
  the L211-212 question with « tu ». Bump the Status line to 0.12.

- [ ] **Step 4: Run the contract file, then the full suite** — Expected: PASS
  (update any existing contract test that pinned the old consent wording,
  listing each changed assertion in the report).

---

### Task 4: Direct calls on a blank project, and existing projects without memory

**Files:**
- Modify: `plugins/project-design/skills/project-framing/SKILL.md:62-65`
- Modify: `plugins/project-design/skills/functional-design/SKILL.md:64-68`
- Modify: `plugins/project-design/skills/product-backlog/SKILL.md:59-62`
- Modify: `plugins/project-design/skills/meeting/SKILL.md:58-62`, refusals table `:135-136`
- Modify: `plugins/project-design/skills/project-design/references/welcome.md` (`## Existing Project Without Memory`)
- Test: `development/tests/tools/test_welcome_contract.py`, `development/tests/tools/test_meeting_contract.py`

**Interfaces:**
- Consumes: `welcome.md` (Task 3), `project_status.py welcome` (Task 1),
  block statuses `current`, `outdated`, `modified`, `absent`,
  `missing_file` (Task 2).

- [ ] **Step 1: Write the failing contract tests**: each of the four skills
  runs `project_status.py welcome` when the project has no
  `.project-design/`, links `../project-design/references/welcome.md`, and
  continues its own work after the « Oui » (`product-backlog` then proposes
  `functional-design` when no backlog exists); no skill keeps its old
  separate consent for a blank project; `meeting`'s refusals table no longer
  stops on a blank project. `welcome.md` `## Existing Project Without Memory`:
  at the first validated step of the conversation, explain that the memory
  keeps itself and ask whether to create it with the `CLAUDE.md` and
  `AGENTS.md` blocks; a refusal writes nothing and the question comes back
  at most once per conversation; an `outdated` block is updated with
  `--replace-blocks` on agreement; a block edited by hand is reported, never
  rewritten.

- [ ] **Step 2: Run and watch them fail.**

- [ ] **Step 3: Edit the four skills and `welcome.md`**; bump `meeting` to 0.2
  in its Status line (the other three are bumped in Task 5, which also
  edits them).

- [ ] **Step 4: Run the contract files, then the full suite** — Expected: PASS.

---

### Task 5: Automatic memory at validated steps, next step line, native memory wording

**Files:**
- Modify: `plugins/project-design/shared/quality-rules/README.md` « Project Memory » section (`:272-310`)
- Modify: `plugins/project-design/skills/project-design/SKILL.md` (section « 10. Use the Project Memory » and the never-list near the end)
- Modify: `plugins/project-design/skills/project-framing/SKILL.md:797-808` and its validation points
- Modify: `plugins/project-design/skills/functional-design/SKILL.md:615-626` and its step agreements
- Modify: `plugins/project-design/skills/product-backlog/SKILL.md:363-374` and its delivery
- Modify: `plugins/project-design/skills/meeting/SKILL.md:37-42`, `:141` and the end of its filing
- Modify: `plugins/project-design/skills/project-memory/SKILL.md` (presentation: onboarding, consolidation, recovery; automatic entries come from the business skills)
- Test: `development/tests/tools/test_memory_rules_contract.py`, `development/tests/tools/test_project_memory.py`

**Interfaces:**
- Consumes: `project_memory.py apply --input - --confirmed` with the plan
  keys `journal` (`request`, `result`, `files`, `decisions`) and `decisions`
  (`decision`, `scope`, `decider`, `source`); `project_status.py status`
  (Task 1); `welcome.md` `## Existing Project Without Memory` (Task 4).

- [ ] **Step 1: Write the failing tests**
  - Shared rules (`test_memory_rules_contract.py`): the « Project Memory »
    section defines a validated step as an existing agreement point
    (question batch closure and framing iteration, Canvas approval, each
    step agreement and the full drafting agreement of the Functional
    Design, delivery of the Functional Design or the backlog, a meeting
    filed); at a validated step the journal entry is written without a
    question through `project_memory.py apply`; the decisions and facts to
    remember are listed in the message that asks for the step's agreement
    and saved by the same « oui », as the user validated them, or not at
    all; outside validated steps nothing is written and a decision is
    proposed at the next validated step; `chatbot` and the `document-*`
    skills never write the memory; the native memory sentence of
    R-native-memory. Remove the pins on "A skill other than `project-memory`
    never writes the memory itself" and "Never write the memory yourself"
    for the five writing skills (keep it for `chatbot` and `document-*`).
  - Each of `project-design`, `project-framing`, `functional-design`,
    `product-backlog`, `meeting` links the rule, ends a validated step with
    one line saying what was noted, and ends a step or delivery with «
    Prochaine étape conseillée » taken from `project_status.py status` with
    the prompt to type and at most two other options, never at each message.
  - `test_project_memory.py`: two `apply` plans with a journal entry for the
    same author and day append two entries to the same file
    (Review Focus 4).

- [ ] **Step 2: Run and watch them fail.**

- [ ] **Step 3: Rewrite the rules and the five skills**: one procedure in the
  shared rules (validated step → list in the agreement message → same « oui »
  → `apply` plan with the journal entry and the validated decisions → one
  line « noté dans le journal » → « Prochaine étape conseillée »); memory not
  initialized → the `welcome.md` offer instead, nothing written on refusal;
  plan refused by `plugin.lock` → report, no retry; consolidation warning
  from `check-memory` → propose `project-memory`. Native memory bullet:
  "No plugin script reads, writes, lists, or moves `~/.claude/` or
  `~/.codex/` (the scripts refuse such paths), and no skill copies project
  content there or disables native memory. The agent keeps using its native
  memory as it normally does, including while a skill runs." The
  `project-design` never-list says the same in one line. Bump the Status
  lines: `project-framing` 0.22, `functional-design` 0.19,
  `product-backlog` 0.6, `project-memory` 0.4.

- [ ] **Step 4: Run the test files, then the full suite** — Expected: PASS.

---

### Task 6: Versions and documentation

**Files:**
- Modify: `plugins/project-design/.claude-plugin/plugin.json` (`2.2.0`), `plugins/project-design/.codex-plugin/plugin.json` (`2.2.0+codex.<YYYYMMDDHHMMSS>` at implementation time), `plugins/project-design/skills/project-design/scripts/plugin_version.py` (`2.2.0`)
- Modify: `development/tests/tools/test_plugin_version.py` and any test pinning a methodology version
- Modify: `development/documentation/USER_GUIDE.md`, `README.md` (EN and FR), `development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md`, `CHANGELOG.md` (`## [2.2.0] - 2026-12-24`), `plugins/project-design/README.md`, `development/PROJECT_CONTEXT.md` (dated 2.2.0 section and durable bullets, without test counts or replay result yet)
- Modify: manual recipes `development/tests/manual/{project-design,project-framing,functional-design,product-backlog,meeting,project-memory}.md`

- [ ] **Step 1: Write the failing tests**: version pins expect 2.2.0 and the
  new methodology versions; a documentation contract test checks that the
  USER_GUIDE and both README languages describe the welcome question, the
  automatic journal, the « Prochaine étape conseillée » line, « où en
  est-on ? », and say that native memory keeps working as usual.
- [ ] **Step 2: Run and watch them fail.**
- [ ] **Step 3: Update the versions and the documents**; the recipes gain the
  cases of spec section 8 (welcome in French and English, refusal,
  non-empty project, first recommended step, end of step with journal and
  decision) under new IDs, without renumbering existing ones.
- [ ] **Step 4: Run the full suite, `claude plugin validate`, the Codex JSON
  check and the skill validator on the ten skills** — Expected: all PASS.

---

### After Task 6 (controller)

Targeted replay, short, fixtures only (`development/tests/fixtures/new-application/`,
project « Démo »), raw outputs under `.local/test-runs/2026-12-24-onboarding/`:
welcome in French and in English, « Non », non-empty project, first
recommended step, end of a step with its journal entry and one decision
validated with the step.
