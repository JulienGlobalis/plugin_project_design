from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
PLUGIN = REPOSITORY_ROOT / "plugins/project-design"
SKILL_ROOT = PLUGIN / "skills/product-backlog"
REFERENCES = SKILL_ROOT / "references"
sys.path.insert(0, str(PLUGIN / "skills/project-design/scripts"))

from backlog_check import check_markdown  # noqa: E402

DEFAULT_COLUMNS = (
    "| ID | Application | Module | EPIC | Profils | User Story | Objectif | Informations complémentaires "
    "| Écart | FNC | Source | Valeur | Effort | Priorité |"
)
ESTIMATE_HEADER = (
    "| Module | EPIC | Nb d'éléments | Effort (<échelle>) | Story points proposés | Justification "
    "| Hypothèses / commentaire |"
)
IMPLEMENTATION_TYPES = (
    "navigation", "liste/filtre", "écran de consultation", "écran de saisie", "action sur une sélection",
    "changement de statut", "suppression", "import", "export", "génération de document", "envoi de courriel",
    "notification dans l'application", "traitement automatique planifié ou déclenché", "tableau de bord",
    "recherche", "reprise de données",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def flat(text: str) -> str:
    return " ".join(text.split())


def fenced_blocks(text: str) -> list[str]:
    return re.findall(r"```markdown\n(.*?)```", text, flags=re.DOTALL)


class ProductBacklogContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = read(SKILL_ROOT / "SKILL.md")
        cls.structure = read(REFERENCES / "backlog-structure.md")
        cls.method = read(REFERENCES / "backlog-method.md")
        cls.checklist = read(REFERENCES / "quality-checklist.md")
        cls.example = read(REFERENCES / "product-backlog-example.md")
        cls.everything = flat("\n".join((cls.skill, cls.structure, cls.method, cls.checklist)))

    def test_skill_is_implemented_and_describes_itself(self) -> None:
        self.assertTrue(self.skill.startswith("---\nname: product-backlog\n"))
        frontmatter = self.skill.split("---", 2)[1]
        self.assertNotIn("placeholder", frontmatter.lower())
        self.assertIn("IMPLEMENTED METHODOLOGY VERSION 0.1", self.skill)
        for heading in ("## Role", "## Status", "## Creation Questions", "## Takeover of the Seeded File",
                        "## Synchronization With functional-design", "## Estimation", "## Project Memory",
                        "## Boundaries", "## References"):
            self.assertIn(heading, self.skill)
        for link in ("references/backlog-structure.md", "references/backlog-method.md",
                     "references/quality-checklist.md", "references/product-backlog-example.md",
                     "../../shared/document-header/README.md"):
            self.assertIn(link, self.skill)

    def test_seven_creation_questions_in_order(self) -> None:
        labels = ("1. **Orientation", "2. **Columns", "3. **Scope", "4. **Scales", "5. **Restitution views",
                  "6. **Title and subtitle", "7. **Initial expression of needs and gap marking")
        positions = [self.skill.index(label) for label in labels]
        self.assertEqual(positions, sorted(positions))
        flat_skill = flat(self.skill)
        for rule in ("Ask the seven questions in one block", "with an argued recommendation",
                     "reuse the scales of the seeded file without asking again", "never the Project Canvas",
                     "Record every answer in the **Paramètres** table"):
            self.assertIn(rule, flat_skill)

    def test_structure_fixes_the_default_columns_and_tables(self) -> None:
        self.assertIn(DEFAULT_COLUMNS, self.structure)
        self.assertIn(ESTIMATE_HEADER, self.structure)
        for label in ("## MVP", "## Hors MVP", "## Estimation par EPIC", "## Valeurs à reporter",
                      "**Paramètres**", "Fonctionnalités non reprises", "Repère de synchronisation",
                      "Géré par `product-backlog` depuis le", "| FNC/US | Vérifié | Effort | Valeur | Priorité |"):
            self.assertIn(label, self.structure)
        flat_structure = flat(self.structure)
        for rule in ("`EPIC-nnn` and `US-nnn` are assigned by `product-backlog`",
                     "each bullet carrying its `US-nnn`", "hidden, never deleted",
                     "never added to the per-row effort"):
            self.assertIn(rule, flat_structure)

    def test_method_lists_the_closed_implementation_types_in_order(self) -> None:
        positions = [self.method.index(f"`{name}`") for name in IMPLEMENTATION_TYPES]
        self.assertEqual(positions, sorted(positions))
        flat_method = flat(self.method)
        for rule in ("list and filters, detail, create, modify (including status changes), delete or archive, then other actions",
                     "1, 2, 3, 5, 8, 13, 20", "Application > Module > EPIC > FNC > US",
                     "Règles :", "never a backlog row", "Proposition (sans source projet) :"):
            self.assertIn(rule, flat_method)

    def test_guardrails(self) -> None:
        for rule in ("never creates, alters, or clears a value in Vérifié, Effort, Valeur, or Priorité",
                     "Never merge cells", "Never reorder rows by priority",
                     "never modifies the Project Canvas and never cites it",
                     "only after the user validates the old → new table", "Valeurs à reporter",
                     "Import of Spreadsheet Values", "only on the user's request",
                     "backlog_check.py markdown"):
            self.assertIn(rule, self.everything)

    def test_example_passes_the_checker(self) -> None:
        inventory, us_backlog, epic_backlog = fenced_blocks(self.example)[:3]
        self.assertIn("### 2.1", inventory)
        self.assertEqual(check_markdown(us_backlog, inventory), [])
        self.assertEqual(check_markdown(epic_backlog, inventory), [])
        self.assertIn("| Orientation | US |", us_backlog)
        self.assertIn("| Orientation | EPIC |", epic_backlog)


if __name__ == "__main__":
    unittest.main()
