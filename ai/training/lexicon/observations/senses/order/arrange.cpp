// Exact conditional averages without enumerating up to 12! permutations.
#include "../rows.hpp"
#include <bit>
#include <map>
using Mask = unsigned;
constexpr Count unit = 479001600;
constexpr Mask left = (1u << radius) - 1;
constexpr Mask all = (1u << width) - 1;
struct Query {
  Id key, center;
  Mask visible;
  Row words;
};

struct Support {
  Mask single[width]{};
  Mask joint[width][width][width]{};

  void add(const Row &r, const std::vector<Mask> &types, Mask active) {
    // A bit records an occurrence index of the matching example token.
    Id hits[width], n = 0;
    Mask match[width]{};
    for (auto m = active; m; m &= m - 1) {
      auto p = std::countr_zero(m);
      if ((match[p] = types[r[p]])) {
        single[p] |= match[p];
        hits[n++] = p;
      }
    }
    for (Id i = 0; i < n; ++i) {
      auto p = hits[i];
      for (Id j = i + 1; j < n; ++j) {
        auto q = hits[j];
        for (auto bits = match[p]; bits; bits &= bits - 1) {
          auto b = std::countr_zero(bits);
          joint[p][q][b] |= match[q] & ~(1u << b);
        }
      }
    }
  }

  void expected(const Query &query, const std::array<Mask, width> &available,
                std::ostream &out) const {
    bool change = false;
    Count singles = 0, pairs = 0;
    for (Id p = 0; p < width; ++p)
      if (auto a = available[p]) {
        Count n = std::popcount(a);
        require(!(unit % n), "invalid single denominator");
        singles += (unit / n) * std::popcount(a & single[p]);
        for (auto choices = a; choices; choices &= choices - 1)
          if (query.words[std::countr_zero(choices)] != query.words[p])
            change = true;
        for (Id q = p + 1; q < width; ++q)
          if (auto b = available[q]) {
            require(a == b || !(a & b), "overlapping permutation blocks");
            Count d = n * (std::popcount(b) - (a == b));
            require(d && !(unit % d), "invalid pair denominator");
            for (auto choices = a; choices; choices &= choices - 1) {
              auto original = std::countr_zero(choices);
              pairs += (unit / d) * std::popcount(joint[p][q][original] & b);
            }
          }
      }
    out << '\t' << int(change) << '\t' << singles << '\t' << pairs;
  }
};

int main(int argc, char **argv) {
  require(argc == 3, "expected table and question folders");
  Path train = argv[1], work = argv[2];
  auto offsets = load<Count>(train / "records.bin");
  auto high = offsets.size();
  std::map<Id, std::vector<Query>> pending;
  std::ifstream f(work / "questions.tsv");
  Query q;
  Count n = 0;
  while (f >> q.key >> q.center >> q.visible) {
    require(q.key == n++ && q.center < offsets.size() - 1 && q.visible <= all &&
                std::popcount(q.visible) >= 2,
            "invalid question");
    for (auto &w : q.words) {
      require(bool(f >> w), "missing columns");
      high = std::max<std::size_t>(high, w + 1);
    }
    pending[q.center].push_back(q);
  }
  require(f.eof() && n, "no questions");
  std::vector<Mask> codes(high);
  std::vector<Row> rows;
  std::ifstream table(train / "positions.bin", std::ios::binary);
  std::ofstream out(work / "answers.tsv");
  for (auto &[w, items] : pending) {
    rows.resize(offsets[w + 1] - offsets[w]);
    require(!rows.empty(), "unobserved partner");
    table.seekg(offsets[w] * sizeof(Row));
    require(bool(table.read(reinterpret_cast<char *>(rows.data()),
                            rows.size() * sizeof(Row))),
            "missing rows");
    for (auto &item : items) {
      Support seen;
      std::array<Mask, width> signed_slots{}, any{}, side{}, distance{};
      for (Id i = 0; i < width; ++i)
        if (item.visible & (1u << i)) {
          require(item.words[i], "missing word");
          codes[item.words[i]] |= 1u << i;
          signed_slots[i] = 1u << i;
          any[i] = item.visible;
          side[i] = item.visible & (i < radius ? left : ~left);
          distance[i] = item.visible & ((1u << i) | (1u << (width - 1 - i)));
        }
      for (auto &r : rows)
        seen.add(r, codes, item.visible);
      for (auto v : item.words)
        codes[v] = 0;
      out << item.key << '\t' << rows.size() << '\t'
          << std::popcount(item.visible);
      for (auto *group : {&signed_slots, &any, &side, &distance})
        seen.expected(item, *group, out);
      out << '\n';
    }
  }
  out.close();
  require(bool(out), "cannot write answers");
  std::cout << pending.size() << " origins " << n << " questions\n";
}
