"""The shared welcome, its language rule and the sequence a « Oui » runs."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
PLUGIN = REPOSITORY_ROOT / "plugins/project-design"
SKILL_DIR = PLUGIN / "skills/project-design"
SCRIPTS = SKILL_DIR / "scripts"
WELCOME = SKILL_DIR / "references/welcome.md"
SKILL = SKILL_DIR / "SKILL.md"
RULES = PLUGIN / "shared/quality-rules/README.md"


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def section(path: Path, heading: str) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"^## " + re.escape(heading) + r"\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    assert match, heading
    return " ".join(match.group(1).split())


def run(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["python3", "-I", str(SCRIPTS / script), *args],
        capture_output=True, text=True, check=False,
    )


class WelcomeTextTests(unittest.TestCase):

    def test_question_folders_and_guarantee(self) -> None:
        text = flat(WELCOME).lower()
        for phrase in (
            "initier le projet ?", "initialize the project?", "`sources/`", "`init`", "`meeting`",
            "`other`", "`documents/`", "`.project-design/`", "`claude.md`", "`agents.md`",
            "rien n'est jamais supprimé ni écrasé", "nothing is ever deleted or overwritten",
            "an explicit « oui » (yes) is required", "how to come back later",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase.lower(), text)

    def test_welcome_does_not_touch_native_memory(self) -> None:
        text = flat(WELCOME).lower()
        self.assertIn("native memory", text)
        self.assertIn("complements it", text)

    def test_memory_language_rule(self) -> None:
        text = flat(WELCOME)
        for phrase in ("French when the user writes in French, English otherwise",
                       "created in English and the welcome says so", "no silent fallback"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_the_five_headings_exist(self) -> None:
        text = WELCOME.read_text(encoding="utf-8")
        for heading in ("Welcome Text", "Initialize on Yes", "Non-Empty Project",
                        "Skills Presentation", "Existing Project Without Memory"):
            self.assertIn(f"\n## {heading}\n", text)

    def test_yes_sequence_order(self) -> None:
        body = section(WELCOME, "Initialize on Yes")
        order = [body.index(p) for p in (
            "workflow.py start", "--confirmed", "project_memory.py init-memory", "--language",
            "--create-claude-md", "--create-agents-md", "Report:")]
        self.assertEqual(order, sorted(order))
        self.assertLess(body.index("workflow.py start"), body.index("project_memory.py init-memory"))
        self.assertIn("modified_by_hand: left as is", body)
        self.assertIn("--replace-blocks", body)
        self.assertIn("--use-existing", body)

    def test_non_empty_project_situations(self) -> None:
        body = section(WELCOME, "Non-Empty Project")
        for phrase in ("--use-existing", "migrate-layout", "find-candidates", "scan-legacy",
                       "`.project-design/` exists"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, body)

    def test_skills_presentation(self) -> None:
        body = section(WELCOME, "Skills Presentation")
        order = [body.index(f"`{n}`") for n in (
            "project-framing", "functional-design", "product-backlog", "meeting", "chatbot",
            "project-memory")]
        self.assertEqual(order, sorted(order))
        self.assertNotIn("document-", body.replace("`document-*`", ""))
        self.assertIn("où en est-on ?", body)

    def test_existing_project_without_memory(self) -> None:
        body = section(WELCOME, "Existing Project Without Memory")
        for phrase in ("at most once per conversation", "--replace-blocks", "never overwritten",
                       "no journal entry"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, body)

    def test_no_vous_in_welcome(self) -> None:
        text = WELCOME.read_text(encoding="utf-8")
        for word in ("vous", "votre", "vos"):
            self.assertIsNone(re.search(rf"\b{word}\b", text, re.I), word)


class EntrySkillTests(unittest.TestCase):

    def test_skill_runs_welcome_check_and_links_the_reference(self) -> None:
        text = flat(SKILL)
        self.assertIn("references/welcome.md", text)
        self.assertIn("project_status.py welcome", text)
        self.assertLess(text.index("project_status.py welcome"), text.index("workflow.py start"))
        for phrase in ("project_status.py status", "où en est-on ?", "where do we stand?"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertIn("references/welcome.md#existing-project-without-memory", text)

    def test_description_answers_where_do_we_stand(self) -> None:
        head = SKILL.read_text(encoding="utf-8").split("---", 2)[1]
        self.assertIn("où en est-on ?", head)
        self.assertLess(len(head), 1500)

    def test_skill_has_no_vous(self) -> None:
        text = SKILL.read_text(encoding="utf-8")
        for word in ("vous", "votre", "vos"):
            self.assertIsNone(re.search(rf"\b{word}\b", text, re.I), word)

    def test_status_version(self) -> None:
        self.assertIn("VERSION 0.12", SKILL.read_text(encoding="utf-8"))

    def test_language_rule_in_quality_rules(self) -> None:
        text = flat(RULES)
        self.assertIn("## Language and Tone", text)
        body = section(RULES, "Language and Tone")
        for phrase in ("deduced from their messages", "English when", "« tu »",
                       "Folder names stay in English"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, body)


class YesSequenceTests(unittest.TestCase):

    def _root(self) -> Path:
        root = Path(tempfile.mkdtemp(prefix="welcome-contract-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        return root

    def _yes(self, root: Path):
        start = run("workflow.py", "start", "--project-root", str(root), "--confirmed")
        memory = run("project_memory.py", "init-memory", "--project-root", str(root),
                     "--language", "fr", "--create-claude-md", "--create-agents-md", "--confirmed")
        return start, memory

    def test_yes_sequence_creates_tree_memory_and_blocks(self) -> None:
        root = self._root()
        start, memory = self._yes(root)
        self.assertEqual(start.returncode, 0, start.stderr)
        self.assertEqual(memory.returncode, 0, memory.stderr)
        for relative in (".project-design", "sources/init", "sources/meeting", "sources/other",
                         "documents", ".project-design/memory/memoire.md",
                         ".project-design/memory/decisions.md"):
            with self.subTest(path=relative):
                self.assertTrue((root / relative).exists())
        for name in ("CLAUDE.md", "AGENTS.md"):
            self.assertIn(".project-design/memory", (root / name).read_text(encoding="utf-8"))

    def test_welcome_check_writes_nothing(self) -> None:
        root = self._root()
        result = run("project_status.py", "welcome", "--project-root", str(root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["action"], "welcome")
        self.assertEqual(list(root.iterdir()), [])

    def test_yes_with_a_hand_edited_block_still_initializes(self) -> None:
        root = self._root()
        first_root = self._root()
        self._yes(first_root)
        block = (first_root / "CLAUDE.md").read_text(encoding="utf-8")
        edited = block.replace("memoire.md", "memoire.md (edited by hand)", 1)
        self.assertNotEqual(edited, block)
        (root / "CLAUDE.md").write_text(edited, encoding="utf-8")
        start, memory = self._yes(root)
        self.assertEqual(start.returncode, 0, start.stderr)
        self.assertEqual(memory.returncode, 0, memory.stderr)
        self.assertTrue((root / ".project-design/memory/memoire.md").exists())
        self.assertTrue((root / ".project-design/memory/decisions.md").exists())
        self.assertEqual((root / "CLAUDE.md").read_text(encoding="utf-8"), edited)
        self.assertIn("modified_by_hand", memory.stdout)

    def test_yes_with_malformed_markers_still_initializes(self) -> None:
        root = self._root()
        broken = ("Intro.\n<!-- project-design:memory:start -->\nx\n"
                  "<!-- project-design:memory:start -->\n")
        (root / "CLAUDE.md").write_text(broken, encoding="utf-8")
        start, memory = self._yes(root)
        self.assertEqual(start.returncode, 0, start.stderr)
        self.assertEqual(memory.returncode, 0, memory.stdout)
        for relative in ("sources/init", "documents", ".project-design/memory/memoire.md",
                         ".project-design/memory/decisions.md"):
            self.assertTrue((root / relative).exists(), relative)
        self.assertEqual((root / "CLAUDE.md").read_text(encoding="utf-8"), broken)
        self.assertIn("malformed", memory.stdout)


class WelcomeClauseTests(unittest.TestCase):

    def test_versioning_clause_in_both_languages(self) -> None:
        body = section(WELCOME, "Welcome Text")
        self.assertIn("The three folders are versioned with the project; the plugin never commits", body)
        self.assertIn("Les trois dossiers sont versionnés avec le projet ; le plugin ne commite jamais", body)

    def test_welcome_text_rules_of_the_last_fix_wave(self) -> None:
        text = flat(WELCOME)
        body = section(WELCOME, "Welcome Text")
        self.assertIn("Initier le projet ? Oui / Non »", body)
        self.assertNotIn("Initier le projet « Démo »", body)
        self.assertIn("by its name and its path (`project_root`)", body)
        self.assertIn("the three folders `sources/`, `documents/`, and `.project-design/` are versioned with the project", body)
        self.assertNotIn("- The three folders are versioned", WELCOME.read_text(encoding="utf-8"))
        self.assertIn("silence or an ambiguous reply is not agreement; create nothing and ask the question again", text)
        self.assertIn("the memory language is the language of the existing deliverables", text)
        self.assertIn("use it as `<project-root>` from then on and say so to the user in one line", text)
        non_empty = section(WELCOME, "Non-Empty Project")
        self.assertLess(non_empty.index("scan-legacy` first"), non_empty.index("find-candidates"))
        self.assertIn("`in_sources: false`", non_empty)
        self.assertNotIn("Un « Oui » explicite est exigé", WELCOME.read_text(encoding="utf-8"))

    def test_report_names_malformed_markers(self) -> None:
        body = section(WELCOME, "Initialize on Yes")
        self.assertIn("malformed: left as is", body)


SKILLS_DIR = PLUGIN / "skills"
DIRECT_SKILLS = ("project-framing", "functional-design", "product-backlog", "meeting")


class DirectCallTests(unittest.TestCase):

    def _body(self, name: str) -> str:
        return flat(SKILLS_DIR / name / "SKILL.md")

    def test_each_skill_shows_the_shared_welcome_on_a_blank_project(self) -> None:
        for name in DIRECT_SKILLS:
            text = self._body(name)
            with self.subTest(skill=name):
                self.assertIn("../project-design/references/welcome.md", text)
                self.assertIn("project_status.py welcome", text)
                self.assertIn("references/welcome.md#initialize-on-yes", text)
                self.assertIn("a « Non » creates nothing", text)
                self.assertIn('"migrate"', text)
                self.assertIn('"refuse"', text)
                self.assertIn("not a valid target", text)
                self.assertIn("no second welcome", text)

    def test_each_skill_resumes_an_enclosing_project(self) -> None:
        for name in DIRECT_SKILLS:
            text = self._body(name)
            with self.subTest(skill=name):
                self.assertIn('`"resume"` → the project already exists', text)
                self.assertIn("use it as `<project-root>` from then on", text)

    def test_project_design_adopts_the_project_root_of_the_answer(self) -> None:
        self.assertIn("use it as `<project-root>` from then on", flat(SKILL))

    def test_no_old_separate_consent_for_a_blank_project(self) -> None:
        for name, old in (
            ("project-framing", "briefly present the plugin workspace and obtain explicit consent"),
            ("functional-design", "obtain explicit consent before creating it"),
            ("meeting", "stop and propose `project-design`, saying that `meeting` needs"),
        ):
            with self.subTest(skill=name):
                self.assertNotIn(old, self._body(name))

    def test_each_skill_continues_its_own_work_after_yes(self) -> None:
        self.assertIn("asks for the description or the source documents and points to `sources/init`",
                      self._body("project-framing"))
        meeting = self._body("meeting")
        self.assertIn("continues with its own filing questions", meeting)
        self.assertIn("does not summarise the meeting", meeting)
        for name in ("functional-design", "product-backlog"):
            with self.subTest(skill=name):
                text = self._body(name)
                self.assertIn("project_status.py status", text)
                self.assertIn("recommended next step", text)

    def test_script_commands_use_the_plugin_path(self) -> None:
        welcome = WELCOME.read_text(encoding="utf-8")
        self.assertNotIn("python3 -I scripts/", welcome)
        self.assertIn("<plugin>/skills/project-design/scripts/project_status.py", welcome)
        self.assertIn("Commands run from the project root", welcome)
        for name in DIRECT_SKILLS:
            text = self._body(name)
            with self.subTest(skill=name):
                self.assertNotIn("python3 -I scripts/", text)
                self.assertNotIn("../project-design/scripts/project_status.py", text)
                self.assertIn("<plugin>/skills/project-design/scripts/project_status.py", text)

    def test_welcome_comes_before_the_skill_brief(self) -> None:
        for name in DIRECT_SKILLS:
            with self.subTest(skill=name):
                self.assertIn("the shared welcome comes first", self._body(name))


class ExistingWithoutMemoryTests(unittest.TestCase):

    def test_points_of_the_section(self) -> None:
        body = section(WELCOME, "Existing Project Without Memory")
        for phrase in (
            "first end of a validated step", "keeps itself up to date",
            "`CLAUDE.md` and `AGENTS.md`", "write nothing", "at most once per conversation",
            "`outdated`", "--replace-blocks", "edited by hand is reported and never overwritten",
            "no journal entry, no decision",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, body)


class OutdatedBlockUpdateTests(unittest.TestCase):

    def test_the_update_shows_the_check_list_before_writing(self) -> None:
        for heading in ("Existing Project Without Memory", "Existing Project With Memory"):
            body = section(WELCOME, heading)
            with self.subTest(section=heading):
                self.assertIn("init-memory --replace-blocks --check", body)
                self.assertIn("any block it would add", body)


if __name__ == "__main__":
    unittest.main()
