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
REFERENCES_HEADER = "| Document | Description du document | Date |"
BACKLOG = SKILLS / "functional-design/references/product-backlog.md"
EXAMPLES = (CONTRACT, CANVAS_EXAMPLE, FD_EXAMPLE, BACKLOG)
VERSIONS_HEADER = "| Version | Date de livraison | Commentaire |"

SKILLS_WITH_CONTRACT = (
    "project-framing",
    "functional-design",
    "product-backlog",
    "document-project-canvas",
    "document-functional-design",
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
            "`Document | Document description | Date` (FR: `Document |\nDescription du document | Date`)",
            "`Version | Delivery date | Comment` (FR: `Version | Date de",
            "« Aucune version transmise »",
            "`M.m`",
            "`DD/MM/YYYY` (FR: `JJ/MM/AAAA`)",
            "Never the date of the last modification",
            "« Conception fonctionnelle », « Product Backlog »",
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
            "`.project-design/project-design-state.json`",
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

    def test_canvas_example_cites_documents_by_their_full_name(self) -> None:
        body = read(CANVAS_EXAMPLE).split("\n---\n", 1)[1]
        table = body.split("**Documents de référence**", 1)[1].split("**Versions", 1)[0]
        documents = set(re.findall(r"^\| ([^|]+?) \| ", table, re.MULTILINE)) - {"Document"}
        cited = set(re.findall(r"• ([A-Z][^•<|]*?) \((?:§|onglet)", body))
        self.assertTrue(cited)
        self.assertTrue(cited <= documents, cited - documents)
        for abbreviation in ("CDC", "Tableur ("):
            self.assertNotIn(abbreviation, body)

    def test_reference_tables_carry_no_abbreviation_or_location(self) -> None:
        for path in EXAMPLES:
            with self.subTest(file=path.name):
                text = read(path)
                self.assertNotIn("| Abréviation |", text)
                self.assertNotIn("| Emplacement |", text)
                for table in re.findall(r"\*\*Documents de référence\*\*\n\n((?:\|.*\n)+)", text):
                    self.assertTrue(table.startswith(REFERENCES_HEADER), table)
                    for path_part in ("sources/", "project-design/", "documents/"):
                        self.assertNotIn(path_part, table)
                    for row in table.splitlines()[2:]:
                        self.assertEqual(row.count("|"), 4, row)
                        self.assertTrue(row.split("|")[2].strip(), row)

    def test_contract_manages_no_abbreviation_and_converts_old_tables(self) -> None:
        self.assertIn("The plugin manages no abbreviation.", self.contract)
        self.assertIn("`.project-design/sources/index.json`", self.contract)
        self.assertIn("former\n  `Abréviation` and `Emplacement` columns is converted at its next update", self.contract)
        self.assertIn("A frozen Project\n  Canvas is converted only at the user's express request", self.contract)
        self.assertIn("never creates a version\n  unless the user decides so", self.contract)

    def test_version_difference_tables_compare_two_named_versions(self) -> None:
        section = self.contract.split("## Version Difference Tables", 1)[1].split("\n## ", 1)[0]
        for rule in (
            "`Item | V<N-1> | V<N>` (FR: `Élément | V<N-1> | V<N>`)",
            "Never `Before /\n  After` or `Old / New` (FR: « Avant / Après », « Ancien / Nouveau »)",
            "never a comparison of more than two versions",
            "never from memory or from a change history",
            "`(supprimé)`",
            "In Markdown, the\n  marked words are in bold, `**…**`, without any HTML markup",
            "`(absent)`",
            "The header itself\n  (version, version date, version history) is not an item.",
            "Google Docs, they are in red (`#C00000`)",
            "keeps its own columns",
        ):
            self.assertIn(rule, section)
        example = self.contract.split("| Élément | V1.0 | V1.1 | Commentaire |", 1)[1].split("```", 1)[0]
        partial = 0
        for row in example.strip().splitlines()[1:]:
            cells = [cell.strip() for cell in row.split("|")[1:-1]]
            self.assertEqual(len(cells), 4, row)
            self.assertNotIn("**", cells[1], row)
            self.assertIn("**", cells[2], row)
            partial += not (cells[2].startswith("**") and cells[2].endswith("**"))
        self.assertGreaterEqual(partial, 1)
        self.assertNotIn("<span", self.contract)

    def test_spreadsheet_restitution_and_client_version(self) -> None:
        section = self.contract.split("## Documentary Restitution", 1)[1].split("\n## ", 1)[0]
        for rule in (
            "**first tab** `Header` (FR: « Cartouche »)",
            "header row in row\n  1, frozen and filterable",
            "**no merged cell** in any tab, the header tab included",
            "`<Title> – <Subtitle> – v<M.m>`",
            "never repeated above the header\n  row of a view tab",
            "never an internal working file, a Markdown copy, or an\ninternal analysis",
            "the delivery message reports it",
        ):
            self.assertIn(rule, section)
        differences = self.contract.split("## Version Difference Tables", 1)[1].split("\n## ", 1)[0]
        self.assertIn("as rich text inside the cell, never as\n  the colour of the whole cell", differences)
        self.assertIn("« Différences\n  V<N-1> – V<N> »", differences)

    def test_backlog_skills_apply_the_header(self) -> None:
        backlog = read(BACKLOG)
        self.assertIn("propose a\n[version difference table]", backlog)
        self.assertIn("never in the backlog itself", backlog)
        owner = " ".join(read(SKILLS / "product-backlog/SKILL.md").split())
        renderer = " ".join(read(SKILLS / "document-product-backlog/SKILL.md").split())
        for text in (owner, renderer):
            self.assertNotIn("FORECAST", text)
        self.assertIn("without a new version for that reason alone", owner)
        for rule in ("« Cartouche » tab", "no merged cell", "only the reference documents the client knows",
                     "« Différences V<N-1> – V<N> »", "return to `product-backlog`"):
            self.assertIn(rule, renderer)

    def test_no_before_after_column_anywhere_in_the_plugin(self) -> None:
        pattern = re.compile(r"\|\s*(Avant|Before|Ancien|Old)\s*\|\s*(Après|After|Nouveau|New)\s*\|", re.IGNORECASE)
        for path in PLUGIN_ROOT.rglob("*.md"):
            with self.subTest(file=str(path.relative_to(PLUGIN_ROOT))):
                self.assertIsNone(pattern.search(read(path)))

    def test_document_skill_renders_difference_marking_per_format(self) -> None:
        guidance = read(SKILLS / "document-project-canvas/references/format-guidance.md")
        self.assertIn("keep the marked words in bold (`**…**`),\n  without HTML", guidance)
        self.assertIn("red text (`C00000`)", guidance)
        self.assertIn("red text (`#C00000`)", guidance)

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


def flat(text: str) -> str:
    return " ".join(text.split())


class VersionDifferenceTableRuleTests(unittest.TestCase):
    """A difference table is built and proposed by the business skill, kept out
    of the artefact, and written as given by the document skill it is handed
    to, or rendered when the user supplies it."""

    BUSINESS = {
        "project-framing": (SKILLS / "project-framing/SKILL.md", "never in the Project Canvas itself"),
        "functional-design": (SKILLS / "functional-design/references/functional-design.md",
                              "never in the Functional Design itself"),
        "functional-design backlog": (BACKLOG, "never in the backlog itself"),
        "product-backlog": (SKILLS / "product-backlog/SKILL.md", "never in the backlog itself"),
    }
    DOCUMENT_SKILLS = ("document-project-canvas", "document-functional-design", "document-product-backlog")

    def test_contract_states_the_common_trigger_and_the_renderer_rule(self) -> None:
        contract = flat(read(CONTRACT))
        self.assertIn("IMPLEMENTED - common document header contract version 0.6.", contract)
        for rule in (
            "**Proposal:** at each new version of an artefact, when a version of it was already delivered, the owning "
            "business skill builds a version difference table and proposes it.",
            "the business skill hands the table over to the matching `document-<discipline>` skill, which writes it "
            "as given",
            "**Rendering:** a `document-<discipline>` skill never builds or changes a version difference table",
            "the one handed over by the business skill, or one supplied by the user",
            "**Existing artefact:** an artefact that already holds a version difference table is not rewritten silently",
        ):
            self.assertIn(rule, contract)
        # The business skill never writes the separate file itself.
        self.assertNotIn("proposes a version difference table and writes it", contract)

    def test_business_skills_propose_the_table_at_each_new_version(self) -> None:
        for name, (path, outside) in self.BUSINESS.items():
            with self.subTest(skill=name):
                text = flat(read(path))
                self.assertRegex(text, r"propose a \[version difference table\]")
                self.assertIn("written only when the user accepts", text)
                self.assertIn(outside, text)
        self.assertNotIn("is written only at the user's request",
                         flat(read(SKILLS / "functional-design/references/functional-design.md")))

    def test_no_difference_section_in_business_artefact_templates(self) -> None:
        for path in (SKILLS / "product-backlog/references/backlog-structure.md", CANVAS_EXAMPLE, FD_EXAMPLE,
                     SKILLS / "project-framing/references/project-canvas.md"):
            with self.subTest(file=path.name):
                self.assertNotRegex(read(path), r"(?m)^#+ (Différences|Differences) V")

    def test_existing_difference_table_is_flagged_not_rewritten(self) -> None:
        for path in (SKILLS / "project-framing/SKILL.md", SKILLS / "functional-design/SKILL.md",
                     SKILLS / "product-backlog/SKILL.md"):
            with self.subTest(file=str(path.relative_to(SKILLS))):
                self.assertIn("propose moving it to a separate file", flat(read(path)))

    def test_document_skills_render_only_a_supplied_table_after_the_content(self) -> None:
        for skill in self.DOCUMENT_SKILLS:
            with self.subTest(skill=skill):
                text = flat(read(SKILLS / skill / "SKILL.md"))
                self.assertIn("never build a version difference table", text.lower())
                self.assertIn("supplied by the user", text)
                self.assertIn("after the business content", text)
                self.assertIn("« Différences V<N-1> – V<N> »", text)
                checklist = flat(read(SKILLS / skill / "references/quality-checklist.md"))
                self.assertIn("supplied by the user", checklist)
        stale = {
            SKILLS / "document-product-backlog/SKILL.md": "when the artefact or the user supplies",
            SKILLS / "document-product-backlog/references/document-structure.md": "only when the artefact holds",
            SKILLS / "document-functional-design/references/document-structure.md": "when the artefact holds one",
        }
        for path, phrase in stale.items():
            with self.subTest(stale=path.name):
                self.assertNotIn(phrase, flat(read(path)))


if __name__ == "__main__":
    unittest.main()
