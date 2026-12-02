# -*- coding: utf-8 -*-
"""
pdf_base.py - Shared ReportLab multi-theme dual-PDF engine for the 'nigaronin' skill.

Supports:
  - 5 Print-Friendly Academic Themes:
      'classic-bw', 'academic-navy', 'solarized-paper', 'nord-frost', 'emerald-scholar'
  - Version 1 (Master Guide): Uncompressed strict-marks answers, Cover, Dynamic Two-Pass
      Index/TOC, Syllabus Audit, Priority Badges, Step-by-Step Numericals, Quick Revision.
  - Version 2 Format A (A4 Printable Booklet): Unit + Q + B&W/Themed Diagram (11-12pt) +
      Easy Strict-Marks Answer (11pt body), page-budgeted per user choice.
  - Version 2 Format B (A3 Landscape 5-Column Revision Sheet): 5 equal question cards
      side-by-side per sheet with compact tables, highlight boxes, apps/pros/cons,
      embedded diagrams (7.5-12pt labels), and automatic column overflow verification.
"""

import math
import os
import re
from reportlab.graphics.shapes import Circle, Drawing, Line, Polygon, PolyLine, Rect, String
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    CondPageBreak,
    Flowable,
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents

# Page geometries
V1_MARGIN_X = 28
V1_WIDTH = 539.0
V2_MARGIN_X = 30
V2_WIDTH = 535.0

A3_W, A3_H = landscape(A3)  # 1190.55 x 841.89 pt
A3_MARGIN_X = 18
A3_TOP = 38
A3_BOTTOM = 26
A3_CONTENT_W = round(A3_W - 2 * A3_MARGIN_X, 2)  # ~1154.55 pt
A3_BODY_H = round(A3_H - A3_TOP - A3_BOTTOM, 2)   # ~777.89 pt
A3_COL_W = round(A3_CONTENT_W / 5.0, 2)           # ~230.91 pt
DIAG_A3_W = 216

# 5 Curated Print-Ready Readability Themes
THEMES = {
    "classic-bw": {
        "label": "Classic Pure Black & White",
        "desc": "Pure black ink on white paper — zero color toner waste, ideal for laser printing.",
        "primary": HexColor("#000000"),
        "accent": HexColor("#000000"),
        "text": HexColor("#000000"),
        "muted": HexColor("#333333"),
        "callout_bg": HexColor("#FFFFFF"),
        "zebra_bg": HexColor("#FFFFFF"),
        "border": HexColor("#000000"),
        "banner_text": HexColor("#FFFFFF"),
        "th_bg": HexColor("#FFFFFF"),
        "th_text": HexColor("#000000"),
    },
    "academic-navy": {
        "label": "Academic Navy & Slate",
        "desc": "Deep Navy (#1A365D) + Steel Blue accents — crisp IEEE/textbook clarity.",
        "primary": HexColor("#1A365D"),
        "accent": HexColor("#2B6CB0"),
        "text": HexColor("#111827"),
        "muted": HexColor("#4A5568"),
        "callout_bg": HexColor("#F1F5F9"),
        "zebra_bg": HexColor("#F8FAFC"),
        "border": HexColor("#CBD5E0"),
        "banner_text": HexColor("#FFFFFF"),
        "th_bg": HexColor("#1A365D"),
        "th_text": HexColor("#FFFFFF"),
    },
    "solarized-paper": {
        "label": "Solarized Light Paper",
        "desc": "Warm cream (#FDF6E3) highlights + Deep Cyan-Slate (#073642) — zero screen glare.",
        "primary": HexColor("#073642"),
        "accent": HexColor("#268BD2"),
        "text": HexColor("#1F2D33"),
        "muted": HexColor("#586E75"),
        "callout_bg": HexColor("#FDF6E3"),
        "zebra_bg": HexColor("#FAF4E4"),
        "border": HexColor("#D3CBB8"),
        "banner_text": HexColor("#FDF6E3"),
        "th_bg": HexColor("#073642"),
        "th_text": HexColor("#FDF6E3"),
    },
    "nord-frost": {
        "label": "Nord Frost Minimal",
        "desc": "Arctic Polar Slate (#2E3440) + Frost Blue (#5E81AC) — calm modern technical docs.",
        "primary": HexColor("#2E3440"),
        "accent": HexColor("#5E81AC"),
        "text": HexColor("#2E3440"),
        "muted": HexColor("#4C566A"),
        "callout_bg": HexColor("#ECEFF4"),
        "zebra_bg": HexColor("#F4F6FA"),
        "border": HexColor("#C8D0DF"),
        "banner_text": HexColor("#FFFFFF"),
        "th_bg": HexColor("#2E3440"),
        "th_text": HexColor("#ECEFF4"),
    },
    "emerald-scholar": {
        "label": "Emerald Scholar",
        "desc": "Forest Emerald (#0B5334 / #0E6B43) + Soft Mint (#EAF7F0) — crisp high contrast.",
        "primary": HexColor("#0B5334"),
        "accent": HexColor("#0E6B43"),
        "text": HexColor("#1F2937"),
        "muted": HexColor("#374151"),
        "callout_bg": HexColor("#EAF7F0"),
        "zebra_bg": HexColor("#F6FAF8"),
        "border": HexColor("#B5DEC7"),
        "banner_text": HexColor("#FFFFFF"),
        "th_bg": HexColor("#0B5334"),
        "th_text": HexColor("#FFFFFF"),
    },
}

