from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"
MEMORY_SCRIPT = SCRIPTS / "project_memory.py"
WORKFLOW_SCRIPT = SCRIPTS / "workflow.py"
MEMORY = Path(".project-design/memory")

sys.path.insert(0, str(SCRIPTS))
from plugin_version import PLUGIN_VERSION  # noqa: E402
import project_memory  # noqa: E402

NATIVE_LINE = {
    "fr": "- Les faits du projet partagés avec l'équipe vivent dans cette mémoire du dépôt ; ta mémoire locale de Claude Code ou de Codex continue de fonctionner comme d'habitude.",
    "en": "- Project facts shared with the team live in this repository memory; your local Claude Code or Codex memory keeps working as usual.",
}
VALIDATED_STEPS_LINE = {
    "fr": "- La mémoire de projet se tient à jour aux étapes validées : le journal est noté seul, les décisions et faits à retenir sont enregistrés avec l'accord de l'étape ; un fait appris en conversation attend la prochaine étape validée.",
    "en": "- The project memory keeps itself up to date at validated steps: the journal is written on its own, decisions and facts to remember are saved with the step's agreement; a fact learned in conversation waits for the next validated step.",
}
# Rules of the 2.1.0 block, copied as text (not rebuilt from the code).
OLD_NATIVE_FR = (
    "- Elle s'ajoute à ta mémoire native, qui garde les préférences personnelles et les informations propres au poste.\n"
    "- Une information de projet partagée va dans la mémoire de projet ; la mémoire native peut y renvoyer, sans la recopier.\n"
)
OLD_VALIDATED_FR = "- La mémoire de projet ne change qu'après validation de l'utilisateur, avec le skill `project-memory`.\n"


class MemoryCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        base = Path(self.temporary.name)
        self.root = base / "project"
        self.root.mkdir()
        self.home = base / "home"
        self.home.mkdir()
        self.scratch = base / "scratch"
        self.scratch.mkdir()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def env(self) -> dict[str, str]:
        return {**os.environ, "HOME": str(self.home), "GIT_CONFIG_NOSYSTEM": "1"}

    def run_memory(self, command: str, *arguments: str, author: str | None = "Julie Martin"):
        extra = ["--author", author] if command == "apply" and author else []
        result = subprocess.run(
            [sys.executable, "-I", str(MEMORY_SCRIPT), command,
             "--project-root", str(self.root), *arguments, *extra],
            capture_output=True, text=True, check=False, env=self.env(),
        )
        self.assertTrue(result.stdout, result.stderr)
        return result, json.loads(result.stdout)

    def init(self, *arguments: str) -> dict:
        result, output = self.run_memory("init-memory", "--confirmed", *arguments)
        self.assertEqual(result.returncode, 0, output)
        return output

    def plan(self, payload: dict, name: str = "plan.json") -> str:
        path = self.scratch / name
        path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        return str(path)

    def apply(self, payload: dict, *arguments: str, author: str | None = "Julie Martin") -> dict:
        result, output = self.run_memory(
            "apply", "--input", self.plan(payload), "--confirmed", *arguments, author=author
        )
        self.assertEqual(result.returncode, 0, output)
        return output

    def read(self, relative: str | Path) -> str:
        return (self.root / relative).read_text(encoding="utf-8")

    def snapshot(self) -> dict[str, bytes]:
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*")) if path.is_file()
        }


