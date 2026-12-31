// Replay the three local widths with every occurrence and with the original cap.
// Postings in one corpus are grouped by the last three Masses. A shared tree of
// earlier positions lets many prompts use the same large posting list once.
#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <span>
#include <stdexcept>
#include <tuple>
#include <unordered_map>
#include <vector>

#include <fcntl.h>
#include <sys/mman.h>
#include <unistd.h>

using Id = std::uint32_t;
using Ids = std::vector<Id>;
using Path = std::filesystem::path;
using Positions = std::span<const Id>;
using Key = std::array<Id, 3>;
constexpr Id unknown = std::numeric_limits<Id>::max();
constexpr Id cap = 1024;

// The same native 32-bit tables as completion/index.py. Read-only mappings
// avoid allocating a second copy of the training corpus.
struct Mapping {
    Positions values;
    explicit Mapping(const Path& path) {
        auto bytes = std::filesystem::file_size(path);
        if (bytes % sizeof(Id) || bytes / sizeof(Id) >= unknown)
            throw std::runtime_error("Incorrect index size");
        int fd = open(path.c_str(), O_RDONLY);
        if (fd < 0)
            throw std::runtime_error("Cannot open " + path.string());
        auto pointer = mmap(nullptr, bytes, PROT_READ, MAP_PRIVATE, fd, 0);
        close(fd);
        if (pointer == MAP_FAILED)
            throw std::runtime_error("Cannot map " + path.string());
        values = Positions(static_cast<const Id*>(pointer), bytes / sizeof(Id));
    }
    Mapping(const Mapping&) = delete;
    Mapping& operator=(const Mapping&) = delete;
    ~Mapping() { munmap(const_cast<Id*>(values.data()), values.size_bytes()); }
    Id operator[](std::size_t i) const { return values[i]; }
};

struct Index {
    Mapping text, starts, counts, locations;
    Ids documents, hints;
    std::vector<bool> omit;
    explicit Index(const Path& path, const Path& books, const Path& excluded)
        : text(path / "text"), starts(path / "starts"), counts(path / "counts"),
          locations(path / "positions"), omit(starts.values.size() - 1) {
        if (locations.values.size() != counts.values.back() ||
            starts.values.back() != text.values.size() || text.values.back() != 0)
            throw std::runtime_error("Inconsistent index");
        std::ifstream data(books);
        Id v;
        while (data >> v)
            documents.push_back(v);
        if (!data.eof() || documents.empty() || documents.back() != omit.size() ||
            !std::is_sorted(documents.begin(), documents.end()))
            throw std::runtime_error("Invalid document boundaries");
        if (!excluded.empty()) {
            std::ifstream input(excluded);
            while (input >> v)
                omit.at(v) = true;
            if (!input.eof())
                throw std::runtime_error("Invalid withheld rows");
        }
        // Paragraph containing each 256th position, for fast random lookups.
        Id r = 0;
        for (std::size_t i = 0; i < text.values.size(); i += 256) {
            while (starts[r + 1] <= i)
                ++r;
            hints.push_back(r);
        }
    }

    Id row(Id pos) const {
        Id r = hints[pos / 256];
        while (starts[r + 1] <= pos)
            ++r;
        return r;
    }

    bool different(Id first, Id lastrow) const {
        return lastrow >= *std::upper_bound(documents.begin(), documents.end(), row(first));
    }

    Key triple(Id p) const { return {text[p], text[p - 1], text[p - 1] ? text[p - 2] : 0}; }

    // x, y, z are the previous Masses from nearest to farthest. A shorter
    // query keeps the corresponding wider interval in this same ordered list.
    Positions find(Key k, int width) const {
        auto [x, y, z] = k;
        if (x == unknown || (width > 1 && y == unknown) || (width > 2 && z == unknown))
            return {};
        auto first = locations.values.begin() + counts[x];
        auto last = locations.values.begin() + counts[x + 1];
        if (width >= 2) {
            first = std::lower_bound(first, last, y, [&](Id i, Id v) { return text[i - 1] < v; });
            last = std::upper_bound(first, last, y, [&](Id v, Id i) { return v < text[i - 1]; });
        }
        if (width == 3) {
            first = std::lower_bound(first, last, z, [&](Id i, Id v) { return text[i - 2] < v; });
            last = std::upper_bound(first, last, z, [&](Id v, Id i) { return v < text[i - 2]; });
        }
        return {first, last};
    }
};

// All visits to a column are in text order. Only the first appearance in
// each paragraph votes. The first and last paragraphs determine whether the
// witnesses come from at least two documents.
struct Votes {
    Id first = 0, last = 0, count = 0;
};

