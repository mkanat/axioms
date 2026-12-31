// Verify the complete order of alphabetic Masses within each training paragraph.
// A rare origin restricts comparisons. Every candidate needs an exact match.
#include <algorithm>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

using Id = std::uint32_t;
using Row = std::vector<Id>;

struct Placement {
    std::size_t key, origin;
    Row words;

    bool matches(const Row &row, std::size_t pos) const {
        if (pos < origin || words.size() - origin > row.size() - pos)
            return false;
        return std::equal(words.begin(), words.end(), row.begin() + (pos - origin));
    }
};

struct Search {
    std::vector<std::vector<Placement>> waiting;
    std::vector<std::int64_t> first;
    std::int64_t paragraph = 0;

    explicit Search(const char *requests) {
        std::ifstream in(requests);
        std::size_t size;
        if (!(in >> size) || size < 2)
            throw std::runtime_error("Missing query vocabulary");
        waiting.resize(size);
        std::string line;
        std::getline(in, line);
        while (std::getline(in, line)) {
            std::istringstream reader(line);
            Placement p{first.size(), 0, {}};
            if (!(reader >> p.origin))
                throw std::runtime_error("No origin");
            Id w;
            while (reader >> w) {
                if (w < 2 || w >= size)
                    throw std::runtime_error("Bad query ID");
                p.words.push_back(w);
            }
            if (!reader.eof() || p.origin >= p.words.size())
                throw std::runtime_error("Invalid query");
            waiting[p.words[p.origin]].push_back(std::move(p));
            first.push_back(-1);
        }
        if (!in.eof())
            throw std::runtime_error("Short read");
    }

    void observe(const Row &row) {
        for (std::size_t pos = 0; pos < row.size(); ++pos) {
            auto &pending = waiting[row[pos]];
            for (std::size_t j = 0; j < pending.size();) {
                if (!pending[j].matches(row, pos)) {
                    ++j;
                    continue;
                }
                first[pending[j].key] = paragraph;
                // All subsequent hits would give the same or a later paragraph.
                if (j + 1 < pending.size())
                    pending[j] = std::move(pending.back());
                pending.pop_back();
            }
        }
        ++paragraph;
    }

    void scan(const char *path, const char *codes, std::int64_t stop) {
        std::ifstream mapping(codes, std::ios::binary);
        auto bytes = std::filesystem::file_size(codes);
        Row ids(bytes / sizeof(Id));
        if (!bytes || bytes % sizeof(Id) ||
            !mapping.read(reinterpret_cast<char *>(ids.data()), bytes) ||
            *std::max_element(ids.begin(), ids.end()) >= waiting.size())
            throw std::runtime_error("Invalid shard vocabulary");

        std::ifstream text(path, std::ios::binary);
        Id pad[2];
        if (!text.read(reinterpret_cast<char *>(pad), sizeof(pad)) || pad[0] || pad[1])
            throw std::runtime_error("Missing leading boundaries");
        Row block(1 << 18), row;
        while (text.read(reinterpret_cast<char *>(block.data()), block.size() * sizeof(Id))
               || text.gcount()) {
            if (text.gcount() % sizeof(Id))
                throw std::runtime_error("Incomplete token");
            auto n = text.gcount() / sizeof(Id);
            for (std::size_t i = 0; i < n; ++i) {
                Id x = block[i];
                if (!x) {
                    observe(row);
                    row.clear();
                } else {
                    if (x >= ids.size())
                        throw std::runtime_error("Unknown local ID");
                    // Nonalphabetic tokens map to 0. Other unqueried words
                    // map to 1 and therefore still interrupt exact matches.
                    if (ids[x])
                        row.push_back(ids[x]);
                }
            }
        }
        if (!text.eof() || !row.empty() || paragraph != stop)
            throw std::runtime_error("Paragraph count mismatch");
        std::cerr << "Checked through row " << paragraph - 1 << '\n';
    }
};

int main(int argc, char **argv) {
    if (argc < 5 || (argc - 2) % 3)
        throw std::runtime_error("Need queries and lists of text, codes, stop");
    Search search(argv[1]);
    for (int i = 2; i < argc; i += 3)
        search.scan(argv[i], argv[i + 1], std::stoll(argv[i + 2]));
    for (auto row : search.first)
        std::cout << row << '\n';
    std::cout.flush();
    return !std::cout;
}
