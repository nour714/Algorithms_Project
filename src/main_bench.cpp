// Member 5: Full Benchmarking Harness for Arabic vs. English Exact String Matching
// Includes: Naive (Ch. 2 baseline), KMP, BMH, Aho-Corasick (Bytes & CodePoints),
// STL baselines (std::string::find, std::boyer_moore_horspool_searcher),
// UTF-8->UTF-32 decode-time ablation, pattern-length sweep, multi-pattern k sweep,
// and prefix scaling mode for log-log plots.
// Excludes file I/O from timing; runs warm-up + >=5 repetitions; verifies exact counts.
#include "aho_corasick.hpp"
#include "bmh.hpp"
#include "kmp.hpp"
#include "naive.hpp"
#include "utf8_utils.hpp"

#include <algorithm>
#include <chrono>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

using namespace ar_match;
using Clock = std::chrono::steady_clock;

static uint64_t stl_find_all(std::string_view text, std::string_view pat) {
    uint64_t cnt = 0;
    size_t pos = 0;
    while ((pos = text.find(pat, pos)) != std::string_view::npos) {
        ++cnt;
        ++pos;
    }
    return cnt;
}

static uint64_t stl_bmh_all(std::string_view text, std::string_view pat) {
    if (pat.empty() || pat.size() > text.size()) return 0;
    std::boyer_moore_horspool_searcher searcher(pat.begin(), pat.end());
    uint64_t cnt = 0;
    auto it = text.begin();
    while (it < text.end()) {
        auto found = std::search(it, text.end(), searcher);
        if (found == text.end()) break;
        ++cnt;
        it = found + 1;
    }
    return cnt;
}

static std::vector<std::string> load_lines(const std::string& path) {
    std::ifstream in(path, std::ios::binary);
    if (!in) throw std::runtime_error("Cannot open patterns file: " + path);
    std::vector<std::string> lines;
    std::string line;
    while (std::getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (!line.empty()) lines.push_back(line);
    }
    return lines;
}

static bool file_exists_nonempty(const std::string& path) {
    std::ifstream f(path, std::ios::binary | std::ios::ate);
    return f.good() && f.tellg() > 0;
}

