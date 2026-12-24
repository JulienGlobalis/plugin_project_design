from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SKILL_ROOT = REPOSITORY_ROOT / "plugins/project-design/skills/chatbot"
SKILL = SKILL_ROOT / "SKILL.md"
ANSWER_FORMAT = SKILL_ROOT / "references/answer-format.md"


class ChatbotContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")
        cls.answer_format = ANSWER_FORMAT.read_text(encoding="utf-8")
        cls.contract = cls.skill + cls.answer_format

    def test_skill_identity_and_status(self) -> None:
        self.assertTrue(self.skill.startswith("---\nname: chatbot\n"))
        self.assertIn("IMPLEMENTED — METHODOLOGY VERSION 0.8", self.skill)
        self.assertIn("references/answer-format.md", self.skill)

    def test_corpus_covers_sources_and_generated_artefacts(self) -> None:
        for location in ("sources/", ".project-design/", "documents/"):
            self.assertIn(location, self.skill)

    def test_hidden_folder_and_gap_reporting_rules(self) -> None:
        skill = " ".join(self.skill.split())
        self.assertIn("read by explicit path", skill)
        self.assertIn("include hidden folders", skill)
        self.assertIn("names the skill that can act", skill)
        for code in ("migration", "layout_check.py", "source_intake.py status"):
            self.assertIn(code, skill)

    def test_answer_format_has_three_blocks_in_both_languages(self) -> None:
        for label in (
            "**Réponse**",
            "**Source**",
            "**Question complémentaire**",
            "**Answer**",
            "**Follow-up question**",
        ):
            self.assertIn(label, self.answer_format)
        self.assertIn("only when", self.answer_format)

    def test_source_citations_cover_documents_meetings_and_artefacts(self) -> None:
        for term in ("hh:mm:ss", "line number", "question 4", "page"):
            self.assertIn(term, self.answer_format)

    def test_session_opening_and_exit(self) -> None:
        self.assertIn("Quelle est ta question sur le projet ?", self.skill)
        self.assertIn("Sortons-nous de la session de questions ?", self.skill)
        self.assertIn("finished", self.skill)

    def test_refused_exit_on_a_write_request_stays_read_only(self) -> None:
        self.assertIn("this session writes nothing", self.skill)

    def test_write_notice_precedes_answer_and_reached_sources_are_read(self) -> None:
        self.assertIn("placed before the\n**Réponse** block", self.skill)
        self.assertIn("Cette session n'écrit rien", self.answer_format)
        self.assertIn("cited only after reading it", self.skill)
        self.assertIn("cited only after reading it", self.answer_format)

    def test_read_only_and_no_invention(self) -> None:
        self.assertIn("read-only", self.skill.lower())
        self.assertIn("Never create, modify, or delete", self.skill)
        self.assertIn("Aucune information trouvée dans la mémoire du projet", self.contract)
        self.assertIn("general knowledge", self.contract)

    def test_divergence_and_empty_memory_are_handled(self) -> None:
        self.assertIn("divergence", self.contract.lower())
        self.assertIn("neither `sources/` nor `.project-design/`", self.skill)


    def test_user_owned_columns_and_extraction_reuse(self) -> None:
        skill = " ".join(self.skill.split())
        answer_format = " ".join(self.answer_format.split())
        self.assertIn("say instead that the user fills it in the file and that no skill writes it", skill)
        self.assertIn("including by another skill before the session started", skill)
        self.assertIn("aucun skill ne l'écrit", answer_format)


    def test_partial_and_related_answers_open_differently(self) -> None:
        answer_format = " ".join(self.answer_format.split())
        self.assertIn("« Aucune réponse directe dans la mémoire du projet. »", answer_format)
        self.assertIn("Never open a partial answer with the no-information sentence.", answer_format)


if __name__ == "__main__":
    unittest.main()