class InitializationTests(MemoryCase):
    def test_writes_require_confirmation_and_check_writes_nothing(self) -> None:
        result, output = self.run_memory("init-memory")
        self.assertEqual(result.returncode, 2)
        self.assertIn("confirmation", output["error"])
        result, output = self.run_memory("init-memory", "--check")
        self.assertEqual(result.returncode, 0)
        self.assertIn("memoire.md", output["diff"])
        self.assertEqual(list(self.root.iterdir()), [])

    def test_memory_block_imports_the_workspace_memory(self) -> None:
        self.init("--create-claude-md")
        self.assertIn("@.project-design/memory/memoire.md", self.read("CLAUDE.md"))
        legacy = Path(self.temporary.name) / "legacy"
        legacy.mkdir()
        (legacy / "_project-design").mkdir()
        result = subprocess.run(
            [sys.executable, "-I", str(MEMORY_SCRIPT), "init-memory", "--confirmed",
             "--create-claude-md", "--project-root", str(legacy)],
            capture_output=True, text=True, check=False, env=self.env(),
        )
        self.assertEqual(result.returncode, 0, result.stdout)
        text = (legacy / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("@_project-design/memory/memoire.md", text)
        self.assertTrue((legacy / "_project-design" / "memory" / "memoire.md").is_file())

    def test_project_without_instruction_files_needs_explicit_creation(self) -> None:
        output = self.init()
        self.assertTrue(output["blocks"]["CLAUDE.md"].startswith("missing_file"))
        self.assertFalse((self.root / "CLAUDE.md").exists())
        self.assertFalse((self.root / "AGENTS.md").exists())
        for name in ("memoire.md", "decisions.md"):
            self.assertTrue((self.root / MEMORY / name).is_file())
        self.assertTrue((self.root / MEMORY / "journal").is_dir())
        lock = json.loads(self.read(".project-design/plugin.lock"))
        self.assertEqual(lock, {"memory_format": 1, "minimum_plugin_version": PLUGIN_VERSION})

        output = self.init("--create-claude-md", "--create-agents-md")
        self.assertEqual(output["blocks"], {"AGENTS.md": "file_created", "CLAUDE.md": "file_created"})
        self.assertIn("@.project-design/memory/memoire.md", self.read("CLAUDE.md"))
        self.assertIn("lis `.project-design/memory/memoire.md`", self.read("AGENTS.md"))
        before = self.snapshot()
        output = self.init("--create-claude-md", "--create-agents-md")
        self.assertEqual(output["diff"], "")
        self.assertEqual(self.snapshot(), before)

    def test_existing_instruction_files_only_get_the_delimited_block(self) -> None:
        claude = "# Projet\n\n@docs/regles.md\n\nNe jamais livrer le vendredi.\n"
        agents = "# Agents\n\nUtiliser pnpm.\n"
        (self.root / "CLAUDE.md").write_text(claude, encoding="utf-8")
        (self.root / "AGENTS.md").write_text(agents, encoding="utf-8")
        output = self.init()
        self.assertEqual(output["blocks"], {"AGENTS.md": "block_added", "CLAUDE.md": "block_added"})
        for name, original in (("CLAUDE.md", claude), ("AGENTS.md", agents)):
            text = self.read(name)
            self.assertTrue(text.startswith(original))
            self.assertEqual(text.count("<!-- project-design:memory:start -->"), 1)
            self.assertTrue(text.endswith("<!-- project-design:memory:end -->\n"))
        before = self.snapshot()
        output = self.init()
        self.assertEqual(output["blocks"], {"AGENTS.md": "unchanged", "CLAUDE.md": "unchanged"})
        self.assertEqual(self.snapshot(), before)

    def previous_claude_block(self, workspace: str = ".project-design") -> str:
        current = project_memory.block_text("fr", "claude", workspace)
        text = current.replace(NATIVE_LINE["fr"] + "\n", OLD_NATIVE_FR)
        text = text.replace(VALIDATED_STEPS_LINE["fr"] + "\n", OLD_VALIDATED_FR)
        self.assertNotEqual(text, current)
        return text

    def test_new_block_lines_say_where_project_facts_live(self) -> None:
        for language in ("fr", "en"):
            text = project_memory.block_text(language, "claude")
            self.assertIn(NATIVE_LINE[language], text)
            self.assertIn(VALIDATED_STEPS_LINE[language], text)
        self.assertNotIn("Elle s'ajoute à ta mémoire native", project_memory.block_text("fr", "claude"))
        self.assertNotIn("sans la recopier", project_memory.block_text("fr", "claude"))
        self.assertNotIn("without copying it", project_memory.block_text("en", "claude"))

    def run_stdin(self, payload: dict, *arguments: str):
        result = subprocess.run(
            [sys.executable, "-I", str(MEMORY_SCRIPT), "apply", "--project-root", str(self.root),
             "--input", "-", "--confirmed", "--author", "Julie Martin", *arguments],
            input=json.dumps(payload, ensure_ascii=False), capture_output=True, text=True,
            check=False, env=self.env(),
        )
        self.assertTrue(result.stdout, result.stderr)
        return result, json.loads(result.stdout)

    def test_apply_reads_the_plan_from_stdin(self) -> None:
        self.init()
        result, output = self.run_stdin({
            "journal": [{"date": "2026-12-24", "request": "Étape validée.", "decisions": ["NEW-1 (créée)"]}],
            "decisions": [{"decision": "Garder le MVP.", "scope": "Canvas", "decider": "Client", "source": "Canvas §8"}],
        })
        self.assertEqual(result.returncode, 0, output)
        self.assertIn("DEC-001", self.read(MEMORY / "decisions.md"))
        self.assertIn("Étape validée.", self.read(MEMORY / "journal" / "2026-12-24-julie-martin.md"))
        self.assertEqual(list(self.scratch.iterdir()), [])

    def section_lines(self, name: str) -> list[str]:
        lines = self.read(MEMORY / "memoire.md").split("\n")
        start = lines.index(f"## {name}")
        end = next((n for n in range(start + 1, len(lines)) if lines[n].startswith("#")), len(lines))
        return [line for line in lines[start + 1:end] if line.strip()]

    def test_memory_add_inserts_a_line_at_the_end_of_its_section_and_changes_nothing_else(self) -> None:
        self.init()
        self.run_stdin({"memory_add": [{"section": "Acteurs", "line": "Julie pilote le projet."}]})
        before = self.read(MEMORY / "memoire.md")
        result, output = self.run_stdin({"memory_add": [{"section": "Acteurs", "line": "Marc valide les livrables."}]})
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output["memory_lines"], {"added": 1, "skipped": 0})
        after = self.read(MEMORY / "memoire.md")
        self.assertEqual(self.section_lines("Acteurs"), ["Julie pilote le projet.", "Marc valide les livrables."])
        self.assertEqual(after.replace("Marc valide les livrables.\n", "", 1), before)

    def test_memory_add_first_line_replaces_the_template_placeholder(self) -> None:
        self.init()
        self.assertEqual(self.section_lines("Vocabulaire"), ["À compléter."])
        self.run_stdin({"memory_add": [{"section": "Vocabulaire", "line": "EPIC : grand ensemble fonctionnel."}]})
        self.assertEqual(self.section_lines("Vocabulaire"), ["EPIC : grand ensemble fonctionnel."])

    def test_memory_add_skips_a_line_already_in_the_section(self) -> None:
        self.init()
        item = {"section": "Acteurs", "line": "Julie pilote le projet."}
        self.run_stdin({"memory_add": [item]})
        before = self.read(MEMORY / "memoire.md")
        result, output = self.run_stdin({"memory_add": [item]})
        self.assertEqual(output["memory_lines"], {"added": 0, "skipped": 1})
        self.assertEqual(self.read(MEMORY / "memoire.md"), before)

    def test_memory_add_refusals_write_nothing(self) -> None:
        self.init()
        before = self.snapshot()
        plans = [
            {"memory_add": [{"section": "Inconnue", "line": "Un fait."}]},
            {"memory_add": [{"section": "Acteurs", "line": "  "}]},
            {"memory_add": [{"section": "Acteurs", "line": "Deux\nlignes."}]},
            {"memory_add": [{"section": "Acteurs", "line": "Un fait."}], "memory_file": "m.md"},
            {"memory_text": "# Mémoire\n\nUn fait."},
            {"memory_add": [{"section": "Acteurs", "line": "Un fait."}, {"section": "Inconnue", "line": "X."}],
             "journal": [{"request": "R."}],
             "decisions": [{"decision": "D.", "scope": "S", "decider": "C", "source": "Src"}]},
        ]
        for plan in plans:
            result, output = self.run_stdin(plan)
            self.assertNotEqual(result.returncode, 0, plan)
            self.assertEqual(output["status"], "error")
            self.assertEqual(self.snapshot(), before, plan)
        result, output = self.run_stdin(plans[0])
        self.assertIn("Acteurs", output["error"])
        result, output = self.run_stdin(plans[4])
        self.assertIn("memory_text", output["error"])

    def test_memory_add_keeps_a_teammate_line_pulled_between_two_applies(self) -> None:
        self.init()
        self.run_stdin({"memory_add": [{"section": "Acteurs", "line": "Julie pilote le projet."}]})
        path = self.root / MEMORY / "memoire.md"
        path.write_text(path.read_text(encoding="utf-8").replace(
            "Julie pilote le projet.", "Julie pilote le projet.\nLéa est référente métier."), encoding="utf-8")
        self.run_stdin({"memory_add": [{"section": "Vocabulaire", "line": "MVP : premier périmètre livré."}]})
        self.assertEqual(self.section_lines("Acteurs"), ["Julie pilote le projet.", "Léa est référente métier."])
        self.assertEqual(self.section_lines("Vocabulaire"), ["MVP : premier périmètre livré."])

    def test_memory_add_writes_apostrophes_backticks_and_dollars_exactly(self) -> None:
        self.init()
        line = "L'équipe note `a.docx` et le budget de 5 $HOME \"Démo\" tel quel."
        self.run_stdin({"memory_add": [{"section": "Projet", "line": line}]})
        self.assertIn(line, self.read(MEMORY / "memoire.md").split("\n"))

    def test_apply_from_stdin_refuses_a_relative_memory_file(self) -> None:
        self.init()
        result, output = self.run_stdin({"memory_file": "m.md"})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("absolute", output["error"])

    def test_two_validated_steps_the_same_day_append_to_the_same_journal_file(self) -> None:
        self.init()
        for request in ("Première étape validée.", "Seconde étape validée."):
            self.apply({"journal": [{"date": "2026-12-24", "request": request}]})
        files = list((self.root / MEMORY / "journal").iterdir())
        self.assertEqual([path.name for path in files], ["2026-12-24-julie-martin.md"])
        body = files[0].read_text(encoding="utf-8")
        self.assertIn("Première étape validée.", body)
        self.assertIn("Seconde étape validée.", body)
        self.assertLess(body.index("Première"), body.index("Seconde"))

    def test_previous_plugin_block_is_outdated_and_replaced_on_agreement(self) -> None:
        (self.root / "CLAUDE.md").write_text("Intro.\n" + self.previous_claude_block() + "Fin.\n", encoding="utf-8")
        self.init()
        result, output = self.run_memory("check-memory")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "outdated")
        output = self.init("--replace-blocks")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "block_replaced")
        text = self.read("CLAUDE.md")
        self.assertIn(NATIVE_LINE["fr"], text)
        self.assertTrue(text.startswith("Intro.\n"))
        self.assertTrue(text.endswith("Fin.\n"))
        result, output = self.run_memory("check-memory")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "current")

    def test_replacing_an_outdated_block_keeps_its_own_language(self) -> None:
        self.init()  # French memory
        english_old = project_memory.block_text("en", "claude").replace(
            NATIVE_LINE["en"] + "\n",
            "- It complements your native memory, which keeps personal preferences and workstation-specific information.\n"
            "- Shared project information goes into the project memory; the native memory may point to it without copying it.\n",
        ).replace(VALIDATED_STEPS_LINE["en"] + "\n",
                  "- The project memory changes only after the user validates it, with the `project-memory` skill.\n")
        self.assertIn(english_old, project_memory.recognised_block_texts("en", "claude"))
        (self.root / "CLAUDE.md").write_text(english_old, encoding="utf-8")
        result, output = self.run_memory("check-memory")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "outdated")
        output = self.init("--replace-blocks")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "block_replaced")
        self.assertEqual(self.read("CLAUDE.md"), project_memory.block_text("en", "claude"))

    def test_a_current_block_in_the_other_language_is_current_and_left_alone(self) -> None:
        self.init()  # French memory
        english = project_memory.block_text("en", "claude")
        (self.root / "CLAUDE.md").write_text(english, encoding="utf-8")
        result, output = self.run_memory("check-memory")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "current")
        output = self.init("--replace-blocks")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "unchanged")
        self.assertEqual(self.read("CLAUDE.md"), english)

    def test_previous_french_block_on_a_project_with_memory_is_replaced_in_french(self) -> None:
        self.init()
        (self.root / "CLAUDE.md").write_text(self.previous_claude_block(), encoding="utf-8")
        result, output = self.run_memory("check-memory")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "outdated")
        self.init("--replace-blocks")
        self.assertEqual(self.read("CLAUDE.md"), project_memory.block_text("fr", "claude"))

    def test_outdated_block_without_replace_blocks_is_left_and_reported(self) -> None:
        (self.root / "CLAUDE.md").write_text(self.previous_claude_block(), encoding="utf-8")
        before = self.snapshot()["CLAUDE.md"]
        output = self.init()
        self.assertEqual(output["blocks"]["CLAUDE.md"], "outdated: rerun with --replace-blocks after agreement")
        self.assertEqual(self.snapshot()["CLAUDE.md"], before)

    def test_legacy_workspace_previous_block_is_outdated_too(self) -> None:
        legacy = self.previous_claude_block("_project-design")
        self.assertIn("@_project-design/memory/memoire.md", legacy)
        self.assertIn(legacy, project_memory.previous_block_texts("fr", "claude", ".project-design"))
        (self.root / "CLAUDE.md").write_text(legacy, encoding="utf-8")
        self.init()
        result, output = self.run_memory("check-memory")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "outdated")

    def test_hand_edited_block_is_never_overwritten_even_with_replace_blocks(self) -> None:
        edited = self.previous_claude_block().replace("fait foi", "prime")
        (self.root / "CLAUDE.md").write_text("Intro.\n" + edited + "Fin.\n", encoding="utf-8")
        before = self.read("CLAUDE.md")
        for arguments in ((), ("--replace-blocks",)):
            output = self.init(*arguments)
            self.assertEqual(output["blocks"]["CLAUDE.md"], "modified_by_hand: left as is")
            self.assertEqual(self.read("CLAUDE.md"), before)

    def test_init_memory_with_malformed_markers_reports_and_creates_memory(self) -> None:
        broken = "Intro.\n<!-- project-design:memory:start -->\nx\n<!-- project-design:memory:start -->\n"
        (self.root / "CLAUDE.md").write_text(broken, encoding="utf-8")
        before = (self.root / "CLAUDE.md").read_bytes()
        for arguments in (("--check",), ()):
            output = self.init(*arguments, "--create-agents-md")
            self.assertEqual(output["blocks"]["CLAUDE.md"], "malformed: left as is")
            self.assertEqual(output["blocks"]["AGENTS.md"], "file_created")
        self.assertTrue((self.root / ".project-design/memory/memoire.md").exists())
        self.assertTrue((self.root / ".project-design/memory/decisions.md").exists())
        self.assertEqual((self.root / "CLAUDE.md").read_bytes(), before)

    def test_current_block_edited_by_hand_is_reported_not_overwritten(self) -> None:
        (self.root / "CLAUDE.md").write_text("Intro.\n", encoding="utf-8")
        self.init()
        edited = self.read("CLAUDE.md").replace("fait foi", "fait toujours foi")
        (self.root / "CLAUDE.md").write_text(edited + "Fin.\n", encoding="utf-8")
        output = self.init("--replace-blocks")
        self.assertEqual(output["blocks"]["CLAUDE.md"], "modified_by_hand: left as is")
        self.assertIn("fait toujours foi", self.read("CLAUDE.md"))

    def test_existing_memory_files_are_never_overwritten(self) -> None:
        self.init()
        (self.root / MEMORY / "memoire.md").write_text("# Mémoire du projet\n\nÉcrit.\n", encoding="utf-8")
        self.init()
        self.assertIn("Écrit.", self.read(MEMORY / "memoire.md"))

    def test_english_templates(self) -> None:
        self.init("--language", "en", "--create-claude-md")
        self.assertIn("# Project memory", self.read(MEMORY / "memoire.md"))
        self.assertIn("| ID | Date | Decision |", self.read(MEMORY / "decisions.md"))
        self.assertIn("## Project memory (project-design)", self.read("CLAUDE.md"))

    def test_recorded_files_hold_no_workstation_data(self) -> None:
        self.init("--create-claude-md", "--create-agents-md")
        self.apply({"journal": [{"request": "Initialiser la mémoire.", "files": ["CLAUDE.md"]}]})
        for name, content in self.snapshot().items():
            text = content.decode("utf-8")
            self.assertNotIn(str(self.root), text, name)
            self.assertNotIn(str(self.home), text, name)
            self.assertNotIn("@example", text, name)


