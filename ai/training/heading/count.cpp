// Summarize the observed column at each origin and lead Collection. Preserve
// the number of observations with no available answer in every denominator.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using Id = std::uint32_t;
using Wide = std::uint64_t;
using Body = std::array<Id, 4>;
using Pair = std::pair<Id, Id>;

constexpr Id EMPTY = 0, END = 1, START = 2, LATER = 3, FIRST = 4;
constexpr Id MINIMUM = 4;
constexpr Id MAX_ORDINAL = 8;
constexpr Id DIRECT = 0, RETURN = 1, POSITION = 2;

struct Section {
    Id heading;
    Body body;
};

struct First {
    Id start;
    Id stop;
};

struct Occurrence {
    First lead;
    Id previous;
    Section next;
};

struct Source {
    std::vector<Id> cues;
    std::vector<Occurrence> records;
    std::map<Pair, std::vector<Id>> points;

    void append(std::ifstream& in, Id m, Id n) {
        Id offset = cues.size();
        cues.resize(offset + m);
        if (m) in.read(reinterpret_cast<char*>(&cues[offset]), sizeof(Id) * m);
        std::vector<Section> page(n + 1);
        if (n) in.read(reinterpret_cast<char*>(page.data()), n * sizeof(Section));
        if (!in) throw std::runtime_error("bad observation");
        page[n] = {END, {}};
        std::set<Id> seen;
        for (Id k = 0; k <= n; ++k) {
            Id i = records.size();
            records.push_back({{offset, offset + m}, k > 1 ? page[k-2].heading : EMPTY, page[k]});
            points[{DIRECT, k ? LATER : START}].push_back(i);
            if (k) points[{POSITION, std::min(k, MAX_ORDINAL)}].push_back(i);
            Id h = page[k].heading;
            if (h >= FIRST && seen.insert(h).second) {
                // The very same first occurrence licenses its own body and
                // the heading on its right. Repetitions add no votes here.
                points[{RETURN, h}].push_back(i);
                points[{DIRECT, h}].push_back(i + 1);
            }
        }
    }

    void load(const std::string& root) {
        std::ifstream in(root + "/observed", std::ios::binary);
        std::array<Id, 2> header;
        Wide n = 0, m = 0;
        while (in.read(reinterpret_cast<char*>(header.data()), sizeof(header))) {
            m += header[0];
            n += header[1] + 1;
            in.seekg((header[0] + 5 * header[1]) * sizeof(Id), std::ios::cur);
        }
        if (!in.eof() || !n || n >= UINT32_MAX || m >= UINT32_MAX)
            throw std::runtime_error("invalid column sizes");
        records.reserve(n);
        cues.reserve(m);
        in.clear();
        in.seekg(0);
        while (in.read(reinterpret_cast<char*>(header.data()), sizeof(header)))
            append(in, header[0], header[1]);
        if (records.size() != n || cues.size() != m || in.gcount())
            throw std::runtime_error("invalid input length");
        std::cout << n << " completions, " << m << " article cues\n" << std::flush;
    }
};

std::vector<bool> inferred(const std::string& root) {
    std::ifstream counts(root + "/mass.tsv"), phrases(root + "/heads.tsv");
    std::unordered_map<std::string, bool> recognized;
    std::string row;
    while (std::getline(counts, row)) {
        auto end = row.find('\t');
        if (end == std::string::npos) throw std::runtime_error("bad mass");
        std::istringstream numbers(row.substr(end));
        Id skip, n, follow;
        if (!(numbers >> skip >> skip >> skip >> n >> skip >> follow))
            throw std::runtime_error("missing counts");
        recognized[row.substr(0, end)] = 2 * follow >= n;
    }
    std::vector<bool> out(FIRST);
    while (std::getline(phrases, row)) {
        Id id = std::stoul(row);
        if (id != out.size()) throw std::runtime_error("bad alphabet");
        out.push_back(recognized.at(row.substr(row.rfind('\t') + 1)));
    }
    if (!counts.eof() || !phrases.eof()) throw std::runtime_error("missing alphabet");
    return out;
}

struct Counter {
    std::vector<Id> cells;
    std::vector<Id> used;
    Id winner = 0;
    Id count = 0;

