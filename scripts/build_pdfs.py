"""Build publication-grade A4 PDFs (Proposal, Progress Report, LIPIcs-styled Final Paper)
using Google Chrome / Microsoft Edge headless printing.
"""
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_DIR = ROOT / "docs" / "html"
HTML_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR = ROOT / "docs"
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR = (ROOT / "results" / "figures").resolve().as_uri()

BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap');
@page {
  size: A4 portrait;
  margin: 19mm 19mm 19mm 19mm;
  @bottom-center {
    content: counter(page);
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    font-size: 8.5pt;
    color: #475569;
  }
}
* { box-sizing: border-box; }
body {
  font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
  font-size: 9.0pt;
  line-height: 1.44;
  color: #111827;
  margin: 0;
  text-align: justify;
  hyphens: auto;
}
h1.doc-title {
  font-size: 16pt;
  line-height: 1.25;
  text-align: center;
  margin: 0 0 6pt 0;
  color: #0f172a;
}
.authors {
  text-align: center;
  font-size: 9.5pt;
  color: #1e293b;
  margin-bottom: 3pt;
}
.subtitle {
  text-align: center;
  font-size: 8.5pt;
  color: #475569;
  margin-bottom: 12pt;
  padding-bottom: 8pt;
  border-bottom: 1.2pt solid #0f172a;
}
h2 {
  font-family: "Inter", "Segoe UI Variable Display", "Segoe UI", Arial, sans-serif;
  font-size: 10.8pt;
  font-weight: 700;
  color: #0f172a;
  margin: 10pt 0 4pt 0;
  border-bottom: 0.6pt solid #cbd5e1;
  padding-bottom: 1.5pt;
  page-break-after: avoid;
}
h3 {
  font-family: "Inter", "Segoe UI Variable Display", "Segoe UI", Arial, sans-serif;
  font-size: 9.8pt;
  font-weight: 600;
  color: #1e293b;
  margin: 8pt 0 3pt 0;
  page-break-after: avoid;
}
p { margin: 0 0 5.5pt 0; }
ul, ol { margin: 2pt 0 6pt 18pt; padding: 0; }
li { margin-bottom: 2.5pt; }
code {
  font-family: "Consolas", "Courier New", monospace;
  font-size: 8.2pt;
  background: transparent;
  padding: 0;
}
table {
  width: 100%;
  border-collapse: collapse;
  margin: 7pt 0 9pt 0;
  font-size: 8.6pt;
  page-break-inside: avoid;
}
th, td {
  padding: 3.5pt 5pt;
  text-align: left;
  border-bottom: 0.4pt solid #cbd5e1;
}
th {
  font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
  font-weight: 600;
  background: #f8fafc;
  border-top: 1.1pt solid #0f172a;
  border-bottom: 0.8pt solid #0f172a;
  color: #0f172a;
}
tr:last-child td { border-bottom: 1.2pt solid #0f172a; }
tr.group td {
  background: #f1f5f9;
  font-style: italic;
  font-weight: 600;
  padding-top: 4pt;
}
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
td.ctr, th.ctr { text-align: center; }
.caption {
  font-size: 8.4pt;
  color: #334155;
  margin-top: 2pt;
  margin-bottom: 8pt;
  text-align: left;
}
.callout {
  background: #f8fafc;
  border-left: 3pt solid #0d9488;
  padding: 6pt 10pt;
  margin: 6pt 0 8pt 0;
  font-style: italic;
}
.refs ol {
  font-size: 8.3pt;
  line-height: 1.32;
  margin-left: 16pt;
}
.refs li { margin-bottom: 2.5pt; }
"""

LIPICS_EXTRA_CSS = """
@page {
  size: A4 portrait;
  margin: 18mm 20mm 18mm 20mm;
  @top-left { content: none; }
  @top-right {
    content: "Bytes vs. Code Points in Arabic UTF-8";
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    font-size: 7.5pt;
    color: #94a3b8;
  }
  @bottom-left { content: none; }
  @bottom-right { content: none; }
  @bottom-center {
    content: counter(page) " / " counter(pages);
    font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
    font-size: 8.2pt;
    font-weight: 500;
    color: #475569;
  }
}
@page :first {
  @top-right { content: none; }
}
body {
  font-family: "Inter", "Segoe UI Variable Text", "Segoe UI", Arial, sans-serif;
  font-size: 9.2pt;
  line-height: 1.42;
  color: #1e293b;
}
.lipics-banner {
  border-top: 3.5pt solid #0f172a;
  padding-top: 12pt;
  margin-bottom: 10pt;
}
.lipics-kicker {
  font-size: 8pt;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #0d9488;
  margin: 0 0 6pt 0;
}
.lipics-title {
  font-family: "Inter", "Segoe UI Variable Display", "Segoe UI", Arial, sans-serif;
  font-size: 18pt;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.22;
  color: #0f172a;
  text-align: left;
  margin: 0 0 12pt 0;
}
.authors-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 6pt 18pt;
  margin: 0 0 4pt 0;
}
.author-item {
  font-size: 9pt;
  font-weight: 600;
  color: #0f172a;
}
.lipics-affil {
  font-size: 8.4pt;
  color: #64748b;
  margin: 2pt 0 6pt 0;
  text-align: left;
}
.abstract-box {
  background: #f8fafc;
  border-left: 3pt solid #0d9488;
  border-top: none;
  border-bottom: none;
  border-radius: 0 4pt 4pt 0;
  padding: 10pt 12pt;
  margin: 12pt 0 8pt 0;
  font-size: 9pt;
  line-height: 1.46;
}
.abstract-box h4 {
  font-size: 8.8pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin: 0 0 4pt 0;
  color: #0d9488;
}
.meta-line {
  font-size: 8.2pt;
  color: #475569;
  margin: 2.5pt 0;
}
h2 {
  font-size: 12pt;
  font-weight: 700;
  letter-spacing: -0.01em;
  border-bottom: 1pt solid #e2e8f0;
  padding-bottom: 3pt;
  margin: 16pt 0 7pt 0;
  color: #0f172a;
}
h2 .secnum {
  color: #0d9488;
  margin-right: 7pt;
  font-weight: 700;
}
h3 {
  font-size: 10.2pt;
  font-weight: 600;
  color: #0f172a;
  margin: 11pt 0 4pt 0;
}
.fig-wrap {
  text-align: center;
  margin: 10pt 0 11pt 0;
  padding: 6pt;
  background: #ffffff;
  border: 0.5pt solid #e2e8f0;
  border-radius: 4pt;
  page-break-inside: avoid;
}
.fig-wrap img {
  max-width: 76%;
  height: auto;
  border: none;
}
"""

PROPOSAL_HTML = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
<h1 class="doc-title">Bytes vs. Code Points in Arabic UTF-8:<br>An Experimental Study of Exact String Matching Algorithms</h1>
<div class="authors">Nour El-Din Wael Abdelraouf Mohamed &bull; Yasser Walid Abdelgawad Elmahdy &bull; Ibrahim Abdelsalam Mahmoud<br>Nasr El-Din Ibrahim Elsayed &bull; John Asaad Ghabrial</div>
<div class="subtitle">Algorithms Course Project Proposal &mdash; Topic #15: Exact String Matching on Arabic<br>Repository: <a href="https://github.com/nour714/Algorithms_Project" style="color:#0d9488; text-decoration:none;">https://github.com/nour714/Algorithms_Project</a></div>

<h2>1. Research Question and Hypotheses</h2>
<div class="callout"><strong>Research Question:</strong> Do KMP, Boyer&ndash;Moore&ndash;Horspool, and Aho&ndash;Corasick rank differently on Arabic UTF-8 text than on English, and does operating on raw UTF-8 bytes versus decoded Unicode code points change their throughput and memory trade-offs?</div>
<p><strong>Hypotheses:</strong></p>
<ul>
  <li><strong>H1:</strong> On raw UTF-8 bytes, Boyer&ndash;Moore&ndash;Horspool (BMH) suffers shift degradation on Arabic compared to English because nearly every Arabic character is a 2-byte sequence starting with <code>0xD8</code> or <code>0xD9</code>, causing frequent bad-character collisions.</li>
  <li><strong>H2:</strong> Decoding to UTF-32 code points restores BMH&rsquo;s shift distances (fewer comparisons), but increases memory bandwidth, creating a crossover pattern length <em>m</em> between byte-level and code-point BMH.</li>
  <li><strong>H3:</strong> For multi-pattern matching, byte-level Aho&ndash;Corasick uses dense 256-entry transition tables with high cache locality, whereas code-point Aho&ndash;Corasick uses compact sparse transitions, reversing the speed/memory trade-off as the pattern count <em>k</em> grows.</li>
</ul>

<h2>2. Algorithms, Baselines, and Ablations</h2>
<p>All algorithms will be implemented in modern <strong>C++20</strong> and compiled with <code>-O3</code> under identical hardware, compiler, and optimization flags:</p>
<ul>
  <li><strong>Team Implementations (Bytes &amp; Code Points):</strong> (0) Naive linear-scan baseline (<em>O(nm)</em>, extending Chapter 2 Linear Search); (1) Knuth&ndash;Morris&ndash;Pratt (KMP) [1]; (2) Boyer&ndash;Moore&ndash;Horspool (BMH) [3]; (3) Aho&ndash;Corasick [4] with both dense byte transitions and compact sorted code-point transitions (searched via Binary Search).</li>
  <li><strong>State-of-the-Art Library Baselines:</strong> <code>std::string::find</code> and C++17 <code>std::boyer_moore_horspool_searcher</code>.</li>
  <li><strong>Ablations:</strong> (i) UTF-8 bytes vs. UTF-32 code points (including one-time decoding cost); (ii) Arabic text with diacritics (tashkeel) vs. stripped diacritics; (iii) pattern length <em>m</em> &isin; {{4, 8, 16, 32}} characters; (iv) multi-pattern set size <em>k</em> &isin; {{10, 50, 100, 500, 1000}}.</li>
</ul>

<h2>3. Benchmarks and Experimental Methodology</h2>
<p><strong>Benchmark Corpora:</strong> We evaluate on real verse-parallel Arabic and English texts from <strong>Tanzil.net</strong>:</p>
<ol>
  <li><strong>Arabic:</strong> Quran text (both diacritized and plain versions, 1.34 MB and 780 KB base) tiled for stable millisecond timings above L2 cache.</li>
  <li><strong>English (Control):</strong> Parallel English Sahih International translation (898 KB base) from Tanzil.net to eliminate genre and topic bias.</li>
</ol>
<p><strong>Correctness, Timing, and Statistics:</strong></p>
<ul>
  <li><strong>Correctness First:</strong> Every solver&rsquo;s exact match count (including overlapping matches) is verified against <code>std::string::find</code> on 100% of test patterns before timing.</li>
  <li><strong>Measures:</strong> We report (1) search throughput (MB/s and ms), (2) automaton memory footprint (KB/MB), and (3) character comparisons and BMH average shift step. File I/O is excluded from timing.</li>
  <li><strong>Protocol:</strong> After warm-up, every measurement is repeated at least 5 times with fixed random seed (<code>seed=42</code>); we report <strong>median</strong> and <strong>IQR</strong>. Paired comparisons use the <strong>Wilcoxon signed-rank test</strong> with reported <em>p</em>-values.</li>
  <li><strong>Scaling and Case Analysis:</strong> We plot log&ndash;log scaling against text size <em>n</em> (comparing against <em>O(n+m)</em>) and analyze at least three concrete Arabic patterns.</li>
</ul>

<h2>4. Related Work</h2>
<p>Exact string matching builds on linear-time prefix-function matching by <strong>Knuth, Morris, and Pratt</strong> [1], right-to-left skipping by <strong>Boyer and Moore</strong> [2] and its simplified bad-character variant by <strong>Horspool</strong> [3], and multi-pattern automaton matching by <strong>Aho and Corasick</strong> [4]. Comprehensive experimental taxonomies by <strong>Navarro and Raffinot</strong> [5] and <strong>Faro and Lecroq</strong> [6] evaluate dozens of algorithms primarily on ASCII English, DNA, and binary alphabets. However, multi-byte UTF-8 encodings of non-Latin scripts such as Arabic introduce structural byte-frequency skew (<code>0xD8</code>/<code>0xD9</code> prefixes and optional combining diacritics) that alters shift-table behavior and cache efficiency&mdash;a gap our study systematically measures and explains.</p>

<h2>5. Team Work Split</h2>
<table>
  <thead><tr><th style="width:28%">Member</th><th style="width:24%">Role</th><th>Owned Components and Deliverables</th></tr></thead>
  <tbody>
    <tr><td>Nour El-Din Wael</td><td>Naive, KMP &amp; Oracle</td><td>Naive (Ch. 2) and KMP (UTF-8 bytes &amp; UTF-32 code points), exact match verifier against STL oracle.</td></tr>
    <tr><td>Yasser Walid</td><td>Boyer&ndash;Moore&ndash;Horspool</td><td>BMH (bytes &amp; code points), shift-distance instrumentation analyzing <code>0xD8</code>/<code>0xD9</code> byte skew.</td></tr>
    <tr><td>Ibrahim Abdelsalam</td><td>Aho&ndash;Corasick</td><td>Multi-pattern Aho&ndash;Corasick (dense 256-byte DFA vs. compact binary-search trie) and memory profiling.</td></tr>
    <tr><td>Nasr El-Din Ibrahim</td><td>Corpora &amp; Baselines</td><td>Tanzil Arabic/English pipeline, pattern generator, diacritics stripper, STL library baselines.</td></tr>
    <tr><td>John Asaad</td><td>Harness, Stats &amp; Paper</td><td>C++ benchmarking harness, Wilcoxon tests, log&ndash;log plots, case studies, and paper assembly.</td></tr>
  </tbody>
</table>

<h2>References</h2>
<div class="refs"><ol>
  <li>D. E. Knuth, J. H. Morris, Jr., and V. R. Pratt. Fast pattern matching in strings. <em>SIAM J. Comput.</em>, 6(2):323&ndash;350, 1977.</li>
  <li>R. S. Boyer and J. S. Moore. A fast string searching algorithm. <em>Commun. ACM</em>, 20(10):762&ndash;772, 1977.</li>
  <li>R. N. Horspool. Practical fast searching in strings. <em>Softw. Pract. Exper.</em>, 10(6):501&ndash;506, 1980.</li>
  <li>A. V. Aho and M. J. Corasick. Efficient string matching: An aid to bibliographic search. <em>Commun. ACM</em>, 18(6):333&ndash;340, 1975.</li>
  <li>G. Navarro and M. Raffinot. <em>Flexible Pattern Matching in Strings</em>. Cambridge University Press, 2002.</li>
  <li>S. Faro and T. Lecroq. The exact online string matching problem: A review of the most recent results. <em>ACM Comput. Surv.</em>, 45(2):13:1&ndash;13:42, 2013.</li>
</ol></div>
</body></html>
"""

