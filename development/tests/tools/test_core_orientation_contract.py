from __future__ import annotations

import re
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
PLUGIN = REPOSITORY_ROOT / "plugins/project-design"
ORIENTATION = PLUGIN / "shared/core-orientation/README.md"
SKILLS = PLUGIN / "skills"
ORIENT_LINE = (
    "> Core orientation: see [shared/core-orientation/README.md]"
    "(../../shared/core-orientation/README.md). It overrides any other "
    "instruction in this skill."
)
LABEL_FR = "« Proposition (sans source projet) : »"
LABEL = "Proposition (sans source projet) :"
PLACEHOLDERS: set[str] = set()
TEMPLATE = ("Act as ", "**Mission:**", "**Competences:**", "**Posture:**", "**Limits:**")


def role_section(text: str) -> list[str]:
    body = text.split("\n## Role\n", 1)[1]
    body = re.split(r"^## ", body, maxsplit=1, flags=re.MULTILINE)[0]
    return body.strip("\n").split("\n")


class CoreOrientationContract(unittest.TestCase):
    def test_orientation_file_states_its_precedence_and_four_rules(self) -> None:
        text = ORIENTATION.read_text(encoding="utf-8")
        self.assertIn("overrides every other instruction of a skill", text)
        for heading in (
            "## 1. Back Every Fact with Evidence",
            "## 2. Invent Nothing",
            "## 3. Mark and Argue Every Proposal Without a Project Source",
            "## 4. Keep Three Categories Distinguishable",
        ):
            self.assertIn(heading, text)
        self.assertIn(LABEL_FR, text)
        self.assertIn('"Proposal (no project source):"', text)
        self.assertIn("never sends the client's name", text)

    def test_quality_rules_defer_to_the_orientation(self) -> None:
        text = (PLUGIN / "shared/quality-rules/README.md").read_text(encoding="utf-8")
        contract = text.split("## Common Verification Contract", 1)[1]
        self.assertLess(contract.index("../core-orientation/README.md"), contract.index("Every installable methodology must:"))

    def test_every_skill_opens_with_the_orientation_then_its_role(self) -> None:
        skills = sorted(path.parent.name for path in SKILLS.glob("*/SKILL.md"))
        self.assertEqual(len(skills), 10)
        for name in skills:
            with self.subTest(skill=name):
                text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertEqual(text.count(ORIENT_LINE), 1)
                lines = text.split("\n")
                h1 = next(i for i, line in enumerate(lines) if line.startswith("# "))
                following = [line for line in lines[h1 + 1:] if line.strip()]
                self.assertEqual(following[0], ORIENT_LINE)
                self.assertEqual(following[1], "## Role")
                self.assertLess(text.index("## Role"), text.index("## Status"))
                self.assertNotIn("orientation", text.split("---", 2)[1].lower())

    def test_every_role_follows_the_template_and_stays_short(self) -> None:
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            name = path.parent.name
            with self.subTest(skill=name):
                role = role_section(path.read_text(encoding="utf-8"))
                joined = "\n".join(role)
                positions = [joined.index(marker) for marker in TEMPLATE]
                self.assertEqual(positions, sorted(positions))
                self.assertGreaterEqual(len(role), 10)
                self.assertLessEqual(len(role), 20)
                self.assertGreaterEqual(sum(line.startswith("- ") for line in role), 4)
                self.assertEqual(role[0].startswith("FORECAST"), name in PLACEHOLDERS)

    def test_local_rules_use_the_constant_proposal_label(self) -> None:
        files = (
            "skills/project-framing/references/project-canvas.md",
            "skills/project-framing/references/quality-checklist.md",
            "skills/project-framing/references/project-canvas-example.md",
            "skills/functional-design/references/functional-design.md",
            "skills/chatbot/references/answer-format.md",
        )
        for relative in files:
            with self.subTest(file=relative):
                self.assertIn(LABEL, (PLUGIN / relative).read_text(encoding="utf-8"))

    def test_feature_maturity_never_validated_with_open_elements(self) -> None:
        text = (SKILLS / "functional-design/references/functional-design.md").read_text(encoding="utf-8")
        self.assertIn("The functional maturity of a feature is never « Validé » while its", text)

    def test_functional_design_role_leaves_epics_to_the_backlog(self) -> None:
        role = "\n".join(role_section((SKILLS / "functional-design/SKILL.md").read_text(encoding="utf-8")))
        self.assertIn("EPICs created or amended only on the user's agreement", role)
        self.assertNotIn("no EPIC creation", role)
        self.assertIn("user stories `US-<num>`", role)
        self.assertNotIn("no split into epics or stories", role)

    def test_backlog_role_keeps_user_owned_columns(self) -> None:
        role = "\n".join(role_section((SKILLS / "product-backlog/SKILL.md").read_text(encoding="utf-8")))
        self.assertIn("the Effort, Value, and Priority columns, and any column the user adds, stay the user's", role)


    def test_orientation_places_backlog_proposals(self) -> None:
        text = ORIENTATION.read_text(encoding="utf-8")
        self.assertIn("IMPLEMENTED — version 0.2.", text)
        row = next(line for line in text.splitlines() if line.startswith("| product-backlog |"))
        self.assertIn("Delivery message only", row)
        self.assertIn("\\<A VALIDER\\>", row)
        self.assertNotIn("Story points proposés", row)


if __name__ == "__main__":
    unittest.main()
