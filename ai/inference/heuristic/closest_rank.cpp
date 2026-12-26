// Closest Rank Heuristic, with the same tie-breaking as heuristic.py.
// g++ -O3 -march=native -std=c++20 closest_rank.cpp -o /tmp/closest_rank
// /tmp/closest_rank 4 --trace <<< "0 1 2 0 1 3"
// Supply one integer rank per difference AB AC AD ... BC BD ... CD.
// Lower ranks mean smaller differences. Equal ranks are allowed.
// Output pairs of zero-based difference indices with --trace, then count Q.
// The driver verifies all required comparisons, outside the timed region.

#include <algorithm>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

class Strategy {
    using Word = std::uint64_t;
    using Matrix = std::vector<Word>;
    using Choice = std::tuple<int, int, int>; // gap, first index, second index
    static constexpr Choice done{std::numeric_limits<int>::max(), -1, -1};
    struct Anchor {
        std::vector<int> ids;
        bool dirty = true;
        Choice choice = done;
    };

    int m, words;
    Matrix up, down;
    std::vector<int> scores;
    std::vector<std::pair<int, int>> ends;
    std::vector<Anchor> anchors;
    std::vector<Word> new_successors;

    Word* row(Matrix& matrix, int i) {
        return matrix.data() + std::size_t(i) * words;
    }

    bool le(int i, int j) const {
        return (up[std::size_t(i) * words + j / 64] >> (j % 64)) & 1;
    }

    // All and only the affected rows have at least one new bit.
    void extend(Matrix& matrix, int i, const Word* extra, int direction) {
        Word* bits = row(matrix, i);
        int count = 0;
        for (int k = 0; k < words; ++k) {
            count += std::popcount(extra[k] & ~bits[k]);
            bits[k] |= extra[k];
        }
        scores[i] += direction * count;
        auto [a, b] = ends[i];
        anchors[a].dirty = anchors[b].dirty = true;
    }

    // Add a <= b. Only predecessors of a that don't already precede b
    // gain successors, and the corresponding dual holds for successors of b.
    void add(int a, int b) {
        const Word* pred = row(down, a);
        const Word* succ = row(up, b);
        for (int k = 0; k < words; ++k) {
            new_successors[k] = succ[k] & ~row(up, a)[k];
        }
        for (int k = 0; k < words; ++k) {
            Word mask = pred[k] & ~row(down, b)[k];
            for (; mask; mask &= mask - 1) {
                extend(up, 64 * k + std::countr_zero(mask), succ, 1);
            }
        }
        for (int k = 0; k < words; ++k) {
            Word mask = new_successors[k];
            for (; mask; mask &= mask - 1) {
                extend(down, 64 * k + std::countr_zero(mask), pred, -1);
            }
        }
    }

    // A known smaller difference has more known successors and fewer
    // known predecessors, hence a strictly higher score.
    // With distinct scores, if every adjacent pair in an interval is
    // known, its endpoints are comparable by transitivity. Consequently a
    // minimum-gap unknown pair is adjacent. For an equal-score group either
    // a zero-gap question exists, or the entire group is known equal and
    // only its lowest index matters for comparisons outside the group.
    Choice choose(Anchor& anchor) const {
        auto& ids = anchor.ids;
        std::sort(ids.begin(), ids.end(), [this](int i, int j) {
            return std::tie(scores[i], i) < std::tie(scores[j], j);
        });
        Choice best = done;
        int first = ids.front();
        for (int j : ids) {
            if (j == first) continue;
            const int gap = scores[j] - scores[first];
            if (!gap) {
                if (!le(first, j)) best = std::min(best, Choice{0, first, j});
            } else {
                if (gap <= std::get<0>(best) && !le(j, first)) {
                    best = std::min(best, Choice{gap, std::min(first, j), std::max(first, j)});
                }
                first = j;
            }
        }
        return best;
    }

public:
    explicit Strategy(int n)
        : m(n * (n - 1) / 2), words((m + 63) / 64), up(std::size_t(m) * words),
          down(up.size()), scores(m), anchors(n), new_successors(words) {
        for (int a = 0; a < n; ++a) {
            for (int b = a + 1; b < n; ++b) {
                int i = ends.size();
                ends.emplace_back(a, b);
                anchors[a].ids.push_back(i);
                anchors[b].ids.push_back(i);
                row(up, i)[i / 64] = row(down, i)[i / 64] = Word{1} << (i % 64);
            }
        }
    }

    template<class Ask>
    std::size_t run(Ask ask) {
        std::size_t count = 0;
        while (true) {
            Choice best = done;
            for (auto& anchor : anchors) {
                if (anchor.dirty) {
                    anchor.choice = choose(anchor);
                    anchor.dirty = false;
                }
                best = std::min(best, anchor.choice);
            }
            auto [gap, i, j] = best;
            if (i < 0) return count;
            int answer = ask(i, j);
            if (answer <= 0) add(i, j);
            if (answer >= 0) add(j, i);
            ++count;
        }
    }

    bool verify(const std::vector<int>& ranks) const {
        for (const auto& anchor : anchors) {
            for (int i : anchor.ids) {
                for (int j : anchor.ids) {
                    if (le(i, j) != (ranks[i] <= ranks[j])) return false;
                }
            }
        }
        return true;
    }
};

int main(int argc, char** argv) try {
    bool trace = argc == 3 && std::string(argv[2]) == "--trace";
    if (argc != 2 && !trace) throw std::runtime_error("Usage: closest_rank N [--trace]");
    std::size_t end;
    int n = std::stoi(argv[1], &end);
    if (argv[1][end] || n < 2 || n > 46340) {
        throw std::runtime_error("Invalid entity count");
    }
    std::vector<int> ranks(n * (n - 1) / 2);
    for (int& rank : ranks) {
        if (!(std::cin >> rank)) throw std::runtime_error("Expected one integer rank per difference");
    }
    auto start = std::chrono::steady_clock::now();
    Strategy strategy(n);
    auto count = strategy.run([&](int i, int j) {
        if (trace) std::cout << i << ' ' << j << '\n';
        return (ranks[i] > ranks[j]) - (ranks[i] < ranks[j]);
    });
    std::chrono::duration<double> elapsed = std::chrono::steady_clock::now() - start;
    if (!strategy.verify(ranks)) throw std::runtime_error("Invalid inference");
    std::cout << "count " << count << '\n';
    std::cerr << "seconds " << elapsed.count() << '\n';
} catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return EXIT_FAILURE;
}
