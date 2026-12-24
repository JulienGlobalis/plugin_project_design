from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import backlog_check  # noqa: E402
import document_content as dc  # noqa: E402
from source_fixtures import docx, docx_with, xlsx, xlsx_with  # noqa: E402

BACKLOG_BASE = """# Backlog produit — Démo

## EPIC

| ID | Application | Module | EPIC | Valeur (MoSCoW) | Effort (jours idéaux) | Périmètre |
|---|---|---|---|---|---|---|
| EPIC-001 | Portail | Réservation | Réserver | Must | | MVP |

## User Stories

| ID | EPIC | User Story | Effort (jours idéaux) | Périmètre |
|---|---|---|---|---|
| US-001 | EPIC-001 | En tant que lecteur, je peux réserver | | MVP |
| US-002 | EPIC-001 | En tant que lecteur, je peux annuler | 2 | MVP |
| Total | | | 2 | |
"""

BACKLOG_DOCUMENT = """# Product Backlog — Démo

| Propriété | Valeur |
|---|---|
| Titre | Product Backlog |
| Sous-titre | Démo |
| Version | 1.0 |
| Date de la version | 10/12/2026 |

## Sources et versions

**Versions successives**

| Version | Date de livraison | Commentaire |
|---|---|---|
| 1.0 | 10/12/2026 | Première version |

{marker}Le backlog reprend les EPIC du Canvas.

## User Stories

| ID | EPIC | User Story | Effort (jours idéaux) | Périmètre |
|---|---|---|---|---|
| US-001 | EPIC-001 | En tant que lecteur, je peux réserver | | MVP |
| US-002 | EPIC-001 | En tant que lecteur, je peux annuler | 2 | MVP |
| Total | | | 2 | |

## Paramètres

| Paramètre | Valeur |
|---|---|
{gestion}| Périmètre | MVP et Hors MVP |
"""


def backlog_document(managed: bool) -> str:
    """The backlog document, before or after its takeover by product-backlog."""
    if not managed:
        return BACKLOG_DOCUMENT.format(marker="", gestion="")
    return BACKLOG_DOCUMENT.format(marker="Géré par `product-backlog` depuis le 12/12/2026. ",
                                   gestion="| Gestion | Géré par `product-backlog` depuis le 12/12/2026 |\n")


FUNCTIONAL = """# Conception fonctionnelle — Démo

| Propriété | Valeur |
|---|---|
| Titre | Conception fonctionnelle |
| Sous-titre | Démo |
| Version | 1.0 |
| Date de la version | 10/12/2026 |

**Documents de référence**

| Document | Description du document | Date |
|---|---|---|
| Project Canvas — Démo | Cadrage | 01/12/2026 |

## 1. Utilisateurs et droits

Premier paragraphe.

Second paragraphe.

| Profil | Statut |
|---|---|
| Lecteur | Validé |
| Archiviste | À rédiger |
| US-002 Export (retirée) | Retirée |
"""


def functional_word(path: Path, version: bool = True, archiviste: bool = True, swap: bool = False) -> Path:
    paragraphs = ["Second paragraphe.", "Premier paragraphe."] if swap else ["Premier paragraphe.", "Second paragraphe."]
    table = [["Profil", "Statut"], ["Lecteur", "Validé"]]
    if archiviste:
        table.append(["Archiviste", "À rédiger"])
    table.append(["US-002 Export (retirée)", "Retirée"])
    return docx_with(path, [
        ("h1", "Conception fonctionnelle"), "Démo", "Version 1.0" if version else "Version",
        "10/12/2026", ("h2", "Sources et versions"), "Documents de référence",
        [["Document", "Description du document", "Date"], ["Project Canvas — Démo", "Cadrage", "01/12/2026"]],
        ("h2", "1. Utilisateurs et droits"), *paragraphs, table,
    ])


