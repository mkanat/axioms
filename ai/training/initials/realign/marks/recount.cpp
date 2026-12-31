// Revisit all openings with three independently inferred omission sets.
// Sorting the response columns keeps the counts exact with bounded memory.
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>

using Text = std::string;
using View = std::string_view;
using Counts = std::array<uint64_t, 3>;
using Shapes = std::array<Text, 3>;
using Signs = std::unordered_map<View, unsigned>;
constexpr size_t width = 8;
constexpr View endmark = "<paragraph-end>";

static char sign(View word) {
    char c = word.front();
    if ('A' <= c && c <= 'Z') return 'U';
    if ('a' <= c && c <= 'z') return 'l';
    return '.';
}

static Shapes keys(View prior, const Signs &signs) {
    Shapes out;
    out.fill(Text(width, '_'));
    for (size_t j = width; j && !prior.empty();) {
        --j;
        size_t pos = prior.rfind(' ');
        View word = prior.substr(pos == View::npos ? 0 : pos + 1);
        if (word.empty()) throw std::runtime_error("Empty Mass");
        char c = sign(word);
        auto item = signs.find(word);
        unsigned mark = item != signs.end() && c != '.' ? item->second : 0;
        for (unsigned i = 0; i < 3; ++i) out[i][j] = mark & (1u << i) ? 's' : c;
        if (pos == View::npos) break;
        prior = prior.substr(0, pos);
    }
    return out;
}

static std::pair<View, View> first_two(View right) {
    if (right.empty()) return {endmark, {}};
    size_t pos = right.find(' ');
    if (pos == View::npos) return {right, endmark};
    View second = right.substr(pos + 1);
    return {right.substr(0, pos), second.substr(0, second.find(' '))};
}

static View take(View &line) {
    size_t pos = line.find('\t');
    if (pos == View::npos) throw std::runtime_error("Missing column");
    View word = line.substr(0, pos);
    line.remove_prefix(pos + 1);
    return word;
}

static int emit(const char *path) {
    std::ifstream source(path);
    std::unordered_map<Text, unsigned> labels;
    Text word;
    unsigned bits;
    while (source >> word >> bits) labels[word] = bits;
    if (!source.eof() || labels.empty()) return 2;
    Signs signs;
    for (const auto &[k, v] : labels) signs[k] = v;
    Counts changed{};
    uint64_t n = 0;
    Text text;
    while (std::getline(std::cin, text)) {
        View line(text);
        take(line);
        take(line);
        auto cols = keys(take(line), signs);
        auto [one, second] = first_two(line);
        // Share the emitted text when a shape occurs under several treatments.
        for (unsigned i = 0; i < 3; ++i) {
            changed[i] += cols[i] != cols[0];
            unsigned mask = 0;
            for (unsigned j = 0; j < 3; ++j)
                if (cols[i] == cols[j]) mask |= 1u << j;
            if (mask & ((1u << i) - 1)) continue;
            std::cout << cols[i] << '\t' << one << '\t' << second << '\t' << mask << '\n';
        }
        ++n;
    }
    std::cerr << n << " training marks. Changed signs under keep " << changed[1]
              << " and cross " << changed[2] << '\n';
    std::cout.flush();
    return !std::cin.eof() || !std::cout;
}

struct Best {
    Text spelling;
    uint64_t support = 0;
    void assess(const Text &s, uint64_t count) {
        if (count > support || (count == support && s < spelling)) {
            spelling = s;
            support = count;
        }
    }
};

struct Column {
    uint64_t total = 0;
    uint64_t n1 = 0;
    uint64_t n2 = 0;
    Best first;
    Best pair;
    void finish(const Text &a, const Text &b, bool new_first) {
        pair.assess(b, n2);
        n2 = 0;
        if (new_first) {
            first.assess(a, n1);
            n1 = 0;
        }
    }
};

struct Matrix {
    Text shape;
    Text one;
    Text pair;
    std::array<Column, 3> counts;
    void finish(bool new_shape, bool new_first) {
        for (unsigned i = 0; i < 3; ++i) {
            Column &c = counts[i];
            if (!c.total) continue;
            c.finish(one, pair, new_first);
            if (!new_shape) continue;
            std::cout << i << '\t' << shape << '\t' << c.total
                      << '\t' << c.first.support << '\t' << c.first.spelling
                      << '\t' << c.pair.support << '\t' << c.pair.spelling << '\n';
            c = Column{};
        }
    }
    void next(View line) {
        View s = take(line);
        View a = take(line);
        View b = take(line);
        if (line.size() != 1 || line[0] < '1' || line[0] > '7')
            throw std::runtime_error("Bad source labels");
        Text both(a);
        if (!b.empty()) {
            both.push_back(' ');
            both.append(b);
        }
        if (shape != s || pair != both) {
            finish(shape != s, shape != s || one != a);
            shape = s;
            one = a;
            pair = both;
        }
        for (unsigned i = 0; i < 3; ++i) {
            if (!((line[0] - '0') & (1u << i))) continue;
            ++counts[i].total;
            ++counts[i].n1;
            ++counts[i].n2;
        }
    }
};

int main(int argc, char **argv) {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    if (argc == 2) return emit(argv[1]);
    if (argc != 1) return 1;
    Matrix data;
    Text line;
    while (std::getline(std::cin, line)) data.next(line);
    data.finish(true, true);
    std::cout.flush();
    return !std::cin.eof() || !std::cout;
}
