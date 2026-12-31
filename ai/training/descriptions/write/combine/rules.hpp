#pragma once
#include "../breadth/choose.hpp"
#include <set>

namespace combine {
using namespace descriptions;
inline constexpr Id active_limit = 64, test_limit = 8;

struct Placement {
  Move m;
  Id after;
  Id stop() const { return after + m.w; }
};

struct Page {
  const Proposal &q;
  Span prompt, prior, raw_name, name;
  Moves all;
  std::vector<Placement> placed;
  Page(const breadth::Rows &rows, const Proposal &source)
      : q(source), prompt(rows.visible), prior(rows.data.prose(q.s.page)),
        raw_name(source.text[raw]), name(source.text[less]),
        all(differences(prompt, prior, raw_name)) {
    auto todo = choose(all, 2);
    int delta = 0;
    for (auto &m : todo) {
      Id offset = Id(int(m.d) + delta);
      require(same(name.subspan(offset, m.w), prompt.subspan(m.x, m.w)),
              "Lost placement");
      placed.push_back({m, offset});
      delta += int(m.w) - int(m.v);
    }
    require(same(name, transfer(prompt, raw_name, todo)),
            "Different two-flank transfer");
  }

  bool free(Id a, Id n, const Move &offer) const {
    for (auto &[m, pos] : placed)
      if ((pos < a + n && a < pos + m.w) ||
          (m.x < offer.x + offer.w && offer.x < m.x + m.w))
        return false;
    return true;
  }

  // An unchanged column is forced because the first words of the two
  // sides of every allowed exchange differ. Recurse only on mismatches.
  bool match(Span target, Id d, Id t, Moves &used) const {
    while (d < raw_name.size() && t < target.size() &&
           raw_name[d] == target[t]) {
      ++d;
      ++t;
    }
    if (d == raw_name.size() || t == target.size())
      return d == raw_name.size() && t == target.size();
    for (auto &m : all) {
      if (m.d != d || m.w > target.size() - t ||
          !same(target.subspan(t, m.w), prompt.subspan(m.x, m.w)) ||
          std::ranges::any_of(used, [&](auto &s) { return s.crosses(m); }))
        continue;
      require(m.agreement() >= 2, "Weak exchange");
      used.push_back(m);
      bool ok = match(target, d + m.v, t + m.w, used);
      used.pop_back();
      if (ok)
        return true;
    }
    return false;
  }

  bool can_write(Span target) const {
    Moves used;
    return match(target, 0, 0, used);
  }

  Id broken(Span part) const {
    Id n = 0;
    for (Id word : part)
      if (std::ranges::find(prompt, word) == prompt.end() &&
          std::ranges::find(prior, word) != prior.end())
        ++n;
    return n;
  }
};

struct Sources {
  std::vector<Page> pages;
  Seq changing;
  std::set<Seq> familiar;
  Id active = 0;
  explicit Sources(const breadth::Rows &rows) {
    pages.reserve(rows.pages.size());
    for (auto &q : rows.pages) {
      Id i = pages.size();
      auto &p = pages.emplace_back(rows, q);
      if (!p.placed.empty()) {
        ++active;
        if (changing.size() < active_limit)
          changing.push_back(i);
      }
      for (Variant k : {raw, less, repeated})
        familiar.insert(q.text[k]);
    }
  }
  bool single(Span target) const {
    return std::ranges::any_of(pages,
                               [&](auto &x) { return x.can_write(target); });
  }
  const Page &find(Id id) const {
    auto s = std::ranges::find(pages, id, [](auto &x) { return x.q.s.page; });
    require(s != pages.end(), "No donor");
    return *s;
  }
};

inline Written best(const breadth::Rows &rows, const Written &fallback) {
  auto pool = filter(rows.pages, less, {}, Filter::all);
  auto supported = rows.prefer(pool, breadth::Prefer::linked);
  return rows.elect(supported, breadth::Count::positions, fallback);
}

struct Anchor {
  Id a = 0, b = 0, width = 0, gap = 0, edges = 0;
  auto rank() const {
    return std::tuple{width, missing - gap, edges, missing - a, missing - b};
  }
};

// T must fall inside an unchanged interval on both sides of the join.
inline Anchor anchor(const Page &l, const Page &r) {
  auto &left = l.placed;
  auto &right = r.placed;
  Id begin = left.front().stop();
  Id end = left.size() == 1 ? l.name.size() : left[1].after;
  Id lower = right.size() == 1 ? 0 : right[right.size() - 2].stop();
  Id upper = right.back().after;
  Anchor result;
  for (Id a = begin; a < end; ++a)
    for (Id b = lower; b < upper; ++b) {
      if (l.name[a] != r.name[b])
        continue;
      Id n = 1;
      while (a + n < end && b + n < upper && l.name[a + n] == r.name[b + n])
        ++n;
      Anchor t{a, b, n, (a - begin) + (upper - b - n),
               Id(a == b) + Id(l.name.size() - a == r.name.size() - b)};
      if (t.rank() > result.rank())
        result = t;
    }
  return result;
}

struct Pair {
  Id left, right;
  Anchor t;
  Id breaks, agreement;
  auto rank() const {
    return std::tuple{t.rank(), agreement, missing - left, missing - right};
  }
};
struct Vote {
  Id count = 0;
  Pair best{};
  void cast(Pair trial) {
    if (!count || trial.breaks < best.breaks ||
        (trial.breaks == best.breaks && trial.rank() > best.rank()))
      best = trial;
    ++count;
  }
  auto rank() const {
    return std::tuple{missing - best.breaks, count, best.rank()};
  }
};

inline bool unique(Span sequence, Span part) {
  auto first = std::ranges::search(sequence, part);
  require(!first.empty(), "Omitted interval");
  return std::ranges::search(first.begin() + 1, sequence.end(), part.begin(),
                             part.end())
      .empty();
}

struct Assembly {
  using Table = std::map<Seq, Vote>;
  Table votes;
  std::vector<const Table::value_type *> order;
  Id n = 0, formed = 0, checked = 0;
  const Table::value_type *novel = nullptr, *exclusive = nullptr;

