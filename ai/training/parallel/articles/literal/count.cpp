// Count exact continuations from the article training index. Read each shard
// sequentially to bound resident memory even when the origin is punctuation.
#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

using Id = std::uint32_t;
using Ids = std::vector<Id>;
using Path = std::filesystem::path;
constexpr Id missing = std::numeric_limits<Id>::max();
constexpr Id horizon = 6, longest = 12;
using Tail = std::array<Id, horizon>;
using Anchor = std::array<Id, 3>; // nearest to farthest, padded with zero

struct Hash {
    template <std::size_t N> std::size_t operator()(const std::array<Id, N> &words) const {
        std::size_t h = 0;
        for (Id w : words)
            h = h * 1000003 + w;
        return h ^ (h >> 21);
    }
};

struct Shard {
    Path text;
    Id size;
    std::string labels;
    Ids global;
};

struct Answer {
    Id width = 0, leaf = 0;
    Tail greedy, whole{};
    Answer() { greedy.fill(missing); }
};

struct Query {
    Ids start;
    std::array<Answer, 2> answers;
};

struct Corpus {
    std::vector<Shard> shards;
    std::vector<std::string_view> words;
    Ids visits;
    std::vector<Query> queries;

    // A shared spelling has exactly one ID even if local codes differ.
    Corpus(char **parts, int n, const Path &requests, bool audit) : shards(n) {
        std::unordered_map<std::string_view, Id> codes;
        std::size_t total = 0;
        for (int j = 0; j < n; ++j) {
            Path dir(parts[j]);
            auto &s = shards[j];
            s.text = dir / "text";
            auto bytes = std::filesystem::file_size(s.text);
            total += bytes / sizeof(Id);
            if (bytes % sizeof(Id) || total >= missing || !bytes)
                throw std::runtime_error("Bad index size");
            s.size = bytes / sizeof(Id);
            s.labels.resize(std::filesystem::file_size(dir / "words"));
            if (!std::ifstream(dir / "words").read(s.labels.data(), s.labels.size()) ||
                s.labels.empty() || s.labels[0] != '\n')
                throw std::runtime_error("Bad vocabulary");
            std::ifstream counts(dir / "counts", std::ios::binary);
            counts.exceptions(std::ios::badbit | std::ios::failbit);
            Id lo, hi;
            counts.read(reinterpret_cast<char *>(&lo), sizeof(lo));
            std::string_view remaining(s.labels);
            while (!remaining.empty()) {
                auto length = remaining.find('\n');
                if (length == std::string_view::npos)
                    throw std::runtime_error("Truncated vocabulary");
                auto token = remaining.substr(0, length);
                if (token == "<paragraph-end>")
                    throw std::runtime_error("Boundary collision");
                Id code = codes.try_emplace(token, words.size()).first->second;
                if (code == words.size()) {
                    words.push_back(token);
                    visits.push_back(0);
                }
                s.global.push_back(code);
                counts.read(reinterpret_cast<char *>(&hi), sizeof(hi));
                visits[code] += hi - lo;
                lo = hi;
                remaining.remove_prefix(length + 1);
            }
            if (hi * sizeof(Id) != std::filesystem::file_size(dir / "positions") ||
                s.size != hi + std::filesystem::file_size(dir / "starts") / sizeof(Id) + 1)
                throw std::runtime_error("Inconsistent training index");
            std::cout << dir << " tokens " << hi << std::endl;
        }
        if (audit)
            codes.emplace("<paragraph-end>", 0);
        std::ifstream input(requests);
        std::string line;
        while (std::getline(input, line)) {
            auto &q = queries.emplace_back();
            std::istringstream fields(line);
            std::string token;
            while (fields >> token) {
                auto it = codes.find(token);
                q.start.push_back(it == codes.end() ? missing : it->second);
            }
            if (q.start.size() < (audit ? 2 : 3))
                throw std::runtime_error("Too few symbols in request");
            if (audit && (q.start.size() > longest + horizon ||
                          std::find(q.start.begin(), q.start.end(), missing) != q.start.end() ||
                          std::find(q.start.begin(), q.start.end() - 1, 0) != q.start.end() - 1))
                throw std::runtime_error("Invalid audit request");
        }
        if (!input.eof())
            throw std::runtime_error("Bad requests");
    }

