#pragma once

// Member 2: Boyer-Moore-Horspool (BMH) on UTF-8 Bytes vs. UTF-32 Code Points
#include "utf8_utils.hpp"
#include <array>
#include <string_view>
#include <unordered_map>

namespace ar_match {

// Byte-level BMH with dense 256-entry bad-character shift table
class BMHBytes {
public:
    explicit BMHBytes(std::string_view pattern) : pat_(pattern) {
        const size_t m = pat_.size();
        shift_.fill(m);
        if (m > 1) {
            for (size_t i = 0; i + 1 < m; ++i) {
                shift_[static_cast<unsigned char>(pat_[i])] = m - 1 - i;
            }
        }
    }

    MatchResult search(std::string_view text) const {
        MatchResult res;
        const size_t n = text.size();
        const size_t m = pat_.size();
        if (m == 0 || m > n) return res;

        size_t i = 0;
        while (i + m <= n) {
            size_t j = m - 1;
            while (true) {
                ++res.comparisons;
                if (text[i + j] != pat_[j]) break;
                if (j == 0) {
                    ++res.count;
                    break;
                }
                --j;
            }
            size_t step = shift_[static_cast<unsigned char>(text[i + m - 1])];
            res.total_shift += step;
            ++res.shifts;
            i += step;
        }
        return res;
    }

    size_t memory_bytes() const { return sizeof(shift_) + pat_.size(); }

private:
    std::string pat_;
    std::array<size_t, 256> shift_{};
};

// Code-point BMH: fast direct table for Basic Multilingual Plane / Arabic (U+0000..U+07FF)
// plus fallback map for rarer Unicode code points.
class BMHCodePoints {
public:
    explicit BMHCodePoints(std::u32string_view pattern) : pat_(pattern) {
        const size_t m = pat_.size();
        fast_shift_.fill(m);
        if (m > 1) {
            for (size_t i = 0; i + 1 < m; ++i) {
                char32_t cp = pat_[i];
                if (cp < FAST_TABLE_SIZE) {
                    fast_shift_[cp] = m - 1 - i;
                } else {
                    overflow_shift_[cp] = m - 1 - i;
                }
            }
        }
    }

    MatchResult search(std::u32string_view text) const {
        MatchResult res;
        const size_t n = text.size();
        const size_t m = pat_.size();
        if (m == 0 || m > n) return res;

        size_t i = 0;
        while (i + m <= n) {
            size_t j = m - 1;
            while (true) {
                ++res.comparisons;
                if (text[i + j] != pat_[j]) break;
                if (j == 0) {
                    ++res.count;
                    break;
                }
                --j;
            }
            char32_t last = text[i + m - 1];
            size_t step = m;
            if (last < FAST_TABLE_SIZE) {
                step = fast_shift_[last];
            } else {
                auto it = overflow_shift_.find(last);
                if (it != overflow_shift_.end()) step = it->second;
            }
            res.total_shift += step;
            ++res.shifts;
            i += step;
        }
        return res;
    }

    size_t memory_bytes() const {
        return sizeof(fast_shift_) + pat_.size() * sizeof(char32_t) +
               overflow_shift_.size() * (sizeof(char32_t) + sizeof(size_t) + 16);
    }

private:
    static constexpr size_t FAST_TABLE_SIZE = 2048; // Covers ASCII + full Arabic block (U+0600..U+06FF)
    std::u32string pat_;
    std::array<size_t, FAST_TABLE_SIZE> fast_shift_{};
    std::unordered_map<char32_t, size_t> overflow_shift_;
};

} // namespace ar_match
