# -*- coding: utf-8 -*-
"""Helpers for building the HAF-IDS academic document (RTL Arabic DOCX)."""

from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = "0F243E"
TEAL = "1B6B7A"
BLUE = "1F4E79"
LIGHT = "F4F8FC"
LIGHT2 = "EAF5F4"
GOLD = "8A6D1F"
GOLDBG = "FBF6E6"
GREY = "595959"

BODY_FONT = "Arial"
MATH_FONT = "Cambria Math"

PPR_SEQ = ('w:pStyle', 'w:keepNext', 'w:keepLines', 'w:pageBreakBefore', 'w:framePr',
           'w:widowControl', 'w:numPr', 'w:suppressLineNumbers', 'w:pBdr', 'w:shd',
           'w:tabs', 'w:suppressAutoHyphens', 'w:kinsoku', 'w:wordWrap', 'w:overflowPunct',
           'w:topLinePunct', 'w:autoSpaceDE', 'w:autoSpaceDN', 'w:bidi', 'w:adjustRightInd',
           'w:snapToGrid', 'w:spacing', 'w:ind', 'w:contextualSpacing', 'w:mirrorIndents',
           'w:suppressOverlap', 'w:jc', 'w:textDirection', 'w:textAlignment',
           'w:textboxTightWrap', 'w:outlineLvl', 'w:divId', 'w:cnfStyle', 'w:rPr',
           'w:sectPr', 'w:pPrChange')

RPR_SEQ = ('w:rStyle', 'w:rFonts', 'w:b', 'w:bCs', 'w:i', 'w:iCs', 'w:caps', 'w:smallCaps',
           'w:strike', 'w:dstrike', 'w:outline', 'w:shadow', 'w:emboss', 'w:imprint',
           'w:noProof', 'w:snapToGrid', 'w:vanish', 'w:webHidden', 'w:color', 'w:spacing',
           'w:w', 'w:kern', 'w:position', 'w:sz', 'w:szCs', 'w:highlight', 'w:u', 'w:effect',
           'w:bdr', 'w:shd', 'w:fitText', 'w:vertAlign', 'w:rtl', 'w:cs', 'w:em', 'w:lang',
           'w:eastAsianLayout', 'w:specVanish', 'w:oMath')


def _insert(parent, tag, seq):
    el = OxmlElement(tag)
    successors = seq[seq.index(tag) + 1:]
    parent.insert_element_before(el, *successors)
    return el


def ppr_set(p, tag):
    """Return (creating if needed) a child of w:pPr following schema order."""
    pPr = p._p.get_or_add_pPr()
    found = pPr.find(qn(tag))
    if found is not None:
        return found
    return _insert(pPr, tag, PPR_SEQ)


def rpr_set(run, tag):
    rPr = run._r.get_or_add_rPr()
    found = rPr.find(qn(tag))
    if found is not None:
        return found
    return _insert(rPr, tag, RPR_SEQ)


def make_rtl(p):
    """Paragraph direction right-to-left."""
    el = ppr_set(p, 'w:bidi')
    el.set(qn('w:val'), '1')
    return p


def make_ltr(p):
    pPr = p._p.get_or_add_pPr()
    for old in pPr.findall(qn('w:bidi')):
        pPr.remove(old)
    return p


def run_rtl(run, rtl=True):
    el = rpr_set(run, 'w:rtl')
    el.set(qn('w:val'), '1' if rtl else '0')
    return run


def style_run(run, font=BODY_FONT, size=None, bold=False, italic=False, color=None,
              rtl=True):
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    rFonts = rpr_set(run, 'w:rFonts')
    rFonts.set(qn('w:ascii'), font)
    rFonts.set(qn('w:hAnsi'), font)
    rFonts.set(qn('w:cs'), font)
    rFonts.set(qn('w:eastAsia'), font)
    if size:
        run.font.size = Pt(size)
        szcs = rpr_set(run, 'w:szCs')
        szcs.set(qn('w:val'), str(int(size * 2)))
    run.font.bold = bold
    run.font.italic = italic
    if bold:
        bcs = rpr_set(run, 'w:bCs')
        bcs.set(qn('w:val'), '1')
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    run_rtl(run, rtl)
    return run


