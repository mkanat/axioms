// Align letter Collections across rows. Inference accepts only ASCII
// letters and row breaks. The Python scorer keeps original spaces separately.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

namespace {
using Key = std::uint64_t;
using Count = std::uint32_t;
using Column = std::array<Count, 27>;
using Path = std::filesystem::path;
constexpr int depth = 10;
constexpr int sample_size = 8'000'000;
constexpr int rounds = 4;

int code(char c) { return c == '\n' ? 0 : c - 'a' + 1; }

std::string read(const Path& path, bool shuffle = false) {
    std::ifstream input(path);
    if (!input) throw std::runtime_error("Missing " + path.string());
    std::string text, row;
    text.reserve(std::filesystem::file_size(path));
    std::mt19937 random(1);
    while (std::getline(input, row)) {
        if (row.find_first_not_of("abcdefghijklmnopqrstuvwxyz") != std::string::npos)
            throw std::runtime_error("Input must contain only lowercase letters and row breaks");
        if (shuffle) {
            for (size_t i = row.size(); i > 1; --i)
                std::swap(row[i - 1], row[random() % i]);
        }
        text += row;
        text += '\n';
    }
    if (!input.eof()) throw std::runtime_error("Read failed");
    return text;
}

// A column has one cell for each letter plus the row edge. Count the
// alternatives with at least one hundredth of this origin's witnesses.
int width(const Column& counts, size_t n) {
    int result = 0;
    for (Count c : counts)
        result += 100ULL * c >= n;
    return result;
}

struct Origin {
    int before, after, pooled;
    Count seen = 0, begins = 0, ends = 0, whole = 0;
};

struct Index {
    std::unordered_map<Key, Count> ids;
    std::vector<Origin> origins;
    std::vector<std::array<Count, 26>> branches;
    Column counts{};
    std::array<Column, 27> pairs{};

    // A packed occurrence contains the first ten letters, one extra on
    // the right, and (in the lowest five bits) one on the left. Equal
    // prefixes are contiguous in sorted order. Stop extending a prefix
    // once there cannot be enough witnesses for any of its children.
    void collect(const std::vector<Key>& keys, size_t first, size_t last, int k, size_t minimum) {
        const int shift = 5 * (depth + 2 - k);
        while (first < last) {
            Key prefix = keys[first] >> shift;
            size_t end = first + 1;
            while (end < last && (keys[end] >> shift) == prefix)
                ++end;
            const auto n = end - first;
            if ((prefix & 31) && n >= minimum) {
                Column left{}, right{}, both{};
                for (size_t i = first; i < end; ++i) {
                    ++left[keys[i] & 31];
                    ++right[(keys[i] >> (shift - 5)) & 31];
                }
                for (int i = 0; i <= 26; ++i)
                    both[i] = left[i] + right[i];
                ids.emplace(prefix, origins.size());
                origins.push_back({width(left, n), width(right, n), width(both, 2 * n)});
                if (k < depth) collect(keys, first, end, k + 1, minimum);
            }
            first = end;
        }
    }

    Index() = default;

    Index(const std::string& text, size_t minimum) {
        int previous = 0;
        for (char c : text) {
            int current = code(c);
            ++counts[current];
            ++pairs[previous][current];
            previous = current;
        }
        // Process disjoint groups of initial letters to limit peak memory.
        std::array<size_t, 5> sizes{};
        std::array<size_t, 27> group{};
        for (int i = 1; i <= 26; ++i) {
            auto smallest = std::min_element(sizes.begin(), sizes.end());
            group[i] = smallest - sizes.begin();
            *smallest += counts[i];
        }
        for (size_t g = 0; g < sizes.size(); ++g) {
            std::vector<Key> keys;
            keys.reserve(sizes[g]);
            Key suffix = 0;
            for (size_t i = text.size(); i-- > 0;) {
                int letter = code(text[i]);
                if (!letter) {
                    suffix = 0;
                    continue;
                }
                suffix = (suffix >> 5) | (Key(letter) << (5 * depth));
                if (group[letter] == g) keys.push_back((suffix << 5) | (i ? code(text[i - 1]) : 0));
            }
            std::sort(keys.begin(), keys.end());
            collect(keys, 0, keys.size(), 1, minimum);
        }
    }
};

enum class Rule { contact, left, right, pooled, both, repeat };

// Keep an occurrence's list of origins in order of increasing length.
// No origin reaches through a row break. A gap is indexed by the first
// letter to its right.
struct Page {
    std::string text;
    std::vector<Count> offsets, ids;
    std::vector<double> score;
    std::vector<bool> cut;

