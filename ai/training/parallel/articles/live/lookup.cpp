// Compute the same extended direct answers as the batch reader for a small
// set of openings. Every extension is checked against indexed training text.
#include "../index.hpp"
#include <memory>

using Linear = std::uint64_t;
constexpr Id limit = 6, context = 12;
using Ending = std::array<Id, limit>;

struct Tally {
    Id count = 0;
    Linear first = std::numeric_limits<Linear>::max();
    void add(Linear pos) {
        ++count;
        first = std::min(first, pos);
    }
    bool beats(const Tally &other) const {
        return count > other.count || (count == other.count && first < other.first);
    }
};

// Use one ID for the same spelling in different shards. The underlying
// spelling strings live in their owning indices throughout the query.
struct Vocabulary {
    std::unordered_map<std::string_view, Id> codes;
    std::vector<std::string_view> words{""};
    Id intern(std::string_view word) {
        if (word.empty())
            return 0;
        auto [entry, fresh] = codes.try_emplace(word, words.size());
        if (fresh)
            words.push_back(word);
        return entry->second;
    }
    void show(const Ending &terms) const {
        for (Id j = 0; j < terms.size(); ++j) {
            if (j)
                std::cout << ' ';
            if (!terms[j]) {
                std::cout << "<paragraph-end>";
                break;
            }
            std::cout << words[terms[j]];
        }
    }
};

// Keep small direct searches in memory. Very frequent suffixes can have
// millions of different continuations. Equal spellings always reach the
// same file and are compared in full before counting.
struct Ballots {
    struct Entry {
        Ending terms;
        Linear pos;
    };
    struct Bin {
        std::vector<Entry> pending;
        std::ofstream sink;
    };
    std::array<Bin, 128> bins;
    Path dir;
    Id batch;
    Ballots(const Path &folder, Id chunk) : dir(folder), batch(chunk) {}
    Path path(Id i) const { return dir / ("bucket" + std::to_string(i)); }
    void add(const Entry &sample) {
        Id h = 0;
        for (Id t : sample.terms)
            h = h * 1000003 + t;
        Id i = h % bins.size();
        auto &b = bins[i];
        b.pending.push_back(sample);
        if (b.pending.size() >= batch) {
            if (!b.sink.is_open()) {
                b.sink.exceptions(std::ios::badbit | std::ios::failbit);
                b.sink.open(path(i), std::ios::binary);
            }
            b.sink.write(reinterpret_cast<const char *>(b.pending.data()),
                         b.pending.size() * sizeof(Entry));
            b.pending.clear();
        }
    }
    Ending choice(Tally &leader) {
        Ending best{};
        for (Id i = 0; i < bins.size(); ++i) {
            auto &b = bins[i];
            auto &v = b.pending;
            if (b.sink.is_open()) {
                b.sink.close();
                auto file = path(i);
                auto n = std::filesystem::file_size(file);
                auto old = v.size();
                if (n % sizeof(Entry))
                    throw std::runtime_error("Truncated continuation bucket");
                v.resize(old + n / sizeof(Entry));
                std::ifstream input(file, std::ios::binary);
                if (!input.read(reinterpret_cast<char *>(v.data() + old), n))
                    throw std::runtime_error("Incomplete bucket");
                input.close();
                std::filesystem::remove(file);
            }
            std::sort(v.begin(), v.end(),
                      [](const Entry &a, const Entry &b) { return a.terms < b.terms; });
            for (std::size_t j = 0; j < v.size();) {
                const auto &terms = v[j].terms;
                Tally count;
                do {
                    count.add(v[j++].pos);
                } while (j < v.size() && terms == v[j].terms);
                if (count.beats(leader)) {
                    best = terms;
                    leader = count;
                }
            }
            std::vector<Entry>().swap(v);
        }
        return best;
    }
};

