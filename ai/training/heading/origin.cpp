// Exchange the literal heading and one observed form as the main alphabet.
// The new mass ledger describes the short positions of the reduced pair
// sequence only. Every such position precedes a long row in this sequence.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Id = std::uint32_t;
using Record = std::array<Id, 5>;

struct Observation {
    Id positions = 0, after = 0, pages = 0, after_pages = 0;
    Id last = 0, last_after = 0;

    void add(Id page, bool later) {
        ++positions;
        if (last != page) {
            last = page;
            ++pages;
        }
        if (later) {
            ++after;
            if (last_after != page) {
                last_after = page;
                ++after_pages;
            }
        }
    }
};

int main(int argc, char** argv) {
    if (argc != 4) throw std::runtime_error("origin <lines> <new tables> <1 or 2>");
    std::string root = argv[1], dest = argv[2];
    Id col = std::stoul(argv[3]);
    if (col != 1 && col != 2) throw std::runtime_error("invalid origin");
    std::ifstream src(root + "/observed", std::ios::binary);
    std::ofstream out(dest + "/observed", std::ios::binary);
    std::array<Id, 2> header;
    std::vector<Observation> forms;
    Id page = 0;
    while (src.read(reinterpret_cast<char*>(&header), sizeof(header))) {
        auto [a, b] = header;
        ++page;
        std::vector<Id> cues(a);
        std::vector<Record> rows(b);
        if (a) src.read(reinterpret_cast<char*>(cues.data()), a * sizeof(Id));
        if (b) src.read(reinterpret_cast<char*>(rows.data()), b * sizeof(Record));
        if (!src) throw std::runtime_error("invalid page");
        for (Id k = 0; k < b; ++k) {
            std::swap(rows[k][0], rows[k][col]);
            Id id = rows[k][0];
            if (id >= forms.size()) forms.resize(id + 1);
            forms[id].add(page, k != 0);
        }
        out.write(reinterpret_cast<char*>(&header), sizeof(header));
        if (a) out.write(reinterpret_cast<char*>(cues.data()), a * sizeof(Id));
        if (b) out.write(reinterpret_cast<char*>(rows.data()), b * sizeof(Record));
    }
    out.close();
    if (!page || !src.eof() || src.gcount() || !out) throw std::runtime_error("bad records");
    std::ifstream labels(dest + "/heads.tsv");
    std::ofstream mass(dest + "/mass.tsv");
    Id id, support, order = 4;
    std::string form;
    while (labels >> id >> support) {
        if (labels.get() != '\t' || order++ != id) throw std::runtime_error("invalid alphabet");
        std::getline(labels, form);
        const auto& r = forms.at(id);
        if (support != r.pages) throw std::runtime_error("support mismatch");
        mass << form << '\t' << r.positions << '\t' << r.after << '\t' << r.positions
             << '\t' << r.pages << '\t' << r.after_pages << '\t' << r.pages << '\n';
    }
    mass.close();
    if (!labels.eof() || order != forms.size() || !mass) throw std::runtime_error("bad counts");
    std::cout << page << " pages, " << order - 4 << " form origins\n";
}
