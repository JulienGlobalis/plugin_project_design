"""Contract of the 2.2.0 user documentation: welcome, automatic memory, next step."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
BUNDLE = REPOSITORY_ROOT / "plugins/project-design"
sys.path.insert(0, str(BUNDLE / "skills/project-design/scripts"))

from plugin_version import PLUGIN_VERSION  # noqa: E402


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def readme_parts() -> dict:
    text = " ".join((REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8").split())
    english = text.index("## English")
    french = text.index("## Français")
    return {"README (English)": text[english:french], "README (français)": text[french:]}


FRENCH = {
    "welcome question": "Initier le projet ?",
    "journal": "Noté dans le journal",
    "next step": "Prochaine étape conseillée",
    "status question": "où en est-on ?",
    "native memory": "continue de fonctionner comme d'habitude",
}
ENGLISH = {
    "welcome question": "Initialize the project?",
    "journal": "Noted in the journal",
    "next step": "Recommended next step",
    "status question": "where do we stand?",
    "native memory": "keeps working as usual",
}
REMOVED = ("sans la recopier", "without copying it", "may point to it")


class OnboardingDocumentationTests(unittest.TestCase):
    def test_guide_and_readme_describe_the_onboarding_features(self) -> None:
        documents = {"USER_GUIDE": (flat(REPOSITORY_ROOT / "development/documentation/USER_GUIDE.md"), FRENCH)}
        parts = readme_parts()
        documents["README (English)"] = (parts["README (English)"], ENGLISH)
        documents["README (français)"] = (parts["README (français)"], FRENCH)
        for name, (text, phrases) in documents.items():
            for label, phrase in phrases.items():
                with self.subTest(document=name, phrase=label):
                    self.assertIn(phrase, text)

    def test_bundle_readme_describes_the_onboarding_features(self) -> None:
        text = flat(BUNDLE / "README.md")
        for label, phrase in ENGLISH.items():
            with self.subTest(phrase=label):
                self.assertIn(phrase, text)

    def test_native_memory_is_not_restricted(self) -> None:
        for relative in ("development/documentation/USER_GUIDE.md", "README.md", "plugins/project-design/README.md"):
            text = flat(REPOSITORY_ROOT / relative)
            for phrase in REMOVED:
                with self.subTest(document=relative, phrase=phrase):
                    self.assertNotIn(phrase, text)

    def test_versions_are_2_2_2_everywhere(self) -> None:
        self.assertEqual(PLUGIN_VERSION, "2.2.2")
        claude = json.loads((BUNDLE / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        codex = json.loads((BUNDLE / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(claude["version"], "2.2.2")
        self.assertRegex(codex["version"], r"^2\.2\.2\+codex\.\d{14}$")
        changelog = (REPOSITORY_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn("## [2.2.2] - 2027-01-02", changelog)
        self.assertIn("## [2.2.1] - 2026-12-24", changelog)
        self.assertLess(changelog.index("## [2.2.2]"), changelog.index("## [2.2.1]"))
        self.assertIn("## [2.2.0] - 2026-12-24", changelog)
        self.assertLess(changelog.index("## [2.2.1]"), changelog.index("## [2.2.0]"))
        self.assertLess(changelog.index("## [2.2.0]"), changelog.index("## [2.1.0]"))
        self.assertIn("[Unreleased]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/compare/v2.2.2...main", changelog)
        self.assertIn("[2.2.2]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v2.2.2", changelog)
        self.assertIn("[2.2.1]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v2.2.1", changelog)
        self.assertIn("[2.2.0]: https://gitlab.com/globalis-ms/marketplace/llm_plugin_project_design/-/tags/v2.2.0", changelog)
        guide = (REPOSITORY_ROOT / "development/documentation/USER_GUIDE.md").read_text(encoding="utf-8")
        self.assertIn("(version 2.2.2)", guide)
        overview = (REPOSITORY_ROOT / "development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md").read_text(encoding="utf-8")
        self.assertIn("version 2.2.2", overview)
        context = (REPOSITORY_ROOT / "development/PROJECT_CONTEXT.md").read_text(encoding="utf-8")
        self.assertIn("## Évolution du 24 décembre 2026 — spec 2.2.0 alignée sur la mémoire locale, 2.2.1", context)
        self.assertIn("## Évolution du 1er janvier 2027 — `meeting` 0.3, mise à jour de la mémoire après l'indexation, 2.2.2", context)

    def test_the_2_2_0_spec_keeps_the_local_memory_working(self) -> None:
        spec = " ".join((REPOSITORY_ROOT / "development/documentation/specs/"
                         "2026-12-24-onboarding-tutorial-memory-design.md").read_text(encoding="utf-8").split())
        self.assertNotIn("pas dans la mémoire locale", spec)
        self.assertIn("la mémoire locale de Claude Code ou de Codex continue de fonctionner comme d'habitude", spec)

    def test_methodology_versions_match_the_documents(self) -> None:
        expected = {"project-design": "0.12", "meeting": "0.3", "project-framing": "0.22",
                    "functional-design": "0.19", "product-backlog": "0.6", "project-memory": "0.4",
                    "chatbot": "0.8"}
        for skill, version in expected.items():
            text = (BUNDLE / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=skill):
                self.assertRegex(text, r"(?i)version %s\b" % re.escape(version))

    def test_overview_and_context_record_2_2_0(self) -> None:
        overview = flat(REPOSITORY_ROOT / "development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md")
        for phrase in ("welcome.md", "project_status.py", "apply --input -", "memory_add", "Étape en cours : aucune"):
            with self.subTest(overview=phrase):
                self.assertIn(phrase, overview)
        context = (REPOSITORY_ROOT / "development/PROJECT_CONTEXT.md").read_text(encoding="utf-8")
        heading = "## Évolution du 24 décembre 2026 — accueil, mémoire automatique et étape suivante, 2.2.0"
        self.assertIn(heading, context)
        self.assertLess(context.index(heading), context.index("## Prompt de reprise"))
        self.assertGreater(context.index(heading), context.index("formats des documents et report des modifications, 2.1.0"))
        section = context[context.index(heading):context.index("## Prompt de reprise")]
        self.assertEqual(len(re.findall(r"^\d+\. ", section, re.MULTILINE)), 20)
        self.assertNotIn("Contrôles, rejeu ciblé et livraison : à compléter.", section)
        for phrase in ("Contrôles : ", "Recettes manuelles à jouer : `project-design.md`",
                       "Livraison : commit, tag `v2.2.0` et push sur `origin`"):
            with self.subTest(context=phrase):
                self.assertIn(phrase, section)
        self.assertIn("version 2.2.0 : accueil commun", context)
        self.assertNotIn("2.2.0, resté à faire", context)

    def test_manual_recipes_exist_with_new_ids(self) -> None:
        manual = REPOSITORY_ROOT / "development/tests/manual"
        pd = (manual / "project-design.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"^\| PD-MAN-0\d\d \|", pd, re.MULTILINE)), 11)
        self.assertIn("project-design.md", (manual / "README.md").read_text(encoding="utf-8"))
        for name, ident in (("product-backlog.md", "PB-MAN-032"), ("meeting.md", "MT-MAN-009"),
                            ("project-memory.md", "PM-MAN-025")):
            with self.subTest(recipe=name):
                text = (manual / name).read_text(encoding="utf-8")
                self.assertEqual(text.count("| %s |" % ident), 1)
        self.assertIn("## Welcome, Memory and Next Step (2.2.0)", (manual / "functional-design.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
