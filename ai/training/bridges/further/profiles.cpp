// Count signed neighbors in a range of whole books. Read just one book at
// a time. Write the same four-integer format as ../neighbors.cpp.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using Id = std::uint32_t;
using Row = std::vector<Id>;

struct Cell {
    Id count = 0, books = 0, first = 0, latest = 0;
    void add(Id position, Id book) {
        if (!count)
            first = position;
        ++count;
        if (latest != book)
            ++books;
        latest = book;
    }
};
struct Profile {
    Id n = 0;
    std::array<std::unordered_map<Id, Cell>, 2> side;
};

Row read(const char *path) {
    std::ifstream in(path);
    Row rows;
    Id n;
    while (in >> n)
        rows.push_back(n);
    if (!in.eof() || rows.empty() || !rows[0] ||
        !std::is_sorted(rows.begin(), rows.end()) ||
        std::adjacent_find(rows.begin(), rows.end()) != rows.end())
        throw std::runtime_error("Expected ascending distinct positive IDs");
    return rows;
}

void write(std::ofstream &out, std::array<Id, 4> values) {
    out.write(reinterpret_cast<const char *>(values.data()), sizeof(Id) * 4);
}

int main(int argc, char **argv) {
    if (argc != 5) {
        std::cerr << "profiles <index text> <centers> <book starts> <output>\n";
        return 1;
    }
    auto centers = read(argv[2]);
    auto cut = read(argv[3]);
    if (cut[0] < 2 || cut.size() < 2)
        throw std::runtime_error("No books");
    std::vector<Profile> data(centers.size());
    std::vector<Profile *> lookup(centers.back() + 1);
    for (Id i = 0; i < centers.size(); ++i)
        lookup[centers[i]] = &data[i];
    std::ifstream text(argv[1], std::ios::binary);
    text.seekg(std::streamoff(cut[0] - 1) * sizeof(Id));
    Id boundary;
    if (!text.read(reinterpret_cast<char *>(&boundary), sizeof(Id)) || boundary)
        throw std::runtime_error("Truncated first row");
    Row row;
    for (Id b = 1; b < cut.size(); ++b) {
        const Id size = cut[b] - cut[b - 1];
        row.resize(size + 1);
        if (!text.read(reinterpret_cast<char *>(row.data() + 1), size * sizeof(Id)) ||
            row.back())
            throw std::runtime_error("Truncated book");
        for (Id j = 1; j < size; ++j) {
            Id w = row[j];
            if (w >= lookup.size() || !lookup[w])
                continue;
            auto &profile = *lookup[w];
            ++profile.n;
            profile.side[0][row[j - 1]].add(cut[b - 1] + j - 1, b);
            profile.side[1][row[j + 1]].add(cut[b - 1] + j - 1, b);
        }
    }
    std::ofstream out(argv[4], std::ios::binary);
    for (Id i = 0; i < centers.size(); ++i) {
        auto &[n, s] = data[i];
        write(out, {centers[i], n, Id(s[0].size()), Id(s[1].size())});
        for (auto &side : s) {
            Row words;
            for (auto &[x, _] : side)
                words.push_back(x);
            std::sort(words.begin(), words.end());
            for (Id x : words) {
                const Cell &c = side[x];
                write(out, {x, c.count, c.books, c.first});
            }
            side.clear();
        }
    }
    out.close();
    if (!out)
        throw std::runtime_error("Missing profile records");
}
