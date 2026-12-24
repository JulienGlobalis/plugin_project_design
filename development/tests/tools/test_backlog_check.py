from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = REPOSITORY_ROOT / "plugins/project-design/skills/project-design/scripts"
sys.path.insert(0, str(SCRIPTS))

import backlog_check  # noqa: E402
from backlog_check import check_markdown  # noqa: E402


HEADER = """# Product Backlog — Démo

| Propriété | Valeur |
|---|---|
| Titre | Product Backlog |
| Sous-titre | Démo |
| Version | 1.0 |
| Date de la version | 10/12/2026 |

**Documents de référence**

| Document | Description du document | Date |
|---|---|---|
| Cahier des charges Démo | Besoin initial du client | 01/12/2026 |

**Versions successives**

| Version | Date de livraison | Commentaire |
|---|---|---|
| 1.0 | 10/12/2026 | Première version |

Backlog de démonstration.

**Paramètres**

| Paramètre | Valeur |
|---|---|
| Périmètre | MVP et Hors MVP |
| Fonctionnalités non reprises | US-004 |
"""

EPIC_COLUMNS = (
    "| ID | Application | Module | EPIC | Description | User Stories | Source "
    "| Valeur (taille T-shirt) | Effort (jours idéaux) | Priorité (1 à 5) | Périmètre |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|\n"
)

EPIC_ROWS = {
    "EPIC-001": "| EPIC-001 | Portail | Demandes | Gérer les demandes | • Suivre et déposer | • US-001 Lister les demandes<br>• US-002 Créer une demande | • Cahier des charges Démo (§2 p.3-4) | M | 5 | 1 | MVP |",
    "EPIC-002": "| EPIC-002 | Portail | Export | Exporter les demandes | • Export | • US-003 Exporter les demandes | • Cahier des charges Démo (§4 p.8) |  | 1 |  | Hors MVP |",
}

US_COLUMNS = (
    "| ID | EPIC | User Story | Critère d'acceptation | Informations complémentaires | Source "
    "| Valeur (taille T-shirt) | Effort (jours idéaux) | Priorité (1 à 5) | Périmètre |\n"
    "|---|---|---|---|---|---|---|---|---|---|\n"
)

US_ROWS = {
    "US-001": "| US-001 | EPIC-001 Gérer les demandes | En tant qu'Usager, je peux lister les demandes dans l'objectif de suivre mes demandes | • La liste affiche mes demandes | Type : liste/filtre | • Conception fonctionnelle (§3.1) | M | 2 | 1 | MVP |",
    "US-002": "| US-002 | EPIC-001 Gérer les demandes | En tant qu'Usager, je peux créer une demande dans l'objectif de déposer une demande | • La demande est enregistrée | Type : écran de saisie | • Conception fonctionnelle (§3.2) |  | 3 |  | MVP |",
    "US-003": "| US-003 | EPIC-002 Exporter les demandes | En tant qu'Agent, je peux exporter les demandes dans l'objectif de ***\\<A VALIDER\\>*** | • Le fichier contient les demandes filtrées | Type : export | • Conception fonctionnelle (§3.3) |  | 1 |  | Hors MVP |",
}

INVENTORY = """# Conception fonctionnelle — Démo

## 2. Spécifications générales

### 2.1 Produits, modules et fonctionnalités

| Application | Module | Fonctionnalités |
| --- | --- | --- |
| Portail | Demandes | • [US-001](#a) — Lister les demandes<br>• [US-002](#b) — Créer une demande |
| Portail | Export | • [US-003](#c) — Exporter les demandes<br>• US-004 — Archiver |

### 2.2 Processus globaux

US-099 cité ici seulement.
"""

OLD_LAYOUT = HEADER + """
## MVP

| ID | Application | Module | EPIC | Profils | User Story | Objectif | Informations complémentaires | Écart | FNC | Source | Valeur | Effort | Priorité |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US-001 | Portail | Demandes | Gérer les demandes | Usager | Lister les demandes | Suivre | Type : liste |  | FNC-001 | Cahier des charges Démo | M | 2 | 1 |
"""


def backlog(rows: dict[str, str] | None = None, epics: dict[str, str] | None = None,
            header: str = HEADER, extra: str = "", drop: str | None = None,
            extra_us: str | None = None) -> str:
    rows = dict(US_ROWS) if rows is None else dict(rows)
    epics = dict(EPIC_ROWS) if epics is None else epics
    if drop:
        rows.pop(drop)
    if extra_us:
        rows[extra_us] = US_ROWS["US-003"].replace("US-003", extra_us)
    return (
        header
        + "\n## EPIC\n\n" + EPIC_COLUMNS + "\n".join(epics.values()) + "\n"
        + "\n## User Stories\n\n" + US_COLUMNS + "\n".join(rows.values()) + "\n"
        + extra
    )


def with_story_text(text: str) -> str:
    rows = dict(US_ROWS)
    rows["US-003"] = rows["US-003"].replace("dans l'objectif de ***\\<A VALIDER\\>***", text)
    return backlog(rows)


def listing_us003_under_epic001() -> str:
    epics = dict(EPIC_ROWS)
    epics["EPIC-001"] = epics["EPIC-001"].replace("• US-002 Créer une demande", "• US-002 Créer une demande<br>• US-003 Exporter les demandes")
    epics["EPIC-002"] = epics["EPIC-002"].replace("• US-003 Exporter les demandes", "")
    return backlog(epics=epics)


