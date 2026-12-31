// Collect exactly the strongest training witnesses for each visible query.
// The input has only origin IDs and a flag allowing nonalphabetic targets.
// See run.py for book cutoffs and the history used at prediction time.

#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <unordered_map>
#include <vector>

using Id = std::uint32_t;
using Path = std::filesystem::path;
using Frame = std::array<Id, 4>; // A L _ R B
using Table = std::vector<Id>;
using Mask = std::uint16_t;

struct Hash {
    std::size_t operator()(const Frame &key) const {
        std::size_t value = 0;
        for (auto code : key)
            value = value * 1000003 + code;
        return value;
    }
};

// A 1-bit selects A, 2 selects L, 4 selects R and 8 selects B. Require L or R.
// Order by (matching positions, matching immediate neighbors), descending.
// If two masks in one layer match the same occurrence, their union matches
// at a higher layer. Thus counts from the first occupied layer can be added.
const std::vector<std::vector<int>> layers{{15}, {7, 14}, {11, 13}, {6}, {3, 5, 10, 12}, {2, 4}};

Frame project(Frame frame, int mask) {
    for (int i = 0; i < 4; ++i)
        if (!(mask & (1 << i))) frame[i] = 0;
    return frame;
}

struct Bag {
    std::unordered_map<Id, Id> counts;
    std::streamoff offset = -1;
    std::size_t last = 0;
    int mask = 0;
    bool alpha = false;
    bool any = false;

    // Store one count table per distinct projection, shared by all users.
    std::streamoff save(std::ofstream &file) {
        if (offset < 0) {
            offset = file.tellp();
            Id n = counts.size();
            file.write(reinterpret_cast<const char *>(&n), sizeof(n));
            for (const auto &[code, count] : counts) {
                file.write(reinterpret_cast<const char *>(&code), sizeof(code));
                file.write(reinterpret_cast<const char *>(&count), sizeof(count));
            }
        }
        return offset;
    }
};

using Lookup = std::unordered_map<Frame, Bag, Hash>;

struct Query {
    Frame origins;
    bool any;
    std::vector<bool> solved;
    std::vector<Bag *> projections;

    void register_masks(Lookup &table, const std::vector<int> &layer) {
        projections.clear();
        auto it = std::find(solved.rbegin(), solved.rend(), false);
        if (it == solved.rend()) return;
        auto last = static_cast<std::size_t>(it.base() - solved.begin() - 1);
        for (auto mask : layer) {
            auto key = project(origins, mask);
            if (std::count(key.begin(), key.end(), 0) != 4 - std::popcount(unsigned(mask)))
                continue;
            auto &bag = table[key];
            bag.mask = mask;
            bag.last = std::max(bag.last, last);
            bag.any |= any;
            projections.push_back(&bag);
        }
    }

    void export_best(std::size_t step, std::size_t index, std::ofstream &keys,
                     std::ofstream &data) {
        if (solved[step]) return;
        for (auto bag : projections) {
            if (!(any ? !bag->counts.empty() : bag->alpha)) continue;
            if (!solved[step]) {
                auto mask = unsigned(bag->mask);
                keys << step << ' ' << index << ' ' << std::popcount(mask) << ' '
                     << std::popcount(mask & 6);
                solved[step] = true;
            }
            keys << ' ' << bag->save(data);
        }
        if (solved[step]) keys << '\n';
    }
};

// Check only masks for which the rarest required origin occurs here. The
// full-corpus counts choose a lookup key only. They never change a witness.
using Flags = std::vector<std::array<Mask, 4>>;

Flags flags_for(Lookup &table, const Table &totals, std::size_t step) {
    Flags flags(totals.size() - 1);
    for (auto &[key, bag] : table) {
        if (bag.last < step) {
            bag.counts.clear();
            continue;
        }
        bag.offset = -1;
        Id least = std::numeric_limits<Id>::max();
        int pos = -1;
        for (int i = 0; i < 4; ++i) {
            Id code = key[i];
            if (!code) continue;
            Id n = totals.at(code + 1) - totals.at(code);
            if (n < least) {
                least = n;
                pos = i;
            }
        }
        flags.at(key.at(pos))[pos] |= Mask(1 << bag.mask);
    }
    return flags;
}

