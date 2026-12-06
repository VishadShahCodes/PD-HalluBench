import re, sys
from docx import Document
from docx.shared import Pt, Mm, Inches, Twips
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = sys.argv[1]
doc = Document()
FONT = 'Times New Roman'


def set_font(obj, size=None, bold=None, italic=None):
    f = obj.font
    f.name = FONT
    rpr = obj.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), FONT)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    if size: f.size = Pt(size)
    if bold is not None: f.bold = bold
    if italic is not None: f.italic = italic


normal = doc.styles['Normal']
set_font(normal, 10)
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.space_before = Pt(0)
normal.paragraph_format.line_spacing = 1.0
set_font(doc.styles['List Bullet'], 10)
# make docDefaults Times too (no theme fonts)
rpr_def = doc.styles.element.find(qn('w:docDefaults')).find(qn('w:rPrDefault')).find(qn('w:rPr'))
rf = rpr_def.find(qn('w:rFonts'))
if rf is not None:
    for k in list(rf.attrib): del rf.attrib[k]
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): rf.set(qn(a), FONT)

# ---------- page setup: IEEE A4 ----------
sec = doc.sections[0]
sec.page_width, sec.page_height = Mm(210), Mm(297)
sec.top_margin, sec.bottom_margin = Mm(19), Mm(43)
sec.left_margin = sec.right_margin = Mm(14.32)
sec.header_distance = Mm(12.7); sec.footer_distance = Mm(12.7)


def set_cols(section, num, space_twips=239):
    sp = section._sectPr
    cols = sp.find(qn('w:cols'))
    if cols is None:
        cols = OxmlElement('w:cols'); sp.append(cols)
    cols.set(qn('w:num'), str(num)); cols.set(qn('w:space'), str(space_twips))


# ---------- inline markup: *italic*, **bold**, {{highlight}} ----------
TOK = re.compile(r'(\*\*.+?\*\*|\*.+?\*|\{\{.+?\}\})')


def add_runs(p, text, size=None, bold=False, italic=False, smallcaps=False):
    for part in TOK.split(text):
        if not part: continue
        b, i, hl = bold, italic, False
        if part.startswith('**'): part, b = part[2:-2], True
        elif part.startswith('{{'): part, hl = part[2:-2], True
        elif part.startswith('*'): part, i = part[1:-1], (not italic)
        r = p.add_run(part)
        set_font(r, size, b, i)
        if smallcaps: r.font.small_caps = True
        if hl: r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


def para(text, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, before=0, after=0, **kw):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    if indent: pf.first_line_indent = Pt(14.4)
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    pf.line_spacing = 1.0
    pf.widow_control = True
    return add_runs(p, text, size, **kw)


def body(text): return para(text)


counters = {'h1': 0, 'h2': 0}
ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']


def h1(text, numbered=True):
    if numbered:
        counters['h1'] += 1; counters['h2'] = 0
        label = f"{ROMAN[counters['h1']-1]}. {text}"
    else:
        label = text
    p = para(label, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=8, after=4, smallcaps=True)
    p.paragraph_format.keep_with_next = True
    return p


def h2(text):
    counters['h2'] += 1
    p = para(f"{chr(64+counters['h2'])}. {text}", align=WD_ALIGN_PARAGRAPH.LEFT, indent=False, before=4, after=2, italic=True)
    p.paragraph_format.keep_with_next = True
    return p


def bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.left_indent = Pt(18); pf.first_line_indent = Pt(-10)
    pf.space_after = Pt(0); pf.space_before = Pt(0); pf.line_spacing = 1.0
    return add_runs(p, text, 10)


def figure(path, caption, width=Inches(3.45)):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=width)
    para(caption, size=8, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=False, before=3, after=8)


def cell_border(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        e = OxmlElement(f'w:{edge}')
        e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), '4'); e.set(qn('w:color'), '000000'); e.set(qn('w:space'), '0')
        b.append(e)
    tcPr.append(b)


def table(num, title, header, rows, widths, bold_last=False):
    cap = para(f"TABLE {num}", size=8, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=8)
    cap.paragraph_format.keep_with_next = True
    cap2 = para(title, size=8, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=3, smallcaps=True)
    cap2.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=len(rows)+1, cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    tw = OxmlElement('w:tblW'); tw.set(qn('w:w'), str(sum(widths))); tw.set(qn('w:type'), 'dxa'); tblPr.append(tw)
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
    mar = OxmlElement('w:tblCellMar')
    for side, v in (('top', 14), ('left', 57), ('bottom', 14), ('right', 57)):
        e = OxmlElement(f'w:{side}'); e.set(qn('w:w'), str(v)); e.set(qn('w:type'), 'dxa'); mar.append(e)
    tblPr.append(mar)
    for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), widths): gc.set(qn('w:w'), str(w))
    for ri, rowvals in enumerate([header]+rows):
        row = t.rows[ri]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))
        if ri == 0: trPr.append(OxmlElement('w:tblHeader'))
        for ci, val in enumerate(rowvals):
            c = row.cells[ci]; c.width = Twips(widths[ci])
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell_border(c)
            p = c.paragraphs[0]
            left = (ci == 0) or (len(str(val)) > 25 and ri > 0)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT if left else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = ri < len(rows)
            add_runs(p, str(val), 8, bold=(ri == 0) or (bold_last and ri == len(rows)))
    para('', size=4, indent=False, after=4)




def placeholder_fig(caption, note):
    p = para("[" + note + "]", size=8, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=6)
    for r in p.runs: r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.left_indent = Pt(6); p.paragraph_format.right_indent = Pt(6)
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(10)
    pPr = p._p.get_or_add_pPr(); bdr = OxmlElement("w:pBdr")
    for edge in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:space"), "4"); e.set(qn("w:color"), "808080"); bdr.append(e)
    pPr.append(bdr)
    para(caption, size=8, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=False, before=3, after=8)

def refs(items):
    for i, r in enumerate(items, 1):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.left_indent = Pt(18); pf.first_line_indent = Pt(-18)
        pf.tab_stops.add_tab_stop(Pt(18))
        pf.space_after = Pt(0); pf.line_spacing = 1.0
        add_runs(p, f"[{i}]\t" + r, 8)


C = WD_ALIGN_PARAGRAPH.CENTER
exec(open(sys.argv[3], encoding='utf-8').read())  # title block

# ================== TWO COLUMNS ==================
set_cols(doc.add_section(WD_SECTION.CONTINUOUS), 2)

exec(open(sys.argv[2], encoding='utf-8').read())
# continuous break at the end balances the two columns on the last page
set_cols(doc.add_section(WD_SECTION.CONTINUOUS), 2)

doc.core_properties.title = TITLE
doc.core_properties.author = "Vishad Shah"
doc.core_properties.last_modified_by = "Vishad Shah"
doc.core_properties.comments = ""
doc.core_properties.keywords = ""
doc.save(OUT)
print("saved", OUT)