def blank(row: str) -> str:
    """The same row with its Valeur, Effort, and Priorité cells empty."""
    import re
    return re.sub(r"\|[^|]*\|[^|]*\|[^|]*\| (MVP|Hors MVP) \|$", r"|  |  |  | \1 |", row)


OLD_MANAGED = HEADER + """
## MVP

| ID | Application | Module | EPIC | Profils | User Story | Objectif | Informations complémentaires | Écart | FNC | Source | Valeur (taille T-shirt) | Effort (jours idéaux) | Priorité (1 à 5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| US-007 | Portail | Demandes | Gérer les demandes | Usager | Lister les demandes | Suivre | Type : liste/filtre |  | FNC-001 | Cahier des charges Démo | M | 2 | 1 |
| US-008 | Portail | Demandes | Gérer les demandes | Usager | Créer et exporter | Déposer | Type : écran de saisie |  | FNC-002<br>FNC-003 | Cahier des charges Démo | S |  |  |
"""

CARRY_OLD = ("\n## Valeurs à reporter\n\n| ID | Effort | Valeur | Priorité |\n"
             "|---|---|---|---|\n| US-008 (FNC-002, FNC-003) |  | S |  |\n")


def converted(values_on: str = "US-001", extra: str = "") -> str:
    rows = {key: blank(row) for key, row in US_ROWS.items()}
    rows[values_on] = rows[values_on].replace("|  |  |  | ", "| M | 2 | 1 | ", 1)
    epics = {key: blank(row) for key, row in EPIC_ROWS.items()}
    return backlog(rows, epics, extra=extra)


def codes(issues) -> list[str]:
    return [issue.code for issue in issues]


CARRY = ("\n## Valeurs à reporter\n\n| US | Effort | Valeur | Priorité |\n"
         "|---|---|---|---|\n| US-001 | 2 |  |  |\n")


class ScriptSourceTests(unittest.TestCase):
    def test_script_compiles_without_warnings(self) -> None:
        import warnings
        source = (SCRIPTS / "backlog_check.py").read_text(encoding="utf-8")
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            compile(source, "backlog_check.py", "exec")