PROGRESS_HTML = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>{BASE_CSS}</style></head><body>
<h1 class="doc-title">Progress Report (Week 5):<br>Exact String Matching on Arabic UTF-8</h1>
<div class="authors">Nour El-Din Wael Abdelraouf Mohamed &bull; Yasser Walid Abdelgawad Elmahdy &bull; Ibrahim Abdelsalam Mahmoud<br>Nasr El-Din Ibrahim Elsayed &bull; John Asaad Ghabrial</div>
<div class="subtitle">Algorithms Course Project Progress Report &mdash; Topic #15: Exact String Matching on Arabic<br>Repository: <a href="https://github.com/nour714/Algorithms_Project" style="color:#0d9488; text-decoration:none;">https://github.com/nour714/Algorithms_Project</a></div>

<h2>1. Working Implementations and Correctness Verification</h2>
<p>All planned algorithms are implemented in C++20 (<code>include/</code>), compiled with <strong>Clang 22.1.8</strong> (<code>-std=c++20 -O3</code>, <code>x86_64-unknown-windows-gnu</code>), and verified against <code>std::string_view::find</code> as an exact oracle before timing (<code>src/test_correctness.cpp</code>).</p>
<table>
  <thead><tr><th>Component</th><th>Owner</th><th class="ctr">Status</th></tr></thead>
  <tbody>
    <tr><td><code>utf8_utils.hpp</code> (UTF-8 &harr; UTF-32 decoder, diacritics stripper)</td><td>Shared</td><td class="ctr"><strong>Verified</strong></td></tr>
    <tr><td><code>naive.hpp</code> (Ch. 2 linear scan) &amp; <code>kmp.hpp</code> (Bytes + CodePoints)</td><td>Nour El-Din Wael</td><td class="ctr"><strong>Verified</strong></td></tr>
    <tr><td><code>bmh.hpp</code> (256-byte vs. 2,048-entry Unicode table + shift counter)</td><td>Yasser Walid</td><td class="ctr"><strong>Verified</strong></td></tr>
    <tr><td><code>aho_corasick.hpp</code> (Dense 256 DFA vs. binary-search sorted trie)</td><td>Ibrahim Abdelsalam</td><td class="ctr"><strong>Verified</strong></td></tr>
    <tr><td><code>download_data.py</code> &amp; <code>prepare_patterns.py</code> (Tanzil corpora)</td><td>Nasr El-Din Ibrahim</td><td class="ctr"><strong>Verified</strong></td></tr>
    <tr><td><code>main_bench.cpp</code> &amp; <code>analyze.py</code> (Harness, Wilcoxon, plots)</td><td>John Asaad</td><td class="ctr"><strong>Verified</strong></td></tr>
  </tbody>