    Page(std::string rows, Index& index, bool count = false)
        : text(std::move(rows)), score(text.size() + 1), cut(score.size()) {
        ids.reserve(text.size() * 8);
        for (size_t i = 0; i < text.size(); ++i) {
            offsets.push_back(ids.size());
            if (!index.branches.empty()) {
                Count node = 0;
                for (int k = 0; k < depth && text[i + k] != '\n'; ++k) {
                    node = index.branches[node][text[i + k] - 'a'];
                    if (!node) break;
                    ids.push_back(node);
                }
                continue;
            }
            Key prefix = 0;
            for (int k = 0; k < depth && text[i + k] != '\n'; ++k) {
                prefix = (prefix << 5) | code(text[i + k]);
                auto it = index.ids.find(prefix);
                if (it == index.ids.end()) break;
                ids.push_back(it->second);
                if (count) ++index.origins[it->second].seen;
            }
        }
        offsets.push_back(ids.size());
    }

    bool edge(size_t i) const {
        return i == 0 || i == text.size() || text[i - 1] == '\n' || text[i] == '\n';
    }

    void decide(double threshold, bool peaks) {
        for (size_t i = 0; i <= text.size(); ++i) {
            cut[i] = edge(i) || (score[i] >= threshold &&
                                 (!peaks || ((edge(i - 1) || score[i] > score[i - 1]) &&
                                             (edge(i + 1) || score[i] >= score[i + 1]))));
        }
    }

    void align(const Index& index, Rule rule, double threshold) {
        struct Sides {
            double left = 0, right = 0;
            int lw = 0, rw = 0;
        };
        std::vector<Sides> votes(score.size());
        for (size_t i = 0; i < text.size(); ++i) {
            int k = 0;
            for (Count j = offsets[i]; j < offsets[i + 1]; ++j) {
                const Origin& o = index.origins[ids[j]];
                ++k;
                int weight = k * k;
                double before = o.before, after = o.after;
                if (rule == Rule::pooled) before = after = o.pooled;
                if (rule == Rule::repeat) {
                    if (o.seen < 5) break;
                    before = double(o.begins) / o.seen;
                    after = double(o.ends) / o.seen;
                }
                votes[i].right += weight * before;
                votes[i].rw += weight;
                votes[i + k].left += weight * after;
                votes[i + k].lw += weight;
            }
        }
        for (size_t i = 1; i < text.size(); ++i) {
            if (edge(i)) continue;
            const Sides& v = votes[i];
            double a = v.left / std::max(1, v.lw), b = v.right / std::max(1, v.rw);
            if (rule == Rule::contact) {
                int x = code(text[i - 1]), y = code(text[i]);
                double n = index.pairs[x][y];
                a = 1 - n / std::max(1U, index.counts[x]);
                b = 1 - n / std::max(1U, index.counts[y]);
            }
            score[i] = rule == Rule::left ? a : rule == Rule::right ? b : (a + b) / 2;
        }
        decide(threshold, rule != Rule::repeat);
    }

    // Change the origin to each run. Count inferred edges immediately
    // before and after it, and occurrences as a whole inferred Mass.
    void recount(Index& index) const {
        for (auto& o : index.origins)
            o.begins = o.ends = o.whole = 0;
        for (size_t i = 0; i < text.size(); ++i) {
            int k = 0;
            bool uninterrupted = true;
            for (Count j = offsets[i]; j < offsets[i + 1]; ++j) {
                Origin& o = index.origins[ids[j]];
                ++k;
                o.begins += cut[i];
                o.ends += cut[i + k];
                o.whole += cut[i] && cut[i + k] && uninterrupted;
                if (cut[i + k]) uninterrupted = false;
            }
        }
    }

