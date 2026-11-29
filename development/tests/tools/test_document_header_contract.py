from __future__ import annotations

import re
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
PLUGIN_ROOT = REPOSITORY_ROOT / "plugins/project-design"
SKILLS = PLUGIN_ROOT / "skills"
CONTRACT = PLUGIN_ROOT / "shared/document-header/README.md"
QUALITY_RULES = PLUGIN_ROOT / "shared/quality-rules/README.md"
DOCUMENT_MODEL = PLUGIN_ROOT / "shared/document-model/README.md"
WORKFLOW = SKILLS / "project-design/scripts/workflow.py"
CANVAS_EXAMPLE = SKILLS / "project-framing/references/project-canvas-example.md"
FD_EXAMPLE = SKILLS / "functional-design/references/functional-design-example.md"

HEADER_ROWS = ["Titre", "Sous-titre", "Version", "Date de la version"]
REFERENCES_HEADER = "| Abréviation | Document | Date | Emplacement |"
VERSIONS_HEADER = "| Version | Date de livraison | Commentaire |"

SKILLS_WITH_CONTRACT = (
    "project-framing",
    "functional-design",
    "technical-design",
    "product-backlog",
    "document-project-canvas",
    "document-functional-design",
    "document-technical-design",
    "document-product-backlog",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class DocumentHeaderContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = read(CONTRACT)

    def test_contract_defines_the_three_tables_and_their_labels(self) -> None:
        for label in (
            "`Property | Value` table (FR: `Propriété | Valeur`)",
            "Titre", "Sous-titre", "Date de la version",
            "`Abbreviation | Document | Date | Location` (FR: `Abréviation |",
            "`Version | Delivery date | Comment` (FR: `Version | Date de",
            "« Aucune version transmise »",
            "`M.m`",
            "`DD/MM/YYYY` (FR: `JJ/MM/AAAA`)",
            "Never the date of the last modification",
            "« Conception fonctionnelle », « Conception technique », « Product Backlog »",
        ):
            self.assertIn(label, self.contract)

    def test_versioning_rules_leave_every_version_decision_to_the_user(self) -> None:
        for rule in (
            "Never create a version number for each modification.",
            "Never change the version or its date on your own.",
            "« Faut-il créer une nouvelle version ? »",
            "« Majeure\n  (M+1.0) ou mineure (M.m+1) ? »",
            "major for a scope change or a new edition submitted to the client",
            "minor for corrections or additions",
            "Never invent a version, a date, or a comment.",
            "receives it at its next update",
            "Frozen Project Canvas",
            "`_project-design/project-design-state.json`",
        ):
            self.assertIn(rule, self.contract)

    def test_contract_replaces_prose_and_abbreviated_source_lists_only(self) -> None:
        self.assertIn("replaces every source list written in prose", self.contract)
        self.assertIn("« Sources abrégées »", self.contract)
        self.assertIn("It never replaces the precise references in the\nbody", self.contract)

    def test_documentary_restitution_uses_cover_and_sources_page(self) -> None:
        self.assertIn("**cover page:** title, subtitle, version, and version date", self.contract)
        self.assertIn("« Sources et\n  versions »", self.contract)

    def test_shared_contracts_point_to_the_single_definition(self) -> None:
        self.assertIn("../document-header/README.md", read(QUALITY_RULES))
        self.assertIn("../document-header/README.md", read(DOCUMENT_MODEL))

    def test_every_concerned_skill_refers_to_the_contract(self) -> None:
        for name in SKILLS_WITH_CONTRACT:
            with self.subTest(skill=name):
                self.assertIn(
                    "../../shared/document-header/README.md", read(SKILLS / name / "SKILL.md")
                )

    def test_skills_do_not_copy_the_versioning_rules(self) -> None:
        for name in SKILLS_WITH_CONTRACT:
            with self.subTest(skill=name):
                self.assertNotIn("Never create a version number", read(SKILLS / name / "SKILL.md"))

    def test_workflow_state_never_stores_a_document_version(self) -> None:
        workflow = read(WORKFLOW)
        for key in ('"version"', '"version_date"', '"document_version"', '"subtitle"'):
            self.assertNotIn(key, workflow)

    def assert_header_block(self, text: str, title: str) -> str:
        body = text.split(f"\n# {title} — ", 1)[1]
        lines = body.splitlines()
        self.assertEqual(lines[2], "| Propriété | Valeur |")
        rows = [line.split("|")[1].strip() for line in lines[4:8]]
        self.assertEqual(rows, HEADER_ROWS)
        refs = body.index("**Documents de référence**")
        versions = body.index("**Versions successives**")
        self.assertLess(refs, versions)
        self.assertIn(REFERENCES_HEADER, body[refs:versions])
        self.assertIn(VERSIONS_HEADER, body[versions:])
        return body

    def test_canvas_example_header_precedes_the_preamble(self) -> None:
        body = self.assert_header_block(read(CANVAS_EXAMPLE), "Project Canvas")
        self.assertLess(body.index("**Versions successives**"), body.index("carte d'identité"))
        self.assertIn("| Version | Aucune version transmise |", body)
        preamble = body.split("carte d'identité", 1)[1].split("Le document comprend", 1)[0]
        self.assertNotIn("cahier des charges", preamble.lower())

    def test_canvas_example_abbreviations_are_reference_documents(self) -> None:
        body = read(CANVAS_EXAMPLE).split("\n---\n", 1)[1]
        table = body.split("**Documents de référence**", 1)[1].split("**Versions", 1)[0]
        abbreviations = set(re.findall(r"^\| ([^|]+?) \| ", table, re.MULTILINE)) - {"Abréviation"}
        cited = set(re.findall(r"• ([A-Z][\w ]*?) \(", body)) - {"Échange avec le centre du 3 mars 2026"}
        cited = {name for name in cited if not name.startswith("Proposition")}
        self.assertTrue(cited)
        self.assertTrue(cited <= abbreviations, cited - abbreviations)

    def test_functional_design_example_header_precedes_the_controls(self) -> None:
        body = self.assert_header_block(read(FD_EXAMPLE), "Conception fonctionnelle")
        self.assertLess(body.index("**Versions successives**"), body.index("## Contrôles de l'artefact"))
        self.assertIn("Project Canvas — Démo (version 1.0)", body)
        controls = body.split("## Contrôles de l'artefact", 1)[1].split("### Historique", 1)[0]
        self.assertNotIn("Version :", controls)

    def test_backlog_structure_opens_with_the_header(self) -> None:
        backlog = read(SKILLS / "functional-design/references/product-backlog.md")
        structure = backlog.split("```markdown", 1)[1].split("```", 1)[0]
        self.assertLess(structure.index("| Propriété | Valeur |"), structure.index("<preamble>"))
        self.assertIn(VERSIONS_HEADER, structure)

    def test_document_skill_reproduces_without_creating_versions(self) -> None:
        structure = read(SKILLS / "document-project-canvas/references/document-structure.md")
        self.assertIn("« Sources et versions »", structure)
        self.assertIn("Never ask for, create, or change a\nversion", structure)
        self.assertIn("return to\n`project-framing` instead of inventing one", structure)


if __name__ == "__main__":
    unittest.main()
