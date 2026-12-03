"""Design system for the Verdia Django course deck."""
import math
import re

from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# ---------------------------------------------------------------------------
# Palette (matches static/css/style.css)
# ---------------------------------------------------------------------------
INK = RGBColor(0x1D, 0x1D, 0x1B)
PAPER = RGBColor(0xF7, 0xF5, 0xF0)
SAND = RGBColor(0xE9, 0xE2, 0xD6)
SAGE = RGBColor(0xE3, 0xEA, 0xDF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0x6F, 0x6A, 0x62)
LINE = RGBColor(0xD9, 0xD2, 0xC6)
AMBER = RGBColor(0xFF, 0xC1, 0x07)
AMBER_TXT = RGBColor(0x6B, 0x4E, 0x00)
AMBER_BG = RGBColor(0xFF, 0xF3, 0xCD)
GREEN = RGBColor(0x19, 0x87, 0x54)
GREEN_BG = RGBColor(0xE4, 0xF1, 0xE8)
RED = RGBColor(0xDC, 0x35, 0x45)
RED_BG = RGBColor(0xF8, 0xE3, 0xE1)
BLUE = RGBColor(0x2F, 0x5D, 0x8A)
BLUE_BG = RGBColor(0xE6, 0xEE, 0xF6)

CODE_BG = RGBColor(0x1D, 0x1D, 0x1B)
CODE_TEXT = RGBColor(0xF7, 0xF5, 0xF0)
CODE_COMMENT = RGBColor(0xA8, 0xA2, 0x9A)
CODE_STRING = RGBColor(0xB7, 0xD8, 0xB0)
CODE_KEYWORD = RGBColor(0xF2, 0xC1, 0x4E)
CODE_DECORATOR = RGBColor(0xE8, 0xB4, 0xB8)
CODE_NUMBER = RGBColor(0xC9, 0xC2, 0xB6)
CODE_DIM = RGBColor(0xC9, 0xC2, 0xB6)

BODY = "Segoe UI"
MONO = "Cascadia Code"
MONO_FALLBACK = "Consolas"

PY_KEYWORDS = {
    "False", "None", "True", "and", "as", "assert", "async", "await", "break",
    "class", "continue", "def", "del", "elif", "else", "except", "finally",
    "for", "from", "global", "if", "import", "in", "is", "lambda", "nonlocal",
    "not", "or", "pass", "raise", "return", "try", "while", "with", "yield",
}


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------
def slide_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def rect(slide, x, y, w, h, fill=WHITE, line=None, radius=0.08, line_w=1.0):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    try:
        shape.adjustments[0] = radius
    except Exception:
        pass
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    shape.shadow.inherit = False
    return shape


def text(slide, x, y, w, h, value="", size=18, color=INK, bold=False,
         font=BODY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         italic=False, spacing=1.0, space_after=0, wrap=True):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = wrap
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = str(value).split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line
        f = run.font
        f.name = font
        f.size = Pt(size)
        f.bold = bold
        f.italic = italic
        f.color.rgb = color
    return box


def fit_size(value, width_in, height_in, max_size=18, min_size=9,
             char_width=0.50, line_factor=1.22):
    size = max_size
    while size > min_size:
        cpl = max(8, int(width_in * 72 / (char_width * size)))
        lines = 0
        for paragraph in str(value).split("\n"):
            lines += max(1, math.ceil(len(paragraph) / cpl))
        needed = lines * size * line_factor / 72
        if needed <= height_in:
            return size
        size -= 0.5
    return min_size


def notes(slide, value):
    slide.notes_slide.notes_text_frame.text = value


def header(slide, module, title, subtitle=None, dark=False):
    fg = PAPER if dark else INK
    sec = SAND if dark else MUTED
    text(slide, 0.65, 0.36, 10.5, 0.28, module.upper(), size=10.5,
         color=sec, bold=True, font=BODY)
    text(slide, 0.65, 0.64, 12.0, 0.72, title, size=27, color=fg, bold=True,
         font=BODY, spacing=0.95)
    if subtitle:
        text(slide, 0.65, 1.32, 12.0, 0.34, subtitle, size=12.5,
             color=SAND if dark else MUTED, font=BODY)
        rule_y = 1.72
    else:
        rule_y = 1.40
    if not dark:
        line = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, Inches(0.65), Inches(rule_y),
            Inches(12.68), Inches(rule_y)
        )
        line.line.color.rgb = LINE
        line.line.width = Pt(0.75)
    return rule_y + 0.16


