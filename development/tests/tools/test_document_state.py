from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"
sys.path.insert(0, str(SCRIPTS))

import document_state  # noqa: E402
from init_workspace import WorkspaceError  # noqa: E402

CANVAS = """# Project Canvas — Démo

| Propriété | Valeur |
|---|---|
| Titre | Project Canvas |
| Sous-titre | Démo |
| Version | 1.0 |
| Date de la version | 10/12/2026 |

## 1. Contexte

Un portail de demandes.
"""

BACKLOG = """# Product Backlog — Démo

| Propriété | Valeur |
|---|---|
| Titre | Backlog produit |
| Sous-titre | Démo |

## User Stories

| ID | EPIC | User Story | Valeur (taille T-shirt) | Effort (jours idéaux) | Priorité (1 à 5) |
|---|---|---|---|---|---|
| US-001 | EPIC-001 | Lister | M |  |  |
| US-002 | EPIC-001 | Créer |  |  |  |
"""


class DocumentStateTest(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / ".project-design").mkdir()

    def put(self, relative: str, text: str) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def canvas(self) -> None:
        self.put(".project-design/project-canvas.md", CANVAS)
        self.put("documents/project-canvas/project-canvas.md", CANVAS)

    def backlog(self) -> None:
        self.put(".project-design/product-backlog.md", BACKLOG)
        self.put("documents/product-backlog/product-backlog.md", BACKLOG)

    def test_record_then_check_is_up_to_date(self) -> None:
        self.canvas()
        document_state.record(self.root, "project-canvas")
        status = document_state.document_status(self.root, "project-canvas")
        self.assertTrue(status["registered"])
        self.assertIs(status["stale"], False)
        self.assertIs(status["edited"], False)
        self.assertEqual(status["values_pending"], [])
        self.assertEqual(status["document"], "documents/project-canvas/project-canvas.md")

    def test_changed_working_file_makes_the_document_stale(self) -> None:
        self.canvas()
        document_state.record(self.root, "project-canvas")
        self.put(".project-design/project-canvas.md", CANVAS + "\nNouveau.\n")
        status = document_state.document_status(self.root, "project-canvas")
        self.assertIs(status["stale"], True)
        self.assertIs(status["edited"], False)

    def test_hand_edit_is_detected(self) -> None:
        self.canvas()
        document_state.record(self.root, "project-canvas")
        self.put("documents/project-canvas/project-canvas.md", CANVAS.replace("Un portail", "Mon portail"))
        self.assertIs(document_state.document_status(self.root, "project-canvas")["edited"], True)

    def test_typed_backlog_values_are_pending_not_edits(self) -> None:
        self.backlog()
        document_state.record(self.root, "product-backlog")
        typed = BACKLOG.replace("| US-002 | EPIC-001 | Créer |  |  |  |", "| US-002 | EPIC-001 | Créer |  | 3 |  |")
        self.put("documents/product-backlog/product-backlog.md", typed + "| Total |  |  |  | 3 |  |\n")
        status = document_state.document_status(self.root, "product-backlog")
        self.assertIs(status["edited"], False)
        self.assertEqual(status["values_pending"],
                         [{"id": "US-002", "column": "Effort", "document": "3", "working": ""}])

    def test_cleared_backlog_value_is_pending_when_registered_and_not_stale(self) -> None:
        self.backlog()
        document_state.record(self.root, "product-backlog")
        self.put("documents/product-backlog/product-backlog.md",
                 BACKLOG.replace("| Lister | M |", "| Lister |  |"))
        status = document_state.document_status(self.root, "product-backlog")
        self.assertIs(status["edited"], False)
        self.assertEqual(status["values_pending"],
                         [{"id": "US-001", "column": "Valeur", "document": "", "working": "M"}])

    def test_cleared_backlog_value_is_not_reported_when_stale_or_unregistered(self) -> None:
        self.backlog()
        self.put("documents/product-backlog/product-backlog.md",
                 BACKLOG.replace("| Lister | M |", "| Lister |  |"))
        self.assertEqual(document_state.document_status(self.root, "product-backlog")["values_pending"], [])
        # After a spreadsheet import the working file holds values the document never had.
        self.put(".project-design/product-backlog.md", BACKLOG.replace("| Lister | M |", "| Lister |  |"))
        document_state.record(self.root, "product-backlog")
        self.put(".project-design/product-backlog.md", BACKLOG)
        status = document_state.document_status(self.root, "product-backlog")
        self.assertIs(status["stale"], True)
        self.assertEqual(status["values_pending"], [])

    def test_other_backlog_cell_change_is_an_edit(self) -> None:
        self.backlog()
        document_state.record(self.root, "product-backlog")
        self.put("documents/product-backlog/product-backlog.md", BACKLOG.replace("| Créer |", "| Créer vite |"))
        self.assertIs(document_state.document_status(self.root, "product-backlog")["edited"], True)

    def test_registry_is_stable_and_has_no_timestamp(self) -> None:
        self.backlog()
        document_state.record(self.root, "product-backlog")
        registry = self.root / ".project-design/documents.json"
        first = registry.read_bytes()
        document_state.record(self.root, "product-backlog")
        self.assertEqual(first, registry.read_bytes())
        data = json.loads(first)
        self.assertEqual(data["schema_version"], 1)
        entry = data["documents"]["product-backlog"]
        self.assertEqual(sorted(entry), ["content_sha256", "document", "document_sha256", "working_file", "working_sha256"])
        self.assertTrue(first.endswith(b"}\n"))

    def test_unregistered_document_is_reported_as_unknown(self) -> None:
        self.canvas()
        status = document_state.document_status(self.root, "project-canvas")
        self.assertIs(status["registered"], False)
        self.assertIsNone(status["edited"])
        self.assertIsNone(status["stale"])
        self.assertTrue(status["exists"])
        self.assertTrue(status["working_exists"])

    def test_misplaced_documents_are_found_by_name_and_title(self) -> None:
        self.backlog()
        self.put("documents/project-canvas.docx", "x")
        self.put("documents/Backlog produit – Démo – v1.0.xlsx", "x")
        self.put("documents/notes.txt", "x")
        self.put("documents/.hidden", "x")
        self.put("documents/functional-design/product-backlog-copy.md", "x")
        found = {(item["path"], item["deliverable"], item["expected"]) for item in document_state.misplaced_documents(self.root)}
        self.assertEqual(found, {
            ("documents/project-canvas.docx", "project-canvas", "documents/project-canvas/"),
            ("documents/Backlog produit – Démo – v1.0.xlsx", "product-backlog", "documents/product-backlog/"),
            ("documents/functional-design/product-backlog-copy.md", "product-backlog", "documents/product-backlog/"),
        })

    def test_move_document_never_overwrites(self) -> None:
        self.put("documents/project-canvas.docx", "new")
        with self.assertRaises(WorkspaceError):
            document_state.move_document(self.root, "documents/project-canvas.docx", False)
        result = document_state.move_document(self.root, "documents/project-canvas.docx", True)
        self.assertEqual(result["to"], "documents/project-canvas/project-canvas.docx")
        self.assertEqual((self.root / result["to"]).read_text(), "new")
        self.put("documents/project-canvas.docx", "again")
        with self.assertRaises(WorkspaceError):
            document_state.move_document(self.root, "documents/project-canvas.docx", True)
        self.assertEqual((self.root / result["to"]).read_text(), "new")

    def test_legacy_project_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as legacy:
            (Path(legacy) / "_project-design").mkdir()
            with self.assertRaisesRegex(WorkspaceError, "migrate-layout"):
                document_state.document_status(Path(legacy), "project-canvas")
            result = subprocess.run([sys.executable, "-I", str(SCRIPTS / "document_state.py"), "check-all",
                                     "--project-root", legacy], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 2)
            self.assertIn("migrate-layout", result.stdout)

    def test_document_titles_read_both_layouts(self) -> None:
        self.backlog()
        self.assertEqual(document_state.document_titles(self.root), {"product-backlog": "Backlog produit"})
        with tempfile.TemporaryDirectory() as legacy:
            path = Path(legacy) / "_project-design/project-canvas.md"
            path.parent.mkdir()
            path.write_text(CANVAS, encoding="utf-8")
            self.assertEqual(document_state.document_titles(Path(legacy)), {"project-canvas": "Project Canvas"})

    def test_crlf_copies_are_neither_stale_nor_edited(self) -> None:
        for deliverable, write in (("project-canvas", self.canvas), ("product-backlog", self.backlog)):
            files = [self.root / f".project-design/{deliverable}.md",
                     self.root / f"documents/{deliverable}/{deliverable}.md"]
            for recorded, checked in ((b"\n", b"\r\n"), (b"\r\n", b"\n")):
                with self.subTest(deliverable=deliverable, recorded=recorded, checked=checked):
                    write()
                    for path in files:
                        path.write_bytes(path.read_bytes().replace(b"\n", recorded))
                    document_state.record(self.root, deliverable)
                    for path in files:
                        path.write_bytes(path.read_bytes().replace(recorded, b"\n").replace(b"\n", checked))
                    status = document_state.document_status(self.root, deliverable)
                    self.assertIs(status["stale"], False)
                    self.assertIs(status["edited"], False)
                    self.assertEqual(status["values_pending"], [])

    def test_record_needs_both_files(self) -> None:
        self.put(".project-design/project-canvas.md", CANVAS)
        with self.assertRaises(WorkspaceError):
            document_state.record(self.root, "project-canvas")


if __name__ == "__main__":
    unittest.main()
