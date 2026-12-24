from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
PLUGIN = REPOSITORY_ROOT / "plugins/project-design"
SKILLS = PLUGIN / "skills"
MODEL = PLUGIN / "shared/document-model/README.md"
DOCUMENT_SKILLS = ("document-project-canvas", "document-functional-design",
                   "document-product-backlog")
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
                self.assertIn(f"`documents/{artefact}/{artefact}.md`", text)
                self.assertNotIn("artificial Markdown duplicate", text)
                checklist = flat(SKILLS / name / "references/quality-checklist.md")
                self.assertIn("was written first and holds every piece of information", checklist)

    def test_backlog_document_renders_its_parameters(self) -> None:
        structure = flat(SKILLS / "document-product-backlog/references/document-structure.md")
        self.assertIn("« Paramètres », internal files only", structure)
        self.assertNotIn("never rendered", structure)

    def test_document_skills_check_and_record_fingerprints(self) -> None:
        for name, d, version in (("document-project-canvas", "project-canvas", "0.10"),
                                 ("document-functional-design", "functional-design", "0.3"),
                                 ("document-product-backlog", "product-backlog", "0.4")):
            with self.subTest(skill=name):
                skill = SKILLS / name
                text = flat(skill / "SKILL.md") + " " + " ".join(
                    flat(path) for path in sorted((skill / "references").glob("*.md")))
                for phrase in (f"documents/{d}/{d}.md",
                               f"document_state.py check --deliverable {d}",
                               f"document_state.py record --deliverable {d}",
                               "Nothing is overwritten without the user's agreement",
                               "document_state.py move",
                               "no presentation and no format question",
                               "show the differences with the new rendering and ask",
                               "`registered` is false", "`edited` is true", "`stale`",
                               "a table handed over by the business skill",
                               "layout_check.py --project-root"):
                    self.assertIn(phrase, text)
                self.assertIn(f"METHODOLOGY VERSION {version} ", flat(skill / "SKILL.md"))
        backlog = flat(SKILLS / "document-product-backlog/SKILL.md") + " " + flat(
            SKILLS / "document-product-backlog/references/document-structure.md")
        for phrase in ("values_pending", "hand over to `product-backlog`",
                       "keeps the ## EPIC and ## User Stories headings"):
            self.assertIn(phrase, backlog)
        canvas = flat(SKILLS / "document-project-canvas/SKILL.md")
        self.assertIn("documents/project-canvas/project-canvas.docx", canvas)

    def test_legacy_fallback_names_the_working_file(self) -> None:
        for name, deliverable in (("document-project-canvas", "project-canvas"),
                                  ("document-functional-design", "functional-design"),
                                  ("document-product-backlog", "product-backlog")):
            with self.subTest(skill=name):
                lines = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8").splitlines()
                naming = [line for line in lines if f"`_project-design/{deliverable}.md`" in line]
                self.assertTrue(naming, f"{name} does not name the 1.0.0 working file")
                self.assertTrue(all("1.0.0" in line for line in naming), naming)

    def test_fix_round_one_alignments(self) -> None:
        fd = flat(SKILLS / "document-functional-design/SKILL.md") + " " + flat(
            SKILLS / "document-functional-design/references/document-structure.md") + " " + flat(
            SKILLS / "document-functional-design/references/quality-checklist.md")
        self.assertIn("separate file of `documents/functional-design/`", fd)
        self.assertIn("separate file", flat(SKILLS / "document-functional-design/references/quality-checklist.md"))
        self.assertIn("HANDED OVER OR SUPPLIED", flat(SKILLS / "document-project-canvas/SKILL.md"))
        structure = flat(SKILLS / "document-product-backlog/references/document-structure.md")
        self.assertNotIn("under these headings or tab names", structure)
        self.assertIn("no wrapper heading", structure)
        self.assertIn("under its own `## Vue par EPIC` heading", structure)


if __name__ == "__main__":
    unittest.main()
