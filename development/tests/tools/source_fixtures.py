"""Build small source files for the source synchronization tests.

Office files are written as minimal OOXML packages with the standard library;
PDF files need pypdf, and the tests that use them are skipped without it.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZipFile

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
S_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
PKG_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def write_zip(path: Path, parts: dict[str, str]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, "w") as archive:
        for name, content in parts.items():
            archive.writestr(name, content)
    return path


def rels(*items: tuple[str, str, str]) -> str:
    body = "".join(
        f'<Relationship Id="{rid}" Type="{REL}/{kind}" Target="{target}"/>' for rid, kind, target in items
    )
    return f'<?xml version="1.0"?><Relationships xmlns="{PKG_NS}">{body}</Relationships>'


def docx(path: Path) -> Path:
    document = f"""<?xml version="1.0"?>
<w:document xmlns:w="{W_NS}"><w:body>
<w:p><w:pPr><w:pStyle w:val="Titre1"/></w:pPr><w:r><w:t>Objet du marché</w:t></w:r></w:p>
<w:p><w:r><w:t xml:space="preserve">Le portail </w:t></w:r><w:commentRangeStart w:id="7"/><w:r><w:t>remplace le tableur</w:t></w:r><w:commentRangeEnd w:id="7"/><w:r><w:commentReference w:id="7"/></w:r><w:r><w:t>.</w:t></w:r></w:p>
<w:p><w:r><w:t xml:space="preserve">Délai : </w:t></w:r><w:del w:author="Bob" w:date="2026-11-28T10:00:00Z"><w:r><w:delText>5 jours</w:delText></w:r></w:del><w:ins w:author="Bob" w:date="2026-11-28T10:00:00Z"><w:r><w:t>3 jours</w:t></w:r></w:ins></w:p>
<w:p><w:r><w:drawing/></w:r></w:p>
<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Profil</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Droit</w:t></w:r></w:p></w:tc></w:tr>
<w:tr><w:tc><w:p><w:r><w:t>Lecteur</w:t></w:r></w:p></w:tc><w:tc><w:p><w:r><w:t>Réserver</w:t></w:r></w:p></w:tc></w:tr></w:tbl>
</w:body></w:document>"""
    styles = f"""<?xml version="1.0"?><w:styles xmlns:w="{W_NS}">
<w:style w:type="paragraph" w:styleId="Titre1"><w:name w:val="heading 1"/></w:style></w:styles>"""
    comments = f"""<?xml version="1.0"?><w:comments xmlns:w="{W_NS}">
<w:comment w:id="7" w:author="Alice" w:date="2026-11-29T09:30:00Z"><w:p><w:r><w:t>Et les archives ?</w:t></w:r></w:p></w:comment>
</w:comments>"""
    return write_zip(path, {
        "word/document.xml": document, "word/styles.xml": styles, "word/comments.xml": comments,
    })


def pptx(path: Path) -> Path:
    presentation = f"""<?xml version="1.0"?><p:presentation xmlns:p="{P_NS}" xmlns:r="{R_NS}">
<p:sldIdLst><p:sldId id="256" r:id="rId1"/><p:sldId id="257" r:id="rId2"/></p:sldIdLst></p:presentation>"""

    def slide(title: str, body: str) -> str:
        return f"""<?xml version="1.0"?><p:sld xmlns:p="{P_NS}" xmlns:a="{A_NS}"><p:cSld><p:spTree>
<p:sp><p:nvSpPr><p:nvPr><p:ph type="title"/></p:nvPr></p:nvSpPr><p:txBody><a:p><a:r><a:t>{title}</a:t></a:r></a:p></p:txBody></p:sp>
<p:sp><p:nvSpPr><p:nvPr><p:ph idx="1"/></p:nvPr></p:nvSpPr><p:txBody><a:p><a:r><a:t>{body}</a:t></a:r></a:p></p:txBody></p:sp>
<p:pic/></p:spTree></p:cSld></p:sld>"""

    notes = f"""<?xml version="1.0"?><p:notes xmlns:p="{P_NS}" xmlns:a="{A_NS}"><p:cSld><p:spTree>