def footer(slide, module, page, dark=False):
    fg = SAND if dark else MUTED
    if not dark:
        line = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, Inches(0.65), Inches(7.10),
            Inches(12.68), Inches(7.10)
        )
        line.line.color.rgb = LINE
        line.line.width = Pt(0.5)
    text(slide, 0.65, 7.18, 6.0, 0.22, "Verdia Django Course", size=9,
         color=fg, font=BODY)
    text(slide, 9.2, 7.18, 3.48, 0.22,
         f"{module}   ·   {page:02d}", size=9, color=fg, font=BODY,
         align=PP_ALIGN.RIGHT)


def new(prs, bg=PAPER):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    slide_bg(s, bg)
    return s


# ---------------------------------------------------------------------------
# Rich content blocks
# ---------------------------------------------------------------------------
def bullets(slide, x, y, w, h, items, size=16, color=INK, gap=7,
            bullet_color=None, spacing=1.06):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    first = True
    for item in items:
        level = 0
        value = item
        if isinstance(item, tuple):
            value, level = item
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.level = level
        p.line_spacing = spacing
        p.space_after = Pt(gap if level == 0 else max(2, gap - 3))
        if level == 0:
            mark = "▪  "
            run = p.add_run()
            run.text = mark
            run.font.name = BODY
            run.font.size = Pt(size * 0.72)
            run.font.color.rgb = bullet_color or AMBER
            run.font.bold = True
        else:
            run = p.add_run()
            run.text = "        –  "
            run.font.name = BODY
            run.font.size = Pt(size * 0.85)
            run.font.color.rgb = MUTED
        run2 = p.add_run()
        run2.text = str(value)
        run2.font.name = BODY
        run2.font.size = Pt(size if level == 0 else size - 1.5)
        run2.font.color.rgb = color if level == 0 else MUTED
    return box


def callout(slide, x, y, w, h, label, value, tone="sage"):
    tones = {
        "sage": (SAGE, GREEN if False else INK),
        "amber": (AMBER_BG, AMBER_TXT),
        "red": (RED_BG, RED),
        "ink": (INK, PAPER),
        "white": (WHITE, INK),
    }
    fill, fg = tones.get(tone, tones["sage"])
    bar = AMBER if tone == "amber" else (RED if tone == "red" else (SAND if tone == "ink" else GREEN))
    rect(slide, x, y, w, h, fill=fill, line=None, radius=0.10)
    rect(slide, x, y, 0.07, h, fill=bar, line=None, radius=0.5)
    text(slide, x + 0.22, y + 0.12, w - 0.34, 0.22, label.upper(), size=8.5,
         color=fg, bold=True)
    size = fit_size(value, w - 0.34, h - 0.40, max_size=11.0, min_size=8,
                    char_width=0.50, line_factor=1.18)
    text(slide, x + 0.22, y + 0.36, w - 0.34, h - 0.44, value, size=size,
         color=fg, font=BODY, spacing=1.05)


def card(slide, x, y, w, h, kicker, title, body, accent=INK, body_size=None):
    rect(slide, x, y, w, h, fill=WHITE, line=LINE, radius=0.09)
    rect(slide, x + 0.22, y + 0.24, 0.30, 0.06, fill=accent, line=None, radius=0.5)
    text(slide, x + 0.22, y + 0.40, w - 0.44, 0.22, kicker.upper(), size=8.5,
         color=MUTED, bold=True)
    text(slide, x + 0.22, y + 0.66, w - 0.44, 0.62, title, size=16.5,
         color=INK, bold=True, spacing=0.95)
    size = body_size or fit_size(body, w - 0.44, h - 1.45, max_size=11.5,
                                 min_size=8.5, char_width=0.48, line_factor=1.18)
    text(slide, x + 0.22, y + 1.28, w - 0.44, h - 1.40, body, size=size,
         color=MUTED, spacing=1.06)


