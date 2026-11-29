# -*- coding: utf-8 -*-
"""
pdf_base.py - Shared ReportLab dual-PDF engine for the 'nigaronin' skill.

Supports two distinct PDF deliverables from shared topic & diagram code:
  1. Version 1 (Master Guide): Cover, Dynamic Two-Pass Index/TOC, Priority Badges,
     Syllabus Mapping & PYQ Tables, Rich Solved Answers, Callouts, and Quick Revision.
  2. Version 2 (Compact Printable): Pure B&W, zero cover/index/priority clutter,
     ONLY Unit Name + Question + Diagram (11-12pt) + Strict-Marks Answer (11pt Arial).
"""

import os
import re
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    CondPageBreak,
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, PolyLine, Rect, String

# Page geometry (A4: 595.27 x 841.89 pt)
V1_MARGIN_X = 28
V1_WIDTH = 539.0
V2_MARGIN_X = 30
V2_WIDTH = 535.0

# Restrained academic palette for Version 1 (Version 2 uses strictly pure B&W)
NAVY = HexColor("#1A365D")
BLUE = HexColor("#2B6CB0")
SLATE = HexColor("#2D3748")
MUTED = HexColor("#4A5568")
LIGHT_BG = HexColor("#F1F5F9")
ZEBRA_BG = HexColor("#F8FAFC")
BORDER_GRAY = HexColor("#CBD5E0")
CALLOUT_BG = HexColor("#F8FAFC")


def register_unicode_fonts():
    """
    Register Arial TTF (with Segoe UI / DejaVuSans / Helvetica fallbacks)
    so arrows (→), math (≈, ≤, ≥, ×), and Greek (μ) render cleanly without glyph boxes.
    Returns tuple: (regular_name, bold_name, italic_name, bold_italic_name).
    """
    candidates = [
        (
            r"C:\Windows\Fonts",
            ("arial.ttf", "arialbd.ttf", "ariali.ttf", "arialbi.ttf"),
            "Arial",
        ),
        (
            r"C:\Windows\Fonts",
            ("segoeui.ttf", "segoeuib.ttf", "segoeuii.ttf", "segoeuiz.ttf"),
            "SegoeUI",
        ),
        (
            "/System/Library/Fonts/Supplemental",
            ("Arial.ttf", "Arial Bold.ttf", "Arial Italic.ttf", "Arial Bold Italic.ttf"),
            "Arial",
        ),
        (
            "/Library/Fonts",
            ("Arial.ttf", "Arial Bold.ttf", "Arial Italic.ttf", "Arial Bold Italic.ttf"),
            "Arial",
        ),
        (
            "/usr/share/fonts/truetype/dejavu",
            ("DejaVuSans.ttf", "DejaVuSans-Bold.ttf", "DejaVuSans-Oblique.ttf", "DejaVuSans-BoldOblique.ttf"),
            "DejaVuSans",
        ),
        (
            "/usr/share/fonts/truetype/liberation",
            ("LiberationSans-Regular.ttf", "LiberationSans-Bold.ttf", "LiberationSans-Italic.ttf", "LiberationSans-BoldItalic.ttf"),
            "LiberationSans",
        ),
    ]

    for directory, files, family in candidates:
        paths = [os.path.join(directory, f) for f in files]
        if all(os.path.exists(p) for p in paths):
            pdfmetrics.registerFont(TTFont(family, paths[0]))
            pdfmetrics.registerFont(TTFont(f"{family}-Bold", paths[1]))
            pdfmetrics.registerFont(TTFont(f"{family}-Italic", paths[2]))
            pdfmetrics.registerFont(TTFont(f"{family}-BoldItalic", paths[3]))
            registerFontFamily(
                family,
                normal=family,
                bold=f"{family}-Bold",
                italic=f"{family}-Italic",
                boldItalic=f"{family}-BoldItalic",
            )
            return family, f"{family}-Bold", f"{family}-Italic", f"{family}-BoldItalic"

    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique"


