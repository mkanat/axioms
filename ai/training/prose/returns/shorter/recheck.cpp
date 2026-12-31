// Audit the second writer by direct alignment, independent nomination,
// grouping and counts. Every supplied donor is checked. A fixed sample
// including openings with no proposals repeats the entire search.
#include "reopen.hpp"
#include <iostream>
#include <map>
#include <set>

namespace {
using namespace shorter;
using Slot = std::tuple<Id, Id, Id>;

struct Totals {
  Pair first{};
  Id sites = 0;
  std::set<Id> pages;
  std::set<std::vector<Id>> spellings;

  void add(const Pair &d, Span z, Id page) {
    if (!sites || d.p < first.p)
      first = d;
    ++sites;
    pages.insert(page);
    spellings.emplace(z.begin(), z.end());
  }

  bool better(const Totals &other) const {
    return pages.size() > other.pages.size() ||
           (pages.size() == other.pages.size() && first.p < other.first.p);
  }

  void verify(const Evidence &e, Id n) const {
    require(n == sites && e.pages == pages.size() &&
                e.varied() == (pages.size() > 1 && spellings.size() > 1),
            "Incorrect votes");
  }
};

struct Audit {
  literal::Training train;
  Span t;
  File<uint8_t> letters;
  File<Literal> three;
  File<Reopened> output;
  Open input;
  bool pilot;
  Wide searches = 0, found = 0, sites = 0, witnesses = 0;
  Audit(Source s, Path file, bool small)
      : train(s.index(), s.dir() / "train" / "pages"), t(train.text),
        letters(s.target() / "letters"), three(s.table("literal", "three")),
        output(file), input(s), pilot(small) {}

  bool valid(Span z) const {
    if (!z.size() || z.size() > 5 || !letters[z.front()] || !letters[z.back()])
      return false;
    for (Id w : z)
      if (letters[w] && (w + 1 >= train.counts.size() ||
                         Wide(train.counts[w + 1] - train.counts[w]) * 3100 <
                             train.positions.size()))
        return true;
    return false;
  }

  // Assume that j and x are in the same paragraphs as their origins.
  // The earlier fragments must match both neighbors. Recover how far
  // that agreement extends without consulting a saved source alignment.
  Pair align(const Prompt &q, Id c, Id x, Id w, Mark m) const {
    auto [p, j, v, h] = m;
    Id a = q.cut - c, b = p + 1 - c;
    auto r = q.prefix;
    if (j + v > b || x + w > a || ((x + w == a) != (j + v == b)) ||
        (x ? r[x - 1] : 0) != t[j - 1] || r[x + w] != t[j + v])
      return {};
    Id l = x, k = j;
    while (l && r[l - 1] == t[k - 1]) {
      --l;
      --k;
    }
    Id n = x + w, z = j + v;
    while (n < a && z < b && r[n] == t[z]) {
      ++n;
      ++z;
    }
    bool same = std::ranges::equal(r.subspan(x, w), t.subspan(j, v));
    auto flags = uint8_t((!l && !t[k - 1]) + 2 * (n == a && z == b) + 4 * same);
    return {q.number,  p,          x,          j,          x - l,
            n - x - w, uint8_t(w), uint8_t(v), uint8_t(h), flags};
  }
  static auto rank(const Pair &d) {
    return std::tuple(!d.joined(), -int(d.left + d.right + d.start()), d.h,
                      d.v + d.w, d.w, -int64_t(d.x), -int64_t(d.y));
  }

  Reply reply(const Pair &d) const {
    Reply key{};
    Id k = 0;
    for (Id i = 0; i < d.h; ++i)
      key[k++] = t[d.p + 1 + i];
    for (Id i = 0; i < d.w && k < horizon; ++i)
      key[k++] = label + d.x + i;
    Id next = d.p + 1 + d.h + d.v;
    while (k < horizon && t[next])
      key[k++] = t[next++];
    return key;
  }

  void inspect(const Prompt &q, Id c, Span excluded, const Proposal &p) {
    auto &d = p.d;
    auto mark = [&](Mark m, bool vote) {
      ++witnesses;
      require(
          m.p && m.z >= 2 && m.h < horizon && m.v >= 1 && m.v <= 5 &&
              m.z + m.v <= m.p + 1 - c && m.second() + m.v < t.size() &&
              std::ranges::find(excluded, train.pages.at(m.p)) ==
                  excluded.end() &&
              std::ranges::equal(q.prefix.last(c), t.subspan(m.p + 1 - c, c)) &&
              std::ranges::equal(t.subspan(m.z, m.v),
                                 t.subspan(m.second(), m.v)) &&
              std::find(t.data() + m.z, t.data() + m.second() + m.v, 0u) ==
                  t.data() + m.second() + m.v &&
              valid(t.subspan(m.z, m.v)) && valid(q.prefix.subspan(d.x, d.w)),
          "Invalid external article");
      auto e = align(q, c, d.x, d.w, m);
      require(e.p && !e.unchanged() && (!vote || reply(d) == reply(e)),
              "Unmatched substitution");
      return e;
    };
    auto e = mark({d.p, d.y, d.v, d.h}, true);
    require(e.left == d.left && e.right == d.right && e.flags == d.flags &&
                d.number == q.number && reply(d) == moved(t, d),
            "Invalid winner");
    for (auto a : {&p.placement, &p.whole}) {
      bool vote = a == &p.whole;
      mark(a->first, vote);
      if (a->second.p) {
        mark(a->second, vote);
        require(train.pages.at(a->first.p) != train.pages.at(a->second.p) &&
                    !std::ranges::equal(t.subspan(a->first.z, a->first.v),
                                        t.subspan(a->second.z, a->second.v)),
                "Invalid article variation");
      }
    }
  }