<p:sp><p:nvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:txBody><a:p><a:r><a:t>Insister sur le délai</a:t></a:r></a:p></p:txBody></p:sp>
</p:spTree></p:cSld></p:notes>"""
    return write_zip(path, {
        "ppt/presentation.xml": presentation,
        "ppt/_rels/presentation.xml.rels": rels(("rId1", "slide", "slides/slide1.xml"), ("rId2", "slide", "slides/slide2.xml")),
        "ppt/slides/slide1.xml": slide("Contexte", "Réservation sur papier"),
        "ppt/slides/slide2.xml": slide("Cible", "Portail en ligne"),
        "ppt/slides/_rels/slide1.xml.rels": rels(("rId9", "notesSlide", "../notesSlides/notesSlide1.xml")),
        "ppt/notesSlides/notesSlide1.xml": notes,
    })


def xlsx(path: Path) -> Path:
    workbook = f"""<?xml version="1.0"?><workbook xmlns="{S_NS}" xmlns:r="{R_NS}"><sheets>
<sheet name="Lots" sheetId="1" r:id="rId1"/><sheet name="Planning" sheetId="2" r:id="rId2"/></sheets></workbook>"""
    shared = f"""<?xml version="1.0"?><sst xmlns="{S_NS}"><si><t>Lot</t></si><si><t>Montant</t></si>
<si><t>Portail</t></si><si><t>Jalon</t></si><si><t>Date</t></si><si><t>Recette</t></si></sst>"""
    styles = f"""<?xml version="1.0"?><styleSheet xmlns="{S_NS}"><cellXfs count="2">
<xf numFmtId="0"/><xf numFmtId="14"/></cellXfs></styleSheet>"""
    lots = f"""<?xml version="1.0"?><worksheet xmlns="{S_NS}"><sheetData>
<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1" t="s"><v>1</v></c></row>
<row r="2"><c r="A2" t="s"><v>2</v></c><c r="B2"><v>12500</v></c></row></sheetData></worksheet>"""
    planning = f"""<?xml version="1.0"?><worksheet xmlns="{S_NS}"><sheetData>
