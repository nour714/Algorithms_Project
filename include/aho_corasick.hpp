#pragma once

// Member 3: Multi-Pattern Aho-Corasick on UTF-8 Bytes (Dense 256) vs. UTF-32 Code Points (Compact)
#include "utf8_utils.hpp"
#include <algorithm>
#include <array>
#include <cstdint>
#include <queue>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace ar_match {

// Dense 256-entry DFA transition table on raw UTF-8 bytes
class AhoCorasickBytes {
public:
    explicit AhoCorasickBytes(const std::vector<std::string>& patterns) {
        nodes_.emplace_back();
        for (const auto& pat : patterns) {
            if (pat.empty()) continue;
            uint32_t cur = 0;
            for (unsigned char c : pat) {
                if (nodes_[cur].next[c] == 0) {
                    nodes_[cur].next[c] = static_cast<uint32_t>(nodes_.size());
                    nodes_.emplace_back();
                }
                cur = nodes_[cur].next[c];
            }
            ++nodes_[cur].output_count;
        }
        build_automaton();
    }

    MatchResult search(std::string_view text) const {
        MatchResult res;
        uint32_t cur = 0;
        for (unsigned char c : text) {
            ++res.comparisons;
            cur = nodes_[cur].next[c];
            res.count += nodes_[cur].output_count;
        }
        return res;
    }

    size_t memory_bytes() const { return nodes_.capacity() * sizeof(Node); }
    size_t num_states() const { return nodes_.size(); }

private:
    struct Node {
        std::array<uint32_t, 256> next{};
        uint32_t fail = 0;
        uint32_t output_count = 0;
    };
    std::vector<Node> nodes_;

    void build_automaton() {
        std::queue<uint32_t> q;
        for (int c = 0; c < 256; ++c) {
            if (nodes_[0].next[c] != 0) q.push(nodes_[0].next[c]);
        }
        while (!q.empty()) {
            uint32_t u = q.front();
            q.pop();
            uint32_t f = nodes_[u].fail;
            nodes_[u].output_count += nodes_[f].output_count;

            for (int c = 0; c < 256; ++c) {
                uint32_t v = nodes_[u].next[c];
                if (v != 0) {
                    nodes_[v].fail = nodes_[f].next[c];
                    q.push(v);
                } else {
                    nodes_[u].next[c] = nodes_[f].next[c]; // Full DFA completion
                }
            }
        }
    }
};

// Compact Code-Point Aho-Corasick using sorted edge lists (cache-friendly & low RAM for Unicode)
class AhoCorasickCodePoints {
public:
    explicit AhoCorasickCodePoints(const std::vector<std::u32string>& patterns) {
        nodes_.emplace_back();
        for (const auto& pat : patterns) {
            if (pat.empty()) continue;
            uint32_t cur = 0;
            for (char32_t cp : pat) {
                uint32_t nxt = find_child(cur, cp);
                if (nxt == 0) {
                    nxt = static_cast<uint32_t>(nodes_.size());
                    nodes_[cur].children.emplace_back(cp, nxt);
                    nodes_.emplace_back();
                }
                cur = nxt;
            }
            ++nodes_[cur].output_count;
        }
        for (auto& node : nodes_) {
            std::sort(node.children.begin(), node.children.end(),
                      [](const auto& a, const auto& b) { return a.first < b.first; });
        }
        build_failure_links();
    }

    MatchResult search(std::u32string_view text) const {
        MatchResult res;
        uint32_t cur = 0;
        for (char32_t cp : text) {
            while (cur != 0) {
                ++res.comparisons;
                uint32_t nxt = find_child_sorted(cur, cp);
                if (nxt != 0) {
                    cur = nxt;
                    goto matched;
                }
                cur = nodes_[cur].fail;
            }
            ++res.comparisons;
            cur = find_child_sorted(0, cp);
        matched:
            res.count += nodes_[cur].output_count;
        }
        return res;
    }

    size_t memory_bytes() const {
        size_t total = nodes_.capacity() * sizeof(Node);
        for (const auto& n : nodes_) {
            total += n.children.capacity() * sizeof(std::pair<char32_t, uint32_t>);
        }
        return total;
    }
    size_t num_states() const { return nodes_.size(); }

private:
    struct Node {
        std::vector<std::pair<char32_t, uint32_t>> children;
        uint32_t fail = 0;
        uint32_t output_count = 0;
    };
    std::vector<Node> nodes_;

    uint32_t find_child(uint32_t u, char32_t cp) const {
        for (const auto& [k, v] : nodes_[u].children) {
            if (k == cp) return v;
        }
        return 0;
    }

    uint32_t find_child_sorted(uint32_t u, char32_t cp) const {
        const auto& ch = nodes_[u].children;
        auto it = std::lower_bound(ch.begin(), ch.end(), cp,
                                   [](const auto& kv, char32_t val) { return kv.first < val; });
        return (it != ch.end() && it->first == cp) ? it->second : 0;
    }

    void build_failure_links() {
        std::queue<uint32_t> q;
        for (const auto& [cp, v] : nodes_[0].children) {
            nodes_[v].fail = 0;
            q.push(v);
        }
        while (!q.empty()) {
            uint32_t u = q.front();
            q.pop();
            nodes_[u].output_count += nodes_[nodes_[u].fail].output_count;
            for (const auto& [cp, v] : nodes_[u].children) {
                uint32_t f = nodes_[u].fail;
                while (f != 0 && find_child_sorted(f, cp) == 0) f = nodes_[f].fail;
                nodes_[v].fail = find_child_sorted(f, cp);
                q.push(v);
            }
        }
    }
};

} // namespace ar_match
