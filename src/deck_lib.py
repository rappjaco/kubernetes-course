"""Layout and drawing helpers for the Kubernetes course deck.

Design goals:
- 16:9, Arial (metric-compatible with Liberation Sans so LibreOffice previews
  match PowerPoint layout), Consolas for code.
- Consistent chrome: thin left accent bar, eyebrow kicker, 30pt title, footer.
- Small vocabulary of diagram primitives so slides feel like one deck.
"""
import copy
import re

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

# ---------------------------------------------------------------- palette --
INK       = RGBColor(0x0F, 0x17, 0x2A)   # near-black navy
INK2      = RGBColor(0x1E, 0x29, 0x3B)
MUTED     = RGBColor(0x64, 0x74, 0x8B)
FAINT     = RGBColor(0x94, 0xA3, 0xB8)
LINE      = RGBColor(0xE2, 0xE8, 0xF0)
SOFT      = RGBColor(0xF8, 0xFA, 0xFC)
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
ACCENT    = RGBColor(0x32, 0x6C, 0xE5)   # Kubernetes blue
ACCENT_DK = RGBColor(0x1D, 0x4E, 0xD8)
ACCENT_LT = RGBColor(0xBF, 0xD3, 0xFF)
TEAL      = RGBColor(0x0D, 0x94, 0x88)
TEAL_LT   = RGBColor(0xCC, 0xF2, 0xEC)
AMBER     = RGBColor(0xD9, 0x77, 0x06)
AMBER_LT  = RGBColor(0xFD, 0xF0, 0xD5)
PURPLE    = RGBColor(0x7C, 0x3A, 0xED)
PURPLE_LT = RGBColor(0xED, 0xE4, 0xFB)
ROSE      = RGBColor(0xE1, 0x1D, 0x48)
ROSE_LT   = RGBColor(0xFC, 0xE7, 0xEC)
SLATE     = RGBColor(0x47, 0x55, 0x69)
CODE_FG   = RGBColor(0xE2, 0xE8, 0xF0)

FONT = "Arial"
MONO = "Consolas"

SW, SH = 13.333, 7.5

DEFAULT_FOOTER = "Kubernetes, From the Ground Up  \u00b7  Module 1"

TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")


class Deck:
    """Holds the presentation and a 1-based slide counter."""

    def __init__(self, footer_label=DEFAULT_FOOTER):
        self.prs = Presentation()
        self.prs.slide_width = Inches(SW)
        self.prs.slide_height = Inches(SH)
        self.count = 0
        self.footer_label = footer_label

    def blank(self):
        self.count += 1
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        return slide, self.count

    def save(self, path):
        self.prs.save(path)


# ------------------------------------------------------------- primitives --

def rect(slide, x, y, w, h, fill=None, line=None, line_w=1.0,
         shape=MSO_SHAPE.RECTANGLE, radius=None):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if radius is not None:
        try:
            sp.adjustments[0] = radius
        except (IndexError, ValueError):
            pass
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w)
    sp.shadow.inherit = False
    return sp


def set_alpha(shape, pct):
    """pct = opacity 0-100."""
    alpha = int(pct * 1000)  # OOXML: 100000 = 100%
    solid = shape.fill._xPr.find(qn("a:solidFill"))
    if solid is None:
        return
    clr = solid.find(qn("a:srgbClr"))
    if clr is None:
        return
    a = clr.makeelement(qn("a:alpha"), {"val": str(alpha)})
    clr.append(a)


def _runs(paragraph, content, size, color, bold=False, font=FONT,
          spc=None, base_italic=False):
    """Add text to a paragraph, parsing **bold** and `code` spans."""
    for tok in TOKEN.split(content):
        if not tok:
            continue
        is_bold = bold
        run_font = font
        text = tok
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            is_bold = True
            text = tok[2:-2]
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            run_font = MONO
            text = tok[1:-1]
        r = paragraph.add_run()
        r.text = text
        r.font.name = run_font
        r.font.size = Pt(size)
        r.font.bold = is_bold
        r.font.italic = base_italic
        r.font.color.rgb = color
        if spc is not None:
            r.font._rPr.set("spc", str(int(spc)))


