// Reconstruct the ballots directly from pairs of integer sequences.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <optional>
#include <span>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace {
using Word = std::uint32_t;
using Text = std::span<const Word>;
using Key = std::array<Word, 17>;
constexpr Word end = 0, start = 1, position = Word{1} << 30, missing = UINT32_MAX;
static_assert(std::endian::native == std::endian::little);

Word at(Text text, size_t i) {
    if (i == text.size()) return end;
    return i < text.size() ? text[i] : missing;
}

// Keep one row of the matrix of common suffix lengths. Each column is
// indexed by the number of source words consumed, including column zero.
struct Alignment {
    explicit Alignment(Text source) : source(source), lengths(source.size() + 1) {}
    Text source;
    std::vector<int> lengths;
    int a = 0, b = 0, width = 0, n = 0;

    void append(Word next) {
        ++n;
        std::tuple<int, int, int, int> best{};
        for (int i = int(source.size()); i > 0; --i) {
            lengths[i] = next == source[i - 1] ? lengths[i - 1] + 1 : 0;
            if (lengths[i]) {
                best = std::max(
                    best, std::tuple{lengths[i], -std::abs(i - (a + n - b)), -std::abs(i - n), -i});
            }
        }
        if (std::get<0>(best)) {
            a = -std::get<3>(best);
            b = n;
            width = std::get<0>(best);
        }
    }

    Key key(Text prefix) const {
        Key result{};
        if (n) {
            result[0] = a == n && b == n && width == n ? 1 : 2 + std::min(6, n - b);
        }
        for (int j = 0; j < 8; ++j) {
            result[1 + 2 * j] = j < n ? prefix[n - j - 1] : start;
            result[2 + 2 * j] = a + j < int(source.size()) ? source[a + j] : end;
        }
        return result;
    }

    Word mark(Text continuation) const {
        if (continuation.empty()) return end;
        if (at(source, a) == continuation[0]) return position;
        for (int j = a + 1; j <= a + 64 && j < int(source.size()); ++j) {
            if (source[j] == continuation[0] && at(source, j + 1) == at(continuation, 1)) {
                return position + j - a;
            }
        }
        return continuation[0];
    }

    Word project(Word mark) const {
        if (mark == missing || mark < position) return mark;
        return at(source, a + (mark - position));
    }
};

Word read_word(std::istream& in) {
    Word n;
    in.read(reinterpret_cast<char*>(&n), sizeof(n));
    return n;
}

std::vector<Word> read_text(std::istream& in) {
    std::vector<Word> row(read_word(in));
    in.read(reinterpret_cast<char*>(row.data()), row.size() * sizeof(Word));
    return row;
}

struct Pairs {
    std::ifstream in;
    Word rows, sites;

    explicit Pairs(const std::string& path) : in(path + ".ids", std::ios::binary) {
        in.exceptions(std::ios::failbit | std::ios::badbit);
        rows = read_word(in);
        sites = read_word(in);
    }

    void each(auto visit) {
        for (Word page = 0; page < rows; ++page) {
            auto a = read_text(in), t = read_text(in);
            if (!a.empty() && !t.empty()) visit(page, Text(a), Text(t));
        }
    }
};

// The same openings enter three separately sorted lists. Store their
// coordinates once, with both flanks oriented outwards from the cut.
struct Donor {
    Word page, cut, literal, mark, state, left, right;
};
using Interval = std::span<const Word>;

struct Corpus {
    std::vector<Word> text;
    std::vector<Donor> sites;

    explicit Corpus(Pairs pairs) {
        sites.reserve(pairs.sites);
        text.reserve(4 * size_t(pairs.sites));
        pairs.each([&](Word page, Text source, Text target) {
            text.insert(text.end(), target.rbegin(), target.rend());
            Word left = text.size();
            text.insert(text.end(), 8, start);
            Word right = text.size();
            text.insert(text.end(), source.begin(), source.end());
            text.insert(text.end(), 8, end);
            Alignment origin(source);
            for (Word n = 0; n <= target.size(); ++n) {
                if (n) origin.append(target[n - 1]);
                sites.push_back({page, n, at(target, n), origin.mark(target.subspan(n)),
                                 origin.key(target.first(n))[0], left - n, right + origin.a});
            }
        });
        if (sites.size() != pairs.sites) throw std::runtime_error("bad site count");
    }

    Text suffix(Word index) const {
        const Donor& d = sites[index];
        return Text(text).subspan(d.left, d.cut + 1);
    }