# Backwards-compatible aliases
NAVY = THEMES["academic-navy"]["primary"]
BLUE = THEMES["academic-navy"]["accent"]
SLATE = THEMES["academic-navy"]["text"]
MUTED = THEMES["academic-navy"]["muted"]
LIGHT_BG = THEMES["academic-navy"]["callout_bg"]
ZEBRA_BG = THEMES["academic-navy"]["zebra_bg"]
BORDER_GRAY = THEMES["academic-navy"]["border"]
CALLOUT_BG = THEMES["academic-navy"]["callout_bg"]


def get_theme(name: str = "academic-navy") -> dict:
    key = (name or "academic-navy").strip().lower()
    if key not in THEMES:
        raise ValueError(f"Unknown theme '{name}'. Choose from: {', '.join(THEMES)}")
    return THEMES[key]


def register_unicode_fonts():
    """
    Register Arial / Segoe UI / DejaVuSans TTF across Windows, macOS, and Linux
    so arrows (→), math (≈, ≤, ≥, ×), and Greek (μ) render cleanly without glyph boxes.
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
# VERSION 1 CANVAS, DYNAMIC TWO-PASS TOC, AND THEMED STYLES
# ==============================================================================

class MasterCanvas(canvas.Canvas):
    """Two-pass canvas printing running header (page 2+) and footer for Version 1."""

    header_left = "SPPU EXAMINATION MASTER STUDY GUIDE"
    header_right = "SYLLABUS-ALIGNED PRIORITY & REVISION"
    footer_left = "Primary Authority: Official Syllabus | Priority + Answers + Revision"
    theme_name = "academic-navy"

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
        th = get_theme(self.theme_name)
        self.saveState()
        if self._pageNumber > 1:
            self.setFont(FONT_BOLD, 8.5)
            self.setFillColor(th["primary"])
            self.drawString(V1_MARGIN_X, 815, self.header_left)
            self.setFont(FONT_REG, 8.5)
            self.setFillColor(th["muted"])
            self.drawRightString(595.27 - V1_MARGIN_X, 815, self.header_right)
            self.setStrokeColor(th["border"])
            self.setLineWidth(0.75)
            self.line(V1_MARGIN_X, 809, 595.27 - V1_MARGIN_X, 809)

            self.line(V1_MARGIN_X, 29, 595.27 - V1_MARGIN_X, 29)
            self.setFont(FONT_REG, 8.5)
            self.setFillColor(th["muted"])
            self.drawString(V1_MARGIN_X, 18, self.footer_left)
            self.setFont(FONT_BOLD, 9)
            self.setFillColor(th["primary"])
            self.drawRightString(595.27 - V1_MARGIN_X, 18, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


class MasterDocTemplate(SimpleDocTemplate):
    """Two-pass SimpleDocTemplate supporting automatic TableOfContents updates."""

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
    th = styles.get("_theme", get_theme("academic-navy"))
    toc = TableOfContents()
    toc.dotsMinLevel = 1
    toc.levelStyles = [
        ParagraphStyle(
            "TOC_L0", fontName=FONT_BOLD, fontSize=11, leading=15,
            leftIndent=0, firstLineIndent=0, spaceBefore=5, spaceAfter=2, textColor=th["primary"],
        ),
        ParagraphStyle(
            "TOC_L1", fontName=FONT_REG, fontSize=10, leading=13,
            leftIndent=14, firstLineIndent=0, spaceBefore=1, spaceAfter=1, textColor=th["text"],
        ),
    ]
    return toc


def get_master_styles(theme: str = "academic-navy"):
    th = get_theme(theme)
    base = getSampleStyleSheet()["Normal"]
    return {
        "_theme": th,
        "CoverTitle": ParagraphStyle(
            "V1_CoverTitle", parent=base, fontName=FONT_BOLD, fontSize=18, leading=22,
            alignment=1, textColor=th["primary"], spaceAfter=4,
        ),
        "CoverSub": ParagraphStyle(
            "V1_CoverSub", parent=base, fontName=FONT_BOLD, fontSize=13, leading=17,
            alignment=1, textColor=th["accent"], spaceAfter=4,
        ),
        "CoverMeta": ParagraphStyle(
            "V1_CoverMeta", parent=base, fontName=FONT_REG, fontSize=10.5, leading=14,
            alignment=1, textColor=th["muted"], spaceAfter=6,
        ),
        "UnitH1": ParagraphStyle(
            "V1_UnitH1", parent=base, fontName=FONT_BOLD, fontSize=14, leading=17,
            textColor=th["primary"], spaceBefore=6, spaceAfter=4, keepWithNext=True,
        ),
        "H2": ParagraphStyle(
            "V1_H2", parent=base, fontName=FONT_BOLD, fontSize=12.5, leading=15.5,
            textColor=th["primary"], spaceBefore=5, spaceAfter=3, keepWithNext=True,
        ),
        "QHeading": ParagraphStyle(
            "V1_QHeading", parent=base, fontName=FONT_BOLD, fontSize=12, leading=15,
            textColor=th["primary"], spaceBefore=4, spaceAfter=2, keepWithNext=True,
        ),
        "QMeta": ParagraphStyle(
            "V1_QMeta", parent=base, fontName=FONT_ITAL, fontSize=10, leading=13,
            textColor=th["muted"], spaceAfter=3, keepWithNext=True,
        ),
        "SubH": ParagraphStyle(
            "V1_SubH", parent=base, fontName=FONT_BOLD, fontSize=11, leading=14,
            textColor=th["accent"], spaceBefore=3, spaceAfter=1.5, keepWithNext=True,
        ),
        "Body": ParagraphStyle(
            "V1_Body", parent=base, fontName=FONT_REG, fontSize=11, leading=14.2,
            textColor=th["text"], spaceAfter=2.5,
        ),
        "Bullet": ParagraphStyle(
            "V1_Bullet", parent=base, fontName=FONT_REG, fontSize=11, leading=14,
            leftIndent=14, firstLineIndent=-9, textColor=th["text"], spaceAfter=2,
        ),
        "Code": ParagraphStyle(
            "V1_Code", parent=base, fontName="Courier", fontSize=9.5, leading=12,
            leftIndent=12, textColor=th["text"], spaceAfter=2,
        ),
        "Caption": ParagraphStyle(
            "V1_Caption", parent=base, fontName=FONT_BOLD, fontSize=10.5, leading=13,
            alignment=1, textColor=th["muted"], spaceBefore=1.5, spaceAfter=4,
        ),
        "TH": ParagraphStyle(
            "V1_TH", parent=base, fontName=FONT_BOLD, fontSize=9.8, leading=12.2,
            textColor=th["th_text"],
        ),
        "TD": ParagraphStyle(
            "V1_TD", parent=base, fontName=FONT_REG, fontSize=9.8, leading=12.2,
            textColor=th["text"],
        ),
        "TDBold": ParagraphStyle(
            "V1_TDBold", parent=base, fontName=FONT_BOLD, fontSize=9.8, leading=12.2,
            textColor=th["text"],
        ),
    }


def prio_badge(level: str, bw: bool = False) -> str:
    """Print-safe text priority tag (no emoji glyph boxes)."""
    if bw:
        return f"<b>\u2022 {level.upper()}</b>"
    mapping = {
        "VERY HIGH": ("#991B1B", "VERY HIGH"),
        "HIGH": ("#B45309", "HIGH"),
        "MODERATE": ("#854D0E", "MODERATE"),
        "LOW": ("#166534", "LOW"),
    }
    hex_col, label = mapping.get(level.upper(), ("#1A365D", level))
    return f'<font color="{hex_col}"><b>\u2022 {label}</b></font>'


def make_callout_box(title: str, body_html: str, styles, width: float = V1_WIDTH) -> Table:
    th = styles.get("_theme", get_theme("academic-navy"))
    content = p(f"<b>{title}</b><br/>{body_html}", styles["Body"])
    tbl = Table([[content]], colWidths=[width])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), th["callout_bg"]),
        ("BOX", (0, 0), (-1, -1), 0.75, th["border"]),
        ("LINEBEFORE", (0, 0), (0, -1), 3.0, th["primary"]),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    return tbl


def make_styled_table(rows, col_widths, styles, has_header=True, target_w=V1_WIDTH) -> Table:
    th = styles.get("_theme", get_theme("academic-navy"))
    total_w = sum(col_widths)
    scaled_w = [w * (target_w / total_w) for w in col_widths] if abs(total_w - target_w) > 0.5 else col_widths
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
        ("BOX", (0, 0), (-1, -1), 0.8, th["primary"]),
        ("INNERGRID", (0, 0), (-1, -1), 0.45, th["border"]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    if has_header:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), th["th_bg"]))
        if th["th_bg"] == colors.white:
            cmds.append(("LINEBELOW", (0, 0), (-1, 0), 1.0, th["primary"]))
        if len(wrapped) > 1 and th["zebra_bg"] != colors.white:
            cmds.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, th["zebra_bg"]]))
    t.setStyle(TableStyle(cmds))
    return t


def add_master_unit_header(story, unit_title: str, toc_key: str, styles, syllabus_note: str = ""):
    th = styles.get("_theme", get_theme("academic-navy"))
    story.append(Spacer(1, 5))
    story.append(HRFlowable(width="100%", thickness=1.5, color=th["primary"], spaceBefore=2, spaceAfter=2))
    h = p(unit_title, styles["UnitH1"])
    h._toc_level = 0
    h._toc_key = toc_key
    h._toc_text = unit_title
    story.append(h)
    if syllabus_note:
        story.append(p(syllabus_note, styles["QMeta"]))
    story.append(HRFlowable(width="100%", thickness=0.6, color=th["border"], spaceBefore=1, spaceAfter=4))


def add_master_question_header(story, q_num: str, q_text: str, priority: str, prob_pct: str,
                               marks: str, pyq_ref: str, styles):
    th = styles.get("_theme", get_theme("academic-navy"))
    is_bw = th["primary"] == colors.black and th["callout_bg"] == colors.white
    story.append(CondPageBreak(90))
    q_title = f"{q_num}. {q_text}"
    h = p(q_title, styles["QHeading"])
    h._toc_level = 1
    h._toc_key = q_num
    h._toc_text = f"{q_num}. {q_text}  [{priority} - {prob_pct}]"
    meta = p(
        f"Priority: {prio_badge(priority, bw=is_bw)} ({prob_pct})  |  Format: <b>{marks}</b>  |  PYQ Trend: {pyq_ref}",
        styles["QMeta"],
    )
    story.append(KeepTogether([
        HRFlowable(width="100%", thickness=0.5, color=th["border"], spaceBefore=4, spaceAfter=2),
        h,
        meta,
    ]))


# ==============================================================================
# VERSION 2 FORMAT A: COMPACT A4 PRINTABLE EXAM-READY BOOKLET
# ==============================================================================

class CompactCanvas(canvas.Canvas):
    """Minimal two-pass canvas for V2 Format A: zero top headers, minimal page footer only."""

    theme_name = "classic-bw"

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
        th = get_theme(self.theme_name)
        self.saveState()
        self.setFont(FONT_REG, 9.5)
        self.setFillColor(th["muted"])
        self.setStrokeColor(th["primary"])
        self.setLineWidth(0.5)
        self.line(V2_MARGIN_X, 25, 595.27 - V2_MARGIN_X, 25)
        self.drawRightString(595.27 - V2_MARGIN_X, 14, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


def get_compact_styles(theme: str = "classic-bw"):
    """Returns 11pt body, 12pt question, 14pt unit, 10.5pt table styles in chosen theme."""
    th = get_theme(theme)
    base = getSampleStyleSheet()["Normal"]
    return {
        "_theme": th,
        "UnitH1": ParagraphStyle(
            "V2_UnitH1", parent=base, fontName=FONT_BOLD, fontSize=14, leading=17,
            spaceBefore=4, spaceAfter=4, keepWithNext=True, textColor=th["primary"],
        ),
        "QHeading": ParagraphStyle(
            "V2_QHeading", parent=base, fontName=FONT_BOLD, fontSize=12, leading=15,
            spaceBefore=3, spaceAfter=2, keepWithNext=True, textColor=th["primary"],
        ),
        "SubH": ParagraphStyle(
            "V2_SubH", parent=base, fontName=FONT_BOLD, fontSize=11, leading=13.5,
            spaceBefore=3, spaceAfter=1.5, keepWithNext=True, textColor=th["accent"],
        ),
        "Body": ParagraphStyle(
            "V2_Body", parent=base, fontName=FONT_REG, fontSize=11, leading=13.5,
            spaceAfter=2, textColor=th["text"],
        ),
        "Bullet": ParagraphStyle(
            "V2_Bullet", parent=base, fontName=FONT_REG, fontSize=11, leading=13.5,
            leftIndent=14, firstLineIndent=-9, spaceAfter=1.5, textColor=th["text"],
        ),
        "Code": ParagraphStyle(
            "V2_Code", parent=base, fontName="Courier", fontSize=10, leading=12.5,
            leftIndent=12, spaceAfter=1.5, textColor=th["text"],
        ),
        "Caption": ParagraphStyle(
            "V2_Caption", parent=base, fontName=FONT_BOLD, fontSize=11, leading=13.5,
            alignment=1, spaceBefore=1.5, spaceAfter=3, textColor=th["muted"],
        ),
        "TH": ParagraphStyle(
            "V2_TH", parent=base, fontName=FONT_BOLD, fontSize=10.5, leading=12.5,
            textColor=th["th_text"],
        ),
        "TD": ParagraphStyle(
            "V2_TD", parent=base, fontName=FONT_REG, fontSize=10.5, leading=12.5,
            textColor=th["text"],
        ),
        "TDBold": ParagraphStyle(
            "V2_TDBold", parent=base, fontName=FONT_BOLD, fontSize=10.5, leading=12.5,
            textColor=th["text"],
        ),
    }


def make_bw_table(rows, col_widths, styles, has_header=True) -> Table:
    """Renders compact A4 V2 tables using the active theme (pure B&W when theme='classic-bw')."""
    return make_styled_table(rows, col_widths, styles, has_header=has_header, target_w=V2_WIDTH)


def add_compact_unit_header(story, unit_title: str, styles):
    """Pure unit name banner (no syllabus notes or extra tags)."""
    th = styles.get("_theme", get_theme("classic-bw"))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1.5, color=th["primary"], spaceBefore=2, spaceAfter=2))
    story.append(p(unit_title, styles["UnitH1"]))
    story.append(HRFlowable(width="100%", thickness=0.6, color=th["border"], spaceBefore=1, spaceAfter=4))


def add_compact_question_header(story, q_num: str, q_text: str, styles):
    """Question heading only (no priority/probability/marks metadata)."""
    th = styles.get("_theme", get_theme("classic-bw"))
    story.append(CondPageBreak(85))
    story.append(KeepTogether([
        HRFlowable(width="100%", thickness=0.5, color=th["border"], spaceBefore=4, spaceAfter=2),
        p(f"{q_num}. {q_text}", styles["QHeading"]),
    ]))


# ==============================================================================
# VERSION 2 FORMAT B: A3 LANDSCAPE 5-COLUMN REVISION SHEET
# ==============================================================================

class A3SheetCanvas(canvas.Canvas):
    """Two-pass canvas rendering Unit Sheet banner top and footer bottom on A3 Landscape."""

    theme_name = "classic-bw"
    right_banner = "Format: A3 Landscape | 5-Column Revision Sheet"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []
        self._cur_left = "REVISION SHEET"
        self._cur_footer = "Exam Revision Notes"

    def set_sheet_meta(self, header_left: str, footer_left: str):
        self._cur_left = header_left
        self._cur_footer = footer_left

    def showPage(self):
        self._saved_page_states.append((dict(self.__dict__), self._cur_left, self._cur_footer))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state, h_left, f_left in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total, h_left, f_left)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages, h_left, f_left):
        th = get_theme(self.theme_name)
        self.saveState()
        # Top banner
        self.setFont(FONT_BOLD, 11.5)
        self.setFillColor(th["primary"])
        self.drawString(A3_MARGIN_X, A3_H - 24, h_left)
        self.setFont(FONT_REG, 8.5)
        self.setFillColor(th["muted"])
        self.drawRightString(A3_W - A3_MARGIN_X, A3_H - 24, self.right_banner)
        self.setStrokeColor(th["primary"])
        self.setLineWidth(1.1)
        self.line(A3_MARGIN_X, A3_H - 30, A3_W - A3_MARGIN_X, A3_H - 30)

        # Bottom footer
        self.setStrokeColor(th["border"])
        self.setLineWidth(0.6)
        self.line(A3_MARGIN_X, 22, A3_W - A3_MARGIN_X, 22)
        self.setFont(FONT_REG, 8)
        self.setFillColor(th["muted"])
        self.drawString(A3_MARGIN_X, 11, f_left)
        self.setFont(FONT_BOLD, 8.5)
        self.setFillColor(th["primary"])
        self.drawRightString(A3_W - A3_MARGIN_X, 11, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


class _SheetMetaFlowable(Flowable):
    """Zero-height flowable setting top/bottom header strings for the current A3 sheet."""

    def __init__(self, header_left: str, footer_left: str):
        super().__init__()
        self.header_left = header_left
        self.footer_left = footer_left
        self.width = 0
        self.height = 0

    def draw(self):
        if hasattr(self.canv, "set_sheet_meta"):
            self.canv.set_sheet_meta(self.header_left, self.footer_left)


def get_a3_sheet_styles(theme: str = "classic-bw"):
    """Compact high-density typography calibrated for 220pt A3 5-column cards."""
    th = get_theme(theme)
    base = getSampleStyleSheet()["Normal"]
    return {
        "_theme": th,
        "QHeading": ParagraphStyle(
            "A3_QHeading", parent=base, fontName=FONT_BOLD, fontSize=9.5, leading=11.2,
            textColor=th["primary"], spaceAfter=1.5,
        ),
        "QMeta": ParagraphStyle(
            "A3_QMeta", parent=base, fontName=FONT_BOLD, fontSize=7.8, leading=9.5,
            textColor=th["accent"], spaceAfter=2,
        ),
        "SubH": ParagraphStyle(
            "A3_SubH", parent=base, fontName=FONT_BOLD, fontSize=8.0, leading=9.6,
            textColor=th["primary"], spaceBefore=2, spaceAfter=1,
        ),
        "Body": ParagraphStyle(
            "A3_Body", parent=base, fontName=FONT_REG, fontSize=7.6, leading=9.3,
            textColor=th["text"], spaceAfter=1.5,
        ),
        "Bullet": ParagraphStyle(
            "A3_Bullet", parent=base, fontName=FONT_REG, fontSize=7.6, leading=9.2,
            leftIndent=8, firstLineIndent=-6, textColor=th["text"], spaceAfter=1,
        ),
        "BoxText": ParagraphStyle(
            "A3_BoxText", parent=base, fontName=FONT_BOLD, fontSize=7.3, leading=8.9,
            textColor=th["text"],
        ),
        "Caption": ParagraphStyle(
            "A3_Caption", parent=base, fontName=FONT_BOLD, fontSize=7.6, leading=9.2,
            alignment=1, textColor=th["muted"], spaceBefore=1, spaceAfter=2,
        ),
        "TH": ParagraphStyle(
            "A3_TH", parent=base, fontName=FONT_BOLD, fontSize=7.0, leading=8.4,
            textColor=th["th_text"],
        ),
        "TD": ParagraphStyle(
            "A3_TD", parent=base, fontName=FONT_REG, fontSize=7.0, leading=8.4,
            textColor=th["text"],
        ),
        "TDBold": ParagraphStyle(
            "A3_TDBold", parent=base, fontName=FONT_BOLD, fontSize=7.0, leading=8.4,
            textColor=th["text"],
        ),
    }


def make_a3_highlight_box(html_text: str, styles, col_inner_w: float = DIAG_A3_W) -> Table:
    th = styles.get("_theme", get_theme("classic-bw"))
    tbl = Table([[p(html_text, styles["BoxText"])]], colWidths=[col_inner_w])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), th["callout_bg"]),
        ("BOX", (0, 0), (-1, -1), 0.65, th["primary"]),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return tbl


def make_a3_table(rows, col_widths, styles, has_header=True, target_w=DIAG_A3_W) -> Table:
    return make_styled_table(rows, col_widths, styles, has_header=has_header, target_w=target_w)


def _flatten_column_flowables(col_items):
    """Unpack KeepTogether blocks inside Table cells (ReportLab KeepTogether lacks .canv in Table)."""
    flat = []
    for item in col_items:
        if isinstance(item, KeepTogether):
            flat.extend(_flatten_column_flowables(item._content))
        else:
            flat.append(item)
    return flat


def add_a3_5col_sheet(story, header_left: str, footer_left: str, columns: list, styles):
    """
    Append one complete A3 Landscape 5-column sheet (up to 5 question flowable lists).
    Verifies total column height <= A3_BODY_H to prevent silent bottom clipping.
    """
    assert 1 <= len(columns) <= 5, f"Expected 1..5 columns per sheet, got {len(columns)}"
    cleaned = [_flatten_column_flowables(c) for c in columns]
    padded = cleaned + [[Spacer(1, 1)]] * (5 - len(cleaned))
    th = styles.get("_theme", get_theme("classic-bw"))
    tbl = Table([padded], colWidths=[A3_COL_W] * 5)
    tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("LINEAFTER", (0, 0), (3, 0), 0.5, th["border"]),
    ]))
    _, actual_h = tbl.wrap(A3_CONTENT_W, A3_BODY_H * 2)
    if actual_h > A3_BODY_H:
        raise ValueError(
            f"A3 5-col sheet '{header_left}' overflowed vertically: {actual_h:.1f}pt > {A3_BODY_H:.1f}pt. "
            "Trim bullet lines or table padding in the tallest column."
        )
    story.append(_SheetMetaFlowable(header_left, footer_left))
    story.append(tbl)


# ==============================================================================
# SHARED VECTOR DIAGRAM PRIMITIVES & VALIDATION
# ==============================================================================

DIAG_W = 530


def diag_canvas(h: float, width: float = DIAG_W, border_color=colors.black) -> Drawing:
    d = Drawing(width, h)
    d.add(Rect(1, 1, width - 2, h - 2, fillColor=colors.white, strokeColor=border_color, strokeWidth=0.8))
    return d


def diag_box(d: Drawing, x: float, y: float, w: float, h: float, lines, bold=True, stroke=1.0,
             fs=11, fill=colors.white, stroke_color=colors.black):
    d.add(Rect(x, y, w, h, fillColor=fill, strokeColor=stroke_color, strokeWidth=stroke))
    fn = FONT_BOLD if bold else FONT_REG
    if isinstance(lines, str):
        lines = [lines]
    n = len(lines)
    line_gap = max(fs + 2.0, 10.0)
    start_y = y + (h / 2.0) + ((n - 1) * line_gap / 2.0) - (fs * 0.35)
    for i, txt in enumerate(lines):
        d.add(String(x + w / 2.0, start_y - i * line_gap, txt, fontName=fn, fontSize=fs,
                     textAnchor="middle", fillColor=colors.black))


def diag_diamond(d: Drawing, cx: float, cy: float, rx: float, ry: float, lines, fs=11,
                 fill=colors.white, stroke_color=colors.black):
    pts = [cx, cy + ry, cx + rx, cy, cx, cy - ry, cx - rx, cy]
    d.add(Polygon(pts, fillColor=fill, strokeColor=stroke_color, strokeWidth=1.0))
    if isinstance(lines, str):
        lines = [lines]
    n = len(lines)
    line_gap = max(fs + 2.0, 10.0)
    start_y = cy + ((n - 1) * line_gap / 2.0) - (fs * 0.35)
    for i, txt in enumerate(lines):
        d.add(String(cx, start_y - i * line_gap, txt, fontName=FONT_BOLD, fontSize=fs,
                     textAnchor="middle", fillColor=colors.black))


def diag_lbl(d: Drawing, x: float, y: float, txt: str, bold=False, anchor="middle", fs=11, color=colors.black):
    fn = FONT_BOLD if bold else FONT_REG
    d.add(String(x, y, txt, fontName=fn, fontSize=fs, textAnchor=anchor, fillColor=color))


def diag_arrow(d: Drawing, x1: float, y1: float, x2: float, y2: float, sw=1.1, both=False, color=colors.black):
    d.add(Line(x1, y1, x2, y2, strokeColor=color, strokeWidth=sw))
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    if L < 1e-3:
        return
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    ah, aw = 5.5 if sw < 1.0 else 6.0, 2.8 if sw < 1.0 else 3.2
    d.add(Polygon([x2, y2, x2 - ah * ux + aw * px, y2 - ah * uy + aw * py,
                   x2 - ah * ux - aw * px, y2 - ah * uy - aw * py],
                  fillColor=color, strokeColor=color, strokeWidth=0.4))
    if both:
        d.add(Polygon([x1, y1, x1 + ah * ux + aw * px, y1 + ah * uy + aw * py,
                       x1 + ah * ux - aw * px, y1 + ah * uy - aw * py],
                      fillColor=color, strokeColor=color, strokeWidth=0.4))


def _walk_drawing_strings(node):
    if isinstance(node, String):
        yield node
    elif hasattr(node, "contents"):
        for child in node.contents:
            yield from _walk_drawing_strings(child)


def add_diagram(story, drawing_fn, caption_text: str, styles, fig_prefix: str = "Figure:",
                min_fs: float = 11.0, max_fs: float = 12.0, keep_together: bool = True):
    """
    Embeds a ReportLab vector drawing after validating label font sizes.
    A4 V1 / V2 Format A enforce 11-12 pt labels; A3 5-col Format B uses min_fs=7.5.
    """
    d = drawing_fn()
    for node in _walk_drawing_strings(d):
        fs = getattr(node, "fontSize", 0)
        assert min_fs <= fs <= max_fs, (
            f"Diagram label '{node.text}' has fontSize={fs}, must be {min_fs}-{max_fs} pt!"
        )
    story.append(Spacer(1, 2.5))
    cap = p(f"{fig_prefix} {caption_text}".strip(), styles["Caption"])
    if keep_together:
        story.append(KeepTogether([d, cap]))
    else:
        story.extend([d, cap])
