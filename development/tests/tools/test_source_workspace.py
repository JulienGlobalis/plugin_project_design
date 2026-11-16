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

    def test_initialization_creates_index_links_and_gitignore_without_subdirectory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result, output = self.run_cli(root, "init", "--confirmed")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(output["result"], "created")
            self.assertFalse((root / "_sources" / "documents").exists())
            self.assertEqual(
                sorted(path.name for path in (root / "_sources").iterdir()),
                ["links.md", "source-index.md"],
            )
            self.assertTrue((root / "_sources" / "source-index.md").is_file())
            self.assertTrue((root / "_sources" / "links.md").is_file())
            self.assertEqual((root / ".gitignore").read_text(encoding="utf-8"), "/_sources/\n")

    def test_initialization_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(root, "init", "--confirmed")
            _, output = self.run_cli(root, "init", "--confirmed")
            self.assertEqual(output["result"], "existing")
            self.assertEqual((root / ".gitignore").read_text(encoding="utf-8").count("/_sources/"), 1)

    def test_local_copy_requires_confirmation_and_never_overwrites(self) -> None:
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as source_directory:
            root = Path(directory)
            source = Path(source_directory) / "brief.md"
            source.write_text("project brief", encoding="utf-8")
            self.run_cli(root, "init", "--confirmed")
            denied, _ = self.run_cli(root, "add-local", "--source", str(source))
            self.assertEqual(denied.returncode, 2)
            accepted, output = self.run_cli(
                root, "add-local", "--source", str(source), "--confirmed-copy"
            )
            self.assertEqual(accepted.returncode, 0)
            self.assertEqual(Path(output["destination"]), root.resolve() / "_sources" / "brief.md")
            self.assertTrue(Path(output["destination"]).is_file())
            duplicate, _ = self.run_cli(
                root, "add-local", "--source", str(source), "--confirmed-copy"
            )
            self.assertEqual(duplicate.returncode, 2)

    def test_local_copy_accepts_a_user_chosen_subdirectory(self) -> None:
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as source_directory:
            root = Path(directory)
            source = Path(source_directory) / "cctp.pdf"
            source.write_bytes(b"cctp")
            self.run_cli(root, "init", "--confirmed")
            result, output = self.run_cli(
                root, "add-local", "--source", str(source), "--confirmed-copy",
                "--subdirectory", "consultation/pieces",
            )
            self.assertEqual(result.returncode, 0)
            self.assertEqual(
                Path(output["destination"]),
                root.resolve() / "_sources" / "consultation" / "pieces" / "cctp.pdf",
            )
            index = (root / "_sources" / "source-index.md").read_text(encoding="utf-8")
            self.assertIn("| consultation/pieces/cctp.pdf |", index)
            escaped, _ = self.run_cli(
                root, "add-local", "--source", str(source), "--confirmed-copy",
                "--subdirectory", "../outside",
            )
            self.assertEqual(escaped.returncode, 2)

    def test_deposited_documents_are_indexed_recursively_once_without_change(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(root, "init", "--confirmed")
            top = root / "_sources" / "brief.md"
            top.write_text("brief", encoding="utf-8")
            nested = root / "_sources" / "manuels" / "2026" / "manual.pdf"
            nested.parent.mkdir(parents=True)
            nested.write_bytes(b"manual")
            hidden = root / "_sources" / ".cache" / "ignored.txt"
            hidden.parent.mkdir()
            hidden.write_text("ignored", encoding="utf-8")
            _, first = self.run_cli(root, "index-documents")
            _, second = self.run_cli(root, "index-documents")
            self.assertEqual(first["indexed"], ["brief.md", "manuels/2026/manual.pdf"])
            self.assertEqual(second["indexed"], [])
            index = (root / "_sources" / "source-index.md").read_text(encoding="utf-8")
            self.assertEqual(index.count("| manuels/2026/manual.pdf |"), 1)
            self.assertIn(
                "| deposited-file | manuels/2026/manual.pdf | unknown: deposited directly in _sources |",
                index,
            )
            self.assertNotIn("ignored.txt", index)
            self.assertEqual(nested.read_bytes(), b"manual")

    def test_legacy_documents_rows_are_not_indexed_twice(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(root, "init", "--confirmed")
            legacy = root / "_sources" / "documents" / "manual.pdf"
            legacy.parent.mkdir()
            legacy.write_bytes(b"manual")
            index_path = root / "_sources" / "source-index.md"
            with index_path.open("a", encoding="utf-8") as handle:
                handle.write("| 2026-10-21T00:00:00+00:00 | deposited-file | manual.pdf | _sources/documents | - |\n")
            _, output = self.run_cli(root, "index-documents")
            self.assertEqual(output["indexed"], [])

    def test_drive_link_is_indexed_without_export(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(root, "init", "--confirmed")
            result, _ = self.run_cli(
                root, "add-link", "--label", "Discovery notes",
                "--url", "https://docs.google.com/document/d/example/edit"
            )
            self.assertEqual(result.returncode, 0)
            self.assertIn("Discovery notes", (root / "_sources" / "links.md").read_text(encoding="utf-8"))
            self.assertEqual(
                sorted(path.name for path in (root / "_sources").iterdir()),
                ["links.md", "source-index.md"],
            )

    def test_non_google_remote_link_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_cli(root, "init", "--confirmed")
            result, output = self.run_cli(
                root, "add-link", "--label", "Other", "--url", "https://example.com/source"
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("Google Drive", output["error"])

    def test_source_workspace_symlink_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as outside:
            root = Path(directory)
            (root / "_sources").symlink_to(outside, target_is_directory=True)
            result, output = self.run_cli(root, "init", "--confirmed")
            self.assertEqual(result.returncode, 2)
            self.assertIn("symbolic link", output["error"])


if __name__ == "__main__":
    unittest.main()
