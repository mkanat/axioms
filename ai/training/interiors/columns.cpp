// Count signed occurrences relative to the 127 busiest origins and row edges.
// The position index stores one zero on each row boundary.
#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <utility>
#include <vector>

using Id = std::uint32_t;
using Path = std::filesystem::path;
constexpr Id width = 128;
constexpr Id missing = std::numeric_limits<Id>::max();
constexpr Id minimum = 64;
using Counts = std::array<Id, width * 2>;
using Bars = std::array<std::uint64_t, width * 2>;

std::vector<Id> read_counts(const Path& path) {
    auto bytes = std::filesystem::file_size(path);
    if (bytes % sizeof(Id)) throw std::runtime_error("incomplete counts");
    std::vector<Id> cumulative(bytes / sizeof(Id));
    std::ifstream in(path, std::ios::binary);
    if (!in.read(reinterpret_cast<char*>(cumulative.data()), bytes))
        throw std::runtime_error("failed to read counts");
    if (cumulative.size() <= width || cumulative.at(0) || cumulative.at(1) ||
        !std::is_sorted(cumulative.begin(), cumulative.end()))
        throw std::runtime_error("unexpected counts");
    for (std::size_t i = 0; i + 1 < cumulative.size(); ++i)
        cumulative[i] = cumulative[i + 1] - cumulative[i];
    cumulative.pop_back();
    return cumulative;
}

std::vector<Id> columns(const std::vector<Id>& counts) {
    std::vector<Id> order(counts.size());
    std::iota(order.begin(), order.end(), 0);
    std::partial_sort(order.begin() + 1, order.begin() + width, order.end(),
                      [&](Id x, Id y) {
                          if (counts[x] == counts[y]) return x < y;
                          return counts[x] > counts[y];
                      });
    std::vector<Id> positions(counts.size(), missing);
    for (Id i = 0; i < width; ++i) positions[order[i]] = i;
    return positions;
}

void collect(const Path& path, const std::vector<Id>& columns,
             const std::vector<Id>& index, std::vector<Counts>& rows) {
    std::ifstream stream(path, std::ios::binary);
    if (!stream) throw std::runtime_error("cannot open text");
    Id before = 0, word = 0;
    std::vector<Id> block(1u << 20);
    while (stream) {
        stream.read(reinterpret_cast<char*>(block.data()), sizeof(Id) * block.size());
        if (stream.gcount() % sizeof(Id)) throw std::runtime_error("incomplete text");
        auto n = stream.gcount() / sizeof(Id);
        for (std::size_t i = 0; i < n; ++i) {
            Id after = block[i];
            if (after >= columns.size()) throw std::runtime_error("invalid Mass");
            if (index[word] != missing) {
                Counts& row = rows[index[word]];
                if (columns[before] != missing) ++row[columns[before]];
                if (columns[after] != missing) ++row[width + columns[after]];
            }
            before = word;
            word = after;
        }
    }
    if (!stream.eof() || word != 0) throw std::runtime_error("incomplete index");
}

// Store a share rounded to the nearest 64th as low bits set to one.
// Counting the common bits sums the smaller of two shares in each column.
void write(const Path& path, const std::vector<Id>& counts,
           const std::vector<Id>& index, const std::vector<Counts>& rows) {
    std::ofstream masks(path / "bars", std::ios::binary);
    std::ofstream ids(path / "mapping", std::ios::binary);
    ids.write(reinterpret_cast<const char*>(index.data()), sizeof(Id) * index.size());
    for (std::size_t i = 0; i < counts.size(); ++i) {
        if (index[i] == missing) continue;
        Bars bars{};
        for (Id j = 0; j < width * 2; ++j) {
            auto value = (64ULL * rows[index[i]][j] + counts[i] / 2) / counts[i];
            if (value > 64) throw std::runtime_error("count exceeds all occurrences");
            bars[j] = value == 64 ? ~0ULL : (1ULL << value) - 1;
        }
        masks.write(reinterpret_cast<const char*>(bars.data()), sizeof(bars));
    }
    ids.close();
    masks.close();
    if (!ids || !masks) throw std::runtime_error("failed output");
}

int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "columns <position index> <output directory>\n";
        return 1;
    }
    Path path(argv[1]), out(argv[2]);
    auto counts = read_counts(path / "counts");
    auto origins = columns(counts);
    std::vector<Id> index(counts.size(), missing);
    Id total = 0;
    for (std::size_t i = 0; i < counts.size(); ++i)
        if (counts[i] >= minimum) index[i] = total++;
    std::cout << total << " Masses with at least " << minimum << " observations\n";
    std::vector<Counts> rows(total);
    collect(path / "text", origins, index, rows);
    std::filesystem::create_directories(out);
    write(out, counts, index, rows);
}
