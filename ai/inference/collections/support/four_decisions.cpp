// Exact check of three and four questions. See four_decisions.md.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <stdexcept>
#include <vector>
using namespace std;
#ifndef DECISIONS
#define DECISIONS 4
#endif
constexpr int K = DECISIONS, N = K + 2, Limit = 2 * K - 1;
static_assert(K == 3 || K == 4);
using Vec = array<int64_t, N>;
using Basis = array<Vec, K>;
using Mask = uint64_t;
using Indices = array<int, K>;
using Menu = map<Vec, set<Vec>>;
using Perm = vector<int>;

Vec normalized(Vec v) {
  int64_t d = 0;
  for (auto x : v)
    d = gcd(d, x);
  if (!d)
    return v;
  for (auto x : v)
    if (x) {
      if (x < 0)
        d = -d;
      break;
    }
  for (auto &x : v)
    x /= d;
  return v;
}
Menu questions() {
  vector<Vec> marks;
  for (int i = 0; i < N; ++i)
    for (int j = i; j < N; ++j) {
      Vec v{};
      v[i]++;
      v[j]++;
      marks.push_back(v);
    }
  Menu out;
  for (auto p : marks)
    for (auto q : marks)
      for (auto r : marks)
        if (q < r && p != q && p != r) {
          int support = 0;
          Vec a{}, b{};
          for (int i = 0; i < N; ++i) {
            support += p[i] + q[i] + r[i] > 0;
            a[i] = q[i] - r[i];
            b[i] = 2 * p[i] - q[i] - r[i];
          }
          if (support >= 3)
            out[normalized(a)].insert(normalized(b));
        }
  return out;
}
int64_t dot(const Vec &a, const Vec &b) {
  return inner_product(a.begin(), a.end(), b.begin(), int64_t{0});
}
int64_t det(const Basis &u, int m, unsigned cols) {
  if (m == 0)
    return 1;
  int64_t sum = 0, sign = m % 2 ? 1 : -1;
  unsigned remaining = cols;
  while (remaining) {
    int j = countr_zero(remaining);
    if (u[m - 1][j])
      sum += sign * u[m - 1][j] * det(u, m - 1, cols ^ (1U << j));
    sign = -sign;
    remaining &= remaining - 1;
  }
  return sum;
}
// Fix the first height at zero. A zero result signals dependence.
Vec kernel(const Basis &rows) {
  Vec t{};
  for (int j = 1; j < N; ++j)
    t[j] = (j % 2 ? -1 : 1) * det(rows, K, ((1U << N) - 2) ^ (1U << j));
  return normalized(t);
}
struct Evidence {
  Mask pos = 0, neg = 0;
  Evidence add(Evidence e) const { return {pos | e.pos, neg | e.neg}; }
  int lost() const { return popcount(pos & neg); }
};
struct Target {
  int a, b, c;
  Mask bit;
};
vector<Target> targets() {
  vector<Target> result;
  for (int b = 0; b < N; ++b)
    for (int a = 0; a < N; ++a)
      for (int c = a + 1; c < N; ++c)
        if (b != a && b != c)
          result.push_back({a, b, c, Mask{1} << result.size()});
  return result;
}
const auto tests = targets();
Evidence signs(const Vec &t) {
  Evidence e;
  for (auto [a, b, c, bit] : tests) {
    auto x = abs(t[a] - t[b]), y = abs(t[b] - t[c]);
    if (x > y)
      e.pos |= bit;
    if (x < y)
      e.neg |= bit;
  }
  return e;
}
struct Contact {
  Mask bit;
  int support;
  Vec c;
};
// Evaluate the two necessary conditions for individual ties on this line.
struct Face {
  Vec t;
  Basis y{};
  vector<Contact> ties;
  Face(Basis u) : t(kernel(u)) {
    int anchor = 1;
    while (anchor < N && !t[anchor])
      ++anchor;
    if (anchor == N)
      throw logic_error("dependent selection");
    for (int i = 0; i < K; ++i) {
      auto w = u;
      w[i] = {};
      w[i][anchor] = 1;
      y[i] = kernel(w);
      if (!dot(y[i], u[i]))
        throw logic_error("missing axis");
    }
    for (auto [a, b, c, bit] : tests) {
      Vec d{}, e{};
      d[a] = 1;
      d[c] = -1;
      e[a] = e[c] = 1;
      e[b] = -2;
      if (dot(d, t))
        swap(d, e);
      if (dot(d, t) || !dot(e, t))
        continue;
      int s = 0;
      for (int j = 0; j < K; ++j)
        if (dot(d, y[j]))
          s |= 1 << j;
      ties.push_back({bit, s, e});
    }
  }
  Mask required(int active) const {
    Mask lost = 0;
    for (auto &z : ties)
      if (z.support & ~active)
        lost |= z.bit;
    return lost;
  }
  Mask failures(int active, int i, const Vec &v) const {
    Mask lost = 0;
    auto vt = dot(v, t);
    if (!vt)
      return 0;
    for (auto &z : ties)
      if (z.support & (1 << i)) {
        for (int j = 0; j < K; ++j)
          if ((active & ~z.support) & (1 << j)) {
            if (dot(z.c, y[j]) * vt != dot(v, y[j]) * dot(z.c, t)) {
              lost |= z.bit;
              break;
            }
          }
      }
    return lost;
  }
};

