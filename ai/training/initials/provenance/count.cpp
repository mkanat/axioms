// Count whole, case-sensitive token sequences in a stream of space-separated
// paragraphs. The chosen internal word only speeds up the search. Check the
// entire sequence and both boundaries before counting even a repeated match.
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

using Offset = std::int64_t;
using Text = std::string_view;

struct Term {
    std::string words;
    std::size_t column;
    std::size_t bytes = 0;
    Offset count = 0, row = -1, col = -1;

    Text anchor() {
        for (std::size_t j = 0; j < column; ++j) bytes = words.find(' ', bytes) + 1;
        const auto stop = words.find(' ', bytes);
        return Text(words).substr(bytes, stop - bytes);
    }

    void check(Text line, Offset number, std::size_t i, std::size_t pos) {
        if (i < column || pos < bytes) return;
        const auto start = pos - bytes;
        const auto end = start + words.size();
        if (end > line.size() || (start && line[start - 1] != ' ') ||
            (end < line.size() && line[end] != ' ')) return;
        if (line.substr(start, words.size()) == words && ++count == 1) {
            row = number;
            col = i - column;
        }
    }
};

int main(int argc, char **argv) {
    if (argc != 4) {
        std::cerr << "Expected a query list, paragraph file and result file\n";
        return 1;
    }
    std::ifstream keys(argv[1]), source(argv[2]);
    std::ofstream output(argv[3]);
    if (!keys || !source || !output) return 2;
    std::vector<Term> terms;
    std::string text;
    while (std::getline(keys, text)) {
        auto end = text.find('\t');
        if (end == std::string::npos) return 3;
        terms.push_back({text.substr(end + 1), std::stoul(text.substr(0, end))});
    }
    if (!keys.eof()) return 4;
    // Store views and pointers only after the vector is in final order.
    std::unordered_map<Text, std::vector<Term*>> index;
    for (Term &term : terms) index[term.anchor()].push_back(&term);
    Offset number = 0;
    while (std::getline(source, text)) {
        Text line(text);
        std::size_t pos = 0;
        for (std::size_t i = 0; pos < line.size(); ++i) {
            const auto stop = line.find(' ', pos);
            const auto found = index.find(line.substr(pos, stop - pos));
            if (found != index.end()) {
                for (Term *term : found->second) term->check(line, number, i, pos);
            }
            if (stop == Text::npos) break;
            pos = stop + 1;
        }
        ++number;
        if (number % 25000000 == 0) std::cout << number << " paragraphs" << std::endl;
    }
    for (const auto &term : terms) {
        output << term.count << '\t' << term.row << '\t' << term.col << '\n';
    }
    output.close();
    std::cout << number << " paragraphs, " << terms.size() << " queries" << std::endl;
    return !source.eof() || !output;
}
