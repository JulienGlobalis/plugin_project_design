from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


TOOLS = Path(__file__).resolve().parent
REPOSITORY_ROOT = TOOLS.parents[2]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"
CLI = SCRIPTS / "layout_migration.py"
for path in (str(TOOLS), str(SCRIPTS)):
    if path not in sys.path:
        sys.path.insert(0, path)

import layout_migration  # noqa: E402
import project_memory  # noqa: E402
import project_paths  # noqa: E402
import source_fixtures as fixtures  # noqa: E402
import source_sync  # noqa: E402
from project_paths import Layout  # noqa: E402
from test_memory_guard import AUDIT_RUNNER  # noqa: E402


# Loading block written by plugin 1.0.0 in CLAUDE.md, copied as text from
# project_memory.block_text("fr", "claude") at commit 9308ff7 (not rebuilt
# with legacy_block_text, so that the comparison proves something).
CLAUDE_BLOCK_1_0_0 = (
    "<!-- project-design:memory:start -->\n"
    "## Mémoire de projet (project-design)\n"
    "\n"
    "@_project-design/memory/memoire.md\n"
    "\n"
    "- Cette mémoire de projet est partagée par Git entre les chefs de projet : contexte, vocabulaire, consignes communes, décisions (`_project-design/memory/decisions.md`) et journal (`_project-design/memory/journal/`).\n"
    "- Elle s'ajoute à ta mémoire native, qui garde les préférences personnelles et les informations propres au poste.\n"
    "- Une information de projet partagée va dans la mémoire de projet ; la mémoire native peut y renvoyer, sans la recopier.\n"
    "- En cas de contradiction sur un fait du projet, la mémoire de projet fait foi : signale l'écart au lieu de trancher.\n"
    "- La mémoire de projet ne change qu'après validation de l'utilisateur, avec le skill `project-memory`.\n"
    "<!-- project-design:memory:end -->\n"
)
CLAUDE_INTRO = "# Consignes\n\nLes sources sont dans `_sources/`.\n\n"
CLAUDE_TEXT = CLAUDE_INTRO + CLAUDE_BLOCK_1_0_0

# A block the user changed by hand: reported, never overwritten.
AGENTS_TEXT = (
    "# Consignes Codex\n"
    "\n"
    "<!-- project-design:memory:start -->\n"
    "## Mémoire de projet (project-design)\n"
    "\n"
    "Au début de chaque session, lis `_project-design/memory/memoire.md`, puis le journal du jour.\n"
    "<!-- project-design:memory:end -->\n"
)

CANVAS = """# Canvas Démo — Portail de demandes

| Propriété | Valeur |
|---|---|
| Titre | Canvas Démo |
| Sous-titre | Portail de demandes |
| Version | 1.0 |
| Date de la version | 01/12/2026 |

## 1. Contexte métier

Le cahier des charges est rangé dans `_sources/CCTP/`.
Le document Word est `_project-design/documents/project-canvas.docx`.
"""

BACKLOG = """# Backlog Démo — Portail de demandes

| Propriété | Valeur |
|---|---|
| Titre | Backlog Démo |
| Sous-titre | Portail de demandes |

## User Stories

| ID | EPIC | User Story |
|---|---|---|
| US-001 | EPIC-001 | Déposer une demande |
"""

MEMOIRE = """# Mémoire du projet

## Sources

Les documents du client sont dans `_sources/CCTP/`.
"""

DECISIONS = """# Registre des décisions

| ID | Date | Décision | Portée | Décideur | Source | Statut | Remplacée par |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DEC-001 | 2026-12-01 | Garder les originaux dans `_sources/` | Projet | Client | Atelier | active |  |
"""

JOURNAL_NAME = "2026-12-01-alice.md"
JOURNAL = """# Journal du 2026-12-01 — alice

## 10:00

- Demande : ranger le CCTP.
- Résultat : copié dans `_sources/CCTP/`.
"""

