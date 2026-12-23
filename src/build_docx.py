# -*- coding: utf-8 -*-
"""Build the HAF-IDS academic document (DOCX) with RTL Arabic layout.

Usage: python build_docx.py [page_map.json]
The page map (marker -> printed page number) comes from a previous PDF pass.
"""
import io
import json
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

from docx_helpers import (BODY_FONT, GOLD, GOLDBG, GREY, LIGHT, LIGHT2, MATH_FONT,
                          NAVY, TEAL, add_page_field, add_table, border_paragraph,
                          fill_cell, keep_with_next, make_ltr, make_rtl, ppr_set,
                          rpr_set, set_indent, set_page_number_format,
                          set_section_rtl, set_spacing, shade_paragraph, style_run)
from bidi import iso

from content_ch1 import CH1
from content_ch2 import CH2
from content_ch3 import CH3
from content_ch4 import CH4
from content_ch5 import CH5
from content_ch6 import CH6
from content_refs_appx import REFERENCES, APPX_A, APPX_B, APPX_C, APPX_D, APPX_E

BASE = os.path.dirname(os.path.abspath(__file__))
FIGDIR = os.path.join(BASE, "figs")
LOGO = "/workspace/tools/logo/image1.png"
OUTDIR = "/workspace/assets/documents"
DOCX_PATH = os.path.join(OUTDIR, "HAF-IDS_Complete_Academic_Documentation.docx")

CHAPTERS = [CH1, CH2, CH3, CH4, CH5, CH6, REFERENCES, APPX_A, APPX_B, APPX_C, APPX_D, APPX_E]

CODE_FONT = "Courier New"
BODY_SIZE = 12.0
MARK_SIZE = 1.0


# --------------------------------------------------------------------------- markers
def marker_id(kind, n):
    prefix = {"toc": "HAFMK", "table": "HAFTB", "figure": "HAFTG"}[kind]
    return "%s%04d" % (prefix, n)


def collect():
    """Pre-assign markers to headings (h1/h2), tables and figures in document order."""
    toc, tables, figures = [], [], []
    k = t = f = 0
    chapter = 0
    fig_in_ch = 0
    for blocks in CHAPTERS:
        for b in blocks:
            kind = b[0]
            if kind in ("h1", "h2"):
                k += 1
                toc.append({"level": 1 if kind == "h1" else 2, "text": b[1],
                            "marker": marker_id("toc", k)})
                if kind == "h1":
                    chapter += 1
                    fig_in_ch = 0
            elif kind == "table":
                t += 1
                tables.append({"label": "الجدول " + b[1], "text": b[2],
                               "marker": marker_id("table", t)})
            elif kind == "figure":
                f += 1
                fig_in_ch += 1
                label = "الشكل %d-%d" % (chapter, fig_in_ch)
                figures.append({"label": label, "text": b[2],
                                "marker": marker_id("figure", f)})
    return toc, tables, figures