class MarkdownCheckTests(unittest.TestCase):
    def test_valid_backlog_has_no_issue(self) -> None:
        self.assertEqual(check_markdown(backlog(), INVENTORY), [])

    def test_row_with_wrong_column_count(self) -> None:
        rows = dict(US_ROWS)
        rows["US-002"] = rows["US-002"].replace(" Type : écran de saisie |", "")
        self.assertEqual(codes(check_markdown(backlog(rows), INVENTORY)), ["column-count"])

    def test_duplicate_us_id(self) -> None:
        rows = dict(US_ROWS)
        rows["US-002"] = rows["US-002"].replace("| US-002 |", "| US-001 |")
        self.assertIn("duplicate-id", codes(check_markdown(backlog(rows))))
        epics = dict(EPIC_ROWS)
        epics["EPIC-002"] = epics["EPIC-002"].replace("| EPIC-002 |", "| EPIC-001 |")
        self.assertIn("duplicate-id", codes(check_markdown(backlog(epics=epics))))

    def test_old_layout_is_reported(self) -> None:
        self.assertIn("old-layout", codes(check_markdown(OLD_LAYOUT)))

    def test_functional_design_with_fnc_is_reported(self) -> None:
        issues = codes(check_markdown(backlog(), INVENTORY.replace("US-", "FNC-")))
        self.assertIn("fd-old-identifiers", issues)
        self.assertNotIn("unknown-us", issues)

    def test_unescaped_validation_marker(self) -> None:
        self.assertIn("unescaped-marker",
                      codes(check_markdown(with_story_text("dans l'objectif de ***<A VALIDER>***"))))

    def test_escaped_validation_marker_is_valid(self) -> None:
        self.assertEqual([], codes(check_markdown(with_story_text("dans l'objectif de ***\\<A VALIDER\\>***"))))

    def test_epic_story_mismatch(self) -> None:
        self.assertIn("epic-story-mismatch", codes(check_markdown(listing_us003_under_epic001())))

    def test_invalid_scope_value(self) -> None:
        self.assertIn("scope-value", codes(check_markdown(backlog().replace("| Hors MVP |", "| Hors-MVP |", 1))))

    def test_two_table_layout_is_required(self) -> None:
        epic_only = HEADER + "\n## User Stories\n\n" + US_COLUMNS + "\n".join(US_ROWS.values()) + "\n"
        self.assertIn("missing-table", codes(check_markdown(epic_only)))
        renamed = backlog().replace("| Priorité (1 à 5) | Périmètre |", "| Priorité (1 à 5) | Portée |")
        self.assertIn("missing-column", codes(check_markdown(renamed)))

    def test_listed_story_without_row_and_unknown_epic(self) -> None:
        epics = dict(EPIC_ROWS)
        epics["EPIC-002"] = epics["EPIC-002"].replace("• US-003 Exporter les demandes",
                                                      "• US-003 Exporter les demandes<br>• US-009 Archiver")
        self.assertEqual(codes(check_markdown(backlog(epics=epics))), ["story-without-row"])
        rows = dict(US_ROWS)
        rows["US-003"] = rows["US-003"].replace("EPIC-002 Exporter", "EPIC-009 Exporter")
        self.assertIn("unknown-epic", codes(check_markdown(backlog(rows))))
        rows["US-003"] = rows["US-003"].replace("EPIC-009 Exporter", "Exporter")
        self.assertIn("unknown-epic", codes(check_markdown(backlog(rows))))

    def test_epic_scope_follows_its_stories(self) -> None:
        epics = dict(EPIC_ROWS)
        epics["EPIC-001"] = epics["EPIC-001"].replace("| MVP |", "| Hors MVP |")
        self.assertEqual(codes(check_markdown(backlog(epics=epics))), ["epic-scope"])
        rows = dict(US_ROWS)
        rows["US-002"] = rows["US-002"].replace("| MVP |", "| Hors MVP |")
        self.assertEqual(check_markdown(backlog(rows)), [])

    def test_us_missing_from_backlog(self) -> None:
        issues = check_markdown(backlog(drop="US-002"), INVENTORY)
        self.assertIn("missing-us", codes(issues))
        text = backlog().replace("| Fonctionnalités non reprises | US-004 |\n", "")
        issues = check_markdown(text, INVENTORY)
        self.assertEqual(codes(issues), ["missing-us"])
        self.assertIn("US-004", issues[0].message)

    def test_us_unknown_to_inventory(self) -> None:
        self.assertIn("unknown-us", codes(check_markdown(backlog(extra_us="US-099"), INVENTORY)))

    def test_withdrawn_feature_is_not_required(self) -> None:
        inventory = INVENTORY.replace("• US-004 — Archiver", "• US-004 — Archiver (retirée)")
        text = backlog().replace("| Fonctionnalités non reprises | US-004 |\n", "")
        self.assertEqual(check_markdown(text, inventory), [])

    def test_source_citing_the_canvas(self) -> None:
        rows = dict(US_ROWS)
        rows["US-001"] = rows["US-001"].replace("• Conception fonctionnelle (§3.1)", "• Project Canvas (§5.2)")
        self.assertEqual(codes(check_markdown(backlog(rows))), ["canvas-cited"])
        header = HEADER.replace(
            "| Cahier des charges Démo | Besoin initial du client | 01/12/2026 |",
            "| Cahier des charges Démo | Besoin initial du client | 01/12/2026 |\n"
            "| Project Canvas — Démo (version 1.0) | Cadrage | 02/12/2026 |",
        )
        self.assertEqual(codes(check_markdown(backlog(header=header))), ["canvas-cited"])

    def test_question_pointer_cites_the_canvas(self) -> None:
        rows = dict(US_ROWS)
        rows["US-001"] = rows["US-001"].replace("(§3.1)", "(§3.1) (question 2)")
        self.assertEqual(codes(check_markdown(backlog(rows))), ["canvas-cited"])

    def test_user_added_verified_column_is_kept_and_never_written(self) -> None:
        added = backlog().replace("| Source | Valeur (taille T-shirt)", "| Source | Vérifié | Valeur (taille T-shirt)", 1)
        added = added.replace("|---|---|---|---|---|---|---|---|---|---|---|\n| EPIC-001",
                              "|---|---|---|---|---|---|---|---|---|---|---|---|\n| EPIC-001", 1)
        added = added.replace("(§2 p.3-4) | M |", "(§2 p.3-4) |  | M |").replace("(§4 p.8) |  | 1 |", "(§4 p.8) |  |  | 1 |")
        self.assertEqual(check_markdown(added), [])
        written = added.replace("(§2 p.3-4) |  | M |", "(§2 p.3-4) | Oui | M |")
        self.assertEqual(codes(check_markdown(written, previous=added)), ["user-column-written"])
        self.assertEqual(codes(check_markdown(added, previous=written)), ["user-value-lost"])

    def test_epic_table_total(self) -> None:
        total = "| **Total** |  |  |  |  |  |  |  | **{}** |  |  |"
        good = backlog().replace("| Hors MVP |\n\n## User Stories", "| Hors MVP |\n" + total.format(6) + "\n\n## User Stories")
        self.assertEqual(check_markdown(good), [])
        bad = backlog().replace("| Hors MVP |\n\n## User Stories", "| Hors MVP |\n" + total.format(9) + "\n\n## User Stories")
        self.assertEqual(codes(check_markdown(bad)), ["total-mismatch"])

    def test_lost_user_value_is_reported(self) -> None:
        rows = dict(US_ROWS)
        rows["US-001"] = rows["US-001"].replace("| M | 2 | 1 |", "| M |  | 1 |")
        self.assertEqual(codes(check_markdown(backlog(rows), previous=backlog())), ["user-value-lost"])
        self.assertEqual(check_markdown(backlog(rows, extra=CARRY), previous=backlog()), [])

    def test_changed_user_value_is_reported(self) -> None:
        rows = dict(US_ROWS)
        rows["US-001"] = rows["US-001"].replace("| M | 2 | 1 |", "| L | 2 | 1 |")
        self.assertEqual(codes(check_markdown(backlog(rows), previous=backlog())), ["user-value-lost"])
        epics = dict(EPIC_ROWS)
        epics["EPIC-001"] = epics["EPIC-001"].replace("| M | 5 | 1 |", "| M | 7 | 1 |")
        self.assertEqual(codes(check_markdown(backlog(epics=epics), previous=backlog())), ["user-value-lost"])

    def test_seeded_values_follow_their_user_story(self) -> None:
        seeded = HEADER + """
## MVP

| ID | Application | Module | EPIC | Fonctionnalité | Description succincte | Profil | Source | Vérifié | Effort (jours idéaux) | Valeur (taille T-shirt) | Priorité (1 à 5) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| US-001 | Portail | Demandes | Gérer les demandes | Lister les demandes | Liste | Usager | Cahier des charges Démo | Oui | 2 | M | 1 |

## Hors MVP

| ID | Application | Module | EPIC | Fonctionnalité | Description succincte | Profil | Source | Vérifié | Effort (jours idéaux) | Valeur (taille T-shirt) | Priorité (1 à 5) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| US-004 | Portail | Export | Exporter les demandes | Archiver | Archive | Agent | Cahier des charges Démo |  | 4 |  |  |
"""
        rows = {key: blank(row) for key, row in US_ROWS.items()}
        rows["US-001"] = US_ROWS["US-001"]
        epics = {key: blank(row) for key, row in EPIC_ROWS.items()}
        issues = check_markdown(backlog(rows, epics), previous=seeded)
        self.assertEqual(codes(issues), ["user-value-lost", "user-value-lost"])
        messages = " ".join(issue.message for issue in issues)
        self.assertIn("Vérifié", messages)
        self.assertIn("US-004", messages)

    def test_old_managed_layout_values_follow_their_feature(self) -> None:
        self.assertEqual(check_markdown(converted("US-001", CARRY_OLD), previous=OLD_MANAGED), [])
        wrong = codes(check_markdown(converted("US-003", CARRY_OLD), previous=OLD_MANAGED))
        self.assertIn("user-value-lost", wrong)
        self.assertIn("user-column-written", wrong)
        self.assertIn("user-value-lost", codes(check_markdown(converted("US-001"), previous=OLD_MANAGED)))

    def test_takeover_writes_no_user_value(self) -> None:
        seeded = HEADER + """
## MVP

| ID | Application | Module | EPIC | Fonctionnalité | Description succincte | Profil | Source | Vérifié | Effort (jours idéaux) | Valeur (taille T-shirt) | Priorité (1 à 5) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| US-001 | Portail | Demandes | Gérer les demandes | Lister | Liste | Usager | Cahier des charges Démo |  | 2 | M | 1 |
| US-002 | Portail | Demandes | Gérer les demandes | Créer | Saisie | Usager | Cahier des charges Démo |  |  |  |  |

## Hors MVP

| ID | Application | Module | EPIC | Fonctionnalité | Description succincte | Profil | Source | Vérifié | Effort (jours idéaux) | Valeur (taille T-shirt) | Priorité (1 à 5) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| US-003 | Portail | Export | Exporter les demandes | Exporter | Export | Agent | Cahier des charges Démo |  |  |  |  |
"""
        self.assertEqual(check_markdown(converted("US-001"), previous=seeded), [])
        rows = {key: blank(row) for key, row in US_ROWS.items()}
        rows["US-001"] = US_ROWS["US-001"]
        rows["US-002"] = rows["US-002"].replace("|  |  |  | MVP |", "| S |  |  | MVP |")
        self.assertEqual(codes(check_markdown(backlog(rows, {k: blank(v) for k, v in EPIC_ROWS.items()}),
                                              previous=seeded)), ["user-column-written"])
        self.assertIn("user-column-written", codes(check_markdown(backlog(rows), previous=seeded)))

    def test_accepted_import_is_not_reported(self) -> None:
        rows = dict(US_ROWS)
        rows["US-001"] = rows["US-001"].replace("| M | 2 | 1 |", "| M | 4 | 1 |")
        rows["US-002"] = rows["US-002"].replace("|  | 3 |  |", "| S | 3 |  |")
        self.assertEqual(sorted(set(codes(check_markdown(backlog(rows), previous=backlog())))),
                         ["user-column-written", "user-value-lost"])
        self.assertEqual(check_markdown(backlog(rows), previous=backlog(), accepted={"US-001", "US-002"}), [])

    def test_dropped_reported_value_is_lost(self) -> None:
        rows = dict(US_ROWS)
        rows["US-001"] = rows["US-001"].replace("| M | 2 | 1 |", "| M |  | 1 |")
        issues = check_markdown(backlog(rows), previous=backlog(rows, extra=CARRY))
        self.assertEqual(codes(issues), ["user-value-lost"])
        self.assertIn("US-001", issues[0].message)

    def test_reported_value_moved_back_to_its_row(self) -> None:
        rows = dict(US_ROWS)
        rows["US-001"] = rows["US-001"].replace("| M | 2 | 1 |", "| M |  | 1 |")
        self.assertEqual(check_markdown(backlog(), previous=backlog(rows, extra=CARRY)), [])

    def test_empty_user_column_written(self) -> None:
        rows = dict(US_ROWS)
        rows["US-002"] = rows["US-002"].replace("|  | 3 |  |", "| S | 3 |  |")
        issues = check_markdown(backlog(rows), previous=backlog())
        self.assertEqual(codes(issues), ["user-column-written"])
        self.assertIn("US-002", issues[0].message)

    def test_identifier_changed_without_renumbering(self) -> None:
        rows = dict(US_ROWS)
        rows["US-003"] = rows["US-003"].replace("| US-003 |", "| US-005 |")
        epics = dict(EPIC_ROWS)
        epics["EPIC-002"] = epics["EPIC-002"].replace("US-003", "US-005")
        self.assertIn("id-changed", codes(check_markdown(backlog(rows, epics), previous=backlog())))
        epics = dict(EPIC_ROWS)
        epics["EPIC-002"] = epics["EPIC-002"].replace("| EPIC-002 |", "| EPIC-003 |")
        rows = {key: value.replace("EPIC-002", "EPIC-003") for key, value in US_ROWS.items()}
        self.assertIn("id-changed", codes(check_markdown(backlog(rows, epics), previous=backlog())))

    def test_escaped_pipe_keeps_column_count(self) -> None:
        rows = dict(US_ROWS)
        rows["US-001"] = rows["US-001"].replace("Type : liste/filtre", "Type : liste/filtre \\| tri<br>• Règles : aucune")
        self.assertEqual(check_markdown(backlog(rows), INVENTORY), [])

    def test_old_reference_format_is_reported(self) -> None:
        header = HEADER.replace(
            "| Document | Description du document | Date |\n|---|---|---|\n"
            "| Cahier des charges Démo | Besoin initial du client | 01/12/2026 |",
            "| Document | Date |\n|---|---|\n| Cahier des charges Démo | 01/12/2026 |",
        )
        self.assertEqual(codes(check_markdown(backlog(header=header))), ["references-format"])

    def test_difference_table_inside_the_backlog_is_reported(self) -> None:
        differences = (
            "\n## Différences V1.0 – V2.0\n\n| Élément | V1.0 | V2.0 |\n|---|---|---|\n"
            "| US-001 | Lister | **Lister et trier** |\n"
        )
        issues = check_markdown(backlog() + differences, INVENTORY)
        self.assertEqual(codes(issues), ["differences-in-artefact"])
        self.assertIn("separate file", issues[0].message)

    def test_parse_header_reads_the_cartouche(self) -> None:
        header = backlog_check.parse_header(backlog())
        self.assertEqual(header["title"], "Product Backlog")
        self.assertEqual(header["subtitle"], "Démo")
        self.assertEqual(header["version"], "1.0")
        self.assertEqual(header["date"], "10/12/2026")
        self.assertEqual(header["references"], [["Cahier des charges Démo", "Besoin initial du client", "01/12/2026"]])
        self.assertEqual(header["versions"], [["1.0", "10/12/2026", "Première version"]])

    def test_cli_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            good = Path(directory) / "good.md"
            good.write_text(backlog(), encoding="utf-8")
            bad = Path(directory) / "bad.md"
            bad.write_text(backlog().replace("| Hors MVP |", "| Hors-MVP |", 1), encoding="utf-8")
            script = str(SCRIPTS / "backlog_check.py")

            def run(*arguments: str) -> subprocess.CompletedProcess:
                return subprocess.run([sys.executable, "-I", script, *arguments], cwd=directory,
                                      capture_output=True, text=True, check=False)

            self.assertEqual(run("markdown", str(good)).returncode, 0)
            result = run("markdown", str(bad))
            self.assertEqual(result.returncode, 1)
            self.assertIn('"scope-value"', result.stdout)
            self.assertEqual(run("markdown", str(Path(directory) / "absent.md")).returncode, 2)

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
RELS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
WORD = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
RED_RUN = '<r><rPr><color rgb="FFC00000"/></rPr><t>{}</t></r>'
FROZEN = '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" state="frozen"/></sheetView></sheetViews>'
STYLES = (f'<styleSheet xmlns="{MAIN}"><fonts count="2"><font/><font><color rgb="FFC00000"/></font></fonts>'
          '<cellXfs count="2"><xf fontId="0"/><xf fontId="1"/></cellXfs></styleSheet>')