class DecisionTests(MemoryCase):
    def setUp(self) -> None:
        super().setUp()
        self.init()

    def decisions(self) -> list[list[str]]:
        rows = []
        for line in self.read(MEMORY / "decisions.md").splitlines():
            if line.startswith("| DEC-"):
                rows.append([cell.strip() for cell in line.strip()[1:-1].split("|")])
        return rows

    def test_new_decisions_get_sequential_identifiers(self) -> None:
        output = self.apply({"decisions": [
            {"decision": "Héberger chez le client.", "scope": "Projet", "decider": "Comité", "source": "Réunion du 2026-12-10", "date": "2026-12-10"},
            {"decision": "Livrer en deux lots.", "scope": "Planning", "decider": "Sponsor", "source": "Demande"},
        ]})
        self.assertEqual(output["decisions_created"], {"NEW-1": "DEC-001", "NEW-2": "DEC-002"})
        rows = self.decisions()
        self.assertEqual([row[0] for row in rows], ["DEC-001", "DEC-002"])
        self.assertEqual(rows[0][1:], ["2026-12-10", "Héberger chez le client.", "Projet", "Comité", "Réunion du 2026-12-10", "active", ""])

    def test_superseded_decision_keeps_its_row_and_links_to_the_new_one(self) -> None:
        self.apply({"decisions": [{"decision": "Base PostgreSQL.", "scope": "Technique", "decider": "DSI", "source": "CCTP"}]})
        self.apply({
            "decisions": [{"decision": "Base Oracle.", "scope": "Technique", "decider": "DSI", "source": "Réunion", "supersedes": "DEC-001"}],
            "journal": [{"request": "Changer de base.", "result": "Décision prise.", "decisions": ["NEW-1 (créée)", "DEC-001 (remplacée)"]}],
        })
        rows = self.decisions()
        self.assertEqual(rows[0][0], "DEC-001")
        self.assertEqual(rows[0][2], "Base PostgreSQL.")
        self.assertEqual(rows[0][6:], ["remplacée", "DEC-002"])
        self.assertEqual(rows[1][6:], ["active", ""])
        journal = next((self.root / MEMORY / "journal").iterdir()).read_text(encoding="utf-8")
        self.assertIn("- Décisions : DEC-002 (créée), DEC-001 (remplacée)", journal)
        _, report = self.run_memory("check-memory")
        self.assertEqual(report["decisions"]["link_problems"], [])

    def test_status_changes_and_refusals(self) -> None:
        self.apply({"decisions": [
            {"decision": "A.", "scope": "S", "decider": "D", "source": "X"},
            {"decision": "B.", "scope": "S", "decider": "D", "source": "X"},
        ]})
        self.apply({"status_changes": [{"id": "DEC-001", "status": "abandoned"}]})
        self.assertEqual(self.decisions()[0][6], "abandonnée")
        before = self.read(MEMORY / "decisions.md")
        for payload in (
            {"status_changes": [{"id": "DEC-001", "status": "superseded", "by": "DEC-002"}]},
            {"status_changes": [{"id": "DEC-009", "status": "abandoned"}]},
            {"decisions": [{"decision": "C.", "scope": "S", "decider": "D"}]},
            {"status_changes": [{"id": "DEC-002", "status": "superseded", "by": "DEC-002"}]},
        ):
            with self.subTest(payload=payload):
                result, output = self.run_memory("apply", "--input", self.plan(payload), "--confirmed")
                self.assertEqual(result.returncode, 2, output)
                self.assertEqual(self.read(MEMORY / "decisions.md"), before)

    def test_unchanged_rows_keep_their_exact_text(self) -> None:
        self.apply({"decisions": [{"decision": "A.", "scope": "S", "decider": "D", "source": "X"}]})
        path = self.root / MEMORY / "decisions.md"
        hand = path.read_text(encoding="utf-8").replace("| DEC-001 |", "|DEC-001 |")
        path.write_text(hand, encoding="utf-8")
        self.apply({"decisions": [{"decision": "B.", "scope": "S", "decider": "D", "source": "X"}]})
        self.assertIn("|DEC-001 |", self.read(MEMORY / "decisions.md"))

    def test_duplicated_identifiers_after_a_merge_are_detected_and_renumbered(self) -> None:
        self.apply({"decisions": [{"decision": "A.", "scope": "S", "decider": "D", "source": "X"}]})
        path = self.root / MEMORY / "decisions.md"
        path.write_text(
            path.read_text(encoding="utf-8")
            + "| DEC-001 | 2026-12-16 | Autre branche. | S | D | X | active |  |\n",
            encoding="utf-8",
        )
        _, report = self.run_memory("check-memory")
        self.assertEqual(report["decisions"]["duplicates"], ["DEC-001"])
        result, _ = self.run_memory("apply", "--input", self.plan({"status_changes": [{"id": "DEC-001", "status": "abandoned"}]}), "--confirmed")
        self.assertEqual(result.returncode, 2)
        result, output = self.run_memory("renumber-decision", "--id", "DEC-001", "--occurrence", "2", "--confirmed")
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output["renumbered"], {"from": "DEC-001", "to": "DEC-002"})
        self.assertEqual([row[0] for row in self.decisions()], ["DEC-001", "DEC-002"])
        self.assertEqual(self.decisions()[1][2], "Autre branche.")