    Word column(Word index, Word j, bool reverse) const {
        const auto& d = sites[index];
        if (!j) return d.state;
        Word side = (j % 2 == 1) != reverse ? d.left : d.right;
        return text[side + (j - 1) / 2];
    }
};

struct Count {
    Word total = 0;
    const Donor* first = nullptr;
    void include(const Donor& d) {
        ++total;
        if (!first || std::tie(d.page, d.cut) < std::tie(first->page, first->cut)) {
            first = &d;
        }
    }
};

struct Poll {
    std::map<Word, Count> tally;
    Word winner = missing;
    Count best{};
    void add(Word word, const Donor& d) {
        auto& count = tally[word];
        count.include(d);
        if (count.total > best.total ||
            (count.total == best.total && std::tie(count.first->page, count.first->cut) <
                                              std::tie(best.first->page, best.first->cut))) {
            best = count;
            winner = word;
        }
    }
    Word count(Word word) const {
        auto it = tally.find(word);
        return it == tally.end() ? 0 : it->second.total;
    }
};

using Ballot = std::array<Word, 9>;
constexpr Ballot empty{0, missing, 0, 0, missing, missing, missing, missing, 0};

bool three_pages(const Corpus& data, Interval group) {
    Word first = data.sites[group.front()].page, second = missing;
    for (Word index : group) {
        const auto& d = data.sites[index];
        if (d.page == first) continue;
        if (second == missing) second = d.page;
        if (d.page != second) return true;
    }
    return false;
}

struct Panel {
    Poll marked, raw, among;
    Ballot result = empty;

    Panel(const Corpus& data, Interval group) {
        if (group.empty()) return;
        for (Word index : group) {
            const auto& d = data.sites[index];
            marked.add(d.mark, d);
            raw.add(d.literal, d);
        }
        for (Word index : group) {
            const auto& d = data.sites[index];
            if (d.mark == marked.winner) among.add(d.literal, d);
        }
        const auto& first = *marked.best.first;
        result = {0,         marked.winner, marked.best.total, Word(group.size()), first.page,
                  first.cut, first.literal, raw.winner,        raw.best.total};
    }

    Ballot ballot(Word columns) const {
        Ballot copy = result;
        copy[0] = columns;
        return copy;
    }

    Word majority() const { return 2 * marked.best.total > result[3] ? marked.winner : missing; }

    Word merge(const Alignment& origin) const {
        // A strict majority survives projection whenever its position is valid.
        // If it is invalid, fewer than half the votes remain.
        if (majority() != missing) return origin.project(marked.winner);
        // Only a word receiving some positional votes can gain a new majority.
        std::map<Word, Word> moved;
        for (auto it = marked.tally.lower_bound(position); it != marked.tally.end(); ++it) {
            Word word = origin.project(it->first);
            if (word == missing) continue;
            moved[word] += it->second.total;
            if (2 * (moved[word] + marked.count(word)) > result[3]) return word;
        }
        return missing;
    }
};

struct Result {
    Ballot triple = empty, single = empty;
    Word projected = missing, mode = missing, merged = missing, retreat = missing;
    Word same = 0, raw_count = 0;
    Word decision() const { return 2 * triple[2] > triple[3] ? projected : missing; }
};

struct Index {
    const Corpus& data;
    bool reverse;
    std::vector<Word> order;
    std::map<std::pair<size_t, size_t>, Panel> panels;

    Index(const Corpus& corpus, bool swapped)
        : data(corpus), reverse(swapped), order(data.sites.size()) {
        std::iota(order.begin(), order.end(), 0);
        std::ranges::sort(order, [&](Word a, Word b) {
            for (Word j = 0; j < 17; ++j) {
                Word x = data.column(a, j, reverse), y = data.column(b, j, reverse);
                if (x != y) return x < y;
            }
            return false;
        });
    }

    const Panel& panel(Interval group, std::optional<Panel>& scratch) {
        // Reuse large polls, keeping their projection into each query separate.
        if (group.size() < 128) return scratch.emplace(data, group);
        auto key = std::pair{group.data() - order.data(), group.size()};
        return panels.try_emplace(key, data, group).first->second;
    }

