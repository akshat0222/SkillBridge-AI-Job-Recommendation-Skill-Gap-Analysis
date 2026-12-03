import ast
import copy
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu, Inches, Pt, RGBColor

import report_content as rc

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEMPLATE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads" / "Application-Based-Project-Report (3).docx"
OUTPUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "SkillBridge_Project_Report.docx"
PLACEHOLDER = "<<Type your content here"
FONT = "Times New Roman"
MONO = "Consolas"
MAX_WIDTH = Inches(5.7)
MAX_HEIGHT = Inches(7.6)


class Registry:
    def __init__(self):
        self.figures, self.tables, self.algorithms = [], [], []
        self.counters = {}
        self.bookmark_id = 1000

    def next(self, kind, chapter):
        key = (kind, chapter)
        self.counters[key] = self.counters.get(key, 0) + 1
        return f"{chapter}.{self.counters[key]}"

    def bookmark(self, paragraph, name):
        start = OxmlElement("w:bookmarkStart")
        start.set(qn("w:id"), str(self.bookmark_id))
        start.set(qn("w:name"), name)
        end = OxmlElement("w:bookmarkEnd")
        end.set(qn("w:id"), str(self.bookmark_id))
        self.bookmark_id += 1
        p = paragraph._p
        ppr = p.find(qn("w:pPr"))
        if ppr is not None:
            ppr.addnext(start)
        else:
            p.insert(0, start)
        p.append(end)


def style_run(run, size=12, bold=None, italic=None, font=FONT, color=None):
    run.font.name = font
    run.font.size = Pt(size)
    rpr = run._r.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        fonts.set(qn(attr), font)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return run


def add_rich(paragraph, text, size=12, font=FONT):
    for i, part in enumerate(re.split(r"\*\*", text)):
        if part:
            style_run(paragraph.add_run(part), size=size, bold=bool(i % 2), font=font)


def fmt(paragraph, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=6, line=1.5, keep=False, indent=None, hanging=None):
    pf = paragraph.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep
    if indent is not None:
        pf.left_indent = indent
    if hanging is not None:
        pf.first_line_indent = -hanging
    return paragraph


def shade(cell, color):
    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcpr.append(shd)


def set_widths(table, widths):
    total = sum(widths)
    twips = [int(MAX_WIDTH * w / total / 635) for w in widths]
    tblpr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblpr.append(layout)
    for col, w in zip(table._tbl.tblGrid.findall(qn("w:gridCol")), twips):
        col.set(qn("w:w"), str(w))
    for row in table.rows:
        no_split = OxmlElement("w:cantSplit")
        row._tr.get_or_add_trPr().append(no_split)
        for cell, w in zip(row.cells, twips):
            cell.width = Emu(w * 635)


