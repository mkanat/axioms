// Change counting units without changing an issued reply.
#pragma once
#include "../../../position.hpp"
#include <algorithm>
#include <array>
#include <ostream>
#include <string_view>
#include <vector>

namespace audit {
using prose::Id;
using prose::missing;

struct Effect {
  bool before = false, after = false;
};

struct Counts {
  Id n = 0, before = 0, after = 0, gain = 0, loss = 0;
  void add(Effect e) {
    ++n;
    before += e.before;
    after += e.after;
    gain += e.after && !e.before;
    loss += e.before && !e.after;
  }
  Counts &operator-=(const Counts &b) {
    n -= b.n;
    before -= b.before;
    after -= b.after;
    gain -= b.gain;
    loss -= b.loss;
    return *this;
  }
  void write(std::ostream &stream, const char *name) const {
    if (before + gain != after + loss || gain + before > n || gain > after ||
        loss > before)
      throw std::logic_error("Inconsistent paired counts");
    stream << name << '\t' << n << '\t' << before << '\t' << after << '\t'
           << gain << '\t' << loss << '\n';
  }
};

// Tally both "first in the unit" and "at least one in the unit". Traversal
// is by context, so article-level first must use the original request number.
struct Unit {
  Id first = missing;
  Effect retained, any;
  void add(Id request, Effect e) {
    if (request < first) {
      first = request;
      retained = e;
    }
    any.before |= e.before;
    any.after |= e.after;
  }
  void collect(Counts &one, Counts &ever) const {
    if (first != missing) {
      one.add(retained);
      ever.add(any);
    }
  }
};

struct Frequent {
  Id start = missing;
  Counts size;
  bool earlier(const Frequent &x) const {
    if (size.n != x.size.n)
      return size.n > x.size.n;
    return start < x.start;
  }
};

class Units {
  enum Index {
    ALL,
    PAIR,
    KEY,
    ARTICLE,
    EVER_PAIR,
    EVER_KEY,
    EVER_ARTICLE,
    OMIT,
    SIZE
  };
  std::array<Counts, SIZE> totals{};
  std::array<Frequent, 3> largest{};
  std::vector<Unit> articles;
  Unit pair, key;
  Counts current;

public:
  explicit Units(Id pages) : articles(pages) {}
  void add(Id i, Id p, Effect e) {
    totals[ALL].add(e);
    pair.add(i, e);
    key.add(i, e);
    articles[p].add(i, e);
    current.add(e);
  }
  void close_pair() {
    pair.collect(totals[PAIR], totals[EVER_PAIR]);
    pair = {};
  }
  void close_key() {
    key.collect(totals[KEY], totals[EVER_KEY]);
    Frequent next{key.first, current};
    for (auto &other : largest) {
      if (next.earlier(other))
        std::swap(next, other);
    }
    key = {};
    current = {};
  }
  void write(std::ostream &stream, std::string_view name) {
    for (auto &page : articles)
      page.collect(totals[ARTICLE], totals[EVER_ARTICLE]);
    totals[OMIT] = totals[ALL];
    for (const auto &x : largest)
      totals[OMIT] -= x.size;
    static constexpr std::array<const char *, SIZE> names{
        "cuts",     "first_pair",  "first_context", "first_article",
        "any_pair", "any_context", "any_article",   "omit_three"};
    for (Id i = 0; i < SIZE; ++i) {
      stream << name;
      totals[i].write(stream, names[i]);
    }
  }
};

struct Support {
  Id pages, answers, author, before, after;
  Id first, control, first_before, first_after;
  bool operator==(const Support &) const = default;
};

struct Record {
  Id i, page, flags;
  std::array<Support, 2> evidence;
};
static_assert(sizeof(Record) == 21 * sizeof(Id));

// Keep membership fixed when subtracting nested article counts. Repeated
// means an outside occurrence of the opening, regardless of the reply.
class Panels {
  static constexpr std::array<const char *, 4> groups{
      "miss", "repeated_miss", "new_miss", "letters_miss"};
  std::vector<Units> units;
  static Id index(Id screen, Id group, Id min) {
    return (screen * groups.size() + group) * 2 + min - 1;
  }

public:
  explicit Panels(Id pages) {
    units.reserve(4 * groups.size());
    for (Id j = 0; j < 4 * groups.size(); ++j)
      units.emplace_back(pages);
  }
  void enter(const Record &r, const Record *subtract) {
    if (r.flags & 24)
      return;
    for (Id c = 0; c < (r.flags & 32 ? 2u : 1u); ++c) {
      auto s = r.evidence[c];
      if (subtract) {
        s.before -= subtract->evidence[c].before;
        s.after -= subtract->evidence[c].after;
      }
      std::array<bool, groups.size()> keep{true, s.pages > 0, bool(r.flags & 2),
                                           bool(r.flags & 4)};
      for (Id g = 0; g < keep.size(); ++g) {
        if (!keep[g])
          continue;
        for (Id m : {1, 2})
          units[index(c, g, m)].add(r.i, r.page, {s.before >= m, s.after >= m});
      }
    }
  }
  void close(bool end_key) {
    for (auto &x : units) {
      x.close_pair();
      if (end_key)
        x.close_key();
    }
  }
  void write(std::ostream &out, std::string_view view, Id h) {
    for (Id c : {0, 1})
      for (Id g = 0; g < groups.size(); ++g)
        for (Id m : {1, 2}) {
          std::string name = std::to_string(h) + "\t" + std::string(view) +
                             (c ? "\tclear\t" : "\tall\t") + groups[g] + "\t" +
                             std::to_string(m) + "\t";
          units[index(c, g, m)].write(out, name);
        }
  }
};
} // namespace audit