FONT_REG, FONT_BOLD, FONT_ITAL, FONT_BI = register_unicode_fonts()


def safe_xml(text: str) -> str:
    """Escape raw '&' and '<' while preserving valid ReportLab inline markup tags."""
    text = re.sub(r"&(?!amp;|lt;|gt;|quot;|apos;|#\d+;)", "&amp;", text)
    text = re.sub(r"<(?!/?(?:b|i|u|font|sup|super|sub|br\s*/?)\b)", "&lt;", text)
    return text


def p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(safe_xml(text), style)


# ==============================================================================
# VERSION 1 CANVAS, DYNAMIC TWO-PASS TOC, AND STYLES
# ==============================================================================

class MasterCanvas(canvas.Canvas):
    """Two-pass canvas printing running header (page 2+) and footer for Version 1."""

    header_left = "SPPU EXAMINATION MASTER STUDY GUIDE"
    header_right = "SYLLABUS-ALIGNED PRIORITY & REVISION"
    footer_left = "Primary Authority: Official Syllabus | Priority + Answers + Revision"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages):
        self.saveState()
        if self._pageNumber > 1:
            self.setFont(FONT_BOLD, 8.5)
            self.setFillColor(NAVY)
            self.drawString(V1_MARGIN_X, 815, self.header_left)
            self.setFont(FONT_REG, 8.5)
            self.setFillColor(MUTED)
            self.drawRightString(595.27 - V1_MARGIN_X, 815, self.header_right)
            self.setStrokeColor(BORDER_GRAY)
            self.setLineWidth(0.75)
            self.line(V1_MARGIN_X, 809, 595.27 - V1_MARGIN_X, 809)

            self.line(V1_MARGIN_X, 29, 595.27 - V1_MARGIN_X, 29)
            self.setFont(FONT_REG, 8.5)
            self.setFillColor(MUTED)
            self.drawString(V1_MARGIN_X, 18, self.footer_left)
            self.setFont(FONT_BOLD, 9)
            self.setFillColor(NAVY)
            self.drawRightString(595.27 - V1_MARGIN_X, 18, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


class MasterDocTemplate(SimpleDocTemplate):
    """
    Two-pass SimpleDocTemplate supporting automatic TableOfContents updates
    for Unit headings (level 0) and Question headings (level 1).
    Assign `_toc_level = 0` or `1` (and optional `_toc_text`) on Paragraph flowables.
    """

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            level = getattr(flowable, "_toc_level", None)
            if level is not None:
                text = getattr(flowable, "_toc_text", flowable.getPlainText())
                key = getattr(flowable, "_toc_key", None)
                if key:
                    self.canv.bookmarkPage(key)
                    self.canv.addOutlineEntry(text, key, level=level, closed=(level > 0))
                    self.notify("TOCEntry", (level, text, self.page, key))
                else:
                    self.notify("TOCEntry", (level, text, self.page))


def build_toc_flowable(styles) -> TableOfContents:
    toc = TableOfContents()
    toc.dotsMinLevel = 1
    toc.levelStyles = [
        ParagraphStyle(
            "TOC_L0", fontName=FONT_BOLD, fontSize=11, leading=15,
            leftIndent=0, firstLineIndent=0, spaceBefore=5, spaceAfter=2, textColor=NAVY,
        ),
        ParagraphStyle(
            "TOC_L1", fontName=FONT_REG, fontSize=10, leading=13,
            leftIndent=14, firstLineIndent=0, spaceBefore=1, spaceAfter=1, textColor=SLATE,
        ),
    ]
    return toc


def get_master_styles():
    base = getSampleStyleSheet()["Normal"]
    return {
        "CoverTitle": ParagraphStyle(
            "V1_CoverTitle", parent=base, fontName=FONT_BOLD, fontSize=18, leading=22,
            alignment=1, textColor=NAVY, spaceAfter=4,
        ),
        "CoverSub": ParagraphStyle(
            "V1_CoverSub", parent=base, fontName=FONT_BOLD, fontSize=13, leading=17,
            alignment=1, textColor=BLUE, spaceAfter=4,
        ),
        "CoverMeta": ParagraphStyle(
            "V1_CoverMeta", parent=base, fontName=FONT_REG, fontSize=10.5, leading=14,
            alignment=1, textColor=MUTED, spaceAfter=6,
        ),
        "UnitH1": ParagraphStyle(
            "V1_UnitH1", parent=base, fontName=FONT_BOLD, fontSize=14, leading=17,
            textColor=NAVY, spaceBefore=6, spaceAfter=4, keepWithNext=True,
        ),
        "H2": ParagraphStyle(
            "V1_H2", parent=base, fontName=FONT_BOLD, fontSize=12.5, leading=15.5,
            textColor=NAVY, spaceBefore=5, spaceAfter=3, keepWithNext=True,
        ),
        "QHeading": ParagraphStyle(
            "V1_QHeading", parent=base, fontName=FONT_BOLD, fontSize=12, leading=15,
            textColor=NAVY, spaceBefore=4, spaceAfter=2, keepWithNext=True,
        ),
        "QMeta": ParagraphStyle(
            "V1_QMeta", parent=base, fontName=FONT_ITAL, fontSize=10, leading=13,
            textColor=MUTED, spaceAfter=3, keepWithNext=True,
        ),
        "SubH": ParagraphStyle(
            "V1_SubH", parent=base, fontName=FONT_BOLD, fontSize=11, leading=14,
            textColor=BLUE, spaceBefore=3, spaceAfter=1.5, keepWithNext=True,
        ),
        "Body": ParagraphStyle(
            "V1_Body", parent=base, fontName=FONT_REG, fontSize=10.5, leading=13.8,
            textColor=colors.black, spaceAfter=2.5,
        ),
        "Bullet": ParagraphStyle(
            "V1_Bullet", parent=base, fontName=FONT_REG, fontSize=10.5, leading=13.5,
            leftIndent=14, firstLineIndent=-9, textColor=colors.black, spaceAfter=2,
        ),
        "Code": ParagraphStyle(
            "V1_Code", parent=base, fontName="Courier", fontSize=9.5, leading=12,
            leftIndent=12, textColor=colors.black, spaceAfter=2,
        ),
        "Caption": ParagraphStyle(
            "V1_Caption", parent=base, fontName=FONT_BOLD, fontSize=10.5, leading=13,
            alignment=1, textColor=MUTED, spaceBefore=1.5, spaceAfter=4,
        ),
        "TH": ParagraphStyle(
            "V1_TH", parent=base, fontName=FONT_BOLD, fontSize=9.5, leading=12,
            textColor=colors.white,
        ),
        "TD": ParagraphStyle(
            "V1_TD", parent=base, fontName=FONT_REG, fontSize=9.5, leading=12,
            textColor=colors.black,
        ),
        "TDBold": ParagraphStyle(
            "V1_TDBold", parent=base, fontName=FONT_BOLD, fontSize=9.5, leading=12,
            textColor=colors.black,
        ),
    }


def prio_badge(level: str) -> str:
    """Print-safe text priority tag (no emoji glyph boxes)."""
    mapping = {
        "VERY HIGH": ("#991B1B", "VERY HIGH"),
        "HIGH": ("#B45309", "HIGH"),
        "MODERATE": ("#854D0E", "MODERATE"),
        "LOW": ("#166534", "LOW"),
    }
    hex_col, label = mapping.get(level.upper(), ("#1A365D", level))
    return f'<font color="{hex_col}"><b>\u2022 {label}</b></font>'


def make_callout_box(title: str, body_html: str, styles, border_color=NAVY) -> Table:
    content = p(f"<b>{title}</b><br/>{body_html}", styles["Body"])
    tbl = Table([[content]], colWidths=[V1_WIDTH])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CALLOUT_BG),
        ("BOX", (0, 0), (-1, -1), 0.75, BORDER_GRAY),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, border_color),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    return tbl