struct Volume {
    Index index;
    Linear offset;
    Words ids, visible;
    std::unordered_map<Id, Id> learned;
    Volume(const Path &dir, const Requests &q, Id first, Linear pos)
        : index(dir, q, first, true), offset(pos), ids(index.spelling.size(), unknown) {
        ids[0] = 0;
    }
    Id symbol(Vocabulary &v, Id local) {
        auto &code = ids[local];
        if (code == unknown)
            code = v.intern(index.spelling[local]);
        return code;
    }
    void append(const Vocabulary &v, Id global) {
        auto [entry, fresh] = learned.try_emplace(global, unknown);
        if (fresh) {
            const auto &words = index.spelling;
            auto hit = std::find(words.begin(), words.end(), v.words[global]);
            if (hit != words.end())
                entry->second = hit - words.begin();
        }
        visible.push_back(entry->second);
    }
    Id row(Id p) const {
        auto bounds = index.starts.contents;
        return std::upper_bound(bounds.begin(), bounds.end(), p) - bounds.begin() - 1;
    }
    template <class Visit> bool visit(Id width, bool all, Visit receive) const {
        Span end = Span(visible).last(width);
        if (std::find(end.begin(), end.end(), unknown) != end.end())
            return false;
        auto [positions, delta] = index.rare(end);
        Span text = index.text.contents;
        // A huge set of one- or two-position matches is faster to read in
        // corpus order. Either access path admits exactly the same positions.
        if (all && positions.size() > 2'000'000) {
            for (Id i = width - 1; i < text.size(); ++i)
                if (text[i] == end.back() &&
                    std::equal(end.begin(), end.end(), text.begin() + i + 1 - width) &&
                    receive(i))
                    return true;
        } else {
            for (Id p : positions) {
                if (p < delta)
                    continue;
                Id start = p - delta;
                if (start + width <= text.size() &&
                    std::equal(end.begin(), end.end(), text.begin() + start) &&
                    receive(start + width - 1))
                    return true;
            }
        }
        return false;
    }
};

struct Corpus {
    std::vector<std::unique_ptr<Volume>> parts;
    Vocabulary vocabulary;
    void load(int n, char **names, const Requests &q) {
        Linear offset = 0;
        Id first = 0;
        for (int i = 0; i < n; ++i) {
            auto &p = parts.emplace_back(std::make_unique<Volume>(names[i], q, first, offset));
            first += p->index.starts.contents.size() - 1;
            offset += p->index.text.contents.size();
        }
    }
    Id width() const {
        for (Id n = std::min<std::size_t>(context, parts.front()->visible.size()); n > 0; --n) {
            Id previous = unknown;
            for (const auto &s : parts) {
                bool found = s->visit(n, false, [&](Id p) {
                    if (n <= 3)
                        return true;
                    Id row = s->index.first + s->row(p);
                    if (previous == unknown)
                        previous = row;
                    return row != previous;
                });
                if (found)
                    return n;
            }
        }
        return 0;
    }
    void locate(Linear pos) const {
        for (const auto &s : parts) {
            if (pos < s->offset + s->index.text.contents.size()) {
                Id p = pos - s->offset;
                Id r = s->row(p);
                std::cout << s->index.first + r << ' ' << p + 1 - s->index.starts[r];
                return;
            }
        }
        throw std::runtime_error("Missing training witness");
    }
    void run(const Query &q, const Path &directory, Id block) {
        for (auto &s : parts)
            s->visible = s->index.encode(q.proposal);
        Ballots ballots(directory, block);
        Ending whole{}, greedy{};
        Tally choice;
        std::ostringstream trace;
        for (Id step = 0; step < limit; ++step) {
            auto n = width();
            if (!n) {
                if (step)
                    throw std::runtime_error("An emitted token became unknown");
                std::cout << "0\n";
                return;
            }
            std::unordered_map<Id, Tally> next;
            Id total = 0;
            for (auto &s : parts) {
                s->visit(n, true, [&](Id p) {
                    ++total;
                    auto &t = s->index.text;
                    Id term = s->symbol(vocabulary, t[p + 1]);
                    next[term].add(s->offset + p);
                    if (!step && term) {
                        Ending answer{term};
                        for (Id j = 1; j < limit && t[p + 1 + j]; ++j)
                            answer[j] = s->symbol(vocabulary, t[p + 1 + j]);
                        ballots.add({answer, s->offset + p});
                    }
                    return false;
                });
            }
            Tally lead;
            for (const auto &[term, score] : next)
                if (score.beats(lead)) {
                    greedy[step] = term;
                    lead = score;
                }
            if (!lead.count)
                throw std::runtime_error("No continuation after an attested origin");
            if (!step) {
                choice = next[0];
                whole = ballots.choice(choice);
            }
            if (step)
                trace << ' ';
            trace << n << ' ' << lead.count << ' ' << total;
            if (!greedy[step] || step + 1 == limit)
                break;
            for (auto &s : parts)
                s->append(vocabulary, greedy[step]);
        }
        std::cout << trace.str() << '\t' << choice.count << ' ';
        locate(choice.first);
        std::cout << '\t';
        vocabulary.show(whole);
        std::cout << '\t';
        vocabulary.show(greedy);
        std::cout << '\n';
    }
};

int main(int argc, char **argv) {
    if (argc < 5)
        throw std::runtime_error("Expected query file, temporary directory, batch and indices");
    Requests q(argv[1]);
    Id block = std::stoul(argv[3]);
    if (!block)
        throw std::runtime_error("Invalid block size");
    Corpus c;
    c.load(argc - 4, argv + 4, q);
    for (const auto &query : q.cases)
        c.run(query, argv[2], block);
}
