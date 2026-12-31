// Return all most frequent continuations of A L, or of L alone when A is
// zero. Counts are exact. Earliest witness comes first. A missing pair gives
// an empty response so the caller can reuse a cached L-only result.
#include <algorithm>
#include <cstdint>
#include <filesystem>
#include <iostream>
#include <limits>
#include <span>
#include <stdexcept>
#include <vector>

#include <fcntl.h>
#include <sys/mman.h>
#include <unistd.h>

using Id = std::uint32_t;
using Path = std::filesystem::path;

// Same read-only native layout as completion/index.py and
// long_origins/exhaustive/count.cpp.
struct Mapping {
    std::span<const Id> words;
    explicit Mapping(const Path &path) {
        auto bytes = std::filesystem::file_size(path);
        if (!bytes || bytes % sizeof(Id) || bytes / sizeof(Id) >= std::numeric_limits<Id>::max())
            throw std::runtime_error("Invalid index size");
        int fd = open(path.c_str(), O_RDONLY);
        if (fd < 0) throw std::runtime_error("Cannot open index");
        auto address = mmap(nullptr, bytes, PROT_READ, MAP_PRIVATE, fd, 0);
        close(fd);
        if (address == MAP_FAILED) throw std::runtime_error("Cannot map index");
        words = std::span(static_cast<const Id *>(address), bytes / sizeof(Id));
    }
    Mapping(const Mapping &) = delete;
    Mapping &operator=(const Mapping &) = delete;
    ~Mapping() { munmap(const_cast<Id *>(words.data()), words.size_bytes()); }
    Id operator[](std::size_t i) const { return words[i]; }
};

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    Path index(argv[1]);
    Mapping text(index / "text"), counts(index / "counts"), positions(index / "positions");
    if (positions.words.size() != counts.words.back() || text.words.back() != 0)
        throw std::runtime_error("Incomplete index");
    std::vector<Id> tally(counts.words.size() - 1), first(tally.size()), used;
    Id a, left;
    while (std::cin >> a >> left) {
        if (!left || left >= tally.size() || a >= tally.size())
            throw std::runtime_error("Invalid cue");
        auto begin = positions.words.begin() + counts[left];
        auto end = positions.words.begin() + counts[left + 1];
        if (a) {
            begin = std::lower_bound(begin, end, a,
                                     [&](Id pos, Id key) { return text[pos - 1] < key; });
            end = std::upper_bound(begin, end, a,
                                   [&](Id key, Id pos) { return key < text[pos - 1]; });
        }
        Id highest = 0;
        for (auto it = begin; it != end; ++it) {
            Id pos = *it;
            Id next = text[pos + 1]; // 0 is an explicit paragraph end
            if (!tally[next]) {
                first[next] = pos;
                used.push_back(next);
            } else {
                first[next] = std::min(first[next], pos);
            }
            highest = std::max(highest, ++tally[next]);
        }
        std::vector<Id> best;
        for (Id word : used) {
            if (tally[word] == highest) best.push_back(word);
            tally[word] = 0;
        }
        used.clear();
        std::sort(best.begin(), best.end(), [&](Id u, Id v) { return first[u] < first[v]; });
        std::cout << best.size();
        for (Id word : best)
            std::cout << ' ' << word;
        std::cout << std::endl;
    }
}
