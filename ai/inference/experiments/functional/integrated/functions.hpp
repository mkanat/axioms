// Arithmetic functions of the original numbers or the fitted Entity labels.
// common.hpp defines fc::Point and fc::Bytes. See functions.md for the format.
#pragma once

#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <map>
#include <stdexcept>
#include <utility>
#include <vector>

namespace fc {
namespace fn {
using Hist = std::array<int, 16>;
inline int u(unsigned a) { return ((a * (a - 1u)) >> 1) & 15; }

inline int feature(int k, const Point &p) {
  unsigned a = (k & 128) ? p.x : p.a, b = (k & 128) ? p.y : p.b;
  // Three operations on composite labels. Two four-bit coordinates
  // occupy the bottom byte, with optional group ID above it.
  if (k >= 157 && k <= 159) {
    int lo = (a + b) & 15;
    int ax = (a >> 4) & 15, bx = (b >> 4) & 15;
    int hi = std::max(ax, bx) - std::min(ax, bx);
    if (k == 157)
      return hi;
    if (k == 158)
      return (a >> 8) == (b >> 8) ? lo : hi;
    return std::min(lo, hi);
  }
  k &= 127;
  unsigned d = a > b ? a - b : b - a;
  if (k < 32) {
    switch (k) {
    case 0:
      return a;
    case 1:
      return b;
    case 2:
      return d;
    case 3:
      return a + b;
    case 4:
      return a ^ b;
    case 5:
      return (a * b) & 15;
    case 6:
      return a & b;
    case 7:
      return a | b;
    case 8:
      return std::popcount(a ^ b);
    case 9:
      return std::bit_width(a ^ b);
    case 10:
      return u(a);
    case 11:
      return u(b);
    case 12:
      return u(a) * b;
    case 13:
      return a * u(b);
    case 14:
      return u(a) * u(b);
    case 15:
      return std::popcount(a) + std::popcount(b);
    case 16:
      return std::popcount(a) & 3;
    case 17:
      return std::popcount(b) & 3;
    case 18:
      return std::max(a, b);
    case 19:
      return std::min(a, b);
    case 20:
      return std::popcount(a);
    case 21:
      return std::popcount(b);
    case 22:
      return a & 1;
    case 23:
      return b & 1;
    case 24:
      return a & 3;
    case 25:
      return b & 3;
    case 26:
      return std::min(d, 15u);
    case 27:
      return std::popcount(d);
    case 28:
      return std::min(a + b, 15u);
    case 29:
      return std::bit_width(d);
    case 30:
      return d % 15;
    case 31:
      return std::min((a ^ b), 15u);
    }
  }
  int shift = 1 + (k - 32) / 8;
  switch (k & 7) {
  case 0:
    return d >> shift;
  case 1:
    return (a + b) >> shift;
  case 2:
    return (a >> shift) + (b >> shift);
  case 3:
    return (a ^ b) >> shift;
  case 4:
    return std::popcount((a ^ b) >> shift);
  case 5:
    return std::min(15u, d >> shift);
  case 6:
    return (a >> shift) & 1;
  default:
    return (b >> shift) & 1;
  }
}

// Translate three values at x,x+1,x+2 to the basis 1,t,t(t-1)/2.
inline void differences(int &a, int &b, int &c, int x) {
  c = (a - 2 * b + c) & 15;
  b = (b - a - x * c) & 15;
  a = (a - b * x - u(x) * c) & 15;
}

inline Bytes interpolate(const Point *p) {
  int z[3][3];
  for (int i = 0; i < 3; ++i)
    for (int j = 0; j < 3; ++j) {
      const Point &q = p[3 * i + j];
      if (q.a != p->a + i || q.b != p->b + j)
        return {};
      z[i][j] = q.v;
    }
  for (int j = 0; j < 3; ++j)
    differences(z[0][j], z[1][j], z[2][j], p->a);
  for (auto &row : z)
    differences(row[0], row[1], row[2], p->b);
  Bytes result{uint8_t(z[0][0])};
  constexpr int op[3][3] = {{-1, 1, 11}, {0, 5, 13}, {10, 12, 14}};
  for (int i = 0; i < 3; i++)
    for (int j = 0; j < 3; j++)
      if ((i || j) && z[i][j]) {
        result.push_back(op[i][j]);
        result.push_back(z[i][j]);
      }
  return result;
}
} // namespace fn

inline int predict(const Bytes &rule, const Point &p) {
  if (rule.size() % 2 == 0)
    throw std::runtime_error("Malformed arithmetic rule");
  int v = rule[0];
  for (size_t i = 1; i < rule.size(); i += 2)
    v += (fn::feature(rule[i], p) & 15) * rule[i + 1];
  return v & 15;
}

namespace fn {
struct Candidate {
  Bytes rule;
  double bits;
  int hits;
};
inline bool better(const Candidate &a, const Candidate &b) {
  if (a.bits != b.bits)
    return a.bits < b.bits;
  if (a.hits != b.hits)
    return a.hits > b.hits;
  if (a.rule.size() != b.rule.size())
    return a.rule.size() < b.rule.size();
  return a.rule < b.rule;
}
struct Evaluation {
  int n;
  std::vector<double> costs;
  explicit Evaluation(int count) : n(count), costs(n + 1) {
    for (int i = 1; i <= n; ++i)
      costs[i] = i * std::log2(double(n) / i);
  }
  double score(const Hist &hist, int length) const {
    double v = length * 8;
    for (int h : hist)
      v += costs[h];
    return v;
  }
};
inline Hist histogram(const Bytes &residual, const Bytes &values,
                      int coefficient) {
  Hist hist{};
  for (size_t j = 0; j < values.size(); j++)
    ++hist[(residual[j] - coefficient * values[j]) & 15];
  return hist;
}
inline Bytes error(const std::vector<Point> &points, const Bytes &rule) {
  Bytes e;
  e.reserve(points.size());
  for (auto &p : points)
    e.push_back((p.v - predict(rule, p)) & 15);
  return e;
}
struct Term {
  int k, weight, offset;
  double bits;
  int hits;
};
// A trial need store only one new term. The offset is folded into byte zero.
inline Term trial(const Bytes &residual, const Bytes &values,
                  const Evaluation &ev, int k, int w, int bytes) {
  Hist hist = histogram(residual, values, w);
  int mode = int(std::max_element(hist.begin(), hist.end()) - hist.begin());
  return {k, w, mode, ev.score(hist, bytes), hist[mode]};
}
inline Bytes extend(Bytes r, const Term &t) {
  r[0] = (r[0] + t.offset) & 15;
  r.push_back(t.k);
  r.push_back(t.weight);
  return r;
}
// Search both slopes together. An odd multiplier of a uniformly distributed
// second coordinate can hide any relationship to the first coordinate.
inline void linear(std::vector<Candidate> &derived, const Bytes &target,
                   const std::vector<Bytes> &values, const Evaluation &ev,
                   int first) {
  const Bytes &a = values[first], &b = values[first + 1];
  if (a.empty() || b.empty())
    return;
  Bytes partial(target.size());
  Candidate best{};
  for (int i = 1; i <= 15; ++i) {
    for (size_t n = 0; n < target.size(); ++n)
      partial[n] = (target[n] - i * a[n]) & 15;
    for (int j = 1; j <= 15; ++j) {
      auto t = trial(partial, b, ev, first + 1, j, 5);
      if (t.hits * 12 < ev.n || (!best.rule.empty() && t.bits > best.bits))
        continue;
      Candidate c{extend(Bytes{0, uint8_t(first), uint8_t(i)}, t), t.bits,
                  t.hits};
      if (best.rule.empty() || better(c, best))
        best = std::move(c);
    }
  }
  if (!best.rule.empty())
    derived.push_back(std::move(best));
}
inline void refine(std::vector<Candidate> &models, Candidate base,
                   const std::vector<Point> &points,
                   const std::vector<Bytes> &values, const Evaluation &ev) {
  if (base.hits == ev.n)
    return;
  auto residual = error(points, base.rule);
  // Each successful round must save enough estimated bits to pay for itself.
  for (int stage = 0; stage < 3; ++stage) {
    Term best{-1, 0, 0, base.bits, 0};
    for (int k = 0; k < int(values.size()); ++k) {
      if (values[k].empty())
        continue;
      for (int w : {1, 15}) {
        auto t =
            trial(residual, values[k], ev, k, w, int(base.rule.size()) + 2);
        if (t.bits < best.bits)
          best = t;
      }
    }
    if (best.k < 0)
      break;
    base = {extend(base.rule, best), best.bits, best.hits};
    if (base.hits == ev.n)
      break;
    for (int i = 0; i < ev.n; ++i)
      residual[i] =
          (residual[i] - best.weight * values[best.k][i] - best.offset) & 15;
  }
  if (base.rule.size() > 3)
    models.push_back(base);
}
} // namespace fn

inline std::vector<Bytes> formulas(const std::vector<Point> &sample,
                                   bool corrections,
                                   const std::vector<Point> &grids = {}) {
  using namespace fn;
  if (sample.empty())
    return {Bytes{0}};
  int n = int(std::min<size_t>(sample.size(), 1024));
  std::vector<Point> points;
  points.reserve(n);
  Bytes target;
  target.reserve(n);
  Hist freq{};
  bool labels = false;
  for (int i = 0; i < n; ++i) {
    const auto &p = sample[i * sample.size() / n];
    points.push_back(p);
    target.push_back(p.v);
    ++freq[p.v];
    labels |= p.a != p.x || p.b != p.y;
  }
  Evaluation ev(n);
  std::vector<Candidate> pool, models;
  for (int c = 0; c < 16; ++c)
    if (freq[c])
      models.push_back({Bytes{uint8_t(c)}, ev.score(freq, 1), freq[c]});
  std::sort(models.begin(), models.end(),
            [](const Candidate &a, const Candidate &b) {
              return a.hits > b.hits || (a.hits == b.hits && a.rule < b.rule);
            });
  if (models.front().hits == n)
    return {models.front().rule};
  if (models.size() > 3)
    models.resize(3);

  std::map<Bytes, int> polys;
  for (size_t j = 0; j + 9 <= grids.size(); j += 9) {
    Bytes r = interpolate(grids.data() + j);
    if (r.size() > 3)
      ++polys[r];
  }
  std::vector<Candidate> derived;
  for (const auto &[r, count] : polys) {
    if (count < 2 && polys.size() > 3)
      continue;
    Hist hist{};
    for (auto &p : points)
      ++hist[(p.v - predict(r, p)) & 15];
    if (hist[0] * 12 >= n)
      derived.push_back({r, ev.score(hist, int(r.size())), hist[0]});
  }
  std::vector<Bytes> values(labels ? 256 : 128);
  for (int k = 0; k < int(values.size()); k++) {
    Bytes &v = values[k];
    v.reserve(n);
    for (auto &p : points)
      v.push_back(feature(k, p) & 15);
    if (std::all_of(v.begin() + 1, v.end(),
                    [&](uint8_t x) { return x == v[0]; })) {
      v.clear();
      continue;
    }
    auto best = trial(target, v, ev, k, 1, 3);
    if ((k & 127) <= 5)
      for (int w = 2; w <= 15; ++w) {
        auto t = trial(target, v, ev, k, w, 3);
        if (t.bits < best.bits || (t.bits == best.bits && t.hits > best.hits))
          best = t;
      }
    pool.push_back({extend(Bytes{0}, best), best.bits, best.hits});
  }
  linear(derived, target, values, ev, 0);
  if (labels)
    linear(derived, target, values, ev, 128);
  std::sort(derived.begin(), derived.end(), better);
  if (derived.size() > 2)
    derived.resize(2);
  models.insert(models.end(), derived.begin(), derived.end());
  std::sort(pool.begin(), pool.end(), better);
  std::vector<Bytes> differences;
  auto add = [&](const Candidate &c) {
    Bytes e = error(points, c.rule);
    if (std::find(differences.begin(), differences.end(), e) !=
        differences.end())
      return;
    differences.push_back(std::move(e));
    models.push_back(c);
  };
  size_t initial = models.size();
  for (const auto &c : pool) {
    add(c);
    if (models.size() >= initial + 5)
      break;
  }
  if (corrections) {
    size_t end = std::min(initial + 2, models.size());
    for (size_t i = initial; i < end; ++i)
      refine(models, models[i], points, values, ev);
  }
  // Fill remaining slots with rules that have many exact matches
  // even when their remaining errors look less compressible.
  std::stable_sort(
      pool.begin(), pool.end(),
      [](const Candidate &a, const Candidate &b) { return a.hits > b.hits; });
  for (const auto &c : pool) {
    if (models.size() >= 12)
      break;
    add(c);
  }
  std::sort(models.begin(), models.end(), better);
  std::vector<Bytes> result;
  differences.clear();
  for (auto &c : models) {
    Bytes e = error(points, c.rule);
    if (std::find(differences.begin(), differences.end(), e) !=
        differences.end())
      continue;
    differences.push_back(std::move(e));
    result.push_back(std::move(c.rule));
  }
  return result;
}
} // namespace fc
