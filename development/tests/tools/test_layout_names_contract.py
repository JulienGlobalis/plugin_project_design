"""Contract checks: the plugin's texts use the 2.0.0 folder names.

Plugin 2.0.0 keeps its machinery in `.project-design/`, the user's sources in
`sources/` (`init/`, `meeting/`, `other/`) and the generated documents in
`documents/<deliverable>/`. A file listed in `COVERED` may still name a 1.0.0
folder (`_project-design/`, `_sources/`) only on a line that says why: the
line contains `1.0.0`, `legacy`, `migrat…` or `not migrated`.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
BUNDLE = REPOSITORY_ROOT / "plugins/project-design"

# Globs relative to the repository root, for example
# "plugins/project-design/skills/meeting/**/*.md". Add the files a change
# moves to the 2.0.0 names.
COVERED = [
    "plugins/project-design/shared/**/*.md",
    "plugins/project-design/skills/project-design/**/*.md",
    "plugins/project-design/README.md",
    "plugins/project-design/skills/project-framing/**/*.md",
    "plugins/project-design/skills/functional-design/**/*.md",
    "plugins/project-design/skills/product-backlog/**/*.md",
    "plugins/project-design/skills/document-project-canvas/**/*.md",
    "plugins/project-design/skills/document-functional-design/**/*.md",
    "plugins/project-design/skills/document-product-backlog/**/*.md",
    "plugins/project-design/skills/chatbot/**/*.md",
    "plugins/project-design/skills/project-memory/**/*.md",
    "plugins/project-design/skills/meeting/**/*.md",
    "README.md",
    "development/documentation/USER_GUIDE.md",
    "development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md",
    "development/tests/manual/*.md",
]

OLD_NAME = re.compile(r"(?<![\w.-])_(project-design|sources)\b")
EXEMPTIONS = ("1.0.0", "legacy", "migrat", "not migrated")


def old_name_lines(text: str) -> list[tuple[int, str]]:
    """Lines (1-based number, text) naming a 1.0.0 folder without saying why."""
    return [
        (number, line.strip())
        for number, line in enumerate(text.splitlines(), start=1)
        if OLD_NAME.search(line) and not any(word in line.lower() for word in EXEMPTIONS)
    ]


def covered_files() -> list[Path]:
    files: set[Path] = set()
    for pattern in COVERED:
        files.update(path for path in REPOSITORY_ROOT.glob(pattern) if path.is_file())
    return sorted(files)


def flat(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


class LayoutNamesContractTests(unittest.TestCase):
    def test_every_covered_glob_matches_a_file(self) -> None:
        for pattern in COVERED:
            with self.subTest(pattern=pattern):
                self.assertTrue(
                    any(path.is_file() for path in REPOSITORY_ROOT.glob(pattern)),
                    f"{pattern} matches no file: COVERED globs are relative to the repository root",
                )

    def test_old_names_are_found_only_as_whole_folder_names(self) -> None:
        for line in ("`_sources/`", "@_project-design/memory/memoire.md", "(_sources/init)",
                     "_project-design/ at the start"):
            with self.subTest(line=line):
                self.assertEqual(len(old_name_lines(line)), 1)
        for line in ("my_sources/", "notes_project-design/", "`.project-design/`", "`sources/init/`",
                     "_project-designs", "1.0.0 sources: `_sources/`", "Legacy `_project-design/`",
                     "the migration renames `_sources/`", "a project not migrated keeps `_sources/`"):
            with self.subTest(line=line):
                self.assertEqual(old_name_lines(line), [])

    def test_covered_files_use_the_new_folder_names(self) -> None:
        offenders = []
        for path in covered_files():
            relative = path.relative_to(REPOSITORY_ROOT).as_posix()
            for number, line in old_name_lines(path.read_text(encoding="utf-8")):
                offenders.append(f"{relative}:{number}: {line}")
        self.assertEqual(offenders, [], "\n".join(offenders))

    def test_quality_rules_define_the_project_layout(self) -> None:
        rules = flat(BUNDLE / "shared/quality-rules/README.md")
        self.assertIn("## Project Layout", rules)
        for phrase in (
            ".project-design/",
            "sources/init",
            "documents/<deliverable>/",
            "layout_check.py --project-root",
            "/hooks",
            "once per conversation",
            "1.0.0 names",
            "read by explicit path",
            "include hidden folders",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, rules)

    def test_entry_skill_starts_migrates_and_reorganizes(self) -> None:
        skill = flat(BUNDLE / "skills/project-design/SKILL.md")
        for phrase in (
            "VERSION 0.10",
            "--use-existing",
            "source_intake.py copy-in --to init --confirmed",
            "Never recreate a file that exists only in the conversation",
            "layout_migration.py migrate-layout --check",
            "review the organization of their documents in sources/",
            "Souhaitez-vous revoir l'organisation de vos documents dans `sources/`",
            "ensure-layout --answered",
            "layout_check.py --project-root",
            "documents_to_generate",
            "`mentions`",
            "before they pull",
            "`meeting`",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_entry_skill_handles_a_blocked_or_empty_migration_first(self) -> None:
        skill = flat(BUNDLE / "skills/project-design/SKILL.md")
        for phrase in (
            "Explain only a `--check` result whose `blocked` is empty",
            "`--check --use-existing`",
            "with the same flags",
            "`nothing_to_do`",
            "Do not propose the migration again in this conversation",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)
        # A blocked result lists nothing else: it is handled before any explanation.
        self.assertLess(
            skill.index("When `blocked` is not empty"),
            skill.index("Explain only a `--check` result whose `blocked` is empty"),
        )

    def test_entry_skill_gives_each_meeting_its_own_folder(self) -> None:
        skill = flat(BUNDLE / "skills/project-design/SKILL.md")
        for phrase in ("give each meeting its own folder", "`aaaammjj_<type>_2`", "in the order of the table"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_documents_are_updated_after_each_validated_step(self) -> None:
        moment = "after each validated step, including the step-by-step drafting of the functional design"
        for relative in ("shared/quality-rules/README.md", "shared/document-model/README.md"):
            with self.subTest(file=relative):
                text = flat(BUNDLE / relative)
                self.assertIn(moment, text.lower())
                self.assertIn("« À rédiger »", text)
                self.assertNotIn("each validated delivery", text)

    def test_documents_are_written_in_their_deliverable_folder(self) -> None:
        for relative in ("shared/document-header/README.md", "shared/document-model/README.md"):
            with self.subTest(file=relative):
                self.assertIn("documents/<deliverable>/", flat(BUNDLE / relative))

    def test_bundle_readme_shows_the_tree_and_the_ten_skills(self) -> None:
        readme = (BUNDLE / "README.md").read_text(encoding="utf-8")
        tree = readme.split("## Official Skill Architecture", 1)[1].split("```text", 1)[1].split("```", 1)[0]
        skills = [line.split("── ", 1)[1].strip() for line in tree.splitlines() if "── " in line]
        self.assertEqual(len(skills), 10, skills)
        self.assertIn("meeting", skills)
        flat_readme = " ".join(readme.split())
        for phrase in (".project-design/", "sources/", "documents/<deliverable>/", "hooks/hooks.json", "/hooks"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, flat_readme)

    def test_user_guide_explains_the_codex_hook_trust(self) -> None:
        guide = flat(REPOSITORY_ROOT / "development/documentation/USER_GUIDE.md")
        self.assertIn("/hooks", guide)
        self.assertIn("après chaque mise à jour du plugin", guide.lower())

    def test_codex_hook_trust_is_renewed_after_each_plugin_update(self) -> None:
        english = "after each plugin update, open `/hooks` and trust the hook again if Codex asks"
        french = ("après chaque mise à jour du plugin, ouvrez `/hooks` et faites de nouveau "
                  "confiance au hook si Codex le demande")
        expected = {
            "README.md": (english, french),
            "CHANGELOG.md": (english,),
            "plugins/project-design/README.md": (english,),
            "development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md": (english,),
            "development/documentation/USER_GUIDE.md": (french,),
            "development/tests/manual/project-framing.md": (english,),
        }
        narrow = ("after an update that changes", "une mise à jour qui change le hook",
                  "une mise à jour du plugin qui modifie le hook", "une mise à jour qui le change")
        for name, phrases in expected.items():
            body = flat(REPOSITORY_ROOT / name)
            for phrase in phrases:
                with self.subTest(file=name, phrase=phrase):
                    self.assertIn(phrase, body)
            for old in narrow:
                with self.subTest(file=name, old=old):
                    self.assertNotIn(old, body)


if __name__ == "__main__":
    unittest.main()
