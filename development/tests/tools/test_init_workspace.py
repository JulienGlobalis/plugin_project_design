from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts/init_workspace.py"


class InitializeWorkspaceTests(unittest.TestCase):
    def run_script(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_confirmation_is_required(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_script("--project-root", directory)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)["status"], "error")
            self.assertFalse((Path(directory) / ".project-design").exists())

    def test_dry_run_creates_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_script("--project-root", directory, "--confirmed", "--dry-run")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)["status"], "dry-run")
            self.assertFalse((Path(directory) / ".project-design").exists())
            self.assertFalse((Path(directory) / "sources").exists())
            self.assertFalse((Path(directory) / ".gitignore").exists())

    def test_initialization_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            first = self.run_script("--project-root", directory, "--confirmed")
            second = self.run_script("--project-root", directory, "--confirmed")
            self.assertEqual(json.loads(first.stdout)["status"], "created")
            self.assertEqual(json.loads(second.stdout)["status"], "existing")
            self.assertTrue((Path(directory) / "documents").is_dir())
            self.assertEqual(
                sorted(entry.name for entry in (Path(directory) / "sources").iterdir()),
                ["init", "meeting", "other"],
            )
            self.assertFalse((Path(directory) / ".gitignore").exists())

    def test_initialization_creates_the_hidden_workspace_and_documents(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_script("--project-root", directory, "--confirmed")
            self.assertEqual(result.returncode, 0)
            root = Path(directory)
            self.assertTrue((root / ".project-design").is_dir())
            self.assertTrue((root / "documents").is_dir())
            self.assertTrue((root / "sources").is_dir())
            self.assertFalse((root / "_project-design").exists())

    def test_existing_file_is_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory) / ".project-design"
            workspace.write_text("preserve", encoding="utf-8")
            result = self.run_script("--project-root", directory, "--confirmed")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(workspace.read_text(encoding="utf-8"), "preserve")

    def test_invalid_source_target_creates_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "sources").write_text("preserve", encoding="utf-8")
            result = self.run_script("--project-root", directory, "--confirmed")
            self.assertEqual(result.returncode, 2)
            self.assertFalse((Path(directory) / ".project-design").exists())

    def test_init_creates_the_three_source_folders(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_script("--project-root", directory, "--confirmed")
            self.assertEqual(json.loads(result.stdout)["sources_layout"], "missing")
            for name in ("init", "meeting", "other"):
                self.assertTrue((Path(directory) / "sources" / name).is_dir())

    def test_non_empty_folders_need_the_agreement(self) -> None:
        for relative in ("sources/readme.txt", "documents/x.md"):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as directory:
                target = Path(directory) / relative
                target.parent.mkdir()
                target.write_text("x", encoding="utf-8")
                result = self.run_script("--project-root", directory, "--confirmed")
                self.assertEqual(result.returncode, 2)
                error = json.loads(result.stdout)["error"]
                self.assertIn(relative.split("/")[0] + "/", error)
                self.assertIn("--use-existing", error)
                self.assertFalse((Path(directory) / ".project-design").exists())
                self.assertFalse((Path(directory) / "sources" / "init").exists())

    def test_a_folder_holding_only_ignored_files_counts_as_empty(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "sources").mkdir()
            (Path(directory) / "sources" / ".DS_Store").write_text("x", encoding="utf-8")
            result = self.run_script("--project-root", directory, "--confirmed")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertTrue((Path(directory) / "sources" / "init").is_dir())

    def test_agreed_unorganized_sources_wait_for_the_question(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "sources").mkdir()
            (Path(directory) / "sources" / "cctp.pdf").write_text("x", encoding="utf-8")
            result = self.run_script("--project-root", directory, "--confirmed", "--use-existing")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(json.loads(result.stdout)["sources_layout"], "legacy")
            self.assertFalse((Path(directory) / "sources" / "init").exists())
            self.assertTrue((Path(directory) / ".project-design").is_dir())

    def test_legacy_project_keeps_the_old_names(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "_project-design").mkdir()
            result = self.run_script("--project-root", directory, "--confirmed")
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIsNone(json.loads(result.stdout)["sources_layout"])
            self.assertTrue((Path(directory) / "_sources").is_dir())
            self.assertFalse((Path(directory) / "sources").exists())


if __name__ == "__main__":
    unittest.main()
