from __future__ import annotations

import hashlib
import json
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
CLI = SCRIPTS / "source_workspace.py"
for path in (str(TOOLS), str(SCRIPTS)):
    if path not in sys.path:
        sys.path.insert(0, path)

import source_fixtures as fixtures  # noqa: E402
import source_convert  # noqa: E402
import source_sync  # noqa: E402

try:
    import pypdf  # noqa: F401
    HAS_PYPDF = True
except ImportError:
    HAS_PYPDF = False


def tree_digest(directory: Path) -> dict[str, str]:
    if not directory.exists():
        return {}
    return {
        path.relative_to(directory).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(directory.rglob("*")) if path.is_file()
    }


class SyncCase(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name).resolve()
        self.sources = self.root / "sources"
        self.sources.mkdir()
        self.managed = self.root / ".project-design" / "sources"

    def tearDown(self) -> None:
        self.directory.cleanup()

    def sync(self, *arguments: str) -> dict:
        result = subprocess.run(
            [sys.executable, "-I", str(CLI), "sync-sources", "--project-root", str(self.root), *arguments],
            cwd=self.root, capture_output=True, text=True, check=False,
        )
        output = json.loads(result.stdout)
        self.assertEqual(output["status"], "ok", output)
        return output

    def index(self) -> dict:
        return json.loads((self.managed / "index.json").read_text(encoding="utf-8"))

    def entry(self, path: str) -> dict:
        return next(item for item in self.index()["sources"] if item["path"] == path)

    def write(self, relative: str, content: bytes = b"content") -> Path:
        path = self.sources / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path


