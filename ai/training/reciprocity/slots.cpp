// Stream paragraph-bounded slots. Keep a frame's first five distinct occupants
// and retire it at the sixth, recording when each observation first applies.
#include <algorithm>
#include <array>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <set>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using Id = std::uint32_t;
using Key = std::uint64_t;
using Step = std::uint8_t;
using Path = std::filesystem::path;
constexpr Step Never = 255;
constexpr int ShardBits = 7, CacheBits = 19;
constexpr int Shards = 1 << ShardBits;

Key join(Id x, Id y) { return (Key(x) << 32) | y; }

struct Occupant {
    Id id = 0;
    std::uint16_t book = 0;
    Step first = 0, second_book = Never;
};

struct Frame {
    Occupant slots[5];
    Step end = Never;

    bool observe(Occupant now) {
        if (end != Never) return false;
        for (auto& old : slots) {
            if (!old.id) {
                old = now;
                return true;
            }
            if (old.id == now.id) {
                if (old.book == now.book || old.second_book != Never) return false;
                old.second_book = now.first;
                return true;
            }
        }
        end = now.first;
        return true;
    }
};

struct Record {
    Key origins;
    Occupant word;
};
// A pair witnesses this frame for [first,end), and uses different books
// for [separate,end). Each interval is in units of complete checkpoints.
struct Hit {
    Id pair, left, right;
    Step first, separate, end, pad;
};
static_assert(sizeof(Hit) == 16);
using Pairs = std::unordered_map<Key, Id>;

void emit(std::ofstream& out, Key key, const Frame& row, const Pairs& pairs) {
    for (const auto& x : row.slots) {
        if (!x.id) break;
        for (const auto& y : row.slots) {
            if (!y.id || y.id == x.id) break;
            Step first = std::max(x.first, y.first);
            if (first >= row.end) continue;
            auto p = pairs.find(join(std::min(x.id, y.id), std::max(x.id, y.id)));
            if (p == pairs.end()) continue;
            Step separate =
                x.book != y.book ? first : std::max(first, std::min(x.second_book, y.second_book));
            Hit hit{p->second, Id(key >> 32), Id(key), first, separate, row.end, 0};
            out.write(reinterpret_cast<const char*>(&hit), sizeof(hit));
        }
    }
}

struct Count {
    Id uses = 0, books = 0, last = 0;
};
struct Cache {
    Key key = 0;
    Frame row;
};

void partition(const Path& source, const Path& root, const std::set<Id>& words,
               const std::vector<Id>& ends, const std::vector<Id>& limits) {
    std::ifstream input(source, std::ios::binary);
    input.exceptions(std::ios::badbit);
    std::ofstream counts(root / "counts");
    counts.exceptions(std::ios::failbit | std::ios::badbit);
    std::array<std::ofstream, Shards> parts;
    for (int i = 0; i < Shards; ++i) {
        parts[i].exceptions(std::ios::failbit | std::ios::badbit);
        parts[i].open(root / std::to_string(i), std::ios::binary);
    }
    std::vector<Count> freq(*words.rbegin() + 1);
    std::vector<Cache> cache(1 << CacheBits);
    std::vector<Id> block(1 << 20);
    Id total = 0, left = 0, middle = 0;
    std::uint16_t book = 0;
    Step stage = 0;
    while (stage < limits.size()) {
        input.read(reinterpret_cast<char*>(block.data()), block.size() * sizeof(Id));
        if (!input.gcount()) throw std::runtime_error("Unexpected end of token stream");
        for (std::size_t i = 0; i < input.gcount() / sizeof(Id); ++i) {
            Id right = block[i];
            if (!right) {
                left = middle = 0;
                while (stage < limits.size() && total >= limits[stage]) {
                    counts << total << " " << book + 1 << " " << words.size() << "\n";
                    for (Id w : words)
                        counts << w << " " << freq[w].uses << " " << freq[w].books << "\n";
                    std::cout << total << " tokens, " << book + 1
                              << (book ? " documents" : " document") << std::endl;
                    ++stage;
                }
                if (stage == limits.size()) break;
                continue;
            }
            if (total == ends.at(book)) ++book;
            ++total;
            if (right < freq.size()) {
                auto& f = freq[right];
                if (!f.uses || f.last != book) ++f.books;
                ++f.uses;
                f.last = book;
            }
            if (left && left != right) {
                Key key = join(left, right);
                Key hash = key * 11400714819323198485ull;
                // This small cache suppresses repeats. Eviction only causes
                // redundant records, which the exact second pass handles.
                auto& slot = cache[hash >> (64 - CacheBits)];
                if (slot.key != key) slot = Cache{key, {}};
                Record record{key, {middle, book, stage}};
                if (slot.row.observe(record.word))
                    parts[hash >> (64 - ShardBits)].write(reinterpret_cast<const char*>(&record),
                                                          sizeof(record));
            }
            left = middle;
            middle = right;
        }
    }
    for (auto& part : parts) part.close();
    counts.close();
}

int main(int argc, char** argv) {
    if (argc != 3) return 1;
    Path root(argv[2]);
    // The Python driver always supplies a fresh temporary directory.
    for (int i = 0; i < Shards; ++i)
        if (std::filesystem::exists(root / std::to_string(i))) return 1;
    if (std::filesystem::exists(root / "counts") || std::filesystem::exists(root / "hits"))
        return 1;
    std::size_t stages, books;
    if (!(std::cin >> stages >> books) || !stages || stages >= Never || !books || books > 65535)
        return 1;
    std::vector<Id> limits(stages), ends(books);
    for (auto& n : limits) std::cin >> n;
    for (auto& n : ends) std::cin >> n;
    std::set<Id> words;
    Pairs pairs;
    Id n, a, b;
    while (std::cin >> n >> a >> b) {
        pairs[join(std::min(a, b), std::max(a, b))] = n;
        words.insert(a);
        words.insert(b);
    }
    if (words.empty() || limits.back() > ends.back()) return 1;
    partition(argv[1], root, words, ends, limits);
    std::ofstream hits(root / "hits", std::ios::binary);
    hits.exceptions(std::ios::failbit | std::ios::badbit);
    for (int i = 0; i < Shards; ++i) {
        auto path = root / std::to_string(i);
        std::ifstream file(path, std::ios::binary);
        std::unordered_map<Key, Frame> rows;
        Record record{};
        while (file.read(reinterpret_cast<char*>(&record), sizeof(record))) {
            rows[record.origins].observe(record.word);
            if (rows.size() > 16000000) throw std::runtime_error("Shard too large");
        }
        if (!file.eof() || file.gcount()) throw std::runtime_error("Invalid shard");
        for (const auto& [key, row] : rows) emit(hits, key, row, pairs);
        file.close();
        std::filesystem::remove(path);
        if ((i + 1) % 16 == 0) std::cout << i + 1 << " of " << Shards << " shards" << std::endl;
    }
    hits.close();
}
