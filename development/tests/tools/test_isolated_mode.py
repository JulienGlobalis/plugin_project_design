from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"


class IsolatedModeTests(unittest.TestCase):
    """The scripts must run under `python3 -I`, which drops the script
    directory from sys.path, so their sibling imports must not depend on it."""

    def run_isolated(self, script: str, *arguments: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as working_directory:
            return subprocess.run(
                [sys.executable, "-I", str(SCRIPTS / script), *arguments],
                cwd=working_directory,
                capture_output=True,
                text=True,
                check=False,
            )

    def test_every_script_starts_in_isolated_mode(self) -> None:
        for script in ("init_workspace.py", "source_workspace.py", "workflow.py", "project_memory.py", "backlog_check.py", "source_intake.py", "document_state.py", "layout_migration.py", "layout_check.py", "document_content.py", "project_status.py"):
            with self.subTest(script=script):
                result = self.run_isolated(script, "--help")
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_workflow_status_runs_in_isolated_mode(self) -> None:
        with tempfile.TemporaryDirectory() as project:
            result = self.run_isolated("workflow.py", "status", "--project-root", project)
        self.assertNotIn("ModuleNotFoundError", result.stderr)
        self.assertIn('"status"', result.stdout)

    def test_source_sync_runs_in_isolated_mode(self) -> None:
        with tempfile.TemporaryDirectory() as project:
            (Path(project) / "sources").mkdir()
            result = self.run_isolated("source_workspace.py", "sync-sources", "--project-root", project)
        self.assertNotIn("ModuleNotFoundError", result.stderr)
        self.assertIn('"status": "ok"', result.stdout)


if __name__ == "__main__":
    unittest.main()
