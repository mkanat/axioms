// Optional external position sort for the large PG-19 index.
// The final file matches index.py byte for byte. Each pass buckets positions
// by the Mass at that position, retaining the order of the preceding Masses.
#include <algorithm>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

using Id = std::uint32_t;
using Table = std::vector<Id>;
using Path = std::filesystem::path;

Table read_table(const Path& path) {
    auto bytes = std::filesystem::file_size(path);
    if (bytes % sizeof(Id) || bytes / sizeof(Id) > std::numeric_limits<Id>::max()) {
        throw std::runtime_error("Invalid table size");
    }
    Table values(bytes / sizeof(Id));
    if (!std::ifstream(path, std::ios::binary).read(
            reinterpret_cast<char*>(values.data()), bytes)) {
        throw std::runtime_error("Cannot read table");
    }
    return values;
}

void write_table(const Path& path, const Table& values) {
    std::ofstream file(path, std::ios::binary);
    file.exceptions(std::ios::badbit | std::ios::failbit);
    file.write(reinterpret_cast<const char*>(values.data()), values.size() * sizeof(Id));
    file.close();
}

int main(int argc, char** argv) {
    if (argc != 2) return 1;
    Path root(argv[1]);
    const auto counts = read_table(root / "counts");
    const auto text = read_table(root / "text");
    if (counts.size() < 2 || text.size() < 2 || text.back() != 0) return 1;
    Table order(counts.back());
    Path positions = root / "positions";
    for (int depth = 0; depth < 3; ++depth) {
        Table next = counts;
        auto append = [&](Id i) {
            Id word = text.at(i);
            if (word) order.at(next.at(word)++) = i;
        };
        if (depth == 0) {
            for (Id i = 0; i < text.size(); ++i) append(i);
        } else {
            // Row starts precede all other positions in each bucket. They
            // have no predecessor and hence will never be emitted below.
            for (Id i = 1; i < text.size(); ++i) {
                if (text[i - 1] == 0) append(i);
            }
            // Read the prior pass in chunks to avoid a third corpus-size array.
            std::ifstream input(positions, std::ios::binary);
            input.exceptions(std::ios::badbit | std::ios::failbit);
            Table block(1 << 20);
            for (std::size_t left = order.size(); left;) {
                auto n = std::min(left, block.size());
                input.read(reinterpret_cast<char*>(block.data()), n * sizeof(Id));
                for (std::size_t j = 0; j < n; ++j) append(block[j] + 1);
                left -= n;
            }
        }
        for (std::size_t i = 1; i + 1 < counts.size(); ++i) {
            if (next[i] != counts[i + 1]) throw std::runtime_error("Invalid bucket");
        }
        write_table(positions, order);
        std::cout << "Indexed " << depth + 1 << " positions" << std::endl;
    }
}