struct Column {
    std::unordered_map<Id, Votes> words;
    bool repeated = false;
    void add(Id p, Id w, Id row) {
        auto& slot = words[w];
        if (!slot.count)
            slot.first = p;
        else if (slot.last == row)
            return;
        slot.last = row;
        repeated |= ++slot.count >= 2;
    }
    Id confirmed(const Index& index) const {
        Id best = unknown, votes = 0, first = unknown;
        for (const auto& [w, s] : words) {
            if (s.count < 2 || s.count < votes || (s.count == votes && s.first >= first))
                continue;
            if (!index.different(s.first, s.last))
                continue;
            best = w;
            votes = s.count;
            first = s.first;
        }
        return best;
    }
};

struct Node {
    Column observed;
    std::map<Id, Node> older;
};

struct Query {
    Id id;
    Ids prefix;
    Key key;
    Column two; // y or z in the one-word fallback
    const Column* three = nullptr;
    std::array<std::vector<const Column*>, 3> paths;

    // The three walks keep the last three words unchanged.
    void prepare(Node& root, int width) {
        two = Column();
        auto* here = &root;
        for (int j = width; j < 3; j++)
            here = &here->older[key[j]];
        three = &here->observed;
        Ids old(prefix.begin(), prefix.end() - 3);
        for (int arm = 0; arm < 3; arm++) {
            auto& path = paths[arm];
            path.clear();
            auto* node = here;
            auto words = old;
            if (arm == 1)
                std::reverse(words.begin(), words.end());
            if (arm == 2)
                std::rotate(words.begin(), words.begin() + words.size() / 2, words.end());
            for (auto it = words.rbegin(); it != words.rend() && *it != unknown; ++it) {
                node = &node->older[*it];
                path.push_back(&node->observed);
            }
        }
    }
};

// A tie in the local count is settled by the earliest retained position
// anywhere, including in a weaker row. Within one row only its best witness
// survives. Equal witnesses use the original retrieval order (widest suffix,
// then preceding Mass IDs, then position). Revisit only the first voting row.
Id retained(const Index& index, Positions sites, Key key, Id p) {
    Id last = index.starts[index.row(p) + 1];
    auto order = [&](Id at) {
        auto k = index.triple(at);
        return std::tuple{k[1] != key[1], k[2] != key[2], k[1], k[2], at};
    };
    auto priority = order(p);
    Id word = index.text[p + 1];
    for (auto it = std::upper_bound(sites.begin(), sites.end(), p); it != sites.end() && *it < last;
         ++it) {
        if (index.text[*it + 1] == word)
            priority = std::min(priority, order(*it));
    }
    return std::get<4>(priority);
}

Id nearest(const Index& index, Positions sites, const Query& q, const Column& all, int width) {
    const Column& two = width == 1 ? q.two : all;
    const Column& three = *q.three;
    // A word's second-best number of matches is the highest threshold
    // where it has two paragraphs. With no repeats count all its paragraphs.
    const Column& pool = three.repeated ? three : two.repeated ? two : all;
    Id winner = unknown, first = unknown;
    std::pair<Id, int> best{};
    for (const auto& [w, s] : pool.words) {
        int most = three.words.contains(w) ? 3 : two.words.contains(w) ? 2 : 1;
        std::pair score{s.count, most};
        if (score < best)
            continue;
        Id pos = all.words.at(w).first;
        if (score == best) {
            Id a = index.row(pos), b = index.row(first);
            if (a > b)
                continue;
            if (a == b && retained(index, sites, q.key, pos) > retained(index, sites, q.key, first))
                continue;
        }
        winner = w;
        first = pos;
        best = score;
    }
    return winner;
}

struct Result {
    Id local = unknown, run = unknown;
    Key veto = {unknown, unknown, unknown}; // original, reverse, rotate
    int extra = 0;
};

using Group = std::vector<Query*>;
using Buckets = std::unordered_map<Id, Group>;