void scan(std::ifstream &text, Id start, Id stop, const Flags &flags, Lookup &table,
          const std::vector<char> &alpha, Table *frequency) {
    constexpr Id block = 1 << 20;
    Table buffer(block + 4);
    while (start < stop) {
        auto n = std::min(block, stop - start);
        auto size = 2 + n + std::min<Id>(2, stop - start - n);
        text.seekg(std::streamoff(start - 2) * sizeof(Id));
        text.read(reinterpret_cast<char *>(buffer.data()), size * sizeof(Id));
        buffer[n + 3] = size > n + 3 ? buffer[n + 3] : 0;
        buffer[n + 2] = size > n + 2 ? buffer[n + 2] : 0;
        for (Id i = 2; i < n + 2; ++i) {
            Id word = buffer[i];
            if (frequency) ++frequency->at(word);
            Id left = buffer[i - 1], right = word ? buffer[i + 1] : 0;
            Id a = left ? buffer[i - 2] : 0;
            Id b = right ? buffer[i + 2] : 0;
            unsigned masks = flags[a][0] | flags[left][1] | flags[right][2] | flags[b][3];
            if (!masks) continue;
            Frame frame{a, left, right, b};
            while (masks) {
                int mask = std::countr_zero(masks);
                masks &= masks - 1;
                auto found = table.find(project(frame, mask));
                if (found == table.end()) continue;
                auto &bag = found->second;
                // Missing positions project to zero too. A different mask
                // sharing those zeros cannot fill this slot.
                if (bag.mask != mask || (!bag.any && !alpha[word])) continue;
                ++bag.counts[word];
                bag.alpha |= bool(alpha[word]);
            }
        }
        start += n;
    }
}

int main(int argc, char **argv) {
    if (argc != 3) return 1;
    Path index(argv[1]), work(argv[2]);
    std::ifstream text(index / "text", std::ios::binary);
    std::ifstream counts(index / "counts", std::ios::binary);
    std::ifstream letters(work / "alpha", std::ios::binary);
    std::ifstream requests(work / "requests");
    std::ofstream keys(work / "keys");
    std::ofstream data(work / "data", std::ios::binary);
    std::ofstream frequency(work / "frequency", std::ios::binary);
    for (std::ios *stream :
         std::array<std::ios *, 7>{&text, &counts, &letters, &requests, &keys, &data, &frequency})
        stream->exceptions(std::ios::badbit | std::ios::failbit);
    std::vector<char> alpha(std::filesystem::file_size(work / "alpha"));
    Table totals(alpha.size() + 1), observed(alpha.size());
    letters.read(alpha.data(), alpha.size());
    counts.read(reinterpret_cast<char *>(totals.data()), totals.size() * sizeof(Id));
    std::size_t steps, n;
    requests >> steps >> n;
    Table stops(steps);
    for (auto &stop : stops)
        requests >> stop;
    if (!steps || stops.front() < 3 || !std::ranges::is_sorted(stops) ||
        stops.back() * sizeof(Id) != std::filesystem::file_size(index / "text"))
        throw std::runtime_error("Invalid cutoffs");
    std::vector<Query> queries(n);
    for (auto &query : queries) {
        requests >> query.any;
        for (auto &code : query.origins)
            requests >> code;
        query.solved.resize(steps);
    }

    bool first = true;
    for (const auto &layer : layers) {
        Lookup table;
        for (auto &query : queries)
            query.register_masks(table, layer);
        std::cout << "Layer " << layer.front() << ", " << table.size() << " projections"
                  << std::endl;
        std::size_t last = 0;
        for (const auto &[key, bag] : table)
            last = std::max(last, bag.last);
        for (std::size_t step = 0; step < steps && (first || step <= last); ++step) {
            auto flags = flags_for(table, totals, step);
            scan(text, step ? stops[step - 1] : 2, stops[step], flags, table, alpha,
                 first ? &observed : nullptr);
            if (first)
                frequency.write(reinterpret_cast<char *>(observed.data()),
                                observed.size() * sizeof(Id));
            for (std::size_t i = 0; i < n; ++i)
                queries[i].export_best(step, i, keys, data);
            std::cout << "  Cutoff " << stops[step] << ", " << data.tellp() << " bytes"
                      << std::endl;
        }
        first = false;
    }
    for (std::size_t i = 1; i < observed.size(); ++i)
        if (observed[i] != totals[i + 1] - totals[i])
            throw std::runtime_error("Incomplete or inconsistent training index");
    keys.close();
    data.close();
    frequency.close();
}
