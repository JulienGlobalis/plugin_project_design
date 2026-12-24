from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
BUNDLE = REPOSITORY_ROOT / "plugins/project-design"
SKILLS = BUNDLE / "skills"
sys.path.insert(0, str(SKILLS / "project-design/scripts"))

from project_memory import build_parser  # noqa: E402

READING_SKILLS = (
    "project-design", "project-framing", "functional-design",
    "document-project-canvas", "chatbot", "product-backlog", "document-product-backlog",
    "document-functional-design",
)


def text(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


class MemoryRulesContractTests(unittest.TestCase):
    def test_shared_rules_define_the_two_memories(self) -> None:
        rules = text(BUNDLE / "shared/quality-rules/README.md")
        self.assertIn("## Project Memory", rules)
        for phrase in (
            "never replaces it",
            "No skill and no plugin script reads, writes, lists, or moves `~/.claude/` or `~/.codex/`",
            "the project memory prevails: report the gap instead of settling it silently",
            "A skill other than `project-memory` never writes the memory itself",
            "propose the `project-memory` recovery once",
        ):
            self.assertIn(phrase, rules)

    def test_reading_skills_link_the_rules_and_never_write_the_memory(self) -> None:
        for skill in READING_SKILLS:
            with self.subTest(skill=skill):
                body = text(SKILLS / skill / "SKILL.md")
                self.assertIn("../../shared/quality-rules/README.md#project-memory", body)
                self.assertIn(".project-design/memory/", body)
        for skill in ("project-framing", "functional-design", "document-project-canvas",
                      "product-backlog", "document-product-backlog", "document-functional-design"):
            with self.subTest(skill=skill):
                self.assertIn("Never write the memory yourself", text(SKILLS / skill / "SKILL.md"))

    def test_project_memory_uses_the_hidden_workspace(self) -> None:
        body = text(SKILLS / "project-memory/SKILL.md")
        self.assertIn("METHODOLOGY VERSION 0.3", body)
        self.assertIn(".project-design/memory/", body)
        formats = text(SKILLS / "project-memory/references/memory-formats.md")
        self.assertIn("@.project-design/memory/memoire.md", formats)

    def test_project_memory_runs_the_layout_check_at_start(self) -> None:
        body = text(SKILLS / "project-memory/SKILL.md")
        for phrase in ("../../shared/quality-rules/README.md#project-layout",
                       "(`layout_check.py --project-root <project-root>`) once per conversation",
                       "read-only", "name the skill that can act"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, body)

    def test_chatbot_reads_the_memory_and_stays_read_only(self) -> None:
        body = text(SKILLS / "chatbot/SKILL.md")
        self.assertIn("`memoire.md`", body)
        self.assertIn("`decisions.md`", body)
        self.assertIn("Never propose a journal or decision entry during the session", body)
        self.assertIn("Never read the native memory of Claude Code or Codex", body)
        answer_format = text(SKILLS / "chatbot/references/answer-format.md")
        self.assertIn("Journal du 16/12/2026 (julie-martin, 14:32)", answer_format)

    def test_project_memory_skill_matches_the_script(self) -> None:
        body = (SKILLS / "project-memory/SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(body.startswith("---\nname: project-memory\n"))
        commands = set(build_parser()._subparsers._group_actions[0].choices)  # type: ignore[union-attr]
        self.assertEqual(commands, {
            "init-memory", "apply", "renumber-decision", "pin-plugin-version",
            "check-memory", "onboard", "scan-legacy",
        })
        for command in commands:
            self.assertIn(f"`{command}", body)
        for mode in ("### init-memory", "### log-session", "### consolidate-memory",
                     "### onboard", "### Recovery after a plugin update"):
            self.assertIn(mode, body)
        flat = " ".join(body.split())
        self.assertIn("never through the plugin scripts", flat)
        self.assertIn("The plugin never commits, pushes, or pulls", flat)
        self.assertRegex(flat, re.escape("references/memory-formats.md"))

    def test_memory_files_are_outside_the_document_header(self) -> None:
        header = text(BUNDLE / "shared/document-header/README.md")
        self.assertIn("shared project memory under `.project-design/memory/`", header)


if __name__ == "__main__":
    unittest.main()