struct Choice {
  Vec v;
  Evidence e;
};
using Lists = array<vector<Choice>, K>;
struct Proof {
  Menu menu = questions();
  vector<Vec> factors;
  vector<Perm> mappings;
  int shapes = 0, combined = 0, lines = 0, contacts = 0, left = 0;
  Proof() {
    map<Vec, int> ids;
    for (auto &entry : menu) {
      ids[entry.first] = factors.size();
      factors.push_back(entry.first);
    }
    Vec p;
    iota(p.begin(), p.end(), 0);
    do {
      Perm m;
      for (auto &u : factors) {
        Vec w{};
        for (int i = 0; i < N; ++i)
          w[i] = u[p[i]];
        m.push_back(ids.at(normalized(w)));
      }
      mappings.push_back(m);
    } while (next_permutation(p.begin(), p.end()));
  }
  void check(const Basis &u, const Basis &v, Evidence e) {
    ++combined;
    for (int flags = 1; flags < (1 << K); ++flags) {
      Basis w = u;
      for (int i = 0; i < K; ++i)
        if (flags & (1 << i))
          w[i] = v[i];
      Vec t = kernel(w);
      if (t == Vec{})
        return;
      e = e.add(signs(t));
      if (e.lost() >= Limit)
        return;
    }
    ++lines;
    for (int flags = 1; flags < (1 << K); ++flags) {
      Basis w = u, r = v;
      for (int i = 0; i < K; ++i)
        if (flags & (1 << i))
          swap(w[i], r[i]);
      Face f(w);
      int active = 0;
      for (int i = 0; i < K; ++i)
        if (dot(r[i], f.t))
          active |= 1 << i;
      Mask lost = f.required(active);
      for (int i = 0; i < K; ++i)
        lost |= f.failures(active, i, r[i]);
      e = e.add({lost, lost});
      if (e.lost() >= Limit)
        return;
    }
    ++contacts;
    // A row annihilating every line refutes the necessary spanning condition.
    for (auto &row : u) {
      bool common = true;
      for (int flags = 1; flags < (1 << K); ++flags) {
        Basis w = u;
        for (int i = 0; i < K; ++i)
          if (flags & (1 << i))
            w[i] = v[i];
        if (dot(row, kernel(w)) != 0) {
          common = false;
          break;
        }
      }
      if (common)
        return;
    }
    ++left;
    if (left <= 5) {
      cout << "Residual " << e.lost() << "\n";
      for (int i = 0; i < K; ++i) {
        for (auto a : u[i])
          cout << a << " ";
        cout << " | ";
        for (auto a : v[i])
          cout << a << " ";
        cout << "\n";
      }
    }
  }
  void join(const Basis &u, Basis &v, const Lists &opts, const Indices &order,
            int depth, Evidence e) {
    if (depth == K) {
      check(u, v, e);
      return;
    }
    int i = order[depth];
    for (auto &choice : opts[i]) {
      Evidence next = e.add(choice.e);
      if (next.lost() >= Limit)
        continue;
      v[i] = choice.v;
      join(u, v, opts, order, depth + 1, next);
    }
  }
  void shape(const Basis &u) {
    if (kernel(u) == Vec{})
      return;
    ++shapes;
    Face f(u);
    auto start = signs(f.t);
    // Separate choices by whether the other factor is active.
    array<Lists, 2> singles;
    for (int i = 0; i < K; ++i)
      for (auto &v : menu.at(u[i])) {
        auto w = u;
        w[i] = v;
        auto t = kernel(w);
        if (t == Vec{})
          continue;
        auto e = signs(t);
        if (start.add(e).lost() >= Limit)
          continue;
        singles[dot(v, f.t) != 0][i].push_back({v, e});
      }
    for (int active = 1; active < (1 << K); ++active) {
      Mask fixed = f.required(active);
      Evidence base = start.add({fixed, fixed});
      if (base.lost() >= Limit)
        continue;
      Lists opts;
      bool ok = true;
      for (int i = 0; i < K; ++i) {
        for (auto &c : singles[(active >> i) & 1][i]) {
          Mask miss = f.failures(active, i, c.v);
          auto e = c.e.add({miss, miss});
          if (base.add(e).lost() < Limit)
            opts[i].push_back({c.v, e});
        }
        if (opts[i].empty()) {
          ok = false;
          break;
        }
      }
      if (!ok)
        continue;
      Indices order;
      iota(order.begin(), order.end(), 0);
      sort(order.begin(), order.end(),
           [&](int i, int j) { return opts[i].size() < opts[j].size(); });
      Basis v{};
      join(u, v, opts, order, 0, base);
    }
  }
  // Every prefix of a lexicographically least sorted set is least in its orbit.
  void cases(Indices ids = {}, int depth = 0) {
    if (depth == K) {
      Basis u{};
      for (int i = 0; i < K; ++i)
        u[i] = factors[ids[i]];
      shape(u);
      return;
    }
    for (int j = depth ? ids[depth - 1] + 1 : 0; j < int(factors.size()); ++j) {
      ids[depth] = j;
      bool least = true;
      for (auto &perm : mappings) {
        Indices mapped = ids;
        for (int i = 0; i <= depth; ++i)
          mapped[i] = perm[ids[i]];
        for (int i = 1; i <= depth; ++i)
          for (int l = i; l > 0 && mapped[l] < mapped[l - 1]; --l)
            swap(mapped[l], mapped[l - 1]);
        if (mapped < ids) {
          least = false;
          break;
        }
      }
      if (least)
        cases(ids, depth + 1);
    }
  }
};
int main() {
  Proof proof;
  proof.cases();
  cout << proof.factors.size() << " first factors, " << proof.shapes
       << " selections, " << proof.combined << " combined, " << proof.lines
       << " sign survivors, " << proof.contacts << " contact survivors, "
       << proof.left << " remaining\n";
  return proof.left != 0;
}
