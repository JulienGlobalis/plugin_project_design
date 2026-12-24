#!/usr/bin/env python3
"""Read a document-family member as normalized Markdown and compare two of them.

Pure module: it never reads the registry and never writes a file. A member is
a Markdown file, a Word file, a Google Docs export (Markdown), an Excel file or
Google Sheets values (JSON). Each is turned into Markdown by the same reader
at snapshot time and at comparison time, so a comparison isolates what the
user changed from the presentation.

Usage:
  document_content.py verify-docx --markdown PATH --docx PATH
  document_content.py diff-files --deliverable NAME --base PATH --current PATH

Prints one JSON object. `verify-docx` exits 0 when nothing is missing, 1 on a
mismatch; any error prints `{"status": "error", ...}` and exits 2.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import difflib
import io
import json
import os
from pathlib import Path
import re
import sys
from xml.etree import ElementTree
from zipfile import BadZipFile
import zlib

SCRIPT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIRECTORY not in sys.path:
    sys.path.insert(0, SCRIPT_DIRECTORY)

import backlog_check  # noqa: E402
from source_convert import ConversionError, Package, W, WordReader, cell as escape_cell  # noqa: E402

BACKLOG = "product-backlog"
FUNCTIONAL_OWNER = "functional-design"
FUNCTIONAL_COLUMNS = {
    "id", "application", "module", "epic", "description", "user stories", "user story",
    "critère d'acceptation", "critères d'acceptation", "critere d'acceptation",
    "acceptance criterion", "acceptance criteria",
    "informations complémentaires", "additional information", "source",
    "fonctionnalité", "description succincte", "profil", "feature", "short description", "profile",
}
PROPERTY_HEADERS = (["propriété", "valeur"], ["property", "value"])
DIFFERENCE_SECTIONS = ("différences", "differences")
# The takeover marker « Géré par `product-backlog` » (normalized), and its English form.
TAKEOVER_MARKERS = ("géré par product-backlog", "managed by product-backlog")
LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")
READ_ERRORS = (BadZipFile, ConversionError, ElementTree.ParseError, KeyError, ValueError, OSError,
               zlib.error, RuntimeError, NotImplementedError, EOFError, AttributeError, TypeError, IndexError)


class DocumentContentError(Exception):
    """A member cannot be read."""


@dataclass(frozen=True)
class Block:
    section: str
    kind: str
    text: str
    functional: bool = False


def normalize(text: str) -> str:
    text = LINK.sub(r"\1", text)
    text = text.replace("\\|", "|").replace("\\<", "<").replace("\\>", ">")
    text = re.sub(r"[*_`]", "", text)
    return re.sub(r"\s+", " ", text).strip()


# --------------------------------------------------------------------------
# Members to Markdown


def render_sheets(sheets: list[tuple[str, list[list[str]]]]) -> str:
    blocks = []
    for name, rows in sheets:
        rows = [row for row in rows if any(value.strip() for value in row)]
        lines = [f"## {name}"]
        if rows:
            width = max(len(row) for row in rows)
            rows = [row + [""] * (width - len(row)) for row in rows]
            lines.append("")
            lines.append("| " + " | ".join(escape_cell(value) for value in rows[0]) + " |")
            lines.append("|" + "---|" * width)
            lines.extend("| " + " | ".join(escape_cell(value) for value in row) + " |" for row in rows[1:])
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def docx_markdown(data: bytes) -> str:
    package = Package(io.BytesIO(data))
    try:
        if not package.has("word/document.xml"):
            raise DocumentContentError("Word package without word/document.xml")
        body = package.xml("word/document.xml").find(f"{W}body")
        blocks = WordReader(package).blocks(body) if body is not None else []
        return "\n\n".join(blocks) + "\n"
    finally:
        package.close()


def xlsx_markdown(data: bytes) -> str:
    sheets = []
    for sheet in backlog_check.read_workbook(io.BytesIO(data)):
        grid: dict[int, dict[int, str]] = {}
        for item in sheet.cells:
            grid.setdefault(item.row, {})[item.column] = item.text
        width = max((column for row in grid.values() for column in row), default=0)
        rows = [[grid[number].get(column, "") for column in range(1, width + 1)] for number in sorted(grid)]
        sheets.append((sheet.name, rows))
    return render_sheets(sheets)


def sheets_markdown(data: bytes) -> str:
    try:
        payload = json.loads(data.decode("utf-8"))
        # A JSON null cell is an empty cell.
        sheets = [(str(sheet["name"]),
                   [["" if value is None else str(value) for value in row] for row in sheet["rows"]])
                  for sheet in payload["sheets"]]
    except (UnicodeDecodeError, ValueError, KeyError, TypeError) as error:
        raise DocumentContentError(f"unreadable Google Sheets values: {error}") from error
    return render_sheets(sheets)


def member_markdown(member: str, data: bytes) -> str:
    if member in ("markdown", "google-docs"):
        try:
            return data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
        except UnicodeDecodeError as error:
            raise DocumentContentError(f"not UTF-8 text: {error}") from error
    if member not in ("docx", "xlsx", "google-sheets"):
        raise DocumentContentError(f"unknown member: {member}")
    try:
        if member == "docx":
            return docx_markdown(data)
        if member == "xlsx":
            return xlsx_markdown(data)
        return sheets_markdown(data)
    except DocumentContentError:
        raise
    except READ_ERRORS as error:
        raise DocumentContentError(f"unreadable {member} file: {error}") from error


# --------------------------------------------------------------------------
# Markdown blocks


def scan_lines(markdown: str):
    """Yield (kind, level, payload, first_row, line): `line` is the 1-based number of the block's first line."""
    paragraph: list[str] = []
    start = 0
    in_table = False

    def flush():
        if paragraph:
            yield ("paragraph", 0, " ".join(paragraph), False, start)
            paragraph.clear()

    for number, line in enumerate(markdown.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("|"):
            yield from flush()
            cells = backlog_check.split_row(stripped)
            if backlog_check.is_separator(cells):
                continue
            yield ("row", 0, cells, not in_table, number)
            in_table = True
            continue
        in_table = False
        if not stripped:
            yield from flush()
            continue
        heading = HEADING.match(stripped)
        item = ITEM.match(line)
        if heading:
            yield from flush()
            yield ("heading", len(heading.group(1)), heading.group(2), False, number)
        elif item:
            yield from flush()
            yield ("item", 0, item.group(1), False, number)
        else:
            if not paragraph:
                start = number
            paragraph.append(stripped)
    yield from flush()


def scan(markdown: str):
    """Yield (kind, level, payload, first_row): payload is the raw text, or the cells of a row."""
    for kind, level, payload, first_row, _ in scan_lines(markdown):
        yield kind, level, payload, first_row


def markdown_blocks(markdown: str, dropped: frozenset[int] = frozenset(),
                    functional: frozenset[int] = frozenset()) -> list[Block]:
    """The blocks of `markdown`, without the rows of the `dropped` lines; `functional` lines are marked."""
    blocks = []
    section = ""
    for kind, _, payload, _, line in scan_lines(markdown):
        if kind == "row":
            if line in dropped:
                continue
            text = " | ".join(normalize(cell) for cell in payload)
        else:
            text = normalize(payload)
        if kind == "heading":
            section = text
        blocks.append(Block(section, kind, text, line in functional))
    return blocks


# --------------------------------------------------------------------------
# Differences


def block_pairs(before: list[Block], after: list[Block]) -> list[tuple[Block | None, Block | None]]:
    """The changed blocks, paired by position inside each changed run (None: added or removed)."""
    matcher = difflib.SequenceMatcher(
        None, [(b.kind, b.text) for b in before], [(b.kind, b.text) for b in after], autojunk=False)
    pairs: list[tuple[Block | None, Block | None]] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        old, new = before[i1:i2], after[j1:j2]
        for position in range(max(len(old), len(new))):
            pairs.append((old[position] if position < len(old) else None,
                          new[position] if position < len(new) else None))
    return pairs


def block_difference(old: Block | None, new: Block | None) -> dict:
    shown = new or old
    return {"section": shown.section, "before": old.text if old else None, "after": new.text if new else None}


def written_differences(base: str, current: str) -> list[dict]:
    return [block_difference(old, new) for old, new in block_pairs(markdown_blocks(base), markdown_blocks(current))]


def column_owner(label: str) -> str:
    name = backlog_check.column_name(label).lower().replace("’", "'").replace("‘", "'")  # typographic apostrophe
    return FUNCTIONAL_OWNER if name in FUNCTIONAL_COLUMNS else BACKLOG


def backlog_tables(markdown: str) -> list[tuple[str, dict[str, dict[str, str]], list[tuple[str, str]]]]:
    """Per table with an ID column: (section, first row of each ID, repeated rows as (ID, text))."""
    tables = []
    for table in backlog_check.parse_tables(markdown):
        if table.section.lower().startswith(DIFFERENCE_SECTIONS):
            continue
        position = backlog_check.index_of(table.header, "ID")
        if position is None:
            continue
        names = [backlog_check.column_name(label) for label in table.header]
        rows: dict[str, dict[str, str]] = {}
        texts: dict[str, str] = {}
        repeated: list[tuple[str, str]] = []
        for row in table.rows:
            if backlog_check.is_total(row):
                continue
            row = row + [""] * (len(names) - len(row))
            identifier = normalize(row[position])
            if not identifier:
                continue
            text = " | ".join(normalize(value) for value in row)
            if identifier in rows:
                repeated.append((identifier, text))
                continue
            rows[identifier] = {name: normalize(value) for name, value in zip(names, row)}
            texts[identifier] = text
        tables.append((table.section, rows, texts, repeated))
    return tables


def pair_indexes(before: list, after: list) -> list[tuple[int | None, int]]:
    """Match each current table with the base table of the same section, else of the same position."""
    used: set[int] = set()
    pairs = []
    for index, current in enumerate(after):
        match = next((i for i, old in enumerate(before) if i not in used and old[0] == current[0]), None)
        if match is None and index < len(before) and index not in used:
            match = index
        if match is not None:
            used.add(match)
        pairs.append((match, index))
    return pairs


def pair_tables(before: list, after: list) -> list[tuple]:
    return [(before[match] if match is not None else None, after[index])
            for match, index in pair_indexes(before, after)]


def backlog_differences(base: str, current: str) -> list[dict]:
    result: list[dict] = []
    seen: set[tuple] = set()

    def record(item: dict) -> None:
        key = (item["id"], item["column"], item["after"])
        if key not in seen:
            seen.add(key)
            result.append(item)

    for old, (section, rows, texts, repeated) in pair_tables(backlog_tables(base), backlog_tables(current)):
        old_rows, old_texts = (old[1], old[2]) if old else ({}, {})
        for identifier, values in rows.items():
            if identifier not in old_rows:
                record({"id": identifier, "column": None, "before": None, "after": texts[identifier],
                        "owner": FUNCTIONAL_OWNER, "table": section})
                continue
            previous = old_rows[identifier]
            for column in list(values) + [name for name in previous if name not in values]:
                if previous.get(column, "") != values.get(column, ""):
                    record({"id": identifier, "column": column, "before": previous.get(column, ""),
                            "after": values.get(column, ""), "owner": column_owner(column), "table": section})
        for identifier, text in repeated:
            record({"id": identifier, "column": None, "before": None, "after": text,
                    "owner": FUNCTIONAL_OWNER, "table": section})
        for identifier in old_rows:
            if identifier not in rows:
                record({"id": identifier, "column": None, "before": old_texts[identifier], "after": None,
                        "owner": FUNCTIONAL_OWNER, "table": section})
    return result


def backlog_writer(*contents: str) -> str:
    """The skill that writes the backlog working file: `product-backlog` once its takeover marker is there."""
    for content in contents:
        flat = normalize(content).casefold()
        if any(marker in flat for marker in TAKEOVER_MARKERS):
            return BACKLOG
    return FUNCTIONAL_OWNER


def backlog_rest(markdown: str, paired: set[int]) -> list[Block]:
    """The blocks outside the ID-keyed rows and the total rows, functional content marked.

    Functional content is a row without an ID inside a table with an ID column, and a table with an ID
    column present on one side only (index not in `paired`), with the heading just above it."""
    dropped: set[int] = set()
    functional: set[int] = set()
    unpaired_headers: set[int] = set()
    keyed = 0
    for table in backlog_check.parse_tables(markdown):
        position = backlog_check.index_of(table.header, "ID")
        if position is None or table.section.lower().startswith(DIFFERENCE_SECTIONS):
            continue
        if keyed not in paired:
            functional.add(table.line)
            unpaired_headers.add(table.line)
        for row, line in zip(table.rows, table.row_lines):
            identifier = normalize(row[position]) if position < len(row) else ""
            if backlog_check.is_total(row) or identifier:
                dropped.add(line)
            else:
                functional.add(line)
        keyed += 1
    previous = None
    for kind, _, _, _, line in scan_lines(markdown):
        if kind == "row" and line in unpaired_headers and previous and previous[0] == "heading":
            functional.add(previous[1])
        previous = (kind, line)
    return markdown_blocks(markdown, frozenset(dropped), frozenset(functional))


def rest_differences(base: str, current: str, working: str | None = None) -> list[dict]:
    """Backlog differences outside the ID-keyed rows, by block, each with its owner."""
    pairs = pair_indexes(backlog_tables(base), backlog_tables(current))
    before = backlog_rest(base, {match for match, _ in pairs if match is not None})
    after = backlog_rest(current, {index for match, index in pairs if match is not None})
    writer = backlog_writer(working) if working is not None else backlog_writer(base, current)
    result = []
    for old, new in block_pairs(before, after):
        item = block_difference(old, new)
        item["owner"] = FUNCTIONAL_OWNER if any(block and block.functional for block in (old, new)) else writer
        result.append(item)
    return result


def differences(deliverable: str, base: str, current: str, working: str | None = None) -> list[dict]:
    if deliverable == BACKLOG:
        return backlog_differences(base, current) + rest_differences(base, current, working)
    return written_differences(base, current)


def merge_members(deliverable: str, per_member: dict[str, list[dict]]) -> list[dict]:
    merged: dict[tuple, dict] = {}
    for member, items in per_member.items():
        for item in items:
            if deliverable == BACKLOG and "id" in item:
                key = (item["id"], item["column"])
                extra = {"id": item["id"], "column": item["column"], "owner": item["owner"]}
            else:
                key = (item["section"], item["before"] if item["before"] is not None else item["after"])
                extra = {"section": item["section"]}
                if "owner" in item:
                    extra["owner"] = item["owner"]
            slot = ("id" in extra, *key)
            entry = merged.setdefault(slot, {"key": list(key), "before": item["before"], "values": {}, **extra})
            entry["values"].setdefault(member, item["after"])
            listed = entry.setdefault("all_values", [])
            if not any(v["member"] == member and v["after"] == item["after"] for v in listed):
                listed.append({"member": member, "table": item.get("table"), "after": item["after"]})
    for entry in merged.values():
        entry["conflict"] = len({value["after"] for value in entry["all_values"]}) > 1
    return list(merged.values())


# --------------------------------------------------------------------------
# Word verification


def texts(markdown: str, skip_headline: bool) -> list[str]:
    found: list[str] = []
    skipping = False
    for kind, level, payload, first in scan(markdown):
        if kind == "row":
            cells = [normalize(value.replace("<br>", " ")) for value in payload]
            if first:
                skipping = skip_headline and [value.lower() for value in cells] in PROPERTY_HEADERS
            if not skipping:
                found.extend(value for value in cells if value)
            continue
        skipping = False
        if kind == "heading" and level == 1 and skip_headline:
            continue
        value = normalize(payload.replace("<br>", " "))
        if value:
            found.append(value)
    return found


def missing_in_docx(markdown: str, docx: bytes) -> list[str]:
    word = texts(member_markdown("docx", docx), False)
    header = backlog_check.parse_header(markdown)
    missing: list[str] = []
    for key in ("title", "subtitle", "version", "date"):
        value = normalize(header.get(key, ""))
        if value and value not in missing and not any(value in text for text in word):
            missing.append(value)
    position = 0
    for text in texts(markdown, True):
        try:
            position = word.index(text, position) + 1
        except ValueError:
            missing.append(text)
    return missing


# --------------------------------------------------------------------------
# Command line


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("verify-docx", help="check that a Word file carries all the Markdown text")
    verify.add_argument("--markdown", required=True)
    verify.add_argument("--docx", required=True)
    diff = commands.add_parser("diff-files", help="differences between two files of the same member")
    diff.add_argument("--deliverable", required=True)
    diff.add_argument("--base", required=True)
    diff.add_argument("--current", required=True)
    return parser


def member_of(path: str) -> str:
    kinds = {".md": "markdown", ".docx": "docx", ".xlsx": "xlsx", ".json": "google-sheets"}
    suffix = Path(path).suffix.lower()
    if suffix not in kinds:
        raise DocumentContentError(f"unsupported file type: {path}")
    return kinds[suffix]


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "verify-docx":
            markdown = member_markdown("markdown", Path(args.markdown).read_bytes())
            missing = missing_in_docx(markdown, Path(args.docx).read_bytes())
            print(json.dumps({"status": "mismatch" if missing else "ok", "missing": missing},
                             ensure_ascii=False, sort_keys=True))
            return 1 if missing else 0
        base = member_markdown(member_of(args.base), Path(args.base).read_bytes())
        current = member_markdown(member_of(args.current), Path(args.current).read_bytes())
        print(json.dumps({"status": "ok", "differences": differences(args.deliverable, base, current)},
                         ensure_ascii=False, sort_keys=True))
        return 0
    except (DocumentContentError, OSError) as error:
        print(json.dumps({"status": "error", "error": str(error)}, ensure_ascii=False, sort_keys=True))
        return 2


if __name__ == "__main__":
    import document_content

    raise SystemExit(document_content.main())