  void repeat(const Prompt &q, const Literal &b, Span excluded,
              const Reopened *r) {
    ++searches;
    Id c = b.width;
    auto wanted = q.prefix.last(c);
    Id n = 0;
    std::map<Slot, Totals> groups;
    std::map<std::pair<Slot, Reply>, Totals> variants;
    Totals all;
    auto at = train.occurrences(wanted.back());
    for (Id i = 1; i <= 2; ++i)
      at = Span(std::ranges::equal_range(at, wanted[c - 1 - i], {},
                                         [&](Id p) { return t[p - i]; }));
    for (Id p : at) {
      if (p + 1 < c || !std::ranges::equal(wanted, t.subspan(p + 1 - c, c)))
        continue;
      ++n;
      auto page = train.pages.at(p);
      if (std::ranges::find(excluded, page) != excluded.end())
        continue;
      ++sites;
      Id start = p + 1 - c;
      while (t[start - 1])
        --start;
      Pair best{};
      for (Id h = 0; h < 6 && t[p + 1 + h]; ++h) {
        Id k = p + 1 + h;
        for (Id j = start; j < p + 1 - c; ++j)
          for (Id v = 1;
               v <= 5 && j + v <= p + 1 - c && t[k + v - 1] == t[j + v - 1];
               ++v) {
            if (!valid(t.subspan(j, v)))
              continue;
            for (Id x = 0; x + c < q.cut; ++x) {
              if ((x ? q.prefix[x - 1] : 0) != t[j - 1])
                continue;
              for (Id w = 1; w <= 5 && x + w + c <= q.cut; ++w) {
                if (!valid(q.prefix.subspan(x, w)))
                  continue;
                auto a = align(q, c, x, w, {p, j, v, h});
                if (a.p && (!best.p || rank(a) < rank(best)))
                  best = a;
              }
            }
          }
      }
      if (!best.p || best.unchanged())
        continue;
      auto z = t.subspan(best.y, best.v);
      Slot slot{best.x, best.w, best.h};
      all.add(best, z, page);
      groups[slot].add(best, z, page);
      variants[{slot, reply(best)}].add(best, z, page);
    }
    require(n == b.n && bool(r) == bool(all.sites), "Missing proposal");
    if (!r)
      return;
    ++found;
    require(r->sites == all.sites && r->articles == all.pages.size() &&
                groups.size() == r->places && variants.size() == r->replies,
            "Inconsistent sites");
    for (auto p : {&r->by_place, &r->by_reply}) {
      auto &d = p->d;
      Slot slot{d.x, d.w, d.h};
      auto &g = groups.at(slot), &v = variants.at({slot, reply(d)});
      g.verify(p->placement, p->at_place);
      v.verify(p->whole, p->on_reply);
      require(v.first.p == d.p && v.first.y == d.y && v.first.v == d.v,
              "Wrong representative");
      if (p == &r->by_place)
        for (auto &[_, other] : groups)
          require(!other.better(g), "Wrong placement winner");
      for (auto &[key, other] : variants)
        if (p == &r->by_reply || key.first == slot)
          require(!other.better(v), "Wrong vote winner");
    }
  }

  void run() {
    Id j = 0;
    for (Id i = 0; i < three.size(); ++i) {
      auto &a = input.one[i], &b = three[i];
      if (!a.count() || !b.count() || a.width <= b.width)
        continue;
      bool sample = pilot || i % 1009 == 0;
      const Reopened *r = j < output.size() && output[j].by_place.d.number == i
                              ? &output[j++]
                              : nullptr;
      if (!sample && !r)
        continue;
      auto q = input.prompt(i);
      auto excluded = input.exclude(i, train.pages);
      if (r) {
        inspect(q, b.width, excluded, r->by_place);
        if (!same(r->by_place, r->by_reply))
          inspect(q, b.width, excluded, r->by_reply);
      }
      if (sample)
        repeat(q, b, excluded, r);
    }
    require(j == output.size(), "Extra proposals");
    std::cout << j << " proposals, " << witnesses << " witness checks, "
              << searches << " repeated searches, " << sites
              << " external sites, " << found << " reproduced choices\n";
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Expected base, split, reopened and pilot|full");
  Audit({argv[1], argv[2]}, argv[3], std::string(argv[4]) == "pilot").run();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
