from __future__ import annotations

import re
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SKILL_ROOT = REPOSITORY_ROOT / "plugins/project-design/skills/functional-design"
SKILL = SKILL_ROOT / "SKILL.md"
STRUCTURE = SKILL_ROOT / "references/functional-design.md"
CHECKLIST = SKILL_ROOT / "references/quality-checklist.md"
EXAMPLE = SKILL_ROOT / "references/functional-design-example.md"
BACKLOG = SKILL_ROOT / "references/product-backlog.md"
FRAMING_SKILL = REPOSITORY_ROOT / "plugins/project-design/skills/project-framing/SKILL.md"


class FunctionalDesignContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = SKILL.read_text(encoding="utf-8")
        cls.structure = STRUCTURE.read_text(encoding="utf-8")
        cls.checklist = CHECKLIST.read_text(encoding="utf-8")
        cls.example = EXAMPLE.read_text(encoding="utf-8")

    def test_skill_is_implemented_and_links_runtime_references(self) -> None:
        self.assertRegex(self.skill, r"IMPLEMENTED — METHODOLOGY VERSION \d+\.\d+")
        self.assertNotIn("installed entry is a placeholder", self.skill.lower())
        for reference in (
            "references/functional-design.md",
            "references/quality-checklist.md",
            "references/functional-design-example.md",
        ):
            self.assertIn(reference, self.skill)

    def test_living_artefact_contract_is_explicit(self) -> None:
        for term in (
            "stable identifiers",
            "Addition",
            "Clarification",
            "Correction",
            "Deprecation",
            "Replacement",
            "change history",
        ):
            self.assertIn(term, self.skill + self.structure)

    def test_requested_structure_is_covered(self) -> None:
        for heading in (
            "## 1. Users and Rights",
            "## 2. General Specifications",
            "### 2.1 Product, Module, and Feature Inventory",
            "### 2.2 Global Processes",
            "## 3. Detailed Functional Specifications",
            "#### General Information",
            "#### Mockups",
            "#### Possible Actions",
            "#### Access Rules",
            "#### Business Rules",
            "#### Triggers",
            "#### Scheduled Processing",
            "#### Use Cases",
            "#### Acceptance Criteria",
            "#### Questions and Decisions",
            "## 4. Annexes",
            "### 4.1 Global Message Catalog",
        ):
            self.assertIn(heading, self.structure)

    def test_example_inventory_and_details_have_the_same_features(self) -> None:
        section = self.example.split("### 2.1", 1)[1].split("### 2.2", 1)[0]
        inventory = set(re.findall(r"\bUS-\d+\b", section))
        details = set(
            re.findall(r"^### 3\.\d+ (US-\d+) —", self.example, re.MULTILINE)
        )
        self.assertTrue(inventory)
        self.assertEqual(inventory, details)

    def test_example_message_references_resolve_to_catalog(self) -> None:
        referenced = set(re.findall(r"\bMSG-\d+\b", self.example))
        catalog_match = re.search(
            r"### 4\.1 Catalogue global des messages\n(?P<body>.*?)(?:\n## |\Z)",
            self.example,
            re.DOTALL,
        )
        self.assertIsNotNone(catalog_match)
        defined = set(
            re.findall(r"^\| (MSG-\d+) \|", catalog_match.group("body"), re.MULTILINE)
        )
        self.assertTrue(defined)
        self.assertEqual(referenced, defined)

    def test_boundaries_exclude_technical_design_and_backlog_content(self) -> None:
        combined = self.skill + self.checklist
        for excluded in (
            "database schema",
            "API design",
            "implementation task",
            "priority",
            "estimate",
            "backlog",
            "document template",
        ):
            self.assertIn(excluded.lower(), combined.lower())

    def test_backlog_file_is_seeded_from_canvas_and_synchronized(self) -> None:
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertIn("references/product-backlog.md", self.skill)
        self.assertIn(".project-design/product-backlog.md", self.skill)
        self.assertIn(
            "| ID | Application | Module | EPIC | Fonctionnalité | Description succincte "
            "| Profil | Source | Effort (<échelle>) | Valeur (<échelle>) | Priorité (<échelle>) |",
            backlog,
        )
        for rule in ("5.2", "5.3", "always created empty", "never writes", "## MVP",
                     "## Hors MVP", "Never reuse an ID"):
            self.assertIn(rule, backlog)
        self.assertIn("synchronized with the Product Backlog", self.skill)
        self.assertIn("product-backlog.md#synchronization", self.structure)
        self.assertIn("| Application | Module | Features |", self.structure)

    def test_backlog_scales_are_chosen_by_the_user(self) -> None:
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertIn("## Backlog Estimation Scales", self.skill)
        self.assertIn("product-backlog.md#estimation-scales", self.skill)
        for label in ("`Effort (jours idéaux)`", "`Effort (story points)`", "`Valeur (MoSCoW)`",
                      "`Valeur (taille T-shirt)`", "`Priorité (1 à N)`",
                      "`Priorité (taille T-shirt)`"):
            self.assertIn(label, backlog)
        for rule in ("`Must`, `Should`, `Could`, `Won't`", "`XS`, `S`, `M`, `L`, `XL`",
                     "default is 5", "1 is always the highest priority", "never ask again", "never convert, clear, or rewrite"):
            self.assertIn(rule, backlog)

    def test_example_inventory_links_the_backlog(self) -> None:
        inventory = self.example.split("### 2.1", 1)[1].split("###", 1)[0]
        self.assertIn("`product-backlog.md`", inventory.split("| Application", 1)[0])
        self.assertIn("| Application | Module | Fonctionnalités |", inventory)
        self.assertEqual(len(re.findall(r"^\| [^|]+ \| [^|]+ \| ", inventory, re.MULTILINE)) - 1,
                         len(set(re.findall(r"^\| [^|]+ \| ([^|]+) \| ", inventory, re.MULTILINE))) - 1)

    def test_withdrawal_asks_whether_to_move_outside_mvp(self) -> None:
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertIn("ask whether it should move to the Outside MVP part", backlog)
        self.assertIn("change history", backlog)

    def test_drafting_mode_is_asked_and_step_by_step_is_defined(self) -> None:
        self.assertIn("## Drafting Mode", self.skill)
        for term in ("Complete document", "Step by step", "« À rédiger »",
                     "1. Users and Rights", "2.1", "2.2", "2.3",
                     "all at once", "whole section, by module, or by feature",
                     "verify and adjust", "review the section", "explicit go-ahead"):
            self.assertIn(term, self.skill)

    def test_seeded_backlog_has_no_verified_column(self) -> None:
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertNotIn("| Vérifié |", backlog)
        self.assertIn("no Verified column", " ".join(backlog.split()))
        self.assertIn("no Verified column", " ".join(self.skill.split()))
        self.assertNotIn("Verified is created empty", backlog + self.skill)
        self.assertNotIn("Verified, Effort, Value, and Priority backlog columns are empty", self.skill)
        self.assertNotIn("Verified, Effort, Value, and Priority are empty for new rows", self.checklist)

    def test_withdrawal_and_scope_move_are_change_types(self) -> None:
        for change_type in ("`Withdrawal`", "`Scope move`", "« Retrait »", "« Changement de périmètre »"):
            self.assertIn(change_type, self.structure)
        self.assertIn("withdrawal, or scope move", self.skill)

    def test_withdrawn_section_is_the_only_detail_outside_the_inventory(self) -> None:
        self.assertIn("except a section marked withdrawn", self.structure)
        self.assertIn("except a section marked withdrawn", self.skill)

    def test_withdrawal_is_checked_against_the_canvas_and_sources(self) -> None:
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertIn("success criteria", backlog)
        self.assertIn("mandatory requirement", backlog)

    def test_step_by_step_details_are_explicit(self) -> None:
        for term in ("section 3 stubs are created at step 2",
                     "« ok » without adjustment",
                     "chunk chosen for section 3",
                     "already drafted",
                     "back-fill"):
            self.assertIn(term, self.skill)

    def test_outside_mvp_only_modules_are_appended_to_the_inventory(self) -> None:
        self.assertIn("appear only in the Canvas 5.3 table", self.structure)

    def test_readiness_is_given_in_the_delivery_message(self) -> None:
        self.assertNotIn("## Downstream Readiness", self.structure)
        self.assertIn("in the delivery message, not in the artefact", self.structure)
        self.assertIn("in the delivery message, not in the artefact", self.skill)

    def test_resumption_keeps_scales_pending_points_and_complete_mode(self) -> None:
        for term in ("record the chosen scales in the artefact controls until",
                     "« Points en attente »",
                     "resumption request is the go-ahead",
                     "exact module names of inventory 2.1",
                     "also in complete mode"):
            self.assertIn(term, self.skill)
        self.assertIn("« Points en attente »", self.structure)

    def test_ok_after_proposals_is_not_an_acceptance(self) -> None:
        self.assertIn("does not accept the proposals", self.skill)

    def test_sources_are_read_with_the_framing_extraction_rules(self) -> None:
        self.assertIn("project-framing/SKILL.md#source-extraction", self.skill)

    def test_withdrawn_heading_is_kept_and_sources_are_searched(self) -> None:
        self.assertIn("keeps its heading unchanged", self.structure)
        self.assertNotIn("headed with\nits ID and « (retirée) »", self.structure)
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertIn("search the sources themselves", backlog)
        self.assertIn("ask whether it belongs to the MVP or the Outside MVP part", backlog)

    def test_creation_type_numbering_and_message_wording(self) -> None:
        for term in ("`Creation`", "« Création »", "never renumbered",
                     "separated by commas", "is not an approval"):
            self.assertIn(term, self.structure)

    def test_resumption_respects_a_part_awaiting_verification(self) -> None:
        self.assertIn("when the recorded part awaits the\nuser's verification, ask for it again", self.skill)

    def test_withdrawal_question_offers_two_named_options(self) -> None:
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertIn("never as a yes-or-no question", backlog)
        self.assertIn("2. Confirmer\n  son retrait du projet", backlog)

    def test_added_rows_have_a_position_reported_in_the_message(self) -> None:
        backlog = " ".join(BACKLOG.read_text(encoding="utf-8").split())
        self.assertIn("after the last row of its module in its part", backlog)
        self.assertIn("the part and the row number within it", backlog)

    def test_decided_points_and_own_errors_are_traced(self) -> None:
        for term in ("« Acceptée » when applied or « Refusée » when refused",
                     "is not a proposal: correct it in the same delivery",
                     "handle them in their order in the\nmessage",
                     "update every\nplace of the body that mentions it"):
            self.assertIn(term, self.skill)

    def test_step_by_step_reading_mode_line_and_complete_mode(self) -> None:
        for term in ("Read the Canvas in full before step 1",
                     "name the shorter side",
                     "In complete mode, also list the targeted processes",
                     "A later update gives it only when"):
            self.assertIn(term, self.skill)

    def test_structure_labels_processes_and_section_three_order(self) -> None:
        for term in ("Write every heading, column label, property label, and control label",
                     "the first drafting of each part marked « À rédiger »",
                     "#### PRC-001 — <Process name>",
                     "When 2.2 or section 3 is drafted before 2.3",
                     "features in ID order within a module",
                     "take its applications from its 5.3 rows"):
            self.assertIn(term, self.structure.replace("\n", " ").replace("  ", " ").replace("  ", " "))
        for english in ("| Property | Value |", "## Artefact Controls", "| Case ID |",
                        "| Field ID |", "| Message ID |", "| Actor ID |"):
            self.assertNotIn(english, self.example)

    def test_canvas_freeze_is_asked_and_respected(self) -> None:
        self.assertIn("## Canvas Freeze Decision", self.skill)
        self.assertIn("set-canvas-freeze", self.skill)
        self.assertIn("never modify it from this skill", self.skill)
        framing = FRAMING_SKILL.read_text(encoding="utf-8")
        self.assertIn("## Frozen Canvas", framing)
        self.assertIn("expressly requests", framing)

    def test_feature_identifiers_are_user_stories(self) -> None:
        self.assertIn("US-001", self.example)
        self.assertNotIn("FNC-", self.example)
        self.assertIn("ERR-US-001-01", self.example)

    def test_user_stories_are_extracted_per_canvas_epic(self) -> None:
        self.assertIn("for each EPIC of the Canvas", self.skill)
        self.assertIn("exhaustiveness", self.structure)

    def test_seeded_backlog_has_epic_column(self) -> None:
        backlog = BACKLOG.read_text(encoding="utf-8")
        self.assertIn("| ID | Application | Module | EPIC | Fonctionnalité |", backlog)

    def test_functional_design_holds_no_profile_mapping(self) -> None:
        structure = " ".join(self.structure.split())
        checklist = " ".join(self.checklist.split())
        self.assertNotIn("write the actor that the sources show carrying the same rights", structure)
        self.assertIn("never contains a mapping of existing profiles", structure)
        self.assertIn("existing-profile mapping of the Project Canvas", structure)
        self.assertIn("no mapping of existing profiles", checklist)
        self.assertNotIn("no EPIC was created by this skill", checklist)

    def test_functional_design_may_create_and_amend_epics(self) -> None:
        structure = " ".join(self.structure.split())
        backlog = " ".join(BACKLOG.read_text(encoding="utf-8").split())
        self.assertNotIn("never create an EPIC", structure + backlog)
        self.assertIn("propose a new EPIC", structure)
        self.assertIn("first reading", structure)
        self.assertIn("applies it to the backlog at its next run", backlog)
        product_backlog = " ".join((SKILL_ROOT.parent / "product-backlog/SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("EPIC changes recorded by `functional-design`", product_backlog)

    def test_fnc_conversion_only_on_agreement(self) -> None:
        self.assertIn("FNC-<num>", self.skill)
        self.assertIn("old → new", self.skill)

    def test_feature_level_canvas_still_seeds(self) -> None:
        self.assertIn("feature-level Canvas", self.skill)

    def test_user_story_fiche_rubrics(self) -> None:
        rubrics = ["#### Informations générales", "#### Maquettes", "#### Actions possibles",
                   "#### Règles d'accès", "#### Règles de gestion", "#### Déclencheurs",
                   "#### Traitements planifiés", "#### Cas d'usage",
                   "#### Critères d'acceptation", "#### Questions et décisions"]
        positions = [self.example.index(r) for r in rubrics]
        self.assertEqual(positions, sorted(positions))
        for removed in ("Interfaces et champs", "FLD-", "UI-0", "Scénarios alternatifs"):
            self.assertNotIn(removed, self.example)
        for removed in ("#### Interfaces and Fields", "FLD-NNN", "UI-NNN",
                        "#### Alternative Valid Scenarios", "#### Messages"):
            self.assertNotIn(removed, self.structure)
        self.assertIn("RG-US-001-01", self.example)
        self.assertIn("AC-US-001-01", self.example)

    def test_next_chunk_is_asked_with_dependencies(self) -> None:
        skill = " ".join(self.skill.split())
        self.assertIn("ask which module or feature comes next", skill)
        self.assertIn("dependency", skill)
        self.assertIn("in full knowledge", skill)
        self.assertIn("never choose the order alone", skill)

    def test_bundle_has_no_development_runtime_dependency(self) -> None:
        for path in SKILL_ROOT.rglob("*"):
            if path.is_file():
                content = path.read_text(encoding="utf-8")
                self.assertNotIn("development/", content, str(path))
                self.assertNotIn(".local/", content, str(path))


    def test_final_real_project_replay_fixes_are_explicit(self) -> None:
        def flat(text: str) -> str:
            return " ".join(text.split())

        skill = flat(self.skill)
        structure = flat(self.structure)
        checklist = flat(self.checklist)
        backlog = flat(BACKLOG.read_text(encoding="utf-8"))
        for phrase in (
            "record it as soon as the proposal is made, not at the go-ahead",
            "include a mechanical check by script of both files",
            "Write each announced process in 2.2 as its heading marked « À rédiger »",
            "recorded as a `Clarification`",
            "the features that depend on it",
        ):
            self.assertIn(phrase, skill)
        for phrase in (
            "## Identifier Formats",
            "`RG-US-NNN-NN`",
            "a proposal refused by the user consumes no identifier",
            "## Status Values",
            "« Remplacée par <ID> le <date> »",
            "« Approuvé », « À valider », « À définir »",
            "« Validé », « À confirmer », « À décider »",
            "Never display « Établi », « Provisoire », or « Non résolu »",
            "« Brouillon de travail »",
            "« Demandée par l'utilisateur »",
            "rédigés en mode complet, à relire avec le document entier",
            "append that application after the 5.1 applications",
        ):
            self.assertIn(phrase, structure)
        for phrase in (
            "name the features that depend on it",
            "The row number is the one at the time of that delivery",
            "leave the cell as in the Canvas, report the discrepancy",
        ):
            self.assertIn(phrase, backlog)
        self.assertIn("a refused proposal consumed no identifier", checklist)
        self.assertIn("Keep the first description bullet of an option", backlog)
        for label in ("Établi", "Provisoire", "Non résolu"):
            self.assertNotIn(label, self.example)


    def test_targeted_replay_ambiguities_are_settled(self) -> None:
        skill = " ".join(self.skill.split())
        structure = " ".join(self.structure.split())
        backlog = " ".join(BACKLOG.read_text(encoding="utf-8").split())
        self.assertIn("list them and ask which one before acting", skill)
        self.assertIn("A change of drafting mode creates no change-history row", structure)
        self.assertIn("« rédigé en étape par étape, non vérifié »", structure)
        self.assertIn("When the withdrawal contradicts the Canvas", backlog)
        self.assertIn("propose removing that reference from the Canvas", backlog)

    def test_functional_design_hands_over_after_each_validated_step(self) -> None:
        skill = " ".join(self.skill.split())
        for phrase in (
            "hand over to `document-functional-design` in Markdown, without asking",
            "including each validated step",
            "`document-product-backlog` (when it changed the seeded backlog)",
            "METHODOLOGY VERSION 0.19",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)


class FunctionalDesignBacklogTakeoverTests(unittest.TestCase):
    def test_functional_design_stops_writing_a_backlog_taken_over(self) -> None:
        skill = " ".join(SKILL.read_text(encoding="utf-8").split())
        backlog = " ".join(BACKLOG.read_text(encoding="utf-8").split())
        self.assertIn("METHODOLOGY VERSION 0.19", skill)
        self.assertIn("## After Takeover by product-backlog", BACKLOG.read_text(encoding="utf-8"))
        for text in (skill, backlog):
            self.assertIn("Once `product-backlog` manages the backlog (marker « Géré par `product-backlog` »), "
                          "never write `.project-design/product-backlog.md`", text)
        self.assertIn("propose a renumbering with an old → new table and apply it only after the user validates it",
                      backlog)


class FunctionalDesignCarriedBackEditTests(unittest.TestCase):
    def test_skill_receives_a_carried_back_document_edit(self) -> None:
        text = " ".join(Path(REPOSITORY_ROOT / "plugins/project-design/skills/functional-design/SKILL.md").read_text(encoding="utf-8").split())
        for phrase in ("Carried-back document edit", "accepted change", "identifiers kept",
                       "modification de l'utilisateur dans le document, validée le JJ/MM/AAAA", "one change-history row"):
            self.assertIn(phrase, text)

    def test_backlog_difference_outside_the_identified_rows(self) -> None:
        text = " ".join(SKILL.read_text(encoding="utf-8").split())
        for phrase in ("A backlog difference outside the ID-keyed rows", "the header, « Paramètres », or prose",
                       "traced like the other carried-back differences",
                       "a request for a new user story or EPIC", "never gets an ID by itself"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
