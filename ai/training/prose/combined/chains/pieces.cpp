// Independent checks on fresh, correct passages only. The one-Mass check
// inspects complete twelve-position intervals at their original locations.
#include "../../position.hpp"
#include "../checks/presence.hpp"
#include <map>

namespace {
using namespace prose;
struct Query {
  Id n, row, visible, h;
};
struct Matches {
  Id mask = 0, first = 0;
  void compare(Span expected, Span text, Id where) {
    if (where + expected.size() > text.size())
      return;
    Id changed = 0;
    for (Id i = 0; i < expected.size(); ++i) {
      auto actual = text[where + i];
      if (!actual)
        return;
      if (actual != expected[i]) {
        if (changed)
          return;
        changed = 1u << i;
      }
    }
    if (!changed)
      throw std::runtime_error("Expected a new passage");
    if (!mask)
      first = where;
    mask |= changed;
  }
};
struct Article {
  Span text, starts, pages;
  Id page = missing, first = 0, cut = 0;
  std::unordered_map<Id, std::vector<Id>> words;
  void advance(const Query &q) {
    Id begin = cut + 1;
    if (pages[q.row] != page) {
      page = pages[q.row];
      begin = starts[std::lower_bound(pages.begin(), pages.end(), page) -
                     pages.begin()];
      words.clear();
    }
    first = starts[q.row];
    cut = first + q.visible - 1;
    require(cut == q.n + q.row + 2 && cut + 1 >= begin &&
                cut + q.h < starts[q.row + 1] - 1,
            "Unexpected event position");
    for (Id p = begin; p <= cut; ++p)
      if (text[p])
        words[text[p]].push_back(p);
  }
  Id width(Span target) const {
    auto found = words.find(target.back());
    if (found == words.end())
      return 0;
    Id best = 1;
    for (Id p : found->second) {
      Id k = 1;
      while (k < target.size() && target[target.size() - 1 - k] == text[p - k])
        ++k;
      best = std::max(k, best);
      if (k == target.size())
        break;
    }
    return best;
  }
  void search(Span target, Matches &earlier, Matches &prefix) const {
    for (Id i = 0; i < 2; ++i) {
      auto found = words.find(target[i]);
      if (found == words.end())
        continue;
      for (Id p : found->second) {
        Id start = p - i;
        if (start + target.size() > cut + 1)
          break;
        if (i && text[start] == target.front())
          continue;
        (start < first ? earlier : prefix).compare(target, text, start);
      }
    }
  }
};
struct Templates {
  audit::Training training;
  File<Id> sixes;
  std::map<std::array<Id, 3>, Span> positions;
  uint64_t probes = 0;
  explicit Templates(const Source &source)
      : training({source.root, source.split, false, {}}),
        sixes(source.table("overlap", "six")) {}
  Span endings(Span triple) {
    auto [it, fresh] = positions.try_emplace({triple[0], triple[1], triple[2]});
    if (fresh)
      it->second = training.endings(triple);
    return it->second;
  }
  void half(Span target, Id number, Id offset, Id possible, Matches &found) {
    // A match on the right requires a change on the left and conversely.
    Id needed = possible & (offset ? 63u : 4032u);
    if (!needed)
      return;
    Id witness = sixes[number + offset];
    require(witness && witness != missing, "Missing unchanged half");
    auto text = training.text();
    if (witness >= offset + 2)
      found.compare(target, text, witness - offset);
    if ((found.mask & needed) == needed)
      return;
    Id last = offset + 5;
    auto list = endings(target.subspan(last - 2, 3));
    for (Id i = offset + 2; i < offset + 5 && list.size() > 16; ++i) {
      auto other = endings(target.subspan(i - 2, 3));
      if (other.size() < list.size()) {
        list = other;
        last = i;
      }
    }
    if (list.empty())
      throw std::runtime_error("Missing triple");
    for (Id p : list) {
      ++probes;
      if (p < last + 2)
        continue;
      Id start = p - last;
      if (start + target.size() > text.size())
        continue;
      if (!std::equal(target.begin() + offset, target.begin() + offset + 6,
                      text.begin() + start + offset))
        continue;
      found.compare(target, text, start);
      if ((found.mask & needed) == needed)
        return;
    }
  }
  Matches search(Span target, Id number, Id prefix, Id suffix, bool enumerate) {
    Matches found;
    Id possible = 0;
    for (Id gap = 0; gap < 12; ++gap)
      if (prefix >= gap && suffix >= 11 - gap)
        possible |= 1u << gap;
    half(target, number, 0, possible, found);
    half(target, number, 6, possible, found);
    require(!(found.mask & ~possible), "Inconsistent width bound");
    if (enumerate) {
      Matches brute;
      auto t = training.text();
      for (Id p = 2; p + 12 <= t.size(); ++p)
        brute.compare(target, t, p);
      require(brute.mask == found.mask,
              "Indexed training search differs from exhaustive");
    }
    return found;
  }
};

void run(Source source, bool pilot, Path in, Path out) {
  Text input(source.target());
  File<Id> pages(source.target() / "pages");
  File<Literal> literal(source.table("literal", "one"));
  File<Query> queries(in);
  Article art{
      input.words.view(), input.starts.view(), pages.view(), missing, 0, 0, {}};
  Templates training(source);
  std::ofstream report(out);
  report.exceptions(std::ios::failbit | std::ios::badbit);
  report << "number\th\tlargest\tparts\tt_left\tt_right\tT\tE\tP\tt_site\te_"
            "site\tp_site\n";
  for (auto &q : queries.view()) {
    require(q.h >= 12 && q.h <= 120, "Unknown horizon");
    art.advance(q);
    Span target = art.text.subspan(art.cut + 1, q.h);
    Id longest = 0, prefix = 0;
    std::array<Id, 121> cost{};
    for (Id k = 1; k <= q.h; ++k) {
      Id t = std::min(k, literal[q.n + k].width);
      if (t == k)
        prefix = k;
      Id width = std::max(t, art.width(target.first(k)));
      if (!width)
        throw std::runtime_error("Unseen spelling");
      longest = std::max(longest, width);
      cost[k] = cost[k - width] + 1;
    }
    require(longest < q.h && cost[q.h] >= 2, "Whole passage present");
    Id suffix = literal[q.n + q.h].width;
    Matches t, e, p;
    if (q.h == 12) {
      t = training.search(target, q.n, prefix, suffix, pilot);
      art.search(target, e, p);
      if (pilot) {
        Matches a, b;
        Id page = pages[q.row];
        Id begin = art.starts[std::lower_bound(art.pages.begin(),
                                               art.pages.end(), page) -
                              art.pages.begin()];
        for (Id i = begin; i + 12 <= art.cut + 1; ++i)
          (i < art.first ? a : b).compare(target, art.text, i);
        require(a.mask == e.mask && b.mask == p.mask,
                "Visible search differs from exhaustive");
      }
    }
    report << q.n << '\t' << q.h << '\t' << longest << '\t' << cost[q.h] << '\t'
           << prefix << '\t' << suffix << '\t' << t.mask << '\t' << e.mask
           << '\t' << p.mask << '\t' << t.first << '\t' << e.first << '\t'
           << p.first << '\n';
  }
  report.close();
  std::cout << queries.size() << " fresh passages, "
            << training.positions.size() << " training triples, "
            << training.probes << " candidate sites\n";
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 6, "Expected base, split, mode, query file and output");
  run({argv[1], argv[2]}, std::string_view(argv[3]) == "pilot", argv[4],
      argv[5]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