int main(int argc, char** argv) {
    std::string corpus_path;
    std::string patterns_path;
    std::string multi_patterns_path;
    std::string corpus_name = "builtin_arabic";
    std::string lang = "ar";
    std::string out_csv = "results/string_bench.csv";
    bool strip_diac = false;
    bool append = false;
    bool run_scaling = false;
    bool skip_naive = false;
    int repetitions = 5;
    int repeat_text = 1; // Optional repeat factor to reach larger sizes if needed

    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--corpus" && i + 1 < argc) corpus_path = argv[++i];
        else if (a == "--patterns" && i + 1 < argc) patterns_path = argv[++i];
        else if (a == "--multi-patterns" && i + 1 < argc) multi_patterns_path = argv[++i];
        else if (a == "--name" && i + 1 < argc) corpus_name = argv[++i];
        else if (a == "--lang" && i + 1 < argc) lang = argv[++i];
        else if (a == "--out" && i + 1 < argc) out_csv = argv[++i];
        else if (a == "--reps" && i + 1 < argc) repetitions = std::stoi(argv[++i]);
        else if (a == "--repeat-text" && i + 1 < argc) repeat_text = std::stoi(argv[++i]);
        else if (a == "--strip-diacritics") strip_diac = true;
        else if (a == "--append") append = true;
        else if (a == "--scaling") run_scaling = true;
        else if (a == "--skip-naive") skip_naive = true;
    }

    std::string base_text = read_file_utf8(corpus_path);
    std::string text;
    if (repeat_text > 1) {
        text.reserve(base_text.size() * repeat_text);
        for (int r = 0; r < repeat_text; ++r) text += base_text;
    } else {
        text = std::move(base_text);
    }

    std::vector<std::string> patterns = load_lines(patterns_path);
    if (strip_diac) {
        text = strip_arabic_diacritics(text);
        for (auto& p : patterns) p = strip_arabic_diacritics(p);
    }

    // Measure UTF-8 -> UTF-32 decoding cost (for decode-time ablation!)
    std::u32string text_u32;
    {
        auto t0 = Clock::now();
        text_u32 = utf8_to_utf32(text);
        auto t1 = Clock::now();
        double decode_us = std::chrono::duration<double, std::micro>(t1 - t0).count();
        std::cout << "[Decode] UTF-8 (" << text.size() << " B) -> UTF-32 ("
                  << text_u32.size() << " cp, " << (text_u32.size() * 4) << " B) in "
                  << std::fixed << std::setprecision(2) << (decode_us / 1000.0) << " ms\n";
    }

    // Count 0xD8 / 0xD9 byte skew
    uint64_t d8_d9_count = 0;
    for (unsigned char c : text) {
        if (c == 0xD8 || c == 0xD9) ++d8_d9_count;
    }
    double skew_pct = text.empty() ? 0.0 : (100.0 * d8_d9_count / text.size());
    std::cout << "[Skew] 0xD8/0xD9 share in '" << corpus_name << "': "
              << std::fixed << std::setprecision(2) << skew_pct << "%\n";

    std::vector<std::u32string> pats_u32;
    for (const auto& p : patterns) pats_u32.push_back(utf8_to_utf32(p));

    bool write_header = !(append && file_exists_nonempty(out_csv));
    std::ofstream csv(out_csv, append ? (std::ios::out | std::ios::app) : std::ios::out);
    if (!csv) {
        std::cerr << "Cannot open CSV output: " << out_csv << "\n";
        return 1;
    }
    if (write_header) {
        csv << "corpus,lang,diacritics,mode,algorithm,text_bytes,text_chars,rep,"
               "pattern_id,pat_chars,pat_bytes,matches,time_us,throughput_mb_s,"
               "comparisons,avg_shift,memory_bytes\n";
    }

    const std::string diac_label = strip_diac ? "stripped" : "raw";
    const double text_mb = static_cast<double>(text.size()) / (1024.0 * 1024.0);

    // 1. Scaling mode: measure single representative pattern (m=8) across increasing prefix sizes
    if (run_scaling) {
        std::vector<double> fracs = {0.0625, 0.125, 0.25, 0.5, 1.0};
        // Pick first pattern with length >= 8
        size_t pid = 0;
        for (size_t i = 0; i < pats_u32.size(); ++i) {
            if (pats_u32[i].size() >= 8) { pid = i; break; }
        }
        const auto& pat = patterns[pid];
        const auto& pat_u32 = pats_u32[pid];

        KMPBytes kmp_b(pat);
        KMPCodePoints kmp_cp(pat_u32);
        BMHBytes bmh_b(pat);
        BMHCodePoints bmh_cp(pat_u32);
        NaiveBytes naive_b(pat);

        for (double f : fracs) {
            size_t sub_cp_len = std::max<size_t>(pat_u32.size() + 1, static_cast<size_t>(text_u32.size() * f));
            std::u32string_view sub_u32(text_u32.data(), sub_cp_len);
            // Convert prefix back to UTF-8 for exact byte alignment
            std::string sub_utf8 = utf32_to_utf8(sub_u32);
            double sub_mb = static_cast<double>(sub_utf8.size()) / (1024.0 * 1024.0);
            uint64_t expected = stl_find_all(sub_utf8, pat);

            auto run_s = [&](const std::string& alg, auto fn, size_t mem) {
                volatile auto w = fn(); (void)w;
                for (int r = 1; r <= repetitions; ++r) {
                    auto t0 = Clock::now();
                    MatchResult res = fn();
                    auto t1 = Clock::now();
                    if (res.count != expected) { std::cerr << "SCALING MISMATCH " << alg << "\n"; std::exit(1); }
                    double us = std::chrono::duration<double, std::micro>(t1 - t0).count();
                    double mb_s = us > 0 ? sub_mb / (us * 1e-6) : 0.0;
                    double avg_sh = res.shifts ? static_cast<double>(res.total_shift) / res.shifts : 0.0;
                    csv << corpus_name << "," << lang << "," << diac_label << ",scaling," << alg << ","
                        << sub_utf8.size() << "," << sub_u32.size() << "," << r << ","
                        << pid << "," << pat_u32.size() << "," << pat.size() << ","
                        << res.count << "," << std::fixed << std::setprecision(2) << us << ","
                        << mb_s << "," << res.comparisons << "," << avg_sh << "," << mem << "\n";
                }
            };
            run_s("STL_find", [&]() { return MatchResult{stl_find_all(sub_utf8, pat), 0, 0, 0}; }, pat.size());
            if (!skip_naive) run_s("Naive_Bytes", [&]() { return naive_b.search(sub_utf8); }, naive_b.memory_bytes());
            run_s("KMP_Bytes", [&]() { return kmp_b.search(sub_utf8); }, kmp_b.memory_bytes());
            run_s("BMH_Bytes", [&]() { return bmh_b.search(sub_utf8); }, bmh_b.memory_bytes());
            run_s("BMH_CodePoints", [&]() { return bmh_cp.search(sub_u32); }, bmh_cp.memory_bytes());
        }
        std::cout << "[Bench] Scaling sweep finished for " << corpus_name << "\n";
        return 0;
    }

    // 2. Single-pattern benchmarks (also record decode-only overhead once)
    {
        for (int r = 1; r <= repetitions; ++r) {
            auto t0 = Clock::now();
            auto tmp = utf8_to_utf32(text);
            auto t1 = Clock::now();
            volatile size_t sink = tmp.size(); (void)sink;
            double us = std::chrono::duration<double, std::micro>(t1 - t0).count();
            double mb_s = us > 0 ? text_mb / (us * 1e-6) : 0.0;
            csv << corpus_name << "," << lang << "," << diac_label << ",decode,UTF8_to_UTF32,"
                << text.size() << "," << text_u32.size() << "," << r << ",-1,0,0,0,"
                << std::fixed << std::setprecision(2) << us << "," << mb_s << ",0,0,"
                << (text_u32.size() * 4) << "\n";
        }
    }

    std::cout << "[Bench] Running single-pattern suite (" << patterns.size()
              << " patterns x " << repetitions << " reps) on " << corpus_name << "...\n";

    for (size_t pid = 0; pid < patterns.size(); ++pid) {
        const auto& pat = patterns[pid];
        const auto& pat_u32 = pats_u32[pid];
        if (pat.empty() || pat.size() > text.size()) continue;
        uint64_t expected = stl_find_all(text, pat);

        auto bench_single = [&](const std::string& alg, auto fn, size_t mem_bytes) {
            volatile auto w = fn(); (void)w;
            for (int r = 1; r <= repetitions; ++r) {
                auto t0 = Clock::now();
                MatchResult res = fn();
                auto t1 = Clock::now();
                if (res.count != expected) {
                    std::cerr << "MISMATCH in " << alg << " pattern " << pid
                              << " (expected " << expected << ", got " << res.count << ")\n";
                    std::exit(1);
                }
                double us = std::chrono::duration<double, std::micro>(t1 - t0).count();
                double mb_s = us > 0 ? text_mb / (us * 1e-6) : 0.0;
                double avg_shift = res.shifts ? static_cast<double>(res.total_shift) / res.shifts : 0.0;
                csv << corpus_name << "," << lang << "," << diac_label << ",single," << alg << ","
                    << text.size() << "," << text_u32.size() << "," << r << ","
                    << pid << "," << pat_u32.size() << "," << pat.size() << ","
                    << res.count << "," << std::fixed << std::setprecision(2) << us << ","
                    << mb_s << "," << res.comparisons << "," << avg_shift << "," << mem_bytes << "\n";
            }
        };

        NaiveBytes naive_b(pat);
        KMPBytes kmp_b(pat);
        KMPCodePoints kmp_cp(pat_u32);
        BMHBytes bmh_b(pat);
        BMHCodePoints bmh_cp(pat_u32);

        bench_single("STL_find", [&]() { return MatchResult{stl_find_all(text, pat), 0, 0, 0}; }, pat.size());
        bench_single("STL_BMH", [&]() { return MatchResult{stl_bmh_all(text, pat), 0, 0, 0}; }, pat.size());
        if (!skip_naive) bench_single("Naive_Bytes", [&]() { return naive_b.search(text); }, naive_b.memory_bytes());
        bench_single("KMP_Bytes", [&]() { return kmp_b.search(text); }, kmp_b.memory_bytes());
        bench_single("KMP_CodePoints", [&]() { return kmp_cp.search(text_u32); }, kmp_cp.memory_bytes());
        bench_single("BMH_Bytes", [&]() { return bmh_b.search(text); }, bmh_b.memory_bytes());
        bench_single("BMH_CodePoints", [&]() { return bmh_cp.search(text_u32); }, bmh_cp.memory_bytes());
    }

    // 3. Multi-pattern Aho-Corasick sweep (k = 10, 50, 100, 500, 1000)
    std::vector<std::string> mpats = multi_patterns_path.empty() ? patterns : load_lines(multi_patterns_path);
    if (strip_diac && !multi_patterns_path.empty()) {
        for (auto& p : mpats) p = strip_arabic_diacritics(p);
    }
    std::vector<size_t> k_vals = {10, 50, 100, 500, 1000};
    for (size_t k : k_vals) {
        if (k > mpats.size()) break;
        std::vector<std::string> sub_b(mpats.begin(), mpats.begin() + k);
        std::vector<std::u32string> sub_cp;
        for (const auto& p : sub_b) sub_cp.push_back(utf8_to_utf32(p));

        AhoCorasickBytes ac_b(sub_b);
        AhoCorasickCodePoints ac_cp(sub_cp);
        uint64_t expected_total = ac_b.search(text).count;

        auto bench_multi = [&](const std::string& alg, auto fn, size_t mem_bytes) {
            volatile auto w = fn(); (void)w;
            for (int r = 1; r <= repetitions; ++r) {
                auto t0 = Clock::now();
                MatchResult res = fn();
                auto t1 = Clock::now();
                if (res.count != expected_total) {
                    std::cerr << "MISMATCH in " << alg << " k=" << k << "\n";
                    std::exit(1);
                }
                double us = std::chrono::duration<double, std::micro>(t1 - t0).count();
                double mb_s = us > 0 ? text_mb / (us * 1e-6) : 0.0;
                csv << corpus_name << "," << lang << "," << diac_label << ",multi," << alg << ","
                    << text.size() << "," << text_u32.size() << "," << r << ","
                    << k << "," << k << ",0,"
                    << res.count << "," << std::fixed << std::setprecision(2) << us << ","
                    << mb_s << "," << res.comparisons << ",0.00," << mem_bytes << "\n";
            }
        };
        bench_multi("AC_Bytes", [&]() { return ac_b.search(text); }, ac_b.memory_bytes());
        bench_multi("AC_CodePoints", [&]() { return ac_cp.search(text_u32); }, ac_cp.memory_bytes());
    }

    std::cout << "[Bench] Done -> " << out_csv << "\n";
    return 0;
}
