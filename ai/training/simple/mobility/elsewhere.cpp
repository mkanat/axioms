// Reuse neither the aligned positions nor the subjects that exhibited X and Y.
#include "subjects.hpp"

namespace elsewhere {
// Each bit names one side of one relationship. Erased contexts are kept
// explicitly, so a second count can disallow them in all four roles.
enum Occurrence {
  x_en = 1,
  x_simple = 2,
  y_en = 4,
  y_simple = 8,
  excluded = 16
};
using Key = uint64_t;
struct Contexts {
  std::unordered_map<Key, uint8_t> table;
  void note(Id left, Id right, Id mask) {
    table[(Key(left) << 32) | right] |= mask;
  }
  void write(std::ostream &out) const {
    std::array<Id, 4> coverage{};
    Id forward = 0, back = 0, en = 0, simple = 0, both = 0, fresh = 0,
       turned = 0, fresh_turned = 0;
    for (auto [key, bits] : table) {
      if (!(bits & 15))
        continue;
      for (Id i = 0; i < 4; ++i)
        coverage[i] += !!(bits & (1 << i));
      auto has = [&](Id mask) { return (bits & mask) == mask; };
      forward += has(x_en | y_simple);
      back += has(x_simple | y_en);
      en += has(x_en | y_en);
      simple += has(x_simple | y_simple);
      both += has(x_en | x_simple | y_en | y_simple);
      fresh += has(x_simple | y_en) && !(bits & excluded);
      if (bits & x_simple) {
        auto it = table.find(std::rotl(key, 32));
        if (it != table.end() && (it->second & y_en)) {
          ++turned;
          fresh_turned += !((bits | it->second) & excluded);
        }
      }
    }
    for (auto v : coverage)
      out << '\t' << v;
    for (auto v :
         {forward, back, en, simple, both, fresh, turned, fresh_turned})
      out << '\t' << v;
  }
};

struct Comparison {
  const Corpus &data;
  const Term &x;
  const Term &y;
  Contexts near, far;
  Id shared = 0, forward = 0, back = 0, proper = 0;
  Comparison(const Corpus &c, const Term &a, const Term &b)
      : data(c), x(a), y(b) {}
  void put(Slice s, Id i, Id w, Id mask) {
    if (!At::unique(i))
      return;
    near.note(s[i - 1], s[i + w], mask);
    if (i >= 2 && i + w + 1 < s.size())
      far.note(s[i - 2], s[i + w + 1], mask);
  }
  void visit(const At &site, Id width_, Id a, Id b) {
    auto &row = data.rows[site.page];
    put(row.en, site.en, width_, a);
    put(row.simple, site.simple, width_, b);
  }
  void read() {
    auto i = x.pages.begin(), j = y.pages.begin();
    Id a = x.m.size(), b = y.m.size();
    while (i != x.pages.end() || j != y.pages.end()) {
      if (j == y.pages.end() || (i != x.pages.end() && i->page < j->page)) {
        visit(*i++, a, x_en, x_simple);
      } else if (i == x.pages.end() || j->page < i->page) {
        visit(*j++, b, y_en, y_simple);
      } else {
        ++shared;
        forward += i->en && j->simple;
        back += i->simple && j->en;
        proper +=
            At::unique(i->en) && At::unique(j->simple) && !i->simple && !j->en;
        visit(*i++, a, excluded, excluded);
        visit(*j++, b, excluded, excluded);
      }
    }
  }
  static void header(std::ostream &out) {
    out << "x\ty\tx_en\tx_simple\ty_en\ty_"
           "simple\tshared\tforward\tback\tproper";
    for (auto side : {"near", "far"})
      for (auto kind :
           {"x_en", "x_simple", "y_en", "y_simple", "forward", "back", "en",
            "simple", "both", "fresh", "turned", "fresh_turned"})
        out << '\t' << side << '_' << kind;
    out << '\n';
  }
  void write(std::ostream &out) const {
    out << spelling(data, x.m) << '\t' << spelling(data, y.m);
    for (auto v :
         {x.en, x.simple, y.en, y.simple, shared, forward, back, proper})
      out << '\t' << v;
    near.write(out);
    far.write(out);
    out << '\n';
  }
};

void run(Path base, Path questions, Path output) {
  Corpus data(base);
  Index index(data, questions);
  std::ofstream file;
  file.exceptions(std::ios::badbit | std::ios::failbit);
  file.open(output);
  Comparison::header(file);
  unsigned done = 0;
  for (auto [a, b] : index.questions) {
    Comparison cmp(data, index.terms[a], index.terms[b]);
    cmp.read();
    cmp.write(file);
    if (++done % 1000 == 0)
      std::cout << done << " checked\n" << std::flush;
  }
  file.close();
  std::cout << done << " comparisons\n";
}
} // namespace elsewhere

int main(int argc, char **argv) try {
  placement::require(argc == 4, "Need training, comparisons and output");
  elsewhere::run(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