    double whole(const Index& index, size_t start, size_t end) const {
        if (end - start > offsets[start + 1] - offsets[start]) return 0;
        const Origin& o = index.origins[ids[offsets[start] + end - start - 1]];
        return o.whole >= 3 ? double(o.whole) / o.seen : 0;
    }

    // Try every location for one cut inside an interval. Retain ties.
    size_t divide(const Index& index, size_t start, size_t end, size_t old) const {
        auto support = [&](size_t at) {
            if (at == start) return whole(index, start, end);
            return std::min(whole(index, start, at), whole(index, at, end));
        };
        size_t best = old;
        double value = support(old);
        for (size_t i = start + 1; i < end; ++i) {
            if (score[i] < 0.2) continue;
            double next = support(i);
            if (next > value) {
                value = next;
                best = i;
            }
        }
        return support(start) > value ? start : best;
    }

    void revise(const Index& index) {
        // First try dividing each single Mass, then reconsider the cut
        // between consecutive Masses in one left-to-right pass.
        size_t start = 0;
        for (size_t i = 1; i <= text.size(); ++i) {
            if (!cut[i]) continue;
            if (text[i - 1] != '\n') cut[divide(index, start, i, start)] = true;
            start = i;
        }
        size_t previous = 0;
        start = 0;
        for (size_t i = 1; i <= text.size(); ++i) {
            if (!cut[i]) continue;
            if (text[i - 1] == '\n')
                previous = i;
            else if (previous < start && score[start] <= 0.7) {
                cut[start] = false;
                previous = divide(index, previous, i, start);
                cut[previous] = true;
            } else
                previous = start;
            start = i;
        }
    }