def shade_paragraph(p, fill):
    shd = ppr_set(p, 'w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)


def border_paragraph(p, edges=('bottom',), color=NAVY, size=8, space=4):
    pBdr = ppr_set(p, 'w:pBdr')
    for edge in edges:
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(size))
        el.set(qn('w:space'), str(space))
        el.set(qn('w:color'), color)
        pBdr.append(el)


def set_spacing(p, before=None, after=None, line=None, rule='auto'):
    pf = p.paragraph_format
    if before is not None:
        pf.space_before = Pt(before)
    if after is not None:
        pf.space_after = Pt(after)
    if line is not None:
        pf.line_spacing = line


def set_indent(p, right=None, left=None, first=None, hanging=None):
    pf = p.paragraph_format
    if right is not None:
        pf.right_indent = Cm(right)
    if left is not None:
        pf.left_indent = Cm(left)
    if first is not None:
        pf.first_line_indent = Cm(first)


# --------------------------------------------------------------------------- fields
def add_field(p, instr, cached="", font=BODY_FONT, size=10.5, color=GREY, bold=False):
    """Insert a complex field (begin/instr/separate/cached/end) into paragraph p."""
    def _run():
        r = p.add_run()
        style_run(r, font=font, size=size, color=color, bold=bold)
        return r

    r = _run()
    f = OxmlElement('w:fldChar')
    f.set(qn('w:fldCharType'), 'begin')
    r._r.append(f)

    r = _run()
    it = OxmlElement('w:instrText')
    it.set(qn('xml:space'), 'preserve')
    it.text = instr
    r._r.append(it)

    r = _run()
    f = OxmlElement('w:fldChar')
    f.set(qn('w:fldCharType'), 'separate')
    r._r.append(f)

    if cached:
        r = _run()
        t = OxmlElement('w:t')
        t.set(qn('xml:space'), 'preserve')
        t.text = cached
        r._r.append(t)

    r = _run()
    f = OxmlElement('w:fldChar')
    f.set(qn('w:fldCharType'), 'end')
    r._r.append(f)


def add_page_field(p, font=BODY_FONT, size=10.5, color=GREY, bold=True):
    """PAGE field rendered by Word/LibreOffice."""
    fld = OxmlElement('w:fldSimple')
    fld.set(qn('w:instr'), ' PAGE ')
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rf = OxmlElement('w:rFonts')
    rf.set(qn('w:ascii'), font)
    rf.set(qn('w:hAnsi'), font)
    rf.set(qn('w:cs'), font)
    rPr.append(rf)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), str(int(size * 2))); rPr.append(sz)
    szcs = OxmlElement('w:szCs'); szcs.set(qn('w:val'), str(int(size * 2))); rPr.append(szcs)
    b = OxmlElement('w:b'); rPr.append(b)
    col = OxmlElement('w:color'); col.set(qn('w:val'), color); rPr.append(col)
    rtl = OxmlElement('w:rtl'); rtl.set(qn('w:val'), '1'); rPr.append(rtl)
    r.append(rPr)
    t = OxmlElement('w:t')
    t.text = '1'
    r.append(t)
    fld.append(r)
    p._p.append(fld)


def set_page_number_format(section, fmt="decimal", start=None):
    sectPr = section._sectPr
    for old in sectPr.findall(qn('w:pgNumType')):
        sectPr.remove(old)
    el = OxmlElement('w:pgNumType')
    el.set(qn('w:fmt'), fmt)
    if start is not None:
        el.set(qn('w:start'), str(start))
    # pgNumType must precede cols/titlePg etc. in sectPr order; place before w:cols if present
    cols = sectPr.find(qn('w:cols'))
    if cols is not None:
        cols.addprevious(el)
    else:
        sectPr.append(el)


def set_section_rtl(section):
    sectPr = section._sectPr
    if sectPr.find(qn('w:bidi')) is None:
        b = OxmlElement('w:bidi')
        cols = sectPr.find(qn('w:cols'))
        if cols is not None:
            cols.addprevious(b)
        else:
            sectPr.append(b)


# --------------------------------------------------------------------------- tables
def _cell_shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    tcPr.append(shd)


