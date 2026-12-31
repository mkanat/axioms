// Read the original paragraphs once. Neither search compares letters of S and L.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <string>
#include <string_view>
#include <vector>

using Token = std::string_view;
using Tokens = std::vector<Token>;

static bool initials(Token w) {
    return 2 <= w.size() && w.size() <= 7 &&
           std::all_of(w.begin(), w.end(), [](char c) { return 'A' <= c && c <= 'Z'; });
}

static bool parenthesis(Token w) {
    return w == "(" || w == ")";
}

static void emit(std::uint64_t row, size_t col, Token direction, Token short_form,
                 const Tokens &words, size_t begin, size_t end) {
    std::cout << row << '\t' << col << '\t' << direction << '\t' << short_form << '\t';
    for (size_t j = begin; j < end; ++j) {
        if (j != begin) std::cout << ' ';
        std::cout << words[j];
    }
    std::cout << '\n';
}

static void observe(std::uint64_t row, const Tokens &w) {
    for (size_t i = 1; i + 2 < w.size(); ++i) {
        if (w[i] != "(") continue;
        if (2 <= i && i <= 10 && initials(w[i + 1]) && w[i + 2] == ")" &&
            std::none_of(w.begin(), w.begin() + i, parenthesis)) {
            emit(row, i, "start", w[i + 1], w, 0, i);
        }
        if (!initials(w[i - 1])) continue;
        size_t j = i + 1;
        while (j < w.size() && j <= i + 10 && !parenthesis(w[j])) ++j;
        if (j >= i + 3 && j < w.size() && w[j] == ")") {
            emit(row, i, "reverse", w[i - 1], w, i + 1, j);
        }
    }
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string text;
    Tokens words;
    std::uint64_t row = 0;
    while (std::getline(std::cin, text)) {
        Token line(text);
        if (line.find(" ( ") != Token::npos) {
            words.clear();
            while (!line.empty()) {
                size_t p = line.find(' ');
                if (p == 0) return 2;
                words.push_back(line.substr(0, p));
                if (p == Token::npos) break;
                line.remove_prefix(p + 1);
            }
            observe(row, words);
        }
        ++row;
    }
    std::cout.flush();
    if (!std::cin.eof() || !std::cout) return 1;
}