def code_box(slide, code, x, y, w, h, lang="python", size=None, filename=None):
    rect(slide, x, y, w, h, fill=CODE_BG, line=None, radius=0.045)
    top = y + 0.14
    if filename:
        text(slide, x + 0.22, y + 0.12, w - 0.44, 0.22, filename, size=8.5,
             color=CODE_DIM, font=MONO_FALLBACK)
        top = y + 0.38
    lines = code.rstrip("\n").split("\n")
    if size is None:
        avail_h = h - (top - y) - 0.14
        max_len = max((len(line) for line in lines), default=1)
        size_h = avail_h * 72 / (max(1, len(lines)) * 1.22)
        size_w = (w - 0.40) * 72 / (max(10, max_len) * 0.55)
        size = max(7.5, min(13.0, size_h, size_w))
    box = slide.shapes.add_textbox(
        Inches(x + 0.20), Inches(top), Inches(w - 0.36), Inches(h - (top - y) - 0.10)
    )
    tf = box.text_frame
    tf.word_wrap = False
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.0
        p.space_after = Pt(0)
        add_highlighted(p, line, lang, size)
    return size


def add_highlighted(paragraph, line, lang, size):
    if lang == "html":
        parts = re.split(r"(\{%.*?%\}|\{\{.*?\}\})", line)
        for part in parts:
            if not part:
                continue
            run = paragraph.add_run()
            run.text = part
            run.font.name = MONO_FALLBACK
            run.font.size = Pt(size)
            if part.startswith("{%") or part.startswith("{{"):
                run.font.color.rgb = CODE_KEYWORD
            elif part.lstrip().startswith("#") or part.lstrip().startswith("<!--"):
                run.font.color.rgb = CODE_COMMENT
            else:
                run.font.color.rgb = CODE_TEXT
        return

    if lang in ("bash", "text"):
        idx = line.find("#")
        if idx >= 0:
            before, after = line[:idx], line[idx:]
            if before:
                r = paragraph.add_run()
                r.text = before
                r.font.name = MONO_FALLBACK
                r.font.size = Pt(size)
                r.font.color.rgb = CODE_TEXT
            r = paragraph.add_run()
            r.text = after
            r.font.name = MONO_FALLBACK
            r.font.size = Pt(size)
            r.font.color.rgb = CODE_COMMENT
        else:
            r = paragraph.add_run()
            r.text = line if line else " "
            r.font.name = MONO_FALLBACK
            r.font.size = Pt(size)
            r.font.color.rgb = CODE_TEXT
        return

    tokens = re.split(
        r"(#.*$|\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'|@\w+|\b\d+(?:\.\d+)?\b)",
        line,
    )
    for token in tokens:
        if not token:
            continue
        run = paragraph.add_run()
        run.text = token
        run.font.name = MONO_FALLBACK
        run.font.size = Pt(size)
        if token.startswith("#"):
            run.font.color.rgb = CODE_COMMENT
        elif token.startswith("@") and not token.startswith("@"):
            run.font.color.rgb = CODE_DECORATOR
        elif token.startswith("@"):
            run.font.color.rgb = CODE_DECORATOR
        elif token.startswith("\"") or token.startswith("'"):
            run.font.color.rgb = CODE_STRING
        elif token in PY_KEYWORDS:
            run.font.color.rgb = CODE_KEYWORD
        elif re.fullmatch(r"\d+(?:\.\d+)?", token):
            run.font.color.rgb = CODE_NUMBER
        else:
            run.font.color.rgb = CODE_TEXT