class Book:
    """Minimal workbook writer: cells hold shared strings, numbers or formulas."""

    def __init__(self) -> None:
        self.shared: list[str] = []
        self.sheets: list[tuple[str, str]] = []

    def text(self, value: str, rich: bool = False) -> str:
        self.shared.append(value if rich else f"<t>{value}</t>")
        return str(len(self.shared) - 1)

    def sheet(self, name: str, rows: list[list], view: bool = True, merged: bool = False,
              filtered: bool = True, frozen: bool = True) -> None:
        xml_rows = []
        for number, row in enumerate(rows, start=1):
            cells = []
            for column, value in enumerate(row):
                ref = f"{chr(65 + column)}{number}"
                if isinstance(value, tuple) and value[0] == "f":
                    cells.append(f'<c r="{ref}"><f>{value[1]}</f><v>0</v></c>')
                elif isinstance(value, tuple) and value[0] == "red":
                    cells.append(f'<c r="{ref}" s="1" t="s"><v>{self.text(value[1])}</v></c>')
                elif isinstance(value, tuple) and value[0] == "rich":
                    cells.append(f'<c r="{ref}" t="s"><v>{self.text(value[1], rich=True)}</v></c>')
                elif isinstance(value, (int, float)):
                    cells.append(f'<c r="{ref}"><v>{value}</v></c>')
                elif value:
                    cells.append(f'<c r="{ref}" t="s"><v>{self.text(value)}</v></c>')
            xml_rows.append(f'<row r="{number}">{"".join(cells)}</row>')
        body = (FROZEN if view and frozen else "") + f'<sheetData>{"".join(xml_rows)}</sheetData>'
        if view and filtered:
            body += '<autoFilter ref="A1:D3"/>'
        if merged:
            body += '<mergeCells count="1"><mergeCell ref="A1:B1"/></mergeCells>'
        self.sheets.append((name, f'<worksheet xmlns="{MAIN}">{body}</worksheet>'))

    def save(self, path: Path) -> Path:
        import zipfile
        with zipfile.ZipFile(path, "w") as archive:
            sheets = "".join(f'<sheet name="{name}" sheetId="{i}" r:id="rId{i}"/>'
                             for i, (name, _) in enumerate(self.sheets, start=1))
            archive.writestr("xl/workbook.xml", f'<workbook xmlns="{MAIN}" xmlns:r="{RELS}"><sheets>{sheets}</sheets></workbook>')
            rels = "".join(f'<Relationship Id="rId{i}" Type="{RELS}/worksheet" Target="worksheets/sheet{i}.xml"/>'
                           for i in range(1, len(self.sheets) + 1))
            archive.writestr("xl/_rels/workbook.xml.rels", f'<Relationships xmlns="{PKG}">{rels}</Relationships>')
            for i, (_, xml) in enumerate(self.sheets, start=1):
                archive.writestr(f"xl/worksheets/sheet{i}.xml", xml)
            strings = "".join(f"<si>{value}</si>" for value in self.shared)
            archive.writestr("xl/sharedStrings.xml", f'<sst xmlns="{MAIN}">{strings}</sst>')
            archive.writestr("xl/styles.xml", STYLES)
        return path


