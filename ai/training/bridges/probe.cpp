// Measure a fixed set of signed positions in whole books. The A/B pass also
// records the longer offsets available to a direct positional comparison.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using Id = std::uint32_t;
using Table = std::vector<Id>;

struct Count {
    Id adjacent = 0;
    Id at_two = 0;
    Id at_three = 0;
    Id books = 0;
    Id last_book = 0;
    Id first = 0;
    Id second_book = 0;

    void add(int offset, Id position, Id book) {
        if (offset == 2) ++at_two;
        else if (offset == 3) ++at_three;
        else {
            if (!adjacent) first = position;
            if (!books || last_book != book) {
                ++books;
                if (books == 2) second_book = position;
            }
            ++adjacent;
            last_book = book;
        }
    }
};
using Side = std::unordered_map<Id, Count>;
using Origin = std::array<Side, 2>;
using Targets = std::map<Id, Origin>;

Targets queries(const std::string& name) {
    Targets target;
    std::ifstream input(name);
    Id x, y;
    while (input >> x >> y) {
        if (!x || !y || !target[x][0].try_emplace(y).second)
            throw std::runtime_error("bad query");
        target[x][1].try_emplace(y);
    }
    if (target.empty() || !input.eof()) throw std::runtime_error("incomplete queries");
    return target;
}

Table starts(const std::string& name) {
    std::ifstream input(name);
    Table result;
    Id start;
    while (input >> start) {
        if (start < 2 || (!result.empty() && start <= result.back()))
            throw std::runtime_error("invalid book starts");
        result.push_back(start);
    }
    if (result.size() < 2 || !input.eof())
        throw std::runtime_error("missing book starts");
    return result;
}

void count(const Table& text, Id book, Id start, const std::vector<Origin*>& lookup, int radius) {
    for (Id j = 0; j + 1 < text.size(); ++j) {
        if (text[j] >= lookup.size()) continue;
        Origin* cells = lookup[text[j]];
        if (!cells) continue;
        for (int sign : {-1, 1}) {
            Side& side = (*cells)[sign > 0];
            for (int k = 1; k <= radius; ++k) {
                auto at = static_cast<std::int64_t>(j) + sign * k;
                if (at < 0 || !text[at]) break;  // Final element is always zero.
                auto pair = side.find(text[at]);
                if (pair != side.end()) pair->second.add(k, start+j, book);
            }
        }
    }
}

void report(const Targets& target, const std::string& path) {
    std::ofstream out(path);
    for (const auto& [x, sides] : target) {
        for (int sign : {-1, 1}) {
            const Side& side = sides[sign > 0];
            std::map<Id,Count> ordered(side.begin(), side.end());
            for (const auto& [y,h] : ordered) {
                out << x << '\t' << y << '\t' << sign << '\t' << h.adjacent << '\t'
                    << h.at_two << '\t' << h.at_three << '\t' << h.books << '\t'
                    << h.first << '\t' << h.second_book << '\n';
            }
        }
    }
    out.close();
    if (!out) throw std::runtime_error("failed output");
}

int main(int argc, char** argv) {
    if (argc != 6) {
        std::cerr << "probe <text> <book boundaries> <queries> <radius> <output>\n";
        return 1;
    }
    int radius = std::stoi(argv[4]);
    if (radius != 1 && radius != 3) throw std::runtime_error("bad radius");
    auto bounds = starts(argv[2]);
    auto target = queries(argv[3]);
    std::vector<Origin*> lookup(target.rbegin()->first + 1, nullptr);
    for (auto& [x, t] : target) lookup.at(x) = &t;
    std::ifstream file(argv[1], std::ios::binary);
    file.seekg(static_cast<std::streamoff>(bounds.front())*sizeof(Id));
    Table text;
    for (Id i=0; i+1<bounds.size(); ++i) {
        text.resize(bounds[i+1] - bounds[i]);
        if (!file.read(reinterpret_cast<char*>(text.data()), text.size()*sizeof(Id)) ||
            text.back()) throw std::runtime_error("partial document");
        count(text, i, bounds[i], lookup, radius);
    }
    report(target, argv[5]);
}
