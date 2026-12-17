"""Build a polished, conference-grade 10-slide PowerPoint presentation (16:9).
5 team members x 2 slides each (2 min per member = 10 min total).
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# Cohesive Academic Palette
NAVY = RGBColor(11, 17, 32)       # #0B1120 — deep hero & headers
SLATE = RGBColor(30, 41, 59)      # #1E293B — dark cards / titles
TEAL = RGBColor(13, 148, 136)     # #0D9488 — primary accent
TEAL_LT = RGBColor(204, 251, 241) # #CCFBF1 — soft teal tint
TEAL_DK = RGBColor(15, 118, 110)  # #0F766E — readable teal text
AMBER = RGBColor(217, 119, 6)     # #D97706 — Arabic / warning accent
AMBER_LT = RGBColor(254, 243, 199)
ROSE = RGBColor(190, 18, 60)      # #BE123C — regression highlight
BLUE = RGBColor(37, 99, 235)      # #2563EB — secondary accent
CANVAS = RGBColor(241, 245, 249)  # #F1F5F9 — soft slide background
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)  # #CBD5E1 — subtle card stroke
ROW_ALT = RGBColor(248, 250, 252)
BODY = RGBColor(51, 65, 85)       # #334155
MUTED = RGBColor(100, 116, 139)   # #64748B

FONT = "Inter"
MONO = "Consolas"

FIG_DIR = Path("results/figures")
OUT_PATH = Path("docs/Presentation.pptx")

SLIDE_W = 13.333
SLIDE_H = 7.5


def set_bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color, border_color=None, border_pt=0.75, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if rounded:
        sh.adjustments[0] = 0.04
    if border_color is not None:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def add_text(slide, x, y, w, h, text, size=14, bold=False, italic=False,
             color=BODY, align=PP_ALIGN.LEFT, font_name=FONT, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Pt(2)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb


def add_rich_bullets(slide, x, y, w, h, items, size=13.5, space_after=7, color=BODY, lead_color=NAVY):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = Pt(2)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        if isinstance(item, tuple):
            lead, rest = item
            r0 = p.add_run(); r0.text = "▪  "; r0.font.name = FONT; r0.font.size = Pt(size); r0.font.color.rgb = TEAL; r0.font.bold = True
            r1 = p.add_run(); r1.text = lead + " "; r1.font.name = FONT; r1.font.size = Pt(size); r1.font.color.rgb = lead_color; r1.font.bold = True
            r2 = p.add_run(); r2.text = rest; r2.font.name = FONT; r2.font.size = Pt(size); r2.font.color.rgb = color
        else:
            r0 = p.add_run(); r0.text = "▪  "; r0.font.name = FONT; r0.font.size = Pt(size); r0.font.color.rgb = TEAL; r0.font.bold = True
            r1 = p.add_run(); r1.text = item; r1.font.name = FONT; r1.font.size = Pt(size); r1.font.color.rgb = color
    return tb


def add_chrome(slide, section, title, speaker, num, total=10):
    """Consistent header + subtle footer for content slides."""
    set_bg(slide, CANVAS)
    # Top white header strip with navy bottom accent line
    add_rect(slide, 0, 0, SLIDE_W, 1.08, WHITE)
    add_rect(slide, 0, 1.08, SLIDE_W, 0.04, BORDER)
    add_rect(slide, 0, 1.08, 2.4, 0.04, TEAL)

    # Section kicker
    add_text(slide, 0.6, 0.16, 8.0, 0.25, section.upper(), size=9.5, bold=True, color=TEAL_DK)
    # Slide title
    add_text(slide, 0.6, 0.39, 10.2, 0.52, title, size=23, bold=True, color=NAVY)

    # Speaker pill top-right
    pill = add_rect(slide, 10.35, 0.34, 2.38, 0.40, CANVAS, border_color=BORDER, border_pt=0.75, rounded=True)
    pill.adjustments[0] = 0.45
    add_text(slide, 10.42, 0.38, 2.24, 0.32, speaker, size=10.5, bold=True, color=SLATE,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Footer
    add_rect(slide, 0.6, 7.06, SLIDE_W - 1.2, 0.015, BORDER)
    add_text(slide, 0.6, 7.12, 8.0, 0.28,
             "Topic #15  •  Bytes vs. Code Points in Arabic UTF-8  •  Algorithms Course Project",
             size=9, color=MUTED)
    add_text(slide, 11.4, 7.12, 1.33, 0.28, f"{num:02d} / {total:02d}",
             size=9.5, bold=True, color=SLATE, align=PP_ALIGN.RIGHT)


def add_framed_picture(slide, img_path, x, y, max_w, max_h, caption=None):
    """Place a PNG inside a crisp white card, preserving aspect ratio without overflow."""
    cap_h = 0.38 if caption else 0.0
    add_rect(slide, x, y, max_w, max_h, WHITE, border_color=BORDER, border_pt=0.75, rounded=True)
    pad = 0.14
    avail_w = max_w - 2 * pad
    avail_h = max_h - 2 * pad - cap_h

    with Image.open(img_path) as im:
        iw, ih = im.size
    aspect = iw / ih
    if avail_w / avail_h > aspect:
        ph = avail_h
        pw = ph * aspect
    else:
        pw = avail_w
        ph = pw / aspect

    px = x + (max_w - pw) / 2
    py = y + pad + (avail_h - ph) / 2
    slide.shapes.add_picture(str(img_path), Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))

    if caption:
        add_text(slide, x + 0.18, y + max_h - cap_h - 0.02, max_w - 0.36, cap_h,
                 caption, size=10, italic=True, color=MUTED, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)


def add_card(slide, x, y, w, h, accent_color=TEAL, top_bar=True):
    add_rect(slide, x, y, w, h, WHITE, border_color=BORDER, border_pt=0.75, rounded=True)
    if accent_color is not None:
        if top_bar:
            add_rect(slide, x + 0.02, y, w - 0.04, 0.07, accent_color)
        else:
            add_rect(slide, x, y + 0.02, 0.08, h - 0.04, accent_color)


def add_kpi(slide, x, y, w, h, value, label, sub="", accent=TEAL):
    add_card(slide, x, y, w, h, accent_color=accent, top_bar=False)
    add_text(slide, x + 0.24, y + 0.14, w - 0.36, 0.56, value, size=28, bold=True, color=accent)
    add_text(slide, x + 0.24, y + 0.68, w - 0.36, 0.32, label, size=12, bold=True, color=NAVY)
    if sub:
        add_text(slide, x + 0.24, y + 0.96, w - 0.36, h - 1.04, sub, size=10.5, color=MUTED)


def style_table(slide, x, y, w, h, headers, rows, col_widths=None, aligns=None, font_size=11):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    tbl = tbl_shape.table
    tbl.first_row = True
    if col_widths:
        for i, cw in enumerate(col_widths):
            tbl.columns[i].width = Inches(cw)

    for c, h_text in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = cell.margin_right = Inches(0.1)
        p = cell.text_frame.paragraphs[0]
        p.alignment = aligns[c] if aligns else PP_ALIGN.LEFT
        r = p.add_run(); r.text = h_text; r.font.name = FONT; r.font.size = Pt(font_size); r.font.bold = True; r.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        bg = WHITE if r_idx % 2 == 0 else ROW_ALT
        for c, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c)
            cell.fill.solid(); cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.1)
            p = cell.text_frame.paragraphs[0]
            p.alignment = aligns[c] if aligns else PP_ALIGN.LEFT
            bold = isinstance(val, tuple)
            txt = val[0] if bold else str(val)
            col = val[1] if (bold and len(val) > 1) else BODY
            rn = p.add_run(); rn.text = txt; rn.font.name = FONT; rn.font.size = Pt(font_size - 0.3)
            rn.font.bold = bold; rn.font.color.rgb = col
    return tbl_shape


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def generate_cover_bg(out_path: Path) -> Path:
    """Generate a crisp 1920x1080 deep-navy editorial gradient + subtle mesh background."""
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn = xx / w
    yn = yy / h

    # Base vertical/diagonal gradient: #060B17 -> #0F1D36
    r = 6 + (15 - 6) * (0.6 * xn + 0.4 * yn)
    g = 11 + (29 - 11) * (0.6 * xn + 0.4 * yn)
    b = 23 + (54 - 23) * (0.6 * xn + 0.4 * yn)

    # Soft radial teal glow (top-right)
    d1 = ((xn - 0.86) ** 2) / 0.14 + ((yn - 0.14) ** 2) / 0.22
    glow1 = np.exp(-d1)
    r += glow1 * 14
    g += glow1 * 115
    b += glow1 * 110

    # Soft radial blue/indigo glow (bottom-left)
    d2 = ((xn - 0.12) ** 2) / 0.18 + ((yn - 0.88) ** 2) / 0.24
    glow2 = np.exp(-d2)
    r += glow2 * 22
    g += glow2 * 52
    b += glow2 * 118

    # Faint subtle warm-amber glow (center-right mid)
    d3 = ((xn - 0.78) ** 2) / 0.08 + ((yn - 0.72) ** 2) / 0.14
    glow3 = np.exp(-d3)
    r += glow3 * 48
    g += glow3 * 28
    b += glow3 * 10

    rgb = np.stack([r, g, b], axis=-1)
    rgb = np.clip(rgb, 0, 255).astype(np.uint8)
    img = Image.fromarray(rgb, mode="RGB").convert("RGBA")

    # Subtle architectural dot-grid & diagonal accent lines
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for gx in range(0, w, 64):
        draw.line([(gx, 0), (gx, h)], fill=(148, 163, 184, 10), width=1)
    for gy in range(0, h, 64):
        draw.line([(0, gy), (w, gy)], fill=(148, 163, 184, 10), width=1)

    # Delicate geometric rings in top-right corner
    for rad, alpha in [(220, 28), (340, 20), (460, 13)]:
        cx, cy = int(w * 0.90), int(h * 0.12)
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=(45, 212, 191, alpha), width=2)

    # Delicate diagonal corner lines bottom-left
    for offset, alpha in [(0, 24), (28, 16), (56, 10)]:
        draw.line([(0, h - 180 + offset), (260 - offset, h)], fill=(56, 189, 248, alpha), width=2)

    # Soft vignette around edges for high text contrast
    vig = np.clip(1.0 - 0.35 * (((xn - 0.5) * 2) ** 2 + ((yn - 0.5) * 2) ** 2), 0.55, 1.0)
    out = Image.alpha_composite(img, overlay).convert("RGB")
    arr = np.array(out, dtype=np.float32) * vig[..., None]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    out.save(str(out_path), optimize=True)
    return out_path


def build():
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 — HERO TITLE (Nour El-Din Wael, 0:00–1:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    bg_path = generate_cover_bg(FIG_DIR / "slide1_bg.png")
    s.shapes.add_picture(str(bg_path), Inches(0), Inches(0), width=Inches(SLIDE_W), height=Inches(SLIDE_H))

    # Thin crisp top accent line
    add_rect(s, 0, 0, SLIDE_W, 0.09, TEAL)

    # Top centered pill badge
    badge = add_rect(s, 4.15, 0.72, 5.03, 0.42, RGBColor(15, 36, 54), border_color=TEAL, border_pt=1.0, rounded=True)
    badge.adjustments[0] = 0.5
    add_text(s, 4.15, 0.72, 5.03, 0.42, "ALGORITHMS COURSE PROJECT   •   TOPIC #15",
             size=10.5, bold=True, color=RGBColor(94, 234, 212),
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Centered Hero Title & Subtitle (Inter Bold with tight display tracking)
    t_box = add_text(s, 0.7, 1.40, 11.93, 0.95, "Bytes vs. Code Points in Arabic UTF-8",
                     size=42, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    t_box.text_frame.paragraphs[0].runs[0]._r.get_or_add_rPr().set("spc", "-100")
    add_text(s, 1.4, 2.32, 10.53, 0.50, "An Experimental Study of Exact String Matching Algorithms",
             size=20, color=RGBColor(203, 213, 225), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Short centered teal divider bar
    add_rect(s, 5.95, 2.98, 1.43, 0.06, TEAL, rounded=True)

    # Centered Research Question glass card
    add_rect(s, 1.55, 3.34, 10.23, 1.18, RGBColor(13, 24, 43), border_color=RGBColor(45, 212, 191), border_pt=0.9, rounded=True)
    add_text(s, 1.85, 3.47, 9.63, 0.26, "RESEARCH QUESTION",
             size=9.5, bold=True, color=RGBColor(94, 234, 212), align=PP_ALIGN.CENTER)
    add_text(s, 1.95, 3.74, 9.43, 0.66,
             "“Do KMP, Boyer–Moore–Horspool, and Aho–Corasick rank differently on Arabic UTF-8 text than on English, and does operating on raw bytes versus decoded Unicode code points matter?”",
             size=13.5, italic=True, color=RGBColor(241, 245, 249), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Team section header
    add_text(s, 0.6, 4.92, 12.13, 0.28, "PRESENTED BY",
             size=9.5, bold=True, color=RGBColor(148, 163, 184), align=PP_ALIGN.CENTER)

    # 5 evenly-spaced, balanced cards with full names + roles
    members = [
        ("Nour El-Din Wael\nAbdelraouf Mohamed", "Naive, KMP & Oracle"),
        ("Yasser Walid\nAbdelgawad Elmahdy", "Boyer–Moore–Horspool"),
        ("Ibrahim Abdelsalam\nMahmoud", "Aho–Corasick"),
        ("Nasr El-Din Ibrahim\nElsayed", "Corpora & Baselines"),
        ("John Asaad\nGhabrial", "Harness & Statistics"),
    ]
    mw = 2.26
    gap = 0.205
    start_x = (SLIDE_W - (5 * mw + 4 * gap)) / 2
    for i, (name, role) in enumerate(members):
        mx = start_x + i * (mw + gap)
        add_rect(s, mx, 5.28, mw, 1.28, RGBColor(15, 26, 46), border_color=RGBColor(51, 65, 85), border_pt=0.8, rounded=True)
        add_rect(s, mx + 0.02, 5.28, mw - 0.04, 0.05, TEAL if i % 2 == 0 else RGBColor(56, 189, 248))
        add_text(s, mx + 0.12, 5.44, mw - 0.24, 0.56, name, size=10.5, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_rect(s, mx + 0.55, 6.06, mw - 1.10, 0.015, RGBColor(51, 65, 85))
        add_text(s, mx + 0.10, 6.13, mw - 0.20, 0.34, role, size=9.2, color=RGBColor(94, 234, 212),
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Clean bottom metadata line
    add_text(s, 0.6, 6.92, 12.13, 0.32,
             "Department of Computer Science   •   Experimental Algorithmics   •   github.com/nour714/Algorithms_Project",
             size=9.5, color=RGBColor(148, 163, 184), align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_notes(s, "Speaker: Nour El-Din Wael (0:00–1:00). Welcome the instructor, introduce all 5 team members, and state the single-sentence research question.")

    # =========================================================================
    # SLIDE 2 — WHY ARABIC UTF-8 IS DIFFERENT (Nour El-Din Wael, 1:00–2:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "1. Motivation", "Why Arabic UTF-8 Breaks ASCII Assumptions", "Nour El-Din Wael", 2)

    # Left: Byte-layout diagram card
    add_card(s, 0.6, 1.38, 6.8, 3.05, accent_color=NAVY)
    add_text(s, 0.88, 1.58, 6.2, 0.35, "Encoding Comparison: English vs. Arabic", size=14.5, bold=True, color=NAVY)

    add_text(s, 0.88, 2.08, 6.2, 0.28, "English ASCII  —  1 byte / char  (diverse byte values)", size=11.5, bold=True, color=MUTED)
    for i, (ch, hx) in enumerate([("A", "0x41"), ("l", "0x6C"), ("l", "0x6C"), ("a", "0x61"), ("h", "0x68")]):
        bx = 0.88 + i * 1.18
        add_rect(s, bx, 2.40, 1.05, 0.62, CANVAS, border_color=BORDER, rounded=True)
        add_text(s, bx, 2.43, 1.05, 0.3, ch, size=12, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
        add_text(s, bx, 2.71, 1.05, 0.26, hx, size=10, color=MUTED, font_name=MONO, align=PP_ALIGN.CENTER)

    add_text(s, 0.88, 3.18, 6.2, 0.28, "Arabic UTF-8  —  2 bytes / char  (shared 0xD8 / 0xD9 prefix!)", size=11.5, bold=True, color=AMBER)
    ar_bytes = [("0xD8", True), ("0xA7", False), ("0xD9", True), ("0x84", False),
                ("0xD9", True), ("0x84", False), ("0xD9", True), ("0x87", False)]
    for i, (hx, is_pfx) in enumerate(ar_bytes):
        bx = 0.88 + i * 0.78
        bg = AMBER if is_pfx else CANVAS
        fg = WHITE if is_pfx else NAVY
        add_rect(s, bx, 3.50, 0.70, 0.58, bg, border_color=AMBER if is_pfx else BORDER, rounded=True)
        add_text(s, bx, 3.50, 0.70, 0.58, hx, size=10, bold=is_pfx, color=fg, font_name=MONO,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

    # Bottom-left bullets card
    add_card(s, 0.6, 4.65, 6.8, 2.15, accent_color=TEAL)
    add_text(s, 0.88, 4.82, 6.2, 0.32, "Core Consequence & Verification", size=13.5, bold=True, color=NAVY)
    add_rich_bullets(s, 0.88, 5.18, 6.2, 1.45, [
        ("Extreme Skew:", "Byte-level algorithms treat every byte as an independent symbol — violating the uniform-alphabet assumption."),
        ("Link to Lectures (Ch. 2):", "Naive sliding window directly extends Linear Search from O(n) to O(n·m)."),
        ("Correctness First:", "100% of overlapping matches verified against std::string::find before timing."),
    ], size=12, space_after=6)

    # Right: 3 KPI cards
    add_kpi(s, 7.75, 1.38, 4.98, 1.60, "0.00%", "0xD8 / 0xD9 Share in English",
            "english_sahih (1.00 bytes/char) — clean ASCII baseline.", accent=SLATE)
    add_kpi(s, 7.75, 3.22, 4.98, 1.60, "42.33%", "0xD8 / 0xD9 Share in Plain Arabic",
            "quran_clean (1.74 bytes/char) — over 2 in 5 bytes!", accent=TEAL)
    add_kpi(s, 7.75, 5.06, 4.98, 1.74, "45.51%", "0xD8 / 0xD9 in Diacritized Arabic",
            "quran_diacritized (1.84 bytes/char) — nearly HALF of the entire file consists of just two byte values.", accent=AMBER)
    add_notes(s, "Speaker: Nour El-Din Wael (1:00–2:00). Walk through the byte diagram showing 0xD8/0xD9 repeating on every Arabic letter, and point to the 3 real KPI percentages measured on Tanzil.")

    # =========================================================================
    # SLIDE 3 — SINGLE-PATTERN ALGORITHMS (Yasser Walid, 2:00–3:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "2. Algorithms", "Single-Pattern Matchers: Naive, KMP & BMH", "Yasser Walid", 3)

    alg_cards = [
        ("Naive (Baseline)", "O(n·m) worst", SLATE, [
            "Slides pattern 1 position at a time (Ch. 2 Linear Search).",
            "Compares left-to-right; O(1) extra memory.",
            "Serves as textbook baseline & correctness anchor.",
        ]),
        ("KMP", "O(n + m) worst", BLUE, [
            "Precomputes lps (prefix-suffix) array in O(m).",
            "Text pointer never moves backward on mismatch.",
            "Implemented for both char (UTF-8) and char32_t (UTF-32).",
        ]),
        ("Boyer–Moore–Horspool", "Sublinear avg", TEAL, [
            "Compares right-to-left; jumps via bad-character table.",
            "BMH_Bytes: 256-entry array (2 KB).",
            "BMH_CodePoints: 2,048-entry table (16 KB, full Arabic block).",
        ]),
    ]
    cw = 3.85
    for i, (t, badge, col, pts) in enumerate(alg_cards):
        cx = 0.6 + i * (cw + 0.29)
        add_card(s, cx, 1.38, cw, 2.25, accent_color=col)
        add_text(s, cx + 0.22, 1.56, 2.35, 0.35, t, size=14.5, bold=True, color=NAVY)
        b = add_rect(s, cx + cw - 1.32, 1.56, 1.12, 0.30, col, rounded=True)
        b.adjustments[0] = 0.45
        add_text(s, cx + cw - 1.32, 1.56, 1.12, 0.30, badge, size=9, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_rich_bullets(s, cx + 0.22, 2.02, cw - 0.42, 1.48, pts, size=11.5, space_after=6)

    # Bottom: BMH shift figure + short takeaway card
    add_framed_picture(s, FIG_DIR / "fig3_bmh_shift.png", 0.6, 3.84, 7.6, 2.98,
                       "Median BMH average shift step: bytes/shift (Bytes) vs. code points/shift (CodePoints).")
    add_card(s, 8.45, 3.84, 4.28, 2.98, accent_color=AMBER, top_bar=False)
    add_text(s, 8.72, 4.06, 3.8, 0.35, "Shift-Length Insight", size=14, bold=True, color=NAVY)
    add_rich_bullets(s, 8.72, 4.50, 3.8, 2.1, [
        ("English:", "Identical shift (8.03 B vs 8.03 cp), while UTF-32 adds 4× memory traffic."),
        ("Arabic:", "8.12 cp ≈ 14.1 effective bytes vs only 11.53 B for BMH_Bytes!"),
        ("Why:", "0xD8/0xD9 collides inside the shift table, shrinking byte-level jumps."),
    ], size=12, space_after=10)
    add_notes(s, "Speaker: Yasser Walid (2:00–3:00). Contrast Naive, KMP, and BMH. Explain why 8.12 code points on Arabic equals ~14.1 bytes (since 1.74 B/char), beating BMH_Bytes' 11.53 B shift.")

    # =========================================================================
    # SLIDE 4 — PATTERN-LENGTH CROSSOVER (Yasser Walid, 3:00–4:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "2. Algorithms  •  Ablation", "Pattern-Length Effect & Exact Crossover on Arabic", "Yasser Walid", 4)

    add_framed_picture(s, FIG_DIR / "fig2_pattern_length.png", 0.6, 1.38, 12.13, 4.28,
                       "Median throughput (MB/s) vs. pattern length m ∈ {4, 8, 16, 32} code points (25 patterns per length).")

    # 4 mini-crossover strip cards
    steps = [
        ("m = 4 chars", "CP Wins", "1,439.9 vs 1,268.5 MB/s", TEAL),
        ("m = 8 chars", "CP Wins", "2,304.6 vs 1,995.3 MB/s", TEAL),
        ("m = 16 chars", "Crossover → Bytes", "3,322.1 vs 3,285.0 MB/s", AMBER),
        ("m = 32 chars", "Bytes Wins", "4,416.2 vs 3,825.1 MB/s", NAVY),
    ]
    sw = 2.86
    for i, (ml, win, nums, col) in enumerate(steps):
        sx = 0.6 + i * (sw + 0.23)
        add_card(s, sx, 5.84, sw, 0.98, accent_color=col)
        add_text(s, sx + 0.16, 5.96, sw - 0.32, 0.26, f"Arabic (quran_clean)  •  {ml}", size=9.5, color=MUTED)
        add_text(s, sx + 0.16, 6.20, sw - 0.32, 0.30, win, size=13.5, bold=True, color=col)
        add_text(s, sx + 0.16, 6.48, sw - 0.32, 0.24, nums, size=10, color=BODY)
    add_notes(s, "Speaker: Yasser Walid (3:00–4:00). Show the crossover between m=8 and m=16 on Arabic: short patterns favor CodePoints, long patterns favor Bytes due to memory bandwidth. On English, Bytes wins everywhere.")

    # =========================================================================
    # SLIDE 5 — AHO-CORASICK DESIGN (Ibrahim Abdelsalam, 4:00–5:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "3. Multi-Pattern", "Aho–Corasick: Speed vs. Memory Trade-Off", "Ibrahim Abdelsalam", 5)

    add_card(s, 0.6, 1.38, 4.9, 1.72, accent_color=NAVY, top_bar=False)
    add_text(s, 0.86, 1.54, 4.4, 0.32, "AC_Bytes  (Dense 256 DFA)", size=14, bold=True, color=NAVY)
    add_rich_bullets(s, 0.86, 1.90, 4.4, 1.05, [
        ("Structure:", "Fixed 256-entry uint32_t array per state (~1,032 B/state)."),
        ("Lookup:", "O(1) per byte — fast when automaton fits in cache."),
        ("At k = 1,000:", "188.3 MB/s  •  8.06 MB RAM."),
    ], size=11.5, space_after=4)

    add_card(s, 0.6, 3.28, 4.9, 1.78, accent_color=TEAL, top_bar=False)
    add_text(s, 0.86, 3.44, 4.4, 0.32, "AC_CodePoints  (Compact Trie)", size=14, bold=True, color=TEAL_DK)
    add_rich_bullets(s, 0.86, 3.80, 4.4, 1.12, [
        ("Structure:", "Sorted std::vector of populated edges only."),
        ("Lookup (Ch. 2):", "Binary Search (std::lower_bound) — O(log d)."),
        ("At k = 1,000:", "80.7 MB/s  •  149.0 KB RAM."),
    ], size=11.5, space_after=4)

    # Big savings banner
    add_rect(s, 0.6, 5.26, 4.9, 1.54, TEAL, rounded=True)
    add_text(s, 0.85, 5.42, 4.4, 0.56, "55.4× Less RAM", size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text(s, 0.85, 6.00, 4.4, 0.62,
             "On quran_clean (k = 1,000): 149.0 KB vs 8.06 MB\n(51.3× less RAM on diacritized Arabic, only 1.55× slower)",
             size=11, color=TEAL_LT, align=PP_ALIGN.CENTER)

    add_framed_picture(s, FIG_DIR / "fig4_ac_quran_clean.png", 5.75, 1.38, 6.98, 5.42,
                       "Aho–Corasick throughput (left) and automaton RAM (right) on quran_clean for k ∈ {10..1,000}.")
    add_notes(s, "Speaker: Ibrahim Abdelsalam (4:00–5:00). Emphasize that AC scans the text ONCE for k patterns, and AC_CodePoints uses Binary Search from Chapter 2 to achieve 55.4x memory savings.")

    # =========================================================================
    # SLIDE 6 — AHO-CORASICK CACHE SPILLING (Ibrahim Abdelsalam, 5:00–6:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "3. Multi-Pattern  •  Control", "Cache Spilling: Arabic vs. English Aho–Corasick", "Ibrahim Abdelsalam", 6)

    add_framed_picture(s, FIG_DIR / "fig4_ac_english_sahih.png", 0.6, 1.38, 12.13, 4.18,
                       "English control (english_sahih): throughput & automaton memory as dictionary size k scales to 1,000.")

    # Compact comparison table at bottom
    style_table(
        s, 0.6, 5.72, 12.13, 1.12,
        ["Corpus", "k = 10  (AC_Bytes)", "k = 100  (AC_Bytes)", "k = 1,000  (AC_Bytes)", "k = 1,000  (AC_CodePoints)"],
        [
            ["english_sahih (EN)", "449.0 MB/s  (32.2 KB)", "389.1 MB/s  (516 KB)", "206.2 MB/s  (4.03 MB)", "51.4 MB/s  (155 KB)"],
            ["quran_clean (AR)", "449.3 MB/s  (64.5 KB)", "391.8 MB/s  (516 KB)", ("188.3 MB/s  (8.06 MB)", AMBER), ("80.7 MB/s  (149 KB)", TEAL_DK)],
            ["quran_diacritized (AR)", "451.3 MB/s  (129 KB)", "352.0 MB/s  (1.01 MB)", ("161.3 MB/s  (8.06 MB)", ROSE), ("104.2 MB/s  (161 KB)", TEAL_DK)],
        ],
        col_widths=[2.5, 2.35, 2.35, 2.46, 2.47],
        aligns=[PP_ALIGN.LEFT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        font_size=10.5,
    )
    add_notes(s, "Speaker: Ibrahim Abdelsalam (5:00–6:00). Note that AC_Bytes drops from ~450 MB/s (fits in L2 cache) to 161–206 MB/s as the 4–8 MB DFA spills out of L2/L3 cache. Arabic uses 2x more DFA RAM than English.")

    # =========================================================================
    # SLIDE 7 — EXPERIMENTAL SETUP (Nasr El-Din Ibrahim, 6:00–7:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "4. Methodology", "Experimental Setup & Parallel Tanzil Corpora", "Nasr El-Din Ibrahim", 7)

    add_text(s, 0.6, 1.38, 6.8, 0.34, "Verse-Parallel Benchmark Corpora (Tanzil.net)", size=14.5, bold=True, color=NAVY)
    style_table(
        s, 0.6, 1.78, 7.05, 2.15,
        ["Corpus", "Base Bytes", "B / Char", "Bench Size", "0xD8/0xD9"],
        [
            ["quran_clean (AR)", "780,062", "1.74", "6.00 MB (×8)", ("42.33%", TEAL_DK)],
            ["quran_diacritized (AR)", "1,336,982", "1.84", "7.69 MB (×6)", ("45.51%", AMBER)],
            ["english_sahih (EN)", "897,723", "1.00", "6.90 MB (×8)", "0.00%"],
        ],
        col_widths=[2.15, 1.15, 0.95, 1.5, 1.3],
        aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.RIGHT],
        font_size=11,
    )

    add_card(s, 0.6, 4.18, 7.05, 2.62, accent_color=TEAL)
    add_text(s, 0.86, 4.36, 6.5, 0.32, "Why Parallel Corpora?", size=13.5, bold=True, color=NAVY)
    add_rich_bullets(s, 0.86, 4.72, 6.5, 1.9, [
        ("Zero Topic Bias:", "Exact same verses in plain Arabic, diacritized Arabic, and English Sahih International."),
        ("Controlled Diacritics Ablation:", "Isolates the impact of Arabic tashkeel (1.74 → 1.84 B/char, +71% file size)."),
        ("Stratified Queries:", "100 patterns per corpus (25 each for m ∈ {4, 8, 16, 32}) + top 1,000 words, fixed seed = 42."),
    ], size=12, space_after=8)

    specs = [
        ("Hardware & OS", "Intel Core i7-8850H @ 2.60 GHz (6C/12T)\n31.8 GB RAM  •  Windows 11 Pro (10.0.26300)", NAVY),
        ("Compiler & Flags", "Clang 22.1.8 (x86_64-unknown-windows-gnu)\nC++20 with -O3 (no Python timings!)", TEAL),
        ("Strong STL Baselines", "std::string_view::find (STL_find)\nstd::boyer_moore_horspool_searcher (STL_BMH)", BLUE),
        ("Timing & Statistics", "I/O excluded  •  Warm-up + 5 repetitions\nMedian & IQR  •  Wilcoxon signed-rank (N = 100)", AMBER),
    ]
    for i, (st, sb, col) in enumerate(specs):
        add_card(s, 7.95, 1.38 + i * 1.38, 4.78, 1.20, accent_color=col, top_bar=False)
        add_text(s, 8.22, 1.50 + i * 1.38, 4.3, 0.28, st, size=12.5, bold=True, color=NAVY)
        add_text(s, 8.22, 1.80 + i * 1.38, 4.3, 0.68, sb, size=11, color=BODY)
    add_notes(s, "Speaker: Nasr El-Din Ibrahim (6:00–7:00). Emphasize parallel Tanzil corpora, exact pinned hardware/compiler, no Python timings, and fixed seed=42 for reproducibility.")

    # =========================================================================
    # SLIDE 8 — MAIN RESULT: RANKING REVERSAL (Nasr El-Din Ibrahim, 7:00–8:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "5. Results", "Main Finding: Algorithm Rankings Flip on Arabic!", "Nasr El-Din Ibrahim", 8)

    add_framed_picture(s, FIG_DIR / "fig1_throughput_ranking.png", 0.6, 1.38, 8.15, 5.42,
                       "Single-pattern median throughput (UTF-8 MB/s, N = 100 patterns, error bars = IQR/2).")

    add_kpi(s, 8.98, 1.38, 3.75, 1.22, "0.84×", "English: Bytes Beat CP",
            "1,893.7 vs 1,582.1 MB/s (p = 3.37e-16)", accent=SLATE)
    add_kpi(s, 8.98, 2.78, 3.75, 1.22, "1.13×", "Arabic: CP Beats Bytes",
            "2,759.7 vs 2,443.8 MB/s (p = 2.08e-5)", accent=TEAL)
    add_kpi(s, 8.98, 4.18, 3.75, 1.22, "4.91×", "KMP CodePoints Speedup",
            "1,502.1 vs 305.7 MB/s (p = 3.90e-18)", accent=BLUE)
    add_kpi(s, 8.98, 5.58, 3.75, 1.22, "9.29×", "STL_find Collapse (AR)",
            "Drops to 275.7 MB/s vs BMH 2,560.1", accent=ROSE)
    add_notes(s, "Speaker: Nasr El-Din Ibrahim (7:00–8:00). Point out the ranking flip between English and Arabic, the 4.91x KMP jump, and STL_find collapsing from 1,034 MB/s to 276–311 MB/s.")

    # =========================================================================
    # SLIDE 9 — SCALING & DECODE COST (John Asaad, 8:00–9:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "5. Results  •  Scaling", "Log–Log Scaling & Decoding Overhead Ablation", "John Asaad", 9)

    add_framed_picture(s, FIG_DIR / "fig5_scaling_quran_clean.png", 0.6, 1.38, 6.75, 5.42,
                       "Log–log scaling on quran_clean (up to 12.0 MB) matching theoretical O(n) slope.")

    add_text(s, 7.6, 1.38, 5.13, 0.34, "UTF-8 → UTF-32 Decoding Break-Even (Q*)", size=14, bold=True, color=NAVY)
    style_table(
        s, 7.6, 1.78, 5.13, 2.05,
        ["Corpus", "Decode", "Q* (BMH)", "Q* (KMP)"],
        [
            ["quran_clean (6 MB)", "15.49 ms", "56 queries", ("1 query", TEAL_DK)],
            ["quran_diac (7.7 MB)", "16.32 ms", "57 queries", ("1 query", TEAL_DK)],
            ["english_sahih", "19.98 ms", ("Never", ROSE), "8 queries"],
        ],
        col_widths=[1.78, 1.05, 1.15, 1.15],
        aligns=[PP_ALIGN.LEFT, PP_ALIGN.RIGHT, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
        font_size=10.5,
    )

    add_card(s, 7.6, 4.08, 5.13, 2.72, accent_color=NAVY)
    add_text(s, 7.86, 4.26, 4.6, 0.32, "Why Does STL_find Collapse?", size=13.5, bold=True, color=NAVY)
    add_rich_bullets(s, 7.86, 4.62, 4.6, 2.0, [
        ("First-Byte Scan:", "libc++ std::string::find scans for pat[0] (0xD8 or 0xD9) first."),
        ("42–45% False Hits:", "Matches nearly every Arabic letter → unpredictable branch mispredictions."),
        ("Theory vs. Practice:", "Naive_Bytes slightly beats KMP_Bytes on all 3 corpora (0.84–0.97×) because mismatches happen early."),
    ], size=11.5, space_after=8)
    add_notes(s, "Speaker: John Asaad (8:00–9:00). Confirm linear O(n) scaling on log-log plot. Explain decoding break-even: 1 query for KMP (saves 15.63 ms/query), ~56 queries for BMH.")

    # =========================================================================
    # SLIDE 10 — CASE STUDIES & CONCLUSION (John Asaad, 9:00–10:00)
    # =========================================================================
    s = prs.slides.add_slide(blank)
    add_chrome(s, "6. Analysis & Conclusion", "Concrete Case Studies & Key Takeaways", "John Asaad", 10)

    cases = [
        ("Case 1  •  Frequent Word “Allah”", TEAL,
         "Arabic (4 cp / 8 B, 21,336 hits): BMH_CP 1,554 > BMH_B 1,382 > KMP_B 295 MB/s.\nEnglish (5 B, 23,784 hits): BMH_B 1,161 > BMH_CP 1,075; KMP_B jumps to 845 MB/s (~3× faster!)."),
        ("Case 2  •  Long Plain Phrase (Basmala)", BLUE,
         "Arabic (22 cp / 41 B, 912 hits): Both BMH variants exceed 3 GB/s (3,335 & 3,019 MB/s, only 335K comparisons vs 7.64M for KMP_Bytes at 341 MB/s)."),
        ("Case 3  •  Absent Phrase (0 Matches)", SLATE,
         "Arabic (15 cp / 29 B, 0 hits): BMH_Bytes reaches 3,439 MB/s (avg shift 13.22 B), slightly beating BMH_CP (3,333 MB/s) — memory bandwidth dominates."),
        ("Case 4  •  Unicode Diacritic Pitfall", ROSE,
         "Hand-typed “Ar-Raheem” returned 0 matches on quran_diacritized due to shadda+fatha ordering! Real Arabic search requires NFC normalization or stripping."),
    ]
    for i, (ct, col, cb) in enumerate(cases):
        row, col_i = divmod(i, 2)
        cx = 0.6 + col_i * 6.22
        cy = 1.38 + row * 1.72
        add_card(s, cx, cy, 5.91, 1.50, accent_color=col, top_bar=False)
        add_text(s, cx + 0.24, cy + 0.16, 5.45, 0.30, ct, size=13, bold=True, color=col)
        add_text(s, cx + 0.24, cy + 0.50, 5.45, 0.88, cb, size=11.5, color=BODY)

    # Bottom Conclusion banner
    add_rect(s, 0.6, 5.02, 12.13, 1.78, NAVY, rounded=True)
    add_rect(s, 0.6, 5.02, 0.12, 1.78, TEAL)
    add_text(s, 0.96, 5.18, 11.4, 0.28, "CONCLUSION  •  ANSWER TO RESEARCH QUESTION",
             size=10, bold=True, color=RGBColor(45, 212, 191))
    add_text(s, 0.96, 5.48, 11.4, 0.78,
             "YES — Arabic UTF-8 flips the bytes-vs-code-points ranking for BMH (with a crossover at m = 8–16), severely degrades std::string::find and KMP_Bytes due to 0xD8/0xD9 skew, and gives compact code-point Aho–Corasick a >50× RAM advantage.",
             size=14, bold=True, color=WHITE)
    add_text(s, 0.96, 6.32, 11.4, 0.30,
             "Thank you for listening!   •   Questions & Discussion   •   github.com/nour714/Algorithms_Project",
             size=11, color=RGBColor(148, 163, 184))
    add_notes(s, "Speaker: John Asaad (9:00–10:00). Summarize the 4 real case studies, give a crisp YES answer to the RQ, and open the floor for the 5-minute Q&A.")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))

    # Automated bounds verification (ensure zero shapes overflow the 16:9 canvas)
    overflows = 0
    for si, sl in enumerate(prs.slides, 1):
        for sh in sl.shapes:
            r = (sh.left + sh.width) / 914400
            b = (sh.top + sh.height) / 914400
            if r > SLIDE_W + 0.02 or b > SLIDE_H + 0.02:
                print(f"WARNING overflow on slide {si}: right={r:.2f}, bottom={b:.2f}")
                overflows += 1
    print(f"Saved {OUT_PATH} ({len(prs.slides)} slides, {OUT_PATH.stat().st_size/1024:.1f} KB, overflows={overflows})")


if __name__ == "__main__":
    build()