CARTOUCHE = [
    ["Propriété", "Valeur"], ["Titre", "Product Backlog"], ["Sous-titre", "Démo"],
    ["Version", "1.0"], ["Date de la version", "10/12/2026"], [],
    ["Document", "Description du document", "Date"],
    ["Cahier des charges Démo", "Besoin initial du client", "01/12/2026"], [],
    ["Version", "Date de livraison", "Commentaire"], ["1.0", "10/12/2026", "Première version"],
]
DETAIL = [["ID", "EPIC", "User Story", "Effort (jours idéaux)"],
          ["US-001", "Gérer les demandes", "Lister les demandes", 2],
          ["US-002", "Gérer les demandes", ("rich", "Créer une demande " + RED_RUN.format("*")), 3],
          ["US-003", "Exporter les demandes", "Exporter les demandes", 1],
          ["Total", "", "", ("f", "SUM(D2:D4)")]]
BY_EPIC = [["Module", "EPIC", "Nb d'éléments", "Effort (jours idéaux)"],
           ["Demandes", "Gérer les demandes", 2, 5],
           ["Export", "Exporter les demandes", 1, 1],
           ["Total", "", ("f", "SUM(C2:C3)"), ("f", "SUM(D2:D3)")]]
CLIENT = [["EPIC", "User Story", "Public cible"],
          ["Gérer les demandes", "Lister les demandes", "Usagers"]]