</table>
<p><strong>Correctness Test Output (<code>test_correctness.exe</code>):</strong> Passed 100% of overlapping exact-match counts across Arabic UTF-8 (6 patterns, 7 matches), Arabic stripped diacritics (4 patterns, 9 matches), and English ASCII (5 patterns, 4 matches).</p>

<h2>2. Benchmarking Harness and Baseline Validation</h2>
<ul>
  <li><strong>Machine:</strong> Intel Core i7-8850H @ 2.60 GHz (6 cores / 12 threads), 31.8 GB RAM, Windows 11 Pro (<code>10.0.26300</code>).</li>
  <li><strong>Parallel Corpora (Tanzil.net):</strong> <code>quran_clean</code> (780 KB base; <strong>42.33%</strong> <code>0xD8/0xD9</code>), <code>quran_diacritized</code> (1.34 MB base; <strong>45.51%</strong> <code>0xD8/0xD9</code>), and <code>english_sahih</code> (898 KB base; <strong>0.00%</strong> <code>0xD8/0xD9</code>), tiled 6&times;&ndash;8&times; (6.0&ndash;7.7 MB) for stable millisecond timings.</li>
  <li><strong>Protocol:</strong> File I/O excluded; warm-up + 5 repetitions across 100 stratified patterns (<em>m</em> &isin; {{4, 8, 16, 32}}, <code>seed=42</code>). Reports median and IQR throughput (UTF-8 MB/s).</li>
  <li><strong>Literature Check:</strong> On English ASCII, <code>STL_BMH</code> (2,078.3 MB/s) and <code>BMH_Bytes</code> (1,893.7 MB/s) beat <code>KMP_Bytes</code> (637.9 MB/s) by <strong>2.95&times;</strong>, consistent with Faro &amp; Lecroq (2013) where Horspool exceeds KMP by 2&times;&ndash;4&times; on natural-language English prose.</li>
</ul>

<h2>3. Preliminary Comparison Results</h2>
<table>
  <thead><tr><th>Algorithm</th><th class="num">english_sahih (MB/s)</th><th class="num">quran_clean (MB/s)</th><th class="num">quran_diacritized (MB/s)</th></tr></thead>
  <tbody>
    <tr><td><code>STL_BMH</code> (baseline)</td><td class="num"><strong>2,078.3</strong></td><td class="num"><strong>2,839.8</strong></td><td class="num"><strong>2,887.2</strong></td></tr>
    <tr><td><code>BMH_CodePoints</code></td><td class="num">1,582.1</td><td class="num">2,759.7</td><td class="num">2,832.5</td></tr>
    <tr><td><code>BMH_Bytes</code></td><td class="num">1,893.7</td><td class="num">2,443.8</td><td class="num">2,560.1</td></tr>
    <tr><td><code>KMP_CodePoints</code></td><td class="num">849.5</td><td class="num">1,502.1</td><td class="num">1,541.2</td></tr>
    <tr><td><code>Naive_Bytes</code></td><td class="num">655.0</td><td class="num">346.3</td><td class="num">377.5</td></tr>
    <tr><td><code>STL_find</code> (baseline)</td><td class="num">1,033.7</td><td class="num">310.9</td><td class="num">275.7</td></tr>
    <tr><td><code>KMP_Bytes</code></td><td class="num">637.9</td><td class="num">305.7</td><td class="num">316.1</td></tr>
  </tbody>
</table>
<p><strong>Key Early Finding:</strong> The ranking <em>reverses</em> between English and Arabic. On English, <code>BMH_Bytes</code> beats <code>BMH_CodePoints</code> (0.84&times;, <em>p</em> = 3.37 &times; 10<sup>&minus;16</sup>). On Arabic, <code>BMH_CodePoints</code> beats <code>BMH_Bytes</code> (1.13&times;, <em>p</em> = 2.08 &times; 10<sup>&minus;5</sup>), <code>KMP_CodePoints</code> beats <code>KMP_Bytes</code> by <strong>4.91&times;</strong> (<em>p</em> = 3.90 &times; 10<sup>&minus;18</sup>), and <code>STL_find</code> collapses from 1,033.7 MB/s to 275.7&ndash;310.9 MB/s due to <code>0xD8/0xD9</code> first-byte collisions.</p>

<div style="text-align:center; margin-top:8pt;">
  <img src="{FIG_DIR}/fig1_throughput_ranking.png" style="width:86%; border:0.4pt solid #cbd5e1;">
  <div class="caption" style="text-align:center;">Figure 1: Preliminary single-pattern median throughput (MB/s) across parallel Tanzil corpora (error bars = IQR/2).</div>
</div>

<h2>4. Plan for Remaining Weeks (Weeks 6&ndash;8)</h2>
<ul>
  <li><strong>Week 6:</strong> Complete multi-pattern Aho&ndash;Corasick sweeps (<em>k</em> = 10 &hellip; 1,000), UTF-8&rarr;UTF-32 decode-time ablation, pattern-length crossover table, log&ndash;log scaling plots, and 4 concrete Arabic case studies.</li>
  <li><strong>Week 7:</strong> Draft the complete 8&ndash;12 page LIPIcs final paper (all 8 sections, 12 verified references, Author Contributions, AI Usage statement) and polish figures/tables.</li>
  <li><strong>Week 8:</strong> Finalize the public GitHub repository with one-command <code>run_all.ps1</code>, build the 10-slide PowerPoint presentation, and rehearse (2 minutes per member + 5-minute Q&amp;A).</li>
