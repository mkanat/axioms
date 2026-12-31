#pragma once
// Align a pending position in a reply to old exchanges. Read the old pairs
// first. An input line then contains only a question and a visible prefix,
// plus a separate question used for a displacement check.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>

using Id = std::uint32_t;
using Wide = std::uint64_t;
using Words = std::vector<Id>;
using Count = std::pair<Id, Id>;
constexpr Id start = 1, stop = 2;
constexpr int width = 6, border = 4;

struct Vocabulary {
    std::unordered_map<std::string, Id> ids{{"<start>", start}, {"<end>", stop}};
    std::vector<std::string> words{"-", "<start>", "<end>"};

    Words parse(const std::string &line) {
        Words result;
        std::istringstream input(line);
        std::string word;
        while (input >> word) {
            auto [it, added] = ids.emplace(word, words.size());
            if (added)
                words.push_back(word);
            result.push_back(it->second);
        }
        return result;
    }
    void forget(Id size) {
        while (words.size() > size) {
            ids.erase(words.back());
            words.pop_back();
        }
    }
};

template <class T> void unique_order(T &values) {
    std::sort(values.begin(), values.end());
    values.erase(std::unique(values.begin(), values.end()), values.end());
}

template <class T> bool has(const T &items, Id x) {
    return std::find(items.begin(), items.end(), x) != items.end();
}

struct Exchange {
    Id day, debate;
    Words q, r;
};

struct Vote {
    Id y = 0, count = 0, total = 0;
    void offer(Id candidate, Id n) {
        if (n > count || (n == count && candidate < y)) {
            y = candidate;
            count = n;
        }
        total += n;
    }
};

// A node records every observed filler at +1 from one contiguous Collection
// C ending at the visible position. Descending adds one more origin on the left.
struct Context {
    std::vector<Count> next, left;
    Vote best, other, direct;
    std::vector<Count> outside;
    static Id lookup(const std::vector<Count> &values, Id word) {
        auto it = std::lower_bound(values.begin(), values.end(), Count{word, 0});
        return it != values.end() && it->first == word ? it->second : 0;
    }
    Id frequency(Id word) const { return lookup(next, word); }
    Id additional(Id word) const { return lookup(outside, word); }
};

struct Occurrence {
    Id row;
    int pos;
};

// A directed relation is a repeated X in the question and Y in the reply.
// For X != Y, require that Y was absent from the old question.
struct Relation {
    Id x, y, debates, days, shared;
    Wide concentration;
    Words rows;
};
struct Tally {
    Id debates = 0, days = 0, last_debate = 0, last_day = 0;
    Words rows;
    void add(Id row, const Exchange &p) {
        if (p.debate != last_debate)
            ++debates;
        if (p.day != last_day)
            ++days;
        last_debate = p.debate;
        last_day = p.day;
        rows.push_back(row);
    }
};

using Key = std::array<Id, border + width>;
Key boundary(const Words &q, const Words &prefix, int t, int k) {
    Key key{};
    for (int j = 0; j < k; ++j)
        key[j] = q[j];
    std::copy_n(prefix.begin(), t, key.begin() + border);
    return key;
}

struct Tables {
    Vocabulary lexicon;
    std::vector<Exchange> pairs;
    std::vector<Context> nodes;
    std::map<Key, Vote> opening;
    std::vector<std::vector<Relation>> links, opposite;
    Words qfreq, rfreq;
    Id size = 0;

    void train(const std::string &filename) {
        std::ifstream input(filename);
        std::string line, debate, q, r, previous;
        // Resolve tied next words in first reply occurrence order. A
        // permutation of training questions must leave Local unchanged.
        while (std::getline(input, line))
            lexicon.parse(line.substr(line.rfind('\t') + 1));
        if (!input.eof())
            throw std::runtime_error("Cannot read training pairs");
        input.clear();
        input.seekg(0);
        Id day = 0, doc = 0;
        while (std::getline(input, line)) {
            std::istringstream row(line);
            if (!std::getline(row, debate, '\t') || !std::getline(row, q, '\t') ||
                !std::getline(row, r) || debate < previous)
                throw std::runtime_error("Expected chronological debates");
            if (previous.substr(0, 10) != debate.substr(0, 10))
                ++day;
            if (previous != debate)
                ++doc;
            previous = debate;
            pairs.push_back({day, doc, lexicon.parse(q), lexicon.parse(r)});
            if (pairs.back().q.size() < 3 || pairs.back().r.empty())
                throw std::runtime_error("Missing text");
        }
        if (!input.eof() || pairs.empty())
            throw std::runtime_error("No training pairs");
        size = lexicon.words.size();
        std::cerr << pairs.size() << " pairs, " << size - 3 << " forms\n";
        align();
        std::vector<Occurrence> matches;
        for (Id i = 0; i < pairs.size(); ++i)
            for (int j = 0; j < int(pairs[i].r.size()); ++j)
                matches.push_back({i, j});
        Words counts(size);
        index(matches.begin(), matches.end(), 0, counts);
        std::cerr << nodes.size() << " reply Collections\n";
        ends();
        std::cerr << opening.size() << " opening alignments\n";
    }