def text(slide, x, y, w, h, content, size=18, bold=False, color=INK,
         font=FONT, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
         line_spacing=None, italic=False, spc=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line_txt in enumerate(content.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line_spacing:
            p.line_spacing = line_spacing
        _runs(p, line_txt, size, color, bold=bold, font=font, spc=spc,
              base_italic=italic)
    return tb


def shape_text(sp, content, size=16, bold=False, color=WHITE, font=FONT,
               align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
               margins=(0.08, 0.04, 0.08, 0.04), line_spacing=1.0):
    tf = sp.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    l, t, r, b = margins
    tf.margin_left = Inches(l)
    tf.margin_top = Inches(t)
    tf.margin_right = Inches(r)
    tf.margin_bottom = Inches(b)
    for i, line_txt in enumerate(content.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        _runs(p, line_txt, size, color, bold=bold, font=font)


def _bullet_props(p, char, indent_in, font_name=FONT):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(int(Inches(indent_in))))
    pPr.set("indent", str(int(-Inches(indent_in))))
    for tag in ("a:buNone", "a:buChar", "a:buAutoNum", "a:buFont"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    pPr.append(pPr.makeelement(qn("a:buFont"), {"typeface": font_name}))
    pPr.append(pPr.makeelement(qn("a:buChar"), {"char": char}))


def bullets(slide, x, y, w, h, items, size=18, color=INK, gap=9,
            sub_size=None, sub_color=None, line_spacing=1.05):
    """items: str, or (level, str). Level 1 = sub-bullet."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    sub_size = sub_size or max(size - 3, 11)
    sub_color = sub_color or MUTED
    first = True
    for item in items:
        if isinstance(item, tuple):
            level, content = item
        else:
            level, content = 0, item
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.line_spacing = line_spacing
        p.space_after = Pt(gap if level == 0 else max(gap - 3, 2))
        if level == 0:
            _bullet_props(p, "\u2022", 0.27)
            _runs(p, content, size, color)
        else:
            _bullet_props(p, "\u2013", 0.55)
            _runs(p, content, sub_size, sub_color)
    return tb


def code_block(slide, x, y, w, h, code, size=13, label=None):
    rect(slide, x, y, w, h, fill=INK, shape=MSO_SHAPE.ROUNDED_RECTANGLE,
         radius=0.035)
    if label:
        text(slide, x + 0.24, y + 0.14, w - 0.4, 0.24, label, size=9.5,
             color=FAINT, font=MONO)
        ty = y + 0.40
    else:
        ty = y + 0.20
    tb = slide.shapes.add_textbox(Inches(x + 0.24), Inches(ty),
                                  Inches(w - 0.42), Inches(h - (ty - y) - 0.12))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line_txt in enumerate(code.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.08
        stripped = line_txt.strip()
        if stripped.startswith("#"):
            color = MUTED
        elif stripped.startswith("$ "):
            color = ACCENT_LT
        else:
            color = CODE_FG
        r = p.add_run()
        r.text = line_txt if line_txt else " "
        r.font.name = MONO
        r.font.size = Pt(size)
        r.font.color.rgb = color
    return tb


# ----------------------------------------------------------------- chrome --

def _footer(slide, idx, dark=False, label=DEFAULT_FOOTER):
    color = FAINT if not dark else RGBColor(0x64, 0x74, 0x8B)
    rect(slide, 0.55, 7.16, SW - 1.1, 0.008,
         fill=LINE if not dark else RGBColor(0x1E, 0x29, 0x3B))
    text(slide, 0.55, 7.24, 9.5, 0.22,
         label,
         size=8.5, color=color)
    text(slide, SW - 1.25, 7.24, 0.7, 0.22, str(idx), size=8.5,
         color=color, align=PP_ALIGN.RIGHT)


def _title_size(title):
    if len(title) <= 50:
        return 30
    if len(title) <= 64:
        return 27
    return 24


def content(deck, kicker, title, title_size=None):
    slide, idx = deck.blank()
    rect(slide, 0, 0, 0.16, SH, fill=ACCENT)
    text(slide, 0.55, 0.38, 11.5, 0.26, kicker.upper(), size=10,
         bold=True, color=ACCENT, spc=140)
    text(slide, 0.55, 0.64, 12.25, 0.95, title,
         size=title_size or _title_size(title), bold=True, color=INK,
         line_spacing=0.98)
    _footer(slide, idx, label=deck.footer_label)
    return slide


def add_notes(slide, body):
    if body:
        slide.notes_slide.notes_text_frame.text = body


def title_slide(deck, eyebrow, title, subtitle, meta):
    slide, _ = deck.blank()
    rect(slide, 0, 0, SW, SH, fill=INK)
    # decorative ring motif (helm) bottom-right
    ring = rect(slide, SW - 4.4, SH - 3.2, 4.2, 4.2, line=ACCENT, line_w=2.0,
                shape=MSO_SHAPE.OVAL)
    set_alpha_line(ring, 22)
    ring2 = rect(slide, SW - 3.3, SH - 2.1, 2.0, 2.0, line=ACCENT_LT,
                 line_w=1.2, shape=MSO_SHAPE.OVAL)
    set_alpha_line(ring2, 16)
    rect(slide, 0, 0, 0.22, SH, fill=ACCENT)
    text(slide, 0.85, 1.55, 10.0, 0.3, eyebrow.upper(), size=11, bold=True,
         color=ACCENT_LT, spc=180)
    text(slide, 0.85, 1.95, 11.0, 2.3, title, size=48, bold=True,
         color=WHITE, line_spacing=0.95)
    rect(slide, 0.88, 4.62, 0.9, 0.045, fill=ACCENT)
    text(slide, 0.85, 4.9, 10.5, 0.9, subtitle, size=19, color=ACCENT_LT,
         line_spacing=1.1)
    text(slide, 0.85, 6.55, 10.5, 0.4, meta, size=11, color=MUTED)
    return slide


def set_alpha_line(shape, pct):
    ln = shape.line._get_or_add_ln()
    solid = ln.find(qn("a:solidFill"))
    if solid is None:
        return
    clr = solid.find(qn("a:srgbClr"))
    if clr is None:
        return
    clr.append(clr.makeelement(qn("a:alpha"), {"val": str(int(pct * 1000))}))


def section_slide(deck, num, title, blurb, topics):
    slide, idx = deck.blank()
    rect(slide, 0, 0, SW, SH, fill=INK)
    rect(slide, 0, 0, 0.22, SH, fill=ACCENT)
    big = rect(slide, SW - 3.1, -1.2, 3.6, 3.6, line=ACCENT, line_w=1.6,
               shape=MSO_SHAPE.OVAL)
    set_alpha_line(big, 18)
    text(slide, 1.0, 1.35, 3.0, 1.9, num, size=104, bold=True, color=ACCENT,
         line_spacing=0.9)
    text(slide, 1.02, 3.35, 10.8, 1.1, title, size=42, bold=True,
         color=WHITE, line_spacing=0.98)
    text(slide, 1.05, 4.62, 10.0, 0.9, blurb, size=16.5, color=ACCENT_LT,
         line_spacing=1.12)
    y = 5.75
    x = 1.05
    for t in topics:
        w = 0.28 + len(t) * 0.088
        chip = rect(slide, x, y, w, 0.34, fill=RGBColor(0x1E, 0x29, 0x3B),
                    shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        shape_text(chip, t, size=10, color=ACCENT_LT)
        x += w + 0.18
    _footer(slide, idx, dark=True, label=deck.footer_label)
    return slide


def demo_slide(deck, num, minutes, title, exercise, steps, commands,
               label="DEMO BREAK"):
    """Dark break slide: pause teaching, run the exercise live.

    num: "01"; minutes: "10 MIN"; exercise: path to the matching file;
    steps: short list of what the instructor will do;
    commands: 3-5 short terminal lines shown in the right panel;
    label: "DEMO BREAK" (default) or "EXERCISE BREAK".
    """
    slide, idx = deck.blank()
    rect(slide, 0, 0, SW, SH, fill=INK)
    rect(slide, 0, 0, 0.22, SH, fill=ACCENT)
    ring = rect(slide, SW - 3.4, -1.4, 4.0, 4.0, line=ACCENT, line_w=1.6,
                shape=MSO_SHAPE.OVAL)
    set_alpha_line(ring, 18)

    text(slide, 0.85, 0.85, 11.0, 0.3,
         f"{label} {num}  \u00b7  {minutes}", size=10, bold=True,
         color=ACCENT_LT, spc=160)
    text(slide, 0.85, 1.25, 11.4, 1.0, title, size=36, bold=True,
         color=WHITE, line_spacing=0.98)
    text(slide, 0.87, 2.28, 11.0, 0.3, f"exercise: {exercise}",
         size=10.5, color=FAINT, font=MONO)
    bullets(slide, 0.9, 2.85, 6.7, 3.55, steps, size=14.5, color=WHITE,
            gap=8, sub_color=ACCENT_LT)

    rect(slide, 7.9, 2.8, 4.7, 3.5, fill=INK2,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
    text(slide, 8.15, 2.98, 4.2, 0.25, "ON THE TERMINAL", size=9,
         bold=True, color=ACCENT_LT, spc=130)
    text(slide, 8.15, 3.35, 4.2, 2.7, "\n".join(commands),
         size=9.5, color=CODE_FG, font=MONO, line_spacing=1.3)

    badge = rect(slide, 0.9, 6.55, 2.5, 0.4, fill=ACCENT,
                 shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    shape_text(badge, "PAUSE THE SLIDES", size=9, bold=True, color=WHITE)

    _footer(slide, idx, dark=True, label=deck.footer_label)
    return slide


# --------------------------------------------------------------- diagram ---

def card(slide, x, y, w, h, title, sub="", fill=SOFT, border=LINE,
         title_color=INK, sub_color=MUTED, title_size=15, sub_size=11,
         accent=None, top_bar=False):
    rect(slide, x, y, w, h, fill=fill, line=border, line_w=1.0,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    if accent and top_bar:
        rect(slide, x + 0.02, y + 0.02, w - 0.04, 0.07, fill=accent)
    if accent and not top_bar:
        rect(slide, x + 0.02, y + 0.02, 0.06, h - 0.04, fill=accent)
    has_sub = bool(sub)
    ty = y + (0.52 if not has_sub else 0.34)
    text(slide, x + 0.18, ty, w - 0.36, 0.5, title, size=title_size,
         bold=True, color=title_color, align=PP_ALIGN.CENTER,
         anchor=MSO_ANCHOR.MIDDLE)
    if has_sub:
        text(slide, x + 0.16, y + h * 0.52, w - 0.32, h * 0.42, sub,
             size=sub_size, color=sub_color, align=PP_ALIGN.CENTER,
             line_spacing=1.05)


def pill(slide, x, y, w, h, label, fill=SOFT, color=INK, size=11,
         border=None, bold=True):
    sp = rect(slide, x, y, w, h, fill=fill, line=border,
              shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    shape_text(sp, label, size=size, bold=bold, color=color)
    return sp


def arrow_right(slide, x, y, w, h=0.3, color=MUTED):
    sp = rect(slide, x, y, w, h, fill=color, shape=MSO_SHAPE.RIGHT_ARROW)
    try:
        sp.adjustments[0] = 0.42
        sp.adjustments[1] = 0.55
    except (IndexError, ValueError):
        pass
    return sp


def arrow_down(slide, x, y, w=0.3, h=0.4, color=MUTED):
    sp = rect(slide, x, y, w, h, fill=color, shape=MSO_SHAPE.DOWN_ARROW)
    try:
        sp.adjustments[0] = 0.42
        sp.adjustments[1] = 0.55
    except (IndexError, ValueError):
        pass
    return sp


def num_badge(slide, x, y, d, n, fill=ACCENT, color=WHITE, size=14):
    sp = rect(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    shape_text(sp, str(n), size=size, bold=True, color=color,
               margins=(0, 0, 0, 0))
    return sp


def timeline(slide, events, y_mid=3.75, x0=1.6, x1=11.75):
    """events: list of (year, label, sub). Alternating above/below."""
    rect(slide, x0, y_mid - 0.012, x1 - x0, 0.024, fill=LINE)
    n = len(events)
    step = (x1 - x0) / max(n - 1, 1)
    for i, (year, label, sub) in enumerate(events):
        cx = x0 + i * step
        rect(slide, cx - 0.075, y_mid - 0.075, 0.15, 0.15, fill=ACCENT,
             shape=MSO_SHAPE.OVAL)
        up = i % 2 == 0
        if up:
            if sub:
                text(slide, cx - 1.1, y_mid - 1.66, 2.2, 0.55, sub,
                     size=9.2, color=MUTED, align=PP_ALIGN.CENTER)
            text(slide, cx - 1.05, y_mid - 0.98, 2.1, 0.34, year, size=19,
                 bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
            text(slide, cx - 1.1, y_mid - 0.66, 2.2, 0.5, label, size=11.2,
                 bold=True, color=INK, align=PP_ALIGN.CENTER,
                 line_spacing=1.0)
        else:
            text(slide, cx - 1.05, y_mid + 0.2, 2.1, 0.34, year, size=19,
                 bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
            text(slide, cx - 1.1, y_mid + 0.52, 2.2, 0.5, label, size=11.2,
                 bold=True, color=INK, align=PP_ALIGN.CENTER,
                 line_spacing=1.0)
            if sub:
                text(slide, cx - 1.1, y_mid + 1.04, 2.2, 0.55, sub,
                     size=9.2, color=MUTED, align=PP_ALIGN.CENTER)


def table(slide, x, y, w, rows, col_widths, row_h=0.42, header_fill=INK,
          size=10.5, header_size=10, header_color=WHITE, first_col_bold=True):
    n_rows = len(rows)
    n_cols = len(rows[0])
    height = row_h * n_rows
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(x), Inches(y),
                                   Inches(w), Inches(height))
    tbl = shape.table
    tbl.first_row = True
    tbl.horz_banding = False
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)
    for ri, row in enumerate(rows):
        tbl.rows[ri].height = Inches(row_h)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = header_fill
            else:
                cell.fill.fore_color.rgb = WHITE if ri % 2 else SOFT
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            bold = (ri == 0) or (ci == 0 and first_col_bold)
            color = header_color if ri == 0 else INK
            _runs(p, val, header_size if ri == 0 else size, color, bold=bold)
    return tbl


def stmt(slide, text_content, y=2.35, size=34, width=11.2, sub=None,
         color=INK):
    text(slide, (SW - width) / 2, y, width, 1.6, text_content, size=size,
         bold=True, color=color, align=PP_ALIGN.CENTER, line_spacing=1.05)
    if sub:
        text(slide, (SW - width) / 2 + 0.4, y + 1.55, width - 0.8, 0.9, sub,
             size=15, color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.15)


# -------------------------------------------------------------- acronyms --

ACRONYMS = {
    "AKS": "Azure Kubernetes Service", "API": "application programming interface",
    "AWS": "Amazon Web Services", "CI": "continuous integration",
    "CLI": "command-line interface", "CNAME": "canonical name",
    "CNCF": "Cloud Native Computing Foundation",
    "CNI": "Container Network Interface", "CPU": "central processing unit",
    "CRD": "CustomResourceDefinition", "CRI": "Container Runtime Interface",
    "DNAT": "destination network address translation",
    "DNS": "Domain Name System", "eBPF": "extended Berkeley Packet Filter",
    "EKS": "Amazon Elastic Kubernetes Service",
    "FQDN": "fully qualified domain name", "GA": "General Availability",
    "GPU": "graphics processing unit", "SSD": "solid-state drive",
    "GID": "group ID", "GKE": "Google Kubernetes Engine",
    "gRPC": "gRPC Remote Procedure Calls", "HA": "high availability",
    "HTML": "HyperText Markup Language", "HTTP": "HyperText Transfer Protocol",
    "HTTPS": "HTTP Secure", "I/O": "input/output",
    "IP": "Internet Protocol", "IPC": "inter-process communication",
    "IPVS": "IP Virtual Server", "JSON": "JavaScript Object Notation",
    "KV": "key-value", "LB": "load balancer", "LTS": "Long Term Support",
    "LXC": "Linux Containers", "NAT": "network address translation",
    "OCI": "Open Container Initiative", "OIDC": "OpenID Connect",
    "OOM": "out of memory", "OS": "operating system",
    "PC": "personal computer", "PID": "process ID",
    "RBAC": "role-based access control", "REST": "Representational State Transfer",
    "RS": "ReplicaSet", "SIGKILL": "kill signal",
    "SIGTERM": "termination signal", "SSH": "Secure Shell",
    "TLS": "Transport Layer Security", "UID": "user ID",
    "URL": "Uniform Resource Locator", "UTS": "UNIX Time-sharing System",
    "VIP": "virtual IP address", "VM": "virtual machine",
    "VS": "Visual Studio", "WSL": "Windows Subsystem for Linux",
    "YAML": "YAML Ain't Markup Language",
}


def add_acronym_keys(deck):
    """Spell out each acronym on the first slide that shows it.

    The key sits beside the footer label, so it never moves slide content.
    Call once, after every slide has been built.
    """
    seen = set()
    for slide in deck.prs.slides:
        parts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                parts.append(shape.text_frame.text)
            elif shape.has_table:
                parts += [c.text for r in shape.table.rows for c in r.cells]
        shown = "\n".join(parts)
        found = []
        for name, full in ACRONYMS.items():
            if name in seen:
                continue
            match = re.search(rf"(?<![\w]){re.escape(name)}s?(?![\w])", shown)
            if not match:
                continue
            seen.add(name)
            if full.lower() not in shown.lower():
                found.append((match.start(), f"{name}: {full}"))
        if found:
            key = "  \u00b7  ".join(entry for _, entry in sorted(found))
            text(slide, 4.0, 7.18, 8.1, 0.3, key, size=8, color=MUTED,
                 align=PP_ALIGN.RIGHT, line_spacing=1.0)


def _acronym_pattern(name):
    return re.compile(rf"(?<![\w]){re.escape(name)}s?(?![\w])")


def _text_frames(slide):
    for shape in slide.shapes:
        if shape.has_text_frame:
            # the footer key is not a link target
            if shape.top is None or shape.top < Inches(7.15):
                yield shape.text_frame
        elif shape.has_table:
            for row in shape.table.rows:
                for cell in row.cells:
                    yield cell.text_frame


def _link_run(slide, run, start, end, target):
    """Make run.text[start:end] jump to the target slide, keeping its style."""
    full = run.text
    middle = run._r
    if start:
        before = copy.deepcopy(middle)
        before.text = full[:start]
        middle.addprevious(before)
    if full[end:]:
        after = copy.deepcopy(middle)
        after.text = full[end:]
        middle.addnext(after)
    middle.text = full[start:end]
    link = middle.get_or_add_rPr().add_hlinkClick(
        slide.part.relate_to(target.part, RT.SLIDE))
    link.set("action", "ppaction://hlinksldjump")
    # keep the text colour instead of the theme's hyperlink blue
    link.append(parse_xml(
        f'<a:extLst {nsdecls("a")}>'
        '<a:ext uri="{A12FA001-AC4F-418D-AE19-62706E023703}">'
        '<ahyp:hlinkClr xmlns:ahyp="http://schemas.microsoft.com/office/'
        'drawing/2018/hyperlinkcolor" val="tx"/></a:ext></a:extLst>'))


def _first_run(slide, name):
    pattern = _acronym_pattern(name)
    for frame in _text_frames(slide):
        for paragraph in frame.paragraphs:
            for run in paragraph.runs:
                match = pattern.search(run.text)
                if match and run.hyperlink.address is None:
                    return run, match
    return None


def add_acronym_appendix(deck, per_column=16):
    """Add appendix slides listing the deck's acronyms, and link to them.

    The first appearance of each acronym jumps to its appendix slide, which
    has a Back button. Call after add_acronym_keys().
    """
    slides = list(deck.prs.slides)
    first = {}
    for slide in slides:
        for name in ACRONYMS:
            if name not in first:
                found = _first_run(slide, name)
                if found:
                    first[name] = slide
    names = sorted(first, key=str.lower)
    per_slide = per_column * 2
    pages = [names[i:i + per_slide] for i in range(0, len(names), per_slide)]
    for number, page in enumerate(pages, 1):
        target = content(deck, "APPENDIX",
                         f"Acronyms ({number} of {len(pages)})")
        for i, name in enumerate(page):
            column, row = divmod(i, per_column)
            x, y = 0.55 + column * 6.2, 1.65 + row * 0.3
            text(target, x, y, 1.15, 0.28, name, size=12, bold=True)
            text(target, x + 1.2, y, 4.8, 0.28, ACRONYMS[name], size=12,
                 color=INK2)
        back = rect(target, 11.35, 6.62, 1.4, 0.42, fill=ACCENT,
                    shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
        shape_text(back, "\u2190 Back", size=11, bold=True)
        jump = back._element.nvSpPr.cNvPr.get_or_add_hlinkClick()
        jump.set(qn("r:id"), "")
        jump.set("action",
                 "ppaction://hlinkshowjump?jump=lastslideviewed")
        add_notes(target, "Reference only; there is no need to present this "
                          "slide. Clicking an acronym the first time it "
                          "appears in the deck jumps here. During the slide "
                          "show, the Back button returns to the slide you "
                          "came from. Students can also use these pages as a "
                          "glossary while they work through the exercises.")
        for name in page:
            # looked up again: earlier links split runs on the same slide
            run, match = _first_run(first[name], name)
            _link_run(first[name], run, match.start(), match.end(), target)


# -------------------------------------------------------------- projects --

# name: (what it is, project site)
PROJECTS = {
    "Docker Engine": ("Builds and runs containers on one machine",
                      "https://docs.docker.com/engine/"),
    "Docker Compose": ("Runs multi-container apps from one file",
                       "https://docs.docker.com/compose/"),
    "Kubernetes": ("Orchestrates containers across a cluster",
                   "https://kubernetes.io"),
    "containerd": ("Container runtime used by Docker and Kubernetes",
                   "https://containerd.io"),
    "CRI-O": ("Container runtime built for Kubernetes", "https://cri-o.io"),
    "runc": ("Low-level runtime that creates containers",
             "https://github.com/opencontainers/runc"),
    "Kata Containers": ("Runs containers inside lightweight VMs",
                        "https://katacontainers.io"),
    "gVisor": ("Sandboxes containers with a user-space kernel",
               "https://gvisor.dev"),
    "etcd": ("Key-value store holding cluster state", "https://etcd.io"),
    "CoreDNS": ("DNS server used inside clusters", "https://coredns.io"),
    "Helm": ("Package manager for Kubernetes", "https://helm.sh"),
    "kind": ("Runs Kubernetes nodes as Docker containers",
             "https://kind.sigs.k8s.io"),
    "k9s": ("Terminal interface for browsing a cluster", "https://k9scli.io"),
    "crictl": ("Command-line tool for inspecting CRI runtimes",
               "https://github.com/kubernetes-sigs/cri-tools"),
    "Calico": ("Pod networking and network policy",
               "https://www.tigera.io/project-calico/"),
    "Cilium": ("Kernel-level networking, security, and visibility",
               "https://cilium.io"),
    "Flannel": ("Simple overlay network for Pods",
                "https://github.com/flannel-io/flannel"),
    "CNCF": ("Cloud Native Computing Foundation, home of Kubernetes",
             "https://www.cncf.io"),
    "Open Container Initiative": ("Standards for images and runtimes",
                                  "https://opencontainers.org"),
}


def add_project_appendix(deck, names):
    """Add an appendix slide of projects, each linked to its site."""
    slide = content(deck, "APPENDIX", "Projects and tools")
    row_h = min(0.42, 5.0 / len(names))
    for i, name in enumerate(names):
        about, url = PROJECTS[name]
        y = 1.65 + i * row_h
        text(slide, 0.55, y, 2.3, 0.3, name, size=12, bold=True)
        text(slide, 2.95, y, 4.8, 0.3, about, size=12, color=INK2)
        link = text(slide, 7.9, y, 4.9, 0.3, url, size=11, color=ACCENT)
        link.text_frame.paragraphs[0].runs[0].hyperlink.address = url
    add_notes(slide, "Reference only; there is no need to present this slide. "
                     "These are the projects named in the module, with links "
                     "to their official sites. Point curious students here "
                     "after class. None of them needs to be installed beyond "
                     "what the exercises already ask for, and the links open "
                     "in a browser from the slide show.")