void evaluate(const Index& idx, Positions sites, int width, const Group& group,
              std::vector<Result>& results) {
    Node root;
    Buckets left, far;
    for (auto q : group) {
        q->prepare(root, width);
        if (width == 1) {
            left[q->key[1]].push_back(q);
            far[q->key[2]].push_back(q);
        }
    }
    for (Id p : sites) {
        Id row = idx.row(p);
        if (idx.omit[row])
            continue;
        Id w = idx.text[p + 1];
        root.observed.add(p, w, row);
        if (width == 1) {
            // Either prior position can be the second agreement. A paragraph
            // matching both is counted once, even with repeated occurrences.
            auto k = idx.triple(p);
            if (auto hit = left.find(k[1]); hit != left.end())
                for (auto q : hit->second)
                    q->two.add(p, w, row);
            if (auto hit = far.find(k[2]); hit != far.end())
                for (auto q : hit->second)
                    q->two.add(p, w, row);
        }
        Node* node = &root;
        for (int depth = width; !node->older.empty(); ++depth) {
            auto hit = node->older.find(idx.text[p - depth]);
            if (hit == node->older.end())
                break;
            node = &hit->second;
            if (depth >= 2)
                node->observed.add(p, w, row);
        }
    }
    for (auto q : group) {
        auto& result = results[q->id];
        Id local = nearest(idx, sites, *q, root.observed, width);
        result.local = result.run = local;
        for (int j = 0; j < 3; ++j) {
            result.veto[j] = local;
            for (auto column : q->paths[j]) {
                Id choice = column->confirmed(idx);
                if (choice == unknown)
                    break;
                result.veto[j] = column->words.contains(local) ? local : choice;
                if (!j) {
                    result.run = choice;
                    ++result.extra;
                }
            }
        }
    }
}

// At the shortest width actually visited, the complete interval includes all
// longer matches. When sampling, explicitly add those matches (there
// were fewer than eight or the search would have stopped there).
void compare(const Index& idx, std::vector<Query>& queries, std::ostream& out) {
    auto n = queries.size();
    std::vector<Result> small(n), full(n);
    std::map<Key, Group> groups;
    Ids widths(n), sizes(n);
    for (auto& q : queries) {
        int w = 3;
        while (w > 1 && idx.find(q.key, w).size() < 8)
            --w;
        auto key = q.key;
        std::fill(key.begin() + w, key.end(), 0);
        widths[q.id] = w;
        groups[key].push_back(&q);
    }
    std::size_t scanned = 0;
    for (const auto& [key, group] : groups) {
        int width = widths[group.front()->id];
        Positions sites = idx.find(key, width);
        scanned += sites.size();
        for (auto q : group)
            sizes[q->id] = sites.size();
        if (sites.size() > cap) {
            Ids sample;
            for (Id j = 0; j < cap; ++j)
                sample.push_back(sites[j * (sites.size() - 1) / (cap - 1)]);
            if (width == 3)
                evaluate(idx, sample, width, group, small);
            else
                for (auto q : group) {
                    Ids picked = sample;
                    auto earlier = idx.find(q->key, width + 1);
                    picked.insert(picked.end(), earlier.begin(), earlier.end());
                    std::sort(picked.begin(), picked.end());
                    picked.erase(std::unique(picked.begin(), picked.end()), picked.end());
                    evaluate(idx, picked, width, Group{q}, small);
                }
        }
        Ids sorted;
        if (width != 3) {
            sorted.assign(sites.begin(), sites.end());
            std::sort(sorted.begin(), sorted.end());
            sites = sorted;
        }
        evaluate(idx, sites, width, group, full);
        if (sites.size() <= cap)
            for (auto q : group)
                small[q->id] = full[q->id];
    }
    std::cout << groups.size() << " alignments, " << scanned << " positions before withdrawal\n";
    for (Id i = 0; i < n; ++i) {
        out << widths[i] << ' ' << sizes[i];
        for (const auto& r : {small[i], full[i]}) {
            auto show = [](Id v) { return v == unknown ? -1LL : static_cast<long long>(v); };
            out << ' ' << show(r.local) << ' ' << show(r.run);
            for (auto v : r.veto)
                out << ' ' << show(v);
            out << ' ' << r.extra;
        }
        out << '\n';
    }
}

int main(int argc, char** argv) try {
    if (argc != 5 && argc != 6)
        throw std::runtime_error(
            "Need index, document ends, prompts, output, optional rows to omit");
    Index idx(argv[1], argv[2], argc == 6 ? argv[5] : Path());
    std::vector<Query> queries;
    std::ifstream file(argv[3]);
    std::size_t n;
    while (file >> n) {
        if (n < 3)
            throw std::runtime_error("Too short");
        Query q;
        q.id = queries.size();
        for (std::size_t i = 0; i < n; ++i) {
            std::int64_t v;
            if (!(file >> v) || (v != -1 && (v <= 0 || static_cast<std::size_t>(v) >=
                                                           idx.counts.values.size() - 1)))
                throw std::runtime_error("Unknown token");
            q.prefix.push_back(v < 0 ? unknown : static_cast<Id>(v));
        }
        std::copy_n(q.prefix.rbegin(), 3, q.key.begin());
        queries.push_back(std::move(q));
    }
    if (!file.eof() || queries.empty())
        throw std::runtime_error("Bad request");
    std::ofstream out(argv[4]);
    out.exceptions(std::ios::failbit | std::ios::badbit);
    compare(idx, queries, out);
    return 0;
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
