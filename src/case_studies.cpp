// Member 5: Concrete Case-Study Inspector (Requirement #10: >=3 concrete cases)
#include "bmh.hpp"
#include "kmp.hpp"
#include "naive.hpp"
#include "utf8_utils.hpp"

#include <chrono>
#include <iomanip>
#include <iostream>
#include <string>

using namespace ar_match;
using Clock = std::chrono::steady_clock;

static void inspect_case(const std::string& label, const std::string& corpus_path,
                         const std::string& pat, int repeat_text = 8) {
    std::string base = read_file_utf8(corpus_path);
    std::string text;
    text.reserve(base.size() * repeat_text);
    for (int i = 0; i < repeat_text; ++i) text += base;

    std::u32string text_u32 = utf8_to_utf32(text);
    std::u32string pat_u32 = utf8_to_utf32(pat);
    double mb = static_cast<double>(text.size()) / (1024.0 * 1024.0);

    std::cout << "\n=== " << label << " ===\n";
    std::cout << "  Corpus: " << corpus_path << " (x" << repeat_text << ", "
              << std::fixed << std::setprecision(2) << mb << " MB) | "
              << "pat_chars=" << pat_u32.size() << ", pat_bytes=" << pat.size() << "\n";

    auto run = [&](const char* name, auto fn) {
        volatile auto w = fn(); (void)w;
        double times[5];
        MatchResult res{};
        for (int r = 0; r < 5; ++r) {
            auto t0 = Clock::now();
            res = fn();
            auto t1 = Clock::now();
            times[r] = std::chrono::duration<double, std::milli>(t1 - t0).count();
        }
        std::sort(times, times + 5);
        double med_ms = times[2];
        double mb_s = mb / (med_ms * 1e-3);
        double avg_sh = res.shifts ? static_cast<double>(res.total_shift) / res.shifts : 0.0;
        std::cout << "  " << std::left << std::setw(16) << name
                  << " | matches=" << std::setw(6) << res.count
                  << " | med_ms=" << std::setw(7) << std::setprecision(3) << med_ms
                  << " | MB/s=" << std::setw(8) << std::setprecision(1) << mb_s
                  << " | comps=" << std::setw(10) << res.comparisons
                  << " | avg_shift=" << std::setprecision(2) << avg_sh << "\n";
    };

    NaiveBytes nb(pat);
    KMPBytes kb(pat);
    BMHBytes bb(pat);
    BMHCodePoints bcp(pat_u32);

    run("Naive_Bytes", [&]() { return nb.search(text); });
    run("KMP_Bytes", [&]() { return kb.search(text); });
    run("BMH_Bytes", [&]() { return bb.search(text); });
    run("BMH_CodePoints", [&]() { return bcp.search(text_u32); });
}

int main() {
    inspect_case("Case 1: Diacritized Arabic word (Ar-Raheem)", "data/quran_diacritized.txt", "الرَّحِيمِ", 6);
    inspect_case("Case 2: Long plain Arabic phrase (Basmala)", "data/quran_clean.txt", "بسم الله الرحمن الرحيم", 8);
    inspect_case("Case 3a: Frequent Arabic word (Allah)", "data/quran_clean.txt", "الله", 8);
    inspect_case("Case 3b: Frequent English word (Allah)", "data/english_sahih.txt", "Allah", 8);
    inspect_case("Case 4: Absent Arabic phrase (worst-case skip)", "data/quran_clean.txt", "خوارزميات البحث", 8);
    return 0;
}