def make_styled_table(rows, col_widths, styles, has_header=True) -> Table:
    total_w = sum(col_widths)
    scaled_w = [w * (V1_WIDTH / total_w) for w in col_widths] if abs(total_w - V1_WIDTH) > 0.5 else col_widths
    wrapped = []
    for r_i, row in enumerate(rows):
        new_row = []
        for c_i, cell in enumerate(row):
            if isinstance(cell, str):
                st = styles["TH"] if (has_header and r_i == 0) else (styles["TDBold"] if c_i == 0 else styles["TD"])
                new_row.append(p(cell, st))
            else:
                new_row.append(cell)
        wrapped.append(new_row)

    t = Table(wrapped, colWidths=scaled_w, repeatRows=1 if has_header else 0, splitByRow=1)
    cmds = [
        ("BOX", (0, 0), (-1, -1), 0.8, NAVY),
        ("INNERGRID", (0, 0), (-1, -1), 0.45, BORDER_GRAY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    if has_header:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
        if len(wrapped) > 1:
            cmds.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ZEBRA_BG]))
    t.setStyle(TableStyle(cmds))
    return t


def add_master_unit_header(story, unit_title: str, toc_key: str, styles, syllabus_note: str = ""):
    story.append(Spacer(1, 5))
    story.append(HRFlowable(width="100%", thickness=1.5, color=NAVY, spaceBefore=2, spaceAfter=2))
    h = p(unit_title, styles["UnitH1"])
    h._toc_level = 0
    h._toc_key = toc_key
    h._toc_text = unit_title
    story.append(h)
    if syllabus_note:
        story.append(p(syllabus_note, styles["QMeta"]))
    story.append(HRFlowable(width="100%", thickness=0.6, color=BORDER_GRAY, spaceBefore=1, spaceAfter=4))


