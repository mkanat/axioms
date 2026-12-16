#pragma once
#include "limits.hpp"
#include <bit>
#include <map>
#include <tuple>
namespace gcd_search {
// Proof coordinates only. Affine marks stand for a*t + b on an open
// interval of the input line. Bound both coefficients and the cutoff
// by 32, including intermediate reflections by 3*32. This keeps even
// products of two evaluated differences below (2*128*32)^2.
struct LineMark {
  int a, b;
  int value(Input x) const { return a * x.numerator + b * x.denominator; }
  LineMark operator-(LineMark p) const { return {a - p.a, b - p.b}; }
  LineMark operator*(int k) const { return {a * k, b * k}; }
  auto operator<=>(const LineMark &) const = default;
};
// Restricted positive search. Every comparison cuts out one scored
// ratio where the current stock already contains the answer. Every
// placement is a reflection immediately followed by such a comparison.
class LineBuilder {
  Control &ctl;
  static constexpr size_t effort = 750000;
  bool stopped = false;
  using Stock = vector<LineMark>;
  using Key = tuple<int, int, Stock, int, int, int, int>;
  vector<Input> line;
  map<Key, Plan> memo;
  array<array<int, 33>, 33> index{};

public:
  LineBuilder(int n, Control &ctl) : ctl(ctl) {
    if (n < 2 || n > 32)
      throw invalid_argument("line search requires 2 <= N <= 32");
    line = targets(n);
    sort(line.begin(), line.end(), [](auto a, auto b) {
      return a.numerator * b.denominator < b.numerator * a.denominator;
    });
    line.insert(line.begin(), {0, 1});
    line.push_back({1, 1});
    for (int i = 1; i + 1 < int(line.size()); i++)
      index[line[i].numerator][line[i].denominator] = i;
  }

private:
  struct Cut {
    int index, sign;
    Question q;
    Plan answer;
  };
  map<Stock, vector<Cut>> cached;
  // Precompute both possible orientations of each equality. Only one
  // can occur in an interval where no two marks meet. At the root the
  // sign of the slope also needs the orientation of the first arm.
  const vector<Cut> &available(const Stock &points) {
    auto [it, added] = cached.try_emplace(points);
    auto &out = it->second;
    if (!added)
      return out;
    int m = points.size();
    for (auto q : questions(m)) {
      auto lhs = (points[q.p] - points[q.a]) * q.scale;
      auto rhs = points[q.p] - points[q.b];
      for (int sign : {-1, 1}) {
        auto gap = lhs - rhs * sign;
        if (!gap.a)
          continue;
        int den = abs(gap.a), num = gap.a > 0 ? -gap.b : gap.b;
        if (num <= 0 || num >= den)
          continue;
        int factor = gcd(num, den);
        num /= factor;
        den /= factor;
        if (den > 32)
          continue;
        int k = index[num][den];
        if (!k || !lhs.value(line[k]))
          continue;
        Plan ans;
        for (int i = 0; i < m && !ans; i++)
          for (int j = i + 1; j < m && !ans; j++)
            if (abs((points[i] - points[j]).value(line[k])) == 1)
              ans = report(i, j);
        if (ans)
          out.push_back({k, (gap.a > 0) == (lhs.value(line[k]) > 0) ? 1 : -1, q, ans});
      }
    }
    return out;
  }
  // lo and hi exclude their endpoints. Only cuts at scored positions
  // recur, so the open interval also describes all unscored inputs.
  Plan attempt(int lo, int hi, const Stock &stock, Limits budget) {
    int count = hi - lo - 1;
    if (count == 0)
      return resume();
    if (stopped)
      return {};
    ctl.poll();
    int mind = bit_width(unsigned(count));
    if (budget.w < mind || budget.r < mind)
      return {};
    budget = budget.trim();
    auto [it, fresh] =
        memo.emplace(Key{lo, hi, stock, budget.w, budget.r, budget.f, budget.c}, Plan{});
    if (!fresh)
      return it->second;
    if (memo.size() > effort) {
      stopped = true;
      return {};
    }
    auto try_reads = [&](const Stock &points, Limits left, int recent) -> Plan {
      vector<Cut> cuts;
      for (const auto &c : available(points)) {
        if (c.index <= lo || c.index >= hi || (recent >= 0 && !c.q.involves(recent)))
          continue;
        if (!any_of(cuts.begin(), cuts.end(), [&](auto &x) { return x.index == c.index; }))
          cuts.push_back(c);
      }
      auto rank = [&](const Cut &c) { return abs(2 * c.index - lo - hi); };
      sort(cuts.begin(), cuts.end(), [&](auto &x, auto &y) { return rank(x) < rank(y); });
      for (auto &c : cuts) {
        bool lower = c.index - lo > hi - c.index;
        auto next = left.read();
        auto first =
            lower ? attempt(lo, c.index, points, next) : attempt(c.index, hi, points, next);
        if (!first)
          continue;
        auto second =
            lower ? attempt(c.index, hi, points, next) : attempt(lo, c.index, points, next);
        if (!second)
          continue;
        if (lower != (c.sign > 0))
          swap(first, second);
        return read_batch({c.q}, {first, c.answer, second});
      }
      return {};
    };
    if (auto p = try_reads(stock, budget, -1))
      return it->second = p;
    if (budget.f < 2 || budget.w < mind + 2)
      return {};
    int m = stock.size();
    for (int y = 3; y <= m; y++) {
      if (y == m && (m == 5 || !budget.c))
        break;
      if (budget.w < mind + 2 + (y == m))
        continue;
      for (int i = 0; i < m; i++)
        for (int j = 0; j < m; j++) {
          if (i == y || j == y || i == j)
            continue;
          LineMark t = stock[i] * 2 - stock[j];
          if (abs(t.a) > 32 || abs(t.b) > 32)
            continue;
          // An affine difference is nonzero throughout this interval
          // iff its endpoint values agree in weak sign and are not both
          // zero. Include the overwritten role to enforce Change.
          bool ok = true;
          for (auto point : stock) {
            auto d = t - point;
            int a = d.value(line[lo]), b = d.value(line[hi]);
            if ((!a && !b) || a * b < 0)
              ok = false;
          }
          if (!ok)
            continue;
          auto next = stock;
          if (y == m)
            next.push_back(t);
          else
            next[y] = t;
          Placement move{y, {{{i, j, y, 1}, 0}, {{j, i, y, 2}, 0}}};
          if (auto p = try_reads(next, budget.move(move, m), y))
            return it->second = place(move, p);
        }
    }
    return {};
  }

public:
  Plan build(Limits caps) {
    int lower = bit_width(unsigned(line.size() - 2));
    for (int w = lower; !stopped && w <= min(36, caps.w); ++w) {
      auto b = caps;
      b.w = w;
      if (auto tree = attempt(0, int(line.size()) - 1, {{0, 0}, {1, 0}, {0, 1}}, b.trim()))
        return tree;
    }
    return {};
  }
  bool exhausted() const { return stopped; }
};
} // namespace gcd_search
