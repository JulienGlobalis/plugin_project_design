#!/usr/bin/env python3
r"""Check a Product Backlog artefact and its rendered documents.

Read-only: the script never writes a file. It reports structural defects of
`<workspace>/product-backlog.md` (EPIC and User Stories tables, column
counts, identifiers, EPIC and user-story links, Périmètre values and the
scope of each EPIC, the
`***\<A VALIDER\>***` marker, link with inventory 2.1 of the Functional
Design, totals, lost or written user values, including those of an old
layout, old layout) and of its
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
EPIC_SECTIONS = {"epic"}
STORY_SECTIONS = {"user stories"}
OLD_PART_SECTIONS = {"mvp", "hors mvp", "outside mvp"}
SCOPE_VALUES = {"MVP", "Hors MVP", "Outside MVP"}
EPIC_ID = re.compile(r"\bEPIC-\d{3}\b")
UNESCAPED_MARKER = re.compile(r"(?<!\\)<A VALIDER")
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
    """The EPIC and User Stories tables of the managed backlog."""
    return [table for table in tables if table.section.lower() in EPIC_SECTIONS | STORY_SECTIONS]


def value_tables(tables: list[Table]) -> list[Table]:
    """Tables that carry user values: the two managed tables and the parts of a seeded or old file."""
    return [table for table in tables
            if table.section.lower() in EPIC_SECTIONS | STORY_SECTIONS | OLD_PART_SECTIONS]


def is_total(row: list[str]) -> bool:
    return bool(row) and plain(row[0]).lower() == "total"


def story_tables(tables: list[Table]) -> list[Table]:
    return [table for table in tables if table.section.lower() in STORY_SECTIONS]


def epic_tables(tables: list[Table]) -> list[Table]:
    return [table for table in tables if table.section.lower() in EPIC_SECTIONS]


def inventory_lines(functional_design: str) -> list[str]:
    lines: list[str] = []
    inside = False
    for line in functional_design.splitlines():
        if re.match(r"^###\s+2\.1\b", line):
            inside = True
            continue
        if inside and re.match(r"^#{1,3}\s", line):
            break
        if inside and line.strip().startswith("|"):
            lines.append(line)
    return lines


def inventory_features(functional_design: str, pattern: re.Pattern = US_PATTERN) -> set[str]:
    """User-story identifiers of inventory 2.1, withdrawn features excluded."""
    active: set[str] = set()
    for line in inventory_lines(functional_design):
        for segment in re.split(r"<br\s*/?>", line):
            if any(marker in segment for marker in WITHDRAWN):
                continue
            active.update(pattern.findall(segment))
    return active


def not_carried(tables: list[Table]) -> set[str]:
    found: set[str] = set()
    for table in tables:
        if [column_name(cell) for cell in table.header] in (["Paramètre", "Valeur"], ["Parameter", "Value"]):
            for row in table.rows:
                if plain(row[0]).lower() in NOT_CARRIED and len(row) > 1:
                    found.update(US_PATTERN.findall(row[1]))
    return found


def check_columns(tables: list[Table]) -> list[Issue]:
    issues = []
    for table in tables:
        for row, line in zip(table.rows, table.row_lines):
            if len(row) != len(table.header):
                issues.append(Issue("column-count", f"line {line}",
                                    f"{len(row)} cells for {len(table.header)} columns"))
    return issues


def check_old_layout(tables: list[Table]) -> list[Issue]:
    for table in tables:
        names = {column_name(cell) for cell in table.header}
        if table.section.lower() in OLD_PART_SECTIONS or names & {"FNC", "Écart", "Ecart", "Gap"}:
            return [Issue("old-layout", f"line {table.line}",
                          "old backlog layout (MVP / Hors MVP parts, FNC or Écart column); "
                          "product-backlog converts it to the EPIC and User Stories tables on the user's agreement")]
    return []


def check_identifiers(parts: list[Table]) -> list[Issue]:
    issues: list[Issue] = []
    seen: dict[str, int] = {}
    for table in parts:
        id_column = index_of(table.header, "ID")
        if id_column is None:
            continue
        for row, line in zip(table.rows, table.row_lines):
            for identifier in ID_PATTERN.findall(row[id_column])[:1]:
                if identifier in seen:
                    issues.append(Issue("duplicate-id", f"line {line}",
                                        f"{identifier} already used line {seen[identifier]}"))
                else:
                    seen[identifier] = line
    return issues


def story_epics(tables: list[Table]) -> dict[str, str | None]:
    """User-story identifier → the EPIC identifier its EPIC cell names."""
    found: dict[str, str | None] = {}
    for table in story_tables(tables):
        id_column, epic_column = index_of(table.header, "ID"), index_of(table.header, "EPIC")
        if id_column is None:
            continue
        for row in table.rows:
            for key in US_PATTERN.findall(row[id_column])[:1]:
                epic = EPIC_ID.findall(row[epic_column]) if epic_column is not None else []
                found[key] = epic[0] if epic else None
    return found


def check_features(tables: list[Table], functional_design: str | None) -> list[Issue]:
    issues: list[Issue] = []
    used = set(story_epics(tables))
    for table in story_tables(tables):
        for row in table.malformed:  # still counts as covering its user stories
            used.update(US_PATTERN.findall(" ".join(row[:1])))
    if functional_design is None:
        return issues
    active = inventory_features(functional_design)
    if not active and inventory_features(functional_design, FNC_PATTERN):
        return [Issue("fd-old-identifiers", "inventory 2.1",
                      "the Functional Design still uses FNC identifiers; functional-design converts them "
                      "to US identifiers on the user's agreement")]
    for feature in sorted(active - used - not_carried(tables)):
        issues.append(Issue("missing-us", "inventory 2.1",
                            f"{feature} is in inventory 2.1 but in no backlog row"))
    for feature in sorted(used - active):
        issues.append(Issue("unknown-us", "backlog",
                            f"{feature} is not an active user story of inventory 2.1"))
    return issues


def check_epic_stories(tables: list[Table]) -> list[Issue]:
    issues: list[Issue] = []
    epics_of = story_epics(tables)
    listed: dict[str, set[str]] = {}
    for table in epic_tables(tables):
        id_column, stories = index_of(table.header, "ID"), index_of(table.header, "User Stories")
        if id_column is None or stories is None:
            continue
        for row, line in zip(table.rows, table.row_lines):
            keys = EPIC_ID.findall(row[id_column])[:1]
            if not keys:
                continue
            listed[keys[0]] = set(US_PATTERN.findall(row[stories]))
            for story in sorted(listed[keys[0]]):
                if epics_of.get(story) and epics_of[story] != keys[0]:
                    issues.append(Issue("epic-story-mismatch", f"line {line}",
                                        f"{story} is listed under {keys[0]} but its row names {epics_of[story]}"))
    for story, epic in sorted(epics_of.items()):
        if epic in listed and story not in listed[epic]:
            issues.append(Issue("epic-story-mismatch", story,
                                f"{story} names {epic}, whose User Stories cell does not list it"))
    return issues


REQUIRED_COLUMNS = {
    "EPIC": (("ID",), ("EPIC",), ("User Stories",), ("Source",), ("Périmètre", "Scope")),
    "User Stories": (("ID",), ("EPIC",), ("User Story",), ("Source",), ("Périmètre", "Scope")),
}


def check_structure(tables: list[Table]) -> list[Issue]:
    """The managed backlog holds an EPIC table and a User Stories table with their structural columns."""
    issues: list[Issue] = []
    for section, required in REQUIRED_COLUMNS.items():
        found = [table for table in tables if table.section.lower() == section.lower()]
        if not found:
            issues.append(Issue("missing-table", section, f"the « {section} » table is missing"))
            continue
        for table in found:
            for names in required:
                if index_of(table.header, *names) is None:
                    issues.append(Issue("missing-column", f"line {table.line}",
                                        f"« {section} » table without its « {names[0]} » column"))
    return issues


def check_epic_references(tables: list[Table]) -> list[Issue]:
    """Every story names an existing EPIC, and every story an EPIC lists has a row."""
    issues: list[Issue] = []
    epics: set[str] = set()
    for table in epic_tables(tables):
        id_column = index_of(table.header, "ID")
        if id_column is None:
            continue
        for row in table.rows:
            epics.update(EPIC_ID.findall(row[id_column])[:1])
    rows = story_epics(tables)
    present = set(rows)
    for table in story_tables(tables):
        for row in table.malformed:  # reported as column-count, still a row
            present.update(US_PATTERN.findall(" ".join(row[:1])))
    for story, epic in sorted(rows.items()):
        if epic is None or epic not in epics:
            issues.append(Issue("unknown-epic", story,
                                f"{story} names {'no EPIC identifier' if epic is None else epic}, "
                                "absent from the EPIC table"))
    for table in epic_tables(tables):
        id_column, stories = index_of(table.header, "ID"), index_of(table.header, "User Stories")
        if id_column is None or stories is None:
            continue
        for row, line in zip(table.rows, table.row_lines):
            for story in sorted(set(US_PATTERN.findall(row[stories])) - present):
                issues.append(Issue("story-without-row", f"line {line}",
                                    f"{story} is listed by {plain(row[id_column])} but has no User Stories row"))
    return issues


def check_epic_scope(tables: list[Table]) -> list[Issue]:
    """An EPIC is MVP as soon as one of its user stories is MVP, otherwise Hors MVP."""
    issues: list[Issue] = []
    scope_of: dict[str, str] = {}
    for table in story_tables(tables):
        id_column, scope = index_of(table.header, "ID"), index_of(table.header, "Périmètre", "Scope")
        if id_column is None or scope is None:
            continue
        for row in table.rows:
            for key in US_PATTERN.findall(row[id_column])[:1]:
                scope_of[key] = plain(row[scope])
    for table in epic_tables(tables):
        id_column, stories, scope = (index_of(table.header, "ID"), index_of(table.header, "User Stories"),
                                     index_of(table.header, "Périmètre", "Scope"))
        if None in (id_column, stories, scope):
            continue
        for row, line in zip(table.rows, table.row_lines):
            listed = [scope_of[story] for story in US_PATTERN.findall(row[stories]) if story in scope_of]
            if not listed:
                continue
            expected_mvp = "MVP" in listed
            if (plain(row[scope]) == "MVP") != expected_mvp:
                issues.append(Issue("epic-scope", f"line {line}",
                                    f"{plain(row[id_column])} is « {plain(row[scope])} »; an EPIC is MVP as soon "
                                    "as one of its user stories is MVP, otherwise Hors MVP"))
    return issues


def check_scope(parts: list[Table]) -> list[Issue]:
    issues = []
    for table in parts:
        position = index_of(table.header, "Périmètre", "Scope")
        if position is None:
            continue
        for row, line in zip(table.rows, table.row_lines):
            if not is_total(row) and plain(row[position]) not in SCOPE_VALUES:
                issues.append(Issue("scope-value", f"line {line}",
                                    f"Périmètre « {plain(row[position])} »: expected MVP or Hors MVP"))
    return issues


def check_marker(backlog: str) -> list[Issue]:
    return [Issue("unescaped-marker", f"line {backlog.count(chr(10), 0, match.start()) + 1}",
                  "write `***\\<A VALIDER\\>***`: without backslashes the marker is read as an HTML tag")
            for match in UNESCAPED_MARKER.finditer(backlog)]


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
        if table.section.lower() not in EPIC_SECTIONS:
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


def old_keys(tables: list[Table]) -> dict[str, str]:
    """Old row identifier → its user story `US-<num>` when the row carried exactly one feature.

    A backlog managed before product-backlog 0.3 numbered its own user stories and linked
    them to features in an FNC column; a seeded file before functional-design 0.16 used the
    FNC identifier itself. The feature number is the new user-story number. A row grouping
    several features, or a feature split over several rows, keeps its old identifier: its
    values must go to « Valeurs à reporter »."""
    features: dict[str, list[str]] = {}
    for table in value_tables(tables):
        if table.section.lower() not in OLD_PART_SECTIONS:
            continue
        id_column, fnc_column = index_of(table.header, "ID"), index_of(table.header, "FNC")
        if id_column is None:
            continue
        for row in table.rows:
            if is_total(row):
                continue
            key = plain(row[id_column])
            cell = row[fnc_column] if fnc_column is not None else row[id_column]
            features[key] = FNC_PATTERN.findall(cell)
    counts: dict[str, int] = {}
    for found in features.values():
        for feature in found:
            counts[feature] = counts.get(feature, 0) + 1
    return {key: "US-" + found[0].split("-")[1] for key, found in features.items()
            if len(found) == 1 and counts[found[0]] == 1}


def user_values(text: str) -> list[tuple[str, str, str]]:
    """(key, column, value) for every user value, keyed by row identifier."""
    values = []
    tables = parse_tables(text)
    mapping = old_keys(tables)
    for table in value_tables(tables):
        id_column = index_of(table.header, "ID")
        for row in table.rows:
            if id_column is None or id_column >= len(row) or is_total(row):
                continue
            key = plain(row[id_column])
            if table.section.lower() in OLD_PART_SECTIONS:
                key = mapping.get(key, key)
            for position, label in enumerate(table.header):
                column = user_column(label)
                if column and position < len(row) and plain(row[position]):
                    values.append((key, column, plain(row[position])))
    values.extend(carried_over(tables))
    return values


def row_cells(text: str) -> dict[str, dict[str, str]]:
    """User-column cells, empty or not, of every row carrying user values, by identifier.

    Rows of a seeded or old file are keyed by their user story (see `old_keys`)."""
    cells: dict[str, dict[str, str]] = {}
    tables = parse_tables(text)
    mapping = old_keys(tables)
    for table in value_tables(tables):
        id_column = index_of(table.header, "ID")
        if id_column is None:
            continue
        old = table.section.lower() in OLD_PART_SECTIONS
        for row in table.rows:
            if id_column < len(row) and len(row) == len(table.header) and not is_total(row):
                key = plain(row[id_column])
                cells[mapping.get(key, key) if old else key] = {
                    user_column(label): plain(row[position])
                    for position, label in enumerate(table.header) if user_column(label)
                }
    return cells


def pending_values(document: str, working: str, cleared: bool = False) -> list[dict]:
    """User-column values typed in the document that the working file does not hold yet.

    With `cleared`, a cell emptied in the document (its row and column present in
    the document, the working file's cell not empty) is reported too, with an
    empty document value. Pass it only for a registered document that is not
    stale: working cells filled since the last generation, for example by a
    spreadsheet import, are then never mistaken for cleared ones."""
    typed = row_cells(document)
    known = row_cells(working)
    found = []
    for key, columns in typed.items():
        for column, value in columns.items():
            before = known.get(key, {}).get(column, "")
            if value != before and (value or cleared):
                found.append({"id": key, "column": column, "document": value, "working": before})
    return sorted(found, key=lambda item: (item["id"], item["column"]))


def strip_user_values(text: str) -> str:
    """The text without user-column values and total rows; every other line is untouched.

    Typing a value or editing a total row is then not a hand edit of the document."""
    lines = text.split("\n")
    dropped: set[int] = set()
    for table in value_tables(parse_tables(text)):
        positions = [position for position, label in enumerate(table.header) if user_column(label)]
        for row, number in zip(table.rows, table.row_lines):
            index = number - 1
            if is_total(row):
                dropped.add(index)
            elif len(row) == len(table.header):
                lines[index] = "| " + " | ".join("" if position in positions else cell
                                                  for position, cell in enumerate(row)) + " |"
    return "\n".join(line for index, line in enumerate(lines) if index not in dropped)


def check_written_columns(current: str, previous: str, accepted: set[str] = frozenset()) -> list[Issue]:
    """A user column empty before must not be filled by the skill, except an import the user accepted."""
    issues = []
    before = row_cells(previous)
    reported = carried_over(parse_tables(previous))
    reported_values = {(column, value) for _, column, value in reported}
    for key, columns in row_cells(current).items():
        if key in accepted:
            continue
        for column, value in columns.items():
            if not value or before.get(key, {}).get(column):
                continue
            if (key, column, value) in reported or (key not in before and (column, value) in reported_values):
                continue
            issues.append(Issue("user-column-written", key,
                                f"{key}: {column} « {value} » was empty; only the user fills it"))
    return issues


def signatures(text: str) -> dict[tuple[str, ...], str]:
    """EPIC and user-story identifiers by the text they name."""
    found: dict[tuple[str, ...], str] = {}
    tables = parse_tables(text)
    for table in epic_tables(tables):
        identifier, module, epic = (index_of(table.header, name) for name in ("ID", "Module", "EPIC"))
        if None in (identifier, module, epic):
            continue
        for row in table.rows:
            if len(row) == len(table.header) and not is_total(row):
                found[("EPIC", plain(row[module]), plain(row[epic]))] = plain(row[identifier])
    for table in story_tables(tables):
        identifier, epic, story = (index_of(table.header, name) for name in ("ID", "EPIC", "User Story"))
        if None in (identifier, epic, story):
            continue
        for row in table.rows:
            if len(row) == len(table.header):
                name = EPIC_ID.sub("", plain(row[epic])).strip()
                found[("US", name, plain(row[story]))] = plain(row[identifier])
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
    now = {(key, column): value for key, column, value in user_values(current)}
    kept = carried_over(parse_tables(current))
    tables = parse_tables(previous)
    old = {new: key for key, new in old_keys(tables).items()}
    for key, column, value in user_values(previous):
        if key in accepted or now.get((key, column)) == value or (key, column, value) in kept:
            continue
        if (old.get(key), column, value) in kept:  # carried over under its old identifier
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
                            "to a separate file under the documents folder"))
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
    old_layout = check_old_layout(tables)
    issues += old_layout
    issues += check_references(tables)
    issues += check_identifiers(parts)
    issues += check_features(tables, functional_design)
    if not old_layout:
        issues += check_structure(tables)
        issues += check_epic_references(tables)
        issues += check_epic_scope(tables)
    issues += check_epic_stories(tables)
    issues += check_scope(parts)
    issues += check_marker(backlog)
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
DETAILED_TABS = ("détaill", "detail", "par epic", "by epic")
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
    kinds = {key.split("-")[0] for key in shown if ID_PATTERN.fullmatch(key)}
    issues = []
    for key, expected in artefact_rows(backlog).items():
        if key.split("-")[0] not in kinds:
            continue  # a spreadsheet shows the EPIC and the User Stories tables in separate tabs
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
    markdown = commands.add_parser("markdown", help="check the workspace product-backlog.md")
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