    Result lookup(const Alignment& origin, Key key, bool details) {
        if (reverse) {
            for (int i = 1; i < 17; i += 2)
                std::swap(key[i], key[i + 1]);
        }
        std::array<Interval, 17> groups{};
        Interval current{order};
        Word one = 0, three = 0;
        for (Word i = 0; i < key.size(); ++i) {
            auto match = std::ranges::equal_range(
                current, key[i], {}, [&](Word j) { return data.column(j, i, reverse); });
            current = Interval(match);
            if (current.empty()) break;
            if (i < 2) continue;
            groups[i] = current;
            one = i;
            if (three_pages(data, current))
                three = i;
            else if (!details)
                break;
        }
        std::optional<Panel> main, scratch;
        const auto& votes = panel(groups[three], main);
        Result r;
        r.triple = votes.ballot(three);
        r.projected = origin.project(votes.marked.winner);
        r.raw_count = votes.raw.count(r.projected);
        r.mode = votes.among.winner;
        if (!details) return r;
        r.single = one == three ? r.triple : panel(groups[one], scratch).ballot(one);
        r.same = votes.among.count(r.projected);
        r.merged = votes.merge(origin);
        Word mark = votes.majority();
        for (Word i = three; i > 2 && mark == missing; --i) {
            mark = panel(groups[i - 1], scratch).majority();
        }
        r.retreat = origin.project(mark);
        return r;
    }
};

// The Simple-only index has no state or right-hand columns. Compare all
// preceding words through the first Start, including suffixes longer than eight.
using Suffix = std::array<Word, 8>;
struct Suffixes {
    const Corpus& data;
    std::vector<Word> order;
    std::map<std::pair<size_t, size_t>, Poll> polls;

    explicit Suffixes(const Corpus& corpus) : data(corpus), order(data.sites.size()) {
        std::iota(order.begin(), order.end(), 0);
        std::ranges::sort(order, [&](Word a, Word b) {
            return std::ranges::lexicographical_compare(data.suffix(a), data.suffix(b));
        });
    }

    Suffix lookup(const Alignment& origin, Text prefix) {
        Interval group{order};
        Word width = 0;
        for (; width <= prefix.size(); ++width) {
            Word word = width < prefix.size() ? prefix[prefix.size() - width - 1] : start;
            auto range = std::ranges::equal_range(group, word, {},
                                                  [&](Word i) { return data.suffix(i)[width]; });
            if (range.empty()) break;
            group = Interval(range);
        }
        Poll scratch;
        Poll& result = !width || group.size() < 128
                           ? scratch
                           : polls[{group.data() - order.data(), group.size()}];
        if (width && !result.best.total) {
            for (Word i : group)
                result.add(data.sites[i].literal, data.sites[i]);
        }
        const Donor* first = result.best.first;
        Word current = at(origin.source,
                          std::min(origin.source.size(), size_t(origin.a + origin.n - origin.b)));
        return {width,
                result.best.total,
                width ? Word(group.size()) : 0,
                first ? first->page : missing,
                first ? first->cut : missing,
                result.winner,
                result.count(current),
                current};
    }
};

struct Evidence {
    Key key;
    Result forward, backward;
    Suffix suffix;
};

struct Model {
    Index forward, backward;
    Suffixes unpaired;

    explicit Model(const Corpus& data)
        : forward(data, false), backward(data, true), unpaired(data) {}

    Evidence observe(const Alignment& origin, Text prefix, bool details, bool joint = true) {
        Key key = origin.key(prefix);
        if (!joint) return {key, {}, {}, unpaired.lookup(origin, prefix)};
        auto f = forward.lookup(origin, key, details);
        Result b;
        if (details || f.decision() != missing) b = backward.lookup(origin, key, false);
        return {key, f, b, unpaired.lookup(origin, prefix)};
    }
};

template <class Record> void emit(std::ostream& stream, const Record& record) {
    stream.write(reinterpret_cast<const char*>(record.data()), sizeof(record));
}

struct Output {
    std::ofstream ballots, reverse, suffix, replies, free;
    explicit Output(const std::string& path) {
        auto open = [&](auto& out, const std::string& extension) {
            out.exceptions(std::ios::failbit | std::ios::badbit);
            out.open(path + extension, std::ios::binary);
        };
        open(ballots, ".ballots");
        open(reverse, ".reverse");
        open(suffix, ".suffix");
        open(replies, ".replies");
        open(free, ".free");
    }
    void trace(const Alignment& origin, const Evidence& evidence) {
        const auto& [key, f, b, target] = evidence;
        emit(ballots, std::array{Word(origin.a), Word(origin.b), Word(origin.width)});
        emit(ballots, f.single);
        emit(ballots, f.triple);
        emit(ballots, std::array{f.projected, f.mode, f.merged, f.retreat, key[2], f.same, key[0],
                                 f.raw_count});
        emit(reverse, b.triple);
        emit(reverse, std::array{b.projected, b.raw_count});
        emit(suffix, target);
    }
};

