#pragma once
#include "methods.hpp"

// Choose a possible later Mass using only Q and the visible part of R.
// Use that choice as a new origin while filling in the intervening positions.
constexpr int horizon = 12, length = 16;
struct Goal {
    const Relation *link = nullptr;
    int d = 0, w = 0, rows = 0, cues = 0, paired = 0;
    Id rate = 0, neighbors = 0;
    Occurrence old{};
};

struct Planning {
    std::vector<std::vector<Occurrence>> first;

    void build(const Tables &t) {
        first.resize(t.size);
        Words seen(t.size);
        for (Id i = 0; i < t.pairs.size(); ++i) {
            auto &r = t.pairs[i].r;
            for (int p = 0; p < std::min(32, int(r.size())); ++p) {
                if (seen[r[p]] == i + 1)
                    continue;
                first[r[p]].push_back({i, p});
                seen[r[p]] = i + 1;
            }
        }
    }

    static int overlap(const Words &a, const Words &b, int before) {
        int k = 0;
        while (k < width) {
            if (k == before || k == int(a.size()))
                return k + (k == before && k == int(a.size()));
            if (a[a.size() - 1 - k] != b[before - 1 - k])
                break;
            ++k;
        }
        return k;
    }

    // Has X in this question got a matching neighbor on the same side
    // in two earlier exchanges which led to Y?
    static Id same_side(const Tables &t, const Source &s, const Relation &l) {
        Id n = 0;
        for (Id i : l.rows) {
            const auto &q = t.pairs[i].q;
            bool match = false;
            for (size_t j = 0; j < s.q.size() && !match; ++j) {
                if (s.q[j] != l.x)
                    continue;
                for (size_t k = 0; k < q.size(); ++k) {
                    if (q[k] != l.x)
                        continue;
                    if ((j && k && s.q[j - 1] == q[k - 1]) ||
                        (j + 1 < s.q.size() && k + 1 < q.size() && s.q[j + 1] == q[k + 1])) {
                        match = true;
                        break;
                    }
                }
            }
            n += match;
        }
        return n;
    }

    Goal target(const Tables &t, const Source &s, const Words &prefix, bool literal) const {
        std::map<Id, std::vector<const Relation *>> available;
        for (auto l : s.links) {
            if ((l->x == l->y) != literal || has(prefix, l->x) || has(prefix, l->y))
                continue;
            if (l->rows.size() >= 8 && l->concentration >= 20)
                available[l->y].push_back(l);
        }
        Goal best;
        std::tuple<int, Id, int, int, Wide, int> rank{};
        for (auto &[y, support] : available) {
            const Relation *l = nullptr;
            Id rate = 0, neighbors = 0;
            for (auto a : support) {
                Id r = 10000 * a->rows.size() / t.qfreq[a->x];
                if (r < 500 || (l && r <= rate))
                    continue;
                Id n = same_side(t, s, *a);
                if (n < 2 && support.size() < 2)
                    continue;
                l = a;
                rate = r;
                neighbors = n;
            }
            if (!l)
                continue;
            Goal placement[width + 1][horizon + 1]{};
            for (auto o : first[y]) {
                const auto &r = t.pairs[o.row].r;
                for (int d = 2; d <= horizon && d <= o.pos + 1; ++d) {
                    int w = overlap(prefix, r, o.pos + 1 - d);
                    for (int k = prefix.empty() ? 1 : 2; k <= w; ++k) {
                        auto &g = placement[k][d];
                        if (!g.rows)
                            g = {l, d, k, 0, int(support.size()), 0, rate, neighbors, o};
                        ++g.rows;
                        g.paired += std::binary_search(l->rows.begin(), l->rows.end(), o.row);
                    }
                }
            }
            for (auto &line : placement)
                for (auto &g : line) {
                    if (g.rows < 2)
                        continue;
                    auto key = std::tuple(g.w, g.rate, g.cues, g.rows, l->concentration, -g.d);
                    if (!best.link || key > rank) {
                        best = g;
                        rank = key;
                    }
                }
        }
        return best;
    }

    // With j positions to go before the chosen word, align a Collection
    // (last visible, candidate) in that column. The next turn of the loop
    // takes the chosen candidate as its left-hand origin.
    Id bridge(const Tables &t, const Goal &goal, const Words &line, int j, int minimum) const {
        std::map<Id, Id> options;
        for (auto o : first[goal.link->y]) {
            if (o.pos < j)
                continue;
            const auto &r = t.pairs[o.row].r;
            int p = o.pos - j;
            if (overlap(line, r, p) >= minimum)
                ++options[r[p]];
        }
        if (options.empty())
            throw std::runtime_error("Disconnected bridge");
        Id best = 0;
        std::tuple<int, Id, Id, Id> rank{};
        for (auto [z, n] : options) {
            Id node = 0, local = 0, other = 0;
            int k = 0;
            while (k < width && k <= int(line.size())) {
                Id x = k == int(line.size()) ? start : line[line.size() - 1 - k];
                Id next = Context::lookup(t.nodes[node].left, x);
                if (!next || !t.nodes[next].frequency(z))
                    break;
                node = next;
                ++k;
                local = t.nodes[node].frequency(z);
                other = t.nodes[node].additional(z);
            }
            auto key = std::tuple(k, local, n, other);
            if (!best || key > rank) {
                rank = key;
                best = z;
            }
        }
        return best;
    }

