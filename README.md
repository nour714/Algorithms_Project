# Exact String Matching on Arabic UTF-8: Bytes vs. Code Points

**Course:** Algorithms — Experimental Algorithmics Project (Topic #15)  
**Research Question:** *Do KMP, Boyer–Moore–Horspool, and Aho–Corasick rank differently on Arabic UTF-8 text than on English, and does operating on raw UTF-8 bytes versus decoded Unicode code points matter?*

---

## Key Results

Because Arabic UTF-8 encodes each letter and diacritic as two bytes starting with `0xD8` or `0xD9` (**42.33%** of plain Arabic, **45.51%** of diacritized Arabic, **0.00%** of English), algorithm rankings reverse relative to English (median throughput across 100 stratified patterns, $m \in \{4,8,16,32\}$, 5 repetitions after warm-up, `seed=42`):

| Corpus | `STL_BMH` | `BMH_Bytes` | `BMH_CodePoints` | `KMP_Bytes` | `KMP_CodePoints` | `STL_find` | `Naive_Bytes` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `english_sahih` (EN, 6.90 MB) | **2,078.3** | 1,893.7 | 1,582.1 | 637.9 | 849.5 | 1,033.7 | 655.0 |
| `quran_clean` (AR, 6.00 MB) | **2,839.8** | 2,443.8 | 2,759.7 | 305.7 | 1,502.1 | 310.9 | 346.3 |
| `quran_diacritized` (AR, 7.69 MB) | **2,887.2** | 2,560.1 | 2,832.5 | 316.1 | 1,541.2 | 275.7 | 377.5 |

*All values in UTF-8 MB/s. Best per corpus in **bold**.*

* **Ranking reversal:** On English, `BMH_Bytes` beats `BMH_CodePoints` (0.84×, $p = 3.37 \times 10^{-16}$). On plain Arabic, `BMH_CodePoints` beats `BMH_Bytes` (1.13×, $p = 2.08 \times 10^{-5}$), `KMP_CodePoints` beats `KMP_Bytes` by **4.91×** ($p = 3.90 \times 10^{-18}$), and `STL_find` drops from 1,033.7 to 310.9 MB/s (275.7 MB/s with diacritics).
* **Aho–Corasick ($k = 1{,}000$, `quran_clean`):** `AC_Bytes` achieves **188.3 MB/s** using **8.06 MB** RAM, while `AC_CodePoints` achieves **80.7 MB/s** using **149.0 KB** RAM (**55.4× less memory**).

![Single-pattern throughput ranking](results/figures/fig1_throughput_ranking.png)

---

## Documents & Deliverables

* [Proposal.pdf](docs/Proposal.pdf) — Project proposal (2 pages)
* [Progress_Report.pdf](docs/Progress_Report.pdf) — Progress report (2 pages)
* [Final_Paper.pdf](docs/Final_Paper.pdf) — Final paper (12 pages, LIPIcs style)
* [Presentation.pptx](docs/Presentation.pptx) — 10-minute presentation (10 slides)
* [Overleaf_LIPIcs_Source.zip](docs/Overleaf_LIPIcs_Source.zip) — Official `lipics-v2021` LaTeX source and figures

---

## Quick Reproduction (One Command)

```powershell
# Compile (-O3), verify correctness, run all benchmarks, and regenerate all tables & figures
.\run_all.ps1
```

To re-download the parallel corpora from [Tanzil.net](https://tanzil.net) and regenerate the pattern sets (`seed=42`) from scratch:

```powershell
python scripts/download_data.py --tanzil --english
python scripts/prepare_patterns.py
```

### Pinned Environment
* **Hardware / OS:** Intel Core i7-8850H @ 2.60 GHz (6C/12T), 31.8 GB RAM, Windows 11 Pro (`10.0.26300`)
* **Compiler:** Clang `22.1.8` (`x86_64-unknown-windows-gnu`, via `python -m ziglang c++`), flags `-std=c++20 -O3`
* **Python:** `3.13.5` (`pandas`, `numpy`, `scipy`, `matplotlib`, `ziglang`)

---

## Repository Layout

* `include/` — C++20 implementations (`utf8_utils.hpp`, `naive.hpp`, `kmp.hpp`, `bmh.hpp`, `aho_corasick.hpp`)
* `src/` — Correctness test (`test_correctness.cpp`), benchmark harness (`main_bench.cpp`), and case studies (`case_studies.cpp`)
* `scripts/` — Data download/sampling (`download_data.py`, `prepare_patterns.py`) and statistical analysis (`analyze.py`)
* `data/` — Cleaned Tanzil corpora and stratified pattern sets (`seed=42`)
* `results/` — Raw CSVs, summary tables, Wilcoxon test outputs, and generated figures (`results/figures/`)
* `docs/` — Submitted PDFs, presentation, and LaTeX sources

---

## Team & Contributions

| Member | Owned Components |
| :--- | :--- |
| **Nour El-Din Wael Abdelraouf Mohamed** | `Naive` & `KMP` (bytes/code points), correctness oracle |
| **Yasser Walid Abdelgawad Elmahdy** | `Boyer–Moore–Horspool` (bytes/code points), shift instrumentation |
| **Ibrahim Abdelsalam Mahmoud** | `Aho–Corasick` (dense DFA & compact binary-search trie), memory profiling |
| **Nasr El-Din Ibrahim Elsayed** | Tanzil corpus pipeline, pattern generation, STL baselines |
| **John Asaad Ghabrial** | Benchmark harness, Wilcoxon statistical analysis, figures, paper assembly |
