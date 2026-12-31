// Pair before examining training positions. Preserve the exact surrounding
// Masses in both assignments and use only different source articles.
#include "binary.hpp"
#include <algorithm>
#include <array>
#include <iostream>
#include <random>
#include <set>
#include <string>
#include <tuple>

constexpr Id cap = 16'384;
struct Pair {
  Id k, row_a, pos_a, row_b, pos_b, sparse;
};
static_assert(sizeof(Pair) == 24);

template <Id k> struct Window {
  std::array<Id, 2 * k> context;
  Wide order;
  Id row, pos;
};

struct Data {
  Words text, starts, page, overlap;
  std::vector<std::uint8_t> letters;
  Id unknown;

  Data(const Path &root, const Path &folder, const std::string &split)
      : text(read<Id>(folder / "text")), starts(read<Id>(folder / "starts")),
        page(read<Id>(folder / "pages")),
        overlap(read<Id>(root / "prose" / "overlap" / (split + ".rows"))),
        letters(read<std::uint8_t>(folder / "letters")),
        unknown(count<Id>(root / "links" / "index" / "counts") - 1) {
    check(page.size() + 1 == starts.size() && starts.back() == text.size() &&
              overlap.size() == 2 * page.size() && letters.size() >= unknown,
          "Mismatched input sizes");
  }

  bool known(Id pos, Id d) const {
    return text[pos - d] < unknown && text[pos + d] < unknown;
  }

  template <Id k> void append(std::vector<Pair> &sample) const {
    std::mt19937_64 shuffle(20261231 + 17 * k), draw(20261231 + 109 * k);
    std::vector<Window<k>> windows;
    windows.reserve(text.size());
    for (Id row = 0; row < page.size(); ++row) {
      if (overlap[2 * row] || overlap[2 * row + 1])
        continue;
      for (Id p = starts[row] + 16; p + 16 < starts[row + 1] - 1; ++p) {
        if (text[p] >= unknown || !letters[text[p]] || !known(p, 8) ||
            !known(p, 16))
          continue;
        Window<k> item{};
        bool eligible = known(p, k + 1);
        for (Id i = 1; i <= k; ++i) {
          item.context[2 * i - 2] = text[p - i];
          item.context[2 * i - 1] = text[p + i];
          eligible = eligible && known(p, i);
        }
        if (eligible) {
          item.pos = p;
          item.row = row;
          item.order = shuffle();
          windows.push_back(item);
        }
      }
    }
    std::sort(windows.begin(), windows.end(), [](const auto &a, const auto &b) {
      return std::tie(a.context, a.order, a.pos) <
             std::tie(b.context, b.order, b.pos);
    });
    struct Choice {
      Wide order;
      Pair pair;
    };
    std::vector<Choice> offered;
    for (std::size_t i = 0; i + 1 < windows.size();) {
      auto &a = windows[i++];
      auto &b = windows[i];
      if (a.context != b.context)
        continue;
      ++i;
      if (page[a.row] == page[b.row] || text[a.pos] == text[b.pos] ||
          text[a.pos - k - 1] == text[b.pos - k - 1] ||
          text[a.pos + k + 1] == text[b.pos + k + 1])
        continue;
      offered.push_back({draw(), {k, a.row, a.pos, b.row, b.pos, 0}});
    }
    const auto n = std::min<std::size_t>(cap, offered.size());
    std::partial_sort(offered.begin(), offered.begin() + n, offered.end(),
                      [](const auto &a, const auto &b) {
                        return std::tie(a.order, a.pair.pos_a) <
                               std::tie(b.order, b.pair.pos_a);
                      });
    std::set<Id> used;
    for (std::size_t i = 0; i < n; ++i) {
      Pair pair = offered[i].pair;
      Id a = page[pair.row_a], b = page[pair.row_b];
      if (!used.contains(a) && !used.contains(b)) {
        pair.sparse = 1;
        used.insert(a);
        used.insert(b);
      }
      sample.push_back(pair);
    }
    std::cout << "radius " << k << " positions " << windows.size() << " pairs "
              << offered.size() << " sampled " << n << " disjoint "
              << used.size() / 2 << std::endl;
  }
};

int main(int argc, char **argv) try {
  check(argc == 4, "Usage: select ROOT SPLIT DESTINATION");
  Path root = argv[1];
  std::string split = argv[2];
  Data data(root, root / "prose" / split, split);
  std::vector<Pair> sample;
  data.append<2>(sample);
  data.append<3>(sample);
  data.append<4>(sample);
  data.append<5>(sample);
  save(argv[3], sample);
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
