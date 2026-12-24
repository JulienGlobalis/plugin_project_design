from __future__ import annotations

import re
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SKILL_ROOT = REPOSITORY_ROOT / "plugins/project-design/skills/project-framing"
EXAMPLE = SKILL_ROOT / "references/project-canvas-example.md"
FRAMING_SKILL = SKILL_ROOT / "SKILL.md"
CANVAS_REFERENCE = SKILL_ROOT / "references/project-canvas.md"
FRAMING_STRUCTURE = SKILL_ROOT / "references/framing-structure.md"
ORCHESTRATOR_SKILL = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/SKILL.md"
DOCUMENT_SKILL_ROOT = REPOSITORY_ROOT / "plugins/project-design/skills/document-project-canvas"
DOCUMENT_SKILL = DOCUMENT_SKILL_ROOT / "SKILL.md"
DOCUMENT_STRUCTURE = DOCUMENT_SKILL_ROOT / "references/document-structure.md"
DOCUMENT_CHECKLIST = DOCUMENT_SKILL_ROOT / "references/quality-checklist.md"

SCOPE_HEADER = "| Application | Module | EPIC | Description succincte | Source |"
QUESTIONS_HEADER = "| N° | Application | Module | Question | Réponses apportées |"


class ProjectCanvasContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        example = EXAMPLE.read_text(encoding="utf-8")
        # The fictional Canvas starts after the explanatory note of the file.
        cls.canvas = example.split("\n---\n", 1)[1]
        cls.framing_skill = FRAMING_SKILL.read_text(encoding="utf-8")
        cls.reference = CANVAS_REFERENCE.read_text(encoding="utf-8")
        cls.structure = FRAMING_STRUCTURE.read_text(encoding="utf-8")
        cls.document_skill = DOCUMENT_SKILL.read_text(encoding="utf-8")
        cls.document_structure = DOCUMENT_STRUCTURE.read_text(encoding="utf-8")
        cls.document_checklist = DOCUMENT_CHECKLIST.read_text(encoding="utf-8")

    def section(self, number: int) -> str:
        following = re.split(rf"^## {number}\. ", self.canvas, flags=re.MULTILINE)[1]
        return re.split(r"^## ", following, flags=re.MULTILINE)[0]

    def subsection(self, label: str) -> str:
        following = re.split(rf"^### {re.escape(label)} ", self.canvas, flags=re.MULTILINE)[1]
        return re.split(r"^##+ ", following, flags=re.MULTILINE)[0]

    @staticmethod
    def rows(section: str, header: str) -> list[list[str]]:
        lines = section.splitlines()
        start = lines.index(header)
        rows = []
        for line in lines[start + 2:]:
            if not line.startswith("|"):
                break
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
        return rows

    # Opening and structure

    def test_opening_has_title_preamble_and_ten_part_list(self) -> None:
        opening = self.canvas.split("\n## 1. ", 1)[0]
        self.assertRegex(opening, r"^\n?# Project Canvas — Démo\n")
        self.assertLess(opening.index("| Propriété | Valeur |"), opening.index("carte d'identité"))
        self.assertIn("carte d'identité du projet", opening)
        self.assertIn("Le document comprend dix parties :", opening)
        parts = re.findall(r"^(\d+)\. \*\*[^*]+\*\*", opening, flags=re.MULTILINE)
        self.assertEqual(parts, [str(number) for number in range(1, 11)])

    def test_sections_are_numbered_h2_and_subsections_numbered_h3(self) -> None:
        headings = re.findall(r"^## (\d+)\. ", self.canvas, flags=re.MULTILINE)
        self.assertEqual(headings, [str(number) for number in range(1, 11)])
        for number in range(1, 11):
            labels = re.findall(
                rf"^### {number}\.(\d+) ", self.section(number), flags=re.MULTILINE
            )
            self.assertEqual(labels, [str(index) for index in range(1, len(labels) + 1)])

    def test_users_start_with_population_table(self) -> None:
        populations = self.subsection("4.1")
        self.assertIn("| Population | Volume cible indicatif | Usage principal |", populations)

    def test_technical_constraints_have_four_fixed_subsections(self) -> None:
        technical = self.section(6)
        for label in (
            "### 6.1 Stack technique cible",
            "### 6.2 Contraintes techniques à respecter",
            "### 6.3 Infrastructure cible",
            "### 6.4 Reprise de données",
        ):
            self.assertIn(label, technical)
        self.assertIn("**Environnement source**", technical)
        self.assertIn("**Périmètre**", technical)

    def test_document_ends_with_success_criteria(self) -> None:
        last = self.section(10)
        self.assertNotRegex(last, r"^#+ ", "nothing may follow section 10")
        self.assertTrue(self.canvas.rstrip().endswith("à définir."))

    # Functional scope

    def test_module_list_has_two_columns_and_source_sentence(self) -> None:
        modules = self.subsection("5.1")
        self.assertIn("| Application | Module |\n|---|---|", modules)
        self.assertIn(
            "Le détail des pages de chaque EPIC figure dans la colonne "
            "Source des tableaux suivants.",
            modules,
        )

    def test_mvp_rows_follow_module_list_with_transverse_application_first(self) -> None:
        listed = self.rows(self.subsection("5.1"), "| Application | Module |")
        mvp = self.rows(self.subsection("5.2"), SCOPE_HEADER)
        ordered = []
        for row in mvp:
            if (row[0], row[1]) not in ordered:
                ordered.append((row[0], row[1]))
        self.assertEqual(ordered, [(row[0], row[1]) for row in listed])
        self.assertEqual(mvp[0][0], "Démo")

    def test_no_paragraph_precedes_the_mvp_table(self) -> None:
        intro = self.subsection("5.2").split(SCOPE_HEADER, 1)[0]
        self.assertNotIn("La colonne", intro)
        self.assertNotIn("Vérifié", self.canvas)

    def test_scope_tables_have_no_verified_column_and_bulleted_cells(self) -> None:
        for label in ("5.2", "5.3"):
            rows = self.rows(self.subsection(label), SCOPE_HEADER)
            self.assertGreaterEqual(len(rows), 1)
            for row in rows:
                self.assertEqual(len(row), 5, row)
                for cell in (row[3], row[4]):
                    self.assertTrue(cell.startswith("• "), cell)

    def test_epics_start_with_an_infinitive_verb_without_novelty_marker(self) -> None:
        rows = [
            row
            for label in ("5.2", "5.3")
            for row in self.rows(self.subsection(label), SCOPE_HEADER)
        ]
        epics = [row[2] for row in rows]
        for epic in epics:
            self.assertRegex(epic.split()[0], r"(?:er|ir|re)$", epic)
        self.assertEqual(len(epics), len(set(epics)))
        for row in rows:
            self.assertLessEqual(row[3].count("• "), 5, row[3])
        self.assertNotIn("[Nouveau]", self.canvas)

    def test_scope_is_not_a_backlog(self) -> None:
        scope = self.section(5)
        self.assertEqual(scope.count("\n|---"), 3, "exactly three tables in section 5")
        for term in ("US-", "EPIC-", "FNC-", "| Profil |", "Effort", "Priorité", "Notifier les événements de",
                     "Traitement automatique"):
            self.assertNotIn(term, scope)
        reference = " ".join(self.reference.split())
        for term in ("one row per EPIC", "exactly three tables", "not a backlog"):
            self.assertIn(term, reference)

    def test_old_feature_level_canvas_is_converted_only_on_request(self) -> None:
        skill = " ".join(self.framing_skill.split())
        self.assertIn("feature-level Canvas", skill)
        self.assertIn("only on the user's request", skill)
        self.assertIn("methodology version 0.21", self.framing_skill)

    def test_outside_mvp_has_two_paragraphs_and_options_in_real_modules(self) -> None:
        outside = self.subsection("5.3")
        intro = outside.split(SCOPE_HEADER, 1)[0].split("\n", 1)[1]
        paragraphs = [part for part in intro.strip().split("\n\n") if part.strip()]
        self.assertEqual(len(paragraphs), 2)
        for paragraph in paragraphs:
            self.assertRegex(paragraph, r"\(§[^)]*p\.\d")
        rows = self.rows(outside, SCOPE_HEADER)
        self.assertNotIn("Option", {row[1] for row in rows})
        modules = {row[1] for row in self.rows(self.subsection("5.1"), "| Application | Module |")}
        for row in rows:
            self.assertIn(row[1], modules)
            self.assertTrue(row[3].startswith("• Option proposée par le candidat"))
        self.assertIn("Never use `Option` as a module.", self.reference)
        self.assertNotRegex(outside.split(SCOPE_HEADER, 1)[1], r"Supprimée|remplacée par")

    # Traceability, decisions, questions

    def test_visible_traceability_without_internal_mechanics(self) -> None:
        self.assertRegex(self.canvas, r"\(§\d[^)]*p\.\d")
        self.assertRegex(self.canvas, r"\(question \d+\)")
        self.assertIn("selon le cahier des charges (43", self.canvas)
        for term in (
            "Established", "Provisional", "Unresolved",
            "Établi", "Provisoire", "Non résolu",
        ):
            self.assertNotIn(term, self.canvas)
        self.assertIsNone(re.search(r"\bS[123]\b", self.canvas))

    def test_no_downstream_readiness_block(self) -> None:
        for marker in ("Capacité à poursuivre", "Préparation aval", "Downstream Readiness"):
            self.assertNotIn(marker, self.canvas)

    def test_decisions_keep_sprint_zero_note_and_empty_table(self) -> None:
        decisions = self.section(8)
        self.assertIn(
            "*Cette partie sera complétée lors de la phase d'élaboration du Sprint 0.*",
            decisions,
        )
        self.assertEqual(self.rows(decisions, "| Thème | Décision |"), [])

    def test_questions_keep_five_columns_stable_numbers_and_answers(self) -> None:
        rows = self.rows(self.section(9), QUESTIONS_HEADER)
        self.assertEqual([row[0] for row in rows], [str(n) for n in range(1, len(rows) + 1)])
        self.assertTrue(all(len(row) == 5 for row in rows))
        self.assertIn("Général", [row[1] for row in rows])
        self.assertIn("À apporter", [row[4] for row in rows])
        self.assertTrue(any(row[4] not in {"À apporter", "Reportée"} for row in rows))

    def test_risks_table_is_unchanged(self) -> None:
        self.assertIn("| Risque | Impact | Solution |", self.section(7))

    # Runtime contracts

    def test_reference_defines_the_stabilized_format(self) -> None:
        for required in (
            "## Document Opening",
            "## Visible Traceability",
            "`Population | Indicative target volume | Main usage`",
            "`Application \\| Module \\| EPIC \\| Short description \\| Source`",
            "`No. \\| Application \\| Module \\| Question \\| Answers provided`",
            "`To be provided` (FR:",
            "## EPIC Formulation Rules",
            "Sprint 0",
            "The Canvas never contains a readiness block.",
        ):
            self.assertIn(required, self.reference)
        for removed in ("**[Nouveau]**", "Removed, replaced by", "included services",
                        "## Feature Formulation Rules", "Notifier les événements de",
                        "Legacy profile names never appear in the Profile cell"):
            self.assertNotIn(removed, self.reference)

    def test_canvas_holds_the_existing_profile_mapping(self) -> None:
        reference = " ".join(self.reference.split())
        skill = " ".join(self.framing_skill.split())
        self.assertIn("`Profil existant | Profil cible | Source`", reference)
        self.assertIn("Existing-profile mapping", reference)
        self.assertIn("one grouped question in section 9 covering every unmapped profile", reference)
        self.assertIn("Only profiles that use the application are mapped", reference)
        self.assertIn("fix the existing-profile mapping", skill)
        self.assertIn("the module list and the existing-profile mapping", skill)

    def test_large_corpus_fixes_modules_before_splitting_and_consolidates(self) -> None:
        for rule in ("fix the target module list before", "report the capabilities they cannot map",
                     "Consolidate the returned tables centrally"):
            self.assertIn(rule, self.framing_skill)

    def test_shared_module_order_is_defined(self) -> None:
        self.assertIn("in the order of its applications in its 5.1 cell", self.reference)
        self.assertIn("one grouped question", self.reference)

    def test_undated_exchange_and_restructuring_answers_are_defined(self) -> None:
        self.assertIn("(date à préciser)", self.reference)
        self.assertIn("never invent a date", self.reference)
        self.assertIn("an answer renames, splits, merges, or moves a module", self.reference)

    def test_no_default_precedence_between_mockups_and_specification(self) -> None:
        self.assertIn("No source type takes precedence by default", self.reference)
        self.assertIn("mockups", self.reference)

    def test_module_structure_source_is_identified_before_the_inventory(self) -> None:
        self.assertIn("which source carries the module structure", self.framing_skill)
        self.assertIn("ask the user which one sets the module list", self.framing_skill)

    def test_consolidation_merges_descriptions_and_page_ranges(self) -> None:
        self.assertIn("keep every distinct capability of the merged rows", self.framing_skill)
        self.assertIn("merge overlapping page ranges", self.framing_skill)

    def test_question_mention_syntax(self) -> None:
        self.assertIn("(date à préciser ; question 4)", self.reference)

    def test_grouping_does_not_override_independent_decisions(self) -> None:
        self.assertIn("only when one answer settles them all", self.reference)
        self.assertIn("within the scope the source gives it", self.reference)

    def test_structure_and_profile_questions_precede_the_inventory(self) -> None:
        skill = self.framing_skill.replace("\n", " ").replace("  ", " ").replace("  ", " ")
        for term in ("The structure source may span several pages",
                     "the menus of one source differ from page to page",
                     "ask which one sets the reference profiles",
                     "not counted in that batch",
                     "PyMuPDF"):
            self.assertIn(term, skill)
        reference = self.reference.replace("\n", " ").replace("  ", " ").replace("  ", " ")
        self.assertIn("take the first numbers", reference)
        self.assertIn("names it cites only to describe the existing system are legacy names", reference)

    def test_row_order_page_references_and_moved_rows(self) -> None:
        reference = self.reference.replace("\n", " ").replace("  ", " ").replace("  ", " ")
        for term in ("goes after the last module of its new application",
                     "**Row order in 5.3:**",
                     "Order the references of a bullet by page",
                     "(`p.40 ; p.41` becomes `p.40-41`)",
                     "every row whose content, module, or application changed",
                     "table and row number"):
            self.assertIn(term, reference)
        self.assertIn("adjacent pages (`p.40 ; p.41` becomes `p.40-41`)", self.framing_skill)

    def test_mockup_only_capabilities_and_contradicted_foundation(self) -> None:
        reference = self.reference.replace("\n", " ").replace("  ", " ").replace("  ", " ")
        self.assertIn("a capability shown only in the mockups is still source-supported", reference)
        self.assertIn("When the user's answer contradicts a source", reference)
        self.assertIn("compare the answer with them", self.framing_skill.replace("\n", " ").replace("  ", " ").replace("  ", " "))

    def test_large_batches_are_presented_by_theme(self) -> None:
        self.assertIn("grouped by theme with a suggested answer order", self.framing_skill)

    def test_framing_moves_readiness_to_the_delivery_message(self) -> None:
        self.assertNotIn("This companion assessment is mandatory", self.framing_skill)
        self.assertIn("in\nthe delivery message, never in the Canvas", self.framing_skill)
        self.assertIn("Never add a readiness block", self.structure)
        for stage in ("functional-design", "backlog preparation"):
            self.assertIn(stage, self.framing_skill)
        self.assertNotIn("`technical-design`", self.framing_skill)

    def test_framing_creates_no_verified_column(self) -> None:
        flat = " ".join(self.framing_skill.split())
        self.assertIn("Create no Verified column", flat)
        self.assertIn("A column the user added", flat)
        self.assertNotIn("Do not write in the Verified column.", self.framing_skill)
        reference = " ".join(self.reference.split())
        self.assertNotIn("Paragraph Before the 5.2 Table", reference)
        self.assertIn("A column the user added", reference)

    def test_framing_boundary_expects_a_feature_inventory(self) -> None:
        self.assertIn("An EPIC inventory in the Functional", self.framing_skill)
        self.assertIn("#### Source Extraction", self.framing_skill)
        self.assertIn("Candidate\nquestions for the next batch", self.framing_skill)

    def test_document_contract_forbids_unmapped_derived_narrative(self) -> None:
        for contract in (
            self.document_skill,
            self.document_structure,
            self.document_checklist,
        ):
            self.assertIn("subtitle", contract)
            self.assertIn("summary", contract)
            self.assertRegex(
                contract,
                re.compile(r"(?:open-)?question\s+count", flags=re.IGNORECASE),
            )
        self.assertIn("reverse check", self.document_skill)
        self.assertRegex(
            self.document_skill,
            r"explicit request for (?:a|that) combined\s+(?:document|scope)",
        )

    def test_document_reproduces_tables_and_adds_no_readiness(self) -> None:
        self.assertIn("Never\nadd, remove, merge, or reorder a column.", self.document_structure)
        self.assertIn("## No Readiness Block", self.document_structure)
        self.assertIn("Do not write, change, or clear a value in a column the user added.",
                      " ".join(self.document_skill.split()))
        self.assertIn("A column the user added is unchanged", " ".join(self.document_checklist.split()))

    def test_document_reproduces_epic_tables(self) -> None:
        structure = " ".join(self.document_structure.split())
        self.assertIn("`Application | Module | EPIC | Description succincte | Source`", structure)
        self.assertNotIn("Vérifié", structure)
        self.assertNotIn("Fonctionnalité | Description succincte", structure)
        self.assertIn("feature-level Canvas", " ".join(self.document_skill.split()))
        self.assertIn("METHODOLOGY VERSION 0.11", self.document_skill)
        self.assertNotIn("seven-column", self.document_checklist + self.document_structure)

    def test_orchestrator_has_no_mandatory_source_strategy_step(self) -> None:
        orchestrator = ORCHESTRATOR_SKILL.read_text(encoding="utf-8")
        self.assertNotIn("awaiting_source_strategy", orchestrator)
        self.assertIn(
            "creates `sources/` with its three folders `init/`, `meeting/`, and `other/`",
            " ".join(orchestrator.split()),
        )
        self.assertNotIn("_sources/documents/", orchestrator)


    def test_final_real_project_replay_fixes_are_explicit(self) -> None:
        def flat(text: str) -> str:
            return " ".join(text.split())

        skill = flat(self.framing_skill)
        reference = flat(self.reference)
        for phrase in (
            "never refer to another part of their own report",
            "write once a capability that several rows state in different words",
            "remove every reference to a sub-agent report",
            "Cite only pages actually opened and read.",
            "never correct the Canvas silently, even for a defect of your own making",
        ):
            self.assertIn(phrase, skill)
        for phrase in (
            "order the others as the document that lists them most completely does",
            "created by an answer or during consolidation goes after the module of the same application closest to it in theme",
            "A module renamed within its application keeps its position.",
            "questions 16 et 18",
            "cite the element or block name",
            "the section 9 Module cells, and the prose",
        ):
            self.assertIn(phrase, reference)


    def test_targeted_replay_ambiguities_are_settled(self) -> None:
        skill = " ".join(self.framing_skill.split())
        reference = " ".join(self.reference.split())
        for phrase in (
            "For a small corpus, such as one or two short manuals, build the inventory directly",
        ):
            self.assertIn(phrase, skill)
        for phrase in (
            "a module belongs to the cross-cutting application only when a source places it there",
            "Keep unchanged the wording of the questions in section 9",
            "remove from 6.2 the constraint it now satisfies",
            "Foundation (FR: `Socle`)",
            "`• Option demandée par <client>`",
        ):
            self.assertIn(phrase, reference)

    def test_framing_hands_over_to_the_canvas_document(self) -> None:
        skill = " ".join(self.framing_skill.split())
        for phrase in (
            "hand over to `document-project-canvas` in Markdown, without asking",
            "methodology version 0.21",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_markdown_handoff_runs_in_any_phase(self) -> None:
        texts = {
            "document-project-canvas": " ".join(self.document_skill.split()),
            "project-framing": " ".join(self.framing_skill.split()),
            "project-design": " ".join(ORCHESTRATOR_SKILL.read_text(encoding="utf-8").split()),
        }
        for name, text in texts.items():
            for phrase in (
                "applies only to the Word or Google Docs delivery recorded in the state",
                "runs in any phase, `complete` included, and never changes the state",
            ):
                with self.subTest(skill=name, phrase=phrase):
                    self.assertIn(phrase, text)
        self.assertNotIn(
            "Proceed only when the phase is `awaiting_document`", texts["document-project-canvas"]
        )
        self.assertNotIn(
            "do not invoke documentary restitution unless the resulting phase is `awaiting_document`",
            texts["project-framing"],
        )


class CanvasCarriedBackEditTests(unittest.TestCase):
    def test_skill_receives_a_carried_back_document_edit(self) -> None:
        text = " ".join(Path(REPOSITORY_ROOT / "plugins/project-design/skills/project-framing/SKILL.md").read_text(encoding="utf-8").split())
        for phrase in ("Carried-back document edit", "accepted change", "identifiers kept",
                       "modification de l'utilisateur dans le document, validée le JJ/MM/AAAA", "frozen-Canvas rule", "no change log"):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
