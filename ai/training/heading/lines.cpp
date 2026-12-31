// Keep the observed origins from encode.cpp. In the four otherwise unused
// opening-form positions put four alternative movements for the short line.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using Id = std::uint32_t;
using Hash = std::size_t;
using Text = std::string_view;
using Tokens = std::vector<Text>;
using Forms = std::array<std::string, 4>;
using Section = std::array<Id, 5>;
using Interval = std::array<unsigned char, 3>;
constexpr Id MINIMUM = 32;

Tokens split(Text line, char delimiter = ' ') {
    Tokens fields;
    while (!line.empty()) {
        auto stop = line.find(delimiter);
        fields.push_back(line.substr(0, stop));
        if (stop == Text::npos) break;
        line.remove_prefix(stop + 1);
    }
    return fields;
}

Forms move_words(const Tokens& lead, Interval span, const Tokens& old, const Tokens& line) {
    Forms result;
    for (auto word : line) {
        auto plain = "=" + std::string(word);
        auto p = std::find(lead.begin(), lead.end(), word);
        auto q = std::find(lead.begin() + span[0], lead.begin() + span[1], word);
        auto r = std::find(old.begin(), old.end(), word);
        auto lead_form = p == lead.end() ? plain : "@" + std::to_string(p - lead.begin());
        auto edge = lead.begin() + span[1];
        auto end_form = q == edge ? plain : "@" + std::to_string(q - edge);
        auto previous = r == old.end() ? plain : "#" + std::to_string(r - old.begin());
        for (auto& s : result) if (!s.empty()) s += ' ';
        result[0] += lead_form;
        result[1] += end_form;
        result[2] += previous;
        result[3] += r == old.end() ? lead_form : previous;
    }
    return result;
}

template <class Use>
void scan(const std::string& path, Use visit, std::ofstream* save = nullptr) {
    std::ifstream pairs(path + "/pairs.tsv"), raw(path + "/observed", std::ios::binary);
    std::ifstream limits(path + "/edge/limits", std::ios::binary);
    std::array<Id, 2> header;
    std::string row;
    Interval span;
    Id doc = 0;
    while (std::getline(pairs, row)) {
        ++doc;
        limits.read(reinterpret_cast<char*>(&span), sizeof(span));
        raw.read(reinterpret_cast<char*>(&header), sizeof(header));
        if (!limits || !raw) throw std::runtime_error("short input");
        auto fields = split(row, '\t');
        auto [a, b] = header;
        if (fields.size() != 2 + 3 * b) throw std::runtime_error("different rows");
        auto lead = split(fields[1]);
        if (span[0] > span[1] || span[1] > lead.size() || span[2] != 1)
            throw std::runtime_error("bad limits");
        std::vector<Id> cues(a);
        std::vector<Section> pairs_here(b);
        if (a) raw.read(reinterpret_cast<char*>(cues.data()), a * sizeof(Id));
        if (b) raw.read(reinterpret_cast<char*>(pairs_here.data()), b * sizeof(Section));
        if (!raw) throw std::runtime_error("bad input");
        Tokens old;
        for (Id k = 0; k < b; ++k) {
            auto line = split(fields[3 + 3 * k]);
            auto& pair = pairs_here[k];
            visit(doc, move_words(lead, span, old, line), pair);
            old = pair[0] ? std::move(line) : Tokens{};
        }
        if (save) {
            save->write(reinterpret_cast<char*>(header.data()), sizeof(header));
            if (a) save->write(reinterpret_cast<char*>(cues.data()), a * sizeof(Id));
            if (b) save->write(reinterpret_cast<char*>(pairs_here.data()), b * sizeof(Section));
        }
    }
    if (!doc || !pairs.eof() || limits.get() != EOF || raw.get() != EOF)
        throw std::runtime_error("bad lengths");
}

struct Entry {
    Id last = 0, count = 0, code = 0;
};

struct Variants {
    std::array<std::unordered_map<std::string, Entry>, 4> data;

    void build(const std::string& path) {
        std::vector<Hash> values;
        scan(path, [&](Id, const Forms& forms, Section&) {
            for (const auto& s : forms) values.push_back(std::hash<std::string>{}(s));
        });
        std::sort(values.begin(), values.end());
        std::unordered_set<Hash> used;
        for (Hash i = 0, j; i < values.size(); i = j) {
            j = i + 1;
            while (j < values.size() && values[i] == values[j]) ++j;
            if (j - i >= MINIMUM) used.insert(values[i]);
        }
        std::cout << used.size() << " possible forms\n" << std::flush;
        scan(path, [&](Id doc, const Forms& forms, Section&) {
            for (Id i = 0; i < 4; ++i) {
                if (!used.contains(std::hash<std::string>{}(forms[i]))) continue;
                auto& e = data[i][forms[i]];
                if (e.last != doc) {
                    e.last = doc;
                    ++e.count;
                }
            }
        });
        for (Id i = 0; i < 4; ++i) {
            std::vector<std::pair<Id, std::string>> order;
            for (const auto& [s, entry] : data[i])
                if (entry.count >= MINIMUM) order.emplace_back(entry.count, s);
            std::sort(order.begin(), order.end(), [](const auto& a, const auto& b) {
                return a.first != b.first ? a.first > b.first : a.second < b.second;
            });
            std::ofstream out(path + "/lines/body" + std::to_string(i) + ".tsv");
            Id next = 4;
            for (const auto& [n, s] : order) {
                data[i][s].code = next;
                out << next++ << '\t' << n << '\t' << s << '\n';
            }
            out.close();
            if (!out) throw std::runtime_error("missing spellings");
            std::cout << i << " " << order.size() << " supported forms\n" << std::flush;
        }
        std::ofstream out(path + "/lines/observed", std::ios::binary);
        scan(path, [&](Id, const Forms& forms, Section& pair) {
            for (Id i = 0; i < 4; ++i) {
                auto it = data[i].find(forms[i]);
                pair[i+1] = it == data[i].end() ? 0 : it->second.code;
            }
        }, &out);
        out.close();
        if (!out) throw std::runtime_error("missing records");
    }
};

int main(int argc, char** argv) {
    if (argc != 2) throw std::runtime_error("lines <working directory>");
    Variants{}.build(argv[1]);
}
