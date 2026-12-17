# One-command reproducible experiment runner for Topic #15
# Requires: Python 3.10+ (with ziglang, pandas, numpy, scipy, matplotlib)
$ErrorActionPreference = "Stop"

New-Item -ItemType Directory -Force -Path build, results | Out-Null

Write-Host "=== 1. Compiling C++20 (-O3) ==="
python -m ziglang c++ -std=c++20 -O3 -Iinclude src/test_correctness.cpp -o build/test_correctness.exe
python -m ziglang c++ -std=c++20 -O3 -Iinclude src/main_bench.cpp -o build/bench.exe
python -m ziglang c++ -std=c++20 -O3 -Iinclude src/case_studies.cpp -o build/case_studies.exe

Write-Host "=== 2. Running Correctness Verification ==="
.\build\test_correctness.exe

Write-Host "=== 3. Running Benchmarks (Warm-up + 5 reps, repeated 8x for ~6-10 MB stable timings) ==="
Remove-Item -ErrorAction SilentlyContinue results/all_results.csv

.\build\bench.exe --corpus data/quran_clean.txt --patterns data/pats_ar_clean.txt --multi-patterns data/multi_ar_clean.txt --name quran_clean --lang ar --reps 5 --repeat-text 8 --out results/all_results.csv
.\build\bench.exe --corpus data/quran_diacritized.txt --patterns data/pats_ar_diac.txt --multi-patterns data/multi_ar_diac.txt --name quran_diacritized --lang ar --reps 5 --repeat-text 6 --append --out results/all_results.csv
.\build\bench.exe --corpus data/english_sahih.txt --patterns data/pats_en_sahih.txt --multi-patterns data/multi_en_sahih.txt --name english_sahih --lang en --reps 5 --repeat-text 8 --append --out results/all_results.csv

Write-Host "=== 4. Running Scaling Sweep (log-log) ==="
.\build\bench.exe --corpus data/quran_clean.txt --patterns data/pats_ar_clean.txt --name quran_clean --lang ar --reps 5 --repeat-text 16 --scaling --append --out results/all_results.csv
.\build\bench.exe --corpus data/english_sahih.txt --patterns data/pats_en_sahih.txt --name english_sahih --lang en --reps 5 --repeat-text 16 --scaling --append --out results/all_results.csv

Write-Host "=== 5. Running Statistical Analysis & Plotting ==="
python scripts/analyze.py results/all_results.csv --out results
Write-Host "=== ALL DONE! ==="