    void write(const Path& path) const {
        std::ofstream out(path);
        out.exceptions(std::ios::failbit | std::ios::badbit);
        for (size_t i = 0; i < text.size(); ++i) {
            if (cut[i] && !edge(i)) out.put(' ');
            out.put(text[i]);
        }
        out.close();
    }
};

// Align two triples and test how many different intervening lengths
// have at least a tenth as many witnesses as the touching pair.
// Allocate columns only for the pairs the held-out queries will ask for.
void insertions(const Page& train, Page& queries) {
    using Counts = std::array<Count, 11>;
    std::unordered_map<Key, Counts> positions;
    auto visit = [&](const std::string& text, int limit, auto consume) {
        for (size_t i = 0; i + 6 <= text.size(); ++i) {
            Key left = 0, right = 0;
            for (int k = 0; k < 3; ++k)
                left = (left << 5) | code(text[i + k]);
            if (text[i] == '\n' || text[i + 1] == '\n' || text[i + 2] == '\n') continue;
            for (int k = 0; k < limit + 3 && text[i + 3 + k] != '\n'; ++k) {
                right = ((right << 5) | code(text[i + 3 + k])) & 32767;
                if (k >= 2) consume(i + 3, (left << 15) | right, k - 2);
            }
        }
    };
    visit(queries.text, 0, [&](size_t, Key key, int) { positions.try_emplace(key); });
    visit(train.text, 10, [&](size_t, Key key, int delta) {
        auto it = positions.find(key);
        if (it != positions.end()) ++it->second[delta];
    });
    std::fill(queries.score.begin(), queries.score.end(), 0);
    visit(queries.text, 0, [&](size_t i, Key key, int) {
        const auto& n = positions.at(key);
        for (int d = 1; d <= 10; ++d)
            queries.score[i] += n[d] && 10ULL * n[d] >= n[0];
    });
    queries.decide(2, true);
}

void run(const Path& dir, size_t minimum, double threshold, const std::string& mode) {
    const bool main = mode == "normal";
    if (!main && mode != "shuffled" && mode != "joined" && mode != "sample")
        throw std::runtime_error("Unknown experiment");
    std::string text = read(dir / "train.letters", mode == "shuffled");
    std::string portion;
    if (mode == "joined") {
        std::erase(text, '\n');
        portion = text.substr(0, sample_size) + '\n';
        text += '\n';
    } else {
        size_t end = 0, n = 0;
        while (end < text.size()) {
            if (text[end++] != '\n')
                ++n;
            else if (n >= sample_size)
                break;
        }
        portion = text.substr(0, end);
        if (mode == "sample") text = portion;
    }
    Index index(text, minimum);
    std::cout << mode << " " << index.origins.size() << " origins from "
              << text.size() - index.counts[0] << " letters, "
              << portion.size() - std::count(portion.begin(), portion.end(), '\n')
              << " letters for repeated alignment" << std::endl;
    Page sample(std::move(portion), index, true);
    Page queries(read(dir / "queries.letters"), index);
    if (main) {
        queries.align(index, Rule::contact, 0.8);
        queries.write(dir / "contact");
        insertions(sample, queries);
        queries.write(dir / "insertions");
        queries.align(index, Rule::left, threshold);
        queries.write(dir / "left");
        queries.align(index, Rule::right, threshold);
        queries.write(dir / "right");
        queries.align(index, Rule::pooled, threshold);
        queries.write(dir / "pooled");
    }
    sample.align(index, Rule::both, threshold);
    queries.align(index, Rule::both, threshold);
    queries.write(dir / (main ? "both" : mode + "-start"));
    for (int r = 1; r <= rounds; ++r) {
        sample.recount(index);
        sample.align(index, Rule::repeat, 0.45);
        queries.align(index, Rule::repeat, 0.45);
        if (main) queries.write(dir / ("repeat" + std::to_string(r)));
    }
    sample.recount(index);
    queries.revise(index);
    queries.write(dir / (main ? "revised" : mode));
    if (main) {
        sample.revise(index);
        sample.write(dir / "units");
    }
}

// To apply to a new row we only need the cuts after recount 3 (to
// compute the fourth scores) and whole units after recount 4 (to revise
// those scores). Keep a separate, local cache for this streaming path.
struct Frozen {
    Key key;
    Count seen, begins, ends, whole;
};

void fold(std::string& row) {
    for (char& c : row) {
        if (c == '\n') continue;
        if (c >= 'A' && c <= 'Z') c += 'a' - 'A';
        if (c < 'a' || c > 'z') throw std::runtime_error("Expected letters only");
    }
}

void fit(const Path& training, const Path& cache, size_t minimum, double threshold) {
    std::ifstream input(training);
    if (!input) throw std::runtime_error("Missing training letters");
    std::string text, row;
    size_t rows = 0, letters = 0, stop = 0;
    while (std::getline(input, row)) {
        if (letters + row.size() > 400'000'000) break;
        fold(row);
        letters += row.size();
        text += row;
        text += '\n';
        ++rows;
        if (!stop && letters >= sample_size) stop = text.size();
    }
    if (!letters || input.bad()) throw std::runtime_error("Invalid training input");
    Index index(text, minimum);
    Page sample(text.substr(0, stop ? stop : text.size()), index, true);
    std::cout << "First alignment " << letters << " letters in " << rows << " rows, "
              << index.origins.size() << " origins. Recounts "
              << sample.text.size() - std::count(sample.text.begin(), sample.text.end(), '\n')
              << " letters in " << std::count(sample.text.begin(), sample.text.end(), '\n')
              << " rows." << std::endl;
    sample.align(index, Rule::both, threshold);
    for (int r = 1; r <= rounds; ++r) {
        sample.recount(index);
        sample.align(index, Rule::repeat, 0.45);
    }
    std::vector<Frozen> saved(index.origins.size());
    for (auto [key, i] : index.ids) {
        const Origin& o = index.origins[i];
        saved[i] = {key, o.seen, o.begins, o.ends, 0};
    }
    sample.recount(index);
    for (size_t i = 0; i < saved.size(); ++i)
        saved[i].whole = index.origins[i].whole;
    std::ofstream file(cache, std::ios::binary);
    file.exceptions(std::ios::failbit | std::ios::badbit);
    for (const auto& record : saved) {
        // At least three sightings are needed for any whole-unit support,
        // and five for the edge fractions. Every parent has at least as many.
        if (record.seen >= 3) file.write(reinterpret_cast<const char*>(&record), sizeof(record));
    }
    file.close();
}

Index restore(const Path& cache) {
    // Prefixes are stored before their extensions. Use direct child
    // positions for the repeated lookups on millions of query rows.
    Index index;
    std::ifstream file(cache, std::ios::binary);
    auto bytes = std::filesystem::file_size(cache);
    if (bytes % sizeof(Frozen)) throw std::runtime_error("Incomplete origin cache");
    index.branches.resize(1 + bytes / sizeof(Frozen));
    index.origins.resize(index.branches.size());
    for (size_t i = 1; i < index.branches.size(); ++i) {
        Frozen f{};
        if (!file.read(reinterpret_cast<char*>(&f), sizeof(f)) || !f.key)
            throw std::runtime_error("Unreadable origin cache");
        Count parent = 0;
        for (int shift = 5 * ((std::bit_width(f.key) - 1) / 5); shift > 0; shift -= 5) {
            parent = index.branches[parent].at(((f.key >> shift) & 31) - 1);
            if (!parent) throw std::runtime_error("Missing prefix");
        }
        index.branches[parent].at((f.key & 31) - 1) = i;
        index.origins[i] = {0, 0, 0, f.seen, f.begins, f.ends, f.whole};
    }
    return index;
}

void stream(const Path& cache, const Path& source, const Path& target) {
    auto index = restore(cache);
    std::ifstream input(source);
    if (!input) throw std::runtime_error("Missing letter rows");
    std::ofstream output(target);
    output.exceptions(std::ios::failbit | std::ios::badbit);
    std::string row, original;
    auto emit = [&]() {
        std::string lower = original;
        fold(lower);
        Page queries(std::move(lower), index);
        queries.align(index, Rule::repeat, 0.45);
        queries.revise(index);
        std::string result;
        result.reserve(original.size() * 2);
        for (size_t i = 0; i < original.size(); ++i) {
            if (queries.cut[i] && !queries.edge(i)) result += ' ';
            result += original[i];
        }
        output << result;
        original.clear();
    };
    while (std::getline(input, row)) {
        original += row;
        original += '\n';
        if (original.size() >= 500'000) emit();
    }
    if (!input.eof()) throw std::runtime_error("Read failed");
    if (!original.empty()) emit();
    output.close();
}

// Separate scoring pass, after inference. Report which spellings occur
// anywhere in the unspaced rows, including across original word edges.
void seen(const Path& dir) {
    std::unordered_map<Key, std::vector<std::string>> pending;
    std::vector<bool> active(1 << 25);
    std::ifstream words(dir / "spellings");
    if (!words) throw std::runtime_error("Missing spellings");
    std::string word;
    while (words >> word) {
        Key prefix = 0;
        for (char c : word.substr(0, 5))
            prefix = (prefix << 5) | code(c);
        pending[prefix].push_back(word);
        active.at(prefix) = true;
    }
    std::ofstream answers(dir / "found");
    answers.exceptions(std::ios::badbit | std::ios::failbit);
    std::ifstream input(dir / "train.letters");
    if (!input) throw std::runtime_error("Missing training rows");
    std::string row;
    while (std::getline(input, row)) {
        for (size_t i = 0; i < row.size(); ++i) {
            Key prefix = 0;
            for (size_t j = i; j < row.size() && j < i + 5; ++j) {
                prefix = (prefix << 5) | code(row[j]);
                if (!active.at(prefix)) continue;
                auto& list = pending.at(prefix);
                std::erase_if(list, [&](const std::string& w) {
                    if (row.compare(i, w.size(), w) != 0) return false;
                    answers << w << '\n';
                    return true;
                });
                active[prefix] = !list.empty();
            }
        }
    }
    answers.close();
}
} // namespace

int main(int argc, char** argv) {
    try {
        if (argc == 6 && std::string(argv[1]) == "fit")
            fit(argv[2], argv[3], std::stoul(argv[4]), std::stod(argv[5]));
        else if (argc == 5 && std::string(argv[1]) == "stream")
            stream(argv[2], argv[3], argv[4]);
        else if (argc == 3 && std::string(argv[2]) == "seen")
            seen(argv[1]);
        else if (argc == 5)
            run(argv[1], std::stoul(argv[2]), std::stod(argv[3]), argv[4]);
        else
            throw std::runtime_error("Expected DIR MINIMUM WIDTH MODE or DIR seen");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