// One branch per distinct answer. Policies that wrote the same words can
// share the next lookup. No policy sees the other branch's continuation.
enum Method : Word {
    base_rule,
    vote_rule,
    concur_rule,
    literal_rule,
    donor_rule,
    one_rule,
    swap_rule,
    stay_rule,
    mode_rule,
    copy_rule,
    target_rule,
    methods
};
constexpr std::array free_methods{copy_rule, target_rule, base_rule, concur_rule};
constexpr Word bit(Method policy) {
    return Word{1} << policy;
}
constexpr Word free_mask = bit(base_rule) | bit(concur_rule) | bit(copy_rule) | bit(target_rule);
using Decisions = std::array<Word, methods>;
using Replies = std::array<std::array<Word, 36>, methods>;

Decisions predict(const Alignment& origin, const Evidence& evidence) {
    const auto& [key, f, b, suffix] = evidence;
    bool fresh = origin.b == origin.n && origin.width > 0;
    bool allowed = fresh && (Word(origin.width + 1) >= suffix[0] || suffix[6]);
    Word base = key[0] < 2 || allowed || suffix[5] == missing ? suffix[7] : suffix[5];
    Word projected = f.decision();
    Word vote = projected != missing ? projected : base;
    bool agree = projected != missing && projected == b.decision();
    Word common = agree ? projected : base;
    bool movement = f.triple[1] >= position;
    return {base,
            vote,
            common,
            agree ? f.triple[7] : base,
            agree ? f.triple[6] : base,
            movement ? base : common,
            movement ? common : base,
            agree && movement ? key[2] : common,
            agree ? f.mode : base,
            suffix[7],
            suffix[5]};
}

void branch(Model& model, Replies& replies, int step, int limit, Word active,
            const Alignment& origin, std::vector<Word>& prefix, const Evidence& evidence) {
    Decisions answers = predict(origin, evidence);
    while (active) {
        Word first = std::countr_zero(active);
        Word answer = answers[first], group = 0;
        for (Word i = first; i < methods; ++i) {
            Word bit = Word{1} << i;
            if ((active & bit) && answers[i] == answer) {
                replies[i][step] = answer;
                group |= bit;
            }
        }
        active ^= group;
        if (step == 5) group &= free_mask;
        if (!group || step + 1 == limit || answer == end || answer == missing) continue;
        auto next = origin;
        next.append(answer);
        prefix.push_back(answer);
        bool joint = group & ~(bit(copy_rule) | bit(target_rule) | bit(base_rule));
        branch(model, replies, step + 1, limit, group, next, prefix,
               model.observe(next, prefix, false, joint));
        prefix.pop_back();
    }
}

void replay(Model& model, const std::string& path) {
    Output out(path);
    Pairs pairs(path);
    pairs.each([&](Word page, Text source, Text target) {
        Alignment origin(source);
        std::vector<Word> prefix;
        for (Word n = 0; n <= target.size(); ++n) {
            if (n) {
                origin.append(target[n - 1]);
                prefix.push_back(target[n - 1]);
            }
            auto evidence = model.observe(origin, prefix, true);
            out.trace(origin, evidence);
            Replies replies;
            for (auto& reply : replies)
                reply.fill(missing);
            bool long_run = n == 0 || n == 4 || n == 8;
            branch(model, replies, 0, long_run ? 36 : 6, (1 << methods) - 1, origin, prefix,
                   evidence);
            for (const auto& reply : replies) {
                out.replies.write(reinterpret_cast<const char*>(reply.data()), 6 * sizeof(Word));
            }
            if (long_run) {
                emit(out.free, std::array{page, n});
                for (auto rule : free_methods)
                    emit(out.free, replies[rule]);
            }
        }
    });
    std::cerr << path << "  " << pairs.sites << " sites\n";
}
} // namespace

int main(int argc, char** argv) {
    if (argc < 3) return 1;
    Corpus data{Pairs(argv[1])};
    Model model(data);
    for (int i = 2; i < argc; ++i)
        replay(model, argv[i]);
}