def add_master_question_header(story, q_num: str, q_text: str, priority: str, prob_pct: str,
                               marks: str, pyq_ref: str, styles):
    story.append(CondPageBreak(90))
    q_title = f"{q_num}. {q_text}"
    h = p(q_title, styles["QHeading"])
    h._toc_level = 1
    h._toc_key = q_num
    h._toc_text = f"{q_num}. {q_text}  [{priority} - {prob_pct}]"
    meta = p(
        f"Priority: {prio_badge(priority)} ({prob_pct})  |  Format: <b>{marks}</b>  |  PYQ Trend: {pyq_ref}",
        styles["QMeta"],
    )
    story.append(KeepTogether([
        HRFlowable(width="100%", thickness=0.5, color=BORDER_GRAY, spaceBefore=4, spaceAfter=2),
        h,
        meta,
    ]))


# ==============================================================================
# VERSION 2 CANVAS & COMPACT B&W STYLES (STRICT EXAM-READY BOOKLET)
# ==============================================================================

class CompactCanvas(canvas.Canvas):
    """Pure B&W two-pass canvas for Version 2: zero top headers, minimal page footer only."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages):
        self.saveState()
        self.setFont(FONT_REG, 9.5)
        self.setStrokeColor(colors.black)
        self.setLineWidth(0.5)
        self.line(V2_MARGIN_X, 25, 595.27 - V2_MARGIN_X, 25)
        self.drawRightString(595.27 - V2_MARGIN_X, 14, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


def get_compact_styles():
    """Returns strict 11pt body, 12pt question, 14pt unit, 10.5pt table B&W styles."""
    base = getSampleStyleSheet()["Normal"]
    return {
        "UnitH1": ParagraphStyle(
            "V2_UnitH1", parent=base, fontName=FONT_BOLD, fontSize=14, leading=17,
            spaceBefore=4, spaceAfter=4, keepWithNext=True, textColor=colors.black,
        ),
        "QHeading": ParagraphStyle(
            "V2_QHeading", parent=base, fontName=FONT_BOLD, fontSize=12, leading=15,
            spaceBefore=3, spaceAfter=2, keepWithNext=True, textColor=colors.black,
        ),
        "SubH": ParagraphStyle(
            "V2_SubH", parent=base, fontName=FONT_BOLD, fontSize=11, leading=13.5,
            spaceBefore=3, spaceAfter=1.5, keepWithNext=True, textColor=colors.black,
        ),
        "Body": ParagraphStyle(
            "V2_Body", parent=base, fontName=FONT_REG, fontSize=11, leading=13.5,
            spaceAfter=2, textColor=colors.black,
        ),
        "Bullet": ParagraphStyle(
            "V2_Bullet", parent=base, fontName=FONT_REG, fontSize=11, leading=13.5,
            leftIndent=14, firstLineIndent=-9, spaceAfter=1.5, textColor=colors.black,
        ),
        "Code": ParagraphStyle(
            "V2_Code", parent=base, fontName="Courier", fontSize=10, leading=12.5,
            leftIndent=12, spaceAfter=1.5, textColor=colors.black,
        ),
        "Caption": ParagraphStyle(
            "V2_Caption", parent=base, fontName=FONT_BOLD, fontSize=11, leading=13.5,
            alignment=1, spaceBefore=1.5, spaceAfter=3, textColor=colors.black,
        ),
        "TH": ParagraphStyle(
            "V2_TH", parent=base, fontName=FONT_BOLD, fontSize=10.5, leading=12.5,
            textColor=colors.black,
        ),
        "TD": ParagraphStyle(
            "V2_TD", parent=base, fontName=FONT_REG, fontSize=10.5, leading=12.5,
            textColor=colors.black,
        ),
        "TDBold": ParagraphStyle(
            "V2_TDBold", parent=base, fontName=FONT_BOLD, fontSize=10.5, leading=12.5,
            textColor=colors.black,
        ),
    }


def make_bw_table(rows, col_widths, styles, has_header=True) -> Table:
    total_w = sum(col_widths)
    scaled_w = [w * (V2_WIDTH / total_w) for w in col_widths] if abs(total_w - V2_WIDTH) > 0.5 else col_widths
    wrapped = []
    for r_i, row in enumerate(rows):
        new_row = []
        for c_i, cell in enumerate(row):
            if isinstance(cell, str):
                st = styles["TH"] if (has_header and r_i == 0) else (styles["TDBold"] if c_i == 0 else styles["TD"])
                new_row.append(p(cell, st))
            else:
                new_row.append(cell)
        wrapped.append(new_row)

    t = Table(wrapped, colWidths=scaled_w, repeatRows=1 if has_header else 0, splitByRow=1)
    cmds = [
        ("BOX", (0, 0), (-1, -1), 0.75, colors.black),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    if has_header:
        cmds.append(("LINEBELOW", (0, 0), (-1, 0), 1.0, colors.black))
    t.setStyle(TableStyle(cmds))
    return t


def add_compact_unit_header(story, unit_title: str, styles):
    """Pure unit name banner (no syllabus notes or extra tags)."""
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.black, spaceBefore=2, spaceAfter=2))
    story.append(p(unit_title, styles["UnitH1"]))
    story.append(HRFlowable(width="100%", thickness=0.6, color=colors.black, spaceBefore=1, spaceAfter=4))


def add_compact_question_header(story, q_num: str, q_text: str, styles):
    """Question heading only (no priority/probability/marks metadata)."""
    story.append(CondPageBreak(85))
    story.append(KeepTogether([
        HRFlowable(width="100%", thickness=0.5, color=colors.black, spaceBefore=4, spaceAfter=2),
        p(f"{q_num}. {q_text}", styles["QHeading"]),
    ]))


# ==============================================================================
# SHARED B&W VECTOR DIAGRAM PRIMITIVES & VALIDATION
# ==============================================================================

DIAG_W = 530


def diag_canvas(h: float) -> Drawing:
    d = Drawing(DIAG_W, h)
    d.add(Rect(1, 1, DIAG_W - 2, h - 2, fillColor=colors.white, strokeColor=colors.black, strokeWidth=0.8))
    return d


def diag_box(d: Drawing, x: float, y: float, w: float, h: float, lines, bold=True, stroke=1.0, fs=11):
    d.add(Rect(x, y, w, h, fillColor=colors.white, strokeColor=colors.black, strokeWidth=stroke))
    fn = FONT_BOLD if bold else FONT_REG
    if isinstance(lines, str):
        lines = [lines]
    n = len(lines)
    line_gap = 13.5
    start_y = y + (h / 2.0) + ((n - 1) * line_gap / 2.0) - 4.0
    for i, txt in enumerate(lines):
        d.add(String(x + w / 2.0, start_y - i * line_gap, txt, fontName=fn, fontSize=fs,
                     textAnchor="middle", fillColor=colors.black))


def diag_diamond(d: Drawing, cx: float, cy: float, rx: float, ry: float, lines, fs=11):
    pts = [cx, cy + ry, cx + rx, cy, cx, cy - ry, cx - rx, cy]
    d.add(Polygon(pts, fillColor=colors.white, strokeColor=colors.black, strokeWidth=1.0))
    if isinstance(lines, str):
        lines = [lines]
    n = len(lines)
    line_gap = 13.0
    start_y = cy + ((n - 1) * line_gap / 2.0) - 4.0
    for i, txt in enumerate(lines):
        d.add(String(cx, start_y - i * line_gap, txt, fontName=FONT_BOLD, fontSize=fs,
                     textAnchor="middle", fillColor=colors.black))


def diag_lbl(d: Drawing, x: float, y: float, txt: str, bold=False, anchor="middle", fs=11):
    fn = FONT_BOLD if bold else FONT_REG
    d.add(String(x, y, txt, fontName=fn, fontSize=fs, textAnchor=anchor, fillColor=colors.black))


def diag_arrow(d: Drawing, x1: float, y1: float, x2: float, y2: float, sw=1.1, both=False):
    import math
    d.add(Line(x1, y1, x2, y2, strokeColor=colors.black, strokeWidth=sw))
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    if L < 1e-3:
        return
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    ah, aw = 6.0, 3.2
    d.add(Polygon([x2, y2, x2 - ah * ux + aw * px, y2 - ah * uy + aw * py,
                   x2 - ah * ux - aw * px, y2 - ah * uy - aw * py],
                  fillColor=colors.black, strokeColor=colors.black, strokeWidth=0.4))
    if both:
        d.add(Polygon([x1, y1, x1 + ah * ux + aw * px, y1 + ah * uy + aw * py,
                       x1 + ah * ux - aw * px, y1 + ah * uy - aw * py],
                      fillColor=colors.black, strokeColor=colors.black, strokeWidth=0.4))


def _walk_drawing_strings(node):
    if isinstance(node, String):
        yield node
    elif hasattr(node, "contents"):
        for child in node.contents:
            yield from _walk_drawing_strings(child)


def add_diagram(story, drawing_fn, caption_text: str, styles, fig_prefix: str = "Figure:"):
    """Embeds a ReportLab vector drawing after asserting all String labels are 11-12 pt."""
    d = drawing_fn()
    for node in _walk_drawing_strings(d):
        fs = getattr(node, "fontSize", 0)
        assert 11 <= fs <= 12, f"Diagram label '{node.text}' has fontSize={fs}, must be 11-12 pt!"
    story.append(Spacer(1, 3))
    story.append(KeepTogether([
        d,
        p(f"{fig_prefix} {caption_text}".strip(), styles["Caption"]),
    ]))
