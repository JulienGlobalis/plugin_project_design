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

EPIC_COLUMNS = (
    "| ID | Application | Module | EPIC | Description | User Stories | Source | Valeur | Effort "
    "| Priorité | Périmètre |"
)
STORY_COLUMNS = (
    "| ID | EPIC | User Story | Critère d'acceptation | Informations complémentaires | Source | Valeur "
    "| Effort | Priorité | Périmètre |"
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
        self.assertIn("IMPLEMENTED METHODOLOGY VERSION 0.5", self.skill)
        for heading in ("## Role", "## Status", "## Creation Questions", "## Takeover of the Seeded File",
                        "## Synchronization With functional-design", "## Estimation", "## Project Memory",
                        "## Boundaries", "## References"):
            self.assertIn(heading, self.skill)
        for link in ("references/backlog-structure.md", "references/backlog-method.md",
                     "references/quality-checklist.md", "references/product-backlog-example.md",
                     "../../shared/document-header/README.md"):
            self.assertIn(link, self.skill)

    def test_five_creation_questions_in_order(self) -> None:
        labels = ("1. **Columns", "2. **Scope", "3. **Scales", "4. **Restitution views",
                  "5. **Title and subtitle")
        positions = [self.skill.index(label) for label in labels]
        self.assertEqual(positions, sorted(positions))
        for removed in ("**Orientation", "**Initial expression of needs"):
            self.assertNotIn(removed, self.skill)
        flat_skill = flat(self.skill)
        for rule in ("Ask the five questions in one block", "with an argued recommendation",
                     "reuse the scales of the seeded file without asking again",
                     "Record every answer in the **Paramètres** table"):
            self.assertIn(rule, flat_skill)

    def test_structure_fixes_the_default_columns_and_tables(self) -> None:
        for label in ("## EPIC", "## User Stories", "## Valeurs à reporter",
                      "**Paramètres**", "Fonctionnalités non reprises", "Repère de synchronisation",
                      "Géré par `product-backlog` depuis le", "| ID | Effort | Valeur | Priorité |"):
            self.assertIn(label, self.structure)
        flat_structure = flat(self.structure)
        for rule in ("`EPIC-nnn` is assigned by `product-backlog`",
                     "`US-nnn` is the identifier of the Functional Design, taken unchanged",
                     "each bullet carrying its `US-nnn`", "hidden, never deleted",
                     "MVP rows first, then Hors MVP"):
            self.assertIn(rule, flat_structure)

    def test_two_tables_with_scope_column(self) -> None:
        self.assertIn(EPIC_COLUMNS, self.structure)
        self.assertIn(STORY_COLUMNS, self.structure)

    def test_story_sentence_and_marker(self) -> None:
        self.assertIn("En tant que <profils>, je peux <action> dans l'objectif de <objectif>",
                      self.structure)
        self.assertIn("En tant qu'utilisateur (tous profils)", self.structure)
        self.assertNotIn("profils ou tous", self.everything)
        self.assertNotIn("En tant que tous", self.everything)
        self.assertNotIn("Vérifié", self.everything.replace("Verified column the user added", ""))
        self.assertIn("***\\<A VALIDER\\>***", self.structure)

    def test_removed_elements(self) -> None:
        for removed in ("Orientation", "Écart", "| FNC |", "Story points proposés", "Estimation par EPIC",
                        "Expression de besoin initiale"):
            self.assertNotIn(removed, self.structure)
        self.assertNotIn("1, 2, 3, 5, 8, 13, 20", self.method)

    def test_user_stories_belong_to_functional_design(self) -> None:
        self.assertIn("never creates, splits, or merges a user story", flat(self.skill))

    def test_method_lists_the_closed_implementation_types_in_order(self) -> None:
        positions = [self.method.index(f"`{name}`") for name in IMPLEMENTATION_TYPES]
        self.assertEqual(positions, sorted(positions))
        flat_method = flat(self.method)
        for rule in ("list and filters, detail, create, modify (including status changes), delete or archive, then other actions",
                     "Application > Module > EPIC > US",
                     "Règles :", "never a backlog row", "Proposition (sans source projet) :"):
            self.assertIn(rule, flat_method)

    def test_guardrails(self) -> None:
        for rule in ("never creates, alters, or clears a value in Effort, Valeur, Priorité, or a column the user added",
                     "Never merge cells", "Never reorder rows by priority",
                     "never modifies the Project Canvas and never cites it",
                     "only after the user validates the old → new table", "Valeurs à reporter",
                     "Import of Values Typed in a Document", "only on the user's request",
                     "backlog_check.py markdown"):
            self.assertIn(rule, self.everything)

    def test_example_passes_the_checker(self) -> None:
        inventory, example_backlog = fenced_blocks(self.example)[:2]
        self.assertIn("### 2.1", inventory)
        self.assertEqual(check_markdown(example_backlog, inventory), [])
        self.assertEqual(check_markdown(example_backlog), [])
        self.assertIn("## EPIC", example_backlog)
        self.assertIn("## User Stories", example_backlog)
        self.assertIn("***\\<A VALIDER\\>***", example_backlog)

    def test_product_backlog_imports_values_typed_in_the_document(self) -> None:
        skill = flat(read(SKILL_ROOT / "SKILL.md"))
        for phrase in (
            "hand over to `document-product-backlog` in Markdown, without asking",
            "document_state.py check --deliverable product-backlog",
            "values_pending",
            "--accepted",
            "METHODOLOGY VERSION 0.5",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_import_settles_declined_cleared_and_added_column_values(self) -> None:
        skill = flat(self.skill)
        for phrase in (
            # declined values and values on rows the working file no longer has
            "list once, in one block, the values the user declined and the values typed on rows "
            "the working file no longer has",
            "ask whether `document-product-backlog` may put back the working file's value "
            "(for a missing row: the row leaves the document)",
            "regenerates and records the document although `values_pending` still lists those cells",
            "the document stays as it is and is not regenerated until those values are imported "
            "or overwritten with the user's agreement",
            # cleared cells
            "an item whose `document` is empty is a cell the user cleared in the document",
            "for an accepted cleared cell, write the empty value",
            # columns covered by the import
            "and every column this skill owns: the Verified column the user added",
            "every member of the family (Markdown, Excel, Google Sheets)",
            # verification after any import
            "accepted from a spreadsheet or document import",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)
        self.assertNotIn("a value typed in any other column they added is a hand edit", skill)
        self.assertNotIn("(and any column they added) in the document", skill)
        self.assertNotIn("accepted from a spreadsheet import", skill)
        checklist = flat(self.checklist)
        for phrase in ("declined values", "rows the working file no longer has", "cleared"):
            with self.subTest(checklist=phrase):
                self.assertIn(phrase, checklist)


class BacklogCarriedBackEditTests(unittest.TestCase):
    def test_skill_receives_a_carried_back_document_edit(self) -> None:
        text = " ".join(Path(REPOSITORY_ROOT / "plugins/project-design/skills/product-backlog/SKILL.md").read_text(encoding="utf-8").split())
        for phrase in ("Carried-back document edit", "accepted change", "identifiers kept",
                       "modification de l'utilisateur dans le document, validée le JJ/MM/AAAA", "typed values"):
            self.assertIn(phrase, text)

    def test_difference_outside_the_identified_rows(self) -> None:
        text = " ".join((SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8").split())
        for phrase in ("A difference outside the ID-keyed rows", "the header, « Paramètres », or prose",
                       "traced like the other carried-back differences",
                       "a request for a new user story or EPIC", "never gets an ID by itself"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
