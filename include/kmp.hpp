#pragma once

// Member 1: Knuth-Morris-Pratt (KMP) on UTF-8 Bytes and UTF-32 Code Points
#include "utf8_utils.hpp"
#include <string_view>
#include <vector>

namespace ar_match {

template <typename CharT>
class KMPMatcher {
public:
    explicit KMPMatcher(std::basic_string_view<CharT> pattern) : pat_(pattern) {
        build_lps();
    }

    MatchResult search(std::basic_string_view<CharT> text) const {
        MatchResult res;
        const size_t n = text.size();
        const size_t m = pat_.size();
        if (m == 0 || m > n) return res;

        size_t j = 0;
        for (size_t i = 0; i < n; ++i) {
            while (j > 0) {
                ++res.comparisons;
                if (text[i] == pat_[j]) break;
                j = lps_[j - 1];
            }
            ++res.comparisons;
            if (text[i] == pat_[j]) {
                ++j;
                if (j == m) {
                    ++res.count;
                    j = lps_[j - 1]; // allow overlapping matches
                }
            }
        }
        return res;
    }

    size_t memory_bytes() const {
        return lps_.capacity() * sizeof(size_t) + pat_.size() * sizeof(CharT);
    }

private:
    std::basic_string<CharT> pat_;
    std::vector<size_t> lps_;

    void build_lps() {
        const size_t m = pat_.size();
        lps_.assign(m, 0);
        size_t len = 0;
        for (size_t i = 1; i < m; ++i) {
            while (len > 0 && pat_[i] != pat_[len]) len = lps_[len - 1];
            if (pat_[i] == pat_[len]) ++len;
            lps_[i] = len;
        }
    }
};

using KMPBytes = KMPMatcher<char>;
using KMPCodePoints = KMPMatcher<char32_t>;

} // namespace ar_match
