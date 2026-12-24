"""Contract tests for the meeting skill (meeting secretary)."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SKILL = REPOSITORY_ROOT / "plugins/project-design/skills/meeting/SKILL.md"


def flat() -> str:
    return " ".join(SKILL.read_text(encoding="utf-8").split())


class MeetingContractTests(unittest.TestCase):

    def test_meeting_asks_type_and_date_then_files_the_documents(self) -> None:
        text = flat()
        for phrase in (
            "METHODOLOGY VERSION 0.2",
            "Atelier (`workshop`)",
            "Comité projet (`committee`)",
            "JJ/MM/AAAA",
            "source_intake.py meeting-folder --type",
            "--another",
            "copy-in",
            "find-candidates",
            "source_intake.py move",
            "sync-sources",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_meeting_follows_the_script_on_taken_names_and_unorganized_sources(self) -> None:
        text = flat()
        for phrase in (
            "a name already taken gets ` (2)`",
            "give the new name",
            "When `ensure-layout` returns `legacy` and creates nothing",
            "the reorganization question belongs to `project-design`: propose it before creating "
            "the meeting folder, and stop",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertNotIn("without renaming", text)

    def test_meeting_does_not_analyse_the_meeting(self) -> None:
        self.assertIn("does not analyse", flat())

    def test_meeting_shows_the_shared_welcome_on_a_blank_project(self) -> None:
        text = flat()
        legacy = text.index("1.0.0 project not migrated: a legacy `_project-design/` or `_sources/` present without `.project-design/`")
        blank = text.index("project_status.py welcome")
        layout = text.index("`ensure-layout`")
        self.assertLess(legacy, blank)
        self.assertLess(blank, layout)
        for phrase in ("migrate-layout", "propose the migration through `project-design`",
                       "../project-design/references/welcome.md"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertNotIn("stop and propose `project-design`", text)
        refusals = text[text.index("## Refusals"):]
        self.assertNotIn("| No `.project-design/` and no legacy folder | Stop", refusals)
        self.assertIn("| No `.project-design/` and no legacy folder | Show the shared welcome", refusals)

if __name__ == "__main__":
    unittest.main()