class JournalTests(MemoryCase):
    def setUp(self) -> None:
        super().setUp()
        self.init()

    def test_two_authors_on_the_same_day_write_two_files(self) -> None:
        entry = {"journal": [{"date": "2026-12-16", "time": "09:30", "request": "Relire le Canvas."}]}
        self.apply(entry, author="Julie Martin")
        self.apply(entry, author="Éric Dupont-Léger")
        names = sorted(path.name for path in (self.root / MEMORY / "journal").iterdir())
        self.assertEqual(names, ["2026-12-16-eric-dupont-leger.md", "2026-12-16-julie-martin.md"])

    def test_author_comes_from_git_and_never_from_an_email(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, env=self.env())
        subprocess.run(["git", "-C", str(self.root), "config", "user.name", "Ana Lima"], check=True, env=self.env())
        self.apply({"journal": [{"date": "2026-12-16", "request": "Demande."}]}, author=None)
        self.assertTrue((self.root / MEMORY / "journal" / "2026-12-16-ana-lima.md").is_file())
        result, output = self.run_memory(
            "apply", "--input", self.plan({"journal": [{"request": "R."}]}), "--confirmed",
            author="ana@example.com",
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("e-mail", output["error"])

    def test_entries_are_appended_at_the_end_only(self) -> None:
        self.apply({"journal": [{"date": "2026-12-16", "time": "09:00", "request": "Première demande.", "result": ["Fait A.", "Fait B."], "files": [".project-design/project-canvas.md"]}]})
        path = self.root / MEMORY / "journal" / "2026-12-16-julie-martin.md"
        first = path.read_text(encoding="utf-8")
        self.assertTrue(first.startswith("# Journal du 2026-12-16 — julie-martin\n"))
        self.assertIn("- Résultat :\n  - Fait A.\n  - Fait B.\n", first)
        self.assertIn("- Fichiers : `.project-design/project-canvas.md`", first)
        self.apply({"journal": [{"date": "2026-12-16", "time": "08:00", "request": "Seconde demande."}]})
        second = path.read_text(encoding="utf-8")
        self.assertTrue(second.startswith(first))
        self.assertTrue(second.rstrip().endswith("Seconde demande."))

    def test_invalid_journal_entries_are_refused(self) -> None:
        for entry in ({"result": "Sans demande."}, {"request": "R.", "humeur": "x"}, {"request": "R.", "date": "16/12/2026"}):
            with self.subTest(entry=entry):
                result, _ = self.run_memory("apply", "--input", self.plan({"journal": [entry]}), "--confirmed")
                self.assertEqual(result.returncode, 2)

    def test_unknown_decision_reference_is_reported(self) -> None:
        output = self.apply({"journal": [{"request": "R.", "decisions": ["DEC-042"]}]})
        self.assertEqual(output["unknown_decision_references"], ["DEC-042"])


class MemoryContentTests(MemoryCase):
    def setUp(self) -> None:
        super().setUp()
        self.init()

    def test_memory_replacement_shows_a_diff_before_writing(self) -> None:
        replacement = self.scratch / "memoire.md"
        replacement.write_text("# Mémoire du projet\n\n## Projet\n\nRefonte du portail.\n", encoding="utf-8")
        before = self.read(MEMORY / "memoire.md")
        result, output = self.run_memory("apply", "--input", self.plan({"memory_file": str(replacement)}), "--check")
        self.assertEqual(result.returncode, 0)
        self.assertIn("+Refonte du portail.", output["diff"])
        self.assertEqual(self.read(MEMORY / "memoire.md"), before)
        self.apply({"memory_file": "memoire.md"})
        self.assertIn("Refonte du portail.", self.read(MEMORY / "memoire.md"))

    def test_size_threshold_suggests_consolidation(self) -> None:
        replacement = self.scratch / "long.md"
        replacement.write_text("# Mémoire du projet\n" + "Une phrase.\n" * 210, encoding="utf-8")
        output = self.apply({"memory_file": str(replacement)})
        self.assertTrue(output["memory_size"]["consolidation_suggested"])
        _, report = self.run_memory("check-memory")
        self.assertTrue(any("consolidate-memory" in warning for warning in report["warnings"]))


class LockTests(MemoryCase):
    def run_workflow(self, *arguments: str) -> dict:
        result = subprocess.run(
            [sys.executable, "-I", str(WORKFLOW_SCRIPT), *arguments, "--project-root", str(self.root)],
            capture_output=True, text=True, check=False, env=self.env(),
        )
        return json.loads(result.stdout)

    def write_lock(self, lock: dict) -> None:
        (self.root / ".project-design" / "plugin.lock").write_text(json.dumps(lock), encoding="utf-8")

    def test_workflow_status_reports_missing_memory_then_outdated_plugin(self) -> None:
        output = self.run_workflow("start", "--confirmed")
        self.assertTrue(any("project memory is not initialized" in item for item in output["warnings"]))
        self.init()
        self.assertEqual(self.run_workflow("status")["warnings"], [])
        self.write_lock({"memory_format": 1, "minimum_plugin_version": "9.0.0"})
        warnings = self.run_workflow("status")["warnings"]
        self.assertTrue(any("requires at least 9.0.0" in item for item in warnings))

    def test_newer_memory_format_blocks_writes(self) -> None:
        self.init()
        self.write_lock({"memory_format": 2, "minimum_plugin_version": "0.8.0"})
        result, output = self.run_memory("apply", "--input", self.plan({"journal": [{"request": "R."}]}), "--confirmed")
        self.assertEqual(result.returncode, 2)
        self.assertIn("newer format", output["error"])

    def test_pin_raises_but_never_lowers_the_minimum(self) -> None:
        self.init()
        self.write_lock({"memory_format": 1, "minimum_plugin_version": "0.7.0"})
        result, _ = self.run_memory("pin-plugin-version", "--confirmed")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(self.read(".project-design/plugin.lock"))["minimum_plugin_version"], PLUGIN_VERSION)
        result, output = self.run_memory("pin-plugin-version", "--confirmed")
        self.assertEqual(result.returncode, 2)
        self.assertIn("never lowered", output["error"])