    // Each block keeps a left margin of previously read positions and
    // enough look-ahead for any six-token continuation.
    template <class Visit> void scan(Visit visit) const {
        constexpr Id chunk = 1 << 20;
        constexpr Id margin = longest + horizon;
        Ids data(margin + chunk + horizon);
        Id row = 0, base = 0;
        for (const auto &s : shards) {
            std::ifstream in(s.text, std::ios::binary);
            in.exceptions(std::ios::badbit | std::ios::failbit);
            Id ready = 0;
            auto *start = data.data() + margin;
            for (Id pos = 0; pos < s.size;) {
                Id length = std::min(chunk, s.size - pos);
                Id need = std::min(length + horizon, s.size - pos);
                in.read(reinterpret_cast<char *>(start + ready), (need - ready) * sizeof(Id));
                for (Id k = ready; k < need; ++k)
                    start[k] = s.global.at(start[k]);
                if (!pos && (start[0] || start[1]))
                    throw std::runtime_error("Missing start");
                for (Id k = 0; k < length; ++k) {
                    if (!start[k])
                        ++row;
                    else
                        visit(start + k, row, base + pos + k);
                }
                pos += length;
                ready = need - length;
                if (pos < s.size)
                    std::copy_n(data.begin() + length, margin + ready, data.begin());
                else if (start[length - 1])
                    throw std::runtime_error("Missing end");
            }
            base += s.size;
        }
    }
};

struct Count {
    Id n = 0, first = missing;
    void add(Id pos) {
        ++n;
        first = std::min(first, pos);
    }
    bool beats(Count other) const { return n > other.n || (n == other.n && first < other.first); }
};

struct Node {
    Id parent, width;
    std::map<Id, Id> older;
    Id paragraph = 0;
    bool repeated = false, selected = false;
    std::unordered_map<Id, Count> column;
    Id next = missing;
    Tail whole{};
    Count best;

    Node(Id parent, Id width) : parent(parent), width(width) {}
    void observe(Id row, Id pos, Id word) {
        repeated |= paragraph && paragraph != row;
        paragraph = row;
        column[word].add(pos);
    }
    void choose() {
        Count winner;
        for (const auto &[word, count] : column) {
            if (count.beats(winner)) {
                winner = count;
                next = word;
            }
            // End alone is already a complete observation.
            if (!word)
                best = count;
        }
        column = {};
    }
};

// Keep one record for the deepest matched suffix. After finding the selected
// widths, visit just the selected ancestors. Equal sequences land in the same
// file for an entire root, so their exact counts never need to be combined
// across files. A hash collision has no effect on equality or tie breaking.
struct Event {
    Id node, position;
    Tail sequence;
};

struct Sequences {
    static constexpr Id bins = 256;
    Path directory;
    std::array<std::ofstream, bins> output;
    explicit Sequences(const Path &dir) : directory(dir) {}
    Path path(Id b) const { return directory / std::to_string(b); }

    void add(Id root, Id node, Id position, const Id *after) {
        if (!*after)
            return;
        Event event{node, position, {}};
        for (Id i = 0; i < horizon && after[i]; ++i)
            event.sequence[i] = after[i];
        auto b = (Hash{}(event.sequence) + root) % bins;
        auto &file = output[b];
        if (!file.is_open()) {
            file.exceptions(std::ios::failbit | std::ios::badbit);
            file.open(path(b), std::ios::binary);
        }
        file.write(reinterpret_cast<const char *>(&event), sizeof(event));
    }