def _cell_margins(table, top=60, bottom=60, left=90, right=90):
    tblPr = table._tbl.tblPr
    mar = OxmlElement('w:tblCellMar')
    for name, val in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        el = OxmlElement('w:' + name)
        el.set(qn('w:w'), str(val))
        el.set(qn('w:type'), 'dxa')
        mar.append(el)
    tblPr.append(mar)


def _table_rtl(table):
    tblPr = table._tbl.tblPr
    bidi = OxmlElement('w:bidiVisual')
    tblPr.append(bidi)


def _table_borders(table, color="9DB7CE", size=4):
    tblPr = table._tbl.tblPr
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        el = OxmlElement('w:' + edge)
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), str(size))
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)
        borders.append(el)
    tblPr.append(borders)


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement('w:tblHeader')
    el.set(qn('w:val'), 'true')
    trPr.append(el)


def _cant_split(row):
    # Intentionally a no-op: w:cantSplit on rows makes LibreOffice's PDF export
    # abort with SIGABRT on large documents, so rows are allowed to split.
    return


def fill_cell(cell, text, bold=False, color=None, size=10, align=WD_ALIGN_PARAGRAPH.CENTER,
              font=BODY_FONT, fill=None):
    cell.text = ""
    p = cell.paragraphs[0]
    make_rtl(p)
    p.alignment = align
    set_spacing(p, before=1, after=1, line=1.12)
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        if i:
            p.add_run().add_break()
        r = p.add_run(line)
        style_run(r, font=font, size=size, bold=bold, color=color)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    if fill:
        _cell_shade(cell, fill)


def add_table(doc, headers, rows, widths, font_size=10, header_size=10.5,
              first_col_bold=False, zebra=True, align=WD_ALIGN_PARAGRAPH.CENTER,
              first_align=None, header_bg=NAVY):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _table_rtl(table)
    _table_borders(table)
    _cell_margins(table)

    # fixed layout + width
    tblPr = table._tbl.tblPr
    layout = OxmlElement('w:tblLayout')
    layout.set(qn('w:type'), 'fixed')
    tblPr.append(layout)

    hdr = table.rows[0]
    _repeat_header(hdr)
    for i, h in enumerate(headers):
        c = hdr.cells[i]
        c.width = Cm(widths[i])
        fill_cell(c, h, bold=True, color="FFFFFF", size=header_size, fill=header_bg)

    for ridx, row in enumerate(rows):
        tr = table.add_row()
        _cant_split(tr)
        fill = LIGHT if (zebra and ridx % 2 == 1) else None
        for i, val in enumerate(row):
            c = tr.cells[i]
            c.width = Cm(widths[i])
            is_first = (i == 0)
            fill_cell(c, val, bold=bool(first_col_bold and is_first), size=font_size,
                      align=(first_align or align) if is_first else align, fill=fill)
    return table


def add_empty_table(doc, headers, n_rows, widths, **kw):
    rows = [[""] * len(headers) for _ in range(n_rows)]
    return add_table(doc, headers, rows, widths, **kw)


# --------------------------------------------------------------------------- misc
def add_hr(doc, color=NAVY, size=6):
    p = doc.add_paragraph()
    make_rtl(p)
    set_spacing(p, before=2, after=6)
    border_paragraph(p, ('bottom',), color=color, size=size, space=1)
    return p


def add_spacer(doc, pts=6):
    p = doc.add_paragraph()
    make_rtl(p)
    set_spacing(p, before=0, after=0, line=1.0)
    r = p.add_run("")
    style_run(r, size=max(1, pts))
    return p


def add_page_break(doc):
    p = doc.add_paragraph()
    make_rtl(p)
    r = p.add_run()
    r.add_break(WD_BREAK.PAGE)
    return p


def keep_with_next(p, value=True):
    pf = p.paragraph_format
    pf.keep_with_next = value
    pf.keep_together = True


def set_cell_text_direction_rtl(table):
    for row in table.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            if tcPr.find(qn('w:textDirection')) is None:
                el = OxmlElement('w:textDirection')
                el.set(qn('w:val'), 'btLr')
                # not used: keep horizontal
                pass
