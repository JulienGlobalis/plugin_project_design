from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts/source_workspace.py"


class SourceWorkspaceTests(unittest.TestCase):
    def run_cli(self, root: Path, command: str, *arguments: str) -> tuple[subprocess.CompletedProcess[str], dict]:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), command, "--project-root", str(root), *arguments],
            check=False,
            capture_output=True,
            text=True,
        )
        return result, json.loads(result.stdout)

    def test_initialization_requires_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result, output = self.run_cli(root, "init")
            self.assertEqual(result.returncode, 2)
            self.assertIn("confirmation", output["error"])
            self.assertFalse((root / "_sources").exists())

    def test_initialization_creates_only_the_empty_user_folder(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result, output = self.run_cli(root, "init", "--confirmed")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(output["result"], "created")
            self.assertEqual(list((root / "_sources").iterdir()), [])
            self.assertFalse((root / ".gitignore").exists())

    def test_initialization_is_idempotent_and_never_touches_existing_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "_sources").mkdir()
            (root / "_sources" / "cctp.pdf").write_bytes(b"cctp")
            _, output = self.run_cli(root, "init", "--confirmed")
            self.assertEqual(output["result"], "existing")
            self.assertEqual([path.name for path in (root / "_sources").iterdir()], ["cctp.pdf"])

    def test_local_copy_command_no_longer_exists(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "add-local", "--project-root", directory,
                 "--source", "x", "--confirmed-copy"],
                check=False, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2)

    def test_index_documents_is_an_alias_of_sync_sources(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(root, "init", "--confirmed")
            (root / "_sources" / "brief.md").write_text("brief", encoding="utf-8")
            result, output = self.run_cli(root, "index-documents")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(output["changes"]["new"], ["_sources/brief.md"])
            self.assertTrue((root / "_project-design" / "sources" / "index.json").is_file())
            self.assertEqual([path.name for path in (root / "_sources").iterdir()], ["brief.md"])

    def test_source_workspace_symlink_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            (root / "_sources").symlink_to(outside, target_is_directory=True)
            result, output = self.run_cli(root, "init", "--confirmed")
            self.assertEqual(result.returncode, 2)
            self.assertIn("symbolic link", output["error"])


if __name__ == "__main__":
    unittest.main()
