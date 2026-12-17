# Bytes vs. Code Points in Arabic UTF-8: Exact String Matching

[![Language](https://img.shields.io/badge/C%2B%2B-20%20(-O3)-00599C?logo=cplusplus&logoColor=white)](include/)
[![Compiler](https://img.shields.io/badge/Compiler-Clang%2022.1.8-262D3A?logo=llvm&logoColor=white)](run_all.ps1)
[![Python](https://img.shields.io/badge/Analysis-Python%203.13-3776AB?logo=python&logoColor=white)](scripts/analyze.py)
[![Topic](https://img.shields.io/badge/Topic-%2315%20Arabic%20String%20Matching-0D9488)](docs/Final_Paper.pdf)

An experimental algorithmics study comparing **Naive linear scan**, **Knuth–Morris–Pratt (KMP)**, **Boyer–Moore–Horspool (BMH)**, **Aho–Corasick**, and C++ STL baselines on parallel **Arabic UTF-8** and **English ASCII** corpora from [Tanzil.net](https://tanzil.net).

> **Research Question:** *Do KMP, Boyer–Moore–Horspool, and Aho–Corasick rank differently on Arabic UTF-8 text than on English, and does operating on raw UTF-8 bytes versus decoded Unicode code points matter?*

---

## Key Findings

Nearly half of every Arabic UTF-8 file consists of just two leading bytes (`0xD8` and `0xD9`): **42.33%** in plain Arabic and **45.51%** in diacritized Arabic, versus **0.00%** in English. This severe skew reverses algorithm rankings:

| Corpus | Best Single-Pattern | `BMH_Bytes` vs `BMH_CP` | `KMP_Bytes` vs `KMP_CP` | `STL_find` (MB/s) |
| :--- | :--- | :---: | :---: | :---: |
| **`english_sahih`** (EN) | `STL_BMH` (**2,078.3 MB/s**) | 1,893.7 vs 1,582.1 *(0.84×)* | 637.9 vs 849.5 *(1.33×)* | 1,033.7 |
| **`quran_clean`** (AR) | `STL_BMH` (**2,839.8 MB/s**) | 2,443.8 vs **2,759.7** *(1.13×)* | 305.7 vs **1,502.1** *(4.91×)* | **310.9** ↓ |
| **`quran_diacritized`** (AR) | `STL_BMH` (**2,887.2 MB/s**) | 2,560.1 vs **2,832.5** *(1.11×)* | 316.1 vs **1,541.2** *(4.88×)* | **275.7** ↓ |

* **Statistical Significance:** All key comparisons are verified via two-sided paired **Wilcoxon signed-rank tests** ($N = 100$ patterns, $p < 10^{-4}$).
* **Pattern-Length Crossover (Arabic):** `BMH_CodePoints` wins for short patterns ($m = 4, 8$), while `BMH_Bytes` crosses over at $m \ge 16$ (up to **4,416.2 MB/s** at $m = 32$).
* **Multi-Pattern Aho–Corasick ($k = 1{,}000$, `quran_clean`):** Dense byte-level DFA (`AC_Bytes`) runs at **188.3 MB/s** using **8.06 MB** RAM, while the compact binary-search trie (`AC_CodePoints`) runs at **80.7 MB/s** using only **149.0 KB** RAM (**55.4× less memory**).

<p align="center">
  <img src="results/figures/fig1_throughput_ranking.png" width="48%" alt="Throughput Ranking" />
  <img src="results/figures/fig2_pattern_length.png" width="48%" alt="Pattern Length Crossover" />
</p>

---

## Repository Structure

```text
Algorithms_Project/
├── docs/
│   ├── Proposal.pdf                  # Project Proposal (2 pages)
│   ├── Progress_Report.pdf           # Progress Report (2 pages)
│   ├── Final_Paper.pdf               # Final Paper (12 pages, LIPIcs style)
│   ├── Presentation.pptx             # 10-min Presentation (10 slides, 5 members × 2 min)
│   ├── Overleaf_LIPIcs_Source.zip    # Official lipics-v2021 Overleaf project + 7 figures
│   └── latex/                        # LaTeX sources (proposal.tex, progress_report.tex)
├── include/                          # C++20 header-only algorithm implementations
│   ├── utf8_utils.hpp                # UTF-8 ↔ UTF-32 decoder, Arabic diacritics stripper
│   ├── naive.hpp                     # Naive linear-scan baseline (O(nm))
│   ├── kmp.hpp                       # KMP (Bytes & CodePoints)
│   ├── bmh.hpp                       # BMH (256-byte vs 2,048-entry Unicode table)
│   └── aho_corasick.hpp              # Aho–Corasick (Dense 256 DFA vs compact sorted trie)
├── src/
│   ├── test_correctness.cpp          # Automated exact-match oracle verifier
│   ├── main_bench.cpp                # Benchmarking harness (warm-up, 5 reps, CSV export)
│   └── case_studies.cpp              # 5 concrete Arabic & English case studies
├── scripts/
│   ├── download_data.py              # Downloads parallel Tanzil corpora
│   ├── prepare_patterns.py           # Cleans headers & generates stratified patterns (seed=42)
│   ├── analyze.py                    # Median/IQR tables, Wilcoxon tests & matplotlib plots
│   ├── build_pdfs.py                 # Rebuilds submission PDFs
│   └── build_pptx.py                 # Rebuilds Presentation.pptx
├── data/                             # Cleaned Tanzil corpora & sampled pattern sets
├── results/                          # Raw CSVs, summary tables, Wilcoxon tests & 7 figures
├── CMakeLists.txt
└── run_all.ps1                       # One-command full reproduction script
```

---

## Team & Author Contributions

| Member | Role | Owned Files |
| :--- | :--- | :--- |
| **Nour El-Din Wael Abdelraouf Mohamed** | Naive, KMP & Oracle | `include/naive.hpp`, `include/kmp.hpp`, `src/test_correctness.cpp` |
| **Yasser Walid Abdelgawad Elmahdy** | Boyer–Moore–Horspool | `include/bmh.hpp` |
| **Ibrahim Abdelsalam Mahmoud** | Aho–Corasick | `include/aho_corasick.hpp` |
| **Nasr El-Din Ibrahim Elsayed** | Corpora & Baselines | `scripts/download_data.py`, `scripts/prepare_patterns.py` |
| **John Asaad Ghabrial** | Harness, Stats & Paper | `src/main_bench.cpp`, `src/case_studies.cpp`, `scripts/analyze.py` |

---

## One-Command Reproduction

### Environment Used for Paper Results
* **CPU / RAM / OS:** Intel Core i7-8850H @ 2.60 GHz (6C/12T), 31.8 GB RAM, Windows 11 Pro (`10.0.26300`)
* **Compiler:** Clang `22.1.8` (`x86_64-unknown-windows-gnu`, via `python -m ziglang c++`) with `-std=c++20 -O3`
* **Python:** `3.13.5` (`pandas`, `numpy`, `scipy`, `matplotlib`, `ziglang`, `python-pptx`)

### Run Everything
```powershell
# Optional: re-download raw Tanzil corpora & regenerate pattern sets (seed=42)
python scripts/download_data.py --tanzil --english
python scripts/prepare_patterns.py

# Compile (-O3), verify correctness, run all benchmarks & regenerate all tables/plots
.\run_all.ps1
```
