from __future__ import annotations

import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
DOCUMENT_MODEL = (
    REPOSITORY_ROOT / "plugins/project-design/shared/document-model/README.md"
)

PHRASES = (
    "- Version: 0.2",
    "## Document Family and Carrying Back Changes",
    "Famille de documents et report des modifications",
    "Markdown is always produced",
    "The client version of the backlog is not a family member",
    "the whole family is regenerated",
    "Google Docs and Google Sheets are always updated in place",
    "Excel is updated in place when possible",
    "Word is regenerated",
    "one document per format",
    "export a PDF",
    "snapshot",
    "The document skill never writes the working file",
    "the owning business skill writes the accepted differences",
    "A refused difference",
    "Two members changed differently",
    "another deliverable",
    "A frozen Canvas",
    "before 2.1.0",
    "the revision marker is optional",
    "A refused difference blocks only its own member",
    "a removed format only stops being updated",
    "ta mise en forme sera perdue, on continue ?",
    "Élément | Dans <document> | Dans le fichier de travail",
    "outside the ID-keyed rows",
)

LINK = "shared/document-model/README.md#document-family-and-carrying-back-changes"
SKILLS = REPOSITORY_ROOT / "plugins/project-design/skills"
COMMON = (LINK, "never asked again once recorded")
BUSINESS = {
    "project-design": (
        "0.11",
        "set-delivery --formats",
        "Le Markdown est toujours produit",
        "none, Word, Google Docs or both",
        "never ask for a template",
    ),
    "project-framing": (
        "0.21",
        "document_state.py set-formats --deliverable project-canvas",
        "none, Word, Google Docs or both",
        "A frozen Canvas changes only on the user's express request",
        "refuse the difference and say so",
        "accepting a difference is not by itself an express request to change a frozen Canvas",
        "Correction",
        "Clarification",
    ),
    "functional-design": (
        "0.18",
        "formats of the Functional Design (Word, Google Docs)",
        "formats of the Product Backlog (Excel, Google Sheets)",
        "set-formats",
        "asked once at the next launch",
        "Correction",
        "identifiers stay stable",
    ),
    "product-backlog": (
        "0.5",
        "every member of the family (Markdown, Excel, Google Sheets)",
        "Périmètre",
        "columns the user added",
        "goes first to functional-design",
        "backlog_check.py --functional-design",
    ),
}
ABSENT = {
    "project-design": ("--template-mode", "--additional-format", "--template-reference"),
    "project-framing": ("supplied local template, a Google Drive template link",),
    "product-backlog": ("a value typed in any other column they added is a hand edit",),
}

DOCUMENT_SKILLS = {
    "document-project-canvas": ("project-canvas", "0.11"),
    "document-functional-design": ("functional-design", "0.4"),
    "document-product-backlog": ("product-backlog", "0.5"),
}
DOCUMENT_COMMON = (
    LINK,
    "document_state.py diff --deliverable",
    "document_state.py record --deliverable",
    "--member",
    "document_state.py refuse",
    "Élément | Dans <document> | Dans le fichier de travail",
    "never writes the working file",
    "ta mise en forme sera perdue, on continue ?",
    "same file, same link, same sharing",
    "without a connector, say so and do not regenerate",
    "unadopted",
    "document_state.py rename",
    "no frozen copy",
    "regenerate no member while a difference is untreated",
)
DOCUMENT_SPECIFIC = {
    "document-project-canvas": (
        "the template recorded before 2.1.0 is still applied",
        "neutral presentation",
        "workflow.py complete-document",
    ),
    "document-functional-design": (
        "Microsoft Word",
        "Google Docs",
        "document_content.py verify-docx",
        "landscape for a table of more than eight columns",
        "A4",
        "internal links are kept when the format allows",
        "everything is kept: controls, history, « Points en attente », « À rédiger » parts and « (retirée) » fiches",
    ),
    "document-product-backlog": (
        "The client version is not a family member",
        "Excel is updated in place when possible",
        "hand over to product-backlog",
    ),
}