def set_cell_text(cell, text, size=10.5, bold=False, font=FONT, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        fmt(p, align=align, after=0, line=1.0)
        if bold:
            style_run(p.add_run(line), size=size, bold=True, font=font)
        else:
            add_rich(p, line, size=size, font=font)


def code_source(path, qualname):
    source = (ROOT / path).read_text(encoding="utf8")
    tree = ast.parse(source)
    parts = qualname.split(".")
    nodes = tree.body
    node = None
    for part in parts:
        node = next(n for n in nodes if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == part)
        nodes = node.body
    start = min([d.lineno for d in getattr(node, "decorator_list", [])] + [node.lineno])
    lines = source.splitlines()[start - 1:node.end_lineno]
    indent = len(lines[0]) - len(lines[0].lstrip())
    return "\n".join(line[indent:] for line in lines)


class Writer:
    def __init__(self, doc, registry, anchor, chapter):
        self.doc = doc
        self.reg = registry
        self.anchor = anchor
        self.chapter = chapter

    def para(self):
        return self.anchor.insert_paragraph_before()

    def place_table(self, rows, cols):
        table = self.doc.add_table(rows=rows, cols=cols)
        table.style = self.doc.styles["Table Grid"]
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        self.anchor._p.addprevious(table._tbl)
        return table

    def spacer(self, after=4):
        fmt(self.para(), after=after, line=1.0)

    def write(self, block):
        getattr(self, block[0])(*block[1:])

    def P(self, text):
        add_rich(fmt(self.para()), text)

    def S(self, text):
        p = fmt(self.para(), align=WD_ALIGN_PARAGRAPH.LEFT, before=8, after=4, keep=True)
        style_run(p.add_run(text), size=12, bold=True)

    def B(self, items):
        for item in items:
            p = fmt(self.para(), after=3, indent=Inches(0.35), hanging=Inches(0.25))
            style_run(p.add_run("•\t"), size=12)
            add_rich(p, item)
            p.paragraph_format.tab_stops.add_tab_stop(Inches(0.35))

    def caption(self, kind, text, above):
        number = self.reg.next(kind, self.chapter)
        label = {"figures": "Figure", "tables": "Table", "algorithms": "Algorithm"}[kind]
        p = fmt(self.para(), align=WD_ALIGN_PARAGRAPH.CENTER, before=4 if above else 2, after=4 if above else 10, line=1.0, keep=above)
        style_run(p.add_run(f"{label} {number}: "), size=11, bold=True)
        style_run(p.add_run(text), size=11)
        name = f"{kind[:3]}_{number.replace('.', '_')}"
        self.reg.bookmark(p, name)
        getattr(self.reg, kind).append((f"{label} {number}: {text}", name))

    def F(self, path, caption, width=None):
        from PIL import Image
        file = HERE / path
        with Image.open(file) as image:
            w, h = image.size
        width = Inches(width) if width else MAX_WIDTH
        height = Emu(int(width * h / w))
        if height > MAX_HEIGHT:
            width = Emu(int(MAX_HEIGHT * w / h))
        p = fmt(self.para(), align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=2, line=1.0, keep=True)
        p.add_run().add_picture(str(file), width=width)
        self.caption("figures", caption, above=False)

    def T(self, caption, header, rows, widths=None):
        self.caption("tables", caption, above=True)
        table = self.place_table(len(rows) + 1, len(header))
        for c, text in enumerate(header):
            cell = table.rows[0].cells[c]
            set_cell_text(cell, text, bold=True)
            shade(cell, "DCE6F0")
        for r, row in enumerate(rows, start=1):
            for c, text in enumerate(row):
                set_cell_text(table.rows[r].cells[c], str(text))
        set_widths(table, widths or [1] * len(header))
        repeat = OxmlElement("w:tblHeader")
        repeat.set(qn("w:val"), "true")
        table.rows[0]._tr.get_or_add_trPr().append(repeat)
        self.spacer(8)

    def N(self, items):
        for i, item in enumerate(items, start=1):
            p = fmt(self.para(), align=WD_ALIGN_PARAGRAPH.LEFT, after=4, line=1.15, indent=Inches(0.45), hanging=Inches(0.45))
            p.paragraph_format.tab_stops.add_tab_stop(Inches(0.45))
            style_run(p.add_run(f"[{i}]\t"), size=12)
            add_rich(p, item)

    def A(self, name, lines):
        self.caption("algorithms", name, above=True)
        table = self.place_table(1, 1)
        set_widths(table, [1])
        cell = table.rows[0].cells[0]
        shade(cell, "F7F9FC")
        set_cell_text(cell, lines.strip("\n").split("\n"), size=8.5, font=MONO)
        self.spacer(8)

    def C(self, title, source):
        code = code_source(*source) if isinstance(source, tuple) else source
        p = fmt(self.para(), align=WD_ALIGN_PARAGRAPH.LEFT, before=6, after=3, line=1.0, keep=True)
        style_run(p.add_run(title), size=11, bold=True, italic=True)
        table = self.place_table(1, 1)
        set_widths(table, [1])
        cell = table.rows[0].cells[0]
        shade(cell, "F4F4F4")
        set_cell_text(cell, [l.replace("\t", "    ") for l in code.split("\n")], size=8, font=MONO)
        self.spacer(8)


def replace_text(paragraph, old, new):
    runs = paragraph.runs
    full = "".join(r.text for r in runs)
    while old in full:
        start = full.index(old)
        end = start + len(old)
        pos, spans = 0, []
        for run in runs:
            length = len(run.text)
            lo, hi = max(start, pos), min(end, pos + length)
            if lo < hi:
                spans.append((run, lo - pos, hi - pos, hi - lo))
            pos += length
        owner = max(spans, key=lambda s: s[3])[0]
        for run, lo, hi, _ in spans:
            run.text = run.text[:lo] + (new if run is owner else "") + run.text[hi:]
            run.font.highlight_color = None
        full = "".join(r.text for r in runs)


def set_paragraph(paragraph, text):
    for part in text.split("\n\n"):
        add_rich(fmt(paragraph.insert_paragraph_before()), part)
    breaks = False
    for run in paragraph.runs:
        if run._r.findall(qn("w:br")):
            breaks = True
            for t in run._r.findall(qn("w:t")):
                run._r.remove(t)
        else:
            run._r.getparent().remove(run._r)
    if not breaks:
        paragraph._p.getparent().remove(paragraph._p)


def heading_key(text):
    text = text.strip()
    m = re.match(r"^(\d+(?:\.\d+)*)\s", text)
    return m.group(1) if m else text


def page_field(paragraph, instruction):
    def fld(kind):
        el = OxmlElement("w:fldChar")
        el.set(qn("w:fldCharType"), kind)
        return el
    for kind in ("begin", None, "separate", "text", "end"):
        run = style_run(paragraph.add_run(), size=12)
        if kind is None:
            instr = OxmlElement("w:instrText")
            instr.set(qn("xml:space"), "preserve")
            instr.text = f" {instruction} "
            run._r.append(instr)
        elif kind == "text":
            run.text = "1"
        else:
            run._r.append(fld(kind))


def split_sections(doc):
    body = doc.element.body
    paragraphs = doc.paragraphs
    chapter1 = next(i for i, p in enumerate(paragraphs) if p.text.strip() == "CHAPTER 1")
    breaker = next(paragraphs[i] for i in range(chapter1 - 1, 0, -1) if paragraphs[i]._p.findall(".//" + qn("w:br")))
    for br in breaker._p.findall(".//" + qn("w:br")):
        br.getparent().remove(br)
    final = body.find(qn("w:sectPr"))
    for ref in final.findall(qn("w:footerReference")) + final.findall(qn("w:headerReference")):
        final.remove(ref)
    first = copy.deepcopy(final)
    breaker._p.get_or_add_pPr().append(first)
    for sect, fmt_val, start in ((first, "lowerRoman", None), (final, "decimal", "1")):
        pg = OxmlElement("w:pgNumType")
        pg.set(qn("w:fmt"), fmt_val)
        if start:
            pg.set(qn("w:start"), start)
        sect.find(qn("w:pgMar")).addnext(pg)
    front, main = doc.sections[0], doc.sections[1]
    front.different_first_page_header_footer = True
    for section, instruction in ((front, "PAGE \\* roman"), (main, "PAGE")):
        section.footer.is_linked_to_previous = False
        p = section.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        page_field(p, instruction)
    main.different_first_page_header_footer = False


def breaks_to_page_starts(doc):
    for p in list(doc.paragraphs):
        x = p._p
        brs = [b for b in x.findall(".//" + qn("w:br")) if b.get(qn("w:type")) == "page"]
        if p.text.strip() or not brs or x.findall(".//" + qn("w:drawing")) or x.findall(".//" + qn("w:sectPr")):
            continue
        following = x.getnext()
        if following is None or following.tag != qn("w:p"):
            continue
        from docx.text.paragraph import Paragraph
        Paragraph(following, p._parent).paragraph_format.page_break_before = True
        x.getparent().remove(x)


def fill_list(table, entries, registry):
    template_row = table.rows[-1]._tr
    while len(table.rows) - 1 < len(entries):
        table._tbl.append(copy.deepcopy(template_row))
    for i, (text, bookmark) in enumerate(entries, start=1):
        row = table.rows[i]
        set_cell_text(row.cells[0], f"{i}.", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
        set_cell_text(row.cells[1], text, size=11)
        set_cell_text(row.cells[2], "", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
        registry.bookmark(row.cells[2].paragraphs[0], f"pg_{bookmark}")
    for row in table.rows[len(entries) + 1:]:
        row._tr.getparent().remove(row._tr)


def fill_toc(doc, table, registry, targets):
    for row in table.rows[1:]:
        name_cell, page_cell = row.cells[1], row.cells[2]
        lines = [p.text for p in name_cell.paragraphs]
        if len(lines) == 1:
            target = targets.get(lines[0].strip())
            if target:
                p = page_cell.paragraphs[0]
                fmt(p, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.0)
                registry.bookmark(p, f"pg_{target}")
            continue
        model = name_cell.paragraphs[0]._p.find(qn("w:pPr"))
        page_cell.text = ""
        for i, line in enumerate(lines):
            p = page_cell.paragraphs[0] if i == 0 else page_cell.add_paragraph()
            if model is not None:
                old = p._p.find(qn("w:pPr"))
                if old is not None:
                    p._p.remove(old)
                p._p.insert(0, copy.deepcopy(model))
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.left_indent = 0
            p.paragraph_format.first_line_indent = 0
            key = heading_key(re.sub(r"\s+", " ", line))
            target = targets.get(key) or targets.get(rc.CH1_KEYS.get(key, ""))
            if target:
                registry.bookmark(p, f"pg_{target}")


def main():
    doc = Document(TEMPLATE)
    registry = Registry()
    paragraphs = list(doc.paragraphs)
    for p in paragraphs:
        for old, new in rc.PLACEHOLDERS.items():
            if old in p.text:
                replace_text(p, old, new)
                for run in p.runs:
                    if not any(c.isalnum() or c in "<>" for c in run.text):
                        run.font.highlight_color = None
    for p in paragraphs:
        text = p.text
        if text.startswith("<<Fill in the details of the organizations"):
            set_paragraph(p, rc.COMPANY_CERTIFICATE)
        elif text.startswith("<<In this section you can acknowledge"):
            set_paragraph(p, rc.ACKNOWLEDGEMENT)
        elif text.startswith("<<Should not exceed one page"):
            set_paragraph(p, rc.ABSTRACT)

    targets = {}
    chapter = None
    last_heading = None
    for p in list(doc.paragraphs):
        text = p.text.strip()
        m = re.match(r"^CHAPTER (\d+)$", text)
        if m:
            chapter = m.group(1)
            name = f"ch_{chapter}"
            registry.bookmark(p, name)
            targets[rc.CHAPTER_NAMES[chapter]] = name
            continue
        if text in ("REFERENCES", "APPENDICES"):
            chapter = "A" if text == "APPENDICES" else "R"
            name = f"sec_{text.lower()}"
            registry.bookmark(p, name)
            targets[text] = name
            last_heading = text
            continue
        if text in ("List of Figures", "List of Tables", "List of Algorithms"):
            name = "lst_" + text.split()[-1].lower()
            registry.bookmark(p, name)
            targets[text] = name
            continue
        if text.startswith(PLACEHOLDER):
            key = heading_key(last_heading)
            writer = Writer(doc, registry, p, chapter)
            for block in rc.SECTIONS.get(key, [("P", f"[content for {key}]")]):
                writer.write(block)
            p._p.getparent().remove(p._p)
            continue
        if text and chapter:
            key = heading_key(text)
            if key in rc.SECTIONS:
                name = "h_" + re.sub(r"\W", "_", key)
                registry.bookmark(p, name)
                targets[key] = name
                p.paragraph_format.keep_with_next = True
            last_heading = text

    tables = doc.tables
    toc = next(t for t in tables if t.rows[0].cells[1].text.strip() == "Chapter Name")
    lists = {t.rows[0].cells[1].text.strip(): t for t in tables if len(t.columns) == 3}
    fill_list(lists["Figure Name"], registry.figures, registry)
    fill_list(lists["Table Name"], registry.tables, registry)
    fill_list(lists["Algorithm Name"], registry.algorithms, registry)
    fill_toc(doc, toc, registry, targets)
    split_sections(doc)
    breaks_to_page_starts(doc)
    doc.core_properties.title = rc.TITLE
    doc.core_properties.subject = "Project report"
    doc.save(OUTPUT)
    print(f"saved {OUTPUT} figures={len(registry.figures)} tables={len(registry.tables)} algorithms={len(registry.algorithms)}")


if __name__ == "__main__":
    main()
