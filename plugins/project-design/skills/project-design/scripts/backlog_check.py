#!/usr/bin/env python3
"""Check a Product Backlog artefact and its rendered documents.

Read-only: the script never writes a file. It reports structural defects of
`_project-design/product-backlog.md` (column counts, identifiers, link with
inventory 2.1 of the Functional Design, totals, lost user values) and of its
`.xlsx` or `.docx` restitution (merged cells, Cartouche tab, frozen and
filtered header row, header identical to the Markdown, client view, red
limited to changed passages, totals by formula).

Usage:
  backlog_check.py markdown BACKLOG [--functional-design FD] [--previous OLD]
  backlog_check.py xlsx FILE --backlog BACKLOG [--client]
  backlog_check.py docx FILE --backlog BACKLOG [--client]

Prints JSON `{"status": "ok"|"issues", "issues": [...]}`. Exit code 0 when no
issue, 1 when issues, 2 on a usage or reading error.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import json
import os
from pathlib import Path
import re
import sys
from xml.etree import ElementTree
from zipfile import BadZipFile

SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

from source_convert import ConversionError  # noqa: E402


ID_PATTERN = re.compile(r"\b(?:EPIC|US|FNC)-\d{3}\b")
FNC_PATTERN = re.compile(r"\bFNC-\d{3}\b")
US_PATTERN = re.compile(r"\bUS-\d{3}\b")
QUESTION_POINTER = re.compile(r"\(question \d+\)", re.IGNORECASE)
WITHDRAWN = ("(retirée)", "(withdrawn)")
PART_SECTIONS = {"mvp", "hors mvp", "outside mvp"}
ESTIMATE_SECTIONS = {"estimation par epic", "estimate by epic"}
CARRY_OVER_SECTIONS = {"valeurs à reporter", "values to carry over"}
NOT_CARRIED = {"fonctionnalités non reprises", "features not carried over"}
USER_COLUMNS = {
    "vérifié": "Vérifié", "verified": "Vérifié",
    "effort": "Effort",
    "valeur": "Valeur", "value": "Valeur",
    "priorité": "Priorité", "priority": "Priorité",
}
REFERENCE_HEADERS = (
    ["Document", "Description du document", "Date"],
    ["Document", "Document description", "Date"],
)
HEADER_KEYS = {
    "titre": "title", "title": "title",
    "sous-titre": "subtitle", "subtitle": "subtitle",
    "version": "version",
    "date de la version": "date", "version date": "date",
}


@dataclass(frozen=True)
class Issue:
    code: str
    location: str
    message: str


@dataclass
class Table:
    section: str
    header: list[str]
    rows: list[list[str]]
    line: int
    label: str = ""
    row_lines: list[int] = field(default_factory=list)
    malformed: list[list[str]] = field(default_factory=list)


def split_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", body)]


def is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?|:?-:?", cell or "-") for cell in cells)


def parse_tables(text: str) -> list[Table]:
    """Return every pipe table with its `##` section and its bold label."""
    tables: list[Table] = []
    section = ""
    label = ""
    current: Table | None = None
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("|"):
            cells = split_row(stripped)
            if current is None:
                current = Table(section, cells, [], number, label)
                tables.append(current)
            elif not current.rows and is_separator(cells):
                continue
            else:
                current.rows.append(cells)
                current.row_lines.append(number)
            continue
        current = None
        if not stripped:
            continue
        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            if len(heading.group(1)) == 2:
                section = heading.group(2).strip()
            label = ""
        elif re.fullmatch(r"\*\*[^*]+\*\*", stripped):
            label = stripped.strip("*").strip()
        else:
            label = ""
    return tables


def plain(cell: str) -> str:
    return cell.replace("**", "").strip()


def column_name(label: str) -> str:
    return re.sub(r"\s*\(.*\)\s*$", "", plain(label)).strip()


def user_column(label: str) -> str | None:
    return USER_COLUMNS.get(column_name(label).lower())


def parse_header(text: str) -> dict:
    """Read the document header (contract 0.3) of a Markdown artefact."""
    result: dict = {"title": "", "subtitle": "", "version": "", "date": "",
                    "references": [], "versions": []}
    for table in parse_tables(text):
        names = [column_name(cell) for cell in table.header]
        if names in (["Propriété", "Valeur"], ["Property", "Value"]) and not result["title"]:
            for row in table.rows:
                key = HEADER_KEYS.get(plain(row[0]).lower())
                if key and len(row) > 1:
                    result[key] = plain(row[1])
        elif table.label in ("Documents de référence", "Reference documents"):
            result["references"] = [[plain(cell) for cell in row] for row in table.rows]
        elif table.label in ("Versions successives", "Successive versions"):
            result["versions"] = [[plain(cell) for cell in row] for row in table.rows]
    return result


def index_of(header: list[str], *names: str) -> int | None:
    wanted = {name.lower() for name in names}
    for position, label in enumerate(header):
        if column_name(label).lower() in wanted:
            return position
    return None


def number(cell: str) -> float | None:
    value = plain(cell).replace(",", ".").replace(" ", "").strip()
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def part_tables(tables: list[Table]) -> list[Table]:
    return [table for table in tables if table.section.lower() in PART_SECTIONS]


def inventory_features(functional_design: str) -> set[str]:
    """FNC identifiers of inventory 2.1, withdrawn features excluded."""
    active: set[str] = set()
    inside = False
    for line in functional_design.splitlines():
        if re.match(r"^###\s+2\.1\b", line):
            inside = True
            continue
        if inside and re.match(r"^#{1,3}\s", line):
            break
        if inside and line.strip().startswith("|"):
            for segment in re.split(r"<br\s*/?>", line):
                if any(marker in segment for marker in WITHDRAWN):
                    continue
                active.update(FNC_PATTERN.findall(segment))
    return active


def not_carried(tables: list[Table]) -> set[str]:
    found: set[str] = set()
    for table in tables:
        if [column_name(cell) for cell in table.header] in (["Paramètre", "Valeur"], ["Parameter", "Value"]):
            for row in table.rows:
                if plain(row[0]).lower() in NOT_CARRIED and len(row) > 1:
                    found.update(FNC_PATTERN.findall(row[1]))
    return found


def check_columns(tables: list[Table]) -> list[Issue]:
    issues = []
    for table in tables:
        for row, line in zip(table.rows, table.row_lines):
            if len(row) != len(table.header):
                issues.append(Issue("column-count", f"line {line}",
                                    f"{len(row)} cells for {len(table.header)} columns"))
    return issues


def check_identifiers(parts: list[Table]) -> list[Issue]:
    issues: list[Issue] = []
    seen: dict[str, int] = {}
    for table in parts:
        id_column = index_of(table.header, "ID")
        story_column = index_of(table.header, "User Story")
        for row, line in zip(table.rows, table.row_lines):
            identifiers = []
            if id_column is not None and id_column < len(row):
                identifiers += ID_PATTERN.findall(row[id_column])[:1]
            if (story_column is not None and story_column < len(row) and identifiers
                    and identifiers[0].startswith("EPIC-")):
                identifiers += US_PATTERN.findall(row[story_column])
            for identifier in identifiers:
                if identifier in seen:
                    issues.append(Issue("duplicate-id", f"line {line}",
                                        f"{identifier} already used line {seen[identifier]}"))
                else:
                    seen[identifier] = line
    return issues


def row_features(table: Table, row: list[str]) -> list[str]:
    position = index_of(table.header, "FNC")
    if position is None:
        position = index_of(table.header, "ID")
    if position is None or position >= len(row):
        return []
    return FNC_PATTERN.findall(row[position])


def check_features(parts: list[Table], tables: list[Table], functional_design: str | None) -> list[Issue]:
    issues: list[Issue] = []
    used: set[str] = set()
    for table in parts:
        for row, line in zip(table.rows, table.row_lines):
            features = row_features(table, row)
            if not features:
                issues.append(Issue("story-without-fnc", f"line {line}", "row without a source FNC"))
            used.update(features)
        for row in table.malformed:  # still counts as covering its features
            used.update(FNC_PATTERN.findall(" ".join(row)))
    if functional_design is None:
        return issues
    active = inventory_features(functional_design)
    for feature in sorted(active - used - not_carried(tables)):
        issues.append(Issue("missing-fnc", "inventory 2.1",
                            f"{feature} is in inventory 2.1 but in no backlog row"))
    for feature in sorted(used - active):
        issues.append(Issue("unknown-fnc", "backlog",
                            f"{feature} is not an active feature of inventory 2.1"))
    return issues


def check_canvas(parts: list[Table], tables: list[Table]) -> list[Issue]:
    issues = []
    for table in parts:
        source = index_of(table.header, "Source")
        if source is None:
            continue
        for row, line in zip(table.rows, table.row_lines):
            if source < len(row) and "canvas" in row[source].lower():
                issues.append(Issue("canvas-cited", f"line {line}", "the Project Canvas is cited as a source"))
            elif source < len(row) and QUESTION_POINTER.search(row[source]):
                issues.append(Issue("canvas-cited", f"line {line}",
                                    "a « (question N) » pointer refers to a Canvas question; cite the "
                                    "Functional Design or the written record of the exchange"))
    for table in tables:
        if table.label in ("Documents de référence", "Reference documents"):
            for row, line in zip(table.rows, table.row_lines):
                if row and "canvas" in row[0].lower():
                    issues.append(Issue("canvas-cited", f"line {line}",
                                        "the Project Canvas is listed as a reference document"))
    return issues


def check_references(tables: list[Table]) -> list[Issue]:
    issues = []
    for table in tables:
        if table.label in ("Documents de référence", "Reference documents"):
            if [column_name(cell) for cell in table.header] not in REFERENCE_HEADERS:
                issues.append(Issue("references-format", f"line {table.line}",
                                    "expected `Document | Description du document | Date`"))
    return issues


def check_totals(tables: list[Table]) -> list[Issue]:
    issues = []
    for table in tables:
        if table.section.lower() not in ESTIMATE_SECTIONS:
            continue
        totals = [(row, line) for row, line in zip(table.rows, table.row_lines)
                  if row and plain(row[0]).lower() == "total"]
        body = [row for row in table.rows if not (row and plain(row[0]).lower() == "total")]
        for total, line in totals:
            for position, cell in enumerate(total[1:], start=1):
                expected = number(cell)
                if expected is None:
                    continue
                values = [row[position] for row in body if position < len(row) and plain(row[position])]
                numbers = [number(value) for value in values]
                if not numbers or any(value is None for value in numbers):
                    continue
                actual = sum(numbers)  # type: ignore[arg-type]
                if abs(actual - expected) > 1e-9:
                    issues.append(Issue("total-mismatch", f"line {line}",
                                        f"{column_name(table.header[position])}: total {plain(cell)}, sum {actual:g}"))
    return issues


def user_values(text: str) -> list[tuple[str, str | None, str, str]]:
    """(key, seeded FNC or None, column, value) for every user value."""
    values = []
    tables = parse_tables(text)
    for table in part_tables(tables):
        id_column = index_of(table.header, "ID")
        for row in table.rows:
            if id_column is None or id_column >= len(row):
                continue
            key = plain(row[id_column])
            seeded = key if FNC_PATTERN.fullmatch(key) else None
            for position, label in enumerate(table.header):
                column = user_column(label)
                if column and position < len(row) and plain(row[position]):
                    values.append((key, seeded, column, plain(row[position])))
    for table in tables:
        if table.section.lower() not in ESTIMATE_SECTIONS:
            continue
        module, epic = index_of(table.header, "Module"), index_of(table.header, "EPIC")
        effort = index_of(table.header, "Effort")
        if None in (module, epic, effort):
            continue
        for row in table.rows:
            if len(row) == len(table.header) and plain(row[0]).lower() != "total" and plain(row[effort]):
                values.append((f"{plain(row[module])} / {plain(row[epic])}", None, "Effort (EPIC)", plain(row[effort])))
    for key, column, value in carried_over(tables):
        values.append((key, key if FNC_PATTERN.fullmatch(key) else None, column, value))
    return values


def row_cells(text: str) -> dict[str, dict[str, str]]:
    """User-column cells, empty or not, of every row of the scope parts, by identifier."""
    cells: dict[str, dict[str, str]] = {}
    for table in part_tables(parse_tables(text)):
        id_column = index_of(table.header, "ID")
        if id_column is None:
            continue
        for row in table.rows:
            if id_column < len(row) and len(row) == len(table.header):
                cells[plain(row[id_column])] = {
                    user_column(label): plain(row[position])
                    for position, label in enumerate(table.header) if user_column(label)
                }
    return cells


def check_written_columns(current: str, previous: str, accepted: set[str] = frozenset()) -> list[Issue]:
    """A user column empty before must not be filled by the skill, except an import the user accepted."""
    issues = []
    before = row_cells(previous)
    reported = carried_over(parse_tables(previous))
    for key, columns in row_cells(current).items():
        if key not in before or key in accepted:
            continue
        for column, value in columns.items():
            if value and not before[key].get(column) and (key, column, value) not in reported:
                issues.append(Issue("user-column-written", key,
                                    f"{key}: {column} « {value} » was empty; only the user fills it"))
    return issues


def signatures(text: str) -> dict[tuple[str, ...], str]:
    """EPIC and user-story identifiers by the text they name."""
    found: dict[tuple[str, ...], str] = {}
    for table in part_tables(parse_tables(text)):
        positions = [index_of(table.header, name) for name in ("ID", "Module", "EPIC", "User Story")]
        if None in positions[:3]:
            continue
        identifier, module, epic, story = positions
        for row in table.rows:
            if len(row) != len(table.header):
                continue
            key = plain(row[identifier])
            if key.startswith("EPIC-"):
                found[("EPIC", plain(row[module]), plain(row[epic]))] = key
            elif key.startswith("US-") and story is not None:
                found[("US", plain(row[module]), plain(row[epic]), plain(row[story]))] = key
    return found


def check_identifier_changes(current: str, previous: str) -> list[Issue]:
    before = signatures(previous)
    issues = []
    for signature, key in signatures(current).items():
        old = before.get(signature)
        if old and old != key:
            issues.append(Issue("id-changed", key,
                                f"{old} became {key}; a renumbering applies only after the user validates "
                                "its old → new table"))
    return issues


def carried_over(tables: list[Table]) -> set[tuple[str, str, str]]:
    found = set()
    for table in tables:
        if table.section.lower() not in CARRY_OVER_SECTIONS:
            continue
        for row in table.rows:
            for position, label in enumerate(table.header[1:], start=1):
                column = user_column(label)
                if column and position < len(row) and plain(row[position]):
                    for key in ID_PATTERN.findall(row[0]) or [plain(row[0])]:
                        found.add((key, column, plain(row[position])))
    return found


def check_user_values(current: str, previous: str, accepted: set[str] = frozenset()) -> list[Issue]:
    issues = []
    now = user_values(current)
    by_key = {(key, column): value for key, _, column, value in now}
    tables = parse_tables(current)
    by_feature: dict[tuple[str, str], str] = {}
    first_row: dict[str, tuple] = {}
    for table in part_tables(tables):
        id_column = index_of(table.header, "ID")
        for row in table.rows:
            if id_column is None or not plain(row[id_column]).startswith("US-"):
                continue  # an EPIC row never inherits the values of one of its FNC
            for feature in row_features(table, row):
                first_row.setdefault(feature, (table, row))
    for feature, (table, row) in first_row.items():
        for position, label in enumerate(table.header):
            column = user_column(label)
            if column and position < len(row):
                by_feature[(feature, column)] = plain(row[position])
    kept = carried_over(tables)
    for key, seeded, column, value in user_values(previous):
        if key in accepted or by_key.get((key, column)) == value:
            continue
        if seeded and by_feature.get((seeded, column)) == value:
            continue
        if (key, column, value) in kept:
            continue
        issues.append(Issue("user-value-lost", key, f"{key}: {column} « {value} » is no longer in the backlog"))
    return issues


DIFFERENCES_HEADING = re.compile(r"^#{1,6}\s+(Différences|Differences)\s+V", re.IGNORECASE | re.MULTILINE)


def check_differences(backlog: str) -> list[Issue]:
    """A version difference table never belongs to the backlog artefact."""
    issues = []
    for match in DIFFERENCES_HEADING.finditer(backlog):
        line = backlog.count("\n", 0, match.start()) + 1
        issues.append(Issue("differences-in-artefact", f"line {line}",
                            "version difference table inside the backlog: report it and propose moving it "
                            "to a separate file under _project-design/documents/"))
    return issues


def check_markdown(backlog: str, functional_design: str | None = None,
                   previous: str | None = None, accepted: set[str] = frozenset()) -> list[Issue]:
    tables = parse_tables(backlog)
    parts = part_tables(tables)
    issues = check_columns(tables)
    for table in tables:  # a misaligned row would only produce follow-on issues
        kept = [(row, line) for row, line in zip(table.rows, table.row_lines) if len(row) == len(table.header)]
        table.malformed = [row for row in table.rows if len(row) != len(table.header)]
        table.rows = [row for row, _ in kept]
        table.row_lines = [line for _, line in kept]
    issues += check_references(tables)
    issues += check_identifiers(parts)
    issues += check_features(parts, tables, functional_design)
    issues += check_canvas(parts, tables)
    issues += check_totals(tables)
    issues += check_differences(backlog)
    if previous is not None:
        issues += check_user_values(backlog, previous, accepted)
        issues += check_written_columns(backlog, previous, accepted)
        issues += check_identifier_changes(backlog, previous)
    return issues


# --------------------------------------------------------------------------
# Rendered documents

CARTOUCHE_NAMES = ("cartouche", "header")
DIFFERENCE_PREFIXES = ("différences", "differences")
PROPOSAL_LABELS = ("Proposition (sans source projet)", "Proposal (no project source)")
SOURCES_HEADINGS = ("Sources et versions", "Sources and versions")


@dataclass
class Cell:
    row: int
    column: int
    text: str
    red_whole: bool = False
    red_runs: list[str] = field(default_factory=list)
    formula: bool = False
    numeric: bool = False


@dataclass
class Sheet:
    name: str
    cells: list[Cell]
    merged: bool
    frozen: bool
    filtered: bool


def expected_file_name(header: dict, extension: str, client: bool = False) -> str:
    """`<Title> – <Subtitle> – v<M.m>[ – client].<ext>`, without version while none is delivered."""
    base = f"{header['title']} – {header['subtitle']}"
    if re.fullmatch(r"\d+\.\d+", header.get("version", "")):
        base += f" – v{header['version']}"
    if client:
        base += " – client"
    return f"{base}.{extension}"


def is_red(color) -> bool:
    return color is not None and color.get("rgb", "").upper().endswith("C00000")


def column_number(reference: str) -> int:
    letters = re.match(r"[A-Z]+", reference or "A").group(0)
    value = 0
    for letter in letters:
        value = value * 26 + ord(letter) - 64
    return value


def string_runs(item, namespace: str) -> list[tuple[str, bool]]:
    runs = []
    direct = item.find(f"{namespace}t")
    if direct is not None:
        runs.append((direct.text or "", False))
    for run in item.findall(f"{namespace}r"):
        text = "".join(node.text or "" for node in run.iter(f"{namespace}t"))
        runs.append((text, is_red(run.find(f"{namespace}rPr/{namespace}color"))))
    return runs


def read_workbook(path: Path) -> list[Sheet]:
    from source_convert import Package, R, S

    package = Package(path)
    try:
        shared: list[list[tuple[str, bool]]] = []
        if package.has("xl/sharedStrings.xml"):
            shared = [string_runs(item, S) for item in package.xml("xl/sharedStrings.xml").iter(f"{S}si")]
        red_styles: set[int] = set()
        if package.has("xl/styles.xml"):
            styles = package.xml("xl/styles.xml")
            fonts = styles.find(f"{S}fonts")
            red_fonts = {index for index, font in enumerate(fonts if fonts is not None else [])
                         if is_red(font.find(f"{S}color"))}
            xfs = styles.find(f"{S}cellXfs")
            red_styles = {index for index, xf in enumerate(xfs if xfs is not None else [])
                          if int(xf.get("fontId", "0")) in red_fonts}
        relationships = package.relationships("xl/workbook.xml")
        sheets = []
        listing = package.xml("xl/workbook.xml").find(f"{S}sheets")
        for entry in (listing if listing is not None else []):
            _, part = relationships.get(entry.get(f"{R}id", ""), ("", ""))
            xml = package.xml(part)
            cells = []
            for cell in xml.iter(f"{S}c"):
                reference = cell.get("r", "A1")
                kind = cell.get("t", "n")
                value = cell.find(f"{S}v")
                runs: list[tuple[str, bool]] = []
                if kind == "s" and value is not None and value.text and int(value.text) < len(shared):
                    runs = shared[int(value.text)]
                elif kind == "inlineStr" and cell.find(f"{S}is") is not None:
                    runs = string_runs(cell.find(f"{S}is"), S)
                elif value is not None and value.text is not None:
                    runs = [(value.text, False)]
                cells.append(Cell(
                    row=int(re.sub(r"[A-Z]+", "", reference) or 0),
                    column=column_number(reference),
                    text="".join(text for text, _ in runs).strip(),
                    red_whole=int(cell.get("s", "0")) in red_styles,
                    red_runs=[text for text, red in runs if red],
                    formula=cell.find(f"{S}f") is not None,
                    numeric=kind == "n" and value is not None,
                ))
            panes = list(xml.iter(f"{S}pane"))
            sheets.append(Sheet(
                name=entry.get("name", ""),
                cells=cells,
                merged=xml.find(f".//{S}mergeCell") is not None,
                frozen=any(pane.get("state") in ("frozen", "frozenSplit") and pane.get("ySplit") == "1"
                           for pane in panes),
                filtered=xml.find(f"{S}autoFilter") is not None or xml.find(f"{S}tableParts") is not None,
            ))
        return sheets
    finally:
        package.close()


def is_cartouche(name: str) -> bool:
    return name.strip().lower() in CARTOUCHE_NAMES


def is_differences(name: str) -> bool:
    return name.strip().lower().startswith(DIFFERENCE_PREFIXES)


def required_header_values(header: dict, client: bool) -> list[str]:
    values = [header["title"], header["subtitle"], header["version"], header["date"]]
    if not client:
        values += [cell for row in header["references"] for cell in row]
    values += [cell for row in header["versions"] for cell in row]
    return [value for value in values if value]


def cartouche_gaps(sheet: Sheet, header: dict, client: bool) -> list[str]:
    """Header values of the Markdown absent from the Cartouche tab, row by row."""
    rows: dict[int, list[Cell]] = {}
    for cell in sheet.cells:
        rows.setdefault(cell.row, []).append(cell)
    lines = [tuple(cell.text for cell in sorted(cells, key=lambda c: c.column) if cell.text)
             for _, cells in sorted(rows.items())]
    properties = {HEADER_KEYS.get(line[0].lower()): line[1] for line in lines
                  if len(line) == 2 and line[0].lower() in HEADER_KEYS}
    missing = [f"{key} « {header[key]} »" for key in ("title", "subtitle", "version", "date")
               if header[key] and properties.get(key) != header[key]]
    expected = ([] if client else header["references"]) + header["versions"]
    missing += [" | ".join(row) for row in expected if tuple(cell for cell in row if cell) not in lines]
    return missing


INTERNAL_ID = re.compile(r"\b[A-Z]{2,5}-\d{3}\b")
DETAILED_TABS = ("détaill", "detail")
VERSION_COLUMN = re.compile(r"V\d+\.\d+")


def leaks(text: str) -> bool:
    return bool(INTERNAL_ID.search(text)) or any(label in text for label in PROPOSAL_LABELS)


def same_value(left: str, right: str) -> bool:
    try:
        return float(left.replace(",", ".")) == float(right.replace(",", "."))
    except ValueError:
        return left.strip() == right.strip()


def artefact_rows(backlog: str) -> dict[str, dict[str, str]]:
    """Identifier → user-column values of the scope parts of the artefact."""
    return row_cells(backlog)


def check_detailed_view(sheet: "Sheet", backlog: str) -> list[Issue]:
    header = {cell.column: plain(cell.text) for cell in sheet.cells if cell.row == 1}
    id_column = next((column for column, label in header.items() if label == "ID"), None)
    if id_column is None:
        return []
    rows: dict[int, dict[int, str]] = {}
    for cell in sheet.cells:
        if cell.row > 1:
            rows.setdefault(cell.row, {})[cell.column] = cell.text
    shown = {values.get(id_column, "").strip(): values for values in rows.values()}
    issues = []
    for key, expected in artefact_rows(backlog).items():
        if key not in shown:
            issues.append(Issue("row-missing", sheet.name, f"{key} is in the artefact but not in this view"))
            continue
        for column, label in header.items():
            name = user_column(label)
            if name and name in expected and not same_value(shown[key].get(column, ""), expected[name]):
                issues.append(Issue("user-value-mismatch", f"{sheet.name}!{key}",
                                    f"{key}: {name} « {shown[key].get(column, '')} » differs from the artefact "
                                    f"« {expected[name]} »"))
    return issues


def check_xlsx(path: Path, backlog: str, client: bool = False) -> list[Issue]:
    header = parse_header(backlog)
    sheets = read_workbook(Path(path))
    issues: list[Issue] = []
    if Path(path).name != expected_file_name(header, "xlsx", client):
        issues.append(Issue("file-name", Path(path).name,
                            f"expected « {expected_file_name(header, 'xlsx', client)} »"))
    if not sheets or not is_cartouche(sheets[0].name):
        issues.append(Issue("cartouche-not-first", sheets[0].name if sheets else "workbook",
                            "the first tab must be « Cartouche »"))
    for sheet in sheets:
        if sheet.merged:
            issues.append(Issue("merged-cells", sheet.name, "merged cells are not allowed"))
        if is_cartouche(sheet.name):
            missing = cartouche_gaps(sheet, header, client)
            if missing:
                issues.append(Issue("cartouche-mismatch", sheet.name,
                                    "values of the Markdown header missing: " + ", ".join(missing)))
            continue
        differences = is_differences(sheet.name)
        version_columns = [cell.column for cell in sheet.cells
                           if cell.row == 1 and VERSION_COLUMN.fullmatch(plain(cell.text))]
        last_column = max(version_columns, default=max((cell.column for cell in sheet.cells if cell.row == 1),
                                                         default=0))
        for cell in sheet.cells:
            red = [run for run in cell.red_runs if run.strip()]
            if cell.red_whole and cell.text:
                red.append(cell.text)
            if red and not (differences and cell.column == last_column) and any(run.strip() != "*" for run in red):
                issues.append(Issue("red-outside-change", f"{sheet.name}!R{cell.row}C{cell.column}",
                                    "red is allowed only on changed passages and gap asterisks"))
        if client or "client" in sheet.name.lower():
            for cell in sheet.cells:
                if leaks(cell.text):
                    issues.append(Issue("client-view-leak", f"{sheet.name}!R{cell.row}C{cell.column}",
                                        "internal ID or unvalidated proposal in a client view"))
        if differences:
            continue
        if not client and any(part in sheet.name.lower() for part in DETAILED_TABS):
            issues += check_detailed_view(sheet, backlog)
        if not sheet.frozen:
            issues.append(Issue("header-row-not-frozen", sheet.name, "row 1 must be frozen"))
        if not sheet.filtered:
            issues.append(Issue("header-row-not-filtered", sheet.name, "row 1 must carry a filter"))
        total_rows = {cell.row for cell in sheet.cells if cell.column == 1 and cell.text.lower() == "total"}
        for row in sorted(total_rows):
            if any(cell.row == row and cell.numeric and not cell.formula for cell in sheet.cells):
                issues.append(Issue("total-not-formula", f"{sheet.name}!R{row}", "totals must be formulas"))
    return issues


def check_docx(path: Path, backlog: str, client: bool = False) -> list[Issue]:
    from source_convert import W, Package

    header = parse_header(backlog)
    package = Package(Path(path))
    try:
        document = package.xml("word/document.xml")
    finally:
        package.close()
    issues: list[Issue] = []
    if Path(path).name != expected_file_name(header, "docx", client):
        issues.append(Issue("file-name", Path(path).name,
                            f"expected « {expected_file_name(header, 'docx', client)} »"))
    if document.find(f".//{W}gridSpan") is not None or document.find(f".//{W}vMerge") is not None:
        issues.append(Issue("merged-cells", "word/document.xml", "merged cells are not allowed"))
    paragraphs = ["".join(node.text or "" for node in paragraph.iter(f"{W}t")).strip()
                  for paragraph in document.iter(f"{W}p")]
    if not any(text in SOURCES_HEADINGS for text in paragraphs):
        issues.append(Issue("sources-page-missing", "word/document.xml",
                            "the « Sources et versions » page is missing"))
    joined = "\n".join(paragraphs)
    if client:
        for text in paragraphs:
            if leaks(text):
                issues.append(Issue("client-view-leak", "word/document.xml",
                                    f"internal ID or unvalidated proposal in a client document: « {text[:60]} »"))
    missing = [value for value in required_header_values(header, client) if value not in joined]
    if missing:
        issues.append(Issue("cartouche-mismatch", "word/document.xml",
                            "values of the Markdown header missing: " + ", ".join(missing)))
    return issues


def read_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Check a Product Backlog artefact or document.")
    commands = parser.add_subparsers(dest="command", required=True)
    markdown = commands.add_parser("markdown", help="check _project-design/product-backlog.md")
    markdown.add_argument("backlog")
    markdown.add_argument("--functional-design")
    markdown.add_argument("--previous")
    markdown.add_argument("--accepted", default="",
                          help="comma-separated identifiers whose user values the user just accepted (import)")
    for kind in ("xlsx", "docx"):
        rendered = commands.add_parser(kind, help=f"check a rendered .{kind} backlog document")
        rendered.add_argument("document")
        rendered.add_argument("--backlog", required=True, help="the Markdown artefact it was rendered from")
        rendered.add_argument("--client", action="store_true",
                              help="client restitution: reference rows unknown to the client may be dropped")
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = build_parser().parse_args(argv)
    try:
        if arguments.command == "markdown":
            issues = check_markdown(
                read_text(arguments.backlog),
                read_text(arguments.functional_design) if arguments.functional_design else None,
                read_text(arguments.previous) if arguments.previous else None,
                {key.strip() for key in arguments.accepted.split(",") if key.strip()},
            )
        else:
            check = check_xlsx if arguments.command == "xlsx" else check_docx
            issues = check(Path(arguments.document), read_text(arguments.backlog), arguments.client)
    except (OSError, UnicodeDecodeError, ValueError, KeyError, ElementTree.ParseError,
            BadZipFile, ConversionError) as error:
        print(json.dumps({"status": "error", "message": str(error)}, ensure_ascii=False))
        return 2
    print(json.dumps({"status": "issues" if issues else "ok",
                      "issues": [asdict(issue) for issue in issues]}, ensure_ascii=False, indent=2))
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
