from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SKILL_ROOT = REPOSITORY_ROOT / "plugins/project-design/skills/document-functional-design"
REFERENCES = SKILL_ROOT / "references"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(text.split())


class DocumentFunctionalDesignContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = read(SKILL_ROOT / "SKILL.md")
        cls.structure = read(REFERENCES / "document-structure.md")
        cls.checklist = read(REFERENCES / "quality-checklist.md")
        cls.everything = flat("\n".join((cls.skill, cls.structure, cls.checklist)))

    def test_skill_is_implemented_in_markdown_only(self) -> None:
        self.assertTrue(self.skill.startswith("---\nname: document-functional-design\n"))
        frontmatter = self.skill.split("---", 2)[1].lower()
        self.assertNotIn("placeholder", frontmatter)
        self.assertIn("IMPLEMENTED METHODOLOGY VERSION 0.4", self.skill)
        self.assertIn("MICROSOFT WORD AND GOOGLE DOCS", self.skill)
        self.assertNotIn("this version produces native Markdown only", self.everything)
        for heading in ("### 1. Verify the Artefact Boundary", "### 2. Build the Document by Copy",
                        "### 3. Verify Content and Presentation", "### 4. Deliver",
                        "## Project Memory", "## Boundaries", "## References"):
            self.assertIn(heading, self.skill)
        for link in ("references/document-structure.md", "references/quality-checklist.md",
                     "../../shared/document-model/README.md", "../../shared/document-header/README.md"):
            self.assertIn(link, self.skill)

    def test_document_is_the_whole_artefact_plus_one_heading(self) -> None:
        for rule in ("`documents/functional-design/functional-design.md`", "with a file copy, never by retyping",
                     "`## Sources et versions`", "immediately above the line `**Documents de référence**`",
                     "The only accepted differences are the inserted heading", "Insert nothing else, apart from a supplied difference section"):
            self.assertIn(rule, self.everything)

    def test_nothing_is_removed_in_this_version(self) -> None:
        for kept in ("« Points en attente »", "« À rédiger »", "« (retirée) »", "change history",
                     "« Proposition (sans source projet) : »"):
            self.assertIn(kept, self.everything)
        self.assertIn("Never remove a part of the artefact in this version", self.everything)
        self.assertIn("No table of contents, summary, readiness assessment", self.everything)

    def test_boundaries_and_handovers(self) -> None:
        for rule in ("return to `functional-design`", "reported to `functional-design`",
                     "never changes the artefact", "Never create a version or a date.",
                     "Never write the memory yourself"):
            self.assertIn(rule, self.everything)


if __name__ == "__main__":
    unittest.main()
