from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SKILL_ROOT = REPOSITORY_ROOT / "plugins/project-design/skills/document-product-backlog"
REFERENCES = SKILL_ROOT / "references"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(text.split())


class DocumentProductBacklogContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = read(SKILL_ROOT / "SKILL.md")
        cls.structure = read(REFERENCES / "document-structure.md")
        cls.formats = read(REFERENCES / "format-guidance.md")
        cls.checklist = read(REFERENCES / "quality-checklist.md")
        cls.everything = flat("\n".join((cls.skill, cls.structure, cls.formats, cls.checklist)))

    def test_skill_is_implemented_like_document_project_canvas(self) -> None:
        self.assertTrue(self.skill.startswith("---\nname: document-product-backlog\n"))
        self.assertNotIn("placeholder", self.skill.split("---", 2)[1].lower())
        self.assertIn("IMPLEMENTED METHODOLOGY VERSION 0.5", self.skill)
        for heading in ("### 1. Verify the Artefact Boundary", "### 2. Resolve the Documentary Request",
                        "### 3. Build a Content-Preservation Map", "### 4. Compose the Views",
                        "### 5. Produce the Requested Format", "### 6. Verify Content and Presentation",
                        "### 7. Deliver", "## Project Memory", "## Boundaries", "## References"):
            self.assertIn(heading, self.skill)
        for link in ("references/document-structure.md", "references/format-guidance.md",
                     "references/quality-checklist.md", "../../shared/document-model/README.md",
                     "../../shared/document-header/README.md"):
            self.assertIn(link, self.skill)

    def test_three_views_and_five_formats(self) -> None:
        for view in ("« Détaillée »", "« Par EPIC »", "« Version client »"):
            self.assertIn(view, self.everything)
        for name in ("native Markdown", "Google Sheets", "Microsoft Excel", "Microsoft Word", "Google Docs"):
            self.assertIn(name, self.everything)

    def test_spreadsheet_rules(self) -> None:
        for rule in ("« Cartouche » tab", "row 1 frozen and filterable", "no merged cell",
                     "`<Titre> – <Sous-titre> – v<M.m>`", "updated in place", "produced only on request",
                     "totals by formula", "`#C00000`", "backlog_check.py xlsx", "backlog_check.py docx"):
            self.assertIn(rule, self.everything)

    def test_client_view_and_handovers(self) -> None:
        for rule in ("no internal ID, internal source, or unvalidated proposal", "« Public cible »",
                     "listed in the delivery message", "hand over to `product-backlog`",
                     "return to `product-backlog`", "never changes the artefact"):
            self.assertIn(rule, self.everything)


    def test_declined_values_are_overwritten_only_through_product_backlog(self) -> None:
        skill = flat(self.skill)
        for phrase in (
            "values typed or cleared in the user columns",
            "regenerate and record the document although `values_pending` still lists those cells, "
            "as long as it lists no other cell",
            "`edited` still stops",
            "except the declined values that `product-backlog` handed over with the user's agreement",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)
        self.assertIn("handed over with the user's agreement", flat(self.checklist))

    def test_differences_outside_the_identified_rows_are_shown_and_handed_over(self) -> None:
        skill = flat(self.skill)
        for phrase in (
            "A difference outside the ID-keyed rows",
            "is shown with its section and passage",
            "handed over to its owner (`owner`) like the others",
            "a row without an ID, or a table with an ID column present on one side only, goes to `functional-design`",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_views_follow_the_two_tables(self) -> None:
        structure = flat(self.structure)
        self.assertIn("« Vue détaillée » renders the EPIC table and the User Stories table", structure)
        self.assertIn("« Vue par EPIC » renders the EPIC table", structure)
        self.assertIn("« Vue détaillée – EPIC »", structure)
        self.assertIn("« Vue détaillée – User Stories »", structure)
        for removed in ("Écart", "FNC", "Story points", "story points", "Estimation par EPIC",
                        "Légende des écarts", "EPIC orientation", "US orientation"):
            self.assertNotIn(removed, self.structure + self.skill + self.formats + self.checklist)

    def test_fnc_identifiers_only_in_conversion_rules(self) -> None:
        plugin = REPOSITORY_ROOT / "plugins/project-design"
        allowed = {
            plugin / "skills/functional-design/SKILL.md",
            plugin / "skills/functional-design/references/functional-design.md",
            plugin / "skills/functional-design/references/quality-checklist.md",
            plugin / "skills/product-backlog/SKILL.md",
            plugin / "skills/product-backlog/references/backlog-structure.md",
            plugin / "skills/project-design/scripts/backlog_check.py",
        }
        offenders = [str(path.relative_to(plugin)) for path in plugin.rglob("*")
                     if path.is_file() and path.suffix in {".md", ".py", ".json"}
                     and "FNC-" in path.read_text(encoding="utf-8") and path not in allowed]
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