class DocumentContentTests(unittest.TestCase):
    def setUp(self) -> None:
        self._directory = tempfile.TemporaryDirectory()
        self.addCleanup(self._directory.cleanup)
        self.directory = Path(self._directory.name)

    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(SCRIPTS / "document_content.py"), *arguments],
                              capture_output=True, text=True, check=False)

    def test_normalize_strips_markup_but_keeps_words(self) -> None:
        self.assertEqual(dc.normalize("**Gras** [lien](https://x) `code` a\\|b"), "Gras lien code a|b")

    def test_markdown_blocks_assign_sections_and_kinds(self) -> None:
        blocks = dc.markdown_blocks("## 3. Périmètre\n\nUn texte\nsuivi.\n\n- point\n\n| a | b |\n|---|---|\n| c | d |\n")
        self.assertEqual([(b.kind, b.text, b.section) for b in blocks], [
            ("heading", "3. Périmètre", "3. Périmètre"),
            ("paragraph", "Un texte suivi.", "3. Périmètre"),
            ("item", "point", "3. Périmètre"),
            ("row", "a | b", "3. Périmètre"),
            ("row", "c | d", "3. Périmètre"),
        ])

    def test_docx_member_markdown_has_no_title_comments_or_changes(self) -> None:
        text = dc.member_markdown("docx", docx(self.directory / "a.docx").read_bytes())
        self.assertIn("## Objet du marché", text)
        self.assertIn("| Lecteur | Réserver |", text)
        self.assertNotIn("# a.docx", text)
        self.assertNotIn("## Commentaires", text)
        self.assertNotIn("## Modifications suivies", text)

    def test_xlsx_member_markdown_renders_each_sheet_and_round_trips_pipes(self) -> None:
        path = xlsx_with(self.directory / "a.xlsx", {
            "Lots": [["Lot", "Note"], ["a|b", "x\ny"]], "Planning": [["Jalon"], ["Recette"]]})
        text = dc.member_markdown("xlsx", path.read_bytes())
        self.assertLess(text.index("## Lots"), text.index("## Planning"))
        tables = backlog_check.parse_tables(text)
        self.assertEqual([t.section for t in tables], ["Lots", "Planning"])
        self.assertEqual(tables[0].header, ["Lot", "Note"])
        self.assertEqual(tables[0].rows, [["a\\|b", "x<br>y"]])

    def test_google_sheets_values_render_like_xlsx(self) -> None:
        sheets = {"Lots": [["Lot", "Note"], ["a|b", "x\ny"]], "Planning": [["Jalon"], ["Recette"]]}
        payload = json.dumps({"sheets": [{"name": n, "rows": r} for n, r in sheets.items()]}).encode()
        self.assertEqual(dc.member_markdown("google-sheets", payload),
                         dc.member_markdown("xlsx", xlsx_with(self.directory / "a.xlsx", sheets).read_bytes()))

    def test_google_sheets_null_value_is_an_empty_cell(self) -> None:
        payload = json.dumps({"sheets": [{"name": "User Stories", "rows": [
            ["ID", "User Story", "Effort (jours idéaux)"], ["US-001", "Lister", None]]}]}).encode()
        rendered = dc.member_markdown("google-sheets", payload)
        self.assertNotIn("None", rendered)
        sheets = {"User Stories": [["ID", "User Story", "Effort (jours idéaux)"], ["US-001", "Lister", ""]]}
        self.assertEqual(rendered, dc.member_markdown(
            "xlsx", xlsx_with(self.directory / "vide.xlsx", sheets).read_bytes()))

    def test_markdown_member_reads_crlf_as_lf(self) -> None:
        self.assertEqual(dc.member_markdown("google-docs", b"a\r\nb\r\n"), "a\nb\n")

    def test_written_difference_reports_section_and_passage(self) -> None:
        base = "## 2. Objectifs\n\nGagner du temps.\n\nAutre.\n"
        current = "## 2. Objectifs\n\nGagner beaucoup de temps.\n\nAutre.\n"
        self.assertEqual(dc.written_differences(base, current), [
            {"section": "2. Objectifs", "before": "Gagner du temps.", "after": "Gagner beaucoup de temps."}])

    def test_written_difference_pairs_insertions_and_deletions(self) -> None:
        result = dc.written_differences("## A\n\nun\n\ndeux\n", "## A\n\nun\n\nnouveau\n\ntrois\n")
        self.assertEqual([(d["before"], d["after"]) for d in result],
                         [("deux", "nouveau"), (None, "trois")])
        result = dc.written_differences("## A\n\nun\n", "## A\n")
        self.assertEqual(result, [{"section": "A", "before": "un", "after": None}])

    def test_formatting_only_change_gives_no_difference(self) -> None:
        blocks = [("h1", "Titre"), "Un paragraphe.", [["a", "b"], ["c", "d"]]]
        plain = dc.member_markdown("docx", docx_with(self.directory / "p.docx", blocks).read_bytes())
        bold = dc.member_markdown("docx", docx_with(self.directory / "b.docx", blocks, bold=True).read_bytes())
        self.assertEqual(dc.differences("project-canvas", plain, bold), [])

    def test_backlog_difference_by_identifier_column_and_owner(self) -> None:
        current = BACKLOG_BASE.replace(
            "| ID | EPIC | User Story | Effort (jours idéaux) | Périmètre |\n|---|---|---|---|---|",
            "| ID | EPIC | User Story | Effort (jours idéaux) | Périmètre | Commentaire client |\n|---|---|---|---|---|---|")
        current = current.replace(
            "| US-001 | EPIC-001 | En tant que lecteur, je peux réserver | | MVP |",
            "| US-001 | EPIC-001 | En tant que lecteur, je peux réserver un livre | 3 | Hors MVP | |")
        current = current.replace("| 2 | MVP |\n| Total | | | 2 | |", "| 2 | MVP | À voir |\n| Total | | | 99 | |")
        found = {(d["id"], d["column"]): d for d in dc.backlog_differences(BACKLOG_BASE, current)}
        self.assertEqual(set(found), {("US-001", "Effort"), ("US-001", "User Story"), ("US-001", "Périmètre"),
                                      ("US-002", "Commentaire client")})
        self.assertEqual(found[("US-001", "Effort")], {
            "id": "US-001", "column": "Effort", "before": "", "after": "3", "owner": "product-backlog",
            "table": "User Stories"})
        self.assertEqual(found[("US-001", "User Story")]["owner"], "functional-design")
        self.assertEqual(found[("US-001", "Périmètre")]["after"], "Hors MVP")
        self.assertEqual(found[("US-001", "Périmètre")]["owner"], "product-backlog")
        self.assertEqual(found[("US-002", "Commentaire client")]["owner"], "product-backlog")
        self.assertEqual(found[("US-002", "Commentaire client")]["after"], "À voir")

    def test_backlog_total_row_and_differences_tables_are_ignored(self) -> None:
        current = BACKLOG_BASE.replace("| Total | | | 2 | |", "| Total | | | 7 | |")
        current += "\n## Différences V1.0 – V1.1\n\n| ID | Avant | Après |\n|---|---|---|\n| US-001 | a | b |\n"
        self.assertEqual(dc.backlog_differences(BACKLOG_BASE, current), [])

    def test_backlog_row_added_or_removed_goes_to_functional_design(self) -> None:
        added = BACKLOG_BASE.replace("| Total", "| US-003 | EPIC-001 | Nouvelle | | MVP |\n| Total")
        [item] = dc.backlog_differences(BACKLOG_BASE, added)
        self.assertEqual((item["id"], item["column"], item["before"], item["owner"]),
                         ("US-003", None, None, "functional-design"))
        self.assertIn("Nouvelle", item["after"])
        removed = BACKLOG_BASE.replace("| US-002 | EPIC-001 | En tant que lecteur, je peux annuler | 2 | MVP |\n", "")
        [item] = dc.backlog_differences(BACKLOG_BASE, removed)
        self.assertEqual((item["id"], item["column"], item["after"], item["owner"]),
                         ("US-002", None, None, "functional-design"))

    def two_tab_workbook(self, name: str, epic_a: str, epic_b: str) -> str:
        header = ["ID", "EPIC", "Effort (jours idéaux)"]
        return dc.member_markdown("xlsx", xlsx_with(self.directory / name, {
            "Vue détaillée – EPIC": [header, ["EPIC-001", "Réserver", epic_a]],
            "Vue par EPIC": [header, ["EPIC-001", "Réserver", epic_b]]}).read_bytes())

    def test_edit_in_the_by_epic_tab_is_not_hidden_by_the_epic_tab(self) -> None:
        base = self.two_tab_workbook("b.xlsx", "", "")
        current = self.two_tab_workbook("c.xlsx", "", "4")
        [item] = dc.backlog_differences(base, current)
        self.assertEqual((item["id"], item["column"], item["after"], item["table"]),
                         ("EPIC-001", "Effort", "4", "Vue par EPIC"))

    def test_two_tabs_of_one_member_changed_differently_are_a_conflict(self) -> None:
        base = self.two_tab_workbook("b.xlsx", "", "")
        different = dc.backlog_differences(base, self.two_tab_workbook("c.xlsx", "3", "5"))
        self.assertEqual(len(different), 2)
        [merged] = dc.merge_members("product-backlog", {"xlsx": different})
        self.assertTrue(merged["conflict"])
        self.assertEqual(merged["all_values"], [
            {"member": "xlsx", "table": "Vue détaillée – EPIC", "after": "3"},
            {"member": "xlsx", "table": "Vue par EPIC", "after": "5"}])
        same = dc.backlog_differences(base, self.two_tab_workbook("d.xlsx", "3", "3"))
        self.assertEqual(len(same), 1)
        [merged] = dc.merge_members("product-backlog", {"xlsx": same})
        self.assertFalse(merged["conflict"])
        self.assertEqual(len(merged["all_values"]), 1)

    def test_duplicate_id_inside_one_table_is_an_added_row(self) -> None:
        current = BACKLOG_BASE.replace("| Total", "| US-001 | EPIC-001 | Doublon | | MVP |\n| Total")
        [item] = dc.backlog_differences(BACKLOG_BASE, current)
        self.assertEqual((item["id"], item["column"], item["before"], item["owner"]),
                         ("US-001", None, None, "functional-design"))
        self.assertIn("Doublon", item["after"])

    def backlog_workbook(self, name: str, comment: str = "Première version", stray: bool = False,
                         notes: bool = False) -> str:
        stories = [["ID", "EPIC", "User Story", "Effort (jours idéaux)", "Périmètre"],
                   ["US-001", "EPIC-001", "En tant que lecteur, je peux réserver", "", "MVP"]]
        if stray:
            stories.append(["", "EPIC-001", "En tant que lecteur, je peux prolonger", "2", "MVP"])
        stories.append(["Total", "", "", "", ""])
        sheets = {
            "Cartouche": [["Propriété", "Valeur"], ["Titre", "Product Backlog"], ["Version", "1.0"], [],
                          ["Versions successives"], ["Version", "Date de livraison", "Commentaire"],
                          ["1.0", "10/12/2026", comment]],
            "Vue détaillée – User Stories": stories,
            "Paramètres": [["Paramètre", "Valeur"], ["Gestion", "Géré par `product-backlog` depuis le 12/12/2026"]],
        }
        if notes:
            sheets["Notes"] = [["À revoir avec le client"]]
        return dc.member_markdown("xlsx", xlsx_with(self.directory / name, sheets).read_bytes())

    def test_backlog_outside_identified_rows_is_compared_by_block_with_its_owner(self) -> None:
        base = self.backlog_workbook("base.xlsx")
        current = self.backlog_workbook("current.xlsx", comment="Version pour relecture", stray=True, notes=True)
        self.assertEqual(dc.differences("product-backlog", base, current), [
            {"section": "Cartouche", "before": "1.0 | 10/12/2026 | Première version",
             "after": "1.0 | 10/12/2026 | Version pour relecture", "owner": "product-backlog"},
            {"section": "Vue détaillée – User Stories", "before": None,
             "after": " | EPIC-001 | En tant que lecteur, je peux prolonger | 2 | MVP", "owner": "functional-design"},
            {"section": "Notes", "before": None, "after": "Notes", "owner": "product-backlog"},
            {"section": "Notes", "before": None, "after": "À revoir avec le client", "owner": "product-backlog"},
        ])

    def test_backlog_preamble_and_parameters_go_to_the_writer_of_the_working_file(self) -> None:
        for managed, owner in ((False, "functional-design"), (True, "product-backlog")):
            with self.subTest(managed=managed):
                base = backlog_document(managed)
                current = base.replace("reprend les EPIC du Canvas.", "reprend les EPIC validés.")
                current = current.replace("| Périmètre | MVP et Hors MVP |", "| Périmètre | MVP seul |")
                marker = "Géré par product-backlog depuis le 12/12/2026. " if managed else ""
                self.assertEqual(dc.differences("product-backlog", base, current), [
                    {"section": "Sources et versions", "before": f"{marker}Le backlog reprend les EPIC du Canvas.",
                     "after": f"{marker}Le backlog reprend les EPIC validés.", "owner": owner},
                    {"section": "Paramètres", "before": "Périmètre | MVP et Hors MVP",
                     "after": "Périmètre | MVP seul", "owner": owner},
                ])

    def test_backlog_total_row_changed_alone_gives_no_difference(self) -> None:
        base = backlog_document(True)
        self.assertEqual(dc.differences("product-backlog", base, base.replace("| Total | | | 2 | |",
                                                                              "| Total | | | 9 | |")), [])

    def test_backlog_table_present_only_in_the_snapshot_is_reported(self) -> None:
        current = backlog_document(True)
        notes = current + "\n## Notes\n\n| Note |\n|---|\n| Relancer le client |\n"
        self.assertEqual(dc.differences("product-backlog", notes, current), [
            {"section": "Notes", "before": "Notes", "after": None, "owner": "product-backlog"},
            {"section": "Notes", "before": "Note", "after": None, "owner": "product-backlog"},
            {"section": "Notes", "before": "Relancer le client", "after": None, "owner": "product-backlog"},
        ])
        carried = current + "\n## Valeurs à reporter\n\n| ID | Effort |\n|---|---|\n| US-009 | 3 |\n"
        self.assertEqual(dc.differences("product-backlog", carried, current), [
            {"section": "Valeurs à reporter", "before": "Valeurs à reporter", "after": None,
             "owner": "functional-design"},
            {"section": "Valeurs à reporter", "before": "ID | Effort", "after": None, "owner": "functional-design"},
        ])

    def test_backlog_renamed_identifier_header_is_reported(self) -> None:
        base = backlog_document(True)
        current = base.replace("| ID | EPIC | User Story |", "| Identifiant | EPIC | User Story |")
        found = dc.differences("product-backlog", base, current)
        self.assertEqual(found[0], {
            "section": "User Stories", "before": "ID | EPIC | User Story | Effort (jours idéaux) | Périmètre",
            "after": "Identifiant | EPIC | User Story | Effort (jours idéaux) | Périmètre",
            "owner": "functional-design"})
        self.assertIn("US-001 | EPIC-001 | En tant que lecteur, je peux réserver |  | MVP",
                      [item["after"] for item in found])

    def test_merge_members_groups_backlog_blocks_by_section_and_passage(self) -> None:
        block = {"section": "Cartouche", "before": "1.0 | a", "after": "1.0 | b", "owner": "product-backlog"}
        row = {"id": "US-001", "column": "Effort", "before": "", "after": "3", "owner": "product-backlog"}
        merged = dc.merge_members("product-backlog", {"markdown": [row], "xlsx": [row, block]})
        self.assertEqual(len(merged), 2)
        self.assertEqual((merged[0]["id"], merged[0]["column"]), ("US-001", "Effort"))
        self.assertEqual({key: merged[1][key] for key in ("key", "section", "owner", "before", "values", "conflict")}, {
            "key": ["Cartouche", "1.0 | a"], "section": "Cartouche", "owner": "product-backlog",
            "before": "1.0 | a", "values": {"xlsx": "1.0 | b"}, "conflict": False})
        self.assertNotIn("id", merged[1])

    def test_column_owner_ignores_scale_suffix_and_case(self) -> None:
        self.assertEqual(dc.column_owner("Effort (jours idéaux)"), "product-backlog")
        self.assertEqual(dc.column_owner("critère d'acceptation"), "functional-design")
        self.assertEqual(dc.column_owner("Acceptance criterion"), "functional-design")
        self.assertEqual(dc.column_owner("Vérifié"), "product-backlog")
        self.assertEqual(dc.column_owner("Colonne perso"), "product-backlog")

    def test_column_owner_reads_a_typographic_apostrophe_as_straight(self) -> None:
        self.assertEqual(dc.column_owner("Critère d’acceptation"), "functional-design")
        self.assertEqual(dc.column_owner("Critères d‘acceptation"), "functional-design")

    def test_merge_members_flags_two_members_changed_differently(self) -> None:
        item = lambda after: {"id": "US-001", "column": "Effort", "before": "", "after": after, "owner": "product-backlog"}  # noqa: E731
        [merged] = dc.merge_members("product-backlog", {"markdown": [item("3")], "xlsx": [item("5")]})
        self.assertTrue(merged["conflict"])
        self.assertEqual(merged["values"], {"markdown": "3", "xlsx": "5"})
        self.assertEqual(merged["all_values"], [
            {"member": "markdown", "table": None, "after": "3"}, {"member": "xlsx", "table": None, "after": "5"}])
        self.assertEqual((merged["id"], merged["column"], merged["owner"]), ("US-001", "Effort", "product-backlog"))
        [merged] = dc.merge_members("product-backlog", {"markdown": [item("3")], "xlsx": [item("3")]})
        self.assertFalse(merged["conflict"])

    def test_merge_members_groups_written_changes_by_section_and_passage(self) -> None:
        change = lambda after: {"section": "A", "before": "un", "after": after}  # noqa: E731
        insertion = {"section": "A", "before": None, "after": "neuf"}
        merged = dc.merge_members("project-canvas", {
            "markdown": [change("deux"), insertion], "docx": [change("deux"), insertion], "google-docs": [change("trois")]})
        self.assertEqual(len(merged), 2)
        self.assertTrue(merged[0]["conflict"])
        self.assertEqual(merged[0]["section"], "A")
        self.assertFalse(merged[1]["conflict"])
        self.assertEqual(merged[1]["values"], {"markdown": "neuf", "docx": "neuf"})
        self.assertTrue(all(entry["table"] is None for item in merged for entry in item["all_values"]))

    def test_verify_docx_finds_every_paragraph_and_cell_in_order(self) -> None:
        good = functional_word(self.directory / "ok.docx").read_bytes()
        self.assertEqual(dc.missing_in_docx(FUNCTIONAL, good), [])
        no_cell = functional_word(self.directory / "cell.docx", archiviste=False).read_bytes()
        self.assertEqual(dc.missing_in_docx(FUNCTIONAL, no_cell), ["Archiviste", "À rédiger"])
        swapped = functional_word(self.directory / "swap.docx", swap=True).read_bytes()
        self.assertEqual(dc.missing_in_docx(FUNCTIONAL, swapped), ["Second paragraphe."])

    def test_verify_docx_requires_the_header_values(self) -> None:
        word = functional_word(self.directory / "v.docx", version=False).read_bytes()
        self.assertEqual(dc.missing_in_docx(FUNCTIONAL, word), ["1.0"])

    def test_unreadable_docx_is_a_clean_error(self) -> None:
        with self.assertRaises(dc.DocumentContentError):
            dc.member_markdown("docx", b"not a zip")
        with self.assertRaises(dc.DocumentContentError):
            dc.member_markdown("xlsx", b"not a zip")
        with self.assertRaises(dc.DocumentContentError):
            dc.member_markdown("google-sheets", b"{not json")
        markdown = self.directory / "a.md"
        markdown.write_text(FUNCTIONAL, encoding="utf-8")
        broken = self.directory / "a.docx"
        broken.write_bytes(b"not a zip")
        result = self.run_cli("verify-docx", "--markdown", str(markdown), "--docx", str(broken))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)["status"], "error")

    def test_corrupted_deflate_is_a_clean_error(self) -> None:
        import zipfile
        path = self.directory / "c.docx"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("word/document.xml", "<w:document>" + "x" * 5000 + "</w:document>")
        raw = bytearray(path.read_bytes())
        for offset in range(47, 55):
            raw[offset] ^= 0xFF
        path.write_bytes(bytes(raw))
        with self.assertRaises(dc.DocumentContentError):
            dc.member_markdown("docx", path.read_bytes())
        markdown = self.directory / "a.md"
        markdown.write_text(FUNCTIONAL, encoding="utf-8")
        result = self.run_cli("verify-docx", "--markdown", str(markdown), "--docx", str(path))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "error")

    def test_verify_docx_cli_reports_ok_and_mismatch(self) -> None:
        markdown = self.directory / "a.md"
        markdown.write_text(FUNCTIONAL, encoding="utf-8")
        good = functional_word(self.directory / "ok.docx")
        result = self.run_cli("verify-docx", "--markdown", str(markdown), "--docx", str(good))
        self.assertEqual((result.returncode, json.loads(result.stdout)), (0, {"status": "ok", "missing": []}))
        bad = functional_word(self.directory / "bad.docx", version=False)
        result = self.run_cli("verify-docx", "--markdown", str(markdown), "--docx", str(bad))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout), {"status": "mismatch", "missing": ["1.0"]})

    def test_diff_files_cli(self) -> None:
        base, current = self.directory / "base.md", self.directory / "current.md"
        base.write_text("## A\n\nun\n", encoding="utf-8")
        current.write_text("## A\n\ndeux\n", encoding="utf-8")
        result = self.run_cli("diff-files", "--deliverable", "project-canvas", "--base", str(base),
                              "--current", str(current))
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["status"], "ok")
        self.assertEqual(output["differences"], [{"section": "A", "before": "un", "after": "deux"}])


if __name__ == "__main__":
    unittest.main()
