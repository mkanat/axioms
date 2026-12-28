// Exhaustive Closest Rank tie-breaking experiments on four or five Entities.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <utility>

constexpr int max_differences = 10;
using Mask = unsigned;
using Rows = std::array<Mask, max_differences>;

struct State {
    Rows up{}, down{};

    State() {
        for (int i = 0; i < max_differences; ++i)
            up[i] = down[i] = 1u << i;
    }

    // Add i <= j. All predecessors of i now precede all successors of j.
    void add(int i, int j) {
        Mask pred = down[i], succ = up[j], new_up = succ & ~up[i];
        for (Mask x = pred & ~down[j]; x; x &= x - 1)
            up[std::countr_zero(x)] |= succ;
        for (Mask x = new_up; x; x &= x - 1)
            down[std::countr_zero(x)] |= pred;
    }
};

enum Policy { Alphabetical, Minimum, Total, Both, Coverage, Lookahead };
const char *names[] = {"alphabetical",       "minimum",  "total",
                       "minimum then total", "coverage", "lookahead"};

struct Experiment {
    int m = 0;
    Rows incident{};
    Policy policy;
    std::array<long long, 31> counts{};
    int deviations = 0;

    Experiment(int n, Policy policy) : policy(policy) {
        Rows endpoints{};
        for (int i = 0; i < n; ++i)
            for (int j = i + 1; j < n; ++j)
                endpoints[m++] = (1u << i) | (1u << j);
        for (int i = 0; i < m; ++i)
            for (int j = 0; j < m; ++j)
                if (i != j && (endpoints[i] & endpoints[j]))
                    incident[i] |= 1u << j;
    }

    // The equal answer settles the union of both strict answers' questions.
    // Its gain can never determine a smaller minimum.
    int gain(const State &s, int i, int j) const {
        int count = 0;
        for (Mask x = s.down[i] & ~s.down[j]; x; x &= x - 1) {
            int k = std::countr_zero(x);
            count += std::popcount(incident[k] & s.up[j] & ~(s.up[k] | s.down[k]));
        }
        return count;
    }

    int priority(const State &s, int i, int j) const {
        if (policy == Alphabetical || policy == Lookahead)
            return 0;
        if (policy == Coverage)
            return std::popcount(incident[i] & ~(s.up[i] | s.down[i])) +
                   std::popcount(incident[j] & ~(s.up[j] | s.down[j]));
        int a = gain(s, i, j), b = gain(s, j, i);
        if (policy == Minimum)
            return std::min(a, b);
        if (policy == Total)
            return a + b;
        return 64 * std::min(a, b) + a + b;
    }

    // Try all minimum-gap questions until one succeeds for all three
    // answers. Roll back the histogram when a choice fails.
    bool visit(const State &s, int depth, int limit) {
        int scores[max_differences];
        for (int i = 0; i < m; ++i)
            scores[i] = std::popcount(s.up[i]) - std::popcount(s.down[i]);
        int gap = 100, best = -1, size = 0, pending_count = 0;
        std::pair<int, int> options[30];
        for (int i = 0; i < m; ++i) {
            Mask pending = incident[i] & ~((2u << i) - 1) & ~(s.up[i] | s.down[i]);
            pending_count += std::popcount(pending);
            for (Mask x = pending; x; x &= x - 1) {
                int j = std::countr_zero(x);
                int g = std::abs(scores[i] - scores[j]);
                if (g > gap)
                    continue;
                int p = priority(s, i, j);
                if (g < gap || p > best) {
                    gap = g;
                    best = p;
                    size = 0;
                }
                if (!size || policy == Lookahead)
                    options[size++] = {i, j};
            }
        }
        if (!size) {
            ++counts[depth];
            return true;
        }
        if (depth == limit)
            return false;
        // If all unanswered questions fit, the first option always works.
        bool backtrack = depth + pending_count > limit;
        int before = deviations;
        decltype(counts) saved;
        if (backtrack)
            saved = counts;
        for (int k = 0; k < size; ++k) {
            auto [a, b] = options[k];
            State forward = s, reverse = s;
            forward.add(a, b);
            reverse.add(b, a);
            if (visit(forward, depth + 1, limit) && visit(reverse, depth + 1, limit)) {
                forward.add(b, a);
                if (visit(forward, depth + 1, limit)) {
                    deviations += k != 0;
                    return true;
                }
            }
            assert(backtrack);
            counts = saved;
            deviations = before;
        }
        return false;
    }

    void run() {
        if (!visit(State{}, 0, policy == Lookahead ? (m == 6 ? 10 : 22) : 30))
            throw std::logic_error("No tree found");
        long long leaves = 0, sum = 0;
        int worst = 0;
        for (int i = 0; i <= 30; ++i) {
            leaves += counts[i];
            sum += i * counts[i];
            if (counts[i])
                worst = i;
        }
        assert(leaves == (m == 6 ? 3147 : 22840883));
        std::cout << m << " differences, " << names[policy] << ", mean " << std::fixed
                  << std::setprecision(6) << double(sum) / leaves << ", worst " << worst
                  << ", cases at worst " << counts[worst] << std::endl;
        if (policy == Lookahead)
            std::cout << "Exceptions to alphabetical order: " << deviations << std::endl;
    }
};

int main() {
    for (int n : {4, 5})
        for (Policy p : {Alphabetical, Minimum, Total, Both, Coverage, Lookahead})
            Experiment(n, p).run();
}
