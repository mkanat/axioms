// Test whether a new twelve can be obtained by changing one short Collection.
// Every query is an already scored author sequence. No answers are generated.
#include "../../position.hpp"
#include "../checks/presence.hpp"
#include <iostream>
#include <map>
#include <unordered_set>

namespace {
using namespace prose;
constexpr Id h = 12, max_change = 3, anchor = 5;
struct Query {
  Id n, row, visible, length;
};

// A X B in available text, A Y B in the successful response. Position
// differences depend on widths only. Keep the first internal witness if any.
struct Profiles {
  Id any = 0, internal = 0, single = 0, where = 0, left = 0, code = 0;
  void set(Id p, Id x, Id y, Id a) {
    Id key = 4 * x + y, bit = 1u << key;
    bool inside = a >= 2 && a + y <= h - 2;
    if (!any || (inside && !internal)) {
      where = p;
      left = a;
      code = key;
    }
    any |= bit;
    if (inside)
      internal |= bit;
    if (x == 1 && y == 1)
      single |= 1u << a;
  }
  void inspect(Span target, Span donor, Id p) {
    Id n = donor.size();
    if (std::find(donor.begin(), donor.end(), 0) != donor.end())
      return;
    Id a = 0, b = 0;
    while (a < std::min(n, h) && donor[a] == target[a])
      ++a;
    while (b < std::min(n, h) && donor[n - 1 - b] == target[h - 1 - b])
      ++b;
    if (a + b < h - max_change)
      return;
    if (a == h && n == h)
      throw std::runtime_error("One whole donor already available");
    for (Id y = 0; y <= max_change; ++y) {
      Id kept = h - y;
      if (kept > n || kept + max_change < n || kept > a + b)
        continue;
      Id x = n - kept;
      if (!x && !y)
        continue;
      // A + B = kept. Any valid A must leave at most b positions for B.
      // Prefer at least two on each side when this is possible.
      Id lo = kept - std::min(kept, b), hi = std::min(kept, a);
      Id length = hi >= 2 && lo + 2 <= kept ? std::max(2u, lo) : lo;
      if (x == 1 && y == 1 && lo != hi)
        throw std::runtime_error(
            "Ambiguous one-Mass change in a single passage");
      set(p, x, y, length);
    }
  }
  void output(std::ostream &out) const {
    for (Id value : {any, internal, single, where, left, code})
      out << '\t' << value;
  }
  void check(const Profiles &other) const {
    require(any == other.any && internal == other.internal &&
                single == other.single,
            "Interval search differs from exhaustive enumeration");
  }
};

// Slower independent pilot test. Enumerate every interval and every
// compatible pair of widths without consulting a triple or previous search.
Profiles brute(Span words, Id first, Id stop, Span target) {
  Profiles out;
  for (Id p = first; p + h - max_change <= stop; ++p) {
    for (Id n = h - max_change; n <= h + max_change && p + n <= stop; ++n) {
      if (words[p] != target.front() && words[p + n - 1] != target.back())
        continue;
      auto donor = words.subspan(p, n);
      if (std::find(donor.begin(), donor.end(), 0) != donor.end())
        continue;
      for (Id a = 0; a <= std::min(h, n); ++a) {
        if (a && donor[a - 1] != target[a - 1])
          break;
        for (Id x = 0; x <= max_change && x + a <= n; ++x) {
          Id b = n - x - a;
          if (a + b > h || a + b + max_change < h)
            continue;
          Id y = h - a - b;
          if ((x || y) &&
              std::equal(donor.end() - b, donor.end(), target.end() - b))
            out.set(p, x, y, a);
        }
      }
    }
  }
  return out;
}

// Both sides are searched. At least one five-position anchor stays intact
// under any allowed change. A start reached from both sides can be counted
// twice without changing any mask.
void at(Span words, Id origin, int edge, Id begin, Id stop, Span target,
        Profiles &found) {
  for (Id n = h - max_change; n <= h + max_change; ++n) {
    // origin is the first or last position in the possible donor.
    if (edge && origin + 1 < n)
      continue;
    Id p = edge ? origin + 1 - n : origin;
    if (p < begin || p > stop || stop - p < n)
      continue;
    found.inspect(target, words.subspan(p, n), p);
  }
}

struct Training {
  audit::Training data;
  std::map<std::array<Id, 3>, Span> cache;
  uint64_t candidates = 0, flanks = 0;
  explicit Training(const Source &source)
      : data({source.root, source.split, false, {}}) {}
  Span sites(Span three) {
    auto [it, fresh] = cache.try_emplace({three[0], three[1], three[2]});
    if (fresh)
      it->second = data.endings(three);
    return it->second;
  }
  Profiles search(Span target, Id left, Id right, bool pilot) {
    auto text = data.text();
    Profiles found;
    for (int edge : {0, 1}) {
      if (left + right < h - max_change || (edge ? right : left) < anchor)
        continue;
      auto kept = edge ? target.last(anchor) : target.first(anchor);
      Id end = 2;
      auto list = sites(kept.first(3));
      for (Id i = 3; i < anchor && list.size() > 16; ++i) {
        auto other = sites(kept.subspan(i - 2, 3));
        if (other.size() < list.size()) {
          end = i;
          list = other;
        }
      }
      for (Id site : list) {
        ++candidates;
        if (site < end + 2 || site - end + anchor > text.size())
          continue;
        Id p = site - end;
        if (!std::equal(kept.begin(), kept.end(), text.begin() + p))
          continue;
        ++flanks;
        at(text, edge ? p + anchor - 1 : p, edge, 2, text.size(), target,
           found);
      }
    }
    if (pilot)
      found.check(brute(text, 2, text.size(), target));
    return found;
  }
};

struct Article {
  Span text, starts, pages;
  Id page = missing, begin = 0, row = 0, stop = 0;
  audit::Supplied prior;
  std::unordered_map<Id, std::vector<Id>> sites;
  Article(const Text &source, Span p)
      : text(source.words.view()), starts(source.starts.view()), pages(p),
        prior(text) {}
  Span request(const Query &q) {
    Id old = stop;
    if (page != pages[q.row]) {
      page = pages[q.row];
      begin = starts[std::lower_bound(pages.begin(), pages.end(), page) -
                     pages.begin()];
      sites.clear();
      old = begin;
    }
    row = starts[q.row];
    stop = row + q.visible;
    require(q.length == h && old < stop && stop == q.n + q.row + 3 &&
                stop + h < starts[q.row + 1],
            "Bad position in interval questions");
    for (Id p = old; p < stop; ++p)
      if (text[p]) {
        prior.advance(p, p == begin);
        sites[text[p]].push_back(p);
      }
    return text.subspan(stop, h);
  }
  std::array<Profiles, 2> search(Span target, bool pilot) const {
    std::array<Profiles, 2> found{};
    for (int edge : {0, 1}) {
      auto it = sites.find(edge ? target.back() : target.front());
      if (it == sites.end())
        continue;
      auto five = edge ? target.last(anchor) : target.first(anchor);
      for (Id origin : it->second) {
        Id offset = edge ? anchor - 1 : 0;
        if (origin < offset + begin || origin - offset + anchor > stop)
          continue;
        if (!std::equal(five.begin(), five.end(),
                        text.begin() + origin - offset))
          continue;
        if (origin < row)
          at(text, origin, edge, begin, row, target, found[0]);
        else
          at(text, origin, edge, row, stop, target, found[1]);
      }
    }
    if (pilot) {
      found[0].check(brute(text, begin, row, target));
      found[1].check(brute(text, row, stop, target));
    }
    return found;
  }
};

void run(Source source, bool pilot, const Path &in, const Path &out) {
  Text input(source.target());
  File<Id> pages(source.target() / "pages");
  File<Literal> literal(source.table("literal", "one"));
  File<Query> queries(in);
  Training training(source);
  Article article(input, pages.view());
  std::ofstream report(out);
  report.exceptions(std::ios::badbit | std::ios::failbit);
  report << "number\tmissing";
  for (auto key : {"T", "E", "P"})
    for (auto field : {"any", "internal", "single", "where", "left", "code"})
      report << '\t' << key << '_' << field;
  report << '\n';
  for (auto &q : queries.view()) {
    auto target = article.request(q);
    Id left = 0, absent = 0;
    for (Id k = 1; k <= h; ++k) {
      Id t = literal[q.n + k].width;
      if (t >= k)
        left = k;
      if (k > 1 && t < 2 && !article.prior.contains(target.subspan(k - 2, 2)))
        absent |= 1u << (k - 2);
    }
    Id right = literal[q.n + h].width;
    require(left < h && right < h, "Original passage in training");
    auto a = training.search(target, left, right, pilot);
    auto [b, c] = article.search(target, pilot);
    if (absent &&
        std::bit_width(absent) - 1u - std::countr_zero(absent) > max_change)
      require(!(a.any | b.any | c.any),
              "Separated pairs in an interval witness");
    report << q.n << '\t' << absent;
    for (auto &record : {a, b, c})
      record.output(report);
    report << '\n';
  }
  report.close();
  std::cout << queries.size() << " new twelves, " << training.cache.size()
            << " training triples, " << training.candidates << " candidates, "
            << training.flanks << " complete anchors\n";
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