    void realize(const Tables &t, const Source &s, const Goal &g, Words line, char mode) const {
        auto cut = line.size();
        if (g.link) {
            if (mode == 'c') {
                int begin = g.old.pos + 1 - g.d;
                const auto &r = t.pairs[g.old.row].r;
                for (int j = begin; j < int(r.size()) && j < begin + length; ++j)
                    line.push_back(r[j]);
            } else {
                if (mode == 'b' || mode == 'w')
                    for (int j = g.d - 1; j > 0; --j) {
                        int minimum = mode == 'b' || line.empty() ? 1 : 2;
                        line.push_back(bridge(t, g, line, j, minimum));
                    }
                else
                    continue_to(t, s, line, cut + g.d - 1, Method::Full);
                if (line.empty() || line.back() != stop)
                    line.push_back(g.link->y);
            }
        }
        continue_to(t, s, line, cut + length, Method::Full);
        display(t, line, cut);
    }
    static void describe(const Tables &t, const Goal &g) {
        std::cout << '\t';
        if (!g.link) {
            std::cout << "-";
            return;
        }
        std::cout << t.lexicon.words[g.link->x] << ' ' << t.lexicon.words[g.link->y] << ' ' << g.w
                  << ' ' << g.d << ' ' << g.rows << ' ' << g.cues << ' ' << g.link->concentration << ' '
                  << g.old.row << ' ' << g.paired << ' ' << g.rate << ' ' << g.neighbors;
    }
    // Try one change of origin inside two earlier Collections aligned on
    // the same future Y. The right donor can differ from every row that
    // admits the visible prefix. Preserve an intervening shared Collection.
    // In the stronger check, require a repeated occurrence of the whole
    // splice plus the two changed outside positions, with the same margin
    // used for the other positional checks.
    static bool supported(const Tables &t, const Words &left, int before, int shared, Id z) {
        if (shared + 1 > width)
            return false;
        Id node = 0;
        for (int k = 1; k <= shared + 1; ++k) {
            node = Context::lookup(t.nodes[node].left, left[before - k]);
            if (!node)
                return false;
        }
        const auto &c = t.nodes[node];
        Id n = c.frequency(z), m = c.additional(z);
        return n + m >= 2 && (4 * n >= c.direct.count || (m && 4 * m >= c.other.count));
    }
    void join(const Tables &t, const Source &s, const Words &prefix, const Goal &g,
              bool checked) const {
        Words result;
        int joint = 0, match = 0, cut = 0;
        Occurrence a{}, b{};
        if (g.link) {
            const auto &l = *g.link;
            Words natural = prefix;
            continue_to(t, s, natural, prefix.size() + g.d, Method::Full);
            std::tuple<int, int, int, int> rank{};
            for (auto left : first[l.y]) {
                int start_at = left.pos + 1 - g.d;
                const auto &r = t.pairs[left.row].r;
                if (start_at < 0 || overlap(prefix, r, start_at) < g.w)
                    continue;
                int same = 0;
                while (same < g.d && prefix.size() + same < natural.size() &&
                       r[start_at + same] == natural[prefix.size() + same])
                    ++same;
                for (auto right : first[l.y]) {
                    const auto &v = t.pairs[right.row].r;
                    int before = right.pos + 1 - g.d;
                    // Exclude a copy of either donor through Y. There must
                    // be a changed Mass on both sides of the shared origin.
                    int prior = 0;
                    for (int j = 0; j < g.d - 1; ++j) {
                        if (j + before < 0 || r[start_at + j] != v[before + j]) {
                            prior = 0;
                            continue;
                        }
                        ++prior;
                        int split = j + 1;
                        if (prior == split || before + split <= prior || split >= g.d - 1 ||
                            r[start_at + split] == v[before + split])
                            continue;
                        int linked = std::binary_search(l.rows.begin(), l.rows.end(), right.row);
                        auto key = std::tuple(prior, linked, std::min(same, split), split);
                        if (key <= rank)
                            continue;
                        if (checked &&
                            (!linked || !supported(t, r, start_at + split, prior, v[before + split])))
                            continue;
                        rank = key;
                        a = left;
                        b = right;
                        cut = split;
                        match = prior;
                        joint = linked;
                    }
                }
            }
            if (match) {
                const auto &r = t.pairs[a.row].r;
                const auto &v = t.pairs[b.row].r;
                auto left = r.begin() + a.pos + 1 - g.d;
                auto right = v.begin() + (b.pos + 1 - g.d + cut);
                result.assign(left, left + cut);
                for (auto it = right; it != v.end() && result.size() < length; ++it)
                    result.push_back(*it);
            }
        }
        if (!match) {
            std::cout << "\t-";
            realize(t, s, g, prefix, 'w');
            return;
        }
        std::cout << '\t' << a.row << ' ' << a.pos << ' ' << b.row << ' ' << b.pos << ' ' << cut << ' '
                  << match << ' ' << joint;
        display(t, result);
    }
    void write(const Tables &t, const Source &s, const Source &wrong, const Words &prefix) const {
        auto g = target(t, s, prefix, false);
        auto e = target(t, s, prefix, true);
        auto b = target(t, wrong, prefix, false);
        describe(t, g);
        describe(t, e);
        describe(t, b);
        complete(t, s, prefix, Method::Full, length);
        realize(t, s, g, prefix, 'b');
        realize(t, s, g, prefix, 'w');
        realize(t, s, g, prefix, 'f');
        realize(t, s, g, prefix, 'c');
        realize(t, s, e, prefix, 'w');
        realize(t, wrong, b, prefix, 'w');
        join(t, s, prefix, g, false);
        join(t, s, prefix, g, true);
    }
};