# ---------------------------------------------------------------------------
# Slide templates
# ---------------------------------------------------------------------------
def cover(prs):
    s = new(prs, PAPER)
    rect(s, 8.15, 0, 5.2, 7.5, fill=SAND, line=None, radius=0.0)
    rect(s, 9.35, 0.55, 3.45, 3.9, fill=WHITE, line=LINE, radius=0.10)
    rect(s, 9.35, 0.55, 3.45, 0.34, fill=INK, line=None, radius=0.10)
    for i, c in enumerate((RED, AMBER, GREEN)):
        e = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.52 + i * 0.18),
                               Inches(0.64), Inches(0.11), Inches(0.11))
        e.fill.solid()
        e.fill.fore_color.rgb = c
        e.line.fill.background()
    text(s, 9.55, 1.05, 3.05, 0.28, "127.0.0.1:8000", size=9, color=MUTED,
         font=MONO_FALLBACK)
    text(s, 9.55, 1.55, 3.05, 0.22, "VERDIA", size=10, color=MUTED, bold=True)
    text(s, 9.55, 1.95, 3.05, 1.5, "Thoughtful things\nfor everyday life.",
         size=24, color=INK, bold=True, spacing=0.95)
    rect(s, 9.55, 3.62, 1.15, 0.32, fill=AMBER, line=None, radius=0.5)
    text(s, 9.62, 3.67, 1.0, 0.22, "SHOP NOW", size=7.5, color=INK, bold=True)

    text(s, 0.75, 0.85, 6.6, 0.26, "30-DAY INTERN COURSE  ·  DJANGO 6", size=10,
         color=MUTED, bold=True)
    text(s, 0.72, 1.35, 7.2, 1.9, "VERDIA", size=64, color=INK, bold=True,
         spacing=1.0)
    text(s, 0.75, 2.55, 6.9, 1.6,
         "Build a real ecommerce store\nfrom scratch, step by step.",
         size=29, color=INK, bold=True, spacing=1.02)
    text(s, 0.78, 4.25, 6.3, 1.0,
         "One Django project · one app · PostgreSQL · Bootstrap 5\n"
         "Every folder, every file, every line explained.",
         size=13.5, color=MUTED, spacing=1.25)
    rect(s, 0.78, 5.62, 2.2, 0.42, fill=INK, line=None, radius=0.5)
    text(s, 0.98, 5.70, 1.9, 0.24, "OPEN YOUR EDITOR", size=9.5, color=PAPER, bold=True)
    text(s, 0.78, 6.55, 8.0, 0.3, "Instructor deck  ·  150+ slides  ·  speaker notes included",
         size=9.5, color=MUTED)
    notes(s, "Welcome. Over the next 30 days we will build a complete ecommerce "
             "website called Verdia. It is a single-vendor shop: the admin owns "
             "the store and adds the products. By the end, you will have a shop "
             "with a catalogue, accounts, a cart, checkout, orders and a staff "
             "dashboard. Ask the class: what is the difference between a website "
             "you visit and the code that runs it?")
    return s


def section(prs, number, title, promise, days, module):
    s = new(prs, INK)
    text(s, 8.7, 0.55, 4.2, 2.8, number, size=150, color=RGBColor(0x3A, 0x39, 0x34),
         bold=True, align=PP_ALIGN.RIGHT)
    text(s, 0.72, 0.80, 5.0, 0.3, f"MODULE {number}", size=11, color=SAND, bold=True)
    text(s, 0.72, 1.30, 7.3, 1.4, title, size=40, color=PAPER, bold=True,
         spacing=0.95)
    text(s, 0.75, 2.95, 6.9, 1.2, promise, size=16, color=SAND, spacing=1.15)
    rect(s, 0.75, 4.55, 1.85, 0.38, fill=SAND, line=None, radius=0.5)
    text(s, 0.95, 4.62, 1.6, 0.22, days.upper(), size=8.5, color=INK, bold=True)
    rect(s, 0.75, 5.35, 4.0, 0.02, fill=RGBColor(0x3A, 0x39, 0x34), line=None)
    text(s, 0.75, 5.55, 7.0, 0.5, "What you will build in this module:", size=11,
         color=SAND, bold=True)
    notes(s, f"Module {number}: {title}. {promise} We will move slowly, run the "
             f"code after every step, and check the browser before continuing. "
             f"Ask the class to predict what the next step will change on screen.")
    return s


def bullets_slide(prs, module, title, items, subtitle=None, kicker=None,
                  tone="white", note=None):
    s = new(prs)
    y = header(s, module, title, subtitle)
    if tone == "ink":
        rect(s, 0.65, y, 12.03, 6.85 - y, fill=INK, line=None, radius=0.06)
        bullets(s, 1.0, y + 0.35, 11.3, 6.85 - y - 0.55, items, size=17,
                color=PAPER, bullet_color=AMBER)
    else:
        bullets(s, 0.72, y + 0.10, 11.9, 6.85 - y - 0.15, items, size=17,
                color=INK)
    footer(s, module, len(prs.slides), dark=(tone == "ink"))
    if note:
        notes(s, note)
    return s


