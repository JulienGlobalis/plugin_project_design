from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"
sys.path.insert(0, str(SCRIPTS))

import project_status  # noqa: E402

CANVAS_HEADER = """# Project Canvas — Démo

| Propriété | Valeur |
|---|---|
| Titre | Project Canvas |
| Sous-titre | Démo |
| Version | {version} |
| Date de la version | {date} |

**Documents de référence**

| Document | Description du document | Date |
|---|---|---|
| Cahier des charges Démo | Besoins | 01/12/2026 |

**Versions successives**

| Version | Date de livraison | Commentaire |
|---|---|---|
{history}

"""
NO_VERSION = ("Aucune version transmise", "Aucune version transmise", "| Aucune version transmise | — | — |")
DELIVERED = ("1.0", "10/12/2026", "| 1.0 | 10/12/2026 | Première version |")

QUESTIONS = """## 9. Questions

| N° | Application | Module | Question | Réponses apportées |
|---|---|---|---|---|
| 1 | Démo | Accueil | Qui valide ? | Le directeur |
| 2 | Démo | Accueil | Quel délai ? |  |
| 3 | Démo | Stocks | Quel seuil ? |  |
"""


def canvas_text(header=NO_VERSION, body=QUESTIONS) -> str:
    return CANVAS_HEADER.format(version=header[0], date=header[1], history=header[2]) + body


def snapshot_tree(root: Path) -> dict:
    return {str(path.relative_to(root)): (path.read_bytes() if path.is_file() else None)
            for path in sorted(root.rglob("*"))}


class ProjectStatusTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name).resolve()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def init_project(self) -> None:
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPTS / "workflow.py"), "start", "--project-root", str(self.root),
             "--confirmed"], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)

    def work(self, name: str, text: str) -> None:
        (self.root / ".project-design" / f"{name}.md").write_text(text, encoding="utf-8")

    def set_state(self, **changes) -> None:
        path = self.root / ".project-design" / "project-design-state.json"
        state = json.loads(path.read_text(encoding="utf-8"))
        for key, value in changes.items():
            group, _, field = key.partition(".")
            if field:
                state[group][field] = value
            else:
                state[group] = value
        path.write_text(json.dumps(state), encoding="utf-8")

    # --- welcome ---

    def test_welcome_on_an_empty_folder_writes_nothing(self):
        before = snapshot_tree(self.root)
        result = project_status.welcome_check(self.root)
        self.assertEqual(result["action"], "welcome")
        self.assertEqual(result["layout"], "none")
        self.assertIsNone(result["reason"])
        self.assertEqual(result["existing_folders"], [])
        self.assertEqual(snapshot_tree(self.root), before)

    def test_welcome_reports_non_empty_sources_and_documents_but_ignores_system_files(self):
        (self.root / "sources").mkdir()
        (self.root / "sources" / "cahier.pdf").write_bytes(b"x")
        (self.root / "documents").mkdir()
        (self.root / "documents" / ".DS_Store").write_bytes(b"x")
        self.assertEqual(project_status.welcome_check(self.root)["existing_folders"], ["sources"])

    def test_welcome_routes_existing_and_legacy_projects(self):
        (self.root / ".project-design").mkdir()
        self.assertEqual(project_status.welcome_check(self.root)["action"], "resume")
        (self.root / "_project-design").mkdir()
        self.assertEqual(project_status.welcome_check(self.root)["action"], "migrate")
        (self.root / ".project-design").rmdir()
        result = project_status.welcome_check(self.root)
        self.assertEqual((result["action"], result["layout"]), ("migrate", "legacy"))

    def test_welcome_refuses_home_and_root(self):
        for target in (Path.home(), Path(Path.home().anchor)):
            result = project_status.welcome_check(target)
            self.assertEqual(result["action"], "refuse")
            self.assertEqual(result["reason"], "not a valid target")

    def test_welcome_reports_instruction_files(self):
        (self.root / "CLAUDE.md").write_text("# Notes\n", encoding="utf-8")
        self.assertEqual(project_status.welcome_check(self.root)["instruction_files"],
                         {"CLAUDE.md": True, "AGENTS.md": False})

    def cli(self, command: str, *arguments: str, cwd: Path | None = None, home: Path | None = None) -> dict:
        import os
        env = {**os.environ, **({"HOME": str(home)} if home else {})}
        result = subprocess.run([sys.executable, "-I", str(SCRIPTS / "project_status.py"), command, *arguments],
                                capture_output=True, text=True, check=False, cwd=cwd, env=env)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def test_welcome_in_a_subfolder_of_an_existing_project_resumes_that_project(self):
        self.init_project()
        inside = self.root / "sources" / "init"
        inside.mkdir(parents=True, exist_ok=True)
        (inside / "cahier.txt").write_text("x", encoding="utf-8")
        result = project_status.welcome_check(inside)
        self.assertEqual(result["action"], "resume")
        self.assertEqual(result["project_root"], str(self.root))
        self.assertEqual(project_status.welcome_check(self.root)["project_root"], str(self.root))

    def test_welcome_in_a_subfolder_of_a_legacy_project_proposes_the_migration(self):
        (self.root / "_project-design").mkdir()
        inside = self.root / "_sources" / "docs"
        inside.mkdir(parents=True)
        result = project_status.welcome_check(inside)
        self.assertEqual((result["action"], result["project_root"]), ("migrate", str(self.root)))

    def test_the_cli_without_project_root_resolves_the_project_from_a_subfolder(self):
        self.init_project()
        inside = self.root / "sources" / "init"
        inside.mkdir(parents=True, exist_ok=True)
        self.assertEqual(self.cli("welcome", cwd=inside)["action"], "resume")
        self.assertEqual(self.cli("status", cwd=inside)["layout"], "current")

    def test_a_refused_folder_is_never_looked_into(self):
        home = self.root / "home"
        (home / ".claude").mkdir(parents=True)
        (home / ".claude" / "CLAUDE.md").write_text("perso\n", encoding="utf-8")
        (home / ".claude" / "sources").mkdir()
        (home / ".claude" / "sources" / "a.txt").write_text("x", encoding="utf-8")
        for target in (home, home / ".claude"):
            result = self.cli("welcome", "--project-root", str(target), home=home)
            self.assertEqual(result["action"], "refuse")
            self.assertIsNone(result["layout"])
            self.assertEqual(result["instruction_files"], {})
            self.assertEqual(result["existing_folders"], [])
            status = self.cli("status", "--project-root", str(target), home=home)
            self.assertEqual(status["next"]["reason"], "not-a-valid-target")
            self.assertIsNone(status["layout"])

    def test_a_sources_folder_holding_only_hidden_files_is_not_listed(self):
        (self.root / "sources").mkdir()
        (self.root / "sources" / ".gitkeep").write_text("", encoding="utf-8")
        self.assertEqual(project_status.welcome_check(self.root)["existing_folders"], [])

    # --- status ---

    def test_status_on_an_empty_folder_recommends_initialization(self):
        result = project_status.project_status(self.root)
        self.assertEqual(result["layout"], "none")
        self.assertEqual(result["next"]["skill"], "project-design")
        self.assertEqual(result["next"]["reason"], "not-initialized")

    def test_status_on_a_legacy_project_recommends_migration(self):
        (self.root / "_project-design").mkdir()
        self.assertEqual(project_status.project_status(self.root)["next"]["reason"], "migration")

    def test_status_recommends_framing_without_canvas(self):
        self.init_project()
        result = project_status.project_status(self.root)
        self.assertEqual(result["next"]["skill"], "project-framing")
        self.assertEqual(result["next"]["reason"], "no-canvas")
        self.assertFalse(result["facts"]["canvas"]["exists"])

    def test_status_counts_open_canvas_questions_and_keeps_framing(self):
        self.init_project()
        self.work("project-canvas", canvas_text())
        result = project_status.project_status(self.root)
        self.assertEqual(result["facts"]["canvas"]["questions_open"], 2)
        self.assertIs(result["facts"]["canvas"]["approved"], False)
        self.assertEqual(result["next"]["skill"], "project-framing")
        self.assertEqual(result["next"]["reason"], "canvas-not-approved")
        self.assertIn("canvas.questions_open=2", result["next"]["because"])
        self.assertIn("canvas.approved=false", result["next"]["because"])

    def test_status_after_approval_recommends_functional_design(self):
        self.init_project()
        self.work("project-canvas", canvas_text(DELIVERED))
        self.set_state(**{"framing.canvas_approved": True, "canvas_freeze": {"frozen": True, "decided_at": "x"}})
        result = project_status.project_status(self.root)
        self.assertIs(result["facts"]["canvas"]["approved"], True)
        self.assertIs(result["facts"]["canvas"]["frozen"], True)
        self.assertEqual((result["next"]["skill"], result["next"]["reason"]),
                         ("functional-design", "no-functional-design"))

    def test_status_reads_a_delivered_version_as_approval(self):
        self.init_project()
        self.work("project-canvas", canvas_text(DELIVERED))
        self.assertIs(project_status.project_status(self.root)["facts"]["canvas"]["approved"], True)

    def approved_project(self) -> None:
        self.init_project()
        self.work("project-canvas", canvas_text(DELIVERED))
        self.set_state(**{"framing.canvas_approved": True})

    def test_status_reads_drafting_in_progress(self):
        self.approved_project()
        self.work("functional-design",
                  "# Conception fonctionnelle — Démo\n\n## Contrôles de l'artefact\n\n"
                  "- Étape en cours : 2.2 Processus globaux — rédigés : PRC-001\n"
                  "- Points en attente : Aucun\n\n"
                  "## 2.2 Processus globaux\n\n### PRC-002\n\nÀ rédiger\n\n### PRC-003\n\nÀ rédiger\n")
        result = project_status.project_status(self.root)
        fd = result["facts"]["functional_design"]
        self.assertEqual(fd["to_draft"], 2)
        self.assertTrue(fd["step"].startswith("2.2 Processus globaux"))
        self.assertIs(fd["pending_points"], False)
        self.assertEqual(result["next"]["reason"], "drafting-in-progress")

    def test_status_reads_english_labels_and_pending_points(self):
        self.approved_project()
        self.work("functional-design",
                  "# Functional Design — Demo\n\n- Current step: 3. Details\n"
                  "- Pending points:\n  - US-001 awaiting a decision\n\n### US-002\n\nTo be drafted\n")
        fd = project_status.project_status(self.root)["facts"]["functional_design"]
        self.assertEqual((fd["step"], fd["to_draft"], fd["pending_points"]), ("3. Details", 1, True))

    def test_status_pending_points_absent_label_is_none(self):
        self.approved_project()
        self.work("functional-design", "# Conception fonctionnelle — Démo\n")
        fd = project_status.project_status(self.root)["facts"]["functional_design"]
        self.assertIsNone(fd["pending_points"])
        self.assertEqual(project_status.project_status(self.root)["next"]["reason"], "no-backlog")

    def test_status_reads_backlog_takeover(self):
        self.approved_project()
        self.work("functional-design", "# Conception fonctionnelle — Démo\n")
        self.work("product-backlog", "# Product Backlog — Démo\n\n| ID | EPIC |\n|---|---|\n| EPIC-001 | Accueil |\n")
        result = project_status.project_status(self.root)
        self.assertIs(result["facts"]["backlog"]["managed"], False)
        self.assertEqual((result["next"]["skill"], result["next"]["reason"]),
                         ("product-backlog", "backlog-seeded"))
        self.work("product-backlog", "# Product Backlog — Démo\n\nGéré par `product-backlog`\n")
        result = project_status.project_status(self.root)
        self.assertIs(result["facts"]["backlog"]["managed"], True)
        self.assertEqual(result["next"]["reason"], "backlog-managed")

    def test_status_lists_document_and_source_gaps_in_others(self):
        self.approved_project()
        self.work("functional-design", "# Conception fonctionnelle — Démo\n")
        docs = self.root / "documents" / "functional-design"
        docs.mkdir(parents=True)
        (docs / "functional-design.md").write_text("# Conception fonctionnelle — Démo\n", encoding="utf-8")
        subprocess.run([sys.executable, "-I", str(SCRIPTS / "document_state.py"), "record", "--project-root",
                        str(self.root), "--deliverable", "functional-design"], check=True, capture_output=True)
        self.work("functional-design", "# Conception fonctionnelle — Démo\n\nChangé\n")
        (self.root / "sources" / "init").mkdir(parents=True, exist_ok=True)
        (self.root / "sources" / "init" / "cahier.txt").write_text("x", encoding="utf-8")
        result = project_status.project_status(self.root)
        reasons = [item["reason"] for item in result["others"]]
        self.assertIn("documents-stale", reasons)
        self.assertLessEqual(len(result["others"]), 2)
        stale = next(item for item in result["others"] if item["reason"] == "documents-stale")
        self.assertEqual(stale["skill"], "functional-design")
        self.assertFalse([item for item in result["others"] if item["skill"].startswith("document-")])
        self.assertEqual(result["facts"]["documents"]["stale"], ["documents/functional-design/functional-design.md"])
        self.assertEqual(result["facts"]["sources"]["unindexed"], 1)

    def test_status_names_the_owner_of_an_edited_document(self):
        self.approved_project()
        self.work("functional-design", "# Conception fonctionnelle — Démo\n")
        docs = self.root / "documents" / "functional-design"
        docs.mkdir(parents=True)
        document = docs / "functional-design.md"
        document.write_text("# Conception fonctionnelle — Démo\n", encoding="utf-8")
        subprocess.run([sys.executable, "-I", str(SCRIPTS / "document_state.py"), "record", "--project-root",
                        str(self.root), "--deliverable", "functional-design"], check=True, capture_output=True)
        document.write_text("# Conception fonctionnelle — Démo\n\nÀ la main\n", encoding="utf-8")
        result = project_status.project_status(self.root)
        edited = next(item for item in result["others"] if item["reason"] == "documents-edited")
        self.assertEqual(edited["skill"], "functional-design")

    def test_status_on_half_built_project_never_raises(self):
        self.init_project()
        self.work("project-canvas", "# Project Canvas\n\nSans section 9\n")
        (self.root / ".project-design" / "documents.json").write_text("not json", encoding="utf-8")
        (self.root / ".project-design" / "project-design-state.json").write_text("{", encoding="utf-8")
        result = project_status.project_status(self.root)
        self.assertIsNone(result["facts"]["canvas"]["questions_open"])
        self.assertIsNone(result["facts"]["canvas"]["frozen"])
        self.assertIsNone(result["facts"]["canvas"]["approved"])
        self.assertIsNone(result["facts"]["documents"])
        self.assertEqual(result["next"]["skill"], "project-framing")

    def test_status_without_state_file_still_recommends(self):
        (self.root / ".project-design").mkdir()
        self.work("project-canvas", canvas_text(DELIVERED))
        result = project_status.project_status(self.root)
        self.assertIs(result["facts"]["canvas"]["approved"], True)
        self.assertEqual(result["next"]["reason"], "no-functional-design")

    def test_status_survives_a_failing_fact_builder(self):
        fallbacks = {
            "canvas_facts": ("canvas", {"exists": True, "approved": None, "frozen": None, "questions_open": None}),
            "functional_design_facts": ("functional_design", {"exists": True, "to_draft": None, "step": None,
                                                              "pending_points": None}),
            "backlog_facts": ("backlog", {"exists": False, "managed": None, "values_pending": None}),
            "document_facts": ("documents", None),
            "source_facts": ("sources", None),
            "memory_facts": ("memory", None),
        }
        self.approved_project()
        self.work("functional-design", "# Conception fonctionnelle — Démo\n")
        for name, (group, fallback) in fallbacks.items():
            with self.subTest(builder=name):
                with mock.patch.object(project_status, name, side_effect=OSError("denied")):
                    result = project_status.project_status(self.root)
                self.assertIsInstance(result["next"]["skill"], str)
                self.assertEqual(result["facts"][group], fallback)

    def test_a_canvas_builder_that_raises_never_reads_as_no_canvas(self):
        self.approved_project()
        with mock.patch.object(project_status, "canvas_facts", side_effect=OSError("denied")):
            result = project_status.project_status(self.root)
        self.assertIs(result["facts"]["canvas"]["exists"], True)
        self.assertNotEqual(result["next"]["reason"], "no-canvas")

    def test_a_design_finished_with_an_earlier_release_reads_as_finished(self):
        self.approved_project()
        lines = {
            "- Étape en cours : 3. Spécifications détaillées, par module — rédigés et relus : tous les modules de 2.1 ; suivant : aucun": None,
            "- Current step: 3. Detailed specifications, by module — drafted and reviewed: all modules of 2.1; next: none": None,
            "- Étape en cours : 3. Spécifications détaillées — rédigés : Accueil ; suivant : Licences : prise de licence":
                "3. Spécifications détaillées — rédigés : Accueil ; suivant : Licences : prise de licence",
        }
        for line, expected in lines.items():
            with self.subTest(line=line):
                self.work("functional-design", f"# Conception fonctionnelle — Démo\n\n{line}\n")
                fd = project_status.project_status(self.root)["facts"]["functional_design"]
                self.assertEqual(fd["step"], expected)

    def test_a_leftover_step_is_ignored_once_product_backlog_manages_the_backlog(self):
        self.approved_project()
        self.work("functional-design", "# Conception fonctionnelle — Démo\n\n"
                  "- Étape en cours : 2.2 Processus globaux — rédigés : PRC-001\n")
        self.work("product-backlog", "# Product Backlog — Démo\n\nGéré par `product-backlog`\n")
        result = project_status.project_status(self.root)
        self.assertEqual(result["facts"]["functional_design"]["to_draft"], 0)
        self.assertEqual((result["next"]["skill"], result["next"]["reason"]),
                         ("product-backlog", "backlog-managed"))

    def test_other_options_never_name_a_document_skill_nor_repeat_the_recommendation(self):
        self.approved_project()
        self.work("functional-design", "# Conception fonctionnelle — Démo\n")
        (self.root / "sources" / "init").mkdir(parents=True, exist_ok=True)
        (self.root / "sources" / "init" / "cahier.txt").write_text("x", encoding="utf-8")
        result = project_status.project_status(self.root)
        unindexed = [item for item in result["others"] if item["reason"] == "sources-unindexed"]
        self.assertEqual([item["skill"] for item in unindexed], ["project-design"])
        self.assertTrue(all(not item["skill"].startswith("document-") for item in result["others"]))
        self.assertNotIn(result["next"]["skill"], [item["skill"] for item in unindexed])

    def test_a_stale_canvas_document_is_offered_through_project_framing(self):
        self.approved_project()
        docs = self.root / "documents" / "project-canvas"
        docs.mkdir(parents=True)
        (docs / "project-canvas.md").write_text(canvas_text(DELIVERED), encoding="utf-8")
        subprocess.run([sys.executable, "-I", str(SCRIPTS / "document_state.py"), "record", "--project-root",
                        str(self.root), "--deliverable", "project-canvas"], check=True, capture_output=True)
        self.work("project-canvas", canvas_text(DELIVERED) + "\nChangé\n")
        result = project_status.project_status(self.root)
        stale = next(item for item in result["others"] if item["reason"] == "documents-stale")
        self.assertEqual(stale["skill"], "project-framing")

    def test_an_outdated_memory_block_is_offered_on_a_project_that_has_a_memory(self):
        self.approved_project()
        self.work("functional-design", "# Conception fonctionnelle — Démo\n")
        subprocess.run([sys.executable, "-I", str(SCRIPTS / "project_memory.py"), "init-memory", "--project-root",
                        str(self.root), "--confirmed", "--create-claude-md"], check=True, capture_output=True)
        before = project_status.project_status(self.root)
        self.assertNotIn("memory-block-outdated", [item["reason"] for item in before["others"]])
        sys.path.insert(0, str(SCRIPTS))
        import project_memory
        current = project_memory.block_text("fr", "claude")
        old = current.replace(
            "- Les faits du projet partagés avec l'équipe vivent dans cette mémoire du dépôt ; ta mémoire locale de Claude Code ou de Codex continue de fonctionner comme d'habitude.\n",
            "- Elle s'ajoute à ta mémoire native, qui garde les préférences personnelles et les informations propres au poste.\n"
            "- Une information de projet partagée va dans la mémoire de projet ; la mémoire native peut y renvoyer, sans la recopier.\n",
        ).replace(
            "- La mémoire de projet se tient à jour aux étapes validées : le journal est noté seul, les décisions et faits à retenir sont enregistrés avec l'accord de l'étape ; un fait appris en conversation attend la prochaine étape validée.\n",
            "- La mémoire de projet ne change qu'après validation de l'utilisateur, avec le skill `project-memory`.\n")
        self.assertNotEqual(old, current)
        (self.root / "CLAUDE.md").write_text(old, encoding="utf-8")
        result = project_status.project_status(self.root)
        entry = next(item for item in result["others"] if item["reason"] == "memory-block-outdated")
        self.assertEqual(entry["skill"], "project-memory")
        self.assertTrue(entry["because"])
        self.assertEqual(result["facts"]["memory"]["blocks"]["CLAUDE.md"], "outdated")
        workflow = subprocess.run([sys.executable, "-I", str(SCRIPTS / "workflow.py"), "status",
                                   "--project-root", str(self.root)], capture_output=True, text=True, check=True)
        warnings = json.loads(workflow.stdout)["warnings"]
        self.assertTrue(any("CLAUDE.md" in item and "earlier plugin version" in item for item in warnings), warnings)
        self.assertTrue(any("CLAUDE.md" in item and "init-memory --replace-blocks --check" in item
                            for item in warnings), warnings)
        (self.root / "CLAUDE.md").write_text(old.replace("fait foi", "prime"), encoding="utf-8")
        warnings = json.loads(subprocess.run([sys.executable, "-I", str(SCRIPTS / "workflow.py"), "status",
                                              "--project-root", str(self.root)], capture_output=True, text=True,
                                             check=True).stdout)["warnings"]
        self.assertTrue(any("edited by hand" in item and "CLAUDE.md" in item for item in warnings), warnings)

    def test_status_reads_a_finished_step_as_done(self):
        self.approved_project()
        for label in ("Étape en cours : aucune", "Current step: none", "Étape en cours : terminée",
                      "étape en cours : —", "Étape en cours : **Aucune**."):
            with self.subTest(label=label):
                self.work("functional-design", f"# Conception fonctionnelle — Démo\n\n- {label}\n")
                result = project_status.project_status(self.root)
                self.assertIsNone(result["facts"]["functional_design"]["step"])
                self.assertEqual(result["next"]["reason"], "no-backlog")

    def test_to_draft_counts_only_placeholders(self):
        self.approved_project()
        counted = ["À rédiger", "*À rédiger*", "- À rédiger.", "_To be drafted_",
                   "## 2.3 Règles globales — À rédiger", "### US-001 (À rédiger)", "| US-001 | À rédiger |"]
        ignored = ["| 10/03/2026 | PRC-001 | Création | Première rédaction de la partie « À rédiger » 2.2 | Acceptée |",
                   "Les parties « À rédiger » sont rédigées une par une."]
        for line in counted:
            with self.subTest(counted=line):
                self.work("functional-design", f"# Conception fonctionnelle — Démo\n\n{line}\n")
                self.assertEqual(project_status.project_status(self.root)["facts"]["functional_design"]["to_draft"], 1)
        for line in ignored:
            with self.subTest(ignored=line):
                self.work("functional-design", f"# Conception fonctionnelle — Démo\n\n{line}\n")
                self.assertEqual(project_status.project_status(self.root)["facts"]["functional_design"]["to_draft"], 0)

    def test_status_reads_the_memory_facts(self):
        self.init_project()
        memory = project_status.project_status(self.root)["facts"]["memory"]
        self.assertIs(memory["initialized"], False)

    def test_status_and_welcome_write_nothing(self):
        self.approved_project()
        self.work("functional-design", "# Conception fonctionnelle — Démo\n")
        before = snapshot_tree(self.root)
        project_status.project_status(self.root)
        project_status.welcome_check(self.root)
        self.assertEqual(snapshot_tree(self.root), before)

    # --- CLI ---

    def run_cli(self, command: str, root: Path):
        return subprocess.run([sys.executable, "-I", str(SCRIPTS / "project_status.py"), command,
                               "--project-root", str(root)], capture_output=True, text=True, check=False)

    def test_cli_prints_one_json_object(self):
        self.init_project()
        result = self.run_cli("status", self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["next"]["skill"], "project-framing")
        welcome = self.run_cli("welcome", self.root)
        self.assertEqual(json.loads(welcome.stdout)["action"], "resume")

    def test_cli_error_exits_two(self):
        result = self.run_cli("status", self.root / "missing")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "error")


if __name__ == "__main__":
    unittest.main()
