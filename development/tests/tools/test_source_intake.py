from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest import mock


TOOLS = Path(__file__).resolve().parent
REPOSITORY_ROOT = TOOLS.parents[2]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"
CLI = SCRIPTS / "source_intake.py"
for path in (str(TOOLS), str(SCRIPTS)):
    if path not in sys.path:
        sys.path.insert(0, path)

import memory_guard  # noqa: E402
import source_intake  # noqa: E402
from source_intake import IntakeError  # noqa: E402


def tree_digest(directory: Path) -> dict[str, str]:
    if not directory.exists():
        return {}
    return {
        path.relative_to(directory).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(directory.rglob("*")) if path.is_file()
    }


def all_paths(directory: Path) -> list[str]:
    return sorted(path.relative_to(directory).as_posix() for path in directory.rglob("*"))


class IntakeCase(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name).resolve() / "project"
        self.root.mkdir()
        (self.root / ".project-design").mkdir()
        self.sources = self.root / "sources"
        self.sources.mkdir()

    def write(self, relative: str, content: str = "data") -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def make_folders(self) -> None:
        for name in ("init", "meeting", "other"):
            (self.sources / name).mkdir(exist_ok=True)

    def write_index(self, *paths: str) -> None:
        entries = [
            {"id": f"SRC-{number:03d}", "path": path, "status": "active", "deleted_at": None}
            for number, path in enumerate(paths, 1)
        ]
        target = self.root / ".project-design/sources/index.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps({"schema_version": 1, "sources": [
            {"id": e["id"], "path": e["path"], "previous_paths": [], "sha256": "0" * 64,
             "kind": "text", "size": 1, "first_indexed_at": "2026-12-23T00:00:00Z",
             "deleted_at": None, "status": "active", "duplicate_of": None,
             "markdown": {"path": None, "state": "not_applicable", "error": None}}
            for e in entries], "links": []}), encoding="utf-8")

    def cli(self, *arguments: str, root: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", str(CLI), *arguments, "--project-root", str(root or self.root)],
            capture_output=True, text=True, check=False,
        )


class LayoutTests(IntakeCase):
    def test_ensure_layout_creates_the_three_folders_once(self) -> None:
        first = source_intake.ensure_layout(self.root)
        self.assertEqual(first["created"], ["sources/init", "sources/meeting", "sources/other"])
        self.assertEqual(first["layout"], "missing")
        self.assertEqual(source_intake.ensure_layout(self.root)["created"], [])

    def test_ensure_layout_reuses_a_case_variant(self) -> None:
        (self.sources / "Init").mkdir()
        self.assertEqual(source_intake.folder_names(self.root)["init"], "Init")
        source_intake.ensure_layout(self.root)
        names = sorted(path.name for path in self.sources.iterdir() if path.name.lower() == "init")
        self.assertEqual(names, ["Init"])
        self.assertEqual(source_intake.folder_names(self.root)["meeting"], "meeting")

    def test_unorganized_sources_are_not_marked_as_asked(self) -> None:
        self.write("sources/cctp.pdf")
        self.assertEqual(source_intake.ensure_layout(self.root), {"layout": "legacy", "created": []})
        self.assertFalse((self.sources / "init").exists())
        result = source_intake.ensure_layout(self.root, answered=True)
        self.assertEqual(result["created"], ["sources/init", "sources/meeting", "sources/other"])

    def test_status_reports_each_gap_without_writing(self) -> None:
        self.make_folders()
        self.write("sources/init/a.txt")
        self.write("sources/b.txt")
        self.write("sources/CCTP/c.txt")
        self.write("sources/meeting/2026-12-23 atelier/d.txt")
        self.write("sources/meeting/e.txt")
        self.write("sources/.DS_Store")
        self.write_index("sources/init/a.txt")
        before_files, before_paths = tree_digest(self.root), all_paths(self.root)
        status = source_intake.layout_status(self.root)
        self.assertEqual(status["layout"], "ok")
        self.assertEqual(status["unindexed"], [
            "sources/CCTP/c.txt", "sources/b.txt",
            "sources/meeting/2026-12-23 atelier/d.txt", "sources/meeting/e.txt",
        ])
        self.assertEqual(status["outside_folders"], ["sources/CCTP", "sources/b.txt"])
        self.assertEqual(sorted(status["meeting_issues"], key=lambda item: item["path"]), [
            {"path": "sources/meeting/2026-12-23 atelier", "reason": "name"},
            {"path": "sources/meeting/e.txt", "reason": "loose-file"},
        ])
        self.assertEqual(tree_digest(self.root), before_files)
        self.assertEqual(all_paths(self.root), before_paths)
        cli = self.cli("status")
        self.assertEqual(cli.returncode, 0, cli.stdout)
        self.assertEqual(json.loads(cli.stdout)["layout"], "ok")

    def test_status_matches_accented_names_with_the_index(self) -> None:
        self.make_folders()
        decomposed = unicodedata.normalize("NFD", "été.txt")
        self.write(f"sources/init/{decomposed}")
        self.write_index(unicodedata.normalize("NFC", "sources/init/été.txt"))
        self.assertEqual(source_intake.layout_status(self.root)["unindexed"], [])


