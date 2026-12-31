// Number the observed symbols. The two aligned Collections of body words are
// kept both verbatim and with positions for any word shared with the lead.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using Id = std::uint32_t;
using Code = std::size_t;
using Text = std::string_view;

constexpr Id MIN_CUE = 128, MIN_BODY = 4;
constexpr Id UNKNOWN = 0, BASE = 4;
constexpr Id BODY_COLUMNS = 4;
using Parts = std::vector<Text>;

Parts split(Text s, char delim) {
    Parts r;
    if (s.empty()) return r;
    for (;;) {
        auto p = s.find(delim);
        r.push_back(s.substr(0, p));
        if (p == Text::npos) return r;
        s.remove_prefix(p + 1);
    }
}

bool letters(Text s) {
    return std::all_of(s.begin(), s.end(), [](unsigned char c) {
        return ('a' <= c && c <= 'z') || ('A' <= c && c <= 'Z');
    });
}

template <class Use>
void each_cue(const Parts& lead, Use use) {
    for (Code i = 1; i < lead.size(); ++i)
        if (letters(lead[i - 1]) && letters(lead[i]))
            use(std::string(lead[i - 1]) + " " + std::string(lead[i]));
}

struct Span {
    Id first;
    Id stop;
    bool end;
};

using Spans = std::vector<Span>;

Spans intervals(const std::string& target) {
    std::ifstream in(target + "/limits", std::ios::binary);
    Spans result;
    std::array<unsigned char, 3> row;
    while (in.read(reinterpret_cast<char*>(row.data()), row.size())) {
        if (row[0] > row[1] || row[1] > 32 || row[2] > 1)
            throw std::runtime_error("invalid markers");
        result.push_back({row[0], row[1], bool(row[2])});
    }
    if (!in.eof() || in.gcount() || result.empty()) throw std::runtime_error("missing markers");
    return result;
}

std::array<std::string, BODY_COLUMNS> body(const Parts& lead, Span span, Text start) {
    auto words = split(start, ' ');
    if (words.size() < 3) throw std::runtime_error("short follower");
    std::string plain, moved, one;
    for (Id i = 0; i < 3; ++i) {
        auto w = words[i];
        auto stop = lead.begin() + span.stop;
        auto hit = std::find(lead.begin() + span.first, stop, w);
        if (i) {
            plain += " ";
            moved += " ";
        }
        plain += w;
        if (hit == stop) {
            moved += "=";
            moved += w;
        } else {
            moved += "@";
            moved += std::to_string(hit - (span.end ? stop : lead.begin()));
        }
        if (!i) one = moved;
    }
    return {std::string(words[0]), plain, one, moved};
}

struct Entry {
    Id id = UNKNOWN;
    Id count = 0;
    Id last = 0;

    void record(Id origin) {
        if (origin != last) {
            ++count;
            last = origin;
        }
    }
};

struct Inventory {
    std::unordered_map<std::string, Entry> seen;

    Id find(const std::string& s) const {
        auto it = seen.find(s);
        return it == seen.end() ? UNKNOWN : it->second.id;
    }

    void number(const std::string& path, Id minimum) {
        std::vector<std::pair<Id, std::string>> order;
        for (const auto& [s, r] : seen)
            if (r.count >= minimum) order.emplace_back(r.count, s);
        std::sort(order.begin(), order.end(), [](const auto& a, const auto& b) {
            return a.first != b.first ? a.first > b.first : a.second < b.second;
        });
        Id id = BASE;
        std::ofstream out(path);
        for (const auto& [n, s] : order) {
            seen.at(s).id = id;
            out << id++ << '\t' << n << '\t' << s << '\n';
        }
        out.close();
        if (!out) throw std::runtime_error("failed writing inventory");
        std::cout << path << " " << order.size() << "\n" << std::flush;
    }
};

struct Alphabet {
    Inventory headings, cues;
    std::array<Inventory, BODY_COLUMNS> bodies;
};

template <class Action>
void read(const std::string& path, const Spans& spans, Action visit) {
    std::ifstream rows(path + "/pairs.tsv");
    std::string line;
    Id doc = 0;
    while (std::getline(rows, line)) {
        auto fields = split(line, '\t');
        if (fields.size() % 3 != 2) throw std::runtime_error("bad record");
        auto lead = split(fields[1], ' ');
        Span span{0, static_cast<Id>(lead.size()), false};
        if (!spans.empty()) span = spans.at(doc);
        if (span.stop > lead.size()) throw std::runtime_error("invalid span");
        visit(++doc, lead, span, fields);
    }
    if (!rows.eof() || !doc || (!spans.empty() && spans.size() != doc))
        throw std::runtime_error("missing records");
}