def code_slide(prs, module, title, filename, code, explain, why=None,
               mistake=None, lang="python", note=None, size=None):
    s = new(prs)
    y = header(s, module, title)
    code_box(s, code, 0.65, y, 7.25, 6.85 - y, lang=lang, size=size,
             filename=filename)
    rx, rw = 8.18, 4.50
    ry = y
    if why:
        callout(s, rx, ry, rw, 1.02, "Why it matters", why, tone="sage")
        ry += 1.16
    bottom = (6.85 - 1.06) if mistake else (6.85 - 0.05)
    bullets(s, rx, ry + 0.04, rw, max(1.8, bottom - ry - 0.04), explain,
            size=(12.2 if len(explain) <= 5 else 11.0), gap=5)
    if mistake:
        callout(s, rx, 6.85 - 0.98, rw, 0.98, "Common mistake", mistake, tone="red")
    footer(s, module, len(prs.slides))
    if note:
        notes(s, note)
    return s


def full_code_slide(prs, module, title, filename, code, lang="python",
                    note=None, subtitle=None, size=None):
    s = new(prs)
    y = header(s, module, title, subtitle)
    code_box(s, code, 0.65, y, 12.03, 6.85 - y, lang=lang, size=size,
             filename=filename)
    footer(s, module, len(prs.slides))
    if note:
        notes(s, note)
    return s


def cards_slide(prs, module, title, cards, subtitle=None, cols=3, note=None,
                kicker=None):
    s = new(prs)
    y = header(s, module, title, subtitle)
    n = len(cards)
    cols = min(cols, n)
    rows = math.ceil(n / cols)
    gap = 0.22
    total_w = 12.03
    cw = (total_w - gap * (cols - 1)) / cols
    avail_h = 6.85 - y
    ch = (avail_h - gap * (rows - 1)) / rows
    for i, (k, t, b) in enumerate(cards):
        r, c = divmod(i, cols)
        card(s, 0.65 + c * (cw + gap), y + r * (ch + gap), cw, ch, k, t, b,
             accent=(AMBER if i % 3 == 0 else (GREEN if i % 3 == 1 else BLUE)))
    footer(s, module, len(prs.slides))
    if note:
        notes(s, note)
    return s


def table_slide(prs, module, title, columns, rows, widths=None, subtitle=None,
                note=None, size=11.5, mono_cols=()):
    s = new(prs)
    y = header(s, module, title, subtitle)
    nrows = len(rows) + 1
    ncols = len(columns)
    total_w = 12.03
    if widths is None:
        widths = [total_w / ncols] * ncols
    scale = total_w / sum(widths)
    widths = [w * scale for w in widths]
    row_h = min(0.52, (6.85 - y) / nrows)
    tbl_shape = s.shapes.add_table(nrows, ncols, Inches(0.65), Inches(y),
                                   Inches(total_w), Inches(row_h * nrows))
    table = tbl_shape.table
    for i, w in enumerate(widths):
        table.columns[i].width = Inches(w)
    for r in range(nrows):
        table.rows[r].height = Inches(row_h)
    for c, value in enumerate(columns):
        cell = table.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = INK
        cell.margin_left = Inches(0.10)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = str(value)
        run.font.name = BODY
        run.font.size = Pt(size)
        run.font.bold = True
        run.font.color.rgb = PAPER
    for r, row in enumerate(rows, start=1):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r % 2 else PAPER
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = str(value)
            run.font.name = MONO_FALLBACK if c in mono_cols else BODY
            run.font.size = Pt(size - (0.8 if c in mono_cols else 0.5))
            run.font.color.rgb = INK
    footer(s, module, len(prs.slides))
    if note:
        notes(s, note)
    return s