def flat_text(path: Path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


class DocumentFamilyContractTests(unittest.TestCase):
    def test_shared_document_model_defines_the_document_family(self) -> None:
        text = DOCUMENT_MODEL.read_text(encoding="utf-8")
        for phrase in PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_shared_document_model_introduction_keeps_every_chosen_format_up_to_date(self) -> None:
        text = flat_text(DOCUMENT_MODEL)
        for phrase in ("The other formats stay on request", "The business skill still knows no format"):
            with self.subTest(absent=phrase):
                self.assertNotIn(phrase, text)
        for phrase in (
            "The other formats are chosen per deliverable and kept up to date with the Markdown (see [Document "
            "Family and Carrying Back Changes](#document-family-and-carrying-back-changes))",
            "A business skill records the chosen formats but never produces or reads a document format",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_business_skills_follow_the_document_family(self) -> None:
        for skill, phrases in BUSINESS.items():
            text = (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")
            for phrase in COMMON + phrases:
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)
            for phrase in ABSENT.get(skill, ()):
                with self.subTest(skill=skill, absent=phrase):
                    self.assertNotIn(phrase, text)

    def test_document_skills_keep_the_family_in_step(self) -> None:
        for skill, (_, version) in DOCUMENT_SKILLS.items():
            text = flat_text(SKILLS / skill / "SKILL.md")
            for phrase in DOCUMENT_COMMON + DOCUMENT_SPECIFIC[skill]:
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)
            with self.subTest(skill=skill, version=version):
                self.assertIn(f"METHODOLOGY VERSION {version} ", text)
        fd = flat_text(SKILLS / "document-functional-design/SKILL.md")
        with self.subTest(refusal="gone"):
            self.assertNotIn("wait for a future version", fd)
            self.assertNotIn("Microsoft Word and Google Docs are not available", fd)

    def test_backlog_skill_never_regenerates_over_a_spreadsheet_difference(self) -> None:
        text = flat_text(SKILLS / "document-product-backlog/SKILL.md")
        for phrase in (
            "regenerate no member while a difference is untreated",
            "never overwrite a typed value",
            "A refused difference blocks only its own member",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_fix_round_one_document_skill_alignments(self) -> None:
        canvas = flat_text(SKILLS / "document-project-canvas/SKILL.md")
        guidance = flat_text(SKILLS / "document-project-canvas/references/format-guidance.md")
        refs = " ".join(flat_text(p) for p in sorted((SKILLS / "document-project-canvas/references").glob("*.md")))
        backlog = flat_text(SKILLS / "document-product-backlog/SKILL.md")
        checks = (
            (guidance, "named after the header contract"),
            (guidance, "keeps its name until the next new version renames it"),
            (canvas, "that the neutral presentation is used, no template"),
            (canvas, "templates will come later"),
            (canvas, "applies the neutral presentation"),
            (backlog, "A Word or Google Docs backlog is a family member exactly when it is in the recorded formats"),
            (backlog, "the only document produced on request outside the family"),
            (backlog, "a value typed in the backlog document is a difference owned by `product-backlog`"),
            (backlog, "never overwrite a typed value"),
            (canvas, "once the phase is `complete`, every later validated update regenerates the whole family"),
            (canvas, "never calls `complete-document`"),
            (canvas, "A Markdown handoff, or the user's own Markdown request, runs in any phase"),
        )
        for text, phrase in checks:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        for text, phrase in (
            (guidance, "The Word file is `documents/project-canvas/project-canvas.docx`"),
            (canvas, "required, optional, or replaced by the default professional structure"),
            (canvas, "Use a supplied template only after confirming"),
            (canvas, "Use a template only when the user supplies one"),
            (refs, "Apply a supplied compatible Google Docs template when requested"),
            (refs, "Use a supplied compatible Word template when requested"),
            (backlog, "stop and hand over to `product-backlog`, which lists"),
        ):
            with self.subTest(absent=phrase):
                self.assertNotIn(phrase, text)
        for skill in DOCUMENT_SKILLS:
            text = flat_text(SKILLS / skill / "SKILL.md")
            for phrase in ("document_state.py set-formats --deliverable",
                           "it will now be kept up to date with the others",
                           "a removed format only stops being updated"):
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)


    def test_edited_document_without_snapshot_is_the_only_one_compared_with_the_working_file(self) -> None:
        for skill in DOCUMENT_SKILLS:
            text = flat_text(SKILLS / skill / "SKILL.md")
            with self.subTest(skill=skill, absent="unconditional stop"):
                self.assertNotIn("- `edited` is true: stop.", text)
            for phrase in (
                "The document has no snapshot: `registered` is false",
                "`diff` gives the error `no-snapshot` for the Markdown member",
                "An edited document that has a snapshot follows the Document Family section below",
                "A refused member is not presented again until its file changes again, or the user accepts the "
                "difference, or asks to cancel the edit",
                "read its `refused` flag in `members` of `check` and in `diff`",
                "When the Markdown member is refused, the other members are produced from a fresh rendering of "
                "the working file written to a temporary file outside the project (never in `documents/`)",
                "`document_content.py verify-docx` checks the Word against that rendering",
                "the refused Markdown document stays as it is",
            ):
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)


    def test_adoption_compares_with_a_fresh_rendering_outside_the_project(self) -> None:
        for skill in DOCUMENT_SKILLS:
            text = flat_text(SKILLS / skill / "SKILL.md")
            for phrase in (
                "build a fresh rendering of the working file, of the same format as the old file "
                "(a Word for a Word, an Excel for an Excel), written to a temporary file outside the project "
                "(never in `documents/`)",
                "some may come from the working file's own changes since that document was produced",
                "a value of the old file is taken back only on the user's choice for that row",
            ):
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)

    def test_google_member_is_compared_with_the_connectors_current_revision(self) -> None:
        flags = {
            "document-project-canvas": ("`--google-docs-revision`",),
            "document-functional-design": ("`--google-docs-revision`",),
            "document-product-backlog": ("`--google-docs-revision`", "`--google-sheets-revision`"),
        }
        for skill, found in flags.items():
            text = flat_text(SKILLS / skill / "SKILL.md")
            for phrase in ("pass the connector's current revision to `diff` with", *found):
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)

    def test_declining_typed_values_twice_blocks_only_the_markdown_document(self) -> None:
        backlog = flat_text(SKILLS / "document-product-backlog/SKILL.md")
        managed = flat_text(SKILLS / "product-backlog/SKILL.md")
        for phrase in (
            "When the user declines both the import and the restore",
            "treat the Markdown document as refused",
            "the other members are regenerated from a fresh rendering",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, backlog)
        self.assertIn("the Markdown document is then treated as refused", managed)
        self.assertIn("the other members are still regenerated", managed)

    def test_framing_unadopted_paragraph_names_what_a_canvas_document_can_be(self) -> None:
        text = flat_text(SKILLS / "project-framing/SKILL.md")
        for phrase in (
            "(a Word file or a Google Docs link of `documents/project-canvas/` that no member records)",
            "only in a project with the current layout",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_word_warning_says_what_cannot_be_carried_back(self) -> None:
        for skill in DOCUMENT_SKILLS:
            text = flat_text(SKILLS / skill / "SKILL.md")
            for phrase in (
                "only the text and tables shown as differences can be carried back",
                "comments, footnotes and text boxes added in the Word are lost with the formatting; then ask "
                "« ta mise en forme sera perdue, on continue ? »",
                "A difference showing a comment marker « [commentaire Cn] » or tracked-change braces "
                "`{--…--}{++…++}` is presented as such",
                "read that comment or change in the Word, show it, and ask what to carry back",
                "a marker or brace is never written into a working file",
            ):
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)

    def test_google_docs_content_is_read_with_one_named_call(self) -> None:
        call = ("Google Docs: Drive `download_file_content` with `exportMimeType: \"text/markdown\"`, base64 "
                "decoded, the same call for `record --content` and `diff --google-docs`; if the connector refuses "
                "that export type, use Drive `read_file_content` with `includeComments: true` for both, and say so")
        for skill in DOCUMENT_SKILLS:
            text = flat_text(SKILLS / skill / "SKILL.md")
            with self.subTest(skill=skill):
                self.assertIn(call, text)
            with self.subTest(skill=skill, absent="vague call"):
                self.assertNotIn("the Markdown text the Drive connector returns", text)
            with self.subTest(skill=skill, record="pointer"):
                self.assertIn("for Google Docs, with the same `download_file_content` call", text)

    def test_canvas_complete_document_runs_only_in_awaiting_document(self) -> None:
        canvas = flat_text(SKILLS / "document-project-canvas/SKILL.md")
        self.assertIn("When the phase is `awaiting_document`, after native verification and delivery, run "
                      "`workflow.py complete-document`", canvas)
        self.assertNotIn("After native verification and delivery, run `workflow.py complete-document`", canvas)
        self.assertEqual(canvas.count("the template recorded before 2.1.0 is still applied"), 1)
        self.assertNotIn("(the template recorded before 2.1.0 is still applied)", canvas)

    def test_business_skills_skip_the_formats_question_in_a_project_not_migrated(self) -> None:
        for skill in ("project-framing", "functional-design", "product-backlog"):
            text = flat_text(SKILLS / skill / "SKILL.md")
            for phrase in (
                "In a 1.0.0 project that has not migrated, skip the formats question (`document_state.py` "
                "refuses there)",
                "documents are produced only on request, as in 1.0.0",
                "one line says that the formats come with the migration",
            ):
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)

    def test_business_skills_signal_unadopted_documents_at_launch(self) -> None:
        owners = {
            "project-framing": (("project-canvas",), ("document-project-canvas",)),
            "functional-design": (("functional-design", "product-backlog"),
                                  ("document-functional-design", "document-product-backlog")),
            "product-backlog": (("product-backlog",), ("document-product-backlog",)),
        }
        for skill, (deliverables, document_skills) in owners.items():
            text = flat_text(SKILLS / skill / "SKILL.md")
            phrases = ["**Documents produced before 2.1.0.** At launch, read `unadopted` from",
                       "signal those files once per conversation and propose their adoption into the family",
                       "asks whether the file holds changes to take back, compares, and records",
                       "The hook never reports them."]
            phrases += [f"`document_state.py check --deliverable {d}`" for d in deliverables]
            phrases += [f"`{d}`" for d in document_skills]
            for phrase in phrases:
                with self.subTest(skill=skill, phrase=phrase):
                    self.assertIn(phrase, text)
        seeded = flat_text(SKILLS / "functional-design/SKILL.md")
        managed = flat_text(SKILLS / "product-backlog/SKILL.md")
        self.assertIn("for the backlog while it is only seeded", seeded)
        self.assertIn("once this skill manages the backlog", managed)

    def test_documentation_gives_unadopted_documents_to_the_owning_skill(self) -> None:
        texts = {
            "changelog": flat_text(REPOSITORY_ROOT / "CHANGELOG.md"),
            "bundle": flat_text(REPOSITORY_ROOT / "plugins/project-design/README.md"),
            "guide": flat_text(REPOSITORY_ROOT / "development/documentation/USER_GUIDE.md"),
            "context": flat_text(REPOSITORY_ROOT / "development/PROJECT_CONTEXT.md"),
        }
        absent = {
            "changelog": "Excel document edited by hand and a Word or Excel file produced before 2.1.0 and not adopted",
            "bundle": "a Word or Excel file produced before 2.1.0 and not adopted, or backlog values",
            "guide": "Word ou Excel produit avant la 2.1.0 et pas encore adopté, valeurs",
            "context": "et un Word ou un Excel produit avant la 2.1.0 et pas encore adopté ; il n'ouvre jamais",
        }
        present = {
            "changelog": "signalled by the owning business skill when it starts, never by the hook",
            "bundle": "signalled by the owning business skill when it starts, never by the hook",
            "guide": "le skill métier propriétaire le signale à son lancement ; le hook n'en dit rien",
            "context": "le skill métier propriétaire le signale à son lancement, jamais le hook",
        }
        for name, text in texts.items():
            with self.subTest(document=name, absent=absent[name]):
                self.assertNotIn(absent[name], text)
            with self.subTest(document=name, present=present[name]):
                self.assertIn(present[name], text)

    def test_documentation_places_the_snapshots_and_the_older_template(self) -> None:
        readme = flat_text(REPOSITORY_ROOT / "README.md")
        bundle = flat_text(REPOSITORY_ROOT / "plugins/project-design/README.md")
        changelog = (REPOSITORY_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        for phrase in (
            "the fingerprints and snapshots in `.project-design/documents.json`",
            "aux empreintes et aux instantanés de `.project-design/documents.json`",
        ):
            with self.subTest(readme_absent=phrase):
                self.assertNotIn(phrase, readme)
        for phrase in (
            "| `.project-design/snapshots/<deliverable>/` |",
            "| `.project-design/snapshots/<livrable>/` |",
            "the fingerprints in `.project-design/documents.json` and the snapshots in "
            "`.project-design/snapshots/<deliverable>/`",
            "aux empreintes de `.project-design/documents.json` et aux instantanés de "
            "`.project-design/snapshots/<livrable>/`",
        ):
            with self.subTest(readme=phrase):
                self.assertIn(phrase, readme)
        release = changelog[changelog.index("## [2.1.0]"):changelog.index("## [2.0.0]")]
        added = " ".join(release[release.index("### Added"):release.index("### Changed")].split())
        changed = " ".join(release[release.index("### Changed"):].split())
        with self.subTest(changelog="Added"):
            self.assertNotIn("a template supplied after 2.1.0 is not applied", added)
        for phrase in (
            "a template supplied after 2.1.0 is not applied",
            "a template recorded by an older guided state is still applied",
        ):
            with self.subTest(changelog_changed=phrase):
                self.assertIn(phrase, changed)
        with self.subTest(bundle="older template"):
            self.assertIn("a template recorded by an older guided state (before 2.1.0) is still applied", bundle)

    def test_recipes_cover_rows_without_id_cartouche_refused_markdown_and_no_snapshot(self) -> None:
        manual = REPOSITORY_ROOT / "development/tests/manual"
        refused = ("fresh rendering of the working file", "outside the project")
        expected = {
            "document-product-backlog.md": (
                "Add a row without an ID",
                "Change a cell of the « Cartouche » tab",
                "Refuse a difference of the Markdown document",
                "`no-snapshot`",
            ) + refused,
            "document-functional-design.md": (
                "Refuse a difference of the Markdown document",
                "`no-snapshot`",
            ) + refused,
            "project-framing.md": (
                "refuse a difference of the Canvas Markdown document",
                "`no-snapshot`",
            ) + refused,
        }
        for name, phrases in expected.items():
            text = flat_text(manual / name)
            for phrase in phrases:
                with self.subTest(recipe=name, phrase=phrase):
                    self.assertIn(phrase, text)


    def test_user_documentation_explains_formats_and_edits(self) -> None:
        guide = flat_text(REPOSITORY_ROOT / "development/documentation/USER_GUIDE.md")
        readme = flat_text(REPOSITORY_ROOT / "README.md")
        bundle_readme = flat_text(REPOSITORY_ROOT / "plugins/project-design/README.md")
        overview = flat_text(REPOSITORY_ROOT / "development/documentation/PLUGIN_ARCHITECTURE_OVERVIEW.md")
        changelog = (REPOSITORY_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        context = (REPOSITORY_ROOT / "development/PROJECT_CONTEXT.md").read_text(encoding="utf-8")
        checks = (
            (guide, "Dernière vérification : 24 décembre 2026 (version 2.1.0)"),
            (guide, "Le Markdown est toujours produit. Présentation neutre pour l'instant : tu pourras plus tard fournir ton propre modèle."),
            (guide, "Word ou Google Docs"),
            (guide, "Excel ou Google Sheets"),
            (guide, "Élément | Dans <document> | Dans le fichier de travail"),
            (guide, "ta mise en forme sera perdue, on continue ?"),
            (guide, "un seul document par format"),
            (guide, "exportez un PDF"),
            (guide, "renommé"),
            (guide, "Excel est mis à jour sur place quand c'est possible"),
            (guide, "Google Docs et Google Sheets sont toujours mis à jour sur place"),
            (guide, "Vous refusez une différence"),
            (guide, "adopter"),
            (guide, "Canvas figé"),
            (readme, "The Markdown is always produced"),
            (readme, "Le Markdown est toujours produit"),
            (readme, "Word or Google Docs"),
            (readme, "Excel or Google Sheets"),
            (readme, "Word ou Google Docs"),
            (readme, "Excel ou Google Sheets"),
            (readme, "PDF"),
            (readme, "ta mise en forme sera perdue, on continue ?"),
            (bundle_readme, "Word or Google Docs"),
            (bundle_readme, "carried back"),
            (overview, "Document Family and Carrying Back Changes"),
            (overview, "version 2.1.0"),
        )
        for text, phrase in checks:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        with self.subTest(changelog="2.1.0"):
            self.assertIn("## [2.1.0] - 2026-12-24", changelog)
            self.assertIn("[2.1.0]: ", changelog)
            self.assertLess(changelog.index("## [2.1.0]"), changelog.index("## [2.0.0]"))
        with self.subTest(context="2.1.0"):
            self.assertIn("## Évolution du 24 décembre 2026 — formats des documents et report des modifications, 2.1.0", context)
            self.assertIn("Livraison : commit, tag `v2.1.0` et push sur `origin`", context)
            self.assertNotIn("`document-functional-design` : Microsoft Word et Google Docs.", context)
        for manifest in (".claude-plugin", ".codex-plugin"):
            text = (REPOSITORY_ROOT / "plugins/project-design" / manifest / "plugin.json").read_text(encoding="utf-8")
            with self.subTest(manifest=manifest):
                self.assertIn('"version": "2.1.0', text)


    def test_documentation_does_not_restate_the_2_0_0_formats(self) -> None:
        guide = flat_text(REPOSITORY_ROOT / "development/documentation/USER_GUIDE.md")
        rules = flat_text(REPOSITORY_ROOT / "plugins/project-design/shared/quality-rules/README.md")
        for phrase in (
            "`documents/project-canvas/project-canvas.docx`",
            "livrer dans documents/project-canvas/project-canvas.docx",
            "└── project-canvas.docx # seulement si Word est choisi",
        ):
            with self.subTest(guide_absent=phrase):
                self.assertNotIn(phrase, guide)
        for phrase in (
            "Project Canvas – <projet> – v1.0.docx",
            "un ancien `project-canvas.docx` garde son nom",
        ):
            with self.subTest(guide=phrase):
                self.assertIn(phrase, guide)
        for phrase in (
            "Word, Excel, and Google formats stay on request",
            "for example `documents/project-canvas/project-canvas.docx`",
            "fingerprints of the working file and of the document it wrote",
        ):
            with self.subTest(rules_absent=phrase):
                self.assertNotIn(phrase, rules)
        for phrase in (
            "../document-model/README.md#document-family-and-carrying-back-changes",
            "are kept up to date with its Markdown document",
            "named after its header",
            "An older `project-canvas.docx` keeps its name until the next new version renames it",
            "of every document of the family it wrote",
            "documents are produced only on request, as in 1.0.0",
        ):
            with self.subTest(rules=phrase):
                self.assertIn(phrase, rules)


    def test_fix_round_one_readme_formats_and_views(self) -> None:
        readme = flat_text(REPOSITORY_ROOT / "README.md")
        bundle = flat_text(REPOSITORY_ROOT / "plugins/project-design/README.md")
        for phrase in (
            "Markdown always, other formats on request",
            "Markdown toujours, autres formats sur demande",
            "the view by EPIC or the client version (a delivery on request, outside the family)",
            "la vue par EPIC ou la version client (une livraison, hors de la famille)",
        ):
            with self.subTest(readme_absent=phrase):
                self.assertNotIn(phrase, readme)
        for phrase in (
            "Markdown always, plus the formats chosen for each deliverable, kept up to date together",
            "Markdown toujours, plus les formats choisis pour chaque livrable, tenus à jour ensemble",
            "the view by EPIC (a tab of the family's workbook, kept up to date with it) or the client version (a delivery on request, outside the family)",
            "la vue par EPIC (un onglet du classeur de la famille, tenu à jour avec lui) ou la version client (une livraison sur demande, hors de la famille)",
            "once asked for, they join the family like the other formats",
            "une fois demandés, ils rejoignent la famille comme les autres formats",
        ):
            with self.subTest(readme=phrase):
                self.assertIn(phrase, readme)
        for phrase in (
            "the detailed view (the EPIC and User Stories tables)",
            "the view by EPIC",
            "a view in the family's workbook is a member",
        ):
            with self.subTest(bundle=phrase):
                self.assertIn(phrase, bundle)


if __name__ == "__main__":
    unittest.main()