// All retained counts are exact. Hash collisions here can only increase work
// in the second pass. An ID is allocated to a complete spelling once verified.
std::unordered_set<Code> shortlist(const std::string& folder, const Spans& spans, Id pages, Id pairs) {
    std::vector<Code> hashes;
    hashes.reserve(static_cast<Code>(pages) * 32 + static_cast<Code>(pairs) * BODY_COLUMNS);
    auto add = [&](const std::string& s) { hashes.push_back(std::hash<std::string>{}(s)); };
    read(folder, spans, [&](Id, const Parts& lead, Span span, const Parts& row) {
        each_cue(lead, add);
        for (Code j = 4; j < row.size(); j += 3)
            for (const auto& s : body(lead, span, row[j])) add(s);
    });
    std::sort(hashes.begin(), hashes.end());
    std::unordered_set<Code> result;
    for (Code i = 0, j; i < hashes.size(); i = j) {
        j = i + 1;
        while (j < hashes.size() && hashes[i] == hashes[j]) ++j;
        if (j - i >= std::min(MIN_CUE, MIN_BODY)) result.insert(hashes[i]);
    }
    std::cout << hashes.size() << " positions, " << result.size() << " possible repeats\n" << std::flush;
    return result;
}

void populate(Alphabet& a, const std::string& folder, const Spans& spans, const std::string& target) {
    std::ifstream masses(folder + "/mass.tsv"), input(folder + "/pairs.tsv");
    std::string line;
    while (std::getline(masses, line)) {
        auto r = split(line, '\t');
        if (r.size() != 7) throw std::runtime_error("bad mass");
        Id count = std::stoul(std::string(r[6]));
        if (count >= 32 && std::count(r[0].begin(), r[0].end(), ' ') < 6)
            a.headings.seen[std::string(r[0])].count = count;
    }
    if (!masses.eof()) throw std::runtime_error("missing masses");
    Id pages = 0, pairs = 0;
    while (std::getline(input, line)) {
        ++pages;
        pairs += (std::count(line.begin(), line.end(), '\t') - 1) / 3;
    }
    if (!input.eof() || !pages) throw std::runtime_error("missing pairs");
    auto wanted = shortlist(folder, spans, pages, pairs);
    auto repeated = [&](const std::string& s) {
        return wanted.contains(std::hash<std::string>{}(s));
    };
    Id pair = 0;
    read(folder, spans, [&](Id doc, const Parts& lead, Span span, const Parts& row) {
        each_cue(lead, [&](const std::string& s) {
            if (repeated(s)) a.cues.seen[s].record(doc);
        });
        for (Code j = 4; j < row.size(); j += 3) {
            ++pair;
            auto forms = body(lead, span, row[j]);
            for (Id k = 0; k < BODY_COLUMNS; ++k)
                if (repeated(forms[k])) a.bodies[k].seen[forms[k]].record(pair);
        }
    });
    a.headings.number(target + "/heads.tsv", 1);
    a.cues.number(target + "/cues.tsv", MIN_CUE);
    for (Id k = 0; k < BODY_COLUMNS; ++k)
        a.bodies[k].number(target + "/body" + std::to_string(k) + ".tsv", MIN_BODY);
}

void encode(const Alphabet& a, const std::string& folder, const Spans& spans, const std::string& target) {
    std::ofstream out(target + "/observed", std::ios::binary);
    std::vector<Id> record;
    Id total = 0;
    read(folder, spans, [&](Id, const Parts& lead, Span span, const Parts& row) {
        record.clear();
        each_cue(lead, [&](const std::string& s) {
            Id code = a.cues.find(s);
            if (code) record.push_back(code);
        });
        std::sort(record.begin(), record.end());
        record.erase(std::unique(record.begin(), record.end()), record.end());
        total += record.size();
        std::array<Id, 2> header = {static_cast<Id>(record.size()), static_cast<Id>(row.size() / 3)};
        out.write(reinterpret_cast<const char*>(header.data()), sizeof(header));
        for (Code j = 4; j < row.size(); j += 3) {
            record.push_back(a.headings.find(std::string(row[j - 1])));
            auto forms = body(lead, span, row[j]);
            for (Id k = 0; k < BODY_COLUMNS; ++k)
                record.push_back(a.bodies[k].find(forms[k]));
        }
        out.write(reinterpret_cast<const char*>(record.data()), record.size() * sizeof(Id));
    });
    out.close();
    if (!out) throw std::runtime_error("incomplete observations");
    std::cout << total << " lead origins\n";
}

int main(int argc, char** argv) {
    if (argc != 2 && argc != 3) {
        std::cerr << "encode <source directory> [directory with alternative origins]\n";
        return 1;
    }
    Alphabet a;
    auto spans = argc == 3 ? intervals(argv[2]) : Spans{};
    populate(a, argv[1], spans, argv[argc-1]);
    encode(a, argv[1], spans, argv[argc-1]);
}