SOURCE_NAME = "Cahier des charges Démo.docx"
BACKLOG_SHEET = "Backlog Démo – Vue détaillée – v1.0.xlsx"
DOCUMENT_MOVES = [
    {"from": f"_project-design/documents/{BACKLOG_SHEET}", "to": f"documents/product-backlog/{BACKLOG_SHEET}"},
    {"from": "_project-design/documents/notes.txt", "to": "documents/notes.txt"},
    {"from": "_project-design/documents/project-canvas.docx", "to": "documents/project-canvas/project-canvas.docx"},
    {"from": "_project-design/documents/project-canvas.md", "to": "documents/project-canvas/project-canvas.md"},
]
RENAMES = [
    {"from": "_project-design", "to": ".project-design"},
    {"from": "_sources", "to": "sources"},
]
CURRENT = Layout(False, ".project-design", "sources")


def legacy_state(root: Path) -> dict:
    """Schema-5 workflow state as plugin 1.0.0 left it."""
    return {
        "schema_version": 5,
        "phase": "complete",
        "consent": {"confirmed": True, "confirmed_at": "2026-12-01T09:00:00+00:00"},
        "stage": "project-framing",
        "delivery": {
            "markdown_path": "_project-design/project-canvas.md",
            "additional_format": "docx",
            "template_mode": "default",
            "template_reference": None,
        },
        "inputs": {"description_provided": True, "documents_provided": True},
        "source_workspace": {"mode": "centralized", "path": "_sources", "gitignored": True},
        "framing": {
            "iterations": [],
            "active_iteration": None,
            "canvas_approved": True,
            # Versions before 2.0.0 stored this key as an absolute path.
            "canvas_path": str(root / "_project-design" / "project-canvas.md"),
        },
        "document": {"file": "_project-design/documents/project-canvas.docx", "url": None},
        "canvas_freeze": {"frozen": None, "decided_at": None},
        "history": [{"event": "workflow_started", "at": "2026-12-01T09:00:00+00:00"}],
        "created_at": "2026-12-01T09:00:00+00:00",
        "updated_at": "2026-12-01T09:00:00+00:00",
    }


def put(root: Path, relative: str, content: str | bytes) -> Path:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding="utf-8")
    return path


def lock_text(minimum: str) -> str:
    return json.dumps(
        {"memory_format": 1, "minimum_plugin_version": minimum}, indent=2, sort_keys=True
    ) + "\n"


