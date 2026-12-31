// Collect both signs independently for a fixed list of Masses. Never read the
// later books in this pass. Binary words have the local position index format.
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

struct Occurrence {
    Id count = 0;
    Id documents = 0;
    Id first = 0;
    Id last_book = 0;

    void add(Id p, Id book) {
        if (!count) first = p;
        if (!count || last_book != book) ++documents;
        ++count;
        last_book = book;
    }
};
using Cells = std::unordered_map<Id, Occurrence>;

struct Profile {
    Id total = 0;
    std::array<Cells, 2> signed_counts;
};

Table numbers(const std::string& filename) {
    std::ifstream stream(filename);
    Table result;
    Id value;
    while (stream >> value) result.push_back(value);
    if (!stream.eof() || result.empty() || !std::is_sorted(result.begin(), result.end()) ||
        std::adjacent_find(result.begin(), result.end()) != result.end())
        throw std::runtime_error("expected increasing IDs in " + filename);
    return result;
}

Table text(const std::string& filename, Id end) {
    std::ifstream stream(filename, std::ios::binary);
    Table t(end);
    if (!stream.read(reinterpret_cast<char*>(t.data()), end * sizeof(Id)) ||
        end < 3 || t[0] || t[1] || t.back())
        throw std::runtime_error("expected whole rows");
    return t;
}

void record(std::ofstream& stream, Id x, Id n, Id k, Id p) {
    std::array<Id, 4> data{x, n, k, p};
    stream.write(reinterpret_cast<const char*>(data.data()), sizeof(Id) * data.size());
}

int main(int argc, char** argv) {
    if (argc != 5) {
        std::cerr << "neighbors <text> <centers> <document starts including end> <output>\n";
        return 1;
    }
    auto centers = numbers(argv[2]);
    auto starts = numbers(argv[3]);
    if (centers.front() == 0 || starts.front() != 2 || starts.size() < 2)
        throw std::runtime_error("invalid origins or document boundaries");
    auto t = text(argv[1], starts.back());
    Table slots(centers.back() + 1);
    std::vector<Profile> profiles(centers.size() + 1);
    for (Id i = 0; i < centers.size(); ++i) slots.at(centers[i]) = i + 1;
    for (Id b = 0; b + 1 < starts.size(); ++b) {
        Id stop = starts[b + 1];
        if (t[stop - 1]) throw std::runtime_error("incomplete document");
        for (Id p = starts[b]; p + 1 < stop; ++p) {
            if (t[p] >= slots.size() || !slots[t[p]]) continue;
            auto& r = profiles[slots[t[p]]];
            ++r.total;
            r.signed_counts[0][t[p-1]].add(p, b);
            r.signed_counts[1][t[p+1]].add(p, b);
        }
    }
    std::ofstream out(argv[4], std::ios::binary);
    std::size_t cells = 0;
    for (Id x : centers) {
        auto& r = profiles[slots[x]];
        record(out, x, r.total, r.signed_counts[0].size(), r.signed_counts[1].size());
        for (auto& side : r.signed_counts) {
            std::map<Id, Occurrence> ordered(side.begin(), side.end());
            for (auto [y, o] : ordered) record(out, y, o.count, o.documents, o.first);
            cells += ordered.size();
            side.clear();
        }
    }
    out.close();
    if (!out) throw std::runtime_error("failed write");
    std::cout << centers.size() << " Masses, " << cells << " cells\n";
}
