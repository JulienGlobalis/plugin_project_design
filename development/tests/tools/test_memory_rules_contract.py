from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
BUNDLE = REPOSITORY_ROOT / "plugins/project-design"
SKILLS = BUNDLE / "skills"
sys.path.insert(0, str(SKILLS / "project-design/scripts"))

from project_memory import build_parser  # noqa: E402

READING_SKILLS = (
    "project-design", "project-framing", "functional-design",
    "document-project-canvas", "chatbot", "product-backlog", "document-product-backlog",
    "document-functional-design",
)


WRITING_SKILLS = ("project-design", "project-framing", "functional-design", "product-backlog", "meeting")


def text(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def rules_text() -> str:
    return text(BUNDLE / "shared/quality-rules/README.md")


class MemoryRulesContractTests(unittest.TestCase):
    def test_shared_rules_define_the_two_memories(self) -> None:
        rules = text(BUNDLE / "shared/quality-rules/README.md")
        self.assertIn("## Project Memory", rules)
        for phrase in (
            "never replaces it",
            "No plugin script reads, writes, lists, or moves `~/.claude/` or `~/.codex/` "
            "(the scripts refuse such paths), and no skill copies project content there or "
            "disables native memory. The agent keeps using its native memory as it normally "
            "does, including while a skill runs.",
            "keeps working as it normally does, under its own rules",
            "the project memory prevails: report the gap instead of settling it silently",
        ):
            self.assertIn(phrase, rules)
        self.assertNotIn("may point to it without copying it", rules)
        self.assertNotIn("A skill other than `project-memory` never writes the memory itself", rules)

    def test_shared_rules_write_the_memory_at_validated_steps(self) -> None:
        rules = text(BUNDLE / "shared/quality-rules/README.md")
        section = rules[rules.index("## Project Memory"):rules.index("## Source Workspace")]
        for phrase in (
            "A validated step is an existing agreement point, never a new question",
            "question-batch closure and framing iteration",
            "Canvas approval",
            "each step agreement and the full drafting agreement of the Functional Design",
            "delivery of the Functional Design or of the backlog",
            "a meeting filed by `meeting`",
            "« À noter » (EN \"To record\")",
            "The same « oui » validates them, as the user corrected them, or not at all",
            "no extra validation question",
            "project_memory.py apply --project-root <project-root> --input - --confirmed",
            "with the plan JSON on standard input (no temporary file), through a quoted heredoc",
            "<<'PLAN'",
            "written without a question",
            "`memory_add` only when facts to remember were validated",
            "nothing else in the memory changes",
            "propose the `project-memory` update (its diff is shown first)",
            "« Noté dans le journal »",
            "\"Noted in the journal\"",
            "Outside validated steps nothing is written",
            "listed at the next validated step",
            "`## Existing Project Without Memory`",
            "write nothing for the rest of the conversation",
            "`consolidation_suggested`",
            "`chatbot` and the `document-*` skills never write the memory",
            "`--author <name>`",
            "no retry",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, section)

    def test_shared_rules_fix_round_1(self) -> None:
        rules = text(BUNDLE / "shared/quality-rules/README.md")
        section = rules[rules.index("## Project Memory"):rules.index("## Next Step")]
        for phrase in (
            # A
            "Decisions and facts are written only when the user has seen them under « À noter »",
            "the delivery message (or, when the user announces the validation first, the skill's next message, before anything is written) shows « À noter », and the user's reply validates it",
            "gets its journal entry only; its decisions and facts wait for the next message where the user can see and validate them",
            # B
            "One journal entry and one write per validated step, never two",
            "`project-design` writes it and `project-framing` writes nothing more for it",
            "The skill the user invoked writes the validated step",
            "When the user called `project-framing` directly, `project-framing` writes it, even though the `project-design` state file exists",
            # C
            "The script inserts them into the file on disk when it applies the plan",
            "a teammate's change pulled meanwhile is kept",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, section)
        for skill in ("functional-design", "product-backlog"):
            body = text(SKILLS / skill / "SKILL.md")
            with self.subTest(skill=skill):
                self.assertIn("the delivery message carries « À noter » and the user's validating reply is the « oui »", body)
                self.assertIn("journal entry only", body)
        design = text(SKILLS / "project-design/SKILL.md")
        self.assertIn("`project-design` writes it and `project-framing` writes nothing more for it", design)
        self.assertIn("when the user called `project-framing` directly, `project-framing` writes it, even though the state file exists", design)
        framing = text(SKILLS / "project-framing/SKILL.md")
        self.assertIn("`project-design` writes the entry and this skill writes nothing more for it", framing)
        self.assertIn("when the user called this skill directly, it writes its own, even though the `project-design` state file exists", framing)
        self.assertNotIn("the `project-design` state file exists and the step's transition", rules_text())

    def test_outdated_block_and_document_skill_rules(self) -> None:
        rules = text(BUNDLE / "shared/quality-rules/README.md")
        for phrase in ("An `outdated` managed block", "init-memory --replace-blocks --confirmed",
                       "init-memory --replace-blocks --check", "any block it would add",
                       "the block keeps its language", "never overwritten",
                       "Never name a `document-*` skill",
                       "names the business skill that keeps them up to date"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, rules)
        memory = text(SKILLS / "project-memory/SKILL.md")
        for phrase in ("### Outdated loading block", "offer once per conversation to update it",
                       "`memory_add`"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, memory)
        self.assertNotIn("memory_text", memory)

    def test_shared_rules_define_the_next_step_line(self) -> None:
        rules = text(BUNDLE / "shared/quality-rules/README.md")
        self.assertIn("## Next Step", rules)
        section = rules[rules.index("## Next Step"):]
        section = section[:section.index("\n## ") if "\n## " in section else None]
        for phrase in (
            "« Prochaine étape conseillée »", "\"Recommended next step\"",
            "project_status.py status --project-root <project-root>",
            "`because`", "the prompt to type", "at most two",
            "« Autres options »", "\"Other options\"",
            "never at each message",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, section)

    def test_writing_skills_keep_the_memory_at_validated_steps(self) -> None:
        for skill in WRITING_SKILLS:
            with self.subTest(skill=skill):
                body = text(SKILLS / skill / "SKILL.md")
                self.assertIn("../../shared/quality-rules/README.md#project-memory", body)
                self.assertIn("../../shared/quality-rules/README.md#next-step", body)
                self.assertIn("« Noté dans le journal »", body)
                self.assertIn("« Prochaine étape conseillée »", body)
                self.assertIn("project_status.py status", body)
                self.assertIn("never at each message", body)
                self.assertIn("validated step", body)
                self.assertNotIn("Never write the memory yourself", body)
                self.assertNotIn("suggest the `project-memory` log-session", body)

    def test_each_writing_skill_names_its_validated_steps(self) -> None:
        expected = {
            "project-design": ("framing iteration", "Canvas approval", "document delivery"),
            "project-framing": ("question batch", "framing iteration", "Canvas approval"),
            "functional-design": ("step agreement", "full drafting agreement", "delivery of the Functional Design"),
            "product-backlog": ("delivery of the backlog",),
            "meeting": ("meeting is filed", "only its journal entry", "One journal entry and one write per filing"),
        }
        for skill, phrases in expected.items():
            body = text(SKILLS / skill / "SKILL.md")
            section = body[re.search(r"#+ [^#]*Project Memory", body).start():]
            for phrase in phrases:
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, section)

    def test_reading_skills_link_the_rules_and_never_write_the_memory(self) -> None:
        for skill in READING_SKILLS:
            with self.subTest(skill=skill):
                body = text(SKILLS / skill / "SKILL.md")
                self.assertIn("../../shared/quality-rules/README.md#project-memory", body)
                self.assertIn(".project-design/memory/", body)
        for skill in ("document-project-canvas", "document-product-backlog", "document-functional-design"):
            with self.subTest(skill=skill):
                self.assertIn("Never write the memory yourself", text(SKILLS / skill / "SKILL.md"))
        self.assertIn("Never propose a journal or decision entry during the session",
                      text(SKILLS / "chatbot/SKILL.md"))

    def test_native_memory_keeps_working_next_to_the_project_memory(self) -> None:
        design = text(SKILLS / "project-design/SKILL.md")
        self.assertIn("keeps using its native memory as it normally does", design)
        memory = text(SKILLS / "project-memory/SKILL.md")
        self.assertIn("managed by the agent under its own rules", memory)
        self.assertIn("keeps using its native memory as it normally does", memory)
        self.assertNotIn("may point to it without copying it", memory)

    def test_project_memory_uses_the_hidden_workspace(self) -> None:
        body = text(SKILLS / "project-memory/SKILL.md")
        self.assertIn("METHODOLOGY VERSION 0.4", body)
        self.assertIn(".project-design/memory/", body)
        formats = text(SKILLS / "project-memory/references/memory-formats.md")
        self.assertIn("@.project-design/memory/memoire.md", formats)

    def test_project_memory_runs_the_layout_check_at_start(self) -> None:
        body = text(SKILLS / "project-memory/SKILL.md")
        for phrase in ("../../shared/quality-rules/README.md#project-layout",
                       "(`layout_check.py --project-root <project-root>`) once per conversation",
                       "read-only", "name the skill that can act"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, body)

    def test_chatbot_reads_the_memory_and_stays_read_only(self) -> None:
        body = text(SKILLS / "chatbot/SKILL.md")
        self.assertIn("`memoire.md`", body)
        self.assertIn("`decisions.md`", body)
        self.assertIn("Never propose a journal or decision entry during the session", body)
        self.assertIn("Never read the native memory of Claude Code or Codex", body)
        answer_format = text(SKILLS / "chatbot/references/answer-format.md")
        self.assertIn("Journal du 16/12/2026 (julie-martin, 14:32)", answer_format)

    def test_project_memory_skill_matches_the_script(self) -> None:
        body = (SKILLS / "project-memory/SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(body.startswith("---\nname: project-memory\n"))
        commands = set(build_parser()._subparsers._group_actions[0].choices)  # type: ignore[union-attr]
        self.assertEqual(commands, {
            "init-memory", "apply", "renumber-decision", "pin-plugin-version",
            "check-memory", "onboard", "scan-legacy",
        })
        for command in commands:
            self.assertIn(f"`{command}", body)
        for mode in ("### init-memory", "### log-session", "### consolidate-memory",
                     "### onboard", "### Recovery after a plugin update"):
            self.assertIn(mode, body)
        flat = " ".join(body.split())
        self.assertIn("never through the plugin scripts", flat)
        self.assertIn("The plugin never commits, pushes, or pulls", flat)
        self.assertRegex(flat, re.escape("references/memory-formats.md"))

    def test_memory_files_are_outside_the_document_header(self) -> None:
        header = text(BUNDLE / "shared/document-header/README.md")
        self.assertIn("shared project memory under `.project-design/memory/`", header)


if __name__ == "__main__":
    unittest.main()