    void choose(std::vector<Node> &tree) {
        for (Id b = 0; b < bins; ++b) {
            if (!output[b].is_open())
                continue;
            output[b].close();
            std::vector<Event> votes;
            votes.reserve(std::filesystem::file_size(path(b)) / sizeof(Event));
            Event e;
            std::ifstream input(path(b), std::ios::binary);
            while (input.read(reinterpret_cast<char *>(&e), sizeof(e))) {
                for (Id i = e.node; i; i = tree[i].parent)
                    if (tree[i].selected)
                        votes.push_back({i, e.position, e.sequence});
            }
            if (!input.eof() || input.gcount())
                throw std::runtime_error("Bad event file");
            std::sort(votes.begin(), votes.end(), [](const Event &a, const Event &b) {
                return a.node == b.node ? a.sequence < b.sequence : a.node < b.node;
            });
            for (std::size_t j = 0; j < votes.size();) {
                const auto &lead = votes[j];
                auto &node = tree[lead.node];
                Count count;
                do {
                    count.add(votes[j++].position);
                } while (j < votes.size() && votes[j].node == lead.node &&
                         votes[j].sequence == lead.sequence);
                if (count.beats(node.best)) {
                    node.best = count;
                    node.whole = lead.sequence;
                }
            }
            std::filesystem::remove(path(b));
        }
    }
};

// A shared tree of suffixes. The root has the chosen local width and every
// edge toward a leaf requires one additional preceding Mass at its position.
struct Batch {
    Id step, width;
    std::vector<Node> tree{{0, 0}};
    std::unordered_map<Anchor, Id, Hash> roots;
    std::vector<Answer *> pending;
    std::size_t positions = 0;

    Batch(Id step, Id width) : step(step), width(width) { roots.reserve(1 << 18); }

    void request(const Ids &visible, Answer &out, bool extend) {
        if (out.greedy[step] != missing ||
            (step && (!out.greedy[step - 1] || out.greedy[step - 1] == missing)))
            return;
        Ids prefix(visible);
        prefix.insert(prefix.end(), out.greedy.begin(), out.greedy.begin() + step);
        Anchor key{};
        std::copy_n(prefix.rbegin(), width, key.begin());
        if (std::find(key.begin(), key.end(), missing) != key.end())
            return;
        auto [it, added] = roots.try_emplace(key, tree.size());
        if (added)
            tree.emplace_back(0, width);
        Id node = it->second;
        if (extend && width == 3) {
            Id limit = std::min<std::size_t>(longest, prefix.size());
            for (Id i = width; i < limit; ++i) {
                auto word = prefix[prefix.size() - 1 - i];
                if (word == missing)
                    break;
                auto [child, fresh] = tree[node].older.try_emplace(word, tree.size());
                Id target = child->second;
                if (fresh)
                    tree.emplace_back(node, i + 1);
                node = target;
            }
        }
        out.leaf = node;
        pending.push_back(&out);
    }

    template <Id W> void align(const Corpus &corpus, Sequences &sequences) {
        // Quickly reject absent hash buckets. A hit still requires literal
        // equality at every requested position.
        constexpr Id mask = (1 << 19) - 1;
        std::vector<unsigned char> used(mask + 1);
        for (const auto &root : roots)
            used[Hash{}(root.first) & mask] = 1;
        corpus.scan([&](const Id *here, Id row, Id pos) {
            Anchor key{*here, W >= 2 ? here[-1] : 0, W >= 3 ? here[-2] : 0};
            if (!used[Hash{}(key)&mask])
                return;
            auto hit = roots.find(key);
            if (hit == roots.end())
                return;
            ++positions;
            Id i = hit->second;
            while (true) {
                Node &current = tree[i];
                current.observe(row, pos, here[1]);
                if (current.older.empty())
                    break;
                auto child = current.older.find(*(here - current.width));
                if (child == current.older.end())
                    break;
                i = child->second;
            }
            if (!step)
                sequences.add(hit->second, i, pos, here + 1);
        });
    }

    void solve(const Corpus &corpus, const Path &directory) {
        if (pending.empty())
            return;
        Sequences sequences(directory);
        if (width == 3)
            align<3>(corpus, sequences);
        if (width == 2)
            align<2>(corpus, sequences);
        if (width == 1)
            align<1>(corpus, sequences);
        for (auto out : pending) {
            Id &i = out->leaf;
            while (tree[i].parent && !tree[i].repeated)
                i = tree[i].parent;
            tree[i].selected = true;
        }
        for (auto &node : tree)
            if (node.selected)
                node.choose();
        if (!step)
            sequences.choose(tree);
        for (auto out : pending) {
            const auto &node = tree[out->leaf];
            if (!node.paragraph)
                continue;
            out->greedy[step] = node.next;
            if (!step) {
                if (!node.best.n)
                    throw std::runtime_error("Missing continuation");
                out->width = node.width;
                out->whole = node.whole;
            }
        }
        std::cout << "step " << step + 1 << " width " << width << " roots " << roots.size()
                  << " positions " << positions << std::endl;
    }
};

