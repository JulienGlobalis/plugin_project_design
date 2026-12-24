"""The plugin holds ten implemented skills and no technical-design discipline."""

from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
PLUGIN = REPOSITORY_ROOT / "plugins/project-design"
SKILLS = PLUGIN / "skills"
EXPECTED = {
    "project-design", "project-framing", "functional-design", "product-backlog",
    "document-project-canvas", "document-functional-design", "document-product-backlog",
    "chatbot", "project-memory", "meeting",
}
CURRENT_DOCS = (
    REPOSITORY_ROOT / "README.md",
    REPOSITORY_ROOT / "development/documentation/USER_GUIDE.md",
    REPOSITORY_ROOT / "development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md",
)


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


class SkillInventoryTests(unittest.TestCase):

    def test_exactly_the_ten_skills_are_installed(self) -> None:
        installed = {path.parent.name for path in SKILLS.glob("*/SKILL.md")}
        self.assertEqual(installed, EXPECTED)
        self.assertFalse((SKILLS / "technical-design").exists())
        self.assertFalse((SKILLS / "document-technical-design").exists())

    def test_descriptions_pass_the_skill_validator_rules(self) -> None:
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                frontmatter = path.read_text(encoding="utf-8").split("---", 2)[1]
                description = next(line for line in frontmatter.splitlines()
                                   if line.startswith("description:"))
                self.assertNotIn("<", description)
                self.assertNotIn(">", description)
                self.assertLessEqual(len(description.split(":", 1)[1].strip()), 1024)

    def test_no_skill_is_a_placeholder(self) -> None:
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("FORECAST", text)
                self.assertNotIn("PLACEHOLDER", text)

    def test_no_reference_to_the_removed_skills(self) -> None:
        for path in sorted(PLUGIN.rglob("*.md")) + list(CURRENT_DOCS):
            with self.subTest(file=str(path.relative_to(REPOSITORY_ROOT))):
                text = flat(path)
                self.assertNotIn("`technical-design`", text)
                self.assertNotIn("document-technical-design", text)

    def test_readiness_no_longer_covers_technical_design(self) -> None:
        framing = flat(SKILLS / "project-framing/SKILL.md")
        structure = flat(SKILLS / "project-framing/references/framing-structure.md")
        functional = flat(SKILLS / "functional-design/references/functional-design.md")
        for text in (framing, structure):
            self.assertNotIn("Required before technical design", text)
        self.assertNotIn("Qualify technical-design and backlog-preparation readiness", functional)
        self.assertIn("outside the plugin", framing)


if __name__ == "__main__":
    unittest.main()
