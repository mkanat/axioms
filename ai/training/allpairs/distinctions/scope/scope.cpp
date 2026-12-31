// Refine equal views of the same Mass. After a split, two groups can
// never merge at a wider scope, including paragraph and article boundaries.
#include "../reference.hpp"
#include <cstring>
#include <tuple>

struct Occurrence {
  Id first, pos, stop, page, value, word;
};
struct Slice {
  Id first, stop;
};
struct Counts {
  Pair groups = 0, uses = 0, conflicts = 0, affected = 0, errors = 0;
  void add(Id n, Id peak) {
    ++groups;
    uses += n;
    if (n > peak) {
      ++conflicts;
      affected += n;
      errors += n - peak;
    }
  }
  void print() const {
    for (auto value : {groups, uses, conflicts, affected, errors})
      std::cout << '\t' << value;
  }
};
struct Collection {
  const Training &src;
  std::vector<Occurrence> uses;
  std::vector<Slice> articles, blocks;
  explicit Collection(const Training &source)
      : src(source), articles(src.pages[src.pages.n - 1] + 1) {
    for (Id i = 0; i < src.pages.n; ++i) {
      if (i && src.pages[i] < src.pages[i - 1])
        throw std::logic_error("Unsorted page index");
      auto &p = articles.at(src.pages[i]);
      if (!i || src.pages[i] != src.pages[i - 1])
        p.first = src.starts[i];
      p.stop = src.starts[i + 1] - 1;
    }
    if (src.pages.n > 1000000)
      uses.reserve(41000000);
  }
  void note(Id page, const Id *x, Id n, Id i, Id j, Id label, Id) {
    if (i != j || !label || !x[i])
      throw std::logic_error("Invalid origin");
    Id start = x - src.text.values;
    uses.push_back({start, start + i, start + n, page, label, x[i]});
  }
  void measure(Id radius, const std::string &name, std::ostream &out) {
    std::vector<Slice> next;
    Counts repeat, shared;
    auto compare = [&](const Occurrence &a, const Occurrence &b) {
      if (a.word != b.word || !radius)
        return (a.word > b.word) - (a.word < b.word);
      Id la = std::min(a.pos - a.first, radius),
         lb = std::min(b.pos - b.first, radius);
      if (la != lb)
        return la < lb ? -1 : 1;
      Id ra = std::min(a.stop - a.pos - 1, radius),
         rb = std::min(b.stop - b.pos - 1, radius);
      if (ra != rb)
        return ra < rb ? -1 : 1;
      return std::memcmp(src.text.values + (a.pos - la),
                         src.text.values + (b.pos - lb),
                         (size_t(la) + 1 + ra) * sizeof(Id));
    };
    auto before = [&](const Occurrence &a, const Occurrence &b) {
      auto c = compare(a, b);
      return c ? c < 0 : std::tie(a.value, a.pos) < std::tie(b.value, b.pos);
    };
    for (auto span : blocks) {
      std::sort(uses.begin() + span.first, uses.begin() + span.stop, before);
      for (Id i = span.first; i < span.stop;) {
        auto &a = uses[i];
        Id j = i + 1, peak = 1, run = 1;
        bool multiple_pages = false;
        while (j < span.stop && !compare(a, uses[j])) {
          multiple_pages |= a.page != uses[j].page;
          run = uses[j - 1].value == uses[j].value ? run + 1 : 1;
          peak = std::max(peak, run);
          ++j;
        }
        if (j > i + 1) {
          next.push_back({i, j});
          repeat.add(j - i, peak);
          if (multiple_pages)
            shared.add(j - i, peak);
          if (radius == none && peak < j - i) {
            for (Id t = i; t < j; ++t) {
              const auto &r = uses[t];
              out << name << '\t' << repeat.conflicts << '\t' << r.page << '\t'
                  << r.pos << '\t' << r.pos - r.first << '\t' << r.value
                  << '\n';
            }
          }
        }
        i = j;
      }
    }
    blocks.swap(next);
    std::cout << name << '\t' << uses.size() << '\t'
              << uses.size() - repeat.uses;
    repeat.print();
    shared.print();
    std::cout << std::endl;
  }
  void report(const std::string &path) {
    if (uses.empty() || uses.size() >= none)
      throw std::logic_error("Invalid count");
    std::ofstream out(path);
    out << "scope\tgroup\tpage\tposition\toffset\ttarget\n";
    std::cout << "scope\tuses\tsingletons";
    for (std::string name : {"repeat", "shared"})
      for (auto field : {"groups", "uses", "conflicts", "affected", "errors"})
        std::cout << '\t' << name << '_' << field;
    std::cout << std::endl;
    blocks.push_back({0, Id(uses.size())});
    for (Id k : {0, 1, 2, 4, 8, 16, 32, 64})
      measure(k, std::to_string(k), out);
    measure(none, "paragraph", out);
    for (auto [a, b] : blocks)
      for (Id i = a; i < b; ++i) {
        auto &x = uses[i];
        auto doc = articles.at(x.page);
        x.first = doc.first;
        x.stop = doc.stop;
      }
    measure(none, "article", out);
    out.close();
    if (!out)
      throw std::runtime_error("Could not write witnesses");
  }
};
int main(int argc, char **argv) try {
  if (argc != 3)
    return 2;
  Training train(argv[1], 3);
  Collection collection(train);
  train.meaning(collection, argv[1]);
  collection.report(argv[2]);
  return 0;
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