class CopyTests(IntakeCase):
    def outside(self, name: str, content: str = "data") -> Path:
        path = self.root.parent / "outside" / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_copy_in_copies_and_keeps_the_original(self) -> None:
        original = self.outside("cr.pdf", "hello")
        os.utime(original, (1_700_000_000, 1_700_000_000))
        results = source_intake.IntakeWriter(self.root).copy_in([original], "Meeting/20261223_workshop")
        self.assertEqual(results[0]["result"], "copied")
        self.assertEqual(results[0]["target"], "sources/meeting/20261223_workshop/cr.pdf")
        copy = self.root / results[0]["target"]
        self.assertEqual(copy.read_text(encoding="utf-8"), "hello")
        self.assertEqual(int(copy.stat().st_mtime), 1_700_000_000)
        self.assertTrue(original.is_file())

    def test_copy_in_skips_identical_content(self) -> None:
        self.write("sources/init/existing.pdf", "same")
        original = self.outside("other-name.pdf", "same")
        results = source_intake.IntakeWriter(self.root).copy_in([original], "other")
        self.assertEqual(results[0]["result"], "already-present")
        self.assertEqual(results[0]["same_as"], "sources/init/existing.pdf")
        self.assertFalse((self.sources / "other" / "other-name.pdf").exists())

    def test_copy_in_renames_on_name_collision(self) -> None:
        writer = source_intake.IntakeWriter(self.root)
        targets = []
        for content in ("one", "two", "three"):
            results = writer.copy_in([self.outside("cr.pdf", content)], "init")
            targets.append(results[0]["target"])
        self.assertEqual(targets, [
            "sources/init/cr.pdf", "sources/init/cr (2).pdf", "sources/init/cr (3).pdf",
        ])

    def test_copy_in_requires_confirmation(self) -> None:
        original = self.outside("cr.pdf")
        before = all_paths(self.root)
        result = self.cli("copy-in", "--to", "init", "--file", str(original))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "error")
        self.assertEqual(all_paths(self.root), before)
        confirmed = self.cli("copy-in", "--to", "init", "--file", str(original), "--confirmed")
        self.assertEqual(confirmed.returncode, 0, confirmed.stdout)
        self.assertTrue((self.sources / "init/cr.pdf").is_file())

    def test_copy_in_refuses_native_memory_and_links(self) -> None:
        native = Path(self.directory.name).resolve() / ".claude"
        native.mkdir()
        secret = native / "memory.md"
        secret.write_text("private", encoding="utf-8")
        link = self.root.parent / "outside-link.txt"
        link.symlink_to(self.outside("real.txt"))
        with mock.patch.object(memory_guard, "native_roots", return_value=[native]):
            results = source_intake.IntakeWriter(self.root).copy_in([secret, link], "init")
        self.assertEqual([item["result"] for item in results], ["refused", "refused"])
        self.assertTrue(all(item["reason"] for item in results))
        self.assertEqual(tree_digest(self.sources), {})

    def test_copy_in_leaves_nothing_behind_when_the_copy_fails(self) -> None:
        first = self.outside("a.txt", "first")
        second = self.outside("b.txt", "second")
        real = source_intake.shutil.copyfileobj
        calls = []

        def failing(source, handle, *args):
            calls.append(1)
            if len(calls) == 1:
                handle.write(b"par")
                raise OSError(28, "No space left on device")
            return real(source, handle, *args)

        with mock.patch.object(source_intake.shutil, "copyfileobj", side_effect=failing):
            results = source_intake.IntakeWriter(self.root).copy_in([first, second], "init")
        self.assertEqual([item["result"] for item in results], ["refused", "copied"])
        self.assertIn("No space left", results[0]["reason"])
        self.assertFalse((self.sources / "init/a.txt").exists())
        self.assertEqual((self.sources / "init/b.txt").read_text(encoding="utf-8"), "second")
        self.assertTrue(first.is_file())

    def test_copy_in_reports_an_unreadable_file_without_aborting(self) -> None:
        unreadable = self.outside("x.txt", "x")
        good = self.outside("y.txt", "y")
        real = source_intake.sha256

        def picky(path):
            if Path(path) == unreadable:
                raise PermissionError(13, "Permission denied")
            return real(path)

        with mock.patch.object(source_intake, "sha256", side_effect=picky):
            results = source_intake.IntakeWriter(self.root).copy_in([unreadable, good], "init")
        self.assertEqual([item["result"] for item in results], ["refused", "copied"])