  void meet(const Sources &s, Id a, Id b) {
    if (a == b)
      return;
    auto &l = s.pages[a];
    auto &r = s.pages[b];
    auto &x = l.placed.front().m;
    auto &z = r.placed.back().m;
    if (x.x < z.x + z.w && z.x < x.x + x.w)
      return;
    auto first = l.prompt.subspan(x.x, x.w);
    auto last = r.prompt.subspan(z.x, z.w);
    if (includes(l.raw_name, last) || includes(l.name, last) ||
        includes(r.raw_name, first) || includes(r.name, first))
      return;
    auto t = anchor(l, r);
    if (!t.width)
      return;
    Span prefix = l.name.first(t.a + t.width),
         suffix = r.name.subspan(t.b + t.width);
    Seq words = copy(prefix);
    words.insert(words.end(), suffix.begin(), suffix.end());
    if (!unique(words, first) || !unique(words, last))
      return;
    ++n;
    votes[words].cast({a, b, t, l.broken(prefix) + r.broken(suffix),
                       x.agreement() + z.agreement()});
  }
  explicit Assembly(const Sources &s) {
    for (Id a : s.changing)
      for (Id b : s.changing)
        meet(s, a, b);
    for (auto &v : votes)
      order.push_back(&v);
    std::ranges::sort(order, [](auto *a, auto *b) {
      return a->second.rank() > b->second.rank();
    });
    for (auto *v : order)
      if (!s.familiar.contains(v->first)) {
        ++formed;
        if (!novel)
          novel = v;
        if (!exclusive && checked < test_limit) {
          ++checked;
          if (!s.single(v->first))
            exclusive = v;
        }
      }
  }
};

inline void add(Seq &text, Span words) {
  text.insert(text.end(), words.begin(), words.end());
}

// Compare exactly the same join while varying only its two transferred slots.
struct Parts {
  Span head, first, old_first, between_left, between_right, last, old_last,
      tail;
  Parts(const Page &l, const Page &r, Anchor t) {
    auto &x = l.placed.front();
    auto &z = r.placed.back();
    head = l.name.first(x.after);
    first = l.prompt.subspan(x.m.x, x.m.w);
    old_first = l.raw_name.subspan(x.m.d, x.m.v);
    between_left = l.name.subspan(x.stop(), t.a + t.width - x.stop());
    between_right = r.name.subspan(t.b + t.width, z.after - t.b - t.width);
    last = r.prompt.subspan(z.m.x, z.m.w);
    old_last = r.raw_name.subspan(z.m.d, z.m.v);
    tail = r.name.subspan(z.stop());
  }
  Seq make(Span a, Span b) const {
    Seq out = copy(head);
    add(out, a);
    add(out, between_left);
    add(out, between_right);
    add(out, b);
    add(out, tail);
    return out;
  }
};
} // namespace combine
