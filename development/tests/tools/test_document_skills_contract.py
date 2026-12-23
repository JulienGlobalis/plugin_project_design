from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
PLUGIN = REPOSITORY_ROOT / "plugins/project-design"
SKILLS = PLUGIN / "skills"
MODEL = PLUGIN / "shared/document-model/README.md"
DOCUMENT_SKILLS = ("document-project-canvas", "document-functional-design",
                   "document-technical-design", "document-product-backlog")
ANCHOR = "../../shared/document-model/README.md#markdown-first-and-complete-document"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


class DocumentSkillsContractTests(unittest.TestCase):
    def test_shared_model_defines_markdown_first_and_complete_document(self) -> None:
        model = flat(MODEL)
        self.assertIn("## Markdown First and Complete Document", model)
        for rule in ("always writes the Markdown document first",
                     "a format the document skill itself declares as implemented",
                     "a format supplied by the user", "a format defined by another skill",
                     "change the presentation only, never a word",
                     "The document holds every piece of information of the artefact",
                     "Asking the user which parts to keep is a future evolution",
                     "the user may then edit it as they wish"):
            self.assertIn(rule, model)

    def test_every_document_skill_applies_the_rule(self) -> None:
        for name in DOCUMENT_SKILLS:
            with self.subTest(skill=name):
                self.assertIn(ANCHOR, flat(SKILLS / name / "SKILL.md"))

    def test_implemented_document_skills_write_markdown_first(self) -> None:
        for name, artefact in (("document-project-canvas", "project-canvas"),
                               ("document-functional-design", "functional-design"),
                               ("document-product-backlog", "product-backlog")):
            with self.subTest(skill=name):
                text = flat(SKILLS / name / "SKILL.md")
                self.assertIn(f"`_project-design/documents/{artefact}.md`", text)
                self.assertNotIn("artificial Markdown duplicate", text)
                checklist = flat(SKILLS / name / "references/quality-checklist.md")
                self.assertIn("was written first and holds every piece of information", checklist)

    def test_backlog_document_renders_its_parameters(self) -> None:
        structure = flat(SKILLS / "document-product-backlog/references/document-structure.md")
        self.assertIn("« Paramètres », internal files only", structure)
        self.assertNotIn("never rendered", structure)


if __name__ == "__main__":
    unittest.main()
