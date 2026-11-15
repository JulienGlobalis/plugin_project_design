from __future__ import annotations

import re
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SKILL_ROOT = REPOSITORY_ROOT / "plugins/project-design/skills/functional-design"
SKILL = SKILL_ROOT / "SKILL.md"
STRUCTURE = SKILL_ROOT / "references/functional-design.md"
CHECKLIST = SKILL_ROOT / "references/quality-checklist.md"
EXAMPLE = SKILL_ROOT / "references/functional-design-example.md"
BACKLOG = SKILL_ROOT / "references/product-backlog.md"
FRAMING_SKILL = REPOSITORY_ROOT / "plugins/project-design/skills/project-framing/SKILL.md"


class FunctionalDesignContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")
        cls.structure = STRUCTURE.read_text(encoding="utf-8")
        cls.checklist = CHECKLIST.read_text(encoding="utf-8")
        cls.example = EXAMPLE.read_text(encoding="utf-8")

    def test_skill_is_implemented_and_links_runtime_references(self) -> None:
        self.assertRegex(self.skill, r"IMPLEMENTED — METHODOLOGY VERSION \d+\.\d+")
        self.assertNotIn("installed entry is a placeholder", self.skill.lower())
        for reference in (
            "references/functional-design.md",
            "references/quality-checklist.md",
            "references/functional-design-example.md",
        ):
            self.assertIn(reference, self.skill)

    def test_living_artefact_contract_is_explicit(self) -> None:
        for term in (
            "stable identifiers",
            "Addition",
            "Clarification",
            "Correction",
            "Deprecation",
            "Replacement",
            "change history",
        ):
            self.assertIn(term, self.skill + self.structure)

    def test_requested_structure_is_covered(self) -> None:
        for heading in (
            "## 1. Actors and Roles",
            "## 2. General Specifications",
            "### 2.1 Global Processes",
            "### 2.2 Product, Module, and Feature Inventory",
            "## 3. Detailed Functional Specifications",
            "#### General Information",
            "#### Nominal Scenario",
            "#### Alternative Valid Scenarios",
            "#### Errors and Exceptions",
            "#### Acceptance Criteria",
            "#### Questions and Required Decisions",
            "#### Interfaces and Fields",
            "#### Feature-Specific Business Rules",
            "#### Messages",
            "## 4. Annexes",
            "### 4.1 Global Message Catalog",
        ):
            self.assertIn(heading, self.structure)

    def test_example_inventory_and_details_have_the_same_features(self) -> None:
        inventory = set(re.findall(r"^\| (FNC-\d+) \|", self.example, re.MULTILINE))
        details = set(
            re.findall(r"^### 3\.\d+ (FNC-\d+) —", self.example, re.MULTILINE)
        )
        self.assertTrue(inventory)
        self.assertEqual(inventory, details)

    def test_example_message_references_resolve_to_catalog(self) -> None:
        referenced = set(re.findall(r"\bMSG-\d+\b", self.example))
        catalog_match = re.search(
            r"### 4\.1 Catalogue global des messages\n(?P<body>.*?)(?:\n## |\Z)",
            self.example,
            re.DOTALL,
        )
        self.assertIsNotNone(catalog_match)
        defined = set(
            re.findall(r"^\| (MSG-\d+) \|", catalog_match.group("body"), re.MULTILINE)
        )
        self.assertTrue(defined)
        self.assertEqual(referenced, defined)

    def test_boundaries_exclude_technical_design_and_backlog_content(self) -> None:
        combined = self.skill + self.checklist
        for excluded in (
            "database schema",
            "API design",
            "implementation task",
            "priority",
            "estimate",
            "backlog",
            "document template",
        ):
            self.assertIn(excluded.lower(), combined.lower())

    def test_backlog_file_is_seeded_from_canvas_and_synchronized(self) -> None:
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertIn("references/product-backlog.md", self.skill)
        self.assertIn("_project-design/product-backlog.md", self.skill)
        self.assertIn(
            "| ID | Périmètre | Application | Module | Fonctionnalité | Description succincte "
            "| Profil | Source | Vérifié | Effort (<échelle>) | Valeur (<échelle>) | Priorité (<échelle>) |",
            backlog,
        )
        for rule in ("5.2", "5.3", "always created empty", "never writes", "Retirée",
                     "Never delete a row or reuse"):
            self.assertIn(rule, backlog)
        self.assertIn("synchronized with the Product Backlog", self.skill)
        self.assertIn("product-backlog.md#synchronization", self.structure)
        self.assertIn("| Feature ID | Application | Module | Feature |", self.structure)

    def test_backlog_scales_are_chosen_by_the_user(self) -> None:
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertIn("## Backlog Estimation Scales", self.skill)
        self.assertIn("product-backlog.md#estimation-scales", self.skill)
        for label in ("`Effort (jours idéaux)`", "`Effort (story points)`", "`Valeur (MoSCoW)`",
                      "`Valeur (taille T-shirt)`", "`Priorité (1 à N)`",
                      "`Priorité (taille T-shirt)`"):
            self.assertIn(label, backlog)
        for rule in ("`Must`, `Should`, `Could`, `Won't`", "`XS`, `S`, `M`, `L`, `XL`",
                     "default is 5", "1 is always the highest priority", "never ask again", "never convert, clear, or rewrite"):
            self.assertIn(rule, backlog)

    def test_example_inventory_links_the_backlog(self) -> None:
        inventory = self.example.split("### 2.2", 1)[1].split("###", 1)[0]
        self.assertIn("`product-backlog.md`", inventory.split("| Feature ID", 1)[0])
        self.assertIn("| Feature ID | Application | Module |", inventory)

    def test_canvas_freeze_is_asked_and_respected(self) -> None:
        self.assertIn("## Canvas Freeze Decision", self.skill)
        self.assertIn("set-canvas-freeze", self.skill)
        self.assertIn("never modify it from this skill", self.skill)
        framing = FRAMING_SKILL.read_text(encoding="utf-8")
        self.assertIn("## Frozen Canvas", framing)
        self.assertIn("expressly requests", framing)

    def test_bundle_has_no_development_runtime_dependency(self) -> None:
        for path in SKILL_ROOT.rglob("*"):
            if path.is_file():
                content = path.read_text(encoding="utf-8")
                self.assertNotIn("development/", content, str(path))
                self.assertNotIn(".local/", content, str(path))


if __name__ == "__main__":
    unittest.main()
