// For an opening B that is already visible, record both its short heading
// and the next short heading. No words beyond B enter the column key.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using Id = std::uint32_t;
using Packed = std::uint64_t;

constexpr Id EMPTY = 0, END = 1, START = 2, LATER = 3, FIRST = 4;
constexpr Id LEAD = 1u << 31;

struct Row {
    Id prior, heading, next, first, stop;
};

struct Column {
    std::map<Id, Id> votes;
    Id code = 0, support = 0;

    void add(Id h) {
        if (h < FIRST) return;
        Id n = ++votes[h];
        if (n > support || (n == support && h < code)) {
            support = n;
            code = h;
        }
    }
};

// Keep the first successor for every rare heading per article, even when
// there is only one witness. This gives a strong spelling-only control.
struct Rare {
    std::string text;
    Id page, next;
};

struct Evidence {
    std::vector<Id> leads;
    std::unordered_map<std::string, Id> cues;
    std::map<Id, std::vector<Row>> points;
    std::vector<Rare> rare;

    void extract(const std::string& body, Row record) {
        std::set<Id> seen;
        std::size_t begin = 0, middle = body.find(' ');
        while (middle != std::string::npos) {
            auto end = body.find(' ', middle + 1);
            auto it = cues.find(body.substr(begin, end - begin));
            if (it != cues.end() && seen.insert(it->second).second)
                points[it->second].push_back(record);
            begin = middle + 1;
            middle = end;
        }
    }

    void load(const std::string& root) {
        std::ifstream alphabet(root + "/cues.tsv"), text(root + "/pairs.tsv");
        std::ifstream observed(root + "/observed", std::ios::binary);
        Id id, n, a, b, page = 0;
        std::string s;
        while (alphabet >> id >> n) {
            if (alphabet.get() != '\t') throw std::runtime_error("bad cue");
            std::getline(alphabet, s);
            cues[s] = id;
        }
        if (!alphabet.eof() || cues.empty()) throw std::runtime_error("missing cues");
        while (std::getline(text, s)) {
            ++page;
            observed.read(reinterpret_cast<char*>(&a), sizeof(a));
            observed.read(reinterpret_cast<char*>(&b), sizeof(b));
            if (!observed) throw std::runtime_error("short input");
            Id first = leads.size(), stop = first + a;
            leads.resize(stop);
            if (a) observed.read(reinterpret_cast<char*>(&leads[first]), a * sizeof(Id));
            std::vector<std::array<Id, 5>> columns(b + 1);
            if (b) observed.read(reinterpret_cast<char*>(columns.data()), b * 5 * sizeof(Id));
            if (!observed) throw std::runtime_error("missing page");
            columns[b][0] = END;
            std::set<Id> seen;
            std::set<std::string> words;
            auto at = s.find('\t', s.find('\t') + 1);
            for (Id i = 0; i < b; ++i) {
                if (at == std::string::npos) throw std::runtime_error("bad row");
                auto title = s.find('\t', at + 1) + 1;
                auto body = s.find('\t', title) + 1;
                at = s.find('\t', body);
                Id h = columns[i][0], next = columns[i+1][0];
                Id old = i ? columns[i-1][0] : START;
                if (old >= FIRST && !seen.insert(old).second) old = EMPTY;
                if (h == EMPTY) {
                    auto name = s.substr(title, body - title - 1);
                    if (words.insert(name).second) rare.push_back({name, page, next});
                }
                extract(s.substr(body, at - body), {old, h, next, first, stop});
            }
            if (at != std::string::npos) throw std::runtime_error("extra row");
        }
        if (!text.eof() || observed.get() != EOF) throw std::runtime_error("bad inputs");
        std::cout << page << " pages, " << points.size() << " opening cues, "
                  << rare.size() << " rare positions\n" << std::flush;
    }

    void names(const std::string& root) {
        std::ofstream out(root + "/rare.tsv");
        std::sort(rare.begin(), rare.end(), [](const Rare& a, const Rare& b) {
            return a.text < b.text || (a.text == b.text && a.page < b.page);
        });
        for (std::size_t i = 0, j; i < rare.size(); i = j) {
            Column after;
            Id last = 0, count = 0;
            for (j = i; j < rare.size() && rare[i].text == rare[j].text; ++j) {
                // load() retains the first occurrence on each page for this table.
                if (last == rare[j].page) throw std::runtime_error("duplicate on a page");
                after.add(rare[j].next);
                last = rare[j].page;
                ++count;
            }
            if (count >= 32) throw std::runtime_error("known heading");
            out << rare[i].text << '\t' << count << '\t' << after.code << '\t' << after.support << '\n';
        }
        out.close();
        if (!out) throw std::runtime_error("missing names");
        rare.clear();
        rare.shrink_to_fit();
    }

    void write(const std::string& root) const {
        std::ofstream out(root + "/mirror", std::ios::binary), offsets(root + "/mirror.tsv");
        std::size_t done = 0;
        for (const auto& [cue, rows] : points) {
            std::vector<Packed> v;
            std::size_t start = done;
            for (Id i = 0; i < rows.size(); ++i) {
                const auto& r = rows[i];
                auto add = [&](Id x) { v.push_back((Packed(x) << 32) | i); };
                add(EMPTY);
                if (r.prior != START) add(LATER);
                if (r.prior) add(r.prior);
                for (Id j = r.first; j < r.stop; ++j) add(LEAD | leads[j]);
            }
            std::sort(v.begin(), v.end());
            for (std::size_t i = 0, j; i < v.size(); i = j) {
                Id key = v[i] >> 32;
                j = i + 1;
                while (j < v.size() && (v[j] >> 32) == key) ++j;
                if (j - i < 4) continue;
                Column role, next;
                Id ends = 0;
                for (auto k = i; k < j; ++k) {
                    const auto& r = rows[Id(v[k])];
                    role.add(r.heading);
                    next.add(r.next);
                    ends += r.next == END;
                }
                std::array<Id, 7> row = {key, Id(j - i), ends, role.code, role.support, next.code, next.support};
                out.write(reinterpret_cast<const char*>(row.data()), sizeof(row));
                ++done;
            }
            if (done > start) offsets << cue << '\t' << start << '\t' << done << '\n';
        }
        out.close();
        offsets.close();
        if (!out || !offsets) throw std::runtime_error("bad output");
        std::cout << done << " distinct columns\n";
    }
};

int main(int argc, char** argv) {
    if (argc != 2) throw std::runtime_error("mirror <working directory>");
    Evidence evidence;
    evidence.load(argv[1]);
    evidence.names(argv[1]);
    evidence.write(argv[1]);
}
