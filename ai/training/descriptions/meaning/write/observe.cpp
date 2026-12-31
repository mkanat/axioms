// Learn the positions of other words relative to each elected partner.
#include "../elect.hpp"
#include "context.hpp"
namespace {
using namespace describe;
struct Inventory {
  Dictionary<std::vector<Phrase>> partners;
  std::vector<uint8_t> mask;
  std::set<Link> unique_links;
  Path root;
  std::ofstream roles, examples;
  uint64_t emitted = 0;
  Id pair_rows = 0, active = 0;
  Inventory(Path dir, Path dest, size_t n)
      : mask(n), root(dir), roles(dest / "entries", std::ios::binary),
        examples(dest / "examples", std::ios::binary) {}
  void stages(Id phase,
              std::initializer_list<std::pair<Id, std::string>> rules) {
    auto stem = "p" + std::to_string(phase);
    std::map<Link, Id> selected;
    for (auto &[flag, policy] : rules)
      for (auto &c : read<Elected>(root / (stem + "." + policy)))
        selected[c.pair] |= flag;
    std::ifstream summary(root / stem, std::ios::binary),
        freq(root / (stem + ".f"), std::ios::binary);
    Summary s{};
    Exposure f{};
    size_t n = 0, retained = 0;
    while (summary.read(reinterpret_cast<char *>(&s), sizeof(s))) {
      if (!freq.read(reinterpret_cast<char *>(&f), sizeof(f)))
        throw std::runtime_error("Missing frequency");
      auto &c = s.record;
      auto &k = c.pair;
      auto it = selected.find(k);
      if (it == selected.end())
        continue;
      ++n;
      // No writing run admits a smaller fraction. Apply this same check
      // before storing R observations to avoid materializing ineligible rows.
      if (uint64_t(s.articles_at_shape) * widest < f.x + f.y)
        continue;
      ++retained;
      append(roles, Entry{k, it->second, phase, c.pages, c.origins, c.maximum,
                          c.shape, s.articles_at_shape, f.x, f.y, f.both});
      if (unique_links.insert(k).second) {
        partners[k.x].push_back(k.y);
        mask.at(k.x[0]) |= 1u << width(k.x);
      }
    }
    require(n == selected.size() && summary.eof() && !summary.gcount(),
            "Incomplete inventory");
    std::cout << "step " << phase << " offers " << retained << " of " << n
              << " distinct pairs across comparison rules\n";
  }
  void insert(const Rows &rows, const Link &k, Id p, Id q) {
    auto n = width(k.x);
    Example e{k, rows.ordinal(), p, q, Id(rows.y.size()), Around(rows.x, p, n)};
    std::ranges::copy(rows.y, e.words.begin());
    for (Id j = 0; j < e.n; ++j) {
      if (j >= q && j < q + width(k.y))
        continue;
      Id t = e.words[j];
      if (!rows.letters[t])
        continue;
      Id i = unique(rows.x, {t, 0, 0});
      if (i == none)
        continue;
      int d = i < p ? int(i) - int(p) : int(i) - int(p + n - 1);
      if (d && std::abs(d) <= int(flank)) {
        if (e.sites.at(d) != t)
          throw std::logic_error("Bad relative position");
        e.marks[j] = d;
      }
    }
    append(examples, e);
    ++emitted;
  }
  void train(Rows &rows, bool pilot) {
    while (rows.next())
      if ((!pilot || rows.ordinal() % 10 == 4) && group(rows.ordinal()) == 3 &&
          rows.paired() && rows.y.size() <= ceiling) {
        ++pair_rows;
        auto old = emitted;
        for (Id i = 0; i < rows.x.size(); ++i) {
          auto bits = mask[rows.x[i]];
          for (Id n = 1; n <= limit && i + n <= rows.x.size(); ++n)
            if (bits & (1u << n)) {
              auto x = part(rows.x, i, n);
              auto it = partners.find(x);
              if (it == partners.end() || unique(rows.x, x) != i ||
                  !absent(rows.y, x))
                continue;
              for (auto &y : it->second) {
                Id j = unique(rows.y, y);
                if (j != none && absent(rows.x, y))
                  insert(rows, {x, y}, i, j);
              }
            }
        }
        active += old != emitted;
      }
    roles.close();
    examples.close();
    require(!!roles && !!examples, "Could not finish observations");
    std::cout << pair_rows << " pairs, " << active << " with " << emitted
              << " observed roles from " << unique_links.size()
              << " different choices\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  using namespace describe;
  require(argc == 3 || (argc == 4 && std::string(argv[3]) == "pilot"),
          "Need paired source and output");
  Rows rows(argv[1]);
  Inventory book(argv[1], argv[2], rows.letters.size());
  book.stages(1, {{1, "fraction"}});
  book.stages(2, {{2, "fraction"}});
  book.stages(3, {{4, "fraction"},
                  {8, "joined"},
                  {16, "anywhere"},
                  {32, "ordered"},
                  {64, "oneway"},
                  {128, "five"},
                  {256, "two"}});
  book.train(rows, argc == 4);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
