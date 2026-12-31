// Read every nonlead line, keeping exact repeated spellings at any length.
// The first pass discards spellings too rare to matter. Hash collisions only
// enlarge the pool for the second pass, which uses full strings throughout.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

using Id = std::uint32_t;
using Code = std::size_t;

constexpr Id SHORT = 6;
constexpr Id LONG = 20;
constexpr Id LEAD = 32;
constexpr Id BODY = 6;
constexpr Id MINIMUM = 32;

Id token_count(const std::string& line) {
    return line.empty() ? 0 : 1 + std::count(line.begin(), line.end(), ' ');
}

std::string prefix(const std::string& line, Id width) {
    Code pos = 0;
    while (width--) {
        pos = line.find(' ', pos);
        if (pos == std::string::npos) return line;
        ++pos;
    }
    return line.substr(0, pos - 1);
}

std::unordered_set<Code> candidates(const std::string& source) {
    std::ifstream pages(source + ".pages"), text(source + ".txt");
    std::string line;
    Id end = 0, start, stop;
    std::uint64_t id;
    while (pages >> id >> start >> stop) {
        if (start != end || stop <= start) throw std::runtime_error("broken page");
        std::getline(pages, line);
        end = stop;
    }
    if (!end || !pages.eof()) throw std::runtime_error("missing pages");
    std::vector<Code> hashes;
    hashes.reserve(end);
    while (std::getline(text, line))
        hashes.push_back(std::hash<std::string>{}(line));
    if (!text.eof() || hashes.size() != end) throw std::runtime_error("wrong length");
    std::sort(hashes.begin(), hashes.end());
    std::unordered_set<Code> wanted;
    for (Code i = 0, j; i < hashes.size(); i = j) {
        j = i + 1;
        while (j < hashes.size() && hashes[i] == hashes[j]) ++j;
        if (j - i >= MINIMUM) wanted.insert(hashes[i]);
    }
    std::cout << end << " paragraphs, " << wanted.size() << " possible repeats\n" << std::flush;
    return wanted;
}

struct Mark {
    Id documents = 0;
    Id last = 0;

    void found(Id doc) {
        if (doc != last) ++documents;
        last = doc;
    }
};

struct Record {
    Id positions = 0;
    Id after_long = 0;
    Id before_long = 0;
    Mark seen;
    Mark after;
    Mark before;

    void observe(Id doc, bool left, bool right) {
        ++positions;
        seen.found(doc);
        if (left) {
            ++after_long;
            after.found(doc);
        }
        if (right) {
            ++before_long;
            before.found(doc);
        }
    }
};

int main(int argc, char** argv) {
    if (argc != 3) {
        std::cerr << "collect <input without extension> <output directory>\n";
        return 1;
    }
    auto wanted = candidates(argv[1]);
    std::string source = argv[1], dest = argv[2];
    std::ifstream pages(source + ".pages"), text(source + ".txt");
    std::ofstream spells(dest + "/mass.tsv"), rows(dest + "/pairs.tsv");
    std::map<std::string, Record> table;
    std::vector<std::string> lines;
    std::vector<Id> lengths;
    std::string line;
    Id doc = 0, hits = 0, first = 0, start, stop;
    std::uint64_t id;
    while (pages >> id >> start >> stop) {
        std::getline(pages, line);
        ++doc;
        if (first != start || stop <= start) throw std::runtime_error("changed offsets");
        first = stop;
        auto n = stop - start;
        lines.resize(n);
        lengths.resize(n + 1);
        for (Id i = 0; i < n; ++i) {
            if (!std::getline(text, lines[i])) throw std::runtime_error("missing text");
            lengths[i] = token_count(lines[i]);
        }
        lengths[n] = 0;
        rows << id << '\t' << prefix(lines[0], LEAD);
        for (Id i = 1; i < n; ++i) {
            bool left = lengths[i - 1] >= LONG;
            bool right = lengths[i + 1] >= LONG;
            if (!lengths[i]) continue;
            const auto& word = lines[i];
            if (wanted.contains(std::hash<std::string>{}(word)))
                table[word].observe(doc, left, right);
            if (lengths[i] <= SHORT && right) {
                ++hits;
                rows << '\t' << i << '\t' << word << '\t' << prefix(lines[i + 1], BODY);
            }
        }
        rows << '\n';
    }
    if (!pages.eof() || std::getline(text, line)) throw std::runtime_error("changed input");
    Id retained = 0;
    for (const auto& [word, r] : table) {
        if (r.seen.documents < MINIMUM) continue;
        ++retained;
        spells << word << '\t' << r.positions << '\t' << r.after_long << '\t'
               << r.before_long << '\t' << r.seen.documents << '\t' << r.after.documents
               << '\t' << r.before.documents << '\n';
    }
    rows.close();
    spells.close();
    if (!rows || !spells) throw std::runtime_error("incomplete files");
    std::cout << doc << " pages, " << retained << " repeated lines, " << hits << " pairs\n";
}
