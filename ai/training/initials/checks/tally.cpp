// Recount every training decision using sorted runs of event numbers.
#include "event.h"
#include <algorithm>
#include <bitset>
#include <deque>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Path = std::filesystem::path;
using Words = std::deque<std::string>;
using Codes = std::vector<unsigned char>;

static unsigned char category(char first) {
    if (first >= 'A' && first <= 'Z') return 1;
    if (first >= 'a' && first <= 'z') return 2;
    return 3;
}

struct Row {
    std::array<Number, 3> prior;
    Number shape, first, second, positions;

    template<int N> auto key() const {
        if constexpr (N == 0) return shape;
        else {
            std::array<Number, N> suffix;
            std::copy_n(prior.begin(), N, suffix.begin());
            return suffix;
        }
    }

    template<int N> std::string label(const Words& words) const {
        std::string text;
        if (N == 0) {
            for (int i = 7; i >= 0; --i)
                text += "_Ul.s"[(shape >> (3 * i)) & 7];
        } else {
            for (int i = N - 1; i >= 0; --i) {
                if (!text.empty()) text += ' ';
                text += words[prior[i]];
            }
        }
        return text;
    }
};

static std::vector<Row> load(const Path& path, const Codes& code) {
    const auto bytes = std::filesystem::file_size(path);
    if (bytes % sizeof(Event)) throw std::runtime_error("Truncated events");
    std::vector<Row> rows(bytes / sizeof(Event));
    std::ifstream input(path, std::ios::binary);
    Event e;
    for (auto& row : rows) {
        if (!input.read(reinterpret_cast<char*>(&e), sizeof(e)))
            throw std::runtime_error("Failed reading events");
        std::copy_n(e.left.begin(), 3, row.prior.begin());
        row.shape = 0;
        for (int i = 7; i >= 0; --i) row.shape = row.shape * 8 + code.at(e.left[i]);
        row.first = e.first;
        row.second = e.second;
        row.positions = e.positions;
    }
    return rows;
}

struct Winner {
    Number count = 0, ties = 0;
    std::string answer;

    void add(Number n, const std::string& spelling) {
        if (n > count) {
            count = n;
            ties = 1;
            answer = spelling;
        } else if (n == count) {
            ++ties;
            if (spelling < answer) answer = spelling;
        }
    }
};

static std::ostream& operator<<(std::ostream& out, const Winner& w) {
    return out << w.count << '\t' << w.ties << '\t' << w.answer;
}

template<int N>
static void tally(std::vector<Row>& rows, const Words& words, const Path& folder) {
    // Adjacent records now agree first on prompt, then on next word, then pair.
    // Sorting by ID only groups records. Ties depend on the actual spelling.
    std::sort(rows.begin(), rows.end(), [](const Row& a, const Row& b) {
        if (a.key<N>() != b.key<N>()) return a.key<N>() < b.key<N>();
        if (a.first != b.first) return a.first < b.first;
        return a.second < b.second;
    });
    std::array<Number, 1 << 10> histogram{};
    std::vector<Number> active;
    std::ofstream out(folder / (std::to_string(N) + ".tsv"));
    if (!out) throw std::runtime_error("Cannot create tally");
    Number written = 0;
    for (auto it = rows.begin(); it != rows.end();) {
        auto begin = it;
        auto col = it->key<N>();
        while (it != rows.end() && it->key<N>() == col) ++it;
        // Only the one-word gate consults singleton literals. Keep every
        // singleton alignment too, to check the complete training inventory.
        if (N > 1 && it - begin == 1 && !begin->positions) continue;
        Number forms = 0, matches = 0;
        Winner z, pair, acronym, pattern;
        for (auto i = begin; i < it;) {
            auto first = i;
            const auto& word = words[i->first];
            while (i < it && i->first == first->first) {
                auto both = i;
                do {
                    auto p = i->positions;
                    if (p) {
                        if (++histogram.at(p) == 1) active.push_back(p);
                        ++matches;
                    }
                    ++i;
                } while (i < it && i->first == first->first && i->second == both->second);
                const auto& next = words[both->second];
                Number count = i - both;
                if (count >= pair.count)
                    pair.add(count, first->first == stop ? word : word + ' ' + next);
                if (next == ")" && 2 <= word.size() && word.size() <= 7 &&
                    std::all_of(word.begin(), word.end(), [](char c) {
                        return c >= 'A' && c <= 'Z';
                    })) {
                    forms += count;
                    acronym.add(count, word);
                }
            }
            z.add(i - first, word);
        }
        for (auto p : active) {
            auto bits = std::bitset<10>(p).to_string();
            pattern.add(histogram[p], bits.substr(bits.find('1')));
            histogram[p] = 0;
        }
        active.clear();
        out << begin->label<N>(words) << '\t' << it - begin << '\t' << z << '\t'
            << pair << '\t' << forms << '\t' << acronym << '\t' << matches
            << '\t' << pattern << '\n';
        ++written;
    }
    out.close();
    if (!out) throw std::runtime_error("Failed writing tally");
    std::cout << N << " wrote " << written << " columns" << std::endl;
}

int main(int argc, char** argv) {
    if (argc != 2) throw std::runtime_error("Expected work directory");
    const Path folder(argv[1]);
    Words words;
    Codes codes;
    std::ifstream vocab(folder / "words");
    for (std::string word; std::getline(vocab, word);) {
        codes.push_back(word.empty() ? 0 : category(word.front()));
        words.push_back(std::move(word));
    }
    if (!vocab.eof()) throw std::runtime_error("Failed reading words");
    std::ifstream counts(folder / "interior");
    Number id, included, skipped;
    while (counts >> id >> included >> skipped)
        if (skipped >= 10 && skipped > included && codes.at(id) < 3)
            codes[id] = 4;
    if (!counts.eof()) throw std::runtime_error("Failed reading omissions");
    auto rows = load(folder / "events.bin", codes);
    tally<0>(rows, words, folder);
    tally<1>(rows, words, folder);
    tally<2>(rows, words, folder);
    tally<3>(rows, words, folder);
}