void complete(Corpus &corpus, const Path &directory) {
    // Keep identical one-word fallbacks together even when they occur in
    // widely separated requests. The output retains original request order.
    std::vector<Query *> work;
    for (auto &q : corpus.queries)
        work.push_back(&q);
    std::sort(work.begin(), work.end(),
              [](const Query *a, const Query *b) { return a->start.back() < b->start.back(); });
    for (Id step = 0; step < horizon; ++step) {
        for (Id width = 3; width > 0; --width) {
            Batch batch(step, width);
            // A one-word origin can be as common as a comma. Split such
            // requests into separate scans to bound the event file size.
            std::size_t size = 0;
            for (auto request : work) {
                auto &q = *request;
                Id word = q.start.back();
                if (width == 1 && !step && word != missing && !batch.roots.contains({word, 0, 0}) &&
                    q.answers[0].greedy[0] == missing) {
                    if (size + corpus.visits[word] > 500'000'000) {
                        batch.solve(corpus, directory);
                        batch = Batch(step, width);
                        size = 0;
                    }
                    size += corpus.visits[word];
                }
                batch.request(q.start, q.answers[0], false);
                batch.request(q.start, q.answers[1], true);
            }
            batch.solve(corpus, directory);
        }
    }
}

void write(const Corpus &corpus, const Path &path) {
    std::ofstream out(path);
    out.exceptions(std::ios::failbit | std::ios::badbit);
    for (const auto &q : corpus.queries) {
        out << q.answers[0].width << '\t' << q.answers[1].width;
        for (bool whole : {false, true}) {
            for (const auto &result : q.answers) {
                out << '\t';
                if (!result.width)
                    continue;
                const auto &seq = whole ? result.whole : result.greedy;
                for (Id i = 0; i < horizon; ++i) {
                    if (i)
                        out << ' ';
                    if (!seq[i]) {
                        out << "<paragraph-end>";
                        break;
                    }
                    out << corpus.words.at(seq[i]);
                }
            }
        }
        out << '\n';
    }
    out.close();
}

// Audit from the far end of a completed proposal. Count each exact suffix
// separately, shortening it all the way to one Mass. The only End positions
// visited here terminate nonempty paragraphs.
void audit(const Corpus &corpus, const Path &path) {
    struct Cell {
        std::unordered_map<Id, Id> older;
        Id count = 0;
    };
    std::vector<Cell> cells(1);
    Ids roots(corpus.words.size());
    std::vector<Ids> paths;
    for (const auto &q : corpus.queries) {
        auto &steps = paths.emplace_back();
        for (auto p = q.start.rbegin(); p != q.start.rend(); ++p) {
            Id &entry = steps.empty() ? roots[*p] : cells[steps.back()].older[*p];
            if (!entry)
                entry = cells.size();
            steps.push_back(entry);
            if (entry == cells.size())
                cells.emplace_back();
        }
    }
    auto count = [&](const Id *at) {
        for (Id i = roots[*at]; i;) {
            ++cells[i].count;
            if (cells[i].older.empty() || !*--at)
                break;
            auto next = cells[i].older.find(*at);
            if (next == cells[i].older.end())
                break;
            i = next->second;
        }
    };
    corpus.scan([&](const Id *here, Id, Id) {
        count(here);
        if (!here[1])
            count(here + 1);
    });
    std::ofstream out(path);
    out.exceptions(std::ios::failbit | std::ios::badbit);
    for (const auto &steps : paths) {
        for (auto i : steps)
            out << cells[i].count << ' ';
        out << '\n';
    }
    out.close();
}

int main(int argc, char **argv) try {
    if (argc < 5)
        throw std::runtime_error("Expected input, output, scratch and training shards");
    bool verify = std::string_view(argv[3]) == "--audit";
    Corpus corpus(argv + 4, argc - 4, argv[1], verify);
    if (verify)
        audit(corpus, argv[2]);
    else {
        complete(corpus, argv[3]);
        write(corpus, argv[2]);
    }
    return 0;
} catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
}
