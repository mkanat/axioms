// Retain complete neighboring columns at every occurrence of a chosen origin.
// Case is preserved across the whole scan, including the background spelling
// counts. No crossing from the end of one paragraph to the next.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

using Count = std::uint64_t;
using Line = std::vector<std::string_view>;

static bool short_form(std::string_view w) {
    return 2 <= w.size() && w.size() <= 7 &&
           std::all_of(w.begin(), w.end(), [](char c) { return 'A' <= c && c <= 'Z'; });
}

static void span(std::ostream &out, const Line &row, size_t a, size_t b) {
    for (size_t i = a; i < b; ++i) {
        if (i != a) out << ' ';
        out << row[i];
    }
}

int main(int argc, char **argv) {
    if (argc != 4) {
        std::cerr << "Expected a paragraph file, output base and origin\n";
        return 1;
    }
    std::ifstream in(argv[1]);
    std::string prefix(argv[2]);
    std::ofstream out(prefix + ".windows");
    std::ofstream vocab(prefix + ".short");
    if (!in || !out || !vocab) return 2;
    const std::string_view mark(argv[3]);
    std::unordered_map<std::string, Count> counts;
    std::string text;
    Line row;
    Count r = 0, tokens = 0, records = 0;
    while (std::getline(in, text)) {
        std::string_view line(text);
        row.clear();
        while (!line.empty()) {
            auto p = line.find(' ');
            auto w = line.substr(0, p);
            if (w.empty()) return 3;
            if (short_form(w)) ++counts[std::string(w)];
            row.push_back(w);
            if (p == std::string_view::npos) break;
            line.remove_prefix(p + 1);
        }
        for (size_t i = 0; i < row.size(); ++i) {
            if (row[i] != mark) continue;
            out << r << '\t' << i << '\t';
            span(out, row, i > 12 ? i - 12 : 0, i);
            out << '\t';
            span(out, row, i + 1, std::min(row.size(), i + 7));
            out << '\n';
            ++records;
        }
        ++r;
        tokens += row.size();
        if (r % 10000000 == 0) std::cout << r << ' ' << tokens << ' ' << records << std::endl;
    }
    std::map<std::string, Count> ordered(counts.begin(), counts.end());
    for (const auto &[w, n] : ordered) vocab << w << '\t' << n << '\n';
    out.close();
    vocab.close();
    std::cout << r << " paragraphs " << tokens << " tokens " << records
              << " origins " << ordered.size() << " spellings\n";
    return !in.eof() || !out || !vocab;
}
