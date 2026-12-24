from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"
sys.path.insert(0, str(SCRIPTS))

import document_content  # noqa: E402
import document_state  # noqa: E402
from source_fixtures import docx_with, xlsx_with  # noqa: E402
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
        self.assertEqual(data["schema_version"], 2)
        entry = data["documents"]["product-backlog"]
        self.assertEqual(sorted(entry), ["members", "working_file"])
        self.assertEqual(
            sorted(entry["members"]["markdown"]),
            ["active", "content_sha256", "document_sha256", "location", "refused_revision", "refused_sha256",
             "revision", "snapshot", "working_sha256"])
        self.assertTrue(first.endswith(b"}\n"))

    def write_registry(self, payload: dict) -> None:
        self.put(".project-design/documents.json", json.dumps(payload, indent=2, sort_keys=True) + "\n")

    def write_state(self, delivery: dict, selected: bool) -> None:
        history = [{"event": "delivery_selected", "at": "2026-12-24T10:00:00Z"}] if selected else []
        self.put(".project-design/project-design-state.json",
                 json.dumps({"delivery": delivery, "history": history}))

    def test_schema_one_registry_is_read_as_the_markdown_member(self) -> None:
        self.canvas()
        document_state.record(self.root, "project-canvas")
        old = document_state.read_registry(self.root)["project-canvas"]["members"]["markdown"]
        self.write_registry({"schema_version": 1, "documents": {"project-canvas": {
            "document": "documents/project-canvas/project-canvas.md",
            "document_sha256": old["document_sha256"],
            "working_file": ".project-design/project-canvas.md",
            "working_sha256": old["working_sha256"]}}})
        before = document_state.document_status(self.root, "project-canvas")
        self.assertIs(before["stale"], False)
        self.assertIs(before["edited"], False)
        document = self.root / "documents/project-canvas/project-canvas.md"
        document.write_text(CANVAS + "Ajout.\n", encoding="utf-8")
        after = document_state.document_status(self.root, "project-canvas")
        self.assertIs(after["stale"], False)
        self.assertIs(after["edited"], True)
        document.write_text(CANVAS, encoding="utf-8")
        document_state.record(self.root, "project-canvas")
        data = json.loads((self.root / ".project-design/documents.json").read_text(encoding="utf-8"))
        self.assertEqual(data["schema_version"], 2)
        member = data["documents"]["project-canvas"]["members"]["markdown"]
        self.assertEqual(member["document_sha256"], old["document_sha256"])
        self.assertEqual(member["location"], "documents/project-canvas/project-canvas.md")
        self.assertEqual(member["snapshot"], ".project-design/snapshots/project-canvas/markdown.md")

    def test_set_formats_records_markdown_first_in_canonical_order(self) -> None:
        document_state.set_formats(self.root, "functional-design", ["google-docs", "docx"])
        self.assertEqual(document_state.formats(self.root, "functional-design"),
                         {"formats": ["markdown", "docx", "google-docs"], "source": "registry", "template": None})

    def test_set_formats_refuses_a_format_not_allowed(self) -> None:
        with self.assertRaises(WorkspaceError):
            document_state.set_formats(self.root, "project-canvas", ["xlsx"])
        document_state.set_formats(self.root, "product-backlog", ["docx"])

    def test_removed_format_deactivates_its_member_and_keeps_its_file(self) -> None:
        self.canvas()
        document_state.record(self.root, "project-canvas")
        word = self.put("documents/project-canvas/Démo.docx", "x")
        data = json.loads((self.root / ".project-design/documents.json").read_text(encoding="utf-8"))
        data["documents"]["project-canvas"]["members"]["docx"] = {
            "location": "documents/project-canvas/Démo.docx", "document_sha256": "a", "working_sha256": "b",
            "snapshot": None, "active": True, "refused_sha256": None}
        self.write_registry(data)
        document_state.set_formats(self.root, "project-canvas", ["docx"])
        document_state.set_formats(self.root, "project-canvas", [])
        registry = document_state.read_registry(self.root)["project-canvas"]
        self.assertIs(registry["members"]["docx"]["active"], False)
        self.assertTrue(word.is_file())
        self.assertEqual(document_state.formats(self.root, "project-canvas")["formats"], ["markdown"])
        document_state.set_formats(self.root, "project-canvas", ["docx"])
        self.assertIs(document_state.read_registry(self.root)["project-canvas"]["members"]["docx"]["active"], True)

    def test_formats_not_asked_yet(self) -> None:
        self.assertEqual(document_state.formats(self.root, "product-backlog"),
                         {"formats": None, "source": None, "template": None})

    def test_canvas_formats_fall_back_to_the_workflow_state(self) -> None:
        delivery = {"markdown_path": ".project-design/project-canvas.md", "additional_format": "docx",
                    "template_mode": "local", "template_reference": "modeles/canvas.docx"}
        self.write_state(delivery, True)
        self.assertEqual(document_state.formats(self.root, "project-canvas"), {
            "formats": ["markdown", "docx"], "source": "workflow-state",
            "template": {"mode": "local", "reference": "modeles/canvas.docx"}})
        self.write_state(delivery, False)
        self.assertEqual(document_state.formats(self.root, "project-canvas")["formats"], None)

    def test_set_formats_cli(self) -> None:
        def run(value: str) -> dict:
            done = subprocess.run(
                [sys.executable, "-I", str(SCRIPTS / "document_state.py"), "set-formats",
                 "--project-root", str(self.root), "--deliverable", "product-backlog", "--formats", value],
                capture_output=True, text=True, check=True)
            return json.loads(done.stdout)
        self.assertEqual(run("xlsx")["formats"], ["markdown", "xlsx"])
        registry = self.root / ".project-design/documents.json"
        first = registry.read_bytes()
        run("xlsx")
        self.assertEqual(first, registry.read_bytes())
        self.assertEqual(run("none")["formats"], ["markdown"])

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

    def titled(self, deliverable: str, title: str) -> None:
        self.put(f".project-design/{deliverable}.md", CANVAS.replace("| Titre | Project Canvas |", f"| Titre | {title} |"))

    def test_shared_title_never_makes_a_document_misplaced(self) -> None:
        self.titled("project-canvas", "Démo")
        self.titled("functional-design", "Démo")
        self.put("documents/functional-design/Démo – Conception fonctionnelle – v1.0.docx", "x")
        self.put("documents/project-canvas/Démo – Cadrage – v1.0.docx", "x")
        self.put("documents/Démo – Notes – v1.0.docx", "x")
        self.assertEqual(document_state.misplaced_documents(self.root), [])

    def test_name_matching_its_folder_title_is_never_misplaced(self) -> None:
        self.titled("functional-design", "Product-backlog fonctionnel")
        self.put("documents/functional-design/Product-backlog fonctionnel – Démo – v1.0.docx", "x")
        self.assertEqual(document_state.misplaced_documents(self.root), [])

    def test_registered_member_is_never_misplaced(self) -> None:
        self.titled("project-canvas", "Project Canvas")
        self.titled("functional-design", "Démo")
        location = "documents/project-canvas/Démo – Cadrage – v1.0.docx"
        self.put(location, "x")
        self.assertEqual([item["path"] for item in document_state.misplaced_documents(self.root)], [location])
        self.write_registry({"schema": 2, "documents": {"project-canvas": {"formats": ["docx"], "members": {
            "docx": {"location": location, "active": True, "document_sha256": "0" * 64}}}}})
        self.assertEqual(document_state.misplaced_documents(self.root), [])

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

    # ---- members, snapshots, refusal, renaming, adoption (2.1.0)

    WORD = "documents/project-canvas/Démo.docx"
    BLOCKS = [("h1", "Project Canvas — Démo"), ("h2", "1. Contexte"), "Un portail de demandes.", "Deuxième phrase."]

    def word_family(self, bold: bool = False) -> Path:
        self.canvas()
        document_state.set_formats(self.root, "project-canvas", ["docx"])
        path = self.root / self.WORD
        docx_with(path, self.BLOCKS, bold=bold)
        return path

    def test_record_markdown_writes_its_snapshot(self) -> None:
        self.canvas()
        document_state.record(self.root, "project-canvas")
        member = document_state.read_registry(self.root)["project-canvas"]["members"]["markdown"]
        self.assertEqual(member["snapshot"], ".project-design/snapshots/project-canvas/markdown.md")
        self.assertEqual((self.root / member["snapshot"]).read_text(encoding="utf-8"), CANVAS)

    def test_record_docx_hashes_bytes_and_snapshots_its_content(self) -> None:
        path = self.word_family()
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        member = document_state.read_registry(self.root)["project-canvas"]["members"]["docx"]
        self.assertEqual(member["document_sha256"], document_state.bytes_hash(path.read_bytes()))
        self.assertEqual((self.root / member["snapshot"]).read_text(encoding="utf-8"),
                         document_content.member_markdown("docx", path.read_bytes()))
        self.assertIs(member["active"], True)

    def test_record_refuses_a_format_not_chosen(self) -> None:
        self.canvas()
        docx_with(self.root / self.WORD, self.BLOCKS)
        with self.assertRaisesRegex(WorkspaceError, "format not chosen: run set-formats first"):
            document_state.record(self.root, "project-canvas", "docx", self.WORD)

    def test_record_google_docs_needs_a_native_link_and_its_content(self) -> None:
        self.canvas()
        document_state.set_formats(self.root, "project-canvas", ["google-docs"])
        with self.assertRaises(WorkspaceError):
            document_state.record(self.root, "project-canvas", "google-docs", "https://example.com/x",
                                  content=b"# Titre\n")
        with self.assertRaises(WorkspaceError):
            document_state.record(self.root, "project-canvas", "google-docs",
                                  "https://docs.google.com/document/d/abc/edit")
        link = "https://docs.google.com/document/d/abc/edit"
        document_state.record(self.root, "project-canvas", "google-docs", link, "r1", b"# Titre\n\nTexte.\n")
        member = document_state.read_registry(self.root)["project-canvas"]["members"]["google-docs"]
        self.assertIsNone(member["document_sha256"])
        self.assertEqual(member["revision"], "r1")
        self.assertEqual((self.root / member["snapshot"]).read_text(encoding="utf-8"), "# Titre\n\nTexte.\n")
        completed = subprocess.run(
            [sys.executable, "-I", str(SCRIPTS / "document_state.py"), "record", "--project-root", str(self.root),
             "--deliverable", "project-canvas", "--member", "google-docs", "--location", link, "--content", "-"],
            input=b"# Autre\n", capture_output=True, check=False)
        self.assertEqual(completed.returncode, 0, completed.stdout)
        self.assertEqual(json.loads(completed.stdout)["status"], "ok")
        self.assertEqual((self.root / member["snapshot"]).read_text(encoding="utf-8"), "# Autre\n")

    def test_word_formatting_change_is_edited_without_difference(self) -> None:
        self.word_family()
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        docx_with(self.root / self.WORD, self.BLOCKS, bold=True)
        self.assertIs(document_state.member_status(self.root, "project-canvas")["docx"]["edited"], True)
        self.assertEqual(document_state.diff(self.root, "project-canvas")["members"]["docx"]["differences"], [])

    def test_word_change_is_found_against_its_snapshot_after_the_working_file_changed(self) -> None:
        self.word_family()
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        self.put(".project-design/project-canvas.md", CANVAS + "\nNouveau.\n")
        docx_with(self.root / self.WORD, [*self.BLOCKS[:3], "Deuxième phrase modifiée."])
        self.assertIs(document_state.member_status(self.root, "project-canvas")["docx"]["stale"], True)
        found = document_state.diff(self.root, "project-canvas")["members"]["docx"]["differences"]
        self.assertEqual(len(found), 1)
        self.assertEqual((found[0]["before"], found[0]["after"]),
                         ("Deuxième phrase.", "Deuxième phrase modifiée."))

    def backlog_family(self) -> Path:
        self.backlog()
        document_state.set_formats(self.root, "product-backlog", ["xlsx"])
        rows = [["ID", "EPIC", "User Story", "Valeur (taille T-shirt)", "Effort (jours idéaux)", "Priorité (1 à 5)"],
                ["US-001", "EPIC-001", "Lister", "M", "", ""],
                ["US-002", "EPIC-001", "Créer", "", "", ""]]
        path = self.root / "documents/product-backlog/Démo.xlsx"
        xlsx_with(path, {"User Stories": rows})
        document_state.record(self.root, "product-backlog")
        document_state.record(self.root, "product-backlog", "xlsx", "documents/product-backlog/Démo.xlsx")
        return path

    def test_excel_typed_value_is_a_product_backlog_difference(self) -> None:
        path = self.backlog_family()
        xlsx_with(path, {"User Stories": [
            ["ID", "EPIC", "User Story", "Valeur (taille T-shirt)", "Effort (jours idéaux)", "Priorité (1 à 5)"],
            ["US-001", "EPIC-001", "Lister", "M", "3", ""],
            ["US-002", "EPIC-001", "Créer", "", "", ""]]})
        self.assertIs(document_state.member_status(self.root, "product-backlog")["xlsx"]["edited"], True)
        elements = document_state.diff(self.root, "product-backlog")["elements"]
        self.assertEqual(len(elements), 1)
        self.assertEqual((elements[0]["owner"], elements[0]["id"], elements[0]["column"]),
                         ("product-backlog", "US-001", "Effort"))

    def test_writer_is_read_from_the_working_file_not_from_the_member(self) -> None:
        self.put(".project-design/product-backlog.md",
                 BACKLOG.replace("## User Stories", "Géré par `product-backlog` depuis le 12/12/2026.\n\n## User Stories"))
        self.put("documents/product-backlog/product-backlog.md", BACKLOG)
        document_state.set_formats(self.root, "product-backlog", ["xlsx"])
        header = ["ID", "EPIC", "User Story", "Effort (jours idéaux)"]
        cartouche = [["Propriété", "Valeur"], ["Titre", "Backlog produit"]]
        path = xlsx_with(self.root / "documents/product-backlog/Démo.xlsx",
                         {"Cartouche": cartouche, "User Stories": [header, ["US-001", "EPIC-001", "Lister", ""]]})
        document_state.record(self.root, "product-backlog")
        document_state.record(self.root, "product-backlog", "xlsx", "documents/product-backlog/Démo.xlsx")
        cartouche[1][1] = "Backlog relu"
        xlsx_with(path, {"Cartouche": cartouche, "User Stories": [header, ["US-001", "EPIC-001", "Lister", ""]]})
        elements = document_state.diff(self.root, "product-backlog")["elements"]
        self.assertEqual([(e["section"], e["owner"]) for e in elements], [("Cartouche", "product-backlog")])

    def test_seeded_backlog_column_edit_belongs_to_functional_design(self) -> None:
        self.put(".project-design/product-backlog.md", BACKLOG)
        self.put("documents/product-backlog/product-backlog.md", BACKLOG)
        document_state.set_formats(self.root, "product-backlog", ["xlsx"])
        header = ["ID", "EPIC", "Description succincte"]
        path = xlsx_with(self.root / "documents/product-backlog/Démo.xlsx",
                         {"User Stories": [header, ["US-001", "EPIC-001", "Lister"]]})
        document_state.record(self.root, "product-backlog")
        document_state.record(self.root, "product-backlog", "xlsx", "documents/product-backlog/Démo.xlsx")
        xlsx_with(path, {"User Stories": [header, ["US-001", "EPIC-001", "Lister tout"]]})
        elements = document_state.diff(self.root, "product-backlog")["elements"]
        self.assertEqual([(e["id"], e["column"], e["owner"]) for e in elements],
                         [("US-001", "Description succincte", "functional-design")])

    def test_column_owner_of_the_seeded_columns(self) -> None:
        for label in ("Fonctionnalité", "Description succincte", "Profil",
                      "Feature", "Short description", "Profile"):
            self.assertEqual(document_content.column_owner(label), "functional-design", label)

    def test_two_members_changed_differently_are_one_conflict(self) -> None:
        path = self.backlog_family()
        xlsx_with(path, {"User Stories": [
            ["ID", "EPIC", "User Story", "Valeur (taille T-shirt)", "Effort (jours idéaux)", "Priorité (1 à 5)"],
            ["US-001", "EPIC-001", "Lister tout", "M", "", ""],
            ["US-002", "EPIC-001", "Créer", "", "", ""]]})
        self.put("documents/product-backlog/product-backlog.md", BACKLOG.replace("| Lister |", "| Lister vite |"))
        elements = document_state.diff(self.root, "product-backlog")["elements"]
        story = [e for e in elements if e["id"] == "US-001" and e["column"] == "User Story"]
        self.assertEqual(len(story), 1)
        self.assertIs(story[0]["conflict"], True)
        self.assertEqual(set(story[0]["values"]), {"markdown", "xlsx"})

    def test_excel_changes_outside_identified_rows_appear_in_elements(self) -> None:
        self.backlog()
        document_state.set_formats(self.root, "product-backlog", ["xlsx"])
        header = ["ID", "EPIC", "User Story", "Effort (jours idéaux)"]
        cartouche = [["Propriété", "Valeur"], ["Titre", "Backlog produit"], ["Commentaire", "Première version"]]
        path = xlsx_with(self.root / "documents/product-backlog/Démo.xlsx",
                         {"Cartouche": cartouche, "User Stories": [header, ["US-001", "EPIC-001", "Lister", ""]]})
        document_state.record(self.root, "product-backlog")
        document_state.record(self.root, "product-backlog", "xlsx", "documents/product-backlog/Démo.xlsx")
        cartouche[2][1] = "Relu"
        xlsx_with(path, {"Cartouche": cartouche, "User Stories": [
            header, ["US-001", "EPIC-001", "Lister", ""], ["", "EPIC-001", "Exporter", "2"]], "Notes": [["À revoir"]]})
        elements = document_state.diff(self.root, "product-backlog")["elements"]
        self.assertEqual([(e["section"], e["before"], e["values"], e["owner"]) for e in elements], [
            ("Cartouche", "Commentaire | Première version", {"xlsx": "Commentaire | Relu"}, "functional-design"),
            ("User Stories", None, {"xlsx": " | EPIC-001 | Exporter | 2"}, "functional-design"),
            ("Notes", None, {"xlsx": "Notes"}, "functional-design"),
            ("Notes", None, {"xlsx": "À revoir"}, "functional-design")])

    def test_refused_member_stays_edited_and_refused_until_it_changes_again(self) -> None:
        path = self.word_family()
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        docx_with(path, self.BLOCKS, bold=True)
        with self.assertRaises(WorkspaceError):
            document_state.refuse(self.root, "project-canvas", "docx")
        document_state.refuse(self.root, "project-canvas", "docx", confirmed=True)
        status = document_state.member_status(self.root, "project-canvas")["docx"]
        self.assertIs(status["edited"], True)
        self.assertIs(status["refused"], True)
        docx_with(path, [*self.BLOCKS, "Encore."], bold=True)
        status = document_state.member_status(self.root, "project-canvas")["docx"]
        self.assertIs(status["edited"], True)
        self.assertIs(status["refused"], False)

    def test_refused_member_keeps_its_differences_out_of_elements(self) -> None:
        path = self.word_family()
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        docx_with(path, [*self.BLOCKS[:3], "Deuxième phrase modifiée."])
        before = document_state.diff(self.root, "project-canvas")
        self.assertIs(before["members"]["docx"]["refused"], False)
        self.assertIs(before["members"]["markdown"]["refused"], False)
        self.assertEqual(len(before["elements"]), 1)
        document_state.refuse(self.root, "project-canvas", "docx", confirmed=True)
        after = document_state.diff(self.root, "project-canvas")
        self.assertIs(after["members"]["docx"]["refused"], True)
        self.assertEqual(after["members"]["docx"]["differences"], before["members"]["docx"]["differences"])
        self.assertEqual(after["elements"], [])
        docx_with(path, [*self.BLOCKS[:3], "Deuxième phrase encore modifiée."])
        again = document_state.diff(self.root, "project-canvas")
        self.assertIs(again["members"]["docx"]["refused"], False)
        self.assertEqual(len(again["elements"]), 1)

    def test_refused_member_is_left_out_of_a_conflict(self) -> None:
        path = self.backlog_family()
        xlsx_with(path, {"User Stories": [
            ["ID", "EPIC", "User Story", "Valeur (taille T-shirt)", "Effort (jours idéaux)", "Priorité (1 à 5)"],
            ["US-001", "EPIC-001", "Lister tout", "M", "", ""],
            ["US-002", "EPIC-001", "Créer", "", "", ""]]})
        self.put("documents/product-backlog/product-backlog.md", BACKLOG.replace("| Lister |", "| Lister vite |"))
        document_state.refuse(self.root, "product-backlog", "xlsx", confirmed=True)
        result = document_state.diff(self.root, "product-backlog")
        self.assertIs(result["members"]["xlsx"]["refused"], True)
        self.assertTrue(result["members"]["xlsx"]["differences"])
        story = [e for e in result["elements"] if e["id"] == "US-001" and e["column"] == "User Story"]
        self.assertEqual(len(story), 1)
        self.assertIs(story[0]["conflict"], False)
        self.assertEqual(set(story[0]["values"]), {"markdown"})

    def test_refused_google_member_is_flagged_in_diff(self) -> None:
        self.canvas()
        document_state.set_formats(self.root, "project-canvas", ["google-docs"])
        document_state.record(self.root, "project-canvas", "google-docs",
                              "https://docs.google.com/document/d/abc/edit", "r1", b"# T\n\nTexte.\n")
        changed = "# T\n\nTexte changé.\n".encode()
        found = document_state.diff(self.root, "project-canvas", google_docs=changed)
        self.assertIs(found["members"]["google-docs"]["refused"], False)
        document_state.refuse(self.root, "project-canvas", "google-docs", "r2", confirmed=True)
        result = document_state.diff(self.root, "project-canvas", google_docs=changed)
        self.assertIs(result["members"]["google-docs"]["refused"], True)
        self.assertEqual(result["members"]["google-docs"]["differences"][0]["after"], "Texte changé.")
        self.assertEqual(result["elements"], [])

    def test_refused_google_member_is_shown_again_when_its_revision_changes(self) -> None:
        self.canvas()
        document_state.set_formats(self.root, "project-canvas", ["google-docs"])
        document_state.record(self.root, "project-canvas", "google-docs",
                              "https://docs.google.com/document/d/abc/edit", "r0", b"# T\n\nTexte.\n")
        changed = "# T\n\nTexte changé.\n".encode()
        document_state.refuse(self.root, "project-canvas", "google-docs", "r1", confirmed=True)
        member = document_state.member_status(self.root, "project-canvas")["google-docs"]
        self.assertEqual((member["refused_revision"], member["revision"]), ("r1", "r0"))
        same = document_state.diff(self.root, "project-canvas", google_docs=changed, google_docs_revision="r1")
        self.assertIs(same["members"]["google-docs"]["refused"], True)
        self.assertEqual(same["members"]["google-docs"]["refused_revision"], "r1")
        self.assertEqual(same["elements"], [])
        newer = document_state.diff(self.root, "project-canvas", google_docs=changed, google_docs_revision="r2")
        self.assertIs(newer["members"]["google-docs"]["refused"], False)
        self.assertEqual(len(newer["elements"]), 1)
        unknown = document_state.diff(self.root, "project-canvas", google_docs=changed)
        self.assertIs(unknown["members"]["google-docs"]["refused"], True)

    def test_refuse_a_google_member_needs_its_revision(self) -> None:
        self.canvas()
        document_state.set_formats(self.root, "project-canvas", ["google-docs"])
        document_state.record(self.root, "project-canvas", "google-docs",
                              "https://docs.google.com/document/d/abc/edit", content=b"# T\n")
        with self.assertRaises(WorkspaceError):
            document_state.refuse(self.root, "project-canvas", "google-docs", confirmed=True)
        document_state.refuse(self.root, "project-canvas", "google-docs", "r7", confirmed=True)
        self.assertIs(document_state.member_status(self.root, "project-canvas")["google-docs"]["refused"], True)

    def test_rename_member_moves_the_file_and_never_overwrites(self) -> None:
        self.word_family()
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        document_state.rename_member(self.root, "project-canvas", "docx", "Démo – v1.0.docx", confirmed=True)
        self.assertFalse((self.root / self.WORD).exists())
        self.assertTrue((self.root / "documents/project-canvas/Démo – v1.0.docx").is_file())
        member = document_state.read_registry(self.root)["project-canvas"]["members"]["docx"]
        self.assertEqual(member["location"], "documents/project-canvas/Démo – v1.0.docx")
        self.put("documents/project-canvas/Autre.docx", "x")
        for name in ("Autre.docx", "../x.docx", "a/b.docx", "Démo.xlsx", ".."):
            with self.assertRaises(WorkspaceError):
                document_state.rename_member(self.root, "project-canvas", "docx", name, confirmed=True)
        with self.assertRaisesRegex(WorkspaceError, "keeps its name"):
            document_state.rename_member(self.root, "project-canvas", "markdown", "x.md", confirmed=True)

    def test_rename_a_google_member_is_refused(self) -> None:
        self.canvas()
        document_state.set_formats(self.root, "project-canvas", ["google-docs"])
        document_state.record(self.root, "project-canvas", "google-docs",
                              "https://docs.google.com/document/d/abc/edit", content=b"# T\n")
        with self.assertRaisesRegex(WorkspaceError, "through its connector"):
            document_state.rename_member(self.root, "project-canvas", "google-docs", "x.docx", confirmed=True)

    def test_unadopted_lists_old_word_and_excel_files_only(self) -> None:
        self.word_family()
        folder = "documents/project-canvas/"
        for name in ("~$Démo.docx", "Ancien.docx", "Tableau.xlsx", "Démo – client.xlsx", "Export.pdf",
                     ".caché.docx", "notes.md"):
            self.put(folder + name, "x")
        self.assertEqual(document_state.unadopted_documents(self.root, "project-canvas"),
                         [folder + "Ancien.docx", self.WORD, folder + "Tableau.xlsx"])
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        self.assertNotIn(self.WORD, document_state.unadopted_documents(self.root, "project-canvas"))
        self.assertIn(folder + "Ancien.docx", document_state.document_status(self.root, "project-canvas")["unadopted"])

    def test_canvas_google_docs_link_of_the_workflow_state_is_unadopted(self) -> None:
        self.canvas()
        link = "https://docs.google.com/document/d/abc/edit"
        self.put(".project-design/project-design-state.json", json.dumps({"document": {"url": link}}))
        self.assertEqual(document_state.unadopted_documents(self.root, "project-canvas"), [link])
        self.assertEqual(document_state.unadopted_documents(self.root, "functional-design"), [])
        document_state.set_formats(self.root, "project-canvas", ["google-docs"])
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "google-docs", link, content=b"# T\n")
        self.assertEqual(document_state.unadopted_documents(self.root, "project-canvas"), [])

    def test_missing_member_file_is_reported_not_edited(self) -> None:
        path = self.word_family()
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        path.unlink()
        status = document_state.member_status(self.root, "project-canvas")["docx"]
        self.assertIs(status["exists"], False)
        self.assertIsNone(status["edited"])
        self.assertEqual(document_state.diff(self.root, "project-canvas")["members"]["docx"]["error"], "missing")
        self.assertIs(document_state.diff(self.root, "project-canvas")["members"]["docx"]["refused"], False)
        self.assertIn("docx", document_state.read_registry(self.root)["project-canvas"]["members"])

    def test_missing_member_is_never_stale(self) -> None:
        path = self.word_family()
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        self.put(".project-design/project-canvas.md", CANVAS + "\nNouveau.\n")
        path.unlink()
        members = document_state.member_status(self.root, "project-canvas")
        self.assertIs(members["markdown"]["stale"], True)
        self.assertIs(members["docx"]["exists"], False)
        self.assertIsNone(members["docx"]["stale"])
        self.assertIsNone(members["docx"]["edited"])

    def test_unreadable_member_is_reported_not_raised(self) -> None:
        path = self.word_family()
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        path.write_text("pas un document Word", encoding="utf-8")
        error = document_state.diff(self.root, "project-canvas")["members"]["docx"]["error"]
        self.assertTrue(error.startswith("unreadable: "), error)

    def test_inactive_member_is_not_compared(self) -> None:
        path = self.word_family()
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        docx_with(path, self.BLOCKS, bold=True)
        document_state.set_formats(self.root, "project-canvas", [])
        self.assertNotIn("docx", document_state.diff(self.root, "project-canvas")["members"])

    def test_member_without_snapshot_converted_from_schema_one_is_reported(self) -> None:
        self.canvas()
        document_state.record(self.root, "project-canvas")
        old = document_state.read_registry(self.root)["project-canvas"]["members"]["markdown"]
        self.write_registry({"schema_version": 1, "documents": {"project-canvas": {
            "document": "documents/project-canvas/project-canvas.md",
            "document_sha256": old["document_sha256"],
            "working_file": ".project-design/project-canvas.md",
            "working_sha256": old["working_sha256"]}}})
        self.put("documents/project-canvas/project-canvas.md", CANVAS + "Ajout.\n")
        self.assertEqual(document_state.diff(self.root, "project-canvas")["members"]["markdown"]["error"],
                         "no-snapshot")

    def test_google_member_appears_in_diff_only_with_its_content(self) -> None:
        self.canvas()
        document_state.set_formats(self.root, "project-canvas", ["google-docs"])
        document_state.record(self.root, "project-canvas", "google-docs",
                              "https://docs.google.com/document/d/abc/edit", content=b"# T\n\nTexte.\n")
        self.assertEqual(document_state.diff(self.root, "project-canvas")["members"], {})
        found = document_state.diff(self.root, "project-canvas", google_docs="# T\n\nTexte changé.\n".encode())
        self.assertEqual(found["members"]["google-docs"]["differences"][0]["after"], "Texte changé.")

    def set_registry_member(self, member: str, **changes) -> None:
        path = self.root / ".project-design/documents.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["documents"]["project-canvas"]["members"][member].update(changes)
        self.write_registry(data)

    def test_location_outside_documents_is_never_read(self) -> None:
        self.word_family()
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        outside_directory = tempfile.TemporaryDirectory()
        self.addCleanup(outside_directory.cleanup)
        outside = Path(outside_directory.name) / "outside.docx"
        docx_with(outside, [("h1", "Secret"), "Texte hors du projet."])
        original = outside.read_bytes()
        for location in (os.path.relpath(outside, self.root), str(outside), "documents/project-canvas/../x.docx",
                         "documents\\project-canvas\\x.docx", "documents/project-canvas/Démo.md"):
            with self.subTest(location=location):
                self.set_registry_member("docx", location=location)
                status = document_state.member_status(self.root, "project-canvas")["docx"]
                self.assertEqual(status["error"], "invalid location")
                self.assertIs(status["exists"], False)
                self.assertIsNone(status["edited"])
                self.assertIs(status["refused"], False)
                self.assertEqual(document_state.diff(self.root, "project-canvas")["members"]["docx"],
                                 {"location": location, "error": "invalid location", "refused": False})
                with self.assertRaisesRegex(WorkspaceError, "invalid location in the registry"):
                    document_state.refuse(self.root, "project-canvas", "docx", confirmed=True)
                with self.assertRaisesRegex(WorkspaceError, "invalid location in the registry"):
                    document_state.rename_member(self.root, "project-canvas", "docx", "Nouveau.docx",
                                                 confirmed=True)
                self.assertEqual(outside.read_bytes(), original)
                self.assertFalse((self.root / "documents/project-canvas/Nouveau.docx").exists())

    def test_symlinked_member_is_not_read_by_diff(self) -> None:
        path = self.word_family()
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        outside_directory = tempfile.TemporaryDirectory()
        self.addCleanup(outside_directory.cleanup)
        secret = Path(outside_directory.name) / "secret.txt"
        secret.write_text("LIGNE SECRETE\n", encoding="utf-8")
        path.unlink()
        path.symlink_to(secret)
        result = document_state.diff(self.root, "project-canvas")
        self.assertEqual(result["members"]["docx"]["error"], "unreadable: symbolic link")
        self.assertNotIn("SECRETE", json.dumps(result, ensure_ascii=False))

    def test_record_refuses_a_symlinked_member_file(self) -> None:
        self.word_family()
        outside_directory = tempfile.TemporaryDirectory()
        self.addCleanup(outside_directory.cleanup)
        target = Path(outside_directory.name) / "secret.docx"
        docx_with(target, [("h1", "Secret"), "LIGNE SECRETE"])
        word = self.root / self.WORD
        word.unlink()
        word.symlink_to(target)
        with self.assertRaisesRegex(WorkspaceError, "symbolic link"):
            document_state.record(self.root, "project-canvas", "docx", self.WORD)
        markdown = self.root / "documents/project-canvas/project-canvas.md"
        markdown.unlink()
        markdown.symlink_to(self.root / ".project-design/project-canvas.md")
        with self.assertRaisesRegex(WorkspaceError, "symbolic link"):
            document_state.record(self.root, "project-canvas")
        self.assertFalse((self.root / ".project-design/snapshots").exists())
        self.assertEqual(document_state.read_registry(self.root)["project-canvas"]["members"], {})

    def test_record_refuses_a_member_resolving_outside_the_project(self) -> None:
        self.word_family()
        outside_directory = tempfile.TemporaryDirectory()
        self.addCleanup(outside_directory.cleanup)
        docx_with(Path(outside_directory.name) / "Démo.docx", [("h1", "Secret"), "LIGNE SECRETE"])
        (self.root / "documents/project-canvas/lien").symlink_to(outside_directory.name, target_is_directory=True)
        with self.assertRaisesRegex(WorkspaceError, "outside the project"):
            document_state.record(self.root, "project-canvas", "docx", "documents/project-canvas/lien/Démo.docx")
        self.assertFalse((self.root / ".project-design/snapshots").exists())

    def test_record_never_writes_a_snapshot_through_a_symbolic_link(self) -> None:
        self.canvas()
        outside_directory = tempfile.TemporaryDirectory()
        self.addCleanup(outside_directory.cleanup)
        outside = Path(outside_directory.name)
        for linked in (".project-design/snapshots", ".project-design/snapshots/project-canvas"):
            with self.subTest(linked=linked):
                link = self.root / linked
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(outside, target_is_directory=True)
                try:
                    with self.assertRaisesRegex(WorkspaceError, "snapshot"):
                        document_state.record(self.root, "project-canvas")
                    self.assertEqual(list(outside.iterdir()), [])
                    self.assertNotIn("project-canvas", document_state.read_registry(self.root))
                finally:
                    link.unlink()
        document_state.record(self.root, "project-canvas")
        self.assertTrue((self.root / ".project-design/snapshots/project-canvas/markdown.md").is_file())

    def test_registry_of_a_wrong_shape_is_a_clean_error(self) -> None:
        self.canvas()
        for documents in ([], {"project-canvas": []}, {"project-canvas": {"members": []}},
                          {"project-canvas": {"members": {"markdown": "x"}}}):
            with self.subTest(documents=documents):
                self.write_registry({"schema_version": 2, "documents": documents})
                with self.assertRaisesRegex(WorkspaceError, "unreadable registry"):
                    document_state.read_registry(self.root)
                completed = subprocess.run(
                    [sys.executable, "-I", str(SCRIPTS / "document_state.py"), "check",
                     "--project-root", str(self.root), "--deliverable", "project-canvas"],
                    capture_output=True, text=True, check=False)
                self.assertEqual((completed.returncode, completed.stderr), (2, ""))
                self.assertEqual(json.loads(completed.stdout)["status"], "error")

    def test_diff_refuse_and_rename_cli_print_one_json_object(self) -> None:
        def run(*arguments: str, stdin: str = "") -> tuple[int, dict]:
            done = subprocess.run(
                [sys.executable, "-I", str(SCRIPTS / "document_state.py"), *arguments,
                 "--project-root", str(self.root)],
                input=stdin, capture_output=True, text=True, check=False)
            self.assertEqual(done.stderr, "")
            self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)
            return done.returncode, json.loads(done.stdout)

        path = self.word_family()
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        docx_with(path, self.BLOCKS[:-1] + ["Deuxième phrase modifiée."])
        code, result = run("diff", "--deliverable", "project-canvas")
        self.assertEqual((code, result["status"]), (0, "ok"))
        self.assertTrue(result["members"]["docx"]["differences"])
        code, result = run("diff", "--deliverable", "project-canvas", "--google-docs", "-", "--google-sheets", "-")
        self.assertEqual((code, result["status"]), (2, "error"))
        code, result = run("refuse", "--deliverable", "project-canvas", "--member", "docx")
        self.assertEqual((code, result["status"]), (2, "error"))
        code, result = run("refuse", "--deliverable", "project-canvas", "--member", "docx", "--confirmed")
        self.assertEqual((code, result["status"]), (0, "ok"))
        self.assertIsNotNone(result["refused_sha256"])
        self.assertIs(run("diff", "--deliverable", "project-canvas")[1]["members"]["docx"]["refused"], True)
        code, result = run("rename", "--deliverable", "project-canvas", "--member", "markdown",
                           "--to", "Démo.md", "--confirmed")
        self.assertEqual((code, result["status"]), (2, "error"))
        code, result = run("rename", "--deliverable", "project-canvas", "--member", "docx",
                           "--to", "Project Canvas – Démo – v1.1.docx", "--confirmed")
        self.assertEqual((code, result["status"]), (0, "ok"))
        self.assertEqual(result["to"], "documents/project-canvas/Project Canvas – Démo – v1.1.docx")
        self.assertTrue((self.root / result["to"]).is_file())
        self.assertFalse(path.exists())

    def test_snapshot_path_in_the_registry_is_not_trusted(self) -> None:
        path = self.word_family()
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        (self.root / "secret.md").write_text("# Titre\n\nLIGNE SECRETE\n", encoding="utf-8")
        self.set_registry_member("docx", snapshot="secret.md")
        docx_with(path, self.BLOCKS, bold=True)
        result = document_state.diff(self.root, "project-canvas")
        self.assertEqual(result["members"]["docx"]["error"], "no-snapshot")
        self.assertNotIn("SECRETE", json.dumps(result, ensure_ascii=False))

    def test_unreadable_member_file_does_not_stop_the_family(self) -> None:
        if os.geteuid() == 0:
            self.skipTest("root reads any file")
        path = self.word_family()
        document_state.record(self.root, "project-canvas")
        document_state.record(self.root, "project-canvas", "docx", self.WORD)
        self.put("documents/project-canvas/project-canvas.md", CANVAS + "Ajout.\n")
        os.chmod(path, 0)
        self.addCleanup(os.chmod, path, 0o644)
        members = document_state.member_status(self.root, "project-canvas")
        self.assertTrue(members["docx"]["error"].startswith("unreadable: "))
        self.assertIsNone(members["docx"]["edited"])
        self.assertIs(members["markdown"]["edited"], True)
        result = document_state.diff(self.root, "project-canvas")
        self.assertTrue(result["members"]["docx"]["error"].startswith("unreadable: "))
        self.assertIn("differences", result["members"]["markdown"])
        document_state.document_status(self.root, "project-canvas")
        os.chmod(self.root / "documents/project-canvas/project-canvas.md", 0)
        self.addCleanup(os.chmod, self.root / "documents/project-canvas/project-canvas.md", 0o644)
        status = document_state.document_status(self.root, "project-canvas")
        self.assertIsNone(status["edited"])


if __name__ == "__main__":
    unittest.main()