    // Build sorted position lists, keeping a left extension only if witnessed
    // at least twice. Include a distinct origin immediately before a reply.
    using Iterator = std::vector<Occurrence>::iterator;
    Id index(Iterator begin, Iterator end, int depth, Words &counts) {
        Id id = nodes.size();
        nodes.emplace_back();
        Words active;
        for (auto it = begin; it != end; ++it) {
            Id y = pairs[it->row].r[it->pos];
            if (!counts[y]++)
                active.push_back(y);
        }
        std::sort(active.begin(), active.end());
        nodes[id].next.reserve(active.size());
        for (Id y : active) {
            nodes[id].next.emplace_back(y, counts[y]);
            nodes[id].best.offer(y, counts[y]);
            counts[y] = 0;
        }
        if (depth == width)
            return id;
        auto origin = [&](Occurrence o) -> Id {
            int p = o.pos - depth;
            return p > 0 ? pairs[o.row].r[p - 1] : p == 0 ? start : 0;
        };
        std::sort(begin, end, [&](Occurrence a, Occurrence b) { return origin(a) < origin(b); });
        for (auto it = begin; it != end;) {
            Id x = origin(*it);
            auto next = it + 1;
            while (next != end && origin(*next) == x)
                ++next;
            if (x && next - it >= 2) {
                Id child = index(it, next, depth + 1, counts);
                nodes[id].left.emplace_back(x, child);
            }
            it = next;
        }
        return id;
    }
    Count local(const Words &prefix) const {
        Id id = 0, d = 0;
        while (d < width && d <= prefix.size()) {
            Id x = d == prefix.size() ? start : prefix[prefix.size() - 1 - d];
            Id next = Context::lookup(nodes[id].left, x);
            if (!next)
                break;
            id = next;
            ++d;
        }
        return {id, d};
    }

    // Align one end of Q, Start of R, and the exact visible prefix of R.
    void ends() {
        for (int t = 0; t < width; ++t) {
            for (int k = 1; k <= border; ++k) {
                std::map<Key, Words> table;
                for (const auto &p : pairs) {
                    if (int(p.q.size()) <= k || int(p.r.size()) <= t)
                        continue;
                    table[boundary(p.q, p.r, t, k)].push_back(p.r[t]);
                }
                for (auto &[key, opts] : table) {
                    if (opts.size() < 10)
                        continue;
                    std::sort(opts.begin(), opts.end());
                    Vote v;
                    for (auto it = opts.begin(); it != opts.end();) {
                        auto next = std::upper_bound(it, opts.end(), *it);
                        v.offer(*it, next - it);
                        it = next;
                    }
                    opening[key] = v;
                }
            }
        }
    }
    std::pair<int, Vote> match(const Words &q, const Words &prefix) const {
        if (prefix.size() >= width)
            return {};
        for (int k = std::min(border, int(q.size()) - 1); k >= 1; --k) {
            auto it = opening.find(boundary(q, prefix, prefix.size(), k));
            if (it != opening.end())
                return {k, it->second};
        }
        return {};
    }

    // Same ordered pair at -1 and +1. Boundary symbols are excluded.
    using Slots = std::vector<std::vector<Wide>>;
    static void observe(const Words &words, Slots &slots) {
        for (size_t j = 1; j + 1 < words.size(); ++j)
            if (words[j + 1] != stop)
                slots[words[j]].push_back((Wide(words[j - 1]) << 32) | words[j + 1]);
    }
    static Id common(const std::vector<Wide> &a, const std::vector<Wide> &b) {
        if (a.size() > b.size())
            return common(b, a);
        Id count = 0;
        for (auto key : a)
            count += std::binary_search(b.begin(), b.end(), key);
        return count;
    }