def screenshot_slide(prs, module, title, url, caption, checks, note=None):
    s = new(prs)
    y = header(s, module, title)
    w, h = 8.25, 5.15
    rect(s, 0.65, y + 0.05, w, h, fill=WHITE, line=LINE, radius=0.035)
    rect(s, 0.65, y + 0.05, w, 0.38, fill=SAND, line=None, radius=0.09)
    for i, c in enumerate((RED, AMBER, GREEN)):
        e = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.83 + i * 0.20),
                               Inches(y + 0.18), Inches(0.12), Inches(0.12))
        e.fill.solid()
        e.fill.fore_color.rgb = c
        e.line.fill.background()
    rect(s, 1.50, y + 0.13, 7.05, 0.24, fill=WHITE, line=None, radius=0.5)
    text(s, 1.62, y + 0.17, 6.8, 0.20, url, size=8.5, color=MUTED,
         font=MONO_FALLBACK)
    rect(s, 0.85, y + 0.58, w - 0.40, h - 0.80, fill=PAPER, line=LINE, radius=0.02)
    text(s, 0.95, y + 0.73, w - 0.60, 0.30, "PASTE SCREENSHOT HERE", size=10,
         color=MUTED, bold=True, align=PP_ALIGN.CENTER)
    text(s, 0.95, y + 1.10, w - 0.60, 0.30, caption, size=9.5, color=MUTED,
         align=PP_ALIGN.CENTER)
    check_x = 9.15
    text(s, check_x, y + 0.05, 3.5, 0.25, "CHECK IN THE BROWSER", size=9,
         color=MUTED, bold=True)
    bullets(s, check_x, y + 0.38, 3.55, 4.4, checks, size=12, gap=7)
    footer(s, module, len(prs.slides))
    if note:
        notes(s, note)
    return s


def two_col_cards(prs, module, title, left, right, subtitle=None, note=None):
    s = new(prs)
    y = header(s, module, title, subtitle)
    w = 5.85
    for i, (kicker, heading, body) in enumerate((left, right)):
        x = 0.65 + i * (w + 0.33)
        rect(s, x, y, w, 6.85 - y, fill=WHITE, line=LINE, radius=0.06)
        rect(s, x + 0.28, y + 0.26, 0.40, 0.06,
             fill=(GREEN if i == 0 else BLUE), line=None, radius=0.5)
        text(s, x + 0.28, y + 0.42, w - 0.56, 0.24, kicker.upper(), size=8.5,
             color=MUTED, bold=True)
        text(s, x + 0.28, y + 0.70, w - 0.56, 0.55, heading, size=19,
             color=INK, bold=True)
        bullets(s, x + 0.28, y + 1.35, w - 0.56, 6.85 - y - 1.55, body,
                size=13, gap=6)
    footer(s, module, len(prs.slides))
    if note:
        notes(s, note)
    return s


# ---------------------------------------------------------------------------
# Diagrams
# ---------------------------------------------------------------------------
def arrow(slide, x1, y1, x2, y2, color=MUTED, width=1.5):
    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    ln = conn.line._get_or_add_ln()
    tail = ln.makeelement(
        "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd",
        {"type": "triangle", "w": "med", "len": "med"},
    )
    ln.append(tail)
    return conn


def flow(slide, steps, y, height=1.15, start_x=0.65, width=12.03, color=INK):
    n = len(steps)
    gap = 0.30
    bw = (width - gap * (n - 1)) / n
    for i, (title, sub) in enumerate(steps):
        x = start_x + i * (bw + gap)
        rect(slide, x, y, bw, height, fill=WHITE, line=LINE, radius=0.10)
        rect(slide, x, y, bw, 0.07, fill=color, line=None, radius=0.5)
        text(slide, x + 0.15, y + 0.20, bw - 0.30, 0.30, title, size=12.5,
             color=INK, bold=True, align=PP_ALIGN.CENTER)
        text(slide, x + 0.15, y + 0.56, bw - 0.30, height - 0.64, sub, size=9.5,
             color=MUTED, align=PP_ALIGN.CENTER, spacing=1.05)
        if i < n - 1:
            ax = x + bw + 0.05
            arr = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW, Inches(ax), Inches(y + height / 2 - 0.09),
                Inches(gap - 0.10), Inches(0.18)
            )
            arr.fill.solid()
            arr.fill.fore_color.rgb = AMBER
            arr.line.fill.background()


def stat_row(slide, y, stats, x=0.65, width=12.03):
    n = len(stats)
    gap = 0.22
    w = (width - gap * (n - 1)) / n
    for i, (value, label) in enumerate(stats):
        bx = x + i * (w + gap)
        rect(slide, bx, y, w, 1.15, fill=WHITE, line=LINE, radius=0.08)
        text(slide, bx + 0.20, y + 0.16, w - 0.40, 0.44, value, size=24,
             color=INK, bold=True)
        text(slide, bx + 0.20, y + 0.64, w - 0.40, 0.40, label, size=9.5,
             color=MUTED, spacing=1.0)