class SourceSyncTests(SyncCase):
    # -- index and classification ------------------------------------------

    def test_new_sources_get_stable_ids_relative_paths_and_copies(self) -> None:
        fixtures.docx(self.sources / "retours client" / "canvas" / "20261130 é.docx")
        self.write("notes.md", b"# notes")
        self.write("photo.png", b"\x89PNG")
        output = self.sync()
        self.assertEqual(output["summary"]["new"], 3)
        entry = self.entry("sources/retours client/canvas/20261130 é.docx")
        self.assertRegex(entry["id"], r"^SRC-\d{3}$")
        self.assertEqual(entry["status"], "active")
        self.assertEqual(entry["kind"], "docx")
        self.assertEqual(
            entry["markdown"]["path"],
            ".project-design/sources/md/retours client/canvas/20261130 é.docx.md",
        )
        self.assertEqual(entry["markdown"]["state"], "up_to_date")
        self.assertRegex(entry["first_indexed_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
        self.assertEqual(self.entry("sources/notes.md")["markdown"],
                         {"path": "sources/notes.md", "state": "not_applicable", "error": None})
        self.assertEqual(self.entry("sources/photo.png")["markdown"]["path"], None)
        text = (self.managed / "index.json").read_text(encoding="utf-8")
        self.assertNotIn(str(self.root), text)
        self.assertNotIn(str(self.root), (self.managed / "index.md").read_text(encoding="utf-8"))
        copy = (self.root / entry["markdown"]["path"]).read_text(encoding="utf-8")
        self.assertTrue(copy.startswith('---\nsource_path: "sources/retours client/canvas/20261130 é.docx"'))
        self.assertIn(f'source_id: "{entry["id"]}"', copy)
        self.assertIn(f'source_sha256: "{entry["sha256"]}"', copy)

    def test_second_sync_without_change_changes_no_file(self) -> None:
        fixtures.docx(self.sources / "a.docx")
        fixtures.xlsx(self.sources / "dossier/b.xlsx")
        self.write("cassé.docx", b"not a zip")
        self.sync()
        before = tree_digest(self.root / ".project-design")
        mtimes = {path: path.stat().st_mtime_ns for path in self.managed.rglob("*") if path.is_file()}
        output = self.sync()
        self.assertEqual(tree_digest(self.root / ".project-design"), before)
        self.assertEqual(
            {path: path.stat().st_mtime_ns for path in self.managed.rglob("*") if path.is_file()}, mtimes
        )
        self.assertEqual(output["summary"]["unchanged"], 3)
        self.assertEqual(output["summary"]["new"] + output["summary"]["modified"], 0)

    def test_modified_source_is_reconverted_under_the_same_id(self) -> None:
        path = self.write("data.csv", b"a;b\n1;2\n")
        self.sync()
        first = self.entry("sources/data.csv")
        path.write_bytes(b"a;b\n3;4\n")
        output = self.sync()
        self.assertEqual(output["changes"]["modified"], ["sources/data.csv"])
        second = self.entry("sources/data.csv")
        self.assertEqual(second["id"], first["id"])
        self.assertNotEqual(second["sha256"], first["sha256"])
        copy = (self.root / second["markdown"]["path"]).read_text(encoding="utf-8")
        self.assertIn("| 3 | 4 |", copy)
        self.assertIn(second["sha256"], copy)

    def test_moved_source_keeps_id_history_and_copy_without_reconversion(self) -> None:
        path = fixtures.docx(self.sources / "brouillons" / "cctp.docx")
        self.sync()
        first = self.entry("sources/brouillons/cctp.docx")
        old_copy = self.root / first["markdown"]["path"]
        converted_at = old_copy.read_text(encoding="utf-8").split("converted_at: ")[1].split("\n")[0]
        target = self.sources / "consultation" / "pièces écrites" / "cctp v2.docx"
        target.parent.mkdir(parents=True)
        path.rename(target)
        output = self.sync()
        self.assertEqual(output["changes"]["moved"], [{
            "from": "sources/brouillons/cctp.docx",
            "to": "sources/consultation/pièces écrites/cctp v2.docx",
        }])
        moved = self.entry("sources/consultation/pièces écrites/cctp v2.docx")
        self.assertEqual(moved["id"], first["id"])
        self.assertEqual(moved["previous_paths"], ["sources/brouillons/cctp.docx"])
        self.assertFalse(old_copy.exists())
        self.assertFalse((self.managed / "md" / "brouillons").exists())
        copy = (self.root / moved["markdown"]["path"]).read_text(encoding="utf-8")
        self.assertIn('source_path: "sources/consultation/pièces écrites/cctp v2.docx"', copy)
        self.assertIn(f"converted_at: {converted_at}", copy)

    def test_deleted_source_stays_traceable_and_comes_back_with_its_id(self) -> None:
        path = self.write("annexe.csv", b"x,y\n1,2\n")
        self.sync()
        first = self.entry("sources/annexe.csv")
        content = path.read_bytes()
        path.unlink()
        output = self.sync()
        self.assertEqual(output["changes"]["deleted"], ["sources/annexe.csv"])
        deleted = self.entry("sources/annexe.csv")
        self.assertEqual(deleted["status"], "deleted")
        self.assertIsNotNone(deleted["deleted_at"])
        self.assertIsNone(deleted["markdown"]["path"])
        self.assertFalse((self.root / first["markdown"]["path"]).exists())
        self.assertIn("supprimé le", (self.managed / "index.md").read_text(encoding="utf-8"))
        self.write("retour/annexe.csv", content)
        output = self.sync()
        self.assertEqual(output["changes"]["restored"], ["sources/retour/annexe.csv"])
        restored = self.entry("sources/retour/annexe.csv")
        self.assertEqual(restored["id"], first["id"])
        self.assertEqual(restored["status"], "active")
        self.assertIsNone(restored["deleted_at"])
        self.assertIn("sources/annexe.csv", restored["previous_paths"])

    def test_duplicates_are_flagged_and_each_path_has_its_copy(self) -> None:
        self.write("a/plan.csv", b"k,v\n1,2\n")
        self.write("b/plan.csv", b"k,v\n1,2\n")
        output = self.sync()
        first, second = self.entry("sources/a/plan.csv"), self.entry("sources/b/plan.csv")
        self.assertIsNone(first["duplicate_of"])
        self.assertEqual(second["duplicate_of"], first["id"])
        self.assertEqual(output["changes"]["duplicates"], [{"path": "sources/b/plan.csv", "duplicate_of": first["id"]}])
        copy = (self.root / second["markdown"]["path"]).read_text(encoding="utf-8")
        self.assertIn('source_path: "sources/b/plan.csv"', copy)

    def test_technical_and_hidden_files_are_ignored(self) -> None:
        for name in (".DS_Store", "~$cctp.docx", ".cache/x.txt", "~WRL0001.tmp", "Thumbs.db"):
            self.write(name, b"x")
        self.write("vrai.txt", b"x")
        self.sync()
        self.assertEqual([item["path"] for item in self.index()["sources"]], ["sources/vrai.txt"])

    def test_check_mode_writes_nothing_and_reports_differences(self) -> None:
        self.write("a.csv", b"a\n1\n")
        output = self.sync("--check")
        self.assertFalse(output["in_sync"])
        self.assertEqual(output["changes"]["new"], ["sources/a.csv"])
        self.assertFalse((self.root / ".project-design").exists())
        self.sync()
        self.assertTrue(self.sync("--check")["in_sync"])
        copy = self.root / self.entry("sources/a.csv")["markdown"]["path"]
        copy.unlink()
        output = self.sync("--check")
        self.assertFalse(output["in_sync"])
        self.assertEqual(output["copies_to_regenerate"], ["sources/a.csv"])

    def test_missing_sources_folder_is_refused(self) -> None:
        shutil.rmtree(self.sources)
        result = subprocess.run(
            [sys.executable, "-I", str(CLI), "sync-sources", "--project-root", str(self.root)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("sources/ is missing", json.loads(result.stdout)["error"])

    def test_failed_conversion_is_recorded_without_stopping_the_sync(self) -> None:
        self.write("cassé.docx", b"not a zip")
        self.write("ok.csv", b"a\n1\n")
        output = self.sync()
        self.assertEqual(output["summary"]["failed"], 1)
        failed = self.entry("sources/cassé.docx")["markdown"]
        self.assertEqual(failed["state"], "failed")
        self.assertIn("invalid Office file", failed["error"])
        self.assertEqual(self.entry("sources/ok.csv")["markdown"]["state"], "up_to_date")

    def test_legacy_files_and_gitignore_rule_are_reported_not_changed(self) -> None:
        (self.root / ".gitignore").write_text("/sources/\n", encoding="utf-8")
        (self.root / "CLAUDE.md").write_text("Index : sources/source-index.md\n", encoding="utf-8")
        legacy = self.sources / "source-index.md"
        legacy.write_text("# Source Index\n", encoding="utf-8")
        warnings = " ".join(self.sync()["warnings"])
        self.assertIn(".gitignore excludes sources/", warnings)
        self.assertIn("legacy file sources/source-index.md", warnings)
        self.assertIn("CLAUDE.md still mentions", warnings)
        self.assertEqual(legacy.read_text(encoding="utf-8"), "# Source Index\n")
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "/sources/\n")

    # -- read-only guarantee ------------------------------------------------

    def test_writing_inside_sources_raises(self) -> None:
        with self.assertRaises(source_sync.SourceWriteError):
            source_sync.guarded_write_text(self.root, self.sources / "intrus.md", "x")
        with self.assertRaises(source_sync.SourceWriteError):
            source_sync.guarded_write_text(self.root, self.sources / "sous" / "dossier" / "x.md", "x")
        self.assertEqual(list(self.sources.iterdir()), [])

    def test_legacy_project_keeps_syncing_with_the_old_names(self) -> None:
        legacy = Path(tempfile.mkdtemp(dir=self.directory.name))
        (legacy / "_project-design").mkdir()
        (legacy / "_sources").mkdir()
        (legacy / "_sources" / "a.txt").write_text("a", encoding="utf-8")
        output = source_sync.sync_sources(legacy)
        self.assertEqual(output["index"], "_project-design/sources/index.json")
        index = json.loads((legacy / "_project-design" / "sources" / "index.json").read_text(encoding="utf-8"))
        self.assertEqual([item["path"] for item in index["sources"]], ["_sources/a.txt"])
        self.assertFalse((legacy / ".project-design").exists())
        self.assertFalse((legacy / "sources").exists())

    def test_writer_refuses_both_source_folder_names(self) -> None:
        current = Path(tempfile.mkdtemp(dir=self.directory.name))
        (current / ".project-design").mkdir()
        legacy = Path(tempfile.mkdtemp(dir=self.directory.name))
        (legacy / "_project-design").mkdir()
        for root in (current, legacy):
            for folder in ("sources", "_sources"):
                with self.subTest(root=root.name, folder=folder):
                    with self.assertRaises(source_sync.SourceWriteError):
                        source_sync.ManagedWriter(root).write_text(root / folder / "x.md", "x")

    def test_meeting_subfolders_keep_their_path(self) -> None:
        fixtures.docx(self.sources / "meeting" / "20261223_workshop" / "cr.docx")
        self.sync()
        path = "sources/meeting/20261223_workshop/cr.docx"
        entry = self.entry(path)
        self.assertEqual(
            entry["markdown"]["path"],
            ".project-design/sources/md/meeting/20261223_workshop/cr.docx.md",
        )
        self.assertTrue((self.managed / "md" / "meeting" / "20261223_workshop" / "cr.docx.md").is_file())

    def test_managed_folder_redirected_into_sources_is_refused(self) -> None:
        (self.root / ".project-design").mkdir()
        (self.sources / "piege").mkdir()
        (self.root / ".project-design" / "sources").symlink_to(self.sources / "piege", target_is_directory=True)
        self.write("a.csv", b"a\n1\n")
        result = subprocess.run(
            [sys.executable, "-I", str(CLI), "sync-sources", "--project-root", str(self.root)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("forbidden", json.loads(result.stdout)["error"])
        self.assertEqual(list((self.sources / "piege").iterdir()), [])

    def test_sync_never_changes_the_sources_tree(self) -> None:
        fixtures.docx(self.sources / "a.docx")
        fixtures.pptx(self.sources / "b.pptx")
        self.write("c.csv", b"a\n1\n")
        before = tree_digest(self.sources)
        self.sync()
        (self.sources / "c.csv").rename(self.sources / "d.csv")
        before_second = tree_digest(self.sources)
        self.sync()
        self.assertEqual(tree_digest(self.sources), before_second)
        self.assertEqual(len(before), 3)

    # -- links and migration -------------------------------------------------

    def test_drive_link_is_recorded_in_the_managed_index(self) -> None:
        result = subprocess.run(
            [sys.executable, "-I", str(CLI), "add-link", "--project-root", str(self.root),
             "--label", "Notes d'atelier", "--url", "https://docs.google.com/document/d/x/edit"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(json.loads(result.stdout)["status"], "ok")
        self.assertEqual(self.index()["links"][0]["label"], "Notes d'atelier")
        self.assertEqual(list(self.sources.iterdir()), [])
        rejected = subprocess.run(
            [sys.executable, "-I", str(CLI), "add-link", "--project-root", str(self.root),
             "--label", "x", "--url", "https://example.com/x"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(rejected.returncode, 2)

    def test_migration_merges_obsolete_paths_and_duplicate_rows(self) -> None:
        cctp = self.write("consultation/cctp.csv", b"a\n1\n")
        digest = hashlib.sha256(cctp.read_bytes()).hexdigest()
        gone = hashlib.sha256(b"gone").hexdigest()
        legacy = (
            "# Source Index\n\n| Added at | Kind | Reference | Original location | SHA-256 |\n"
            "| --- | --- | --- | --- | --- |\n"
            f"| 2026-10-21T08:00:00+00:00 | local-copy | cctp.csv | /Users/x/Desktop/cctp.csv | {digest} |\n"
            f"| 2026-11-02T08:00:00+00:00 | deposited-file | consultation/cctp.csv | unknown: deposited directly in _sources | {digest} |\n"
            f"| 2026-10-22T08:00:00+00:00 | deposited-file | vieux.pdf | unknown: deposited directly in _sources | {gone} |\n"
            "| 2026-10-23T08:00:00+00:00 | remote-link | Notes | https://docs.google.com/document/d/a | - |\n"
        )
        (self.sources / "source-index.md").write_text(legacy, encoding="utf-8")
        (self.sources / "links.md").write_text(
            "# Source Links\n\n- [Notes](https://docs.google.com/document/d/a)\n", encoding="utf-8"
        )
        before = tree_digest(self.sources)
        output = self.sync()
        self.assertEqual(output["migration"]["legacy_rows"], 3)
        self.assertEqual(output["migration"]["obsolete_paths"], 1)
        sources = self.index()["sources"]
        self.assertEqual(len(sources), 2)
        current = self.entry("sources/consultation/cctp.csv")
        self.assertEqual(current["first_indexed_at"], "2026-10-21T08:00:00Z")
        self.assertEqual(current["previous_paths"], ["sources/cctp.csv"])
        self.assertEqual(current["markdown"]["state"], "up_to_date")
        old = self.entry("sources/vieux.pdf")
        self.assertEqual(old["status"], "deleted")
        self.assertEqual(len(self.index()["links"]), 1)
        self.assertNotIn("/Users/x", (self.managed / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(tree_digest(self.sources), before)
        self.assertTrue(any("remove it yourself" in warning for warning in output["warnings"]))
        self.assertIsNone(self.sync().get("migration"))


class ConversionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)

    def tearDown(self) -> None:
        self.directory.cleanup()

    def test_docx_keeps_headings_tables_comments_tracked_changes_and_images(self) -> None:
        body = source_convert.convert(fixtures.docx(self.root / "a.docx"), "docx").body
        self.assertIn("## Objet du marché", body)
        self.assertIn("Le portail remplace le tableur[commentaire C1]", body)
        self.assertIn("{--5 jours--}{++3 jours++}", body)
        self.assertIn("[image n° 1]", body)
        self.assertIn("| Lecteur | Réserver |", body)
        self.assertIn("| C1 | Alice | 2026-11-29 09:30 | remplace le tableur | Et les archives ? |", body)
        self.assertIn("| Insertion | Bob | 2026-11-28 10:00 | 3 jours |", body)

    def test_pptx_has_one_section_per_slide_with_notes(self) -> None:
        conversion = source_convert.convert(fixtures.pptx(self.root / "a.pptx"), "pptx")
        self.assertEqual(conversion.pages, 2)
        self.assertIn("## Diapositive 1 — Contexte", conversion.body)
        self.assertIn("### Notes de l'orateur\n\nInsister sur le délai", conversion.body)
        self.assertIn("## Diapositive 2 — Cible", conversion.body)
        self.assertIn("[image diapositive 2]", conversion.body)

    def test_xlsx_has_one_table_per_sheet_with_dates(self) -> None:
        conversion = source_convert.convert(fixtures.xlsx(self.root / "a.xlsx"), "xlsx")
        self.assertEqual(conversion.pages, 2)
        self.assertIn("## Onglet « Lots »\n\n| Lot | Montant |", conversion.body)
        self.assertIn("| Portail | 12500 |", conversion.body)
        self.assertIn("## Onglet « Planning »", conversion.body)
        self.assertIn("| Recette | 2026-12-01 |", conversion.body)

    def test_office_part_with_a_dtd_is_refused(self) -> None:
        path = fixtures.write_zip(self.root / "piege.docx", {
            "word/document.xml": '<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><x/>',
        })
        with self.assertRaises(source_convert.ConversionError):
            source_convert.convert(path, "docx")

    def test_missing_pypdf_is_a_recorded_failure(self) -> None:
        path = self.root / "a.pdf"
        path.write_bytes(b"%PDF-1.4")
        with mock.patch.dict(sys.modules, {"pypdf": None}):
            with self.assertRaises(source_convert.ConversionError) as raised:
                source_convert.convert(path, "pdf")
        self.assertIn("pypdf is not installed", str(raised.exception))

    @unittest.skipUnless(HAS_PYPDF, "pypdf is not installed")
    def test_pdf_has_page_markers_and_annotations(self) -> None:
        path = fixtures.pdf(self.root / "a.pdf", ["Le portail remplace le tableur", "Page deux"], annotate=True)
        conversion = source_convert.convert(path, "pdf")
        self.assertEqual(conversion.pages, 2)
        self.assertFalse(conversion.ocr_needed)
        self.assertIn("<!-- page 1 -->\n\nLe portail remplace le tableur", conversion.body)
        self.assertIn("<!-- page 2 -->", conversion.body)
        self.assertIn(
            "| 1 | Alice | 2026-11-28 12:00 | Surlignage | Le portail remplace le tableur | A confirmer avec le client |",
            conversion.body,
        )
        self.assertIn("| 1 | Bob |  | Note |  | Voir annexe 2 |", conversion.body)

    @unittest.skipUnless(HAS_PYPDF, "pypdf is not installed")
    def test_scanned_pdf_needs_ocr_and_gets_no_copy(self) -> None:
        conversion = source_convert.convert(fixtures.pdf(self.root / "scan.pdf", [""], scanned=True), "pdf")
        self.assertTrue(conversion.ocr_needed)
        self.assertEqual(conversion.body, "")


@unittest.skipUnless(HAS_PYPDF, "pypdf is not installed")
class PdfSyncTests(SyncCase):
    def test_scanned_pdf_is_indexed_as_ocr_needed(self) -> None:
        fixtures.pdf(self.sources / "scan.pdf", [""], scanned=True)
        output = self.sync()
        self.assertEqual(output["changes"]["ocr_needed"], ["sources/scan.pdf"])
        entry = self.entry("sources/scan.pdf")
        self.assertEqual(entry["markdown"], {"path": None, "state": "ocr_needed", "error": None})
        self.assertFalse((self.managed / "md" / "scan.pdf.md").exists())


if __name__ == "__main__":
    unittest.main()