    void align() {
        const Wide n = pairs.size();
        links.resize(size);
        qfreq.resize(size);
        rfreq.resize(size);
        std::vector<Words> where(size), replies(n), additions(n);
        Slots slots(size);
        for (Id i = 0; i < n; ++i) {
            auto q = pairs[i].q;
            auto &r = replies[i];
            r = pairs[i].r;
            observe(q, slots);
            observe(r, slots);
            unique_order(q);
            unique_order(r);
            for (Id x : q) {
                ++qfreq[x];
                where[x].push_back(i);
            }
            for (Id y : r) {
                ++rfreq[y];
                if (!std::binary_search(q.begin(), q.end(), y))
                    additions[i].push_back(y);
            }
        }
        for (auto &list : slots)
            unique_order(list);
        std::vector<Tally> hits(size);
        Id number = 0;
        for (Id x = 3; x < size; ++x) {
            if (qfreq[x] < 5 || qfreq[x] * 10 > n)
                continue;
            Words active;
            for (Id i : where[x]) {
                auto add = [&](Id y) {
                    if (y < 3 || rfreq[y] < 5 || rfreq[y] * 10 > n)
                        return;
                    if (hits[y].rows.empty())
                        active.push_back(y);
                    hits[y].add(i, pairs[i]);
                };
                if (std::binary_search(replies[i].begin(), replies[i].end(), x))
                    add(x);
                for (Id y : additions[i])
                    add(y);
            }
            for (Id y : active) {
                auto &t = hits[y];
                Wide ratio = n * t.rows.size() / (Wide(qfreq[x]) * rfreq[y]);
                if (t.days >= 4 && t.rows.size() >= 5 && ratio >= 10) {
                    Id shared = x == y ? 0 : common(slots[x], slots[y]);
                    links[x].push_back({x, y, t.debates, t.days, shared, ratio, std::move(t.rows)});
                    ++number;
                }
                t = {};
            }
        }
        opposite.resize(size);
        for (auto &set : links)
            for (const auto &l : set) {
                if (l.x == l.y)
                    continue;
                Relation flipped = l;
                std::swap(flipped.x, flipped.y);
                opposite[l.y].push_back(std::move(flipped));
            }
        std::cerr << number << " repeated alignments\n";
    }

    // Independently count positions in all old turns outside the selected
    // exchanges. Only the left-hand origins come from the reply index.
    void corroborate(const std::string &filename) {
        std::ifstream in(filename);
        std::vector<Words> seen(nodes.size());
        std::string line;
        Wide total = 0;
        while (std::getline(in, line)) {
            auto row = lexicon.parse(line);
            row.push_back(stop);
            total += row.size() - 1;
            for (int j = 0; j < int(row.size()); ++j) {
                Id id = 0;
                for (int d = 0; d < width && d <= j; ++d) {
                    Id x = d == j ? start : row[j - 1 - d];
                    id = Context::lookup(nodes[id].left, x);
                    if (!id)
                        break;
                    seen[id].push_back(row[j]);
                }
            }
        }
        if (!in.eof() || !total)
            throw std::runtime_error("No other turns");
        std::cerr << total << " tokens in other turns\n";
        for (Id id = 0; id < nodes.size(); ++id) {
            auto &c = nodes[id];
            auto &ys = seen[id];
            std::sort(ys.begin(), ys.end());
            for (auto it = ys.begin(); it != ys.end();) {
                auto next = std::upper_bound(it, ys.end(), *it);
                c.other.offer(*it, next - it);
                c.outside.emplace_back(*it, next - it);
                it = next;
            }
            Words{}.swap(ys);
            c.direct = c.best;
            for (auto [y, n] : c.next) {
                if (n == c.best.count && c.additional(y) > c.additional(c.direct.y))
                    c.direct.y = y;
            }
        }
        links.resize(lexicon.words.size());
        opposite.resize(lexicon.words.size());
        size = lexicon.words.size();
    }

    // Did a single old aligned exchange already show this entire placement?
    Id together(const Relation &link, const Words &prefix, Id d) const {
        Id count = 0;
        for (Id i : link.rows) {
            const auto &r = pairs[i].r;
            for (int j = 0; j < int(r.size()); ++j) {
                if (r[j] != link.y || j + 1 < int(d))
                    continue;
                if (d > prefix.size() && j != int(prefix.size()))
                    continue;
                Id w = std::min<Id>(d, prefix.size());
                if (j >= int(w) && std::equal(r.begin() + j - w, r.begin() + j, prefix.end() - w)) {
                    ++count;
                    break;
                }
            }
        }
        return count;
    }
};

struct Source {
    Words q;
    std::vector<const Relation *> links;

    Source(const Tables &tables, const Words &question, bool flip = false) : q(question) {
        const auto &relations = flip ? tables.opposite : tables.links;
        Words anchors = q;
        unique_order(anchors);
        for (Id x : anchors) {
            if (x >= tables.size)
                continue;
            for (const auto &link : relations[x])
                if (link.x == link.y || !std::binary_search(anchors.begin(), anchors.end(), link.y))
                    links.push_back(&link);
        }
    }
    Count copy(const Words &prefix) const {
        Id longest = 0, y = 0;
        for (size_t j = 1; j < q.size(); ++j) {
            Id w = 0;
            while (w < j && w < prefix.size() && prefix[prefix.size() - 1 - w] == q[j - 1 - w])
                ++w;
            if (w >= longest && w) {
                longest = w;
                y = q[j];
            }
        }
        return {y, longest};
    }
};
