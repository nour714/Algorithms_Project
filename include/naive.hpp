#pragma once

// Member 1: Naive (Brute-Force) Linear-Scan String Matcher
// Direct connection to Chapter 2 (Linear Search): slides pattern one position at a time.
// Worst-case complexity: O(n * m). Used as the textbook baseline & correctness anchor.
#include "utf8_utils.hpp"
#include <string>
#include <string_view>

namespace ar_match {

template <typename CharT>
class NaiveMatcher {
public:
    explicit NaiveMatcher(std::basic_string_view<CharT> pattern) : pat_(pattern) {}

    MatchResult search(std::basic_string_view<CharT> text) const {
        MatchResult res;
        const size_t n = text.size();
        const size_t m = pat_.size();
        if (m == 0 || m > n) return res;

        // Slide the pattern window across every possible starting index i
        for (size_t i = 0; i + m <= n; ++i) {
            size_t j = 0;
            while (j < m) {
                ++res.comparisons;
                if (text[i + j] != pat_[j]) break;
                ++j;
            }
            if (j == m) ++res.count;
        }
        return res;
    }

    size_t memory_bytes() const { return pat_.size() * sizeof(CharT); }

private:
    std::basic_string<CharT> pat_;
};

using NaiveBytes = NaiveMatcher<char>;
using NaiveCodePoints = NaiveMatcher<char32_t>;

} // namespace ar_match
