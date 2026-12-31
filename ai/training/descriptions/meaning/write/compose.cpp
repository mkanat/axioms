// Can the displacement learned at one pair of words predict both the
// neighbor and its order in a new description, before consulting donors?
#include "catalog.hpp"
namespace {
using namespace describe;

struct Clause {
  const Entry *entry;
  Id i;
  int neighbor(int dx) const {
    return int(i) + (dx < 0 ? int(width(entry->role.x)) - 1 : 0) - dx;
  }
  bool faces(const Clause &next) const {
    int dx = prose(entry->shape);
    return neighbor(dx) ==
           int(next.i) + (dx > 0 ? int(width(next.entry->role.x)) - 1 : 0);
  }
  bool higher(const Clause &b) const {
    auto scaled = [](const Entry &e, const Entry &f) {
      return uint64_t(e.pages_at_shape) * (f.x + f.y);
    };
    uint64_t a1 = scaled(*entry, *b.entry), b1 = scaled(*b.entry, *entry);
    if (a1 != b1)
      return a1 > b1;
    auto order = [](const Clause &a) {
      return std::tuple{a.entry->n, width(a.entry->role.x), none - a.i,
                        width(a.entry->role.y)};
    };
    return order(*this) > order(b);
  }
};
struct Proposal {
  Clause first{}, second{};
  Phrase anchor{}, mirror{};
  Id n = 0;
  bool lexical() const { return second.entry; }
  bool higher(const Proposal &b) const {
    if (!b.first.entry || first.higher(b.first))
      return true;
    return lexical() && !b.first.higher(first) && second.higher(b.second);
  }
  void consider(const Proposal &a) {
    Id total = n + 1;
    if (a.higher(*this))
      *this = a;
    n = total;
  }
  bool has_mirror() const { return mirror[0]; }
  bool balanced() const {
    return short_row(first.entry->shape) == -short_row(second.entry->shape);
  }
  bool reciprocal() const { return balanced() && second.faces(first); }
};
struct Hypotheses {
  Proposal mass, paired, agreed, both;
  Hypotheses(const Reader &r, const Catalogue &table, Id rule,
             std::ofstream *pool) {
    std::vector<Clause> changes;
    table.inspect(r.paragraph, [&](auto &candidate, Id i) {
      for (const Entry &e : candidate.choices)
        if (e.flag & rule)
          changes.push_back({&e, i});
    });
    auto mass_at = [&](int j) {
      Phrase result{};
      if (j >= 0 && size_t(j) < r.paragraph.size()) {
        Id w = r.paragraph[j];
        if (r.letters[w] >= 2 && unique(r.paragraph, {w, 0, 0}) == Id(j))
          result[0] = w;
      }
      return result;
    };
    auto save = [&](const Proposal &p, const char *kind) {
      if (!pool)
        return;
      const auto &a = *p.first.entry;
      *pool << r.page << '\t' << kind << '\t' << p.first.i << '\t'
            << prose(a.shape) << '\t' << short_row(a.shape) << '\t'
            << r.words.show(a.role.x) << '\t' << r.words.show(a.role.y) << '\t'
            << r.words.show(p.anchor) << '\t' << r.words.show(p.mirror) << '\t';
      if (p.lexical())
        *pool << r.words.show(p.second.entry->role.x);
      *pool << '\t' << a.pages_at_shape << '\t' << a.x + a.y << '\n';
    };
    for (auto a : changes) {
      int dx = prose(a.entry->shape);
      auto k = mass_at(a.neighbor(dx));
      if (k[0]) {
        Proposal p{a, {}, k, mass_at(a.neighbor(-dx))};
        mass.consider(p);
        save(p, "literal");
      }
      for (auto &b : changes)
        if (a.faces(b)) {
          Proposal p{a, b, b.entry->role.y};
          paired.consider(p);
          if (p.balanced())
            agreed.consider(p);
          if (p.reciprocal())
            both.consider(p);
          save(p, p.reciprocal() ? "both" : p.balanced() ? "agreed" : "paired");
        }
    }
  }
};
enum Output { usual, reverse, copy, shift, plain };
struct Sheet {
  std::ofstream page;
  Id offered = 0;
  explicit Sheet(const Path &path) : page(path) {}
  void write(const Reader &r, const Proposal &p, Output mode = usual) {
    if (!p.first.entry || (mode == shift && !p.has_mirror()))
      return r.pass(page);
    auto &a = *p.first.entry;
    Phrase x = mode == copy ? a.role.x : a.role.y;
    Phrase y = mode == shift   ? p.mirror
               : mode == plain ? p.second.entry->role.x
                               : p.anchor;
    if ((short_row(a.shape) > 0) != (mode == reverse))
      std::swap(x, y);
    std::array<Id, 2 * limit> words{};
    auto cursor = std::copy_n(x.begin(), width(x), words.begin());
    std::copy_n(y.begin(), width(y), cursor);
    r.answer(page, Cells(words).first(width(x) + width(y)));
    ++offered;
  }
  void finish() {
    page.close();
    require(!!page, "Failed to save projections");
  }
};
} // namespace
int main(int argc, char **argv) try {
  using namespace describe;
  require(
      argc == 6,
      "Need training, examples folder, blank requests, output, ratio bound");
  Path dest = argv[4];
  std::filesystem::create_directories(dest);
  Reader r(argv[1], argv[3]);
  Catalogue table(argv[2], r.words.names.size(), std::stoul(argv[5]), false);
  std::ofstream pool(dest / "possibilities.tsv");
  pool << "page\tkind\ti\tdx\tdy\tx\ty\tother\tmirror\tsecond\ta\texposure\n";
  Sheet literal(dest / "place.tsv"), rev(dest / "reverse.tsv"),
      source(dest / "source.tsv"), mirror(dest / "mirror.tsv"),
      paired(dest / "paired.tsv"), agreed(dest / "agreed.tsv"),
      both(dest / "both.tsv"), unchanged(dest / "unchanged.tsv"),
      direct(dest / "first.tsv"), global(dest / "joint.tsv");
  while (r.next()) {
    require(r.known.empty(),
            "The direct composition experiment starts at Start");
    Hypotheses proposals(r, table, 4, &pool);
    literal.write(r, proposals.mass);
    rev.write(r, proposals.mass, reverse);
    source.write(r, proposals.mass, copy);
    mirror.write(r, proposals.mass, shift);
    paired.write(r, proposals.paired);
    agreed.write(r, proposals.agreed);
    both.write(r, proposals.both);
    unchanged.write(r, proposals.paired, plain);
    direct.write(r, Hypotheses(r, table, 1, nullptr).mass);
    global.write(r, Hypotheses(r, table, 16, nullptr).mass);
  }
  pool.close();
  require(!!pool, "Could not write alternatives");
  for (Sheet *s : {&literal, &rev, &source, &mirror, &paired, &agreed, &both,
                   &unchanged, &direct, &global})
    s->finish();
  std::cout << r.seen << " requests, " << literal.offered
            << " with one change, " << paired.offered << " with two, "
            << both.offered << " confirming each other's displacements\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