class MoveTests(IntakeCase):
    def test_move_keeps_a_subfolder_whole(self) -> None:
        self.write("sources/CCTP/b/c.txt", "deep")
        result = source_intake.IntakeWriter(self.root).move(self.sources / "CCTP", "init")
        self.assertEqual(result["to"], "sources/init/CCTP")
        self.assertEqual(result["from"], "sources/CCTP")
        self.assertEqual((self.sources / "init/CCTP/b/c.txt").read_text(encoding="utf-8"), "deep")
        self.assertFalse((self.sources / "CCTP").exists())

    def test_move_never_overwrites(self) -> None:
        self.write("sources/init/a.txt", "old")
        self.write("sources/a.txt", "new")
        with self.assertRaises(IntakeError):
            source_intake.IntakeWriter(self.root).move(self.sources / "a.txt", "init")
        self.assertEqual((self.sources / "init/a.txt").read_text(encoding="utf-8"), "old")
        self.assertEqual((self.sources / "a.txt").read_text(encoding="utf-8"), "new")

    def test_move_refuses_other_targets(self) -> None:
        self.write("sources/a.txt")
        writer = source_intake.IntakeWriter(self.root)
        for target in ("../x", "documents", "archive", "/abs", "init//x", "init/../../x"):
            with self.subTest(target=target), self.assertRaises(IntakeError):
                writer.move(self.sources / "a.txt", target)
        self.assertTrue((self.sources / "a.txt").is_file())
        self.assertEqual(all_paths(self.sources), ["a.txt"])

    def test_move_refuses_plugin_and_document_folders(self) -> None:
        self.write(".project-design/state.json", "{}")
        self.write("documents/project-canvas/x.md")
        self.write(".git/config")
        self.write(".hidden/x.txt")
        writer = source_intake.IntakeWriter(self.root)
        for source in (".project-design/state.json", "documents/project-canvas/x.md",
                       ".git/config", ".hidden/x.txt", ".project-design", "sources"):
            with self.subTest(source=source), self.assertRaises(IntakeError):
                writer.move(self.root / source, "init")
        self.assertTrue((self.root / ".project-design/state.json").is_file())

    def test_move_from_the_project_folder(self) -> None:
        self.write("cr.txt", "minutes")
        result = source_intake.IntakeWriter(self.root).move(self.root / "cr.txt", "meeting/20261223_workshop")
        self.assertEqual(result["to"], "sources/meeting/20261223_workshop/cr.txt")
        self.assertFalse((self.root / "cr.txt").exists())
        cli = self.cli("move", "--path", "x.txt", "--to", "init")
        self.assertEqual(cli.returncode, 2)

    def test_move_reports_a_git_tracked_file(self) -> None:
        self.write("cr.txt", "minutes")
        self.write("local.txt", "untracked")
        env = {"HOME": str(self.root.parent), "GIT_CONFIG_NOSYSTEM": "1"}
        with mock.patch.dict(os.environ, env):
            subprocess.run(["git", "init", "-q", str(self.root)], check=True)
            subprocess.run(["git", "-C", str(self.root), "add", "cr.txt"], check=True)
            subprocess.run(["git", "-C", str(self.root), "-c", "user.name=T", "-c", "user.email=t@example.com",
                            "commit", "-q", "-m", "x"], check=True)
            writer = source_intake.IntakeWriter(self.root)
            tracked = writer.move(self.root / "cr.txt", "init")
            untracked = writer.move(self.root / "local.txt", "init")
        self.assertTrue(tracked["git_tracked"])
        self.assertFalse(untracked["git_tracked"])


