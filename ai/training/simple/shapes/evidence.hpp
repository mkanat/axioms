// Compare relative positions with the two flanks. All inputs have explicit
// lengths. The mark and position numbers are discovered in Python.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <ranges>
#include <span>
#include <stdexcept>
#include <unordered_map>
#include <vector>

namespace shapes {
using Id = uint32_t;
using Words = std::vector<Id>;
using View = std::span<const Id>;
using Rank = std::array<int, 5>;

inline Words read(std::istream &in) {
  size_t n;
  if (!(in >> n) || n > 10000)
    throw std::runtime_error("Invalid Collection size");
  Words words(n);
  for (Id &w : words)
    if (!(in >> w) || !w)
      throw std::runtime_error("Missing word");
  return words;
}

struct Source {
  Id mark;
  std::vector<bool> letters, rare;
  explicit Source(std::istream &in) {
    Id n;
    if (!(in >> mark >> n) || !mark || mark > n)
      throw std::runtime_error("Invalid inventory");
    letters.resize(n + 1);
    rare.resize(n + 1);
    for (Id i = 1; i <= n; i++) {
      Id l, r;
      if (!(in >> l >> r))
        throw std::runtime_error("Missing Mass properties");
      letters[i] = l;
      rare[i] = r;
    }
  }
  // Unknown spellings are assigned distinct addresses within the prompt.
  // The low bit of an unknown address records the alphabetic flag.
  bool word(Id w) const {
    return w < letters.size() ? letters[w] : bool(w & 1);
  }
  bool distinctive(Id w) const {
    return w < rare.size() ? rare[w] : bool(w & 1);
  }
  bool possible(View t, int i, int j) const {
    return (word(t[i - 2]) || word(t[i - 1])) && (word(t[j]) || word(t[j + 1]));
  }
};

struct Unique {
  Id previous = UINT32_MAX;
  int n = 0;
  void add(Id page) {
    if (page != previous) {
      ++n;
      previous = page;
    }
  }
};

struct Alternative {
  Words inserted;
  Unique seen;
};
struct Occurrence {
  Id page;
  size_t option;
  Words left, right;
};
struct Tally {
  int left = 0, right = 0;
  Rank best{};
  Unique support, both, near, left_top, right_top;
  void observe(Id page, int a, int b) {
    if (!a && !b)
      throw std::logic_error("No agreement");
    if (a && b)
      both.add(page);
    near.add(page);
    if (a > left) {
      left = a;
      left_top = {};
    }
    if (a && a == left)
      left_top.add(page);
    if (b > right) {
      right = b;
      right_top = {};
    }
    if (b && b == right)
      right_top.add(page);
    Rank score{a && b, a + b, std::min(a, b)};
    if (score > best) {
      best = score;
      support = {};
    }
    if (score == best)
      support.add(page);
  }
  Rank joint(int k, int total) const {
    return {best[0], k + best[1], best[2], support.n, total};
  }
  Rank across(int k, int total) const {
    return {left && right, k + left + right, std::min(left, right),
            std::min(left_top.n, right_top.n), total};
  }
  Rank neighbors(int k, int total) const {
    return both.n ? Rank{1, k + 2, both.n, total}
                  : Rank{0, k + 1, near.n, total};
  }
};

inline int shared(View text, int i, View flank, int step) {
  int n = 0;
  for (Id w : flank) {
    if (i < 0 || i >= int(text.size()) || text[i] != w)
      break;
    ++n;
    i += step;
  }
  return n;
}

struct Bucket {
  std::map<Words, size_t> index;
  std::vector<Alternative> alternatives;
  std::vector<Occurrence> sites;
  std::unordered_map<Id, std::vector<Id>> before, after;
  std::vector<Tally> votes;
  std::vector<size_t> touched;
  size_t common = 0;