class RecoveryTests(MemoryCase):
    """A project created before 0.8.0 recovers its hand-made memory."""

    def legacy_project(self) -> None:
        (self.root / "docs").mkdir()
        (self.root / "docs" / "memoire-projet.md").write_text(
            "# Mémoire\n\nLe client s'appelle Démo.\n", encoding="utf-8"
        )
        (self.root / "JOURNAL.md").write_text(
            "# Journal\n\n## 2026-11-20\n\nCadrage lancé.\n\n## 2026-11-21\n\nCanvas validé.\n",
            encoding="utf-8",
        )
        (self.root / "CLAUDE.md").write_text(
            "# Projet\n\n@docs/memoire-projet.md\n@~/.claude/notes-perso.md\n", encoding="utf-8"
        )
        (self.root / ".project-design").mkdir()
        (self.root / ".project-design" / "project-canvas.md").write_text("# Canvas\n", encoding="utf-8")

    def test_scan_finds_imported_memory_and_single_journal(self) -> None:
        self.legacy_project()
        _, output = self.run_memory("scan-legacy")
        self.assertFalse(output["memory_initialized"])
        files = {item["path"]: item for item in output["legacy_files"]}
        self.assertEqual(files["docs/memoire-projet.md"]["cleanup"], {"file": "CLAUDE.md", "line": "3", "import": "@docs/memoire-projet.md"})
        self.assertEqual(files["JOURNAL.md"]["kind"], "journal")
        self.assertEqual(files["JOURNAL.md"]["dated_headings"], 2)
        self.assertEqual(output["external_imports_not_read"][0]["import"], "@~/.claude/notes-perso.md")
        self.assertEqual(output["project_artefacts"], [".project-design/project-canvas.md"])

    def test_recovery_imports_selected_content_and_deletes_nothing(self) -> None:
        self.legacy_project()
        before = {name: self.read(name) for name in ("CLAUDE.md", "JOURNAL.md", "docs/memoire-projet.md")}
        self.init()
        self.apply({"journal": [
            {"date": "2026-11-20", "time": "00:00", "author": "import", "request": "Reprise du journal : cadrage lancé."},
            {"date": "2026-11-21", "time": "00:00", "author": "import", "request": "Reprise du journal : Canvas validé."},
        ]})
        journal = sorted(path.name for path in (self.root / MEMORY / "journal").iterdir())
        self.assertEqual(journal, ["2026-11-20-import.md", "2026-11-21-import.md"])
        self.assertEqual(self.read("JOURNAL.md"), before["JOURNAL.md"])
        self.assertEqual(self.read("docs/memoire-projet.md"), before["docs/memoire-projet.md"])
        claude = self.read("CLAUDE.md")
        self.assertTrue(claude.startswith(before["CLAUDE.md"]))
        self.assertIn("@docs/memoire-projet.md", claude)
        _, output = self.run_memory("scan-legacy")
        self.assertTrue(output["memory_initialized"])
        self.assertIn("docs/memoire-projet.md", {item["path"] for item in output["legacy_files"]})


class OnboardingTests(MemoryCase):
    def test_onboard_summarizes_memory_decisions_journal_and_git(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, env=self.env())
        self.init("--create-claude-md")
        for day in ("2026-12-01", "2026-12-02", "2026-12-03"):
            self.apply({"journal": [{"date": day, "request": f"Travail du {day}."}]})
        self.apply({"decisions": [
            {"decision": f"Décision {index}.", "scope": "S", "decider": "D", "source": "X"}
            for index in range(1, 13)
        ]})
        result, output = self.run_memory("onboard", "--days", "2", "--decisions", "3")
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual([item["id"] for item in output["recent_decisions"]], ["DEC-010", "DEC-011", "DEC-012"])
        self.assertEqual({item["date"] for item in output["recent_journal"]}, {"2026-12-02", "2026-12-03"})
        self.assertEqual(output["memory_file"], ".project-design/memory/memoire.md")
        self.assertTrue(output["git"]["available"])
        self.assertIn(".project-design/memory/", " ".join(output["git"]["memory_changes"]) + ".project-design/memory/")
        self.assertEqual(output["plugin_version"], PLUGIN_VERSION)


if __name__ == "__main__":
    unittest.main()