DIFFERENCES = [["Élément", "V1.0", "V2.0"],
               ["US-002", "Effort 3", ("rich", "Effort " + RED_RUN.format("5"))]]
NAME = "Product Backlog – Démo – v1.0.xlsx"
CLIENT_NAME = "Product Backlog – Démo – v1.0 – client.xlsx"


def workbook(directory: str, name: str = NAME, **changes) -> Path:
    book = Book()
    sheets = changes.get("sheets") or [
        ("Cartouche", changes.get("cartouche", CARTOUCHE), {"view": False, "merged": changes.get("merge_cartouche", False)}),
        ("Vue détaillée", changes.get("detail", DETAIL), changes.get("detail_options", {})),
        ("Vue par EPIC", changes.get("by_epic", BY_EPIC), {}),
        ("Différences V1.0 – V2.0", changes.get("differences", DIFFERENCES), {"view": False}),
    ]
    for sheet_name, rows, options in sheets:
        book.sheet(sheet_name, rows, **options)
    return book.save(Path(directory) / name)


def client_workbook(directory: str, client=None, differences=None) -> Path:
    cartouche = CARTOUCHE[:7] + CARTOUCHE[8:]
    sheets = [("Cartouche", cartouche, {"view": False}), ("Version client", client or CLIENT, {})]
    if differences:
        sheets.append(("Différences V1.0 – V2.0", differences, {"view": False}))
    return workbook(directory, name=CLIENT_NAME, sheets=sheets)


def make_docx(directory: str, body: str, name: str = "Product Backlog – Démo – v1.0.docx") -> Path:
    import zipfile
    path = Path(directory) / name
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", f'<w:document xmlns:w="{WORD}"><w:body>{body}</w:body></w:document>')
    return path


def paragraph(text: str) -> str:
    return f"<w:p><w:r><w:t>{text}</w:t></w:r></w:p>"


def word_table(rows: list[list[str]], span: bool = False) -> str:
    out = []
    for row in rows:
        properties = '<w:tcPr><w:gridSpan w:val="2"/></w:tcPr>' if span else ""
        cells = "".join(f"<w:tc>{properties}{paragraph(cell)}</w:tc>" for cell in row)
        out.append(f"<w:tr>{cells}</w:tr>")
    return f"<w:tbl>{''.join(out)}</w:tbl>"


VALID_DOCX = (paragraph("Product Backlog") + paragraph("Démo") + paragraph("Version 1.0")
              + paragraph("10/12/2026") + paragraph("Sources et versions")
              + word_table(CARTOUCHE[6:8]) + word_table(CARTOUCHE[9:]))


class RenderedDocumentTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.backlog = backlog()

    def xlsx(self, **changes) -> list[str]:
        return codes(backlog_check.check_xlsx(workbook(self.directory.name, **changes), self.backlog))

    def test_valid_workbook_has_no_issue(self) -> None:
        self.assertEqual(self.xlsx(), [])

    def test_expected_file_name(self) -> None:
        header = backlog_check.parse_header(self.backlog)
        self.assertEqual(backlog_check.expected_file_name(header, "xlsx"), NAME)
        header["version"] = "Aucune version transmise"
        self.assertEqual(backlog_check.expected_file_name(header, "xlsx"), "Product Backlog – Démo.xlsx")

    def test_merged_cell_anywhere(self) -> None:
        self.assertEqual(self.xlsx(merge_cartouche=True), ["merged-cells"])
        self.assertEqual(self.xlsx(detail_options={"merged": True}), ["merged-cells"])

    def test_cartouche_not_first(self) -> None:
        sheets = [("Vue détaillée", DETAIL, {}), ("Cartouche", CARTOUCHE, {"view": False})]
        self.assertEqual(self.xlsx(sheets=sheets), ["cartouche-not-first"])

    def test_view_without_frozen_row_or_filter(self) -> None:
        self.assertEqual(self.xlsx(detail_options={"frozen": False}), ["header-row-not-frozen"])
        self.assertEqual(self.xlsx(detail_options={"filtered": False}), ["header-row-not-filtered"])

    def test_rich_text_cartouche_matches(self) -> None:
        rich = [list(row) for row in CARTOUCHE]
        rich[1][1] = ("rich", "<r><t>Product </t></r><r><t>Backlog</t></r>")
        self.assertEqual(self.xlsx(cartouche=rich), [])
        wrong = [list(row) for row in CARTOUCHE]
        wrong[3][1] = "2.0"
        self.assertEqual(self.xlsx(cartouche=wrong), ["cartouche-mismatch"])

    def test_wrong_file_name(self) -> None:
        self.assertEqual(self.xlsx(name="backlog.xlsx"), ["file-name"])

    def client(self, **changes) -> list[str]:
        path = client_workbook(self.directory.name, **changes)
        return codes(backlog_check.check_xlsx(path, self.backlog, client=True))

    def test_client_view_with_internal_id_or_proposal(self) -> None:
        self.assertEqual(self.client(), [])
        self.assertEqual(self.client(client=CLIENT + [["Gérer", "US-004 Exporter", "Agents"]]), ["client-view-leak"])
        leak = CLIENT + [["Gérer", "Proposition (sans source projet) : archiver", "Agents"]]
        self.assertEqual(self.client(client=leak), ["client-view-leak"])
        self.assertEqual(self.client(client=CLIENT + [["Gérer", "Règle RG-001", "Agents"]]), ["client-view-leak"])

    def test_client_differences_name_elements_without_id(self) -> None:
        self.assertEqual(self.client(differences=DIFFERENCES), ["client-view-leak"])

    def test_client_file_name_ends_with_client(self) -> None:
        cartouche = CARTOUCHE[:7] + CARTOUCHE[8:]
        sheets = [("Cartouche", cartouche, {"view": False}), ("Version client", CLIENT, {})]
        path = workbook(self.directory.name, sheets=sheets)
        self.assertEqual(codes(backlog_check.check_xlsx(path, self.backlog, client=True)), ["file-name"])

    def test_detailed_view_missing_row(self) -> None:
        detail = DETAIL[:3] + [["Total", "", "", ("f", "SUM(D2:D3)")]]
        self.assertEqual(self.xlsx(detail=detail), ["row-missing"])

    def test_detailed_view_changed_user_value(self) -> None:
        detail = DETAIL[:1] + [["US-001", "Gérer les demandes", "Lister les demandes", 4]] + DETAIL[2:]
        self.assertEqual(self.xlsx(detail=detail), ["user-value-mismatch"])

    def test_view_by_epic_user_values_are_checked(self) -> None:
        by_epic = [["ID", "EPIC", "Effort (jours idéaux)", "Valeur (taille T-shirt)"],
                   ["EPIC-001", "Gérer les demandes", 5, "M"],
                   ["EPIC-002", "Exporter les demandes", 1, ""]]
        self.assertEqual(self.xlsx(by_epic=by_epic), [])
        by_epic[1][2] = 6
        self.assertEqual(self.xlsx(by_epic=by_epic), ["user-value-mismatch"])

    def test_red_in_version_column_before_comment(self) -> None:
        differences = [["Élément", "V1.0", "V2.0", "Commentaire"],
                       ["Créer une demande", "Effort 3", ("rich", "Effort " + RED_RUN.format("5")), "Revu"]]
        self.assertEqual(self.xlsx(differences=differences), [])
        differences[1][3] = ("red", "Revu")
        self.assertEqual(self.xlsx(differences=differences), ["red-outside-change"])

    def test_red_outside_last_column_of_differences(self) -> None:
        wrong = [DIFFERENCES[0], ["US-002", ("red", "Effort 3"), "Effort 5"]]
        self.assertEqual(self.xlsx(differences=wrong), ["red-outside-change"])
        detail = DETAIL[:2] + [["US-002", "Gérer les demandes", ("red", "Créer"), 3], DETAIL[3]]
        self.assertEqual(self.xlsx(detail=detail), ["red-outside-change"])

    def test_total_typed_as_number(self) -> None:
        detail = DETAIL[:4] + [["Total", "", "", 6]]
        self.assertEqual(self.xlsx(detail=detail), ["total-not-formula"])

    def test_client_file_may_drop_a_reference_row(self) -> None:
        path = client_workbook(self.directory.name)
        self.assertIn("cartouche-mismatch", codes(backlog_check.check_xlsx(path, self.backlog)))
        self.assertEqual(backlog_check.check_xlsx(path, self.backlog, client=True), [])

    def test_valid_docx_has_no_issue(self) -> None:
        path = make_docx(self.directory.name, VALID_DOCX)
        self.assertEqual(backlog_check.check_docx(path, self.backlog), [])

    def test_docx_merged_cell(self) -> None:
        path = make_docx(self.directory.name, VALID_DOCX + word_table([["a", "b"]], span=True))
        self.assertEqual(codes(backlog_check.check_docx(path, self.backlog)), ["merged-cells"])

    def test_docx_file_name(self) -> None:
        path = make_docx(self.directory.name, VALID_DOCX, name="backlog.docx")
        self.assertEqual(codes(backlog_check.check_docx(path, self.backlog)), ["file-name"])

    def test_docx_client_leak(self) -> None:
        body = VALID_DOCX + word_table([["Gérer les demandes", "US-001 Lister"]])
        path = make_docx(self.directory.name, body, name="Product Backlog – Démo – v1.0 – client.docx")
        self.assertEqual(codes(backlog_check.check_docx(path, self.backlog, client=True)), ["client-view-leak"])

    def test_docx_without_sources_page(self) -> None:
        path = make_docx(self.directory.name, VALID_DOCX.replace(paragraph("Sources et versions"), ""))
        self.assertEqual(codes(backlog_check.check_docx(path, self.backlog)), ["sources-page-missing"])

    def test_cli_checks_a_workbook(self) -> None:
        path = workbook(self.directory.name)
        source = Path(self.directory.name) / "product-backlog.md"
        source.write_text(self.backlog, encoding="utf-8")
        result = subprocess.run([sys.executable, "-I", str(SCRIPTS / "backlog_check.py"), "xlsx", str(path),
                                 "--backlog", str(source)], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

class TypedValuesTest(unittest.TestCase):
    def test_pending_values_lists_typed_values_by_identifier(self) -> None:
        working = backlog(rows={"US-001": blank(US_ROWS["US-001"]), "US-002": US_ROWS["US-002"]})
        typed = working.replace(blank(US_ROWS["US-001"]), blank(US_ROWS["US-001"]).replace("|  |  |  | MVP |", "|  | 3 |  | MVP |"))
        self.assertNotEqual(typed, working)
        self.assertEqual(
            [item for item in backlog_check.pending_values(typed, working) if item["id"] == "US-001"],
            [{"id": "US-001", "column": "Effort", "document": "3", "working": ""}],
        )

    def test_pending_values_ignore_totals_and_equal_values(self) -> None:
        working = backlog()
        document = working + "\n## User Stories\n\n" + US_COLUMNS + "| Total | | | | | | | 99 | | |\n"
        self.assertEqual(backlog_check.pending_values(document, working), [])
        self.assertEqual(backlog_check.pending_values(working, working), [])

    def test_cleared_value_is_pending_only_when_asked(self) -> None:
        working = backlog()
        document = working.replace("| M | 2 | 1 | MVP |", "|  | 2 | 1 | MVP |", 1)
        self.assertNotEqual(document, working)
        self.assertEqual(backlog_check.pending_values(document, working), [])
        self.assertEqual(backlog_check.pending_values(document, working, cleared=True),
                         [{"id": "US-001", "column": "Valeur", "document": "", "working": "M"}])

    def test_cleared_value_needs_its_row_and_column_in_the_document(self) -> None:
        self.assertEqual(backlog_check.pending_values(backlog(drop="US-001"), backlog(), cleared=True), [])
        working = "## User Stories\n\n| ID | Valeur | Effort |\n|---|---|---|\n| US-001 | M | 2 |\n"
        document = "## User Stories\n\n| ID | Effort |\n|---|---|\n| US-001 | 2 |\n"
        self.assertEqual(backlog_check.pending_values(document, working, cleared=True), [])

    def test_accepted_cleared_value_passes_the_import_check(self) -> None:
        rows = dict(US_ROWS)
        rows["US-001"] = rows["US-001"].replace("| M | 2 | 1 |", "|  | 2 | 1 |")
        self.assertEqual(codes(check_markdown(backlog(rows), previous=backlog())), ["user-value-lost"])
        self.assertEqual(check_markdown(backlog(rows), previous=backlog(), accepted={"US-001"}), [])
        with tempfile.TemporaryDirectory() as directory:
            current, previous = Path(directory) / "current.md", Path(directory) / "previous.md"
            current.write_text(backlog(rows), encoding="utf-8")
            previous.write_text(backlog(), encoding="utf-8")
            run = lambda *extra: subprocess.run(  # noqa: E731
                [sys.executable, "-I", str(SCRIPTS / "backlog_check.py"), "markdown", str(current),
                 "--previous", str(previous), *extra],
                cwd=directory, capture_output=True, text=True, check=False)
            self.assertEqual(run().returncode, 1)
            self.assertEqual(run("--accepted", "US-001").returncode, 0)

    def test_strip_user_values_blanks_only_user_columns(self) -> None:
        text = backlog(extra="\n## EPIC\n\n" + EPIC_COLUMNS + "| Total | | | | | | | 4 | 9 | | |\n")
        stripped = backlog_check.strip_user_values(text)
        self.assertNotIn("Total", stripped)
        lines = stripped.splitlines()
        self.assertIn("| US-001 | EPIC-001 Gérer les demandes | En tant qu'Usager, je peux lister les demandes dans l'objectif de suivre mes demandes | • La liste affiche mes demandes | Type : liste/filtre | • Conception fonctionnelle (§3.1) |  |  |  | MVP |", lines)
        self.assertEqual(backlog_check.row_cells(stripped)["US-001"], {"Valeur": "", "Effort": "", "Priorité": ""})
        before = text.splitlines()
        untouched = [line for line in before if not line.startswith(("| US-", "| EPIC-", "| Total"))]
        self.assertTrue(all(line in lines for line in untouched))


if __name__ == "__main__":
    unittest.main()
