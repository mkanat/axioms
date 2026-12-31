// Derive the available training events, distinct words and skipped positions
// in one pass. No development or test text or saved predictions are inputs.
#include "event.h"
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

using Text = std::string_view;
using Path = std::filesystem::path;

struct Hash {
    using is_transparent = void;
    std::size_t operator()(Text word) const { return std::hash<Text>{}(word); }
};

// Give every distinct spelling a number. Cache common words, with equality
// required even on cache hits. References into the dictionary remain valid.
class Dictionary {
    std::unordered_map<std::string, Number, Hash, std::equal_to<>> dictionary;
    std::vector<std::pair<Text, Number>> cache;
    std::ofstream words;

public:
    explicit Dictionary(const Path& path) : cache(1 << 17), words(path) {
        if (!words) throw std::runtime_error("Cannot create vocabulary");
        words << "\n<paragraph-end>\n";
    }

    Number operator()(Text word) {
        auto& current = cache[Hash{}(word) % cache.size()];
        if (word == current.first) return current.second;
        auto it = dictionary.find(word);
        if (it == dictionary.end()) {
            if (word == "<paragraph-end>") throw std::runtime_error("End collision");
            auto id = static_cast<Number>(dictionary.size() + 2);
            it = dictionary.emplace(word, id).first;
            words << word << '\n';
        }
        current = {it->first, it->second};
        return current.second;
    }

    void finish() {
        words.close();
        if (!words) throw std::runtime_error("Failed writing vocabulary");
        std::cout << dictionary.size() << " distinct tokens\n";
    }
};

using Row = std::vector<Text>;
using Ids = std::vector<Number>;

static char capital(char c) {
    return (c >= 'a' && c <= 'z') ? static_cast<char>(c - 'a' + 'A') : c;
}

static bool short_name(Text word) {
    return 2 <= word.size() && word.size() <= 7 &&
           word.find_first_not_of("ABCDEFGHIJKLMNOPQRSTUVWXYZ") == Text::npos;
}

// For each partial spelling find the subset of positions with minimum sum
// of 2^(distance-1). A closer contributor costs less than any farther one.
// Update by reading left to right, considering the final contributor separately.
static Number cheapest(const Row& row, std::size_t mark, Text answer) {
    if (mark < answer.size() || capital(row[mark - 1][0]) != answer.back()) return 0;
    constexpr Number absent = 1u << 10;
    std::array<Number, 8> cost;
    cost.fill(absent);
    cost[0] = 0;
    for (std::size_t d = std::min<std::size_t>(10, mark); d > 1; --d) {
        char match = capital(row[mark - d][0]);
        for (auto n = answer.size() - 1; n > 0; --n) {
            if (answer[n - 1] == match)
                cost[n] = std::min(cost[n], cost[n - 1] + (1u << (d - 1)));
        }
    }
    Number result = cost[answer.size() - 1];
    return result == absent ? 0 : result + 1;
}

class Training {
    struct Counts { Number yes = 0, no = 0; };
    std::unordered_map<Number, Counts> interior;
    std::ofstream events;
    Number marks = 0, forms = 0, matched = 0;

public:
    explicit Training(const Path& path) : events(path, std::ios::binary) {
        if (!events) throw std::runtime_error("Cannot create events");
    }

    void observe(const Row& row, const Ids& ids, std::size_t mark) {
        Event e{};
        for (std::size_t k = 0; k < e.left.size() && k < mark; ++k)
            e.left[k] = ids[mark - k - 1];
        e.first = mark + 1 < row.size() ? ids[mark + 1] : stop;
        e.second = mark + 2 < row.size() ? ids[mark + 2] : stop;
        if (mark + 2 < row.size() && row[mark + 2] == ")" && short_name(row[mark + 1])) {
            ++forms;
            e.positions = cheapest(row, mark, row[mark + 1]);
            if (e.positions) {
                ++matched;
                // Exclude both endpoints even when the span fills ten slots.
                for (Number k = 1; (e.positions >> (k + 1)) != 0; ++k) {
                    Counts& t = interior[ids[mark - k - 1]];
                    if ((e.positions >> k) & 1) ++t.yes;
                    else ++t.no;
                }
            }
        }
        events.write(reinterpret_cast<const char*>(&e), sizeof(e));
        ++marks;
    }

    void finish(const Path& path) {
        events.close();
        if (!events) throw std::runtime_error("Failed writing events");
        std::ofstream output(path);
        for (const auto& [word, counts] : interior)
            output << word << '\t' << counts.yes << '\t' << counts.no << '\n';
        output.close();
        if (!output) throw std::runtime_error("Failed writing interior counts");
        std::cout << marks << " openings " << forms << " short forms " << matched
                  << " matches\n";
    }
};

int main(int argc, char** argv) {
    if (argc != 3) throw std::runtime_error("Expected train.txt and work directory");
    Path folder(argv[2]);
    Dictionary number(folder / "words");
    Training evidence(folder / "events.bin");
    std::ifstream input(argv[1]);
    std::string line;
    Row row;
    Ids ids;
    std::vector<std::size_t> origins;
    std::uint64_t rows = 0, tokens = 0;
    while (std::getline(input, line)) {
        row.clear();
        ids.clear();
        origins.clear();
        Text text(line);
        for (std::size_t begin = 0; begin < text.size();) {
            auto end = text.find(' ', begin);
            Text word = text.substr(begin, end - begin);
            if (word.empty()) throw std::runtime_error("Empty token");
            if (word == "(") origins.push_back(row.size());
            row.push_back(word);
            ids.push_back(number(word));
            if (end == Text::npos) break;
            begin = end + 1;
        }
        for (auto mark : origins) evidence.observe(row, ids, mark);
        tokens += row.size();
        if (++rows % 10000000 == 0) std::cout << rows << " paragraphs\n" << std::flush;
    }
    if (!input.eof()) throw std::runtime_error("Failed reading training text");
    number.finish();
    evidence.finish(folder / "interior");
    std::cout << rows << " rows " << tokens << " tokens\n";
}