def legacy_project(root: Path) -> Path:
    """A fictional « Démo » project as plugin 1.0.0 left it."""
    put(root, "_project-design/project-canvas.md", CANVAS)
    put(root, "_project-design/product-backlog.md", BACKLOG)
    put(root, "_project-design/project-design-state.json",
        json.dumps(legacy_state(root), ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    put(root, "_project-design/plugin.lock", lock_text("1.0.0"))
    put(root, "_project-design/memory/memoire.md", MEMOIRE)
    put(root, "_project-design/memory/decisions.md", DECISIONS)
    put(root, f"_project-design/memory/journal/{JOURNAL_NAME}", JOURNAL)
    put(root, "_project-design/documents/project-canvas.md", "# Canvas Démo — Portail de demandes\n\nDocument rendu.\n")
    put(root, "_project-design/documents/project-canvas.docx", b"PK fictional Word document")
    put(root, f"_project-design/documents/{BACKLOG_SHEET}", b"PK fictional spreadsheet")
    put(root, "_project-design/documents/notes.txt", "Notes de réunion Démo.\n")
    fixtures.docx(root / "_sources" / "CCTP" / SOURCE_NAME)
    source_sync.sync_sources(root)
    put(root, "CLAUDE.md", CLAUDE_TEXT)
    put(root, "AGENTS.md", AGENTS_TEXT)
    put(root, ".gitignore", "/_sources/\n.DS_Store\n")
    return root


def tree_digest(directory: Path) -> dict[str, str]:
    if not directory.exists():
        return {}
    return {
        path.relative_to(directory).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(directory.rglob("*")) if path.is_file()
    }


def all_paths(directory: Path) -> list[str]:
    return sorted(path.relative_to(directory).as_posix() for path in directory.rglob("*"))


class MigrationCase(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.base = Path(self.directory.name).resolve()
        self.root = self.project("project")

    def project(self, name: str) -> Path:
        root = self.base / name
        root.mkdir()
        return legacy_project(root)

    def migrate(self, root: Path | None = None, confirmed: bool = True, use_existing: bool = False) -> dict:
        return layout_migration.migrate_layout(
            root or self.root, confirmed=confirmed, use_existing=use_existing
        )

    def snapshot(self, root: Path | None = None) -> tuple[dict[str, str], list[str]]:
        root = root or self.root
        return tree_digest(root), all_paths(root)

    def cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", str(CLI), "migrate-layout", "--project-root", str(self.root), *arguments],
            capture_output=True, text=True, check=False,
        )

    def state(self) -> dict:
        return json.loads((self.root / ".project-design/project-design-state.json").read_text(encoding="utf-8"))

    def assert_fully_migrated(self) -> None:
        self.assertEqual(project_paths.detect(self.root), "current")
        for gone in ("_project-design", "_sources", ".project-design/documents"):
            self.assertFalse((self.root / gone).exists(), gone)
        for move in DOCUMENT_MOVES:
            self.assertTrue((self.root / move["to"]).is_file(), move["to"])
        self.assertTrue((self.root / "sources/CCTP" / SOURCE_NAME).is_file())
        self.assertTrue(source_sync.sync_sources(self.root, check=True)["in_sync"])


class CheckTests(MigrationCase):
    def test_check_changes_nothing(self) -> None:
        before = self.snapshot()
        result = self.migrate(confirmed=False)
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(result["layout_before"], "legacy")
        self.assertFalse(result["nothing_to_do"])
        self.assertEqual(result["blocked"], [])
        self.assertEqual(result["renames"], RENAMES)
        self.assertEqual(sorted(result["moves"], key=lambda move: move["from"]), DOCUMENT_MOVES)
        self.assertEqual(result["unclassified"], ["documents/notes.txt"])

    def test_confirmation_is_required(self) -> None:
        before = self.snapshot()
        refused = self.cli()
        self.assertEqual(refused.returncode, 2, refused.stderr)
        self.assertEqual(json.loads(refused.stdout)["status"], "error")
        checked = self.cli("--check")
        self.assertEqual(checked.returncode, 0, checked.stderr)
        payload = json.loads(checked.stdout)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["layout_before"], "legacy")
        self.assertEqual(self.snapshot(), before)


class MigrationTests(MigrationCase):
    def test_migration_renames_and_files_the_documents(self) -> None:
        result = self.migrate()
        self.assertEqual(result["renames"], RENAMES)
        self.assertEqual(sorted(result["moves"], key=lambda move: move["from"]), DOCUMENT_MOVES)
        self.assertEqual(result["unclassified"], ["documents/notes.txt"])
        for move in DOCUMENT_MOVES:
            self.assertTrue((self.root / move["to"]).is_file(), move["to"])
        for gone in ("_project-design", "_sources", ".project-design/documents"):
            self.assertFalse((self.root / gone).exists(), gone)
        canvas = (self.root / ".project-design/project-canvas.md").read_text(encoding="utf-8")
        self.assertIn("`sources/CCTP/`", canvas)
        self.assertIn("`documents/project-canvas/project-canvas.docx`", canvas)
        self.assertNotIn("_sources", canvas)
        self.assertNotIn("_project-design", canvas)
        self.assertIn(".project-design/project-canvas.md", result["rewrites"])
        self.assertIn(".project-design/memory/memoire.md", result["rewrites"])

    def test_index_copies_and_state_follow(self) -> None:
        state = json.loads((self.root / "_project-design/project-design-state.json").read_text(encoding="utf-8"))
        state["delivery"].update(template_mode="local", template_reference="_project-design/modeles/modele.dotx")
        put(self.root, "_project-design/modeles/modele.dotx", b"PK fictional template")
        put(self.root, "_project-design/project-design-state.json",
            json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
        self.migrate()
        index = json.loads((self.root / ".project-design/sources/index.json").read_text(encoding="utf-8"))
        self.assertTrue(index["sources"])
        for entry in index["sources"]:
            self.assertTrue(entry["path"].startswith("sources/"), entry["path"])
            for previous in entry["previous_paths"]:
                self.assertTrue(previous.startswith("sources/"), previous)
            copy = entry["markdown"]["path"]
            self.assertTrue(copy.startswith(".project-design/sources/md/"), copy)
            header, _ = source_sync.parse_copy((self.root / copy).read_text(encoding="utf-8"))
            self.assertEqual(header["source_path"], entry["path"])
        self.assertEqual(
            (self.root / ".project-design/sources/index.md").read_text(encoding="utf-8"),
            source_sync.render_index(index, CURRENT),
        )
        migrated = self.state()
        self.assertEqual(migrated["document"]["file"], "documents/project-canvas/project-canvas.docx")
        self.assertEqual(migrated["framing"]["canvas_path"], ".project-design/project-canvas.md")
        self.assertEqual(migrated["delivery"]["markdown_path"], ".project-design/project-canvas.md")
        self.assertEqual(migrated["delivery"]["template_reference"], ".project-design/modeles/modele.dotx")
        self.assertEqual(migrated["source_workspace"]["path"], "sources")
        self.assertEqual(migrated["history"][-1]["event"], "layout_migrated")
        self.assertTrue(source_sync.sync_sources(self.root, check=True)["in_sync"])

    def test_blocks_gitignore_and_mentions(self) -> None:
        agents = (self.root / "AGENTS.md").read_bytes()
        decisions = (self.root / "_project-design/memory/decisions.md").read_bytes()
        journal = (self.root / "_project-design/memory/journal" / JOURNAL_NAME).read_bytes()
        result = self.migrate()
        claude = (self.root / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("@.project-design/memory/memoire.md", claude)
        self.assertEqual(claude, CLAUDE_INTRO + project_memory.block_text("fr", "claude"))
        self.assertEqual((self.root / "AGENTS.md").read_bytes(), agents)
        self.assertEqual(result["blocks"], [
            {"file": "CLAUDE.md", "status": "updated"},
            {"file": "AGENTS.md", "status": "modified"},
        ])
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "/sources/\n.DS_Store\n")
        self.assertEqual(result["gitignore"], [{"from": "/_sources/", "to": "/sources/"}])
        self.assertEqual(result["mentions"], [
            {"file": ".project-design/memory/decisions.md", "line": 5},
            {"file": f".project-design/memory/journal/{JOURNAL_NAME}", "line": 6},
            {"file": "CLAUDE.md", "line": 3},
        ])
        self.assertEqual((self.root / ".project-design/memory/decisions.md").read_bytes(), decisions)
        self.assertEqual((self.root / ".project-design/memory/journal" / JOURNAL_NAME).read_bytes(), journal)

    def test_lock_minimum_is_raised_never_lowered(self) -> None:
        result = self.migrate()
        lock = json.loads((self.root / ".project-design/plugin.lock").read_text(encoding="utf-8"))
        self.assertEqual(lock, {"memory_format": 1, "minimum_plugin_version": "2.0.0"})
        self.assertEqual(result["lock"], {"before": "1.0.0", "after": "2.0.0"})
        newer = self.project("newer")
        put(newer, "_project-design/plugin.lock", lock_text("3.0.0"))
        result = self.migrate(newer)
        lock = json.loads((newer / ".project-design/plugin.lock").read_text(encoding="utf-8"))
        self.assertEqual(lock["minimum_plugin_version"], "3.0.0")
        self.assertEqual(result["lock"], {"before": "3.0.0", "after": "3.0.0"})
        unlocked = self.project("unlocked")
        (unlocked / "_project-design/plugin.lock").unlink()
        result = self.migrate(unlocked)
        lock = json.loads((unlocked / ".project-design/plugin.lock").read_text(encoding="utf-8"))
        self.assertEqual(lock, {"memory_format": 1, "minimum_plugin_version": "2.0.0"})
        self.assertEqual(result["lock"], {"before": None, "after": "2.0.0"})

    def test_older_plugin_is_warned_after_migration(self) -> None:
        self.migrate()
        with mock.patch.object(project_memory, "PLUGIN_VERSION", "1.0.0"):
            warnings = project_memory.lock_warnings(self.root)
        self.assertTrue(warnings)
        self.assertIn("2.0.0", warnings[0])

    def test_documents_to_generate_lists_missing_markdown(self) -> None:
        self.assertEqual(self.migrate(confirmed=False)["documents_to_generate"], ["product-backlog"])
        self.assertEqual(self.migrate()["documents_to_generate"], ["product-backlog"])

    def test_second_run_has_nothing_to_do(self) -> None:
        self.migrate()
        before = self.snapshot()
        checked = self.migrate(confirmed=False)
        again = self.migrate()
        self.assertTrue(checked["nothing_to_do"])
        self.assertTrue(again["nothing_to_do"])
        self.assertEqual(again["layout_before"], "current")
        self.assertEqual(self.snapshot(), before)

    def test_rewrite_only_touches_whole_folder_names(self) -> None:
        put(self.root, "_project-design/memory/memoire.md",
            "# Mémoire du projet\n\n"
            "Voir `my_sources/` et `notes_project-design/`.\n"
            "Le dossier `_sources` reste à l'utilisateur.\n")
        self.migrate()
        text = (self.root / ".project-design/memory/memoire.md").read_text(encoding="utf-8")
        self.assertIn("`my_sources/`", text)
        self.assertIn("`notes_project-design/`", text)
        self.assertIn("Le dossier `sources` reste", text)
        self.assertNotIn("`_sources`", text)


class BlockedTests(MigrationCase):
    def test_existing_targets_block_everything(self) -> None:
        put(self.root, "sources/autre.txt", "Un dossier de l'utilisateur.\n")
        before = self.snapshot()
        result = self.migrate()
        self.assertEqual(result["blocked"], [{"reason": "sources-not-empty", "path": "sources"}])
        self.assertEqual(self.snapshot(), before)

        # A file where a folder is expected is never used, even with the user's agreement.
        occupied = self.project("occupied")
        put(occupied, "sources", "Un fichier, pas un dossier.\n")
        before = self.snapshot(occupied)
        for use_existing in (False, True):
            result = self.migrate(occupied, use_existing=use_existing)
            self.assertEqual(result["blocked"], [{"reason": "target-exists", "path": "sources"}])
        self.assertEqual(self.snapshot(occupied), before)

        documents = self.project("documents")
        put(documents, "documents/ancien.docx", b"PK an older document")
        before = self.snapshot(documents)
        result = self.migrate(documents)
        self.assertEqual(result["blocked"], [{"reason": "documents-not-empty", "path": "documents"}])
        self.assertEqual(self.snapshot(documents), before)
        result = self.migrate(documents, use_existing=True)
        self.assertEqual(result["blocked"], [])
        self.assertTrue((documents / "documents/ancien.docx").is_file())
        self.assertTrue((documents / "documents/project-canvas/project-canvas.md").is_file())
        self.assertEqual(project_paths.detect(documents), "current")

    def test_agreed_sources_folder_receives_the_old_sources(self) -> None:
        own = put(self.root, "sources/autre.txt", "Un dossier de l'utilisateur.\n")
        own_bytes = own.read_bytes()
        result = self.migrate(use_existing=True)
        self.assertEqual(result["blocked"], [])
        self.assertEqual(result["renames"], [{"from": "_project-design", "to": ".project-design"}])
        self.assertIn({"from": "_sources/CCTP", "to": "sources/CCTP"}, result["moves"])
        self.assertEqual(own.read_bytes(), own_bytes)
        self.assertTrue((self.root / "sources/CCTP" / SOURCE_NAME).is_file())
        self.assertFalse((self.root / "_sources").exists())
        self.assertEqual(project_paths.detect(self.root), "current")
        index = source_sync.load_index(self.root, CURRENT)
        self.assertTrue(index["sources"])
        for entry in index["sources"]:
            self.assertTrue(entry["path"].startswith("sources/"), entry["path"])
        # The user's own file is not indexed yet: the sync is proposed later, so no in_sync check.

    def test_agreed_sources_folder_is_kept_when_there_are_no_old_sources(self) -> None:
        shutil.rmtree(self.root / "_sources")
        put(self.root, "sources/autre.txt", "Un dossier de l'utilisateur.\n")
        before = self.snapshot()
        result = self.migrate()
        self.assertEqual(result["blocked"], [{"reason": "sources-not-empty", "path": "sources"}])
        self.assertEqual(self.snapshot(), before)
        sources_before = self.snapshot(self.root / "sources")
        result = self.migrate(use_existing=True)
        self.assertEqual(result["blocked"], [])
        self.assertEqual(result["renames"], [{"from": "_project-design", "to": ".project-design"}])
        self.assertEqual(self.snapshot(self.root / "sources"), sources_before)
        self.assertEqual(project_paths.detect(self.root), "current")
        self.assertTrue((self.root / "documents/project-canvas/project-canvas.md").is_file())

    def test_taken_document_target_blocks_a_legacy_migration(self) -> None:
        put(self.root, "documents/project-canvas/project-canvas.md", "Ancien document.\n")
        before = self.snapshot()
        result = self.migrate(use_existing=True)
        self.assertEqual(result["blocked"], [
            {"reason": "document-exists", "path": "documents/project-canvas/project-canvas.md"},
        ])
        self.assertEqual(self.snapshot(), before)

    def test_project_without_workspace_has_nothing_to_do(self) -> None:
        empty = self.base / "empty"
        empty.mkdir()
        result = self.migrate(empty)
        self.assertEqual(result["layout_before"], "none")
        self.assertTrue(result["nothing_to_do"])
        self.assertEqual(all_paths(empty), [])


class MixedTests(MigrationCase):
    def test_mixed_project_brings_back_only_missing_files(self) -> None:
        self.migrate()
        source = self.root / "sources/CCTP" / SOURCE_NAME
        put(self.root, "sources/CCTP/note.txt", "version 2\n")
        put(self.root, "_sources/new.txt", "nouveau\n")
        put(self.root, f"_sources/CCTP/{SOURCE_NAME}", source.read_bytes())
        put(self.root, "_sources/CCTP/note.txt", "version 1\n")
        result = self.migrate()
        self.assertEqual(result["layout_before"], "mixed")
        self.assertEqual(result["renames"], [])
        self.assertEqual(result["moves"], [{"from": "_sources/new.txt", "to": "sources/new.txt"}])
        self.assertEqual(result["identical"], [
            {"path": f"_sources/CCTP/{SOURCE_NAME}", "same_as": f"sources/CCTP/{SOURCE_NAME}"},
        ])
        self.assertEqual(result["conflicts"], [
            {"path": "_sources/CCTP/note.txt", "target": "sources/CCTP/note.txt"},
        ])
        self.assertTrue((self.root / "sources/new.txt").is_file())
        self.assertFalse((self.root / "_sources/new.txt").exists())
        self.assertEqual((self.root / "_sources/CCTP/note.txt").read_text(encoding="utf-8"), "version 1\n")
        self.assertEqual((self.root / "sources/CCTP/note.txt").read_text(encoding="utf-8"), "version 2\n")
        self.assertTrue((self.root / "_sources/CCTP" / SOURCE_NAME).is_file())

    def test_rerun_after_interruption_completes_the_migration(self) -> None:
        os.rename(self.root / "_project-design", self.root / ".project-design")
        result = self.migrate()
        self.assertEqual(result["layout_before"], "mixed")
        self.assertEqual(result["renames"], [{"from": "_sources", "to": "sources"}])
        self.assert_fully_migrated()
        self.assertEqual(self.state()["document"]["file"], "documents/project-canvas/project-canvas.docx")
        self.assertIn("@.project-design/memory/memoire.md", (self.root / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_rerun_finishes_a_project_without_a_sources_folder(self) -> None:
        # Without _sources/, a run stopped right after the workspace rename
        # leaves a project that already looks current: a rerun still finishes it.
        shutil.rmtree(self.root / "_sources")
        os.rename(self.root / "_project-design", self.root / ".project-design")
        self.assertEqual(project_paths.detect(self.root), "current")
        self.assertFalse(self.migrate(confirmed=False)["nothing_to_do"])
        self.migrate()
        for gone in ("_project-design", ".project-design/documents"):
            self.assertFalse((self.root / gone).exists(), gone)
        for move in DOCUMENT_MOVES:
            self.assertTrue((self.root / move["to"]).is_file(), move["to"])
        self.assertEqual(self.state()["document"]["file"], "documents/project-canvas/project-canvas.docx")
        self.assertEqual(self.state()["history"][-1]["event"], "layout_migrated")
        self.assertIn("@.project-design/memory/memoire.md", (self.root / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertTrue(self.migrate(confirmed=False)["nothing_to_do"])

    def test_failed_step_reports_what_was_done_and_a_rerun_finishes(self) -> None:
        real_rename = os.rename

        def rename(source, target, *arguments, **keywords):
            if Path(source).name == "_sources":
                raise PermissionError("simulated failure")
            return real_rename(source, target, *arguments, **keywords)

        output = io.StringIO()
        with mock.patch.object(os, "rename", rename), contextlib.redirect_stdout(output):
            code = layout_migration.main(
                ["migrate-layout", "--confirmed", "--project-root", str(self.root)]
            )
        self.assertEqual(code, 2)
        payload = json.loads(output.getvalue())
        self.assertEqual(payload["status"], "error")
        self.assertIn("simulated failure", payload["error"])
        self.assertTrue(any(".project-design" in step for step in payload["done"]), payload["done"])
        self.assertEqual(project_paths.detect(self.root), "mixed")
        self.migrate()
        self.assert_fully_migrated()


class LinkTests(MigrationCase):
    """Symbolic links in the workspace: never followed into the native memory or
    out of the project, and never replaced by a regular file."""

    def audited(self, home: Path, *arguments: str) -> tuple[int, dict, list[str]]:
        """Run the command with a fake HOME, under the audit hook of test_memory_guard."""
        runner = self.base / "runner" / "audit.py"
        runner.parent.mkdir(exist_ok=True)
        runner.write_text(AUDIT_RUNNER, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-I", str(runner), str(CLI), "migrate-layout",
             "--project-root", str(self.root), *arguments],
            capture_output=True, text=True, check=False,
            env={**os.environ, "HOME": str(home)},
        )
        marker = [line for line in result.stderr.splitlines() if line.startswith("NATIVE_ACCESS=")]
        self.assertTrue(marker, result.stderr)
        return result.returncode, json.loads(result.stdout), json.loads(marker[-1].split("=", 1)[1])

    def test_memory_linked_into_the_native_memory_is_refused(self) -> None:
        # A fake HOME in the temporary directory: the real ~/.claude is never used.
        home = self.base / "home"
        native = home / ".claude/projects/demo/memory"
        native.parent.mkdir(parents=True)
        memory = self.root / "_project-design/memory"
        os.rename(memory, native)
        os.symlink(native, memory)
        native_before = tree_digest(native)
        before = self.snapshot()
        for flag in ("--check", "--confirmed"):
            with self.subTest(flag=flag):
                code, output, accesses = self.audited(home, flag)
                self.assertEqual(code, 2, output)
                self.assertEqual(output["status"], "error")
                self.assertIn("native memory", output["error"])
                self.assertIn("_project-design/memory", output["error"])
                self.assertEqual(accesses, [])
        self.assertEqual(tree_digest(native), native_before)
        self.assertEqual(self.snapshot(), before)

    def test_links_inside_the_project_stay_links(self) -> None:
        shared = self.root / "shared"
        shared.mkdir()
        names = ("project-canvas.md", "plugin.lock", "project-design-state.json")
        for name in names:
            link = self.root / "_project-design" / name
            os.rename(link, shared / name)
            os.symlink(os.path.join("..", "shared", name), link)
        self.migrate()
        for name in names:
            self.assertTrue((self.root / ".project-design" / name).is_symlink(), name)
        canvas = (shared / "project-canvas.md").read_text(encoding="utf-8")
        self.assertIn("`sources/CCTP/`", canvas)
        self.assertIn("`documents/project-canvas/project-canvas.docx`", canvas)
        lock = json.loads((shared / "plugin.lock").read_text(encoding="utf-8"))
        self.assertEqual(lock["minimum_plugin_version"], "2.0.0")
        state = json.loads((shared / "project-design-state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["source_workspace"]["path"], "sources")
        self.assertEqual(state["history"][-1]["event"], "layout_migrated")


if __name__ == "__main__":
    unittest.main()
