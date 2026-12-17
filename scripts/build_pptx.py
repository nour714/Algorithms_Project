"""Build polished 10-slide PowerPoint (.pptx) presentation (5 members x 2 min each)."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

NAVY = RGBColor(15, 23, 42)      # #0F172A
SLATE = RGBColor(30, 41, 59)     # #1E293B
TEAL = RGBColor(13, 148, 136)    # #0D9488
AMBER = RGBColor(217, 119, 6)    # #D97706
WHITE = RGBColor(255, 255, 255)
LIGHT_BG = RGBColor(248, 250, 252)
DARK_TXT = RGBColor(30, 41, 59)
MUTED = RGBColor(100, 116, 139)

FIG_DIR = Path("results/figures")
OUT_PATH = Path("docs/Presentation.pptx")


def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title, speaker_tag, slide_num):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.1), Inches(13.333), Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.2), Inches(9.5), Inches(0.7))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = WHITE

    tag = slide.shapes.add_textbox(Inches(10.0), Inches(0.32), Inches(2.8), Inches(0.45))
    pt = tag.text_frame.paragraphs[0]
    pt.text = f"{speaker_tag}  |  {slide_num}/10"
    pt.alignment = PP_ALIGN.RIGHT
    pt.font.size = Pt(12)
    pt.font.color.rgb = RGBColor(148, 163, 184)


def add_bullets(slide, left, top, width, height, items, font_size=16):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(10)
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = "• " + lead + " "
            r1.font.bold = True
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = DARK_TXT
        else:
            p.text = "• " + item
            p.font.size = Pt(font_size)
            p.font.color.rgb = DARK_TXT


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title
    s = prs.slides.add_slide(blank)
    set_bg(s, NAVY)
    stripe = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    stripe.fill.solid(); stripe.fill.fore_color.rgb = TEAL; stripe.line.fill.background()

    tb = s.shapes.add_textbox(Inches(0.9), Inches(1.4), Inches(11.5), Inches(2.4))
    tf = tb.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = "ALGORITHMS COURSE PROJECT  •  TOPIC #15"
    p0.font.size = Pt(14); p0.font.bold = True; p0.font.color.rgb = RGBColor(45, 212, 191)
    p1 = tf.add_paragraph()
    p1.text = "Bytes vs. Code Points in Arabic UTF-8"
    p1.space_before = Pt(14)
    p1.font.size = Pt(42); p1.font.bold = True; p1.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.text = "An Experimental Study of Exact String Matching Algorithms"
    p2.space_before = Pt(8)
    p2.font.size = Pt(22); p2.font.color.rgb = RGBColor(203, 213, 225)

    rq = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(4.05), Inches(11.5), Inches(1.1))
    rq.fill.solid(); rq.fill.fore_color.rgb = SLATE; rq.line.color.rgb = TEAL
    rtf = rq.text_frame; rtf.word_wrap = True; rtf.margin_left = Inches(0.3); rtf.margin_top = Inches(0.2)
    rp = rtf.paragraphs[0]
    rp.text = 'RQ: "Do KMP, Boyer–Moore–Horspool, and Aho–Corasick rank differently on Arabic UTF-8 text than on English, and does working on bytes vs. code points matter?"'
    rp.font.size = Pt(16); rp.font.italic = True; rp.font.color.rgb = WHITE

    names = s.shapes.add_textbox(Inches(0.9), Inches(5.55), Inches(11.5), Inches(1.3))
    ntf = names.text_frame; ntf.word_wrap = True
    np0 = ntf.paragraphs[0]
    np0.text = "Team Members:"
    np0.font.size = Pt(13); np0.font.bold = True; np0.font.color.rgb = RGBColor(45, 212, 191)
    np1 = ntf.add_paragraph()
    np1.text = "Nour El-Din Wael Abdelraouf Mohamed  •  Yasser Walid Abdelgawad Elmahdy  •  Ibrahim Abdelsalam Mahmoud\nNasr El-Din Ibrahim Elsayed  •  John Asaad Ghabrial"
    np1.space_before = Pt(4)
    np1.font.size = Pt(15); np1.font.color.rgb = RGBColor(226, 232, 240)
    add_notes(s, "Speaker: Nour El-Din Wael (0:00-1:00). Introduce the team, topic #15, and the 1-sentence research question.")

    # Slide 2: Motivation & UTF-8 Skew (Nour El-Din)
    s = prs.slides.add_slide(blank); set_bg(s, LIGHT_BG)
    add_header(s, "Why Arabic UTF-8 Is Different", "Nour El-Din Wael", 2)
    add_bullets(s, 0.7, 1.5, 6.2, 5.2, [
        ("English (ASCII):", "1 byte per character, evenly spread across letters a–z."),
        ("Arabic (UTF-8):", "2 bytes per character — nearly every letter & diacritic starts with 0xD8 or 0xD9!"),
        ("Our Measured Byte Skew:", "Nearly HALF of every Arabic UTF-8 file consists of just two byte values."),
        ("Correctness First:", "Naive (Ch. 2 linear scan) & KMP (Bytes + CodePoints) verified 100% against std::string::find before timing."),
    ], font_size=17)

    # KPI boxes on right
    cards = [
        ("0.00%", "0xD8 / 0xD9 in English\n(english_sahih, 1.00 B/char)", RGBColor(71, 85, 105)),
        ("42.33%", "0xD8 / 0xD9 in Plain Arabic\n(quran_clean, 1.74 B/char)", TEAL),
        ("45.51%", "0xD8 / 0xD9 in Diacritized Arabic\n(quran_diacritized, 1.84 B/char)", AMBER),
    ]
    for idx, (big, sub, col) in enumerate(cards):
        box = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.4), Inches(1.55 + idx * 1.75), Inches(5.2), Inches(1.45))
        box.fill.solid(); box.fill.fore_color.rgb = col; box.line.fill.background()
        tf = box.text_frame; tf.word_wrap = True; tf.margin_left = Inches(0.3); tf.margin_top = Inches(0.18)
        p1 = tf.paragraphs[0]; p1.text = big; p1.font.size = Pt(34); p1.font.bold = True; p1.font.color.rgb = WHITE
        p2 = tf.add_paragraph(); p2.text = sub; p2.font.size = Pt(14); p2.font.color.rgb = RGBColor(241, 245, 249)
    add_notes(s, "Speaker: Nour El-Din Wael (1:00-2:00). Connect Naive to Ch. 2 Linear Search. Explain 0xD8/0xD9 skew.")

    # Slide 3: KMP vs BMH (Yasser)
    s = prs.slides.add_slide(blank); set_bg(s, LIGHT_BG)
    add_header(s, "Single-Pattern Algorithms: Naive, KMP & BMH", "Yasser Walid", 3)
    add_bullets(s, 0.7, 1.5, 5.5, 5.2, [
        ("Naive (Ch. 2):", "Slide window by 1, compare left-to-right. Worst-case O(n·m)."),
        ("KMP:", "Precomputes lps array; text pointer never moves backward. Guaranteed O(n+m)."),
        ("Boyer–Moore–Horspool (BMH):", "Compares right-to-left and jumps ahead using bad-character shift table."),
        ("BMH_Bytes:", "256-entry array (2 KB) — hit by 0xD8/0xD9 collisions."),
        ("BMH_CodePoints:", "2,048-entry table (16 KB, covers full Arabic block U+0600..U+06FF) + map fallback."),
    ], font_size=16)
    s.shapes.add_picture(str(FIG_DIR / "fig3_bmh_shift.png"), Inches(6.4), Inches(1.65), width=Inches(6.4))
    add_notes(s, "Speaker: Yasser Walid (2:00-3:00). Explain how BMH skips right-to-left and compare Bytes vs CodePoints shift.")

    # Slide 4: Pattern Length Crossover (Yasser)
    s = prs.slides.add_slide(blank); set_bg(s, LIGHT_BG)
    add_header(s, "Pattern-Length Effect & Exact Crossover on Arabic", "Yasser Walid", 4)
    s.shapes.add_picture(str(FIG_DIR / "fig2_pattern_length.png"), Inches(0.5), Inches(1.4), width=Inches(12.3))
    cap = s.shapes.add_textbox(Inches(0.7), Inches(6.35), Inches(11.9), Inches(0.9))
    cp = cap.text_frame.paragraphs[0]
    cp.text = "Key Finding: On Arabic (quran_clean), BMH_CodePoints wins at m=4 (1,440 vs 1,269 MB/s) and m=8 (2,305 vs 1,995 MB/s), then BMH_Bytes crosses over at m=16 (3,322 vs 3,285 MB/s) and m=32 (4,416 vs 3,825 MB/s). On English, BMH_Bytes wins at every length."
    cp.font.size = Pt(14); cp.font.bold = True; cp.font.color.rgb = NAVY
    add_notes(s, "Speaker: Yasser Walid (3:00-4:00). Point out the crossover between m=8 and m=16 on Arabic.")

    # Slide 5: Aho-Corasick Design (Ibrahim)
    s = prs.slides.add_slide(blank); set_bg(s, LIGHT_BG)
    add_header(s, "Multi-Pattern Search: Aho–Corasick", "Ibrahim Abdelsalam", 5)
    add_bullets(s, 0.7, 1.5, 5.4, 5.2, [
        ("One Pass for k Patterns:", "Builds a Trie of all k words + failure links; scans the text once."),
        ("AC_Bytes (Dense DFA):", "Fixed 256-entry array per state (~1,032 B/state). O(1) lookup, high RAM."),
        ("AC_CodePoints (Compact Trie):", "Sorted std::vector per state searched via Binary Search (std::lower_bound — Ch. 2!)."),
        ("At k = 1,000 (quran_clean):", "AC_Bytes = 188.3 MB/s (8.06 MB RAM) vs AC_CodePoints = 80.7 MB/s (149.0 KB RAM — 55.4× less memory!)."),
    ], font_size=16)
    s.shapes.add_picture(str(FIG_DIR / "fig4_ac_quran_clean.png"), Inches(6.25), Inches(1.85), width=Inches(6.6))
    add_notes(s, "Speaker: Ibrahim Abdelsalam (4:00-5:00). Highlight Binary Search from Ch. 2 inside AC_CodePoints and the 55.4x memory saving.")

    # Slide 6: Aho-Corasick English Comparison (Ibrahim)
    s = prs.slides.add_slide(blank); set_bg(s, LIGHT_BG)
    add_header(s, "Aho–Corasick Cache Spilling: Arabic vs. English", "Ibrahim Abdelsalam", 6)
    s.shapes.add_picture(str(FIG_DIR / "fig4_ac_english_sahih.png"), Inches(0.8), Inches(1.45), width=Inches(11.7))
    cap = s.shapes.add_textbox(Inches(0.8), Inches(6.3), Inches(11.7), Inches(0.8))
    cp = cap.text_frame.paragraphs[0]
    cp.text = "As k grows from 10 to 1,000, AC_Bytes drops from ~450 MB/s to 161–206 MB/s because the dense DFA (4.03–8.06 MB) spills out of L2/L3 cache. On Arabic, AC_Bytes needs 2× more RAM than English due to 2-byte UTF-8 states."
    cp.font.size = Pt(14); cp.font.bold = True; cp.font.color.rgb = NAVY
    add_notes(s, "Speaker: Ibrahim Abdelsalam (5:00-6:00). Explain L2/L3 cache spilling as k increases.")

    # Slide 7: Corpora & Experimental Setup (Nasr El-Din)
    s = prs.slides.add_slide(blank); set_bg(s, LIGHT_BG)
    add_header(s, "Experimental Setup & Parallel Corpora", "Nasr El-Din Ibrahim", 7)
    add_bullets(s, 0.7, 1.5, 11.9, 5.2, [
        ("Real Parallel Corpora (Tanzil.net):", "Same exact verses eliminate topic/genre bias: quran_clean (6.00 MB tiled), quran_diacritized (7.69 MB tiled), and english_sahih (6.90 MB tiled)."),
        ("Hardware & Compiler:", "Intel Core i7-8850H @ 2.60 GHz (6C/12T), 31.8 GB RAM, Windows 11 Pro, Clang 22.1.8 (-std=c++20 -O3)."),
        ("Strong STL Baselines:", "std::string_view::find (STL_find) and C++17 std::boyer_moore_horspool_searcher (STL_BMH)."),
        ("Strict Timing Protocol:", "No Python timings! File I/O excluded. 100 stratified patterns (m ∈ {4,8,16,32}, seed=42), warm-up + 5 repetitions, reporting Median & IQR."),
        ("Statistical Testing:", "Two-sided paired Wilcoxon signed-rank test (N = 100 patterns) with exact p-values."),
    ], font_size=18)
    add_notes(s, "Speaker: Nasr El-Din Ibrahim (6:00-7:00). Emphasize parallel Tanzil corpora, compiled C++20 -O3, and reproducibility (seed=42).")

    # Slide 8: Main Ranking Reversal (Nasr El-Din)
    s = prs.slides.add_slide(blank); set_bg(s, LIGHT_BG)
    add_header(s, "Main Result: The Ranking Flips on Arabic!", "Nasr El-Din Ibrahim", 8)
    s.shapes.add_picture(str(FIG_DIR / "fig1_throughput_ranking.png"), Inches(0.5), Inches(1.4), width=Inches(8.2))
    add_bullets(s, 8.85, 1.6, 4.0, 5.2, [
        ("English:", "BMH_Bytes (1,894) > BMH_CP (1,582 MB/s), p = 3.37e-16."),
        ("Arabic (clean):", "BMH_CP (2,760) > BMH_Bytes (2,444 MB/s), p = 2.08e-5."),
        ("KMP Jump:", "KMP_CodePoints beats KMP_Bytes by 4.91× (1,502 vs 306 MB/s, p = 3.90e-18)!"),
        ("STL_find Collapse:", "Drops from 1,034 MB/s (EN) to 276–311 MB/s (AR) — 9.29× slower than BMH!"),
    ], font_size=14)
    add_notes(s, "Speaker: Nasr El-Din Ibrahim (7:00-8:00). Highlight the 4.91x KMP speedup and STL_find collapse.")

    # Slide 9: Scaling & Decode Cost (John)
    s = prs.slides.add_slide(blank); set_bg(s, LIGHT_BG)
    add_header(s, "Log–Log Scaling & Decoding Overhead Ablation", "John Asaad", 9)
    s.shapes.add_picture(str(FIG_DIR / "fig5_scaling_quran_clean.png"), Inches(0.5), Inches(1.5), width=Inches(7.0))
    add_bullets(s, 7.7, 1.6, 5.1, 5.0, [
        ("Linear O(n) Verified:", "Log–log plot tracks the theoretical O(n) reference slope up to 12.0 MB."),
        ("UTF-8 → UTF-32 Cost:", "Decoding 6.00 MB quran_clean takes 15.49 ms (expands to 13.84 MB)."),
        ("Break-Even Q* (KMP):", "1 query! (Saves 15.63 ms per query.)"),
        ("Break-Even Q* (BMH):", "~56 queries (saves 0.28 ms per query)."),
        ("Why STL_find Drops:", "First-byte scan hits 0xD8/0xD9 on 42%–45% of all bytes → constant false matches."),
    ], font_size=15)
    add_notes(s, "Speaker: John Asaad (8:00-9:00). Explain O(n) scaling and the decoding break-even point.")

    # Slide 10: Case Studies & Conclusion (John)
    s = prs.slides.add_slide(blank); set_bg(s, LIGHT_BG)
    add_header(s, "Concrete Case Studies & Conclusion", "John Asaad", 10)
    add_bullets(s, 0.7, 1.5, 11.9, 3.6, [
        ("Case 1 — 'Allah' (AR vs EN):", "AR (4 cp / 8 B): BMH_CP 1,554 > BMH_B 1,382 > KMP_B 295 MB/s. EN (5 B): BMH_B 1,161 > BMH_CP 1,075; KMP_B jumps to 845 MB/s."),
        ("Case 2 — Basmala (22 cp / 41 B):", "Both BMH variants exceed 3 GB/s (3,335 & 3,019 MB/s); KMP_Bytes stays at 341 MB/s."),
        ("Case 3 — Absent Phrase (15 cp):", "BMH_Bytes reaches 3,439 MB/s (memory bandwidth dominates with 0 matches)."),
        ("Case 4 — Unicode Diacritic Ordering:", "Hand-typed 'Ar-Raheem' gave 0 matches due to shadda+fatha ordering → NFC normalization or stripping is essential!"),
    ], font_size=16)

    ans = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(5.3), Inches(11.9), Inches(1.4))
    ans.fill.solid(); ans.fill.fore_color.rgb = NAVY; ans.line.color.rgb = TEAL
    atf = ans.text_frame; atf.word_wrap = True; atf.margin_left = Inches(0.35); atf.margin_top = Inches(0.22)
    ap = atf.paragraphs[0]
    ap.text = "Conclusion (Answer to RQ): YES — Arabic UTF-8 flips the bytes-vs-code-points ranking for BMH, degrades std::string::find and KMP_Bytes sharply due to 0xD8/0xD9 skew, and gives code-point Aho–Corasick a >50× RAM advantage.  Thank you — Questions?"
    ap.font.size = Pt(16); ap.font.bold = True; ap.font.color.rgb = WHITE
    add_notes(s, "Speaker: John Asaad (9:00-10:00). Walk through the 4 case studies, answer the RQ directly, and invite Q&A.")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))
    print(f"Saved {OUT_PATH} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
