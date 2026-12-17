// Member 1: Automated Correctness Oracle for Arabic UTF-8 & English Exact String Matching
#include "aho_corasick.hpp"
#include "bmh.hpp"
#include "kmp.hpp"
#include "naive.hpp"
#include "utf8_utils.hpp"

#include <algorithm>
#include <functional>
#include <iostream>
#include <string>
#include <vector>

using namespace ar_match;

static uint64_t stl_find_count(std::string_view text, std::string_view pat) {
    if (pat.empty() || pat.size() > text.size()) return 0;
    uint64_t cnt = 0;
    size_t pos = 0;
    while ((pos = text.find(pat, pos)) != std::string_view::npos) {
        ++cnt;
        ++pos; // overlapping matches
    }
    return cnt;
}

int main() {
    const std::string arabic_text =
        "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ "
        "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ الرَّحْمَٰنِ الرَّحِيمِ "
        "بسم الله الرحمن الرحيم الحمد لله رب العالمين الرحمن الرحيم "
        "العربية لغة جميلة ومهمة في البحث النصي الدقيق بالخوارزميات";

    const std::string english_text =
        "exact string matching algorithms on english and arabic utf8 text "
        "comparing knuth morris pratt boyer moore horspool and aho corasick";

    const std::vector<std::string> arabic_patterns = {
        "الرَّحِيمِ", "الرحيم", "الله", "اللَّهِ", "العالمين", "غيرموجود"
    };
    const std::vector<std::string> english_patterns = {
        "string", "matching", "boyer", "arabic", "nonexistent"
    };

    auto verify_suite = [](const std::string& label, const std::string& text,
                           const std::vector<std::string>& patterns) {
        std::u32string text_u32 = utf8_to_utf32(text);
        uint64_t total_expected = 0;

        for (const auto& pat : patterns) {
            std::u32string pat_u32 = utf8_to_utf32(pat);
            uint64_t expected = stl_find_count(text, pat);
            total_expected += expected;

            auto check = [&](const char* name, uint64_t got) {
                if (got != expected) {
                    std::cerr << "FAIL [" << label << " / " << name << "]: expected "
                              << expected << ", got " << got << "\n";
                    std::exit(1);
                }
            };

            check("Naive_Bytes", NaiveBytes(pat).search(text).count);
            check("Naive_CodePoints", NaiveCodePoints(pat_u32).search(text_u32).count);
            check("KMP_Bytes", KMPBytes(pat).search(text).count);
            check("KMP_CodePoints", KMPCodePoints(pat_u32).search(text_u32).count);
            check("BMH_Bytes", BMHBytes(pat).search(text).count);
            check("BMH_CodePoints", BMHCodePoints(pat_u32).search(text_u32).count);
        }

        // Verify Aho-Corasick multi-pattern total match count
        std::vector<std::u32string> pats_u32;
        for (const auto& p : patterns) pats_u32.push_back(utf8_to_utf32(p));

        uint64_t ac_b = AhoCorasickBytes(patterns).search(text).count;
        uint64_t ac_cp = AhoCorasickCodePoints(pats_u32).search(text_u32).count;
        if (ac_b != total_expected || ac_cp != total_expected) {
            std::cerr << "FAIL [" << label << " / AhoCorasick]: expected " << total_expected
                      << ", bytes=" << ac_b << ", cp=" << ac_cp << "\n";
            std::exit(1);
        }
        std::cout << "[Correctness] PASSED " << label << " (" << patterns.size()
                  << " patterns, total matches=" << total_expected << ")\n";
    };

    verify_suite("Arabic UTF-8", arabic_text, arabic_patterns);
    verify_suite("Arabic Stripped Diacritics", strip_arabic_diacritics(arabic_text),
                 {"الرحيم", "الله", "العالمين", "العربية"});
    verify_suite("English ASCII", english_text, english_patterns);

    std::cout << "[Correctness] ALL TESTS PASSED!\n";
    return 0;
}
