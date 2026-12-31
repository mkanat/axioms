// At an ordinary-source interval [u,d), observe both ends and ask
// whether the next two Simple positions come from d rather than u.
#pragma once
#include "position.hpp"
namespace prose_pair {
enum Shape : Id { inside, leftward, leading, following, both, shapes };
inline constexpr std::array shape_name{"inside", "left", "leading", "following",
                                       "both"};
struct Template {
  Shape shape;
  Id x, y, p, q;
  auto operator<=>(const Template &) const = default;
};
struct Hash {
  size_t operator()(const Template &k) const {
    Big val = k.shape;
    for (Id t : {k.x, k.y, k.p, k.q})
      val = val * 1000003 + t;
    return val ^ (val >> 32);
  }
};
inline Template form(Row a, Id u, Id d, Shape op) {
  Id p = 0, q = 0;
  if (op == leading)
    p = a[u - 1];
  if (op == leftward || op == both)
    p = a[u + 1];
  if (op == following || op == both)
    q = a[d];
  return {op, a[u], a[d - 1], p, q};
}
inline bool valid(Shape k, Id width) {
  return width >= 2 && ((k != leftward && k != both) || width >= 3);
}
struct Evidence {
  Id previous = pass, seen = 0, yes = 0;
  std::vector<std::pair<Id, Id>> widths;
  std::vector<Id> words;
  Id most = 0, first = pass;
  // While screening, only require distinct pages. In the second pass
  // re-count the first eligible observation per page including failures.
  void seed(Id page) {
    if (page != previous)
      ++yes;
    previous = page;
  }
  void record(Id page, bool hit, Id k, Id next) {
    if (page == previous)
      return;
    previous = page;
    ++seen;
    if (!hit)
      return;
    if (!yes)
      first = page;
    ++yes;
    words.push_back(next);
    for (auto &[n, count] : widths)
      if (n == k) {
        ++count;
        return;
      }
    widths.emplace_back(k, 1);
  }
  void finish() {
    Id best = 0;
    for (auto [n, count] : widths)
      if (count > best) {
        most = n;
        best = count;
      }
    std::ranges::sort(words);
    words.erase(std::unique(words.begin(), words.end()), words.end());
  }
  bool novel(Id w) const {
    return !std::binary_search(words.begin(), words.end(), w);
  }
};
struct Landing {
  Id pos = 0;
  Shape shape = inside;
  const Evidence *evidence = nullptr;
  bool ok() const { return evidence != nullptr; }
  Id at_word(Row a) const { return ok() ? a[pos] : pass; }
  Id modal(Row a, Origin o) const {
    return ok() && o.a + evidence->most <= a.size()
               ? at(a, o.a + evidence->most)
               : pass;
  }
  void consider(Id d, Shape mode, const Evidence &trial) {
    auto preferred = [&](Id candidate, Shape s, const Evidence &e) {
      return std::tuple{s == inside ? 0u
                        : s == both ? 2u
                                    : 1u,
                        e.yes, pass - e.seen, pass - candidate};
    };
    if (!ok() || preferred(d, mode, trial) > preferred(pos, shape, *evidence)) {
      pos = d;
      shape = mode;
      evidence = &trial;
    }
  }
};
struct Landings {
  Landing two, always, same, joined, any, high;
};
struct Gap {
  std::unordered_map<Template, Evidence, Hash> edges;
  std::unordered_map<Id, Evidence> heads;
  Words times;
  Id stamp = 0;
  template <class Fn> void spans(Row text, Id from, Fn fn) {
    // First occurrence of each right edge at a displacement from two
    // through 64. All candidates leave at least the landing word itself.
    if (++stamp == pass) {
      std::ranges::fill(times, 0);
      stamp = 1;
    }
    if (!from || from + 2 >= text.size())
      return;
    for (Id d = from + 2; d < text.size() && d <= from + maximum; ++d) {
      auto right = text[d - 1];
      if (right < times.size()) {
        if (times[right] == stamp)
          continue;
        times[right] = stamp;
      } else
        continue;
      fn(d);
    }
  }
  static bool matches(Row a, Row b, Id from, Id to, Id cut) {
    return cut < b.size() && a[from] != b[cut] && a[to] == b[cut] &&
           at(a, to + 1) == at(b, cut + 1);
  }
  explicit Gap(const Books &data, size_t size) : times(size) {
    for (bool prepare : {true, false}) {
      for (Id page = 0; page < data.size(); ++page) {
        auto &a = data[page].source;
        auto &b = data[page].target;
        Origin o;
        for (Id t = 1; t <= b.size(); ++t) {
          Row prefix = Row(b).first(t);
          o.extend(a, prefix);
          if (!o.aligned(prefix) || o.a + 2 >= a.size())
            continue;
          if (prepare && (t == b.size() || a[o.a] == b[t]))
            continue;
          Id first = 0;
          spans(a, o.a, [&](Id d) {
            bool hit = matches(a, b, o.a, d, t);
            if (hit && !first)
              first = d;
            if (prepare && !hit)
              return;
            for (auto kind : {inside, leftward, leading, following, both}) {
              if (!valid(kind, d - o.a))
                continue;
              auto k = form(a, o.a, d, kind);
              if (prepare)
                edges[k].seed(page);
              else {
                auto it = edges.find(k);
                if (it == edges.end()) {
                  if (kind == inside)
                    break; // Every longer candidate also entails this pair.
                  continue;
                }
                it->second.record(page, hit, d - o.a, a[d]);
              }
            }
          });
          if (!prepare)
            heads[a[o.a]].record(page, first != 0, first ? first - o.a : 0,
                                 first ? a[first] : 0);
        }
      }
      if (prepare) {
        std::erase_if(edges,
                      [](const auto &entry) { return entry.second.yes < 2; });
        for (auto &[_, e] : edges)
          e = {};
      }
    }
    for (auto &[_, e] : edges)
      e.finish();
    for (auto &[_, e] : heads)
      e.finish();
  }
  Landings ask(Row a, Row prefix, Origin o) {
    Landings out;
    if (!o.aligned(prefix) || !o.a)
      return out;
    spans(a, o.a, [&](Id d) {
      for (auto kind : {inside, leftward, leading, following, both}) {
        if (!valid(kind, d - o.a))
          continue;
        auto i = edges.find(form(a, o.a, d, kind));
        if (i == edges.end()) {
          if (kind == inside)
            break;
          continue;
        }
        auto &e = i->second;
        if (e.yes < 3)
          continue;
        bool variation = e.widths.size() > 1, more = e.yes * 2 > e.seen;
        if (kind == inside) {
          if (variation)
            out.always.consider(d, kind, e);
          if (more)
            out.same.consider(d, kind, e);
          if (variation && more)
            out.two.consider(d, kind, e);
        }
        if (more) {
          out.any.consider(d, kind, e);
          if (variation)
            out.joined.consider(d, kind, e);
          if (e.yes * 3 >= e.seen * 2)
            out.high.consider(d, kind, e);
        }
      }
    });
    return out;
  }
  Id first(Row a, Origin o) const {
    auto it = heads.find(at(a, o.a));
    if (it == heads.end() || it->second.yes < 3)
      return pass;
    return at(a, o.a + it->second.most);
  }
};
} // namespace prose_pair
