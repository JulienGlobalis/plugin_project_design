from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPT = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts/workflow.py"


class WorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def run_cli(self, command: str, *arguments: str) -> tuple[subprocess.CompletedProcess[str], dict]:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), command, "--project-root", str(self.root), *arguments],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertTrue(result.stdout, result.stderr)
        return result, json.loads(result.stdout)

    def start(self) -> dict:
        result, output = self.run_cli("start", "--confirmed")
        self.assertEqual(result.returncode, 0, result.stderr)
        return output

    def advance_to_iterations(self, output_format: str = "none") -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        self.run_cli("set-delivery", "--formats", output_format)
        self.run_cli("confirm-inputs", "--description-provided")

    def open_question_batch(self, questions: int) -> dict:
        self.run_cli("open-iteration")
        result, output = self.run_cli(
            "present-questions", "--questions-asked", str(questions)
        )
        self.assertEqual(result.returncode, 0)
        return output

    def complete_answered_iteration(self, questions: int, ready: bool = False) -> dict:
        self.open_question_batch(questions)
        self.run_cli("record-answers", "--answers-received", str(questions))
        self.run_cli("close-question-batch")
        arguments = ("--ready-for-review",) if ready else ()
        return self.run_cli("complete-iteration", *arguments)[1]

    def state_file(self) -> Path:
        return self.root / ".project-design" / "project-design-state.json"

    def test_start_requires_confirmation_and_creates_nothing(self) -> None:
        result, output = self.run_cli("start")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(output["status"], "error")
        self.assertFalse((self.root / ".project-design").exists())

    def test_start_creates_the_three_source_folders(self) -> None:
        output = self.start()
        self.assertTrue(self.state_file().is_file())
        self.assertTrue((self.root / "documents").is_dir())
        for name in ("init", "meeting", "other"):
            self.assertTrue((self.root / "sources" / name).is_dir())
        self.assertEqual(output["sources_layout"], "missing")
        self.assertNotIn("sources_layout", output["state"])

    def test_start_refuses_non_empty_folders_without_agreement(self) -> None:
        for relative in ("sources/readme.txt", "documents/x.md"):
            with self.subTest(relative=relative):
                self.tearDown()  # clean the previous folder before starting from a fresh one
                self.setUp()
                target = self.root / relative
                target.parent.mkdir()
                target.write_text("x", encoding="utf-8")
                result, output = self.run_cli("start", "--confirmed")
                self.assertEqual(result.returncode, 2)
                self.assertIn(relative.split("/")[0] + "/", output["error"])
                self.assertIn("--use-existing", output["error"])
                self.assertFalse((self.root / ".project-design").exists())
                self.assertFalse((self.root / "sources" / "init").exists())
                self.tearDown()

    def test_agreed_unorganized_sources_wait_for_the_question(self) -> None:
        (self.root / "sources").mkdir()
        (self.root / "sources" / "cctp.pdf").write_text("x", encoding="utf-8")
        result, output = self.run_cli("start", "--confirmed", "--use-existing")
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output["sources_layout"], "legacy")
        self.assertFalse((self.root / "sources" / "init").exists())

    def test_start_in_a_legacy_project_without_state_keeps_the_old_names(self) -> None:
        (self.root / "_project-design" / "memory").mkdir(parents=True)
        output = self.start()
        self.assertTrue((self.root / "_project-design" / "project-design-state.json").is_file())
        self.assertTrue((self.root / "_sources").is_dir())
        self.assertIsNone(output["sources_layout"])
        for name in (".project-design", "sources", "documents"):
            self.assertFalse((self.root / name).exists())

    def test_awaiting_sources_asks_for_the_initial_documents(self) -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        _, output = self.run_cli("set-delivery", "--formats", "none")
        text = output["next_action"]
        for expected in (
            "sources/init",
            "source_intake.py copy-in --to init --confirmed",
            "Never recreate a file that exists only in the conversation",
            "sync-sources",
        ):
            self.assertIn(expected, text)
        legacy = self.root.parent / (self.root.name + "-legacy")
        legacy.mkdir()
        try:
            (legacy / "_project-design").mkdir()
            run = lambda *a: json.loads(subprocess.run(
                [sys.executable, str(SCRIPT), *a, "--project-root", str(legacy)],
                check=False, capture_output=True, text=True).stdout)
            run("start", "--confirmed")
            run("select-stage", "--stage", "project-framing")
            old = run("set-delivery", "--formats", "none")["next_action"]
            self.assertNotIn("source_intake.py", old)
            self.assertIn("never write, move, rename, or delete anything in it", old)
        finally:
            shutil.rmtree(legacy)

    def test_canvas_approval_stores_a_relative_path(self) -> None:
        self.advance_to_iterations()
        self.complete_answered_iteration(1, ready=True)
        (self.root / ".project-design" / "project-canvas.md").write_text("# C\n", encoding="utf-8")
        _, output = self.run_cli("approve-canvas", "--confirmed")
        self.assertEqual(
            output["state"]["framing"]["canvas_path"], ".project-design/project-canvas.md"
        )

    def test_start_creates_v5_state_and_is_resumable(self) -> None:
        first = self.start()
        second = self.start()
        self.assertEqual(first["state"]["schema_version"], 5)
        self.assertEqual(second["state"]["created_at"], first["state"]["created_at"])
        self.assertTrue(self.state_file().is_file())

    def test_legacy_project_is_resumed_with_the_old_names(self) -> None:
        (self.root / "_project-design").mkdir()
        self.advance_to_iterations()
        legacy_state = self.root / "_project-design" / "project-design-state.json"
        self.assertTrue(legacy_state.is_file())
        for command in (("status",), ("start", "--confirmed")):
            result, output = self.run_cli(*command)
            self.assertEqual(result.returncode, 0, output)
            self.assertEqual(output["phase"], "framing_iterations")
            self.assertEqual(output["state"]["source_workspace"]["path"], "_sources")
            self.assertEqual(
                output["state"]["delivery"]["markdown_path"], "_project-design/project-canvas.md"
            )
        self.assertFalse((self.root / ".project-design").exists())
        self.assertFalse((self.root / "sources").exists())
        self.assertFalse((self.root / "documents").exists())

    def test_word_delivery_lives_in_the_canvas_document_folder(self) -> None:
        self.advance_to_iterations("docx")
        self.complete_answered_iteration(1, ready=True)
        (self.root / ".project-design" / "project-canvas.md").write_text("# C\n", encoding="utf-8")
        self.run_cli("approve-canvas", "--confirmed")
        wrong = self.root / "documents" / "c.docx"
        self.write_docx(wrong)
        result, _ = self.run_cli("complete-document", "--document-file", str(wrong))
        self.assertEqual(result.returncode, 2)
        good = self.root / "documents" / "project-canvas" / "c.docx"
        self.write_docx(good)
        result, output = self.run_cli("complete-document", "--document-file", str(good))
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output["state"]["document"]["file"], "documents/project-canvas/c.docx")

    def test_start_creates_centralized_source_workspace(self) -> None:
        output = self.start()
        self.assertEqual(
            output["state"]["source_workspace"],
            {"mode": "centralized", "path": "sources", "gitignored": False},
        )
        self.assertEqual(
            sorted(entry.name for entry in (self.root / "sources").iterdir()),
            ["init", "meeting", "other"],
        )
        self.assertFalse((self.root / ".gitignore").exists())

    def write_v3_state(self, phase: str, mode: str | None) -> None:
        state = self.start()["state"]
        state["schema_version"] = 3
        state["phase"] = phase
        state["source_workspace"] = {
            "mode": mode, "path": "sources" if mode == "centralized" else None,
            "gitignored": mode == "centralized",
        }
        self.state_file().write_text(json.dumps(state), encoding="utf-8")

    def test_v3_source_strategy_phase_migrates_to_centralized_source_collection(self) -> None:
        self.write_v3_state("awaiting_source_strategy", None)
        shutil.rmtree(self.root / "sources")
        _, output = self.run_cli("status")
        self.assertEqual(output["state"]["schema_version"], 5)
        self.assertEqual(output["phase"], "awaiting_sources")
        self.assertEqual(output["state"]["source_workspace"]["mode"], "centralized")
        self.assertTrue((self.root / "sources").is_dir())
        events = [item["event"] for item in output["state"]["history"]]
        self.assertEqual(events.count("workflow_state_migrated_to_v4"), 1)

    def test_v3_external_state_with_existing_sources_is_realigned(self) -> None:
        self.write_v3_state("framing_iterations", "external")
        _, output = self.run_cli("status")
        self.assertEqual(output["phase"], "framing_iterations")
        self.assertEqual(
            output["state"]["source_workspace"],
            {"mode": "centralized", "path": "sources", "gitignored": False},
        )

    def test_v3_external_state_without_sources_stays_external(self) -> None:
        self.write_v3_state("framing_iterations", "external")
        shutil.rmtree(self.root / "sources")
        _, output = self.run_cli("status")
        self.assertEqual(output["state"]["source_workspace"]["mode"], "external")
        self.assertFalse((self.root / "sources").exists())

    def test_v1_state_migrates_through_every_schema_without_losing_history(self) -> None:
        initial = self.start()["state"]
        initial["schema_version"] = 1
        initial["phase"] = "awaiting_sources"
        initial.pop("source_workspace")
        self.state_file().write_text(json.dumps(initial), encoding="utf-8")
        result, output = self.run_cli("status")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(output["state"]["schema_version"], 5)
        self.assertEqual(output["phase"], "awaiting_sources")
        self.assertEqual(output["state"]["source_workspace"]["mode"], "centralized")
        events = [item["event"] for item in output["state"]["history"]]
        self.assertEqual(events.count("workflow_state_migrated_to_v2"), 1)
        self.assertEqual(events.count("workflow_state_migrated_to_v3"), 1)
        self.assertEqual(events.count("workflow_state_migrated_to_v4"), 1)
        self.assertEqual(events.count("workflow_state_migrated_to_v5"), 1)
        self.assertEqual(output["state"]["history"][0]["event"], "workflow_started")

    def test_state_records_no_absolute_project_root(self) -> None:
        state = self.start()["state"]
        self.assertNotIn("project_root", state)
        self.assertNotIn(str(self.root), self.state_file().read_text(encoding="utf-8"))

    def test_state_created_on_one_workstation_runs_from_another_path(self) -> None:
        self.advance_to_iterations()
        with tempfile.TemporaryDirectory() as other:
            moved = Path(other) / "clone"
            shutil.copytree(self.root, moved)
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "open-iteration", "--project-root", str(moved)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(json.loads(result.stdout)["phase"], "framing_iteration_preparation")

    def test_project_root_defaults_to_the_folder_holding_project_design(self) -> None:
        self.start()
        nested = self.root / "docs" / "notes"
        nested.mkdir(parents=True)
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "status"],
            cwd=nested, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(json.loads(result.stdout)["phase"], "awaiting_stage")

    def test_v4_state_from_another_workstation_migrates_to_portable_v5(self) -> None:
        self.advance_to_iterations("docx")
        self.complete_answered_iteration(1, ready=True)
        (self.root / ".project-design" / "project-canvas.md").write_text("# C\n", encoding="utf-8")
        self.run_cli("approve-canvas", "--confirmed")
        document = self.root / "documents" / "project-canvas" / "project-canvas.docx"
        self.write_docx(document)
        state = self.run_cli("complete-document", "--document-file", str(document))[1]["state"]
        self.assertEqual(state["document"]["file"], "documents/project-canvas/project-canvas.docx")
        state["schema_version"] = 4
        state["project_root"] = "/Users/someone-else/projet"
        state["document"]["file"] = "/Users/someone-else/projet/documents/project-canvas/project-canvas.docx"
        self.state_file().write_text(json.dumps(state), encoding="utf-8")
        result, output = self.run_cli("status")
        self.assertEqual(result.returncode, 0, output)
        migrated = output["state"]
        self.assertEqual(migrated["schema_version"], 5)
        self.assertNotIn("project_root", migrated)
        self.assertEqual(migrated["document"]["file"], "documents/project-canvas/project-canvas.docx")
        self.assertNotIn("someone-else", self.state_file().read_text(encoding="utf-8"))

    def test_older_local_template_missing_is_still_warned(self) -> None:
        self.advance_to_iterations()
        state = json.loads(self.state_file().read_text(encoding="utf-8"))
        state["delivery"].update(
            additional_format="docx", template_mode="local",
            template_reference="modeles/canvas.dotx",
        )
        self.state_file().write_text(json.dumps(state), encoding="utf-8")
        _, output = self.run_cli("status")
        self.assertTrue(any("template is missing" in item for item in output["warnings"]))

    def test_v2_ambiguous_framing_state_migrates_cautiously_and_idempotently(self) -> None:
        initial = self.start()["state"]
        initial["schema_version"] = 2
        initial["phase"] = "framing_iterations"
        initial["stage"] = "project-framing"
        initial["delivery"].update(
            {"additional_format": "docx", "template_mode": "default"}
        )
        initial["source_workspace"] = {
            "mode": "external", "path": None, "gitignored": False
        }
        initial["framing"] = {
            "iterations": [{"number": 1, "questions_asked": 4, "answers_received": 2}],
            "canvas_approved": False,
        }
        self.state_file().write_text(json.dumps(initial), encoding="utf-8")
        shutil.rmtree(self.root / "sources")
        _, first = self.run_cli("status")
        _, second = self.run_cli("status")
        self.assertEqual(first["phase"], "framing_recovery")
        recovery = first["state"]["framing"]["recovery"]
        self.assertIsNone(recovery["questions_pending"])
        self.assertIsNone(recovery["questions_deferred"])
        self.assertEqual(first["state"]["stage"], "project-framing")
        self.assertEqual(first["state"]["delivery"]["additional_format"], "docx")
        self.assertEqual(first["state"]["source_workspace"]["mode"], "external")
        self.assertEqual(first["state"]["framing"]["iterations"][0]["number"], 1)
        self.assertEqual(
            first["state"]["history"], second["state"]["history"]
        )

    def test_legacy_recovery_requires_explicit_choice(self) -> None:
        initial = self.start()["state"]
        initial["schema_version"] = 2
        initial["phase"] = "framing_iterations"
        self.state_file().write_text(json.dumps(initial), encoding="utf-8")
        self.run_cli("status")
        result, output = self.run_cli(
            "resolve-framing-recovery", "--mode", "pending-questions",
            "--questions-asked", "5"
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("explicit recovery", output["error"])
        _, recovered = self.run_cli(
            "resolve-framing-recovery", "--mode", "pending-questions",
            "--questions-asked", "5", "--confirmed"
        )
        self.assertEqual(recovered["phase"], "awaiting_framing_answers")
        self.assertEqual(
            recovered["state"]["framing"]["active_iteration"]["questions_pending"], 5
        )

    def test_steps_cannot_be_skipped(self) -> None:
        self.start()
        result, output = self.run_cli("set-delivery", "--formats", "none")
        self.assertEqual(result.returncode, 2)
        self.assertIn("requires phase awaiting_delivery", output["error"])

    def test_unsupported_guided_stage_is_rejected(self) -> None:
        self.start()
        result, output = self.run_cli("select-stage", "--stage", "functional-design")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not supported by the guided workflow", output["error"])

    def test_formats_value_is_validated(self) -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        for value in ("pdf", "none,docx", "", "docx,pdf"):
            with self.subTest(value=value):
                result, output = self.run_cli("set-delivery", "--formats", value)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(output["status"], "error")
        _, status = self.run_cli("status")
        self.assertEqual(status["phase"], "awaiting_delivery")

    def test_formats_order_and_spaces_are_tolerated(self) -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        result, _ = self.run_cli("set-delivery", "--formats", "google-docs, docx")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            self.canvas_formats(), ["markdown", "docx", "google-docs"]
        )

    def canvas_formats(self) -> list[str] | None:
        registry = json.loads(
            (self.root / ".project-design" / "documents.json").read_text(encoding="utf-8")
        )
        return registry["documents"]["project-canvas"]["formats"]

    def approve(self) -> dict:
        self.complete_answered_iteration(1, ready=True)
        (self.root / ".project-design" / "project-canvas.md").write_text(
            "# Project Canvas\n", encoding="utf-8"
        )
        return self.run_cli("approve-canvas", "--confirmed")[1]

    def test_set_delivery_records_the_canvas_formats_in_the_registry(self) -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        result, output = self.run_cli("set-delivery", "--formats", "docx,google-docs")
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output["phase"], "awaiting_sources")
        self.assertIsNone(output["state"]["delivery"]["template_mode"])
        self.assertIsNone(output["state"]["delivery"]["additional_format"])
        self.assertEqual(self.canvas_formats(), ["markdown", "docx", "google-docs"])

    def test_markdown_only_goes_straight_to_complete(self) -> None:
        self.advance_to_iterations("none")
        self.assertEqual(self.canvas_formats(), ["markdown"])
        self.assertEqual(self.approve()["phase"], "complete")

    def test_both_formats_need_both_documents(self) -> None:
        self.advance_to_iterations("docx,google-docs")
        self.assertEqual(self.approve()["phase"], "awaiting_document")
        document = self.root / "documents" / "project-canvas" / "project-canvas.docx"
        self.write_docx(document)
        result, output = self.run_cli("complete-document", "--document-file", str(document))
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output["phase"], "awaiting_document")
        self.assertEqual(
            output["state"]["document"]["file"], "documents/project-canvas/project-canvas.docx"
        )
        result, output = self.run_cli(
            "complete-document", "--document-url", "https://docs.google.com/document/d/x"
        )
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output["phase"], "complete")
        self.assertEqual(output["state"]["document"]["url"], "https://docs.google.com/document/d/x")
        events = [item["event"] for item in output["state"]["history"]]
        self.assertEqual(events.count("document_delivered"), 1)

    def test_a_document_for_a_format_not_chosen_is_refused(self) -> None:
        self.advance_to_iterations("docx")
        self.approve()
        before = self.state_file().read_bytes()
        result, output = self.run_cli(
            "complete-document", "--document-url", "https://docs.google.com/document/d/x"
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(output["status"], "error")
        self.assertEqual(self.state_file().read_bytes(), before)

    def test_older_word_choice_keeps_its_template(self) -> None:
        self.advance_to_iterations("none")
        (self.root / ".project-design" / "documents.json").unlink()
        state = json.loads(self.state_file().read_text(encoding="utf-8"))
        state["delivery"].update(
            additional_format="docx", template_mode="local",
            template_reference="modeles/canvas.dotx",
        )
        self.state_file().write_text(json.dumps(state), encoding="utf-8")
        _, status = self.run_cli("status")
        warnings = status["warnings"]
        self.assertTrue(any("template is missing" in item for item in warnings))
        self.assertEqual(self.approve()["phase"], "awaiting_document")
        document = self.root / "documents" / "project-canvas" / "project-canvas.docx"
        self.write_docx(document)
        result, output = self.run_cli("complete-document", "--document-file", str(document))
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output["phase"], "complete")
        self.assertEqual(output["state"]["delivery"]["additional_format"], "docx")
        self.assertEqual(output["state"]["delivery"]["template_mode"], "local")
        self.assertEqual(output["state"]["delivery"]["template_reference"], "modeles/canvas.dotx")
        self.assertEqual(output["warnings"], warnings)

    def test_template_options_are_gone(self) -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        for options in (
            # `--formats` is given, so only the removed option can make the call fail.
            ("--formats", "docx", "--additional-format", "docx"),
            ("--formats", "docx", "--template-mode", "default"),
            ("--formats", "docx", "--template-reference", "x.dotx"),
        ):
            with self.subTest(options=options):
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), "set-delivery", "--project-root",
                     str(self.root), *options],
                    check=False, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 2)
                self.assertIn(f"unrecognized arguments: {options[2]}", result.stderr)
        _, status = self.run_cli("status")
        self.assertEqual(status["phase"], "awaiting_delivery")

    def test_delivery_next_action_announces_the_markdown_and_no_template(self) -> None:
        self.start()
        _, output = self.run_cli("select-stage", "--stage", "project-framing")
        text = output["next_action"]
        self.assertIn(
            "Le Markdown est toujours produit. Présentation neutre pour l'instant : "
            "tu pourras plus tard fournir ton propre modèle.", text,
        )
        self.assertIn("Never ask for a template", text)
        self.assertIn("none, Word, Google Docs or both", text)

    def test_awaiting_document_next_action_covers_each_format(self) -> None:
        self.advance_to_iterations("docx")
        text = self.approve()["next_action"]
        self.assertIn("each recorded format besides the Markdown", text)

    def test_awaiting_document_next_action_records_each_member_then_completes(self) -> None:
        self.advance_to_iterations("docx")
        text = self.approve()["next_action"]
        self.assertIn("document_state.py record", text)
        self.assertIn("workflow.py complete-document", text)
        self.assertLess(text.index("document_state.py record"), text.index("workflow.py complete-document"))
        self.assertNotIn("record each one with complete-document", text)

    def test_awaiting_document_next_action_of_a_legacy_project_records_no_member(self) -> None:
        (self.root / "_project-design").mkdir()
        self.advance_to_iterations("docx")
        self.complete_answered_iteration(1, ready=True)
        (self.root / "_project-design" / "project-canvas.md").write_text("# C\n", encoding="utf-8")
        _, output = self.run_cli("approve-canvas", "--confirmed")
        self.assertEqual(output["phase"], "awaiting_document")
        self.assertIn("workflow.py complete-document", output["next_action"])
        self.assertNotIn("document_state.py record", output["next_action"])

    def test_project_not_migrated_keeps_one_format(self) -> None:
        (self.root / "_project-design" / "memory").mkdir(parents=True)
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        result, output = self.run_cli("set-delivery", "--formats", "docx,google-docs")
        self.assertEqual(result.returncode, 2)
        self.assertIn("2.0.0 layout", output["error"])
        result, output = self.run_cli("set-delivery", "--formats", "docx")
        self.assertEqual(result.returncode, 0, output)
        self.assertEqual(output["state"]["delivery"]["additional_format"], "docx")
        self.assertIsNone(output["state"]["delivery"]["template_mode"])
        self.assertFalse((self.root / ".project-design").exists())
        self.assertFalse((self.root / "_project-design" / "documents.json").exists())

    def test_inputs_are_required(self) -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        self.run_cli("set-delivery", "--formats", "none")
        result, output = self.run_cli("confirm-inputs")
        self.assertEqual(result.returncode, 2)
        self.assertIn("description", output["error"])

    def test_delivery_leads_directly_to_source_collection(self) -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        _, delivery = self.run_cli("set-delivery", "--formats", "none")
        self.assertEqual(delivery["phase"], "awaiting_sources")
        self.assertIn("sources/init", delivery["next_action"])
        self.assertIn("set-source-strategy --mode external", delivery["next_action"])
        result, output = self.run_cli("confirm-inputs", "--description-provided")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(output["phase"], "framing_iterations")

    def test_external_opt_out_is_optional_and_keeps_sources(self) -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        self.run_cli("set-delivery", "--formats", "none")
        result, output = self.run_cli("set-source-strategy", "--mode", "external")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(output["phase"], "awaiting_sources")
        self.assertEqual(output["state"]["source_workspace"]["mode"], "external")
        self.assertTrue((self.root / "sources").is_dir())
        _, resumed = self.run_cli("start", "--confirmed")
        self.assertEqual(resumed["state"]["source_workspace"]["mode"], "external")

    def test_reenabling_centralized_sources_requires_confirmation(self) -> None:
        self.start()
        self.run_cli("select-stage", "--stage", "project-framing")
        self.run_cli("set-delivery", "--formats", "none")
        self.run_cli("set-source-strategy", "--mode", "external")
        result, output = self.run_cli("set-source-strategy", "--mode", "centralized")
        self.assertEqual(result.returncode, 2)
        self.assertIn("explicit confirmation", output["error"])
        _, accepted = self.run_cli(
            "set-source-strategy", "--mode", "centralized", "--confirmed"
        )
        self.assertEqual(accepted["state"]["source_workspace"]["mode"], "centralized")

    def test_present_questions_accepts_more_than_three(self) -> None:
        self.advance_to_iterations()
        output = self.open_question_batch(7)
        iteration = output["state"]["framing"]["active_iteration"]
        self.assertEqual(output["phase"], "awaiting_framing_answers")
        self.assertEqual(iteration["questions_asked"], 7)
        self.assertEqual(iteration["questions_pending"], 7)

    def test_status_resumes_existing_batch_without_recording_an_iteration(self) -> None:
        self.advance_to_iterations()
        self.open_question_batch(5)
        before = json.loads(self.state_file().read_text(encoding="utf-8"))
        _, output = self.run_cli("status")
        after = json.loads(self.state_file().read_text(encoding="utf-8"))
        self.assertIn("Questions section", output["next_action"])
        self.assertIn("without inventing new ones", output["next_action"])
        self.assertEqual(output["phase"], "awaiting_framing_answers")
        self.assertEqual(len(output["state"]["framing"]["iterations"]), 0)
        self.assertEqual(before, after)

    def test_partial_answers_keep_only_remaining_count_pending(self) -> None:
        self.advance_to_iterations()
        self.open_question_batch(6)
        _, output = self.run_cli("record-answers", "--answers-received", "2")
        iteration = output["state"]["framing"]["active_iteration"]
        self.assertEqual(output["phase"], "awaiting_framing_answers")
        self.assertEqual(iteration["answers_received"], 2)
        self.assertEqual(iteration["questions_pending"], 4)
        self.assertIn("4 pending", output["next_action"])

    def test_partial_and_complete_explicit_deferral(self) -> None:
        self.advance_to_iterations()
        self.open_question_batch(5)
        self.run_cli("record-answers", "--answers-received", "2")
        _, partial = self.run_cli(
            "defer-questions", "--questions-deferred", "1", "--confirmed"
        )
        self.assertEqual(
            partial["state"]["framing"]["active_iteration"]["questions_pending"], 2
        )
        _, complete = self.run_cli(
            "defer-questions", "--questions-deferred", "2", "--confirmed"
        )
        iteration = complete["state"]["framing"]["active_iteration"]
        self.assertEqual(iteration["questions_deferred"], 3)
        self.assertEqual(iteration["questions_pending"], 0)

    def test_deferral_requires_explicit_confirmation(self) -> None:
        self.advance_to_iterations()
        self.open_question_batch(2)
        result, output = self.run_cli("defer-questions", "--questions-deferred", "2")
        self.assertEqual(result.returncode, 2)
        self.assertIn("explicit user deferral", output["error"])
        _, status = self.run_cli("status")
        iteration = status["state"]["framing"]["active_iteration"]
        self.assertEqual(iteration["questions_pending"], 2)
        self.assertEqual(iteration["questions_deferred"], 0)

    def test_technical_transition_cannot_close_or_defer_pending_questions(self) -> None:
        self.advance_to_iterations()
        self.open_question_batch(3)
        result, output = self.run_cli("close-question-batch")
        self.assertEqual(result.returncode, 2)
        self.assertIn("remain unanswered or not deferred", output["error"])
        result, output = self.run_cli("complete-iteration")
        self.assertEqual(result.returncode, 2)
        self.assertIn("framing_iteration_completion", output["error"])

    def test_all_answers_close_batch_and_complete_iteration(self) -> None:
        self.advance_to_iterations()
        self.open_question_batch(4)
        self.run_cli("record-answers", "--answers-received", "4")
        _, closed = self.run_cli("close-question-batch")
        self.assertEqual(closed["phase"], "framing_iteration_completion")
        _, completed = self.run_cli("complete-iteration")
        self.assertEqual(completed["phase"], "framing_iterations")
        self.assertEqual(len(completed["state"]["framing"]["iterations"]), 1)
        self.assertIsNone(completed["state"]["framing"]["active_iteration"])

    def test_completed_iteration_can_move_to_canvas_approval(self) -> None:
        self.advance_to_iterations()
        output = self.complete_answered_iteration(4, ready=True)
        self.assertEqual(output["phase"], "awaiting_canvas_approval")

    def test_next_iteration_gets_next_number(self) -> None:
        self.advance_to_iterations()
        self.complete_answered_iteration(1)
        output = self.open_question_batch(5)
        self.assertEqual(
            output["state"]["framing"]["active_iteration"]["number"], 2
        )

    def test_zero_question_iteration_can_be_completed(self) -> None:
        self.advance_to_iterations()
        self.run_cli("open-iteration")
        _, presented = self.run_cli("present-questions", "--questions-asked", "0")
        self.assertEqual(presented["phase"], "framing_iteration_completion")
        _, completed = self.run_cli("complete-iteration", "--ready-for-review")
        self.assertEqual(completed["phase"], "awaiting_canvas_approval")

    def test_markdown_only_flow_completes_after_canvas_approval(self) -> None:
        self.advance_to_iterations()
        self.complete_answered_iteration(4, ready=True)
        canvas = self.root / ".project-design" / "project-canvas.md"
        canvas.write_text("# Project Canvas\n", encoding="utf-8")
        result, output = self.run_cli("approve-canvas", "--confirmed")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(output["phase"], "complete")

    def test_complete_names_the_markdown_canvas_document(self) -> None:
        self.advance_to_iterations()
        self.complete_answered_iteration(1, ready=True)
        (self.root / ".project-design" / "project-canvas.md").write_text("# C\n", encoding="utf-8")
        _, output = self.run_cli("approve-canvas", "--confirmed")
        self.assertEqual(output["phase"], "complete")
        for expected in (
            "documents/project-canvas/project-canvas.md",
            "document-project-canvas",
            "in this phase too, without changing the state",
        ):
            self.assertIn(expected, output["next_action"])

    def test_complete_in_a_legacy_project_gives_the_document_on_request(self) -> None:
        (self.root / "_project-design").mkdir()
        self.advance_to_iterations()
        self.complete_answered_iteration(1, ready=True)
        (self.root / "_project-design" / "project-canvas.md").write_text("# C\n", encoding="utf-8")
        _, output = self.run_cli("approve-canvas", "--confirmed")
        self.assertEqual(output["phase"], "complete")
        self.assertIn("only on the user's request", output["next_action"])
        self.assertNotIn("documents/project-canvas/", output["next_action"])

    def test_canvas_freeze_requires_approval_and_explicit_decision(self) -> None:
        self.advance_to_iterations()
        self.complete_answered_iteration(1, ready=True)
        early, output = self.run_cli("set-canvas-freeze", "--decision", "frozen", "--confirmed")
        self.assertEqual(early.returncode, 2)
        self.assertIn("approved", output["error"])
        (self.root / ".project-design" / "project-canvas.md").write_text(
            "# Project Canvas\n", encoding="utf-8"
        )
        _, approved = self.run_cli("approve-canvas", "--confirmed")
        self.assertEqual(approved["state"]["canvas_freeze"], {"frozen": None, "decided_at": None})
        self.assertIn("set-canvas-freeze", approved["next_action"])
        unconfirmed, _ = self.run_cli("set-canvas-freeze", "--decision", "frozen")
        self.assertEqual(unconfirmed.returncode, 2)
        result, frozen = self.run_cli("set-canvas-freeze", "--decision", "frozen", "--confirmed")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(frozen["phase"], "complete")
        self.assertTrue(frozen["state"]["canvas_freeze"]["frozen"])
        _, editable = self.run_cli("set-canvas-freeze", "--decision", "editable", "--confirmed")
        self.assertFalse(editable["state"]["canvas_freeze"]["frozen"])
        events = [item["event"] for item in editable["state"]["history"]]
        self.assertEqual(events[-2:], ["canvas_frozen", "canvas_unfrozen"])

    def test_canvas_approval_requires_a_non_empty_file(self) -> None:
        self.advance_to_iterations()
        self.complete_answered_iteration(1, ready=True)
        result, output = self.run_cli("approve-canvas", "--confirmed")
        self.assertEqual(result.returncode, 2)
        self.assertIn("non-empty", output["error"])

    def test_word_flow_requires_and_records_a_docx(self) -> None:
        self.advance_to_iterations("docx")
        self.complete_answered_iteration(1, ready=True)
        (self.root / ".project-design" / "project-canvas.md").write_text(
            "# Project Canvas\n", encoding="utf-8"
        )
        self.run_cli("approve-canvas", "--confirmed")
        result, _ = self.run_cli("complete-document")
        self.assertEqual(result.returncode, 2)
        document = self.root / "documents" / "project-canvas" / "project-canvas.docx"
        self.write_docx(document)
        result, output = self.run_cli("complete-document", "--document-file", str(document))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(output["phase"], "complete")

    @staticmethod
    def write_docx(path: Path, *, strict: bool = False, body: bool = True) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        namespace = (
            "http://purl.oclc.org/ooxml/wordprocessingml/main" if strict
            else "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        )
        with ZipFile(path, "w") as package:
            package.writestr("[Content_Types].xml", (
                '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                '<Override PartName="/word/document.xml" ContentType="application/vnd.'
                'openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                '</Types>'
            ))
            package.writestr("word/document.xml", (
                f'<w:document xmlns:w="{namespace}">'
                + ('<w:body><w:p><w:r><w:t>Canvas</w:t></w:r></w:p></w:body>' if body else '')
                + '</w:document>'
            ))

    def test_invalid_word_packages_preserve_pending_delivery(self) -> None:
        self.advance_to_iterations("docx")
        self.complete_answered_iteration(1, ready=True)
        (self.root / ".project-design" / "project-canvas.md").write_text(
            "# Project Canvas\n", encoding="utf-8"
        )
        self.run_cli("approve-canvas", "--confirmed")
        document = self.root / "documents" / "project-canvas" / "project-canvas.docx"
        document.parent.mkdir(parents=True, exist_ok=True)
        before = self.state_file().read_bytes()
        for kind in ("empty", "renamed-text", "unrelated-zip", "malformed-xml", "no-body", "wrong-content-type"):
            with self.subTest(kind=kind):
                if kind == "empty":
                    document.write_bytes(b"")
                elif kind == "renamed-text":
                    document.write_bytes(b"PK test")
                elif kind == "no-body":
                    self.write_docx(document, body=False)
                else:
                    with ZipFile(document, "w") as package:
                        package.writestr("[Content_Types].xml", "<Types/>")
                        if kind == "malformed-xml":
                            package.writestr("word/document.xml", "<broken")
                        elif kind == "wrong-content-type":
                            package.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body/></w:document>')
                result, output = self.run_cli("complete-document", "--document-file", str(document))
                self.assertEqual(result.returncode, 2)
                self.assertIn("OOXML", output["error"])
                self.assertEqual(self.state_file().read_bytes(), before)
        self.write_docx(document, strict=True)
        result, output = self.run_cli("complete-document", "--document-file", str(document))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(output["phase"], "complete")

    def test_state_contains_control_metadata_but_no_business_text(self) -> None:
        self.advance_to_iterations()
        self.open_question_batch(4)
        self.run_cli("record-answers", "--answers-received", "1")
        serialized = self.state_file().read_text(encoding="utf-8")
        self.assertNotIn("Which approval mode", serialized)
        self.assertNotIn("The sponsor answered", serialized)
        state = json.loads(serialized)
        iteration = state["framing"]["active_iteration"]
        self.assertEqual(
            set(iteration).intersection({"question_text", "answer_text", "project_description"}),
            set(),
        )


if __name__ == "__main__":
    unittest.main()