  void add(Id page, Words left, Words right, const Words &replacement) {
    auto [it, fresh] = index.try_emplace(replacement, index.size());
    if (fresh)
      alternatives.push_back({replacement, {}});
    sites.push_back({page, it->second, std::move(left), std::move(right)});
  }
  void ready() {
    // First registration in the training tables decides a tie on raw
    // article frequency. Within each position, sum votes in page order.
    index.clear();
    std::ranges::sort(sites, {}, &Occurrence::page);
    for (Id k = 0; k < sites.size(); ++k) {
      auto &s = sites[k];
      alternatives[s.option].seen.add(s.page);
      before[s.left.at(0)].push_back(k);
      after[s.right.at(0)].push_back(k);
    }
    for (size_t k = 0; k < alternatives.size(); ++k)
      if (alternatives[k].seen.n > alternatives[common].seen.n)
        common = k;
    votes.resize(alternatives.size());
  }
  static View lookup(const std::unordered_map<Id, std::vector<Id>> &table,
                     Id mass) {
    auto i = table.find(mass);
    return i == table.end() ? View{} : View(i->second);
  }
  void compare(View text, int i, int j, bool mirror) {
    for (size_t k : touched)
      votes[k] = {};
    touched.clear();
    int a = mirror ? j : i - 1, b = mirror ? i - 1 : j, d = mirror ? 1 : -1;
    auto left = lookup(before, text[a]);
    auto right = lookup(after, text[b]);
    while (!left.empty() || !right.empty()) {
      // Ordered union. A joint witness has one vote.
      Id x = left.empty() ? UINT32_MAX : left[0],
         y = right.empty() ? UINT32_MAX : right[0];
      auto &s = sites[std::min(x, y)];
      auto &t = votes[s.option];
      if (!t.near.n)
        touched.push_back(s.option);
      int l = x <= y ? shared(text, a, s.left, d) : 0;
      int r = y <= x ? shared(text, b, s.right, -d) : 0;
      t.observe(s.page, l, r);
      if (x <= y)
        left = left.subspan(1);
      if (y <= x)
        right = right.subspan(1);
    }
  }
};

struct Bank {
  std::map<Words, Bucket> inputs;
  void add(Id page, const Words &before, const Words &after, const Words &left,
           const Words &right) {
    inputs[before].add(page, left, right, after);
  }
  void ready() {
    for (auto &[key, bucket] : inputs)
      bucket.ready();
  }
};

struct Step {
  int i = 0, j = 0;
  const Words *value = nullptr;
  explicit operator bool() const { return value != nullptr; }
  Words apply(View t) const {
    if (!value)
      return {t.begin(), t.end()};
    Words out(t.begin(), t.begin() + i);
    out.insert(out.end(), value->begin(), value->end());
    out.insert(out.end(), t.begin() + j, t.end());
    return out;
  }
  bool earlier(const Step &o) const {
    if (i != o.i)
      return i < o.i;
    if (j != o.j)
      return j < o.j;
    return *value < *o.value;
  }
  void print(std::ostream &out) const {
    if (!value) {
      out << "\t-";
      return;
    }
    out << '\t' << i << ' ' << j;
    for (Id w : *value)
      out << ' ' << w;
  }
};

struct Winner {
  Step step;
  Rank score{};
  bool prefer(const Winner &other) const {
    if (!step)
      return false;
    return !other.step || score > other.score ||
           (score == other.score && step.earlier(other.step));
  }
  void consider(Step a, Rank r) {
    Winner next{a, r};
    if (next.prefer(*this))
      *this = next;
  }
  Step or_else(Step fallback) const { return step ? step : fallback; }
};

struct Ballot {
  std::array<Winner, 4> joint;
  Winner prior, later, across, adjacent, frequent, longest, both, group;
  Winner repeated, substantial, safe, independent, guarded;
  Step first() const { return joint.front().or_else(longest.step); }
  void offer(const Winner &candidate) {
    auto next = candidate;
    for (auto &k : joint) {
      if (next.prefer(k))
        std::swap(next, k);
    }
  }
  void add(View text, int i, int j, Bucket &bucket, const Source &source) {
    auto &a = bucket.alternatives[bucket.common];
    Step mode{i, j, &a.inserted};
    int n = text.size(), k = j - i;
    frequent.consider(mode, {a.seen.n, k, -std::abs(i + j - n)});
    longest.consider(mode, {k, a.seen.n, -std::abs(i + j - n)});
    for (size_t id : bucket.touched) {
      auto &proposal = bucket.alternatives[id];
      Step move{i, j, &proposal.inserted};
      int total = proposal.seen.n;
      auto &t = bucket.votes[id];
      Rank rank = t.joint(k, total);
      offer({move, rank});
      if (t.left)
        prior.consider(move, {1, k + t.left, t.left_top.n, total});
      if (t.right)
        later.consider(move, {1, k + t.right, t.right_top.n, total});
      adjacent.consider(move, t.neighbors(k, total));
      across.consider(move, t.across(k, total));
      if (t.both.n)
        both.consider(move, rank);
      if (t.both.n >= 2)
        group.consider(move, rank);
      if (total >= 2)
        repeated.consider(move, rank);
      if (t.both.n && total >= 2)
        independent.consider(move, rank);
      if (t.both.n && t.best[1] >= 4)
        substantial.consider(move, rank);
      // A change is conservative when it preserves the set of distinctive
      // words. A repeated word may change its number of occurrences.
      bool keeps = true;
      for (Id w : proposal.inserted)
        if (source.distinctive(w) && std::ranges::find(text, w) == text.end()) {
          keeps = false;
          break;
        }
      if (keeps)
        for (Id w : text.subspan(i, k)) {
          if (!source.distinctive(w))
            continue;
          auto &v = proposal.inserted;
          auto l = text.first(i), r = text.subspan(j);
          if (std::ranges::find(l, w) == l.end() &&
              std::ranges::find(r, w) == r.end() &&
              std::ranges::find(v, w) == v.end()) {
            keeps = false;
            break;
          }
        }
      if (keeps) {
        safe.consider(move, rank);
        if (total >= 2 && t.both.n)
          guarded.consider(move, rank);
      }
    }
  }
};
} // namespace shapes