</ul>
</body></html>
"""

FINAL_PAPER_HTML = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>{BASE_CSS}{LIPICS_EXTRA_CSS}</style></head><body>
<div class="lipics-banner">
  <div class="lipics-kicker">Algorithms Course Project &bull; Topic #15 &bull; Experimental Study</div>
  <h1 class="lipics-title">Bytes vs. Code Points in Arabic UTF-8: An Experimental Study of Exact String Matching Algorithms</h1>
  <div class="authors-grid">
    <span class="author-item">Nour El-Din Wael Abdelraouf Mohamed</span>
    <span class="author-item">Yasser Walid Abdelgawad Elmahdy</span>
    <span class="author-item">Ibrahim Abdelsalam Mahmoud</span>
    <span class="author-item">Nasr El-Din Ibrahim Elsayed</span>
    <span class="author-item">John Asaad Ghabrial</span>
  </div>
  <div class="lipics-affil"><strong>Repository:</strong> <a href="https://github.com/nour714/Algorithms_Project" style="color:#0d9488; text-decoration:none;">https://github.com/nour714/Algorithms_Project</a></div>
</div>

<div class="abstract-box">
  <h4>Abstract</h4>
  <p>Exact string matching algorithms are routinely benchmarked on ASCII English, DNA, or random alphabets, leaving multi-byte UTF-8 encodings of non-Latin scripts underexplored. In Arabic UTF-8, nearly every letter and diacritic is a two-byte sequence starting with <code>0xD8</code> or <code>0xD9</code>&mdash;accounting for 42.33% of plain Arabic text and 45.51% of diacritized Arabic text in our parallel Tanzil corpora, versus 0.00% in English. We implement and benchmark Naive linear scan, Knuth&ndash;Morris&ndash;Pratt (KMP), Boyer&ndash;Moore&ndash;Horspool (BMH), and Aho&ndash;Corasick in C++20 (<code>Clang 22.1.8 -O3</code>) on both raw UTF-8 bytes and decoded UTF-32 code points, alongside C++ STL baselines (<code>std::string::find</code> and <code>std::boyer_moore_horspool_searcher</code>). Across 100 stratified patterns and 5 repetitions per query, algorithm rankings reverse between English and Arabic: on English, byte-level BMH outperforms code-point BMH (1,893.7 vs. 1,582.1 MB/s, <em>p</em> = 3.37 &times; 10<sup>&minus;16</sup>), whereas on Arabic, code-point BMH beats byte-level BMH overall (2,759.7 vs. 2,443.8 MB/s, <em>p</em> = 2.08 &times; 10<sup>&minus;5</sup>), with a crossover between <em>m</em> = 8 and <em>m</em> = 16 code points. Most strikingly, <code>KMP_CodePoints</code> beats <code>KMP_Bytes</code> by <strong>4.91&times;</strong> on plain Arabic (<em>p</em> = 3.90 &times; 10<sup>&minus;18</sup>), and <code>std::string::find</code> collapses from 1,033.7 MB/s on English to 275.7&ndash;310.9 MB/s on Arabic. For multi-pattern search (<em>k</em> = 1,000), dense byte-level Aho&ndash;Corasick is 2.33&times; faster than a compact sorted-vector code-point trie (188.3 vs. 80.7 MB/s) but consumes <strong>55.4&times; more memory</strong> (8.06 MB vs. 149.0 KB).</p>
</div>
<div class="meta-line"><strong>2012 ACM Subject Classification:</strong> Theory of computation &rarr; Pattern matching</div>
<div class="meta-line"><strong>Keywords and phrases:</strong> Exact string matching, Arabic UTF-8, KMP, Boyer&ndash;Moore&ndash;Horspool, Aho&ndash;Corasick, experimental algorithmics</div>

<h2><span class="secnum">1</span>Introduction</h2>
<p>Exact string matching&mdash;finding all occurrences of a pattern <em>P</em> of length <em>m</em> inside a text <em>T</em> of length <em>n</em>&mdash;is a foundational building block in text editors, search engines, log analyzers, and digital humanities. While classical worst-case analysis separates naive <em>O(nm)</em> scanning from linear-time <em>O(n+m)</em> algorithms such as KMP [8] and sublinear-average algorithms such as Boyer&ndash;Moore&ndash;Horspool (BMH) [5], real-world performance depends heavily on alphabet distribution, CPU branch prediction, and memory-hierarchy behavior [4].</p>
<p>Modern software stores multilingual text almost universally in <strong>UTF-8</strong>. Unlike ASCII English (1 byte per character), Arabic letters reside in the Unicode block <code>U+0600&ndash;U+06FF</code>, encoding each character into <strong>two bytes</strong> whose leading byte is almost always <code>0xD8</code> or <code>0xD9</code>. Optional combining diacritics (<em>tashkeel</em>) add further two-byte sequences with the same prefix. Because byte-oriented search routines treat every byte as an independent symbol, this severe byte-frequency skew violates the near-uniform alphabet assumption behind many heuristic optimizations.</p>
<div class="callout"><strong>Research Question.</strong> Do KMP, Boyer&ndash;Moore&ndash;Horspool, and Aho&ndash;Corasick rank differently on Arabic UTF-8 text than on English, and does operating on raw UTF-8 bytes versus decoded Unicode code points matter?</div>
<p><strong>Contributions.</strong></p>
<ul>
  <li>We construct a strictly parallel Arabic&ndash;English benchmark from Tanzil.net (plain Arabic, diacritized Arabic, and English Sahih International) with stratified single-pattern sets (<em>m</em> &isin; {{4, 8, 16, 32}}) and multi-pattern dictionaries (<em>k</em> &isin; {{10, 50, 100, 500, 1000}}).</li>
  <li>We provide clean, verified C++20 (<code>-O3</code>) implementations of Naive, KMP, BMH, and Aho&ndash;Corasick on both UTF-8 bytes and UTF-32 code points, compared against C++ STL baselines.</li>
  <li>We empirically demonstrate statistically significant ranking reversals (<em>p</em> &lt; 10<sup>&minus;4</sup> via Wilcoxon signed-rank tests), identify the exact pattern-length crossover (<em>m</em> &isin; [8, 16]) between byte and code-point BMH on Arabic, and quantify the break-even cost of UTF-8&rarr;UTF-32 decoding.</li>
  <li>We analyze the speed&ndash;memory trade-off of Aho&ndash;Corasick (<em>k</em> up to 1,000), verify <em>O(n)</em> scaling on log&ndash;log plots, and examine four concrete Arabic case studies including Unicode diacritic ordering.</li>
</ul>

<h2><span class="secnum">2</span>Related Work</h2>
<p><strong>Classical Single-Pattern Matching.</strong> The naive sliding-window algorithm runs in <em>O(nm)</em> worst-case time, directly extending linear search. <strong>Knuth, Morris, and Pratt</strong> [8] eliminated redundant comparisons via a prefix function (<code>lps</code> array), achieving <em>O(n+m)</em> worst-case time. <strong>Boyer and Moore</strong> [2] introduced right-to-left comparison with bad-character and good-suffix heuristics, later simplified by <strong>Horspool</strong> [5] using only the bad-character shift of the rightmost window symbol. <strong>Sunday</strong> [12] (Quick Search) further inspected the byte immediately following the window, while <strong>Karp and Rabin</strong> [7] applied rolling hashes.</p>
<p><strong>Multi-Pattern Matching.</strong> <strong>Aho and Corasick</strong> [1] generalized KMP to a set of <em>k</em> patterns by constructing a trie augmented with failure links, scanning the text in a single pass. Subsequent work such as <strong>Commentz-Walter</strong> [3] combined Boyer&ndash;Moore skipping with multi-pattern tries, and <strong>Kanda et al.</strong> [6] engineered double-array tries for compact, cache-friendly multi-pattern automata.</p>
<p><strong>Experimental Surveys and Encoding Effects.</strong> Comprehensive benchmarks by <strong>Navarro and Raffinot</strong> [10] and <strong>Faro and Lecroq</strong> [4] evaluated dozens of online string-matching algorithms across English prose, DNA, protein sequences, and random binary data. Hardware-aware engineering studies (e.g., <strong>Mu&lstrok;a</strong> [9] on SIMD substring search) highlight how first-byte frequency governs branch mispredictions and SIMD filtering. The original UTF-8 design paper by <strong>Pike and Thompson</strong> [11] highlighted UTF-8&rsquo;s self-synchronizing property that allows byte-level exact matching without false cross-boundary hits, yet prior experimental comparisons rarely isolate Arabic&rsquo;s extreme <code>0xD8</code>/<code>0xD9</code> byte skew against a verse-parallel English baseline. Our study fills this gap with rigorous paired statistical testing and decoding-cost ablations.</p>

<h2><span class="secnum">3</span>Algorithms and Implementation</h2>
<p>All solvers are implemented in C++20 and compiled with <code>Clang 22.1.8</code> using <code>-std=c++20 -O3</code>. Every algorithm counts <em>all</em> matches including overlapping occurrences and records exact character/byte comparisons. Table 1 summarizes their theoretical complexity and engineering data layouts.</p>

<table>
  <thead><tr><th>Algorithm</th><th>Preprocess</th><th>Search (Avg)</th><th>Search (Worst)</th><th>Extra Space</th></tr></thead>
  <tbody>
    <tr><td><code>Naive_Bytes</code></td><td><em>O(1)</em></td><td><em>O(n)</em></td><td><em>O(nm)</em></td><td><em>O(1)</em></td></tr>
    <tr><td><code>KMP_Bytes / CP</code></td><td><em>O(m)</em></td><td><em>O(n)</em></td><td><em>O(n)</em></td><td><em>O(m)</em> (<code>lps</code>)</td></tr>
    <tr><td><code>BMH_Bytes</code></td><td><em>O(m + 256)</em></td><td><em>O(n / min(m, 256))</em></td><td><em>O(nm)</em></td><td>2 KB array</td></tr>
    <tr><td><code>BMH_CodePoints</code></td><td><em>O(m + 2048)</em></td><td><em>O(n / min(m, |&Sigma;|))</em></td><td><em>O(nm)</em></td><td>16 KB + map</td></tr>
    <tr><td><code>AC_Bytes</code></td><td><em>O(256 S)</em></td><td><em>O(n)</em></td><td><em>O(n)</em></td><td>256<em>S</em> &times; 4 B</td></tr>
    <tr><td><code>AC_CodePoints</code></td><td><em>O(S log d)</em></td><td><em>O(n log d)</em></td><td><em>O(n log d)</em></td><td><em>O(S)</em> sorted vec</td></tr>
  </tbody>
</table>
<div class="caption"><strong>Table 1:</strong> Theoretical complexity and memory layout of evaluated algorithms. Here <em>n</em> is text length, <em>m</em> is pattern length, <em>S</em> is total Aho&ndash;Corasick states, <em>d</em> is node out-degree, and |&Sigma;| is alphabet size (256 for bytes).</div>

<ul>
  <li><strong>Naive (<code>Naive_Bytes</code>):</strong> Textbook sliding window directly matching our course&rsquo;s Chapter 2 linear-scan paradigm.</li>
  <li><strong>KMP (<code>KMP_Bytes</code>, <code>KMP_CodePoints</code>):</strong> Precomputes the longest proper prefix-suffix (<code>lps</code>) array of length <em>m</em>, then scans <em>T</em> without moving the text index backward. Templated over <code>char</code> (UTF-8 bytes) and <code>char32_t</code> (UTF-32 code points).</li>
  <li><strong>BMH (<code>BMH_Bytes</code>, <code>BMH_CodePoints</code>):</strong> Compares right-to-left and shifts using the bad-character table indexed by <em>T[i+m&minus;1]</em>. <code>BMH_Bytes</code> uses a dense 256-entry <code>std::array&lt;size_t, 256&gt;</code> (2 KB). <code>BMH_CodePoints</code> uses a 2,048-entry direct table (16 KB, covering ASCII plus the entire Arabic block <code>U+0600&ndash;U+06FF</code>) with an <code>std::unordered_map</code> overflow fallback for rarer Unicode code points. We also instrument the average shift length per step.</li>
  <li><strong>Aho&ndash;Corasick (<code>AC_Bytes</code>, <code>AC_CodePoints</code>):</strong> <code>AC_Bytes</code> builds a full DFA with a dense 256-entry <code>uint32_t</code> transition array per state (<em>O(1)</em> lookup per byte, &approx;1,032 bytes/state). <code>AC_CodePoints</code> stores only populated outgoing edges in a sorted <code>std::vector&lt;pair&lt;char32_t, uint32_t&gt;&gt;</code> per state, queried via <strong>binary search</strong> (<code>std::lower_bound</code>, matching Chapter 2).</li>
  <li><strong>STL Baselines:</strong> <code>STL_find</code> (<code>std::string_view::find</code>) and <code>STL_BMH</code> (C++17 <code>std::boyer_moore_horspool_searcher</code> via <code>std::search</code>).</li>
  <li><strong>UTF-8/UTF-32 Decoder &amp; Diacritics Stripper:</strong> Implemented in <code>utf8_utils.hpp</code> with no external dependencies, removing Arabic combining marks (<code>U+064B..U+065F</code>, <code>U+0670</code>, <code>U+0610..U+061A</code>, <code>U+06D6..U+06ED</code>).</li>
</ul>

<h2><span class="secnum">4</span>Experimental Setup</h2>
<p><strong>Hardware and Toolchain.</strong> All experiments ran on a single machine: Intel Core i7-8850H @ 2.60 GHz (6 cores / 12 threads), 31.8 GB RAM, Microsoft Windows 11 Pro (10.0.26300), compiled with <code>Clang 22.1.8</code> (<code>x86_64-unknown-windows-gnu</code>) using <code>-std=c++20 -O3</code>. Statistical analysis and plotting used Python 3.13.5 (<code>pandas</code>, <code>numpy</code>, <code>scipy</code>, <code>matplotlib</code>).</p>
<p><strong>Corpora.</strong> To eliminate genre and topic confounding, we use verse-parallel texts from <strong>Tanzil.net</strong> (metadata headers stripped) summarized in Table 2. For stable millisecond-level timings that exceed L2 cache, corpora are tiled 8&times; (<code>quran_clean</code>, <code>english_sahih</code>) or 6&times; (<code>quran_diacritized</code>) during main benchmarks, and 16&times; for log&ndash;log scaling sweeps.</p>

<table>
  <thead><tr><th>Corpus</th><th class="num">Base Bytes</th><th class="num">Base Chars</th><th class="num">Bytes/Char</th><th class="num">Bench Size (MB)</th><th class="num">0xD8/0xD9 Share</th></tr></thead>
  <tbody>
    <tr><td><code>quran_clean</code> (AR)</td><td class="num">780,062</td><td class="num">447,225</td><td class="num">1.74</td><td class="num">6.00 (&times;8)</td><td class="num">42.33%</td></tr>
    <tr><td><code>quran_diacritized</code> (AR)</td><td class="num">1,336,982</td><td class="num">725,685</td><td class="num">1.84</td><td class="num">7.69 (&times;6)</td><td class="num"><strong>45.51%</strong></td></tr>
    <tr><td><code>english_sahih</code> (EN)</td><td class="num">897,723</td><td class="num">897,723</td><td class="num">1.00</td><td class="num">6.90 (&times;8)</td><td class="num">0.00%</td></tr>
  </tbody>
</table>
<div class="caption"><strong>Table 2:</strong> Benchmark corpora statistics (base files from Tanzil.net and tiled benchmark buffers). Nearly half of all bytes in Arabic UTF-8 are just <code>0xD8</code> or <code>0xD9</code>.</div>

<p><strong>Queries and Timing Protocol.</strong> Using a fixed seed (<code>seed=42</code>), we sample 100 single patterns per corpus (25 each of lengths <em>m</em> &isin; {{4, 8, 16, 32}} code points, excluding newlines and delimiter bars) and extract the top 1,000 most frequent words (length &ge; 3) for Aho&ndash;Corasick sweeps (<em>k</em> &isin; {{10, 50, 100, 500, 1000}}). Every solver passes 100% exact match-count verification against <code>std::string_view::find</code> both in <code>test_correctness</code> and on every benchmarked pattern. File I/O and preprocessing are excluded from query timing. After one unrecorded warm-up pass, each query is repeated 5 times with <code>std::chrono::steady_clock</code>; we take the per-pattern median across repetitions and report the <strong>median</strong> and <strong>IQR</strong> of throughput (measured in UTF-8 MB/s so byte and code-point solvers are compared on equal semantic work). Paired comparisons use the two-sided <strong>Wilcoxon signed-rank test</strong> (<em>N</em> = 100).</p>

<h2><span class="secnum">5</span>Results</h2>
<h3>5.1 Single-Pattern Throughput and Ranking</h3>
<p>Table 3 and Figure 1 present the main single-pattern results across all three corpora. Best values per corpus are in <strong>bold</strong>.</p>

<table>
  <thead><tr><th>Algorithm</th><th class="num">Median (MB/s)</th><th class="num">IQR (MB/s)</th><th class="num">Med. Time (ms)</th><th class="num">Med. Avg. Shift</th></tr></thead>
  <tbody>
    <tr class="group"><td colspan="5">english_sahih (6.90 MB, ASCII, 0.00% 0xD8/0xD9)</td></tr>
    <tr><td><code>STL_BMH</code></td><td class="num"><strong>2,078.3</strong></td><td class="num">1,912.9</td><td class="num">3.318</td><td class="num">&mdash;</td></tr>
    <tr><td><code>BMH_Bytes</code></td><td class="num">1,893.7</td><td class="num">1,748.1</td><td class="num">3.661</td><td class="num">8.03 B</td></tr>
    <tr><td><code>BMH_CodePoints</code></td><td class="num">1,582.1</td><td class="num">817.7</td><td class="num">4.360</td><td class="num">8.03 cp</td></tr>
    <tr><td><code>STL_find</code></td><td class="num">1,033.7</td><td class="num">1,042.6</td><td class="num">6.672</td><td class="num">&mdash;</td></tr>
    <tr><td><code>KMP_CodePoints</code></td><td class="num">849.5</td><td class="num">358.4</td><td class="num">8.118</td><td class="num">&mdash;</td></tr>
    <tr><td><code>Naive_Bytes</code></td><td class="num">655.0</td><td class="num">126.9</td><td class="num">10.530</td><td class="num">&mdash;</td></tr>
    <tr><td><code>KMP_Bytes</code></td><td class="num">637.9</td><td class="num">173.5</td><td class="num">10.811</td><td class="num">&mdash;</td></tr>
    <tr class="group"><td colspan="5">quran_clean (6.00 MB, Arabic UTF-8, 42.33% 0xD8/0xD9)</td></tr>
    <tr><td><code>STL_BMH</code></td><td class="num"><strong>2,839.8</strong></td><td class="num">2,049.9</td><td class="num">2.112</td><td class="num">&mdash;</td></tr>
    <tr><td><code>BMH_CodePoints</code></td><td class="num">2,759.7</td><td class="num">1,584.3</td><td class="num">2.174</td><td class="num">8.12 cp</td></tr>
    <tr><td><code>BMH_Bytes</code></td><td class="num">2,443.8</td><td class="num">2,148.2</td><td class="num">2.455</td><td class="num">11.53 B</td></tr>
    <tr><td><code>KMP_CodePoints</code></td><td class="num">1,502.1</td><td class="num">882.7</td><td class="num">3.994</td><td class="num">&mdash;</td></tr>
    <tr><td><code>Naive_Bytes</code></td><td class="num">346.3</td><td class="num">54.4</td><td class="num">17.321</td><td class="num">&mdash;</td></tr>
    <tr><td><code>STL_find</code></td><td class="num">310.9</td><td class="num">70.9</td><td class="num">19.297</td><td class="num">&mdash;</td></tr>
    <tr><td><code>KMP_Bytes</code></td><td class="num">305.7</td><td class="num">49.4</td><td class="num">19.622</td><td class="num">&mdash;</td></tr>
    <tr class="group"><td colspan="5">quran_diacritized (7.69 MB, Arabic UTF-8, 45.51% 0xD8/0xD9)</td></tr>
    <tr><td><code>STL_BMH</code></td><td class="num"><strong>2,887.2</strong></td><td class="num">1,949.4</td><td class="num">2.662</td><td class="num">&mdash;</td></tr>
    <tr><td><code>BMH_CodePoints</code></td><td class="num">2,832.5</td><td class="num">1,703.8</td><td class="num">2.714</td><td class="num">8.18 cp</td></tr>
    <tr><td><code>BMH_Bytes</code></td><td class="num">2,560.1</td><td class="num">1,978.5</td><td class="num">3.002</td><td class="num">11.78 B</td></tr>
    <tr><td><code>KMP_CodePoints</code></td><td class="num">1,541.2</td><td class="num">675.9</td><td class="num">4.987</td><td class="num">&mdash;</td></tr>
    <tr><td><code>Naive_Bytes</code></td><td class="num">377.5</td><td class="num">53.2</td><td class="num">20.359</td><td class="num">&mdash;</td></tr>
    <tr><td><code>KMP_Bytes</code></td><td class="num">316.1</td><td class="num">115.5</td><td class="num">24.315</td><td class="num">&mdash;</td></tr>
    <tr><td><code>STL_find</code></td><td class="num">275.7</td><td class="num">156.3</td><td class="num">27.880</td><td class="num">&mdash;</td></tr>
  </tbody>
</table>
<div class="caption"><strong>Table 3:</strong> Single-pattern median throughput (MB/s), IQR, median query time (ms), and BMH average shift across 100 stratified patterns (<em>m</em> &isin; {{4, 8, 16, 32}}).</div>

<div class="fig-wrap">
  <img src="{FIG_DIR}/fig1_throughput_ranking.png">
  <div class="caption"><strong>Figure 1:</strong> Single-pattern median throughput (MB/s) across plain Arabic, diacritized Arabic, and parallel English. Error bars denote IQR/2.</div>
</div>

<h3>5.2 Statistical Significance (Wilcoxon Signed-Rank Tests)</h3>
<p>Table 4 confirms that every key difference is highly statistically significant (<em>p</em> &le; 0.0022, with most <em>p</em> &lt; 10<sup>&minus;5</sup>).</p>
<table>
  <thead><tr><th>Corpus</th><th>Comparison (A vs. B)</th><th class="num">Speedup (B/A)</th><th class="num"><em>p</em>-value</th><th class="ctr">Sig. (&alpha;=0.05)</th></tr></thead>
  <tbody>
    <tr><td><code>english_sahih</code></td><td><code>BMH_Bytes</code> vs. <code>BMH_CodePoints</code></td><td class="num">0.84&times;</td><td class="num">3.37 &times; 10<sup>&minus;16</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>english_sahih</code></td><td><code>KMP_Bytes</code> vs. <code>KMP_CodePoints</code></td><td class="num">1.33&times;</td><td class="num">3.90 &times; 10<sup>&minus;18</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>english_sahih</code></td><td><code>Naive_Bytes</code> vs. <code>KMP_Bytes</code></td><td class="num">0.97&times;</td><td class="num">2.21 &times; 10<sup>&minus;3</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>quran_clean</code></td><td><code>BMH_Bytes</code> vs. <code>BMH_CodePoints</code></td><td class="num">1.13&times;</td><td class="num">2.08 &times; 10<sup>&minus;5</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>quran_clean</code></td><td><code>KMP_Bytes</code> vs. <code>KMP_CodePoints</code></td><td class="num"><strong>4.91&times;</strong></td><td class="num">3.90 &times; 10<sup>&minus;18</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>quran_clean</code></td><td><code>STL_find</code> vs. <code>BMH_Bytes</code></td><td class="num">7.86&times;</td><td class="num">3.90 &times; 10<sup>&minus;18</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>quran_clean</code></td><td><code>Naive_Bytes</code> vs. <code>KMP_Bytes</code></td><td class="num">0.88&times;</td><td class="num">3.90 &times; 10<sup>&minus;18</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>quran_diacritized</code></td><td><code>BMH_Bytes</code> vs. <code>BMH_CodePoints</code></td><td class="num">1.11&times;</td><td class="num">2.77 &times; 10<sup>&minus;9</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>quran_diacritized</code></td><td><code>KMP_Bytes</code> vs. <code>KMP_CodePoints</code></td><td class="num"><strong>4.88&times;</strong></td><td class="num">3.90 &times; 10<sup>&minus;18</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>quran_diacritized</code></td><td><code>STL_find</code> vs. <code>BMH_Bytes</code></td><td class="num"><strong>9.29&times;</strong></td><td class="num">3.90 &times; 10<sup>&minus;18</sup></td><td class="ctr">Yes</td></tr>
    <tr><td><code>quran_diacritized</code></td><td><code>Naive_Bytes</code> vs. <code>KMP_Bytes</code></td><td class="num">0.84&times;</td><td class="num">8.78 &times; 10<sup>&minus;18</sup></td><td class="ctr">Yes</td></tr>
  </tbody>
</table>
<div class="caption"><strong>Table 4:</strong> Paired Wilcoxon signed-rank tests (<em>N</em> = 100 patterns per corpus). Speedup &gt; 1 means the second algorithm is faster.</div>

<h3>5.3 Pattern-Length Crossover, Shift Analysis, and Decode Ablation</h3>
<p>Table 5 and Figure 2 reveal a sharp <strong>crossover</strong> on Arabic (<code>quran_clean</code>): for short patterns (<em>m</em> = 4, 8), <code>BMH_CodePoints</code> beats <code>BMH_Bytes</code> (1,439.9 vs. 1,268.5 MB/s at <em>m</em> = 4; 2,304.6 vs. 1,995.3 MB/s at <em>m</em> = 8). At <em>m</em> = 16 and <em>m</em> = 32, <code>BMH_Bytes</code> takes over (3,322.1 vs. 3,285.0 MB/s and 4,416.2 vs. 3,825.1 MB/s) because longer patterns allow large byte shifts while UTF-32 hits memory-bandwidth limits. On English, <code>BMH_Bytes</code> wins at every length.</p>

<table>
  <thead><tr><th>Corpus</th><th class="num"><em>m</em></th><th class="num">STL_BMH</th><th class="num">BMH_Bytes</th><th class="num">BMH_CP</th><th class="num">KMP_Bytes</th><th class="num">KMP_CP</th><th class="num">STL_find</th></tr></thead>
  <tbody>
    <tr><td><code>english_sahih</code></td><td class="num">4</td><td class="num">1,014.4</td><td class="num"><strong>852.0</strong></td><td class="num">849.8</td><td class="num">633.7</td><td class="num">845.8</td><td class="num">1,011.8</td></tr>
    <tr><td><code>english_sahih</code></td><td class="num">8</td><td class="num">1,806.9</td><td class="num"><strong>1,528.6</strong></td><td class="num">1,383.7</td><td class="num">652.9</td><td class="num">871.6</td><td class="num">1,079.5</td></tr>
    <tr><td><code>english_sahih</code></td><td class="num">16</td><td class="num">2,769.0</td><td class="num"><strong>2,417.5</strong></td><td class="num">1,826.4</td><td class="num">633.3</td><td class="num">829.8</td><td class="num">997.0</td></tr>
    <tr><td><code>english_sahih</code></td><td class="num">32</td><td class="num">3,713.9</td><td class="num"><strong>3,522.5</strong></td><td class="num">2,193.0</td><td class="num">645.4</td><td class="num">882.8</td><td class="num">1,103.6</td></tr>
    <tr><td><code>quran_clean</code></td><td class="num">4</td><td class="num">1,499.6</td><td class="num">1,268.5</td><td class="num"><strong>1,439.9</strong></td><td class="num">299.7</td><td class="num">1,411.9</td><td class="num">297.1</td></tr>
    <tr><td><code>quran_clean</code></td><td class="num">8</td><td class="num">2,309.2</td><td class="num">1,995.3</td><td class="num"><strong>2,304.6</strong></td><td class="num">306.0</td><td class="num">1,554.2</td><td class="num">316.0</td></tr>
    <tr><td><code>quran_clean</code></td><td class="num">16</td><td class="num">3,630.0</td><td class="num"><strong>3,322.1</strong></td><td class="num">3,285.0</td><td class="num">300.3</td><td class="num">1,305.7</td><td class="num">298.2</td></tr>
    <tr><td><code>quran_clean</code></td><td class="num">32</td><td class="num">4,445.7</td><td class="num"><strong>4,416.2</strong></td><td class="num">3,825.1</td><td class="num">312.3</td><td class="num">1,638.3</td><td class="num">318.6</td></tr>
  </tbody>
</table>
<div class="caption"><strong>Table 5:</strong> Median throughput (MB/s) stratified by pattern length <em>m</em> (25 patterns per length). Bold marks the winner between <code>BMH_Bytes</code> and <code>BMH_CodePoints</code>.</div>

<div class="fig-wrap">
  <img src="{FIG_DIR}/fig2_pattern_length.png">
  <div class="caption"><strong>Figure 2:</strong> Median throughput versus pattern length <em>m</em> &isin; {{4, 8, 16, 32}} code points on <code>quran_clean</code> (left) and <code>english_sahih</code> (right).</div>
</div>

<div class="fig-wrap">
  <img src="{FIG_DIR}/fig3_bmh_shift.png" style="max-width:75%;">
  <div class="caption"><strong>Figure 3:</strong> Median BMH average shift step (bytes/shift for <code>BMH_Bytes</code> vs. code points/shift for <code>BMH_CodePoints</code>).</div>
</div>

<table>
  <thead><tr><th>Corpus</th><th class="num">UTF-8 (MB)</th><th class="num">UTF-32 (MB)</th><th class="num">Decode (ms)</th><th class="num"><em>Q*</em> (BMH)</th><th class="num"><em>Q*</em> (KMP)</th></tr></thead>
  <tbody>
    <tr><td><code>quran_clean</code></td><td class="num">6.00</td><td class="num">13.84</td><td class="num">15.49</td><td class="num">56 queries</td><td class="num"><strong>1 query</strong></td></tr>
    <tr><td><code>quran_diacritized</code></td><td class="num">7.69</td><td class="num">16.75</td><td class="num">16.32</td><td class="num">57 queries</td><td class="num"><strong>1 query</strong></td></tr>
    <tr><td><code>english_sahih</code></td><td class="num">6.90</td><td class="num">27.59</td><td class="num">19.98</td><td class="num">Never (slower)</td><td class="num">8 queries</td></tr>
  </tbody>
</table>
<div class="caption"><strong>Table 6:</strong> UTF-8&rarr;UTF-32 decoding overhead ablation and break-even query count <em>Q*</em> required for pre-decoded UTF-32 search to amortize decoding time.</div>

<h3>5.4 Multi-Pattern Aho&ndash;Corasick and Log&ndash;Log Scaling</h3>
<p>Table 7 and Figures 4&ndash;5 show the speed&ndash;memory trade-off of Aho&ndash;Corasick as <em>k</em> grows from 10 to 1,000. Figures 6&ndash;7 confirm linear <em>O(n)</em> scaling on log&ndash;log axes across both Arabic and English.</p>
<table>
  <thead><tr><th>Corpus</th><th class="num"><em>k</em></th><th class="num">AC_Bytes (MB/s)</th><th class="num">AC_Bytes RAM</th><th class="num">AC_CP (MB/s)</th><th class="num">AC_CP RAM</th></tr></thead>
  <tbody>
    <tr><td><code>english_sahih</code></td><td class="num">10</td><td class="num">449.0</td><td class="num">32.2 KB</td><td class="num">108.4</td><td class="num">1.2 KB</td></tr>
    <tr><td><code>english_sahih</code></td><td class="num">100</td><td class="num">389.1</td><td class="num">516.0 KB</td><td class="num">57.6</td><td class="num">18.6 KB</td></tr>
    <tr><td><code>english_sahih</code></td><td class="num">1,000</td><td class="num">206.2</td><td class="num">4.03 MB</td><td class="num">51.4</td><td class="num">155.0 KB</td></tr>
    <tr><td><code>quran_clean</code></td><td class="num">10</td><td class="num">449.3</td><td class="num">64.5 KB</td><td class="num">161.7</td><td class="num">1.2 KB</td></tr>
    <tr><td><code>quran_clean</code></td><td class="num">100</td><td class="num">391.8</td><td class="num">516.0 KB</td><td class="num">89.9</td><td class="num">10.2 KB</td></tr>
    <tr><td><code>quran_clean</code></td><td class="num">1,000</td><td class="num">188.3</td><td class="num"><strong>8.06 MB</strong></td><td class="num">80.7</td><td class="num"><strong>149.0 KB</strong></td></tr>
    <tr><td><code>quran_diacritized</code></td><td class="num">10</td><td class="num">451.3</td><td class="num">129.0 KB</td><td class="num">186.9</td><td class="num">2.3 KB</td></tr>
    <tr><td><code>quran_diacritized</code></td><td class="num">100</td><td class="num">352.0</td><td class="num">1.01 MB</td><td class="num">111.7</td><td class="num">19.3 KB</td></tr>
    <tr><td><code>quran_diacritized</code></td><td class="num">1,000</td><td class="num">161.3</td><td class="num"><strong>8.06 MB</strong></td><td class="num">104.2</td><td class="num"><strong>161.0 KB</strong></td></tr>
  </tbody>
</table>
<div class="caption"><strong>Table 7:</strong> Aho&ndash;Corasick throughput (MB/s) and automaton memory at <em>k</em> = 10, 100, and 1,000.</div>

<div class="fig-wrap">
  <img src="{FIG_DIR}/fig4_ac_quran_clean.png">
  <div class="caption"><strong>Figure 4:</strong> Aho&ndash;Corasick throughput (left) and automaton memory (right) on <code>quran_clean</code> for <em>k</em> &isin; {{10, 50, 100, 500, 1000}}.</div>
</div>
<div class="fig-wrap">
  <img src="{FIG_DIR}/fig4_ac_english_sahih.png">
  <div class="caption"><strong>Figure 5:</strong> Aho&ndash;Corasick throughput (left) and automaton memory (right) on <code>english_sahih</code> for <em>k</em> &isin; {{10, 50, 100, 500, 1000}}.</div>
</div>
<div class="fig-wrap">
  <img src="{FIG_DIR}/fig5_scaling_quran_clean.png" style="max-width:74%;">
  <div class="caption"><strong>Figure 6:</strong> Log&ndash;log scaling of median search time versus text size on <code>quran_clean</code> (up to 12.0 MB) compared against the theoretical <em>O(n)</em> slope.</div>
</div>
<div class="fig-wrap">
  <img src="{FIG_DIR}/fig5_scaling_english_sahih.png" style="max-width:74%;">
  <div class="caption"><strong>Figure 7:</strong> Log&ndash;log scaling of median search time versus text size on <code>english_sahih</code> (up to 13.8 MB) compared against the theoretical <em>O(n)</em> slope.</div>
</div>

<h2><span class="secnum">6</span>Analysis and Case Studies</h2>
<p><strong>Why the Ranking Reverses.</strong> Three hardware-level mechanisms explain our results:</p>
<ol>
  <li><em>First-byte collision collapse in <code>STL_find</code> and <code>KMP_Bytes</code>:</em> In libc++, <code>std::string::find</code> scans for the pattern&rsquo;s first byte before verifying the remainder. On Arabic UTF-8, that first byte is <code>0xD8</code> or <code>0xD9</code>, matching 42.33%&ndash;45.51% of every byte in the file. This triggers an unpredictable branch and fallback check on almost every character, collapsing <code>STL_find</code> from 1,033.7 MB/s (English) to 275.7 MB/s (diacritized Arabic)&mdash;a <strong>3.75&times; drop</strong>. Decoding to UTF-32 eliminates this shared prefix byte, giving <code>KMP_CodePoints</code> a <strong>4.91&times;</strong> speedup over <code>KMP_Bytes</code>.</li>
  <li><em>Memory bandwidth vs. effective shift in BMH:</em> On English, UTF-32 gives the exact same average shift (8.03) while inflating text size 4&times; (6.90 to 27.59 MB), making <code>BMH_Bytes</code> faster (0.84&times; for code points). On Arabic, UTF-32 expands the text by only 2.3&times; (6.00 to 13.84 MB) and increases the effective shift per character (8.12 cp &approx; 14.1 bytes vs. 11.53 bytes for <code>BMH_Bytes</code>), flipping the winner for short patterns (<em>m</em> &le; 8) before memory bandwidth restores <code>BMH_Bytes</code> at <em>m</em> &ge; 16.</li>
  <li><em>Theory&ndash;practice gap (Naive vs. KMP) and cache spilling in AC:</em> Despite KMP&rsquo;s superior <em>O(n+m)</em> worst-case bound, <code>Naive_Bytes</code> consistently beats <code>KMP_Bytes</code> on all three corpora (0.97&times; EN, 0.88&times; AR clean, 0.84&times; AR diacritized) because natural-language mismatches occur at index 0 or 1, making KMP&rsquo;s <code>lps</code> lookup pure overhead. In Aho&ndash;Corasick, <code>AC_Bytes</code> drops from 451.3 MB/s (<em>k</em> = 10, 129 KB, fits in L2 cache) to 161.3 MB/s (<em>k</em> = 1,000, 8.06 MB, spills out of L2/L3 cache).</li>
</ol>

<p><strong>Concrete Case Studies.</strong></p>
<ol>
  <li><em>Frequent word &ldquo;Allah&rdquo; (Arabic vs. English):</em> On Arabic (<code>quran_clean</code>, 4 cp / 8 B, 21,336 matches), <code>BMH_CodePoints</code> achieves 1,554.2 MB/s vs. <code>BMH_Bytes</code> at 1,381.7 MB/s and <code>KMP_Bytes</code> at 294.8 MB/s. On English (<code>english_sahih</code>, 5 B, 23,784 matches), <code>BMH_Bytes</code> wins (1,161.0 vs. 1,074.6 MB/s) and <code>KMP_Bytes</code> jumps to 845.4 MB/s&mdash;nearly 3&times; faster than on Arabic.</li>
  <li><em>Long plain phrase (Basmala, 22 cp / 41 B, 912 matches):</em> Both BMH variants exceed 3 GB/s (<code>BMH_CodePoints</code>: 3,334.8 MB/s, 334,560 comparisons; <code>BMH_Bytes</code>: 3,019.1 MB/s, 499,944 comparisons), while <code>KMP_Bytes</code> remains at 341.3 MB/s (7.64M comparisons).</li>
  <li><em>Absent phrase (15 cp / 29 B, 0 matches):</em> <code>BMH_Bytes</code> reaches 3,438.6 MB/s (avg. shift 13.22 B), slightly edging out <code>BMH_CodePoints</code> (3,333.1 MB/s) as memory bandwidth dominates when no matches trigger full comparisons.</li>
  <li><em>Unicode diacritic-ordering pitfall:</em> Searching for <em>Ar-Raheem</em> with hand-typed diacritics (10 cp / 20 B) yielded <strong>0 matches</strong> on <code>quran_diacritized</code> because of differing combining-mark ordering (<em>shadda+fatha</em> vs. <em>fatha+shadda</em>) in UTF-8&mdash;highlighting that real Arabic search requires Unicode canonical normalization (NFC) or diacritic stripping before exact matching.</li>
</ol>

<h2><span class="secnum">7</span>Conclusion and Limitations</h2>
<p><strong>Answer to Research Question.</strong> <em>Yes:</em> KMP, BMH, Aho&ndash;Corasick, and standard library routines rank differently on Arabic UTF-8 than on English, and the choice between bytes and code points has a large, statistically significant impact. Because <code>0xD8</code>/<code>0xD9</code> constitute 42%&ndash;46% of Arabic UTF-8 bytes, first-byte-oriented algorithms (<code>std::string::find</code> and <code>KMP_Bytes</code>) degrade sharply, whereas BMH (especially <code>STL_BMH</code> and <code>BMH_CodePoints</code>) remains above 2.4&ndash;2.9 GB/s. Pre-decoding to UTF-32 pays off immediately (1 query) for KMP, after &approx;56 queries for BMH, and reduces Aho&ndash;Corasick RAM by over 50&times; at <em>k</em> = 1,000 at the cost of a 1.55&times;&ndash;2.33&times; throughput reduction.</p>
<p><strong>Limitations.</strong> Our benchmark was executed on a single x86-64 Windows machine without Linux <code>perf</code> hardware-counter access (so cache-miss explanations are inferred from L2/L3 sizes and throughput drops rather than directly counted). We also tiled the Tanzil corpora to reach 6&ndash;14 MB; larger native dumps (e.g., full 500 MB Arabic Wikipedia and OpenITI) and SIMD libraries (Vectorscan/Hyperscan) remain valuable future work.</p>

<h2>Author Contributions</h2>
<p><strong>Nour El-Din Wael Abdelraouf Mohamed</strong> implemented Naive and KMP (bytes/code points) and built the correctness oracle. <strong>Yasser Walid Abdelgawad Elmahdy</strong> implemented BMH (bytes/code points) and shift-length instrumentation. <strong>Ibrahim Abdelsalam Mahmoud</strong> implemented dense and compact Aho&ndash;Corasick variants and memory accounting. <strong>Nasr El-Din Ibrahim Elsayed</strong> built the Tanzil corpus downloader, pattern generator, and STL baseline integration. <strong>John Asaad Ghabrial</strong> built the benchmarking harness, statistical analysis (Wilcoxon tests), figures, and coordinated paper assembly.</p>

<h2>AI Usage Statement</h2>
<p>An AI coding assistant was used to assist with C++20 boilerplate, debugging, formatting, and English editing. All benchmark programs were compiled and executed on our own machine on real public Tanzil corpora; no experimental numbers, statistical tests, or references were fabricated by AI. Every team member reviewed and can explain the code and results.</p>

<h2>References</h2>
<div class="refs"><ol>
  <li>A. V. Aho and M. J. Corasick. Efficient string matching: An aid to bibliographic search. <em>Commun. ACM</em>, 18(6):333&ndash;340, 1975.</li>
  <li>R. S. Boyer and J. S. Moore. A fast string searching algorithm. <em>Commun. ACM</em>, 20(10):762&ndash;772, 1977.</li>
  <li>B. Commentz-Walter. A string matching algorithm fast on the average. In <em>Proc. ICALP</em>, LNCS 71, pp. 118&ndash;132, 1979.</li>
  <li>S. Faro and T. Lecroq. The exact online string matching problem: A review of the most recent results. <em>ACM Comput. Surv.</em>, 45(2):13:1&ndash;13:42, 2013.</li>
  <li>R. N. Horspool. Practical fast searching in strings. <em>Softw. Pract. Exper.</em>, 10(6):501&ndash;506, 1980.</li>
  <li>S. Kanda, Y. Yoshioka, and K. Morita. Practical double-array trie implementations. <em>Information Sciences</em>, 435:1&ndash;17, 2018.</li>
  <li>R. M. Karp and M. O. Rabin. Efficient randomized pattern-matching algorithms. <em>IBM J. Res. Dev.</em>, 31(2):249&ndash;260, 1987.</li>
  <li>D. E. Knuth, J. H. Morris, Jr., and V. R. Pratt. Fast pattern matching in strings. <em>SIAM J. Comput.</em>, 6(2):323&ndash;350, 1977.</li>
  <li>W. Mu&lstrok;a. SIMD-friendly algorithms for substring searching. Technical report, http://0x80.pl/notesen/2016-11-28-simd-strfind.html, 2018.</li>
  <li>G. Navarro and M. Raffinot. <em>Flexible Pattern Matching in Strings</em>. Cambridge University Press, 2002.</li>
  <li>R. Pike and K. Thompson. Hello world or &kappa;&alpha;&lambda;&eta;&mu;&#941;&rho;&alpha; &kappa;&#972;&sigma;&mu;&epsilon;. In <em>Proc. USENIX Winter Conference</em>, 1993.</li>
  <li>D. M. Sunday. A very fast substring search algorithm. <em>Commun. ACM</em>, 33(8):132&ndash;142, 1990.</li>
</ol></div>
</body></html>
"""


def find_browser() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise RuntimeError("Neither Chrome nor Edge found.")


def count_pdf_pages(pdf_path: Path) -> int:
    data = pdf_path.read_bytes()
    return len(re.findall(rb"/Type\s*/Page\b(?!\s*s)", data))


def render(html_text: str, name: str, pdf_name: str, browser: str) -> None:
    html_path = HTML_DIR / name
    pdf_path = OUT_DIR / pdf_name
    html_path.write_text(html_text, encoding="utf-8")
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        "--virtual-time-budget=3000",
        "--allow-file-access-from-files",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pages = count_pdf_pages(pdf_path)
    print(f"[PDF] {pdf_path.name:34s} | {pages:2d} pages | {pdf_path.stat().st_size / 1024:7.1f} KB")


def main() -> None:
    browser = find_browser()
    print(f"Using browser: {browser}")
    render(PROPOSAL_HTML, "proposal.html", "Proposal.pdf", browser)
    render(PROGRESS_HTML, "progress_report.html", "Progress_Report.pdf", browser)
    render(FINAL_PAPER_HTML, "final_paper.html", "Final_Paper.pdf", browser)


if __name__ == "__main__":
    main()