<row r="1"><c r="A1" t="s"><v>3</v></c><c r="B1" t="s"><v>4</v></c></row>
<row r="2"><c r="A2" t="s"><v>5</v></c><c r="B2" s="1"><v>46357</v></c></row></sheetData></worksheet>"""
    return write_zip(path, {
        "xl/workbook.xml": workbook,
        "xl/_rels/workbook.xml.rels": rels(
            ("rId1", "worksheet", "worksheets/sheet1.xml"), ("rId2", "worksheet", "worksheets/sheet2.xml"),
            ("rId3", "sharedStrings", "sharedStrings.xml"), ("rId4", "styles", "styles.xml"),
        ),
        "xl/sharedStrings.xml": shared, "xl/styles.xml": styles,
        "xl/worksheets/sheet1.xml": lots, "xl/worksheets/sheet2.xml": planning,
    })


def docx_with(path: Path, blocks: list, bold: bool = False) -> Path:
    """A Word file from blocks: ("h1"|"h2"|"h3", text), a paragraph string or a table (list of rows)."""
    run_properties = "<w:rPr><w:b/></w:rPr>" if bold else ""

    def paragraph(text: str, style: str = "") -> str:
        properties = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
        return f'<w:p>{properties}<w:r>{run_properties}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'

    body = []
    for block in blocks:
        if isinstance(block, tuple):
            level, text = block
            body.append(paragraph(text, f"Titre{level[1]}"))
        elif isinstance(block, str):
            body.append(paragraph(block))
        else:
            rows = "".join(
                "<w:tr>" + "".join(f"<w:tc>{paragraph(value)}</w:tc>" for value in row) + "</w:tr>"
                for row in block
            )
            body.append(f"<w:tbl>{rows}</w:tbl>")
    document = f'<?xml version="1.0"?><w:document xmlns:w="{W_NS}"><w:body>{"".join(body)}</w:body></w:document>'
    styles = f'<?xml version="1.0"?><w:styles xmlns:w="{W_NS}">' + "".join(
        f'<w:style w:type="paragraph" w:styleId="Titre{n}"><w:name w:val="heading {n}"/></w:style>'
        for n in (1, 2, 3)
    ) + "</w:styles>"
    return write_zip(path, {"word/document.xml": document, "word/styles.xml": styles})


def column_letters(index: int) -> str:
    letters = ""
    index += 1
    while index:
        index, remainder = divmod(index - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters


def xlsx_with(path: Path, sheets: dict[str, list[list[str]]]) -> Path:
    """An Excel file with one tab per entry, every non-empty value as an inline string."""
    names = list(sheets)
    listing = "".join(
        f'<sheet name="{escape(name)}" sheetId="{n}" r:id="rId{n}"/>' for n, name in enumerate(names, start=1)
    )
    workbook = f'<?xml version="1.0"?><workbook xmlns="{S_NS}" xmlns:r="{R_NS}"><sheets>{listing}</sheets></workbook>'
    parts = {
        "xl/workbook.xml": workbook,
        "xl/_rels/workbook.xml.rels": rels(
            *[(f"rId{n}", "worksheet", f"worksheets/sheet{n}.xml") for n in range(1, len(names) + 1)]
        ),
    }
    for n, name in enumerate(names, start=1):
        rows = ""
        for number, row in enumerate(sheets[name], start=1):
            cells = "".join(
                f'<c r="{column_letters(column)}{number}" t="inlineStr"><is><t xml:space="preserve">{escape(value)}</t></is></c>'
                for column, value in enumerate(row) if value != ""
            )
            rows += f'<row r="{number}">{cells}</row>'
        parts[f"xl/worksheets/sheet{n}.xml"] = (
            f'<?xml version="1.0"?><worksheet xmlns="{S_NS}"><sheetData>{rows}</sheetData></worksheet>'
        )
    return write_zip(path, parts)


def pdf(path: Path, pages: list[str], annotate: bool = False, scanned: bool = False) -> Path:
    """Write a PDF with one text line per page, or image-only pages."""
    from pypdf import PdfWriter
    from pypdf.annotations import Highlight, Text
    from pypdf.generic import (
        ArrayObject, DecodedStreamObject, DictionaryObject, FloatObject, NameObject,
        NumberObject, TextStringObject,
    )

    writer = PdfWriter()
    font = writer._add_object(DictionaryObject({
        NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    }))
    for text in pages:
        page = writer.add_blank_page(612, 792)
        content = DecodedStreamObject()
        if scanned:
            image = DecodedStreamObject()
            image.set_data(b"\x00")
            image.update({
                NameObject("/Type"): NameObject("/XObject"), NameObject("/Subtype"): NameObject("/Image"),
                NameObject("/Width"): NumberObject(1), NameObject("/Height"): NumberObject(1),
                NameObject("/ColorSpace"): NameObject("/DeviceGray"),
                NameObject("/BitsPerComponent"): NumberObject(8),
            })
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/XObject"): DictionaryObject({NameObject("/Im1"): writer._add_object(image)})
            })
            content.set_data(b"q 100 0 0 100 72 600 cm /Im1 Do Q")
        else:
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})
            })
            content.set_data(f"BT /F1 12 Tf 72 700 Td ({text}) Tj ET".encode("latin-1"))
        page[NameObject("/Contents")] = writer._add_object(content)
    if annotate:
        highlight = Highlight(
            rect=(70, 695, 300, 715),
            quad_points=ArrayObject([FloatObject(value) for value in (70, 715, 300, 715, 70, 695, 300, 695)]),
        )
        highlight[NameObject("/T")] = TextStringObject("Alice")
        highlight[NameObject("/Contents")] = TextStringObject("A confirmer avec le client")
        highlight[NameObject("/M")] = TextStringObject("D:20261128120000")
        writer.add_annotation(page_number=0, annotation=highlight)
        note = Text(rect=(400, 700, 420, 720), text="Voir annexe 2")
        note[NameObject("/T")] = TextStringObject("Bob")
        writer.add_annotation(page_number=0, annotation=note)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        writer.write(handle)
    return path
