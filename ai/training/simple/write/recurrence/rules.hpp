// Conditions for continuing a Collection or introducing a new Mass.
#pragma once
#include "../writer.hpp"
#include <unordered_set>

namespace recurrent {
using namespace prose_pair;
enum Method2 : Id {
  original,
  chosen,
  echo,
  registered,
  word,
  reject,
  lax,
  insert,
  broad,
  never,
  guard,
  guard_lax,
  restore,
  pool,
  repeat,
  restore_guard,
  count
};
constexpr std::array labels{"copy",    "paired", "echo",   "registered",
                            "word",    "reject", "lax",    "insert",
                            "broad",   "never",  "guard",  "guard_lax",
                            "restore", "pool",   "repeat", "restore_guard"};
static_assert(labels.size() == count);
inline bool contains(Row a, Id x) { return std::ranges::find(a, x) != a.end(); }

struct Movement {
  // Distances are between the ends of the two putative Collections.
  Id d = 0;
  bool exact = false, repeated = false, single = false, in_source = false;
  Id mask() const {
    return Id(exact) + 2 * Id(repeated) + 4 * Id(single) + 8 * Id(in_source);
  }
};
struct Matrix {
  std::unordered_set<Big> words;
  std::unordered_map<Big, Words> pairs;
  void add(Row t) {
    for (Id j = 1; j < t.size(); ++j)
      for (Id i = 0; i < j; ++i)
        if (t[i] == t[j]) {
          words.insert(key(t[i], j - i));
          if (i && t[i - 1] == t[j - 1])
            pairs[key(t[i - 1], t[i])].push_back(j - i);
        }
  }
  void finish() {
    for (auto &[_, v] : pairs) {
      std::ranges::sort(v);
      v.erase(std::unique(v.begin(), v.end()), v.end());
    }
  }
  Movement ask(Row a, Row p, Id y) const {
    Movement out;
    if (p.size() < 2 || y == end || y == pass)
      return out;
    Id x = p.back();
    for (Id i = p.size() - 1; i > 0; --i)
      if (p[i - 1] == x && p[i] == y) {
        out.d = p.size() - i;
        break;
      }
    if (!out.d)
      return out;
    out.single = words.contains(key(y, out.d));
    auto group = pairs.find(key(x, y));
    if (group != pairs.end()) {
      out.repeated = true;
      out.exact = std::ranges::binary_search(group->second, out.d);
    }
    for (Id i = 0; i < a.size(); ++i)
      if (a[i] == y) {
        bool prior = i >= out.d && a[i - out.d] == y;
        out.single |= prior;
        if (i && a[i - 1] == x) {
          out.repeated |= out.in_source;
          out.in_source = true;
          out.exact |= prior && i > out.d && a[i - out.d - 1] == x;
        }
      }
    return out;
  }
};

struct Introduction {
  bool required = false;
  Id long_count = 0, short_count = 0;
};
class Introductions {
  const Books &books;
  std::vector<Site> sites;
  Id value(Site s) const { return books[s.page].target[s.b]; }
  Id previous(Site s, Id j) const { return left(books[s.page].target, s.b, j); }

public:
  explicit Introductions(const Books &examples) : books(examples) {
    for (Id i = 0; i < books.size(); ++i) {
      Row a = books[i].source, b = books[i].target;
      for (Id j = 0; j < b.size(); ++j)
        if (!contains(a, b[j]) && !contains(b.first(j), b[j]))
          sites.push_back({i, j});
    }
    std::sort(sites.begin(), sites.end(), [&](Site l, Site r) {
      Id x = value(l), y = value(r);
      if (x != y)
        return x < y;
      for (Id j = 1;; ++j) {
        Id a = previous(l, j), b = previous(r, j);
        if (a != b)
          return a < b;
        if (a == start)
          return l < r;
      }
    });
  }
  Introduction ask(Row a, Row p, Id y, Id depth) const {
    if (y == end || y == pass || contains(a, y) || contains(p, y))
      return {};
    Introduction found{true, 0, 0};
    Range full{0, Id(sites.size())};
    auto r = full.keep(sites, y, [&](Site s) { return value(s); });
    for (Id j = 1; j <= depth; ++j) {
      r = r.keep(sites, left(p, p.size(), j),
                 [&](Site s) { return previous(s, j); });
      if (!r.size())
        break;
      if (j == 1)
        found.short_count = r.size();
      if (j == depth)
        found.long_count = r.size();
    }
    return found;
  }
};

struct Previous {
  Id proposed = pass, d = 0, form = 0;
};
inline Previous previous(Row a, Row p) {
  if (p.size() < 2)
    return {};
  Id i = p.size() - 1, x = p[i];
  while (i && p[i - 1] != x)
    --i;
  if (!i)
    return {};
  Id y = p[i], d = p.size() - i;
  Id nx = 0, nc = 0;
  for (Id j = 0; j < a.size(); ++j)
    if (a[j] == x) {
      ++nx;
      nc += at(a, j + 1) == y;
    }
  Id width = 1;
  while (width < 3 && width < i && p[i - 1 - width] == p[p.size() - 1 - width])
    ++width;
  Id state = std::min(nx, 2u) * 3 + std::min(nc, 2u);
  state = (state * 2 + Id(nx && nx == nc)) * 4 + width;
  return {y, d, state};
}
struct Evidence2 {
  Id last = pass, hits = 0, n = 0;
  void observe(Id page, bool hit) {
    if (last == page)
      return;
    last = page;
    ++n;
    hits += hit;
  }
  bool accept() const { return hits >= 3 && hits * 2 > n; }
};
struct Returns {
  std::unordered_map<Big, Evidence2> groups;
  void add(Id page, Row a, Row t) {
    for (Id n = 2; n <= t.size(); ++n) {
      auto sample = previous(a, t.first(n));
      if (sample.proposed == pass)
        continue;
      for (Id d : {sample.d, 0u})
        groups[key(sample.form, d)].observe(page, sample.proposed == at(t, n));
    }
  }
  bool accepted(Previous p, Id d) const {
    auto group = groups.find(key(p.form, d));
    return group != groups.end() && group->second.accept();
  }
};

struct Advice2 {
  std::array<Id, count> words;
  Movement prior;
  Introduction added;
  Previous shown;
};
class Engine {
  Writer paired_writer;
  Matrix matrix;
  Returns training;
  Introductions requests;

public:
  Engine(const Books &examples, Alphabet &abc)
      : paired_writer(examples, abc, "-", {license_near, concur}),
        requests(examples) {
    for (Id i = 0; i < examples.size(); ++i) {
      auto &pair = examples[i];
      matrix.add(pair.target);
      training.add(i, pair.source, pair.target);
    }
    matrix.finish();
  }
  Advice2 ask(Row a, Row p, Origin o) {
    auto view = paired_writer.think(a, p, o);
    auto answer = paired_writer.answer(a, p, view);
    Id proposed = answer[paired], source = answer[copy];
    Advice2 trial;
    auto &v = trial.words;
    v.fill(proposed);
    v[original] = source;
    auto m = trial.prior = matrix.ask(a, p, proposed);
    auto replacement = matrix.ask(a, p, source);
    auto evidence = trial.added =
        requests.ask(a, p, proposed, view.target_vote.width);
    auto repeat_ok = [](Method2 met, Movement held) {
      if (!held.d)
        return true;
      switch (met) {
      case reject:
        return false;
      case registered:
        return held.repeated;
      case word:
        return held.single;
      case lax:
      case guard_lax:
        return held.exact || held.in_source;
      case echo:
      case guard:
        return held.exact;
      default:
        return true;
      }
    };
    auto new_ok = [&](Method2 method) {
      if (!evidence.required)
        return true;
      switch (method) {
      case never:
        return false;
      case insert:
      case guard:
      case guard_lax:
        return evidence.long_count >= 3;
      case broad:
        return evidence.short_count >= 3;
      default:
        return true;
      }
    };
    for (Id i = echo; i <= guard_lax; ++i) {
      auto met = Method2(i);
      if (!new_ok(met) || !repeat_ok(met, m))
        v[i] = repeat_ok(met, replacement) ? source : pass;
    }
    auto candidate = trial.shown = previous(a, p);
    v[restore_guard] = v[guard_lax];
    if (candidate.proposed != pass) {
      if (training.accepted(candidate, candidate.d))
        v[restore] = v[restore_guard] = candidate.proposed;
      if (training.accepted(candidate, 0))
        v[pool] = candidate.proposed;
      v[repeat] = candidate.proposed;
    }
    return trial;
  }
};
} // namespace recurrent
