// Stream the casefolded position index. Zero marks the paragraph boundary.
// First pass emits each requested use and second pass counts its neighbors.
#include <string>
#include <array>
#include <cstdint>
#include <cstdio>
#include <iterator>
#include <iostream>
#include <vector>

using Id = std::uint32_t;
constexpr int radius = 8;
static Id buffer[1 << 20];

int main(int argc, char** argv) {
    if (argc != 4) return 1;
    std::vector<Id> target(std::stoul(argv[1]));
    Id code;
    Id n = 0;
    while (std::cin >> code) target.at(code) = ++n;
    const bool count = std::string(argv[2]) == "count";
    std::vector<std::vector<std::array<Id, 2>>> neighbors(n + 1);
    if (count) {
        for (Id k = 1; k <= n; ++k) neighbors[k].resize(target.size());
    }
    auto* text = std::fopen(argv[3], "rb");
    if (!text) return 2;
    std::vector<Id> row(radius);
    std::vector<size_t> hits;
    bool alone = true;
    while (auto size = std::fread(buffer, sizeof(Id), std::size(buffer), text)) {
        for (size_t i = 0; i < size; ++i) {
            const Id w = buffer[i];
            if (w) {
                if (target.at(w)) {
                    if (!hits.empty() && w != row[hits.front()]) alone = false;
                    hits.push_back(row.size());
                }
                row.push_back(w);
                continue;
            }
            if (!hits.empty()) {
                row.resize(row.size() + radius, 0);
                for (auto pos : hits) {
                    if (count) {
                        auto& out = neighbors[target[row[pos]]];
                        ++out[row[pos + 1]][0];
                        ++out[row[pos - 1]][1];
                    } else {
                        const Id flag = alone;
                        std::fwrite(&flag, sizeof(Id), 1, stdout);
                        std::fwrite(&row[pos - radius], sizeof(Id), radius * 2 + 1, stdout);
                    }
                }
                hits.clear();
                alone = true;
            }
            row.resize(radius);
        }
    }
    if (count) {
        for (Id t = 1; t < target.size(); ++t) {
            if (!target[t]) continue;
            auto& out = neighbors[target[t]];
            for (Id w = 1; w < out.size(); ++w) {
                if (out[w][0] || out[w][1]) {
                    Id record[] = {t, w, out[w][0], out[w][1]};
                    std::fwrite(record, sizeof(Id), 4, stdout);
                }
            }
        }
    }
    return std::ferror(text) || std::ferror(stdout) || row.size() != radius;
}
