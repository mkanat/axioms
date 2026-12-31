// Read both sources once, emitting disjoint observations for marks/recount.cpp.
// Only the final word of a literal Collection has to satisfy the prompt rule.
#include <algorithm>
#include <array>
#include <charconv>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>

using View = std::string_view;
using Marks = std::unordered_map<View, unsigned>;
using Literal = std::array<View, 3>;

static bool short_form(View w) {
    return w.size() >= 2 && w.size() <= 7 &&
           std::all_of(w.begin(), w.end(), [](char c) { return 'A' <= c && c <= 'Z'; });
}

static char initial(View w) {
    if ('A' <= w.front() && w.front() <= 'Z') return 'U';
    if ('a' <= w.front() && w.front() <= 'z') return 'l';
    return '.';
}

static std::string project(View prior, const Marks &signs, unsigned side, Literal &suffix) {
    std::string shape(8, '_');
    suffix.fill(prior);
    const View whole = prior;
    for (size_t n = 0; n < shape.size() && !prior.empty(); ++n) {
        const size_t end = prior.rfind(' ');
        const size_t begin = end == View::npos ? 0 : end + 1;
        if (n < suffix.size()) suffix[n] = whole.substr(begin);
        View w = prior.substr(begin);
        if (w.empty()) throw std::runtime_error("Empty word");
        char sign = initial(w);
        auto it = signs.find(w);
        if (it != signs.end() && (it->second & side) && sign != '.') sign = 's';
        shape[7 - n] = sign;
        if (end == View::npos) break;
        prior = prior.substr(0, end);
    }
    return shape;
}

static View take(View &text) {
    const size_t end = text.find('\t');
    if (end == View::npos) throw std::runtime_error("Bad window");
    View col = text.substr(0, end);
    text.remove_prefix(end + 1);
    return col;
}

static void emit(unsigned row, View line, unsigned side, const Marks &signs, std::ostream &prompts) {
    const View col = take(line);
    const View prior = take(line);
    Literal suffix;
    const auto shape = project(prior, signs, side, suffix);
    constexpr View stop = "<paragraph-end>";
    const size_t gap = line.find(' ');
    View first = line.empty() ? stop : line.substr(0, gap);
    View second;
    if (gap != View::npos) {
        line.remove_prefix(gap + 1);
        second = line.substr(0, line.find(' '));
    } else if (!line.empty()) {
        second = stop;
    }
    auto record = [&](char kind, View key) {
        std::cout << kind << key << '\t' << first << '\t' << second << '\t' << side << '\n';
    };
    record('R', shape);
    if (!short_form(suffix[0])) return;
    for (size_t i = 0; i < suffix.size(); ++i) record(char('1' + i), suffix[i]);
    prompts << row << '\t' << col << '\t' << (side == 1 ? "23" : "01") << '\t' << prior << '\n';
}

int main(int argc, char **argv) {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    if (argc != 5) return 1;
    std::ifstream pages(argv[1]);
    std::ofstream prompts(argv[4]);
    if (!pages || !prompts) return 2;
    std::unordered_map<std::string, unsigned> words;
    for (unsigned i = 0; i < 2; ++i) {
        std::ifstream f(argv[2 + i]);
        std::string word;
        while (std::getline(f, word)) words[word] |= 1u << i;
        if (!f.eof()) return 3;
    }
    Marks signs;
    for (const auto &[w, bits] : words) signs[w] = bits;
    unsigned row = 0, end = 0, side = 0;
    std::array<size_t, 3> counts{};
    std::string text;
    while (std::getline(std::cin, text)) {
        View line(text);
        View number = take(line);
        unsigned next;
        auto result = std::from_chars(number.begin(), number.end(), next);
        if (result.ec != std::errc{} || result.ptr != number.end() || next < row) return 4;
        row = next;
        while (row >= end) {
            if (!(pages >> end >> side) || (side != 1 && side != 2)) return 5;
        }
        ++counts[side];
        emit(row, line, side, signs, prompts);
    }
    std::cout.flush();
    prompts.close();
    std::cerr << "Openings from 01 " << counts[1] << " and 23 " << counts[2] << '\n';
    return !std::cin.eof() || !std::cout || !prompts;
}