# --------------------------------------------------------------------------- primitives
class Builder:
    def __init__(self, page_map):
        self.page_map = page_map or {}
        self.doc = Document()
        self.counters = {"toc": 0, "table": 0, "figure": 0}
        self.chapter = 0
        self.fig_in_ch = 0
        self.first_h1_done = False
        self._setup()

    # ---- page setup & styles
    def _setup(self):
        doc = self.doc
        sec = doc.sections[0]
        sec.page_width, sec.page_height = Cm(21), Cm(29.7)
        sec.top_margin, sec.bottom_margin = Cm(2.4), Cm(2.2)
        sec.left_margin, sec.right_margin = Cm(2.2), Cm(2.2)
        sec.header_distance, sec.footer_distance = Cm(1.2), Cm(1.1)
        set_section_rtl(sec)

        normal = doc.styles["Normal"]
        normal.font.name = BODY_FONT
        normal.font.size = Pt(BODY_SIZE)
        rpr = normal.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.insert(0, rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(attr), BODY_FONT)
        normal.paragraph_format.space_before = Pt(0)
        normal.paragraph_format.space_after = Pt(6)
        normal.paragraph_format.line_spacing = 1.35

        for name, size, color in (("Heading 1", 18, NAVY), ("Heading 2", 14.5, NAVY),
                                  ("Heading 3", 12.5, TEAL)):
            st = doc.styles[name]
            st.font.name = BODY_FONT
            st.font.size = Pt(size)
            st.font.bold = True
            st.font.color.rgb = __import__("docx").shared.RGBColor.from_string(color)
            srpr = st.element.get_or_add_rPr()
            srf = srpr.find(qn("w:rFonts"))
            if srf is None:
                srf = OxmlElement("w:rFonts")
                srpr.insert(0, srf)
            for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                srf.set(qn(attr), BODY_FONT)
            st.paragraph_format.keep_with_next = True
            st.paragraph_format.line_spacing = 1.25

    # ---- helpers
    def _marker_run(self, p, kind, marker=None):
        self.counters[kind] += 1
        mk = marker or marker_id(kind, self.counters[kind])
        r = p.add_run(" " + mk)
        style_run(r, font=BODY_FONT, size=MARK_SIZE, color="FFFFFF", rtl=False)
        return mk

    def _page_of(self, marker):
        return str(self.page_map.get(marker, "0"))

    def _new_section(self):
        sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        set_section_rtl(sec)
        return sec

    def _para(self, text="", size=BODY_SIZE, bold=False, color=None, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
              before=0, after=6, line=1.35, indent_first=0.0, rtl=True, font=BODY_FONT,
              keep=False):
        p = self.doc.add_paragraph()
        if rtl:
            make_rtl(p)
        p.alignment = align
        set_spacing(p, before=before, after=after, line=line)
        if indent_first:
            set_indent(p, right=0.5, first=indent_first)
        if text:
            r = p.add_run(text)
            style_run(r, font=font, size=size, bold=bold, color=color, rtl=rtl)
        if keep:
            keep_with_next(p)
        return p

    # ---- header / footer
    def _header_footer(self, sec):
        sec.header.is_linked_to_previous = False
        sec.footer.is_linked_to_previous = False

        hp = sec.header.paragraphs[0]
        make_rtl(hp)
        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(hp, before=0, after=2, line=1.0)
        r = hp.add_run("الجامعة الإماراتية الدولية | الجمهورية اليمنية | كلية الهندسة وتكنولوجيا المعلومات")
        style_run(r, size=9, bold=True, color=NAVY)
        border_paragraph(hp, ("bottom",), color=NAVY, size=6, space=2)

        fp = sec.footer.paragraphs[0]
        make_rtl(fp)
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(fp, before=2, after=0, line=1.0)
        border_paragraph(fp, ("top",), color="9DB7CE", size=4, space=3)
        r = fp.add_run("الجامعة الإماراتية الدولية  |  صفحة ")
        style_run(r, size=9.5, bold=True, color=GREY)
        add_page_field(fp, size=9.5, color=NAVY, bold=True)

    # ---- cover
    def cover(self):
        doc = self.doc
        p = self._para(align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=4, line=1.0)
        p.add_run().add_picture(LOGO, width=Cm(3.1))
        self._para("الجمهورية اليمنية", size=12, align=WD_ALIGN_PARAGRAPH.CENTER,
                   before=2, after=1, line=1.15)
        self._para("الجامعة الإماراتية الدولية", size=16, bold=True, color=NAVY,
                   align=WD_ALIGN_PARAGRAPH.CENTER, after=1, line=1.15)
        self._para("كلية الهندسة وتكنولوجيا المعلومات", size=13, bold=True, color=TEAL,
                   align=WD_ALIGN_PARAGRAPH.CENTER, after=10, line=1.15)

        lab = self._para("بحث علمي", size=11.5, bold=True, color=GREY,
                         align=WD_ALIGN_PARAGRAPH.CENTER, after=12, line=1.15)
        border_paragraph(lab, ("top", "bottom"), color="9DB7CE", size=4, space=4)
        lab.paragraph_format.left_indent = Cm(5.6)
        lab.paragraph_format.right_indent = Cm(5.6)

        self._para("تطوير نظام ذكي للكشف عن التسلل والأنشطة غير الطبيعية في الشبكات باستخدام التعلم الآلي",
                   size=19, bold=True, color=NAVY, align=WD_ALIGN_PARAGRAPH.CENTER,
                   before=6, after=8, line=1.35)
        self._para("HAF-IDS: Hybrid Anomaly and Flow-based Intrusion Detection System",
                   size=12.5, bold=True, color=TEAL, align=WD_ALIGN_PARAGRAPH.CENTER,
                   after=3, line=1.2, rtl=False)
        self._para("An Intelligent System for Network Intrusion Detection and Anomaly Detection Using Machine Learning",
                   size=11, align=WD_ALIGN_PARAGRAPH.CENTER, after=16, line=1.25,
                   rtl=False, color=GREY)

        self._para("إعداد الطلاب:", size=12.5, bold=True, color=NAVY,
                   align=WD_ALIGN_PARAGRAPH.CENTER, after=2, line=1.2)
        self._para("أكرم توفيق السريحي", size=13, align=WD_ALIGN_PARAGRAPH.CENTER,
                   after=1, line=1.2)
        self._para("ظافر علي البكاري", size=13, align=WD_ALIGN_PARAGRAPH.CENTER,
                   after=10, line=1.2)
        self._para("المشرف: أ.د. مالك الجبري", size=12.5, bold=True, color=NAVY,
                   align=WD_ALIGN_PARAGRAPH.CENTER, after=2, line=1.2)
        self._para("العام الجامعي: 2026/2027م", size=12.5, bold=True, color=NAVY,
                   align=WD_ALIGN_PARAGRAPH.CENTER, after=0, line=1.2)

    # ---- abstract
    def abstract(self):
        self._para("الملخص", size=17, bold=True, color=NAVY,
                   align=WD_ALIGN_PARAGRAPH.CENTER, after=10, line=1.2, keep=True)
        paras = [
            "تعتمد المؤسسات الحديثة على الشبكات الرقمية في معظم خدماتها، وأصبحت حركة الشبكة اليوم أحد أهم مصادر الأدلة على وجود نشاط ضار، غير أن اكتشاف هذا النشاط ليس سهلاً، لأن جزءاً كبيراً منه لا يظهر كحدث مفرد واضح، بل يتجلى في تغيّر معدلات الاتصال أو أحجام البيانات أو توزيع الاتصالات بين الأجهزة. وتعالج أنظمة كشف التسلل (IDS) هذه المشكلة بمطابقة أنماط معروفة أو بمقارنة السلوك بخط أساس طبيعي، لكن كل أسلوب منهما يواجه قيوداً: فالكشف بالتواقيع يعجز عن رصد ما لا يشبه الأنماط المعروفة، والكشف بالشذوذ قد ينتج إنذارات كاذبة كثيرة عند تغيّر السلوك الطبيعي.",
            "يقترح هذا البحث تصميماً لنظام هجين يُسمّى HAF-IDS (Hybrid Anomaly and Flow-based Intrusion Detection System)، يعتمد على خصائص تدفقات الشبكة في تسع مراحل تبدأ بجمع التدفقات واستخراج خصائصها ومعالجتها مسبقاً، ثم تمريرها إلى مصنف إشرافي (Random Forest) يقدّر احتمال أن يكون التدفق هجوماً معروفاً، وإلى كاشف شذوذ (Isolation Forest) يقدّر مدى انحراف التدفق عن السلوك الطبيعي. ويُدمج التقديران في درجة خطورة موحدة Risk(x) بوزن قابل للمعايرة λ، ثم تُقارن بعتبة تنبيه τ تُحدَّد من بيانات التحقق لا من نتائج الاختبار. كما يعالج التصميم عدم توازن الفئات بأوزان عكسية داخل دالة الخسارة، ويؤكد على منع تسرّب البيانات عند التطبيع والتقسيم، ويحدد حقول التنبيه وآلية تفسيره.",
            "وتتمثل مخرجات البحث الحالية في البنية المعمارية ومخططات تدفق البيانات وحالات الاستخدام والتسلسل، ومعادلات المعالجة والتصنيف والدمج والعتبة، وشبه الكود الكامل، وخطة تقييم تشمل ستة سيناريوهات ومقاييس لكل فئة واختبار تعميم عبر مجموعات البيانات. والعمل في هذه النسخة تصميم نظري لم يُنفَّذ فيه تدريب أو اختبار فعلي، ولذلك لا يُنسب إلى النظام أي دقة أو تحسن، وتبقى جداول النتائج قوالب فارغة تُملأ عند التنفيذ. وتُعرض حدود التصميم صراحة، ومنها الحاجة إلى معايرة المعاملات، وأثر تغيّر توزيع الحركة، وعدم اختبار مقاومة التضليل العدائي.",
        ]
        for t in paras:
            self._para(iso(t), after=8)
        p = self._para(before=6, after=4, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        r = p.add_run("الكلمات المفتاحية: ")
        style_run(r, size=12, bold=True, color=NAVY)
        r = p.add_run("أمن الشبكات، كشف التسلل، كشف الشذوذ، التعلم الآلي، تحليل تدفقات الشبكة، "
                      "الغابة العشوائية، غابة العزل، عدم توازن الفئات، درجة الخطورة، HAF-IDS.")
        style_run(r, size=12)

    # ---- table of contents
    def _toc_entry(self, title, marker, level, first=False, last=False):
        doc = self.doc
        p = doc.add_paragraph()
        make_rtl(p)
        set_spacing(p, before=5 if level == 1 else 1, after=1, line=1.15)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.5), WD_TAB_ALIGNMENT.RIGHT,
                                                  WD_TAB_LEADER.DOTS)
        if level == 2:
            set_indent(p, right=0.65)

        if first:
            self._fld(p, "begin")
            r = p.add_run()
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = ' TOC \\o "1-2" \\h \\z \\u '
            r._r.append(it)
            self._fld(p, "separate")

        r = p.add_run(iso(title))
        style_run(r, size=12 if level == 1 else 11.5, bold=(level == 1),
                  color=NAVY if level == 1 else None)
        r = p.add_run()
        r.add_tab()
        r = p.add_run(self._page_of(marker))
        style_run(r, size=11.5, bold=(level == 1), rtl=False)
        if last:
            self._fld(p, "end")
        return p

    @staticmethod
    def _fld(p, typ):
        r = p.add_run()
        f = OxmlElement("w:fldChar")
        f.set(qn("w:fldCharType"), typ)
        r._r.append(f)
        return r

    def toc(self, toc_entries):
        self._para("فهرس المحتويات", size=17, bold=True, color=NAVY,
                   align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=12, line=1.2, keep=True)
        for i, e in enumerate(toc_entries):
            self._toc_entry(e["text"], e["marker"], e["level"],
                            first=(i == 0), last=(i == len(toc_entries) - 1))

    # ---- list of tables / figures
    def _list_page(self, title, items, marker_key="marker"):
        self.doc.add_page_break()
        self._para(title, size=17, bold=True, color=NAVY,
                   align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=12, line=1.2, keep=True)
        for it in items:
            p = self.doc.add_paragraph()
            make_rtl(p)
            set_spacing(p, before=1, after=1, line=1.2)
            p.paragraph_format.tab_stops.add_tab_stop(Cm(15.5), WD_TAB_ALIGNMENT.RIGHT,
                                                      WD_TAB_LEADER.DOTS)
            r = p.add_run(it["label"] + ": ")
            style_run(r, size=11, bold=True, color=NAVY)
            r = p.add_run(iso(it["text"]))
            style_run(r, size=11)
            r = p.add_run()
            r.add_tab()
            r = p.add_run(self._page_of(it[marker_key]))
            style_run(r, size=11, rtl=False)

    # ---- content blocks
    def _heading(self, text, level, marker=None):
        p = self.doc.add_paragraph(style="Heading %d" % level)
        make_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.RIGHT
        if level == 1:
            set_spacing(p, before=0, after=14, line=1.2)
            border_paragraph(p, ("bottom",), color=NAVY, size=8, space=6)
            if self.first_h1_done:
                p.paragraph_format.page_break_before = True
            self.first_h1_done = True
        elif level == 2:
            set_spacing(p, before=12, after=5, line=1.2)
        else:
            set_spacing(p, before=9, after=4, line=1.2)
        r = p.add_run(iso(text))
        size = {1: 18, 2: 14.5, 3: 12.5}[level]
        color = NAVY if level < 3 else TEAL
        style_run(r, size=size, bold=True, color=color)
        if marker:
            self._marker_run(p, "toc")
        keep_with_next(p)
        return p

    def _table_caption(self, num, caption):
        p = self.doc.add_paragraph()
        make_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(p, before=10, after=4, line=1.2)
        r = p.add_run("الجدول " + iso(num) + ": " + iso(caption))
        style_run(r, size=10.5, bold=True, color=NAVY)
        self._marker_run(p, "table")
        keep_with_next(p)

    def _figure_caption(self, label, caption):
        p = self.doc.add_paragraph()
        make_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(p, before=4, after=10, line=1.2)
        r = p.add_run(label + ": " + iso(caption))
        style_run(r, size=10.5, bold=True, color=NAVY)
        self._marker_run(p, "figure")

    def _table(self, num, caption, headers, rows, widths, opts):
        self._table_caption(num, caption)
        add_table(self.doc, headers, rows, widths,
                  font_size=opts.get("font_size", 9.5),
                  header_size=opts.get("header_size", opts.get("font_size", 9.5) + 1),
                  first_col_bold=opts.get("first_col_bold", False),
                  zebra=opts.get("zebra", True))
        sp = self.doc.add_paragraph()
        make_rtl(sp)
        set_spacing(sp, before=0, after=6, line=1.0)
        r = sp.add_run("")
        style_run(r, size=4)

    def _figure(self, name, caption, width_cm):
        self.fig_in_ch += 1
        label = "الشكل %d-%d" % (self.chapter, self.fig_in_ch)
        p = self.doc.add_paragraph()
        make_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_spacing(p, before=8, after=2, line=1.0)
        p.add_run().add_picture(os.path.join(FIGDIR, name + ".png"), width=Cm(width_cm))
        keep_with_next(p)
        self._figure_caption(label, caption)

    def _equation(self, expr, num):
        p = self.doc.add_paragraph()
        make_ltr(p)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_spacing(p, before=8, after=8, line=1.2)
        p.paragraph_format.keep_together = True
        ts = p.paragraph_format.tab_stops
        ts.add_tab_stop(Cm(7.6), WD_TAB_ALIGNMENT.CENTER)
        ts.add_tab_stop(Cm(15.5), WD_TAB_ALIGNMENT.RIGHT)
        r = p.add_run("\t")
        style_run(r, size=11, rtl=False)
        r = p.add_run(expr)
        style_run(r, font=MATH_FONT, size=12.5, rtl=False)
        r = p.add_run("\t")
        style_run(r, size=11, rtl=False)
        r = p.add_run("(" + num + ")")
        style_run(r, size=11, rtl=False)

    def _code(self, lines):
        table = self.doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        tblPr = table._tbl.tblPr
        bidi = OxmlElement("w:bidiVisual")
        tblPr.append(bidi)
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            el = OxmlElement("w:" + edge)
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "4")
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "B7CBDD")
            borders.append(el)
        tblPr.append(borders)
        mar = OxmlElement("w:tblCellMar")
        for name, val in (("top", 80), ("left", 140), ("bottom", 80), ("right", 140)):
            el = OxmlElement("w:" + name)
            el.set(qn("w:w"), str(val))
            el.set(qn("w:type"), "dxa")
            mar.append(el)
        tblPr.append(mar)

        cell = table.rows[0].cells[0]
        cell.width = Cm(15.8)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), LIGHT)
        cell._tc.get_or_add_tcPr().append(shd)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP

        cell.text = ""
        for i, line in enumerate(lines):
            p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            make_ltr(p)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            set_spacing(p, before=0, after=0, line=1.0)
            r = p.add_run(line if line else " ")
            style_run(r, font=CODE_FONT, size=8.5, rtl=False, color="1A1A1A")
        sp = self.doc.add_paragraph()
        make_rtl(sp)
        set_spacing(sp, before=0, after=8, line=1.0)
        r = sp.add_run("")
        style_run(r, size=4)

    def render(self, blocks):
        for b in blocks:
            kind = b[0]
            if kind in ("h1", "h2"):
                self._heading(b[1], 1 if kind == "h1" else 2, marker=True)
                if kind == "h1":
                    self.chapter += 1
                    self.fig_in_ch = 0
            elif kind == "h3":
                self._heading(b[1], 3)
            elif kind == "p":
                self._para(iso(b[1]), after=6, indent_first=0.5)
            elif kind == "bullet":
                for item in b[1]:
                    p = self._para("•\t" + iso(item), after=3, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
                    p.paragraph_format.right_indent = Cm(0.85)
                    p.paragraph_format.first_line_indent = Cm(-0.45)
            elif kind == "num":
                for i, item in enumerate(b[1], 1):
                    p = self._para("%d.\t" % i + iso(item), after=3,
                                   align=WD_ALIGN_PARAGRAPH.JUSTIFY)
                    p.paragraph_format.right_indent = Cm(0.85)
                    p.paragraph_format.first_line_indent = Cm(-0.45)
            elif kind == "table":
                self._table(b[1], b[2], b[3], b[4], b[5], b[6] if len(b) > 6 else {})
            elif kind == "figure":
                self._figure(b[1], b[2], b[3])
            elif kind == "equation":
                self._equation(b[1], b[2])
            elif kind == "code":
                self._code(b[1])
            elif kind == "refs":
                for i, ref in enumerate(b[1]):
                    p = self.doc.add_paragraph()
                    make_ltr(p)
                    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    set_spacing(p, before=0, after=7, line=1.15)
                    p.paragraph_format.left_indent = Cm(0.85)
                    p.paragraph_format.first_line_indent = Cm(-0.85)
                    p.paragraph_format.keep_together = True
                    r = p.add_run(ref)
                    style_run(r, size=10.5, rtl=False)
            else:
                raise ValueError("unknown block %r" % (kind,))

    # ---- assembly
    def build(self, toc_entries, table_items, figure_items, include_front=True,
              start_page=None, state=None):
        if state:
            counters, chapter, fig_in_ch = state
            self.counters = dict(counters)
            self.chapter = chapter
            self.fig_in_ch = fig_in_ch
        if include_front:
            self.cover()

            sec_front = self._new_section()
            set_page_number_format(sec_front, "lowerRoman", 1)
            self._header_footer(sec_front)
            self.abstract()
            self.doc.add_page_break()
            self.toc(toc_entries)
            self._list_page("قائمة الجداول", table_items)
            self._list_page("قائمة الأشكال", figure_items)

            if CHAPTERS:
                sec_body = self._new_section()
                set_page_number_format(sec_body, "decimal", 1)
                # linked to previous section: same header/footer
                sec_body.header.is_linked_to_previous = True
                sec_body.footer.is_linked_to_previous = True
        else:
            # standalone continuation part (used to assemble the PDF in chunks)
            sec_body = self.doc.sections[0]
            set_page_number_format(sec_body, "decimal", start_page or 1)
            self._header_footer(sec_body)

        for blocks in CHAPTERS:
            self.render(blocks)

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.doc.save(path)


def main():
    page_map = {}
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        page_map = json.load(io.open(sys.argv[1], encoding="utf-8"))
    toc_entries, table_items, figure_items = collect()
    b = Builder(page_map)
    b.build(toc_entries, table_items, figure_items)
    b.save(DOCX_PATH)
    print("saved", DOCX_PATH, "| toc:", len(toc_entries), "tables:", len(table_items),
          "figures:", len(figure_items), "| page map entries:", len(page_map))


if __name__ == "__main__":
    main()
