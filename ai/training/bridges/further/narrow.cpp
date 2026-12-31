// List local frames with two to five distinct occupants. Count every Mass,
// including punctuation, before asking which two words interest us.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

using Id = std::uint32_t;
using Key = std::uint64_t;
constexpr int bits = 21;
constexpr Key size = Key{1} << bits;

std::vector<Key> triples(const char *path) {
    std::ifstream in(path, std::ios::binary | std::ios::ate);
    const auto n = in.tellg();
    if (n < 3 * std::streamoff(sizeof(Id)) || n % sizeof(Id)) {
        throw std::runtime_error("Invalid binary input");
    }
    std::vector<Id> text(n / sizeof(Id));
    in.seekg(0);
    if (!in.read(reinterpret_cast<char *>(text.data()), n) || text[0] || text[1] ||
        text.back() || *std::max_element(text.begin(), text.end()) >= size) {
        throw std::runtime_error("Expected whole rows and 21-bit Mass IDs");
    }
    std::vector<Key> keys;
    keys.reserve(text.size());
    for (std::size_t i = 2; i + 1 < text.size(); ++i) {
        if (text[i] && text[i - 1] != text[i + 1]) {
            keys.push_back((Key{text[i - 1]} << (bits * 2)) |
                           (Key{text[i + 1]} << bits) | text[i]);
        }
    }
    return keys;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        std::cerr << "narrow <index text> <output>\n";
        return 1;
    }
    auto keys = triples(argv[1]);
    std::sort(keys.begin(), keys.end());
    const auto stop = std::unique(keys.begin(), keys.end());
    std::ofstream out(argv[2], std::ios::binary);
    std::size_t count = 0;
    for (auto i = keys.begin(); i < stop;) {
        const auto frame = *i >> bits;
        auto j = i + 1;
        while (j < stop && (*j >> bits) == frame)
            ++j;
        if (2 <= j - i && j - i <= 5) {
            Id row[8] = {Id(j - i), Id(frame >> bits), Id(frame % size)};
            for (auto k = i; k < j; ++k)
                row[k - i + 3] = Id(*k % size);
            out.write(reinterpret_cast<const char *>(row), sizeof(row));
            ++count;
        }
        i = j;
    }
    out.close();
    if (!out)
        throw std::runtime_error("Incomplete output");
    std::cout << argv[1] << " shared narrow frames " << count << "\n";
}