class MeetingFolderTests(IntakeCase):
    def test_meeting_folder_names_and_suffixes(self) -> None:
        first = source_intake.meeting_folder(self.root, "workshop", "2026-12-23")
        self.assertEqual(first, {"folder": "sources/meeting/20261223_workshop", "exists": False, "created": False})
        self.assertFalse((self.sources / "meeting").exists())
        created = source_intake.meeting_folder(self.root, "workshop", "2026-12-23", create=True)
        self.assertEqual((created["exists"], created["created"]), (False, True))
        again = source_intake.meeting_folder(self.root, "workshop", "2026-12-23", create=True)
        self.assertEqual((again["exists"], again["created"]), (True, False))
        second = source_intake.meeting_folder(self.root, "workshop", "2026-12-23", another=True, create=True)
        self.assertEqual(second["folder"], "sources/meeting/20261223_workshop_2")
        third = source_intake.meeting_folder(self.root, "workshop", "2026-12-23", another=True)
        self.assertEqual(third["folder"], "sources/meeting/20261223_workshop_3")
        self.assertFalse((self.sources / "meeting/20261223_workshop_3").exists())
        committee = source_intake.meeting_folder(self.root, "committee", "2026-12-23", create=True)
        self.assertEqual(committee["folder"], "sources/meeting/20261223_committee")
        self.assertTrue((self.sources / "meeting/20261223_committee").is_dir())
        cli = self.cli("meeting-folder", "--type", "committee", "--date", "2026-12-24", "--confirmed")
        self.assertEqual(json.loads(cli.stdout)["created"], True)

    def test_meeting_folder_reuses_the_meeting_case_variant(self) -> None:
        (self.sources / "Meeting").mkdir()
        result = source_intake.meeting_folder(self.root, "workshop", "2026-12-23", create=True)
        self.assertEqual(result["folder"], "sources/Meeting/20261223_workshop")
        self.assertTrue((self.sources / "Meeting/20261223_workshop").is_dir())

    def test_meeting_folder_rejects_bad_input(self) -> None:
        for meeting_type, date in (("atelier", "2026-12-23"), ("workshop", "23/12/2026"),
                                   ("workshop", "2026-02-30")):
            with self.subTest(meeting_type=meeting_type, date=date), self.assertRaises(IntakeError):
                source_intake.meeting_folder(self.root, meeting_type, date)


class CandidateTests(IntakeCase):
    def test_find_candidates_lists_unindexed_files_newest_first(self) -> None:
        stamps = {
            "old.txt": 1_600_000_000, "sources/in.txt": 1_700_000_000, "new.docx": 1_800_000_000,
            "sources/indexed.txt": 1_900_000_000, ".git/x": 1_900_000_001,
            "node_modules/m.js": 1_900_000_002, "documents/d.md": 1_900_000_003,
            ".project-design/s.json": 1_900_000_004, "README.md": 1_900_000_005,
            "sub/.hidden.txt": 1_900_000_006,
        }
        for relative, stamp in stamps.items():
            path = self.write(relative)
            os.utime(path, (stamp, stamp))
        self.write_index("sources/indexed.txt")
        candidates = source_intake.find_candidates(self.root)
        self.assertEqual([item["path"] for item in candidates], ["new.docx", "sources/in.txt", "old.txt"])
        self.assertEqual([item["in_sources"] for item in candidates], [False, True, False])
        self.assertEqual(candidates[0]["size"], 4)
        self.assertRegex(candidates[0]["modified"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(len(source_intake.find_candidates(self.root, limit=1)), 1)
        cli = self.cli("find-candidates", "--limit", "2")
        self.assertEqual(len(json.loads(cli.stdout)["candidates"]), 2)

    def test_find_candidates_skips_documents_only_at_the_project_root(self) -> None:
        for relative in ("sources/documents/old.txt", "client/documents/spec.txt",
                         "documents/project-canvas/x.md", "client/node_modules/m.js",
                         "client/.cache/c.txt"):
            self.write(relative)
        paths = {item["path"] for item in source_intake.find_candidates(self.root)}
        self.assertEqual(paths, {"sources/documents/old.txt", "client/documents/spec.txt"})


class ProjectStateTests(IntakeCase):
    def test_intake_refuses_a_legacy_project(self) -> None:
        legacy = Path(self.directory.name).resolve() / "legacy"
        (legacy / "_project-design").mkdir(parents=True)
        result = self.cli("ensure-layout", root=legacy)
        self.assertEqual(result.returncode, 2)
        self.assertIn("migrate-layout", json.loads(result.stdout)["error"])
        self.assertFalse((legacy / "sources").exists())
        with self.assertRaises(IntakeError):
            source_intake.IntakeWriter(legacy)


if __name__ == "__main__":
    unittest.main()
