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

# Runs a plugin script under an audit hook that records every file opening,
# directory listing, or change aimed at the native memory folders.
AUDIT_RUNNER = r'''
import json, os, runpy, sys
home = os.path.realpath(os.environ["HOME"])
targets = [os.path.join(home, name) for name in (".claude", ".codex")]
events = {"open", "os.listdir", "os.scandir", "os.mkdir", "os.remove", "os.rename",
          "os.rmdir", "os.chmod", "os.utime", "shutil.copyfile", "shutil.rmtree"}
seen = []
def hook(event, arguments):
    if event not in events or not arguments:
        return
    target = arguments[0]
    if isinstance(target, int) or target is None:
        return
    try:
        path = os.path.realpath(os.fsdecode(target))
    except (TypeError, ValueError):
        return
    if any(path == root or path.startswith(root + os.sep) for root in targets):
        seen.append(event + " " + path)
sys.addaudithook(hook)
script = sys.argv[1]
sys.argv = sys.argv[1:]
code = 0
try:
    runpy.run_path(script, run_name="__main__")
except SystemExit as exit_:
    code = exit_.code or 0
sys.stderr.write("NATIVE_ACCESS=" + json.dumps(seen) + "\n")
sys.exit(code)
'''


class NativeMemoryGuardTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        base = Path(self.temporary.name)
        self.home = base / "home"
        for folder in (".claude/projects/demo/memory", ".codex"):
            (self.home / folder).mkdir(parents=True)
        (self.home / ".claude/projects/demo/memory/MEMORY.md").write_text("perso\n", encoding="utf-8")
        (self.home / ".claude/notes.md").write_text("perso\n", encoding="utf-8")
        (self.home / ".codex/AGENTS.md").write_text("perso\n", encoding="utf-8")
        self.root = base / "project"
        self.root.mkdir()
        (self.root / "CLAUDE.md").write_text("# P\n\n@~/.claude/notes.md\n", encoding="utf-8")
        self.runner = base / "runner" / "audit.py"
        self.runner.parent.mkdir()
        self.runner.write_text(AUDIT_RUNNER, encoding="utf-8")
        self.plan = base / "plan.json"
        self.plan.write_text(json.dumps({
            "decisions": [{"decision": "A.", "scope": "S", "decider": "D", "source": "X"}],
            "journal": [{"request": "R.", "decisions": ["NEW-1"]}],
        }), encoding="utf-8")

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def audited(self, script: str, *arguments: str, root: Path | None = None) -> tuple[int, dict, list[str]]:
        result = subprocess.run(
            [sys.executable, "-I", str(self.runner), str(SCRIPTS / script), *arguments,
             "--project-root", str(root or self.root)],
            capture_output=True, text=True, check=False,
            env={**os.environ, "HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1"},
        )
        marker = [line for line in result.stderr.splitlines() if line.startswith("NATIVE_ACCESS=")]
        self.assertTrue(marker, result.stderr)
        return result.returncode, json.loads(result.stdout), json.loads(marker[-1].split("=", 1)[1])

    def test_no_command_touches_the_native_memory(self) -> None:
        commands = [
            ("workflow.py", "start", "--confirmed"),
            ("project_memory.py", "init-memory", "--create-claude-md", "--create-agents-md", "--confirmed"),
            ("project_memory.py", "apply", "--input", str(self.plan), "--author", "Julie", "--confirmed"),
            ("project_memory.py", "check-memory"),
            ("project_memory.py", "onboard"),
            ("project_memory.py", "scan-legacy"),
            ("workflow.py", "status"),
            ("project_status.py", "welcome"),
            ("project_status.py", "status"),
            ("source_workspace.py", "sync-sources"),
        ]
        for script, *arguments in commands:
            with self.subTest(command=" ".join(arguments[:1])):
                code, output, accesses = self.audited(script, *arguments)
                self.assertEqual(code, 0, output)
                self.assertEqual(accesses, [])
        legacy = self.legacy_project()
        for flag in ("--check", "--confirmed"):
            with self.subTest(command=f"migrate-layout {flag}"):
                code, output, accesses = self.audited(
                    "layout_migration.py", "migrate-layout", flag, root=legacy
                )
                self.assertEqual(code, 0, output)
                self.assertEqual(output["layout_before"], "legacy")
                self.assertEqual(accesses, [])

    def legacy_project(self) -> Path:
        """A small fictional « Démo » project as plugin 1.0.0 left it."""
        root = self.root.parent / "legacy"
        files = {
            "_project-design/project-canvas.md": "# Canvas Démo\n\nLes sources sont dans `_sources/`.\n",
            "_project-design/plugin.lock": json.dumps(
                {"memory_format": 1, "minimum_plugin_version": "1.0.0"}, indent=2, sort_keys=True
            ) + "\n",
            "_project-design/memory/memoire.md": "# Mémoire du projet\n\nVoir `_sources/`.\n",
            "_project-design/documents/project-canvas.md": "# Canvas Démo\n",
            "_sources/notes.md": "Notes de réunion Démo.\n",
            "CLAUDE.md": "# P\n\n@~/.claude/notes.md\n",
        }
        for name, content in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        return root

    def test_audit_runner_detects_a_real_access(self) -> None:
        control = self.runner.parent / "control.py"
        control.write_text(
            "import os, sys\n"
            "open(os.path.expanduser('~/.claude/notes.md')).read()\n"
            "os.listdir(os.path.expanduser('~/.codex'))\n"
            "print('{}')\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            [sys.executable, "-I", str(self.runner), str(control)],
            capture_output=True, text=True, check=False,
            env={**os.environ, "HOME": str(self.home)},
        )
        marker = [line for line in result.stderr.splitlines() if line.startswith("NATIVE_ACCESS=")]
        accesses = json.loads(marker[-1].split("=", 1)[1])
        self.assertEqual(len(accesses), 2, accesses)

    def test_native_folders_are_refused_as_targets(self) -> None:
        inside = self.home / ".claude" / "projects" / "demo"
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPTS / "project_memory.py"), "init-memory",
             "--confirmed", "--project-root", str(inside)],
            capture_output=True, text=True, check=False,
            env={**os.environ, "HOME": str(self.home)},
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("native memory", json.loads(result.stdout)["error"])
        self.assertEqual(sorted(path.name for path in inside.iterdir()), ["memory"])

    def test_plan_inputs_from_native_folders_are_refused(self) -> None:
        subprocess.run(
            [sys.executable, "-I", str(SCRIPTS / "project_memory.py"), "init-memory",
             "--confirmed", "--project-root", str(self.root)],
            capture_output=True, text=True, check=True,
            env={**os.environ, "HOME": str(self.home)},
        )
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPTS / "project_memory.py"), "apply", "--input",
             str(self.home / ".claude/notes.md"), "--confirmed", "--project-root", str(self.root)],
            capture_output=True, text=True, check=False,
            env={**os.environ, "HOME": str(self.home)},
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("native memory", json.loads(result.stdout)["error"])


if __name__ == "__main__":
    unittest.main()
