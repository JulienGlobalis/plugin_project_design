#!/usr/bin/env python3
"""Convert project sources to Markdown copies, locally and read-only.

The converters only read the source file: no network access, no macro or
active content is executed. Office files are read as XML with the standard
library; PDF files need the optional `pypdf` package. Each converter returns
the Markdown body of the copy; the caller adds the YAML header and writes the
copy outside the user's source folder.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timedelta
import io
import posixpath
import re
from pathlib import Path
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

CONVERTER_VERSION = "1.0"
STDLIB_CONVERTER = f"project-design source_convert {CONVERTER_VERSION}"

MAX_SOURCE_BYTES = 200 * 1024 * 1024
MAX_PART_BYTES = 100 * 1024 * 1024
MAX_PACKAGE_BYTES = 400 * 1024 * 1024
MAX_PACKAGE_PARTS = 20000
MAX_SHEET_ROWS = 20000

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"

PDF_KINDS = {"pdf"}
DOCX_KINDS = {"docx", "docm"}
PPTX_KINDS = {"pptx", "pptm"}
XLSX_KINDS = {"xlsx", "xlsm"}
CSV_KINDS = {"csv"}
CONVERTIBLE_KINDS = PDF_KINDS | DOCX_KINDS | PPTX_KINDS | XLSX_KINDS | CSV_KINDS
# Text formats readable as they are: the index points to the original.
DIRECT_KINDS = {"md", "markdown", "txt", "xml"}
IMAGE_KINDS = {"png", "jpg", "jpeg", "gif", "webp", "tif", "tiff", "bmp", "heic", "svg"}


class ConversionError(Exception):
    """Raised when a source cannot be converted; the message is recorded."""


@dataclass
class Conversion:
    body: str
    converter: str
    pages: int | None
    ocr_needed: bool = False


def source_kind(path: str) -> str:
    suffix = Path(path).suffix.lower().lstrip(".")
    return suffix or "none"


def convert(path: Path, kind: str) -> Conversion:
    """Convert one source file; raise ConversionError on failure."""
    if path.stat().st_size > MAX_SOURCE_BYTES:
        raise ConversionError("file too large to convert")
    try:
        if kind in PDF_KINDS:
            return convert_pdf(path)
        if kind in DOCX_KINDS:
            return convert_docx(path)
        if kind in PPTX_KINDS:
            return convert_pptx(path)
        if kind in XLSX_KINDS:
            return convert_xlsx(path)
        if kind in CSV_KINDS:
            return convert_csv(path)
    except ConversionError:
        raise
    except BadZipFile as error:
        raise ConversionError(f"invalid Office file: {error}") from error
    except ElementTree.ParseError as error:
        raise ConversionError(f"invalid XML content: {error}") from error
    except Exception as error:  # noqa: BLE001 - recorded, never interrupts the sync
        raise ConversionError(f"{type(error).__name__}: {error}") from error
    raise ConversionError(f"no converter for .{kind} files")


# --------------------------------------------------------------------------
# Markdown helpers


def cell(value: str) -> str:
    text = re.sub(r"\s*\n\s*", "<br>", value.strip())
    return text.replace("|", "\\|")


def table(rows: list[list[str]]) -> str:
    rows = [row for row in rows if any(value.strip() for value in row)]
    if not rows:
        return "_Tableau vide._"
    width = max(len(row) for row in rows)
    rows = [row + [""] * (width - len(row)) for row in rows]
    lines = ["| " + " | ".join(cell(value) for value in rows[0]) + " |"]
    lines.append("|" + "---|" * width)
    lines.extend("| " + " | ".join(cell(value) for value in row) + " |" for row in rows[1:])
    return "\n".join(lines)


def title(path: Path) -> str:
    return f"# {path.name}"


# --------------------------------------------------------------------------
# Office packages


class Package:
    """Read-only access to an Office (OOXML) package with size limits."""

    def __init__(self, path: Path) -> None:
        self.zip = ZipFile(path)
        infos = self.zip.infolist()
        if len(infos) > MAX_PACKAGE_PARTS:
            raise ConversionError("Office package has too many parts")
        if sum(info.file_size for info in infos) > MAX_PACKAGE_BYTES:
            raise ConversionError("Office package is too large once decompressed")
        self.names = {info.filename for info in infos}

    def has(self, name: str) -> bool:
        return name in self.names

    def xml(self, name: str) -> ElementTree.Element:
        info = self.zip.getinfo(name)
        if info.file_size > MAX_PART_BYTES:
            raise ConversionError(f"Office part too large: {name}")
        data = self.zip.read(name)
        # OOXML parts never declare a DTD: refuse entity tricks outright.
        if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
            raise ConversionError(f"Office part declares a DTD: {name}")
        return ElementTree.fromstring(data)

    def relationships(self, part: str) -> dict[str, tuple[str, str]]:
        """Return {relationship id: (type, target part)} for a part."""
        directory, name = posixpath.split(part)
        rels = posixpath.join(directory, "_rels", f"{name}.rels")
        if not self.has(rels):
            return {}
        result = {}
        for rel in self.xml(rels).iter(f"{PR}Relationship"):
            if rel.get("TargetMode") == "External":
                continue
            target = rel.get("Target", "")
            if target.startswith("/"):
                resolved = target.lstrip("/")
            else:
                resolved = posixpath.normpath(posixpath.join(directory, target))
            result[rel.get("Id", "")] = (rel.get("Type", ""), resolved)
        return result

    def close(self) -> None:
        self.zip.close()


# --------------------------------------------------------------------------
# Word


class WordReader:
    def __init__(self, package: Package) -> None:
        self.package = package
        self.headings = self.read_heading_styles()
        self.comments = self.read_comments()
        self.comment_numbers: dict[str, int] = {}
        self.comment_text: dict[str, list[str]] = {}
        self.open_comments: set[str] = set()
        self.changes: list[tuple[str, str, str, str]] = []
        self.images = 0

    def read_heading_styles(self) -> dict[str, int]:
        levels: dict[str, int] = {}
        if not self.package.has("word/styles.xml"):
            return levels
        for style in self.package.xml("word/styles.xml").iter(f"{W}style"):
            style_id = style.get(f"{W}styleId", "")
            name = style.find(f"{W}name")
            label = (name.get(f"{W}val", "") if name is not None else "").lower()
            outline = style.find(f"{W}pPr/{W}outlineLvl")
            if label == "title":
                levels[style_id] = 1
            elif label.startswith("heading ") and label[8:].isdigit():
                levels[style_id] = int(label[8:])
            elif outline is not None and outline.get(f"{W}val", "").isdigit():
                levels[style_id] = int(outline.get(f"{W}val")) + 1
        return levels

    def read_comments(self) -> dict[str, tuple[str, str, str]]:
        comments: dict[str, tuple[str, str, str]] = {}
        if not self.package.has("word/comments.xml"):
            return comments
        for comment in self.package.xml("word/comments.xml").iter(f"{W}comment"):
            text = "\n".join(
                "".join(node.text or "" for node in paragraph.iter(f"{W}t"))
                for paragraph in comment.iter(f"{W}p")
            ).strip()
            comments[comment.get(f"{W}id", "")] = (
                comment.get(f"{W}author", ""),
                format_iso_date(comment.get(f"{W}date", "")),
                text,
            )
        return comments

    def comment_number(self, comment_id: str) -> int:
        if comment_id not in self.comment_numbers:
            self.comment_numbers[comment_id] = len(self.comment_numbers) + 1
        return self.comment_numbers[comment_id]

    def emit(self, out: list[str], text: str) -> None:
        out.append(text)
        for comment_id in self.open_comments:
            self.comment_text.setdefault(comment_id, []).append(text)

    def walk(self, element: ElementTree.Element, out: list[str]) -> None:
        for child in element:
            tag = child.tag
            if tag == f"{W}t" or tag == f"{W}delText":
                self.emit(out, child.text or "")
            elif tag == f"{W}tab":
                self.emit(out, " ")
            elif tag in (f"{W}br", f"{W}cr"):
                self.emit(out, " ")
            elif tag in (f"{W}drawing", f"{W}pict", f"{W}object"):
                self.images += 1
                out.append(f"[image n° {self.images}]")
            elif tag == f"{W}commentRangeStart":
                comment_id = child.get(f"{W}id", "")
                self.comment_number(comment_id)
                self.open_comments.add(comment_id)
            elif tag == f"{W}commentRangeEnd":
                self.open_comments.discard(child.get(f"{W}id", ""))
            elif tag == f"{W}commentReference":
                number = self.comment_number(child.get(f"{W}id", ""))
                out.append(f"[commentaire C{number}]")
            elif tag in (f"{W}ins", f"{W}moveTo"):
                self.tracked(child, out, "Insertion", "++")
            elif tag in (f"{W}del", f"{W}moveFrom"):
                self.tracked(child, out, "Suppression", "--")
            elif tag in (f"{W}instrText", f"{W}rPr", f"{W}pPr", f"{W}fldChar"):
                continue
            else:
                self.walk(child, out)

    def tracked(self, element: ElementTree.Element, out: list[str], label: str, mark: str) -> None:
        inner: list[str] = []
        self.walk(element, inner)
        text = "".join(part for part in inner if not part.startswith("[")).strip()
        if not text:
            out.extend(inner)
            return
        out.append(f"{{{mark}{''.join(inner)}{mark}}}")
        self.changes.append((
            label,
            element.get(f"{W}author", ""),
            format_iso_date(element.get(f"{W}date", "")),
            text,
        ))

    def paragraph(self, element: ElementTree.Element) -> str:
        out: list[str] = []
        self.walk(element, out)
        text = re.sub(r"[ \t]+", " ", "".join(out)).strip()
        if not text:
            return ""
        style = element.find(f"{W}pPr/{W}pStyle")
        level = self.headings.get(style.get(f"{W}val", "")) if style is not None else None
        outline = element.find(f"{W}pPr/{W}outlineLvl")
        if level is None and outline is not None and outline.get(f"{W}val", "").isdigit():
            level = int(outline.get(f"{W}val")) + 1
        if level:
            return "#" * min(level + 1, 6) + " " + text
        if element.find(f"{W}pPr/{W}numPr") is not None:
            return "- " + text
        return text

    def table(self, element: ElementTree.Element) -> str:
        rows = []
        for row in element.findall(f"{W}tr"):
            cells = []
            for table_cell in row.findall(f"{W}tc"):
                parts = []
                for paragraph in table_cell.iter(f"{W}p"):
                    out: list[str] = []
                    self.walk(paragraph, out)
                    text = re.sub(r"[ \t]+", " ", "".join(out)).strip()
                    if text:
                        parts.append(text)
                cells.append("\n".join(parts))
            rows.append(cells)
        return table(rows)

    def blocks(self, container: ElementTree.Element) -> list[str]:
        blocks = []
        for child in container:
            if child.tag == f"{W}p":
                text = self.paragraph(child)
                if text:
                    blocks.append(text)
            elif child.tag == f"{W}tbl":
                blocks.append(self.table(child))
            elif child.tag in (f"{W}sdt", f"{W}sdtContent", f"{W}customXml"):
                blocks.extend(self.blocks(child))
        return blocks


def convert_docx(path: Path) -> Conversion:
    package = Package(path)
    try:
        if not package.has("word/document.xml"):
            raise ConversionError("Word package without word/document.xml")
        reader = WordReader(package)
        body = package.xml("word/document.xml").find(f"{W}body")
        blocks = [title(path)] + (reader.blocks(body) if body is not None else [])
        if reader.comments:
            rows = [["N°", "Auteur", "Date", "Texte commenté", "Commentaire"]]
            ordered = sorted(
                reader.comments,
                key=lambda key: (reader.comment_numbers.get(key, 10**9), key),
            )
            for comment_id in ordered:
                author, date, text = reader.comments[comment_id]
                number = reader.comment_number(comment_id)
                anchored = "".join(reader.comment_text.get(comment_id, [])).strip()
                rows.append([f"C{number}", author, date, anchored, text])
            blocks += ["## Commentaires", table(rows)]
        if reader.changes:
            rows = [["Type", "Auteur", "Date", "Texte"]]
            rows += [list(change) for change in reader.changes]
            blocks += ["## Modifications suivies", table(rows)]
        return Conversion("\n\n".join(blocks) + "\n", STDLIB_CONVERTER, None)
    finally:
        package.close()


# --------------------------------------------------------------------------
# PowerPoint


def drawing_paragraphs(element: ElementTree.Element) -> list[str]:
    lines = []
    for paragraph in element.iter(f"{A}p"):
        parts = []
        for node in paragraph.iter():
            if node.tag == f"{A}t":
                parts.append(node.text or "")
            elif node.tag == f"{A}br":
                parts.append(" ")
        text = re.sub(r"\s+", " ", "".join(parts)).strip()
        if text:
            lines.append(text)
    return lines


def placeholder_type(shape: ElementTree.Element) -> str | None:
    placeholder = shape.find(f".//{P}nvPr/{P}ph")
    if placeholder is None:
        return None
    return placeholder.get("type", "body")


class SlideReader:
    def __init__(self, number: int) -> None:
        self.number = number
        self.heading: str | None = None
        self.blocks: list[str] = []

    def walk(self, container: ElementTree.Element) -> None:
        for shape in container:
            if shape.tag == f"{P}sp":
                kind = placeholder_type(shape)
                lines = drawing_paragraphs(shape)
                if kind in ("title", "ctrTitle") and self.heading is None and lines:
                    self.heading = " ".join(lines)
                elif kind not in ("sldNum", "dt", "ftr"):
                    self.blocks.extend(lines)
            elif shape.tag == f"{P}grpSp":
                self.walk(shape)
            elif shape.tag == f"{P}pic":
                self.blocks.append(f"[image diapositive {self.number}]")
            elif shape.tag == f"{P}graphicFrame":
                grid = shape.find(f".//{A}tbl")
                if grid is not None:
                    rows = [
                        ["\n".join(drawing_paragraphs(table_cell)) for table_cell in row.findall(f"{A}tc")]
                        for row in grid.findall(f"{A}tr")
                    ]
                    self.blocks.append(table(rows))
                elif shape.find(f".//{A}graphicData") is not None:
                    self.blocks.append(f"[graphique diapositive {self.number}]")


def convert_pptx(path: Path) -> Conversion:
    package = Package(path)
    try:
        presentation = "ppt/presentation.xml"
        if not package.has(presentation):
            raise ConversionError("PowerPoint package without ppt/presentation.xml")
        relationships = package.relationships(presentation)
        slide_list = package.xml(presentation).find(f"{P}sldIdLst")
        slide_ids = slide_list.findall(f"{P}sldId") if slide_list is not None else []
        blocks = [title(path)]
        for number, slide_id in enumerate(slide_ids, start=1):
            _, part = relationships.get(slide_id.get(f"{R}id", ""), ("", ""))
            if not package.has(part):
                continue
            slide = package.xml(part)
            reader = SlideReader(number)
            tree = slide.find(f"{P}cSld/{P}spTree")
            if tree is not None:
                reader.walk(tree)
            heading = f"## Diapositive {number}"
            if reader.heading:
                heading += f" — {reader.heading}"
            blocks.append(heading)
            if slide.get("show") == "0":
                blocks.append("_Diapositive masquée._")
            blocks.extend(reader.blocks)
            for kind, target in package.relationships(part).values():
                if kind.endswith("/notesSlide") and package.has(target):
                    notes = package.xml(target).find(f"{P}cSld/{P}spTree")
                    lines = []
                    for shape in notes.iter(f"{P}sp") if notes is not None else []:
                        if placeholder_type(shape) == "body":
                            lines.extend(drawing_paragraphs(shape))
                    if lines:
                        blocks += ["### Notes de l'orateur", "\n\n".join(lines)]
        return Conversion("\n\n".join(blocks) + "\n", STDLIB_CONVERTER, len(slide_ids))
    finally:
        package.close()


# --------------------------------------------------------------------------
# Excel

BUILTIN_DATE_FORMATS = set(range(14, 23)) | {45, 46, 47}


def is_date_format(code: str) -> bool:
    cleaned = re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', "", code).lower()
    if any(letter in cleaned for letter in "dyhs"):
        return True
    return "m" in cleaned and not re.search(r"[#0?]", cleaned)


def column_index(reference: str) -> int:
    index = 0
    for letter in re.match(r"[A-Z]*", reference.upper()).group(0):
        index = index * 26 + ord(letter) - 64
    return max(index - 1, 0)


def serial_date(value: str, date1904: bool) -> str:
    number = float(value)
    base = datetime(1904, 1, 1) if date1904 else datetime(1899, 12, 30)
    moment = base + timedelta(days=number)
    if number == int(number):
        return moment.strftime("%Y-%m-%d")
    return moment.strftime("%Y-%m-%d %H:%M")


def plain_number(value: str) -> str:
    try:
        number = float(value)
    except ValueError:
        return value
    if number.is_integer() and "e" not in value.lower() and abs(number) < 1e15:
        return str(int(number))
    return value


def convert_xlsx(path: Path) -> Conversion:
    package = Package(path)
    try:
        workbook_part = "xl/workbook.xml"
        if not package.has(workbook_part):
            raise ConversionError("Excel package without xl/workbook.xml")
        workbook = package.xml(workbook_part)
        properties = workbook.find(f"{S}workbookPr")
        date1904 = properties is not None and properties.get("date1904") in ("1", "true")
        relationships = package.relationships(workbook_part)
        shared: list[str] = []
        styles_part = None
        for kind, target in relationships.values():
            if kind.endswith("/sharedStrings") and package.has(target):
                for item in package.xml(target).findall(f"{S}si"):
                    shared.append("".join(
                        node.text or "" for node in item.iter(f"{S}t")
                        if node not in item.findall(f"{S}rPh/{S}t")
                    ))
            elif kind.endswith("/styles") and package.has(target):
                styles_part = target
        date_styles: set[int] = set()
        if styles_part:
            styles = package.xml(styles_part)
            custom = {
                int(fmt.get("numFmtId", "0")): fmt.get("formatCode", "")
                for fmt in styles.iter(f"{S}numFmt")
            }
            formats = styles.find(f"{S}cellXfs")
            for index, xf in enumerate(formats.findall(f"{S}xf") if formats is not None else []):
                fmt_id = int(xf.get("numFmtId", "0"))
                if fmt_id in BUILTIN_DATE_FORMATS or (fmt_id in custom and is_date_format(custom[fmt_id])):
                    date_styles.add(index)
        sheets = workbook.find(f"{S}sheets")
        sheet_list = sheets.findall(f"{S}sheet") if sheets is not None else []
        blocks = [title(path)]
        for sheet in sheet_list:
            name = sheet.get("name", "")
            _, part = relationships.get(sheet.get(f"{R}id", ""), ("", ""))
            blocks.append(f"## Onglet « {name} »")
            if sheet.get("state") in ("hidden", "veryHidden"):
                blocks.append("_Onglet masqué._")
            if not package.has(part):
                blocks.append("_Onglet sans données lisibles._")
                continue
            grid: dict[int, dict[int, str]] = {}
            truncated = False
            for row in package.xml(part).iter(f"{S}row"):
                for position, item in enumerate(row.findall(f"{S}c")):
                    reference = item.get("r", "")
                    row_number = int(re.sub(r"[A-Z]", "", reference.upper()) or row.get("r", "0") or 0)
                    column = column_index(reference) if reference else position
                    if len(grid) >= MAX_SHEET_ROWS and row_number not in grid:
                        truncated = True
                        break
                    grid.setdefault(row_number, {})[column] = cell_value(
                        item, shared, date_styles, date1904
                    )
            filled = {
                number: cells for number, cells in grid.items()
                if any(value.strip() for value in cells.values())
            }
            if not filled:
                blocks.append("_Onglet vide._")
                continue
            width = max(max(cells) for cells in filled.values()) + 1
            rows = [[filled[number].get(column, "") for column in range(width)] for number in sorted(filled)]
            blocks.append(table(rows))
            if truncated:
                blocks.append(f"_Onglet tronqué à {MAX_SHEET_ROWS} lignes : voir l'original._")
        return Conversion("\n\n".join(blocks) + "\n", STDLIB_CONVERTER, len(sheet_list))
    finally:
        package.close()


def cell_value(item: ElementTree.Element, shared: list[str], date_styles: set[int], date1904: bool) -> str:
    kind = item.get("t", "n")
    value = item.find(f"{S}v")
    raw = value.text if value is not None and value.text is not None else ""
    if kind == "s":
        return shared[int(raw)] if raw.isdigit() and int(raw) < len(shared) else ""
    if kind == "inlineStr":
        return "".join(node.text or "" for node in item.iter(f"{S}t"))
    if kind == "b":
        return "VRAI" if raw == "1" else "FAUX"
    if kind in ("str", "e"):
        return raw
    if not raw:
        return ""
    style = int(item.get("s", "0"))
    if style in date_styles:
        try:
            return serial_date(raw, date1904)
        except (ValueError, OverflowError):
            return raw
    return plain_number(raw)


# --------------------------------------------------------------------------
# CSV


def convert_csv(path: Path) -> Conversion:
    data = path.read_bytes()
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252", errors="replace")
    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    rows = list(csv.reader(io.StringIO(text), dialect))
    return Conversion(f"{title(path)}\n\n{table(rows)}\n", STDLIB_CONVERTER, None)


# --------------------------------------------------------------------------
# PDF

MARKUP_SUBTYPES = {"/Highlight", "/Underline", "/StrikeOut", "/Squiggly"}
SKIPPED_ANNOTATIONS = {"/Link", "/Widget", "/Popup", "/PrinterMark", "/TrapNet"}
ANNOTATION_LABELS = {
    "/Text": "Note", "/FreeText": "Texte libre", "/Highlight": "Surlignage",
    "/Underline": "Soulignement", "/StrikeOut": "Barré", "/Squiggly": "Ondulé",
    "/Ink": "Dessin", "/Square": "Rectangle", "/Circle": "Ellipse", "/Line": "Ligne",
    "/Polygon": "Polygone", "/PolyLine": "Polyligne", "/Stamp": "Tampon",
    "/Caret": "Insertion", "/FileAttachment": "Pièce jointe",
}


def load_pypdf():
    try:
        import logging

        import pypdf
    except ImportError as error:
        raise ConversionError(
            "pypdf is not installed: install it in the Python used by the plugin "
            "(python3 -m pip install pypdf), then run sync-sources again"
        ) from error
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    return pypdf


def format_pdf_date(value: str) -> str:
    match = re.match(r"D?:?(\d{4})(\d{2})?(\d{2})?(\d{2})?(\d{2})?", value or "")
    if not match:
        return ""
    year, month, day, hour, minute = match.groups()
    date = "-".join(part for part in (year, month, day) if part)
    if hour and minute:
        date += f" {hour}:{minute}"
    return date


def format_iso_date(value: str) -> str:
    match = re.match(r"(\d{4}-\d{2}-\d{2})(?:T(\d{2}:\d{2}))?", value or "")
    if not match:
        return ""
    return match.group(1) + (f" {match.group(2)}" if match.group(2) else "")


def text_value(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return str(value)


def quad_rectangles(annotation) -> list[tuple[float, float, float, float]]:
    points = annotation.get("/QuadPoints")
    rectangles = []
    if points:
        values = [float(point) for point in points]
        for start in range(0, len(values) - 7, 8):
            xs = values[start:start + 8:2]
            ys = values[start + 1:start + 8:2]
            rectangles.append((min(xs), min(ys), max(xs), max(ys)))
    elif annotation.get("/Rect"):
        x1, y1, x2, y2 = (float(point) for point in annotation["/Rect"])
        rectangles.append((min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)))
    return rectangles


def positioned_fragments(page) -> list[tuple[float, float, float, str]]:
    fragments: list[tuple[float, float, float, str]] = []

    def visitor(text, cm, tm, font_dict, font_size):
        if not text or not text.strip():
            return
        x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]
        y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]
        size = abs(float(font_size or 10) * (tm[3] or 1) * (cm[3] or 1))
        fragments.append((x, y, size, text))

    page.extract_text(visitor_text=visitor)
    return fragments


def highlighted_text(fragments, rectangles) -> str:
    """Approximate the text under a markup annotation from text positions."""
    picked = []
    for x, y, size, text in fragments:
        tolerance = max(size, 2.0) * 0.6
        for left, bottom, right, top in rectangles:
            if left - tolerance <= x <= right and bottom - tolerance <= y <= top + tolerance:
                picked.append(text.strip())
                break
    return " ".join(part for part in picked if part)


def convert_pdf(path: Path) -> Conversion:
    pypdf = load_pypdf()
    reader = pypdf.PdfReader(str(path))
    if reader.is_encrypted:
        try:
            unlocked = reader.decrypt("")
        except Exception as error:  # noqa: BLE001
            raise ConversionError(f"encrypted PDF: {error}") from error
        if not unlocked:
            raise ConversionError("encrypted PDF: a password is required")
    converter = f"pypdf {getattr(pypdf, '__version__', '?')}"
    blocks = [title(path)]
    annotations: list[list[str]] = []
    pages_with_text = 0
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        blocks.append(f"<!-- page {number} -->")
        if text:
            pages_with_text += 1
            blocks.append(text)
        else:
            blocks.append("[page sans couche texte : voir l'original]")
        try:
            image_count = len(page.images)
        except Exception:  # noqa: BLE001 - images are a hint only
            image_count = 0
        if image_count:
            blocks.append(f"[image p. {number}]")
        annotations.extend(page_annotations(page, number))
    pages = len(reader.pages)
    if pages and not pages_with_text:
        return Conversion("", converter, pages, ocr_needed=True)
    if annotations:
        rows = [["Page", "Auteur", "Date", "Type", "Texte surligné", "Commentaire"]] + annotations
        blocks += ["## Annotations", table(rows)]
    return Conversion("\n\n".join(blocks) + "\n", converter, pages)


def page_annotations(page, number: int) -> list[list[str]]:
    references = page.get("/Annots")
    if not references:
        return []
    rows = []
    fragments = None
    for reference in references:
        try:
            annotation = reference.get_object()
        except Exception:  # noqa: BLE001
            continue
        subtype = text_value(annotation.get("/Subtype"))
        if subtype in SKIPPED_ANNOTATIONS:
            continue
        marked = ""
        if subtype in MARKUP_SUBTYPES:
            if fragments is None:
                fragments = positioned_fragments(page)
            marked = highlighted_text(fragments, quad_rectangles(annotation))
        comment = text_value(annotation.get("/Contents")).strip()
        if not comment and not marked:
            continue
        rows.append([
            str(number),
            text_value(annotation.get("/T")),
            format_pdf_date(text_value(annotation.get("/M") or annotation.get("/CreationDate"))),
            ANNOTATION_LABELS.get(subtype, subtype.lstrip("/")),
            marked,
            comment,
        ])
    return rows