    void push(Id y) {
        if (y < FIRST) return;
        if (y >= cells.size()) cells.resize(y + 1);
        if (!cells[y]) used.push_back(y);
        Id n = ++cells[y];
        if (n > count || (n == count && y < winner)) {
            winner = y;
            count = n;
        }
    }

    void clear() {
        for (Id y : used) cells[y] = 0;
        used.clear();
        winner = count = 0;
    }
};

// A spelling observed in both positions at once has stronger provenance
// than choosing a heading and then searching wherever else it has appeared.
struct Together {
    std::vector<Wide> pairs;

    void add(Id h, Id body) {
        if (h >= FIRST && body >= FIRST) pairs.push_back((Wide(h) << 32) | body);
    }

    void save(Id selected, Id* data) {
        std::sort(pairs.begin(), pairs.end());
        for (Wide i = 0, j; i < pairs.size(); i = j) {
            j = i + 1;
            while (j < pairs.size() && pairs[j] == pairs[i]) ++j;
            Id n = j - i;
            Id h = pairs[i] >> 32;
            Id b = pairs[i];
            if (selected == h && n > data[1]) {
                data[0] = b;
                data[1] = n;
            }
            if (n > data[4]) {
                data[2] = h;
                data[3] = b;
                data[4] = n;
            }
        }
        pairs.clear();
    }
};

struct Summary {
    const std::vector<bool>& use;
    std::array<Counter, 7> columns{};
    std::array<Together, 2> following{};
    Id total = 0, stops = 0;

    void add(const Occurrence& o) {
        ++total;
        Id h = o.next.heading;
        stops += h == END;
        columns[0].push(h);
        if (use.at(h)) columns[1].push(h);
        columns[2].push(o.previous);
        following[0].add(h, o.next.body[1]);
        following[1].add(h, o.next.body[3]);
        for (Id k = 0; k < 4; ++k) columns[k + 3].push(o.next.body[k]);
    }

    void emit(Id cue, std::ofstream& out) {
        std::array<Id, 27> row = {cue, total, stops};
        Id j = 3;
        for (auto& column : columns) {
            row[j++] = column.winner;
            row[j++] = column.count;
            column.clear();
        }
        following[0].save(row[3], &row[17]);
        following[1].save(row[3], &row[22]);
        out.write(reinterpret_cast<const char*>(row.data()), sizeof(row));
        total = stops = 0;
    }
};

void generate(const Source& source, const std::string& root) {
    auto accepted = inferred(root);
    Summary active{accepted};
    std::ofstream offsets(root + "/blocks.tsv"), out(root + "/counts", std::ios::binary);
    Wide emitted = 0;
    for (const auto& [g, ids] : source.points) {
        Wide n = 0, first = emitted;
        for (Id i : ids) {
            auto& o = source.records.at(i);
            active.add(o);
            n += o.lead.stop - o.lead.start;
        }
        active.emit(EMPTY, out);
        ++emitted;
        if (g.first != POSITION) {
            std::vector<Wide> packed;
            packed.reserve(n);
            for (Id i : ids) {
                auto& r = source.records[i].lead;
                for (Id j = r.start; j < r.stop; ++j)
                    packed.push_back((Wide(source.cues[j]) << 32) | i);
            }
            std::sort(packed.begin(), packed.end());
            for (Wide i = 0, j; i < packed.size(); i = j) {
                Id cue = packed[i] >> 32;
                j = i + 1;
                while (j < packed.size() && (packed[j] >> 32) == cue) ++j;
                if (j - i < MINIMUM) continue;
                for (Wide k = i; k < j; ++k) active.add(source.records[Id(packed[k])]);
                active.emit(cue, out);
                ++emitted;
            }
        }
        offsets << g.first << '\t' << g.second << '\t' << first << '\t' << emitted << '\n';
        if (ids.size() > 1000000)
            std::cout << g.first << "/" << g.second << " " << ids.size() << " positions, "
                      << emitted - first << " columns\n" << std::flush;
    }
    offsets.close();
    out.close();
    if (!offsets || !out) throw std::runtime_error("incomplete tables");
    std::cout << source.points.size() << " blocks, " << emitted << " distinct columns\n";
}

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "count <directory>\n";
        return 1;
    }
    static_assert(sizeof(Section) == 5 * sizeof(Id));
    Source source;
    source.load(argv[1]);
    generate(source, argv[1]);
}
