// Test the all-active case described in the research notes.
// Compile with -DLABELS=n to select the number of individuals, 3 through 11.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
#ifndef LABELS
#define LABELS 10
#endif
namespace {
constexpr int N = LABELS, W = N - 1, K = N - 2,
              G = N * (N - 1) * (N - 2) * (N - 3) / 24;
static_assert(3 <= N && N <= 11);
// An equation compares the outer pair (i,l) to the inner pair (j,k).
struct Relation {
  int i, j, k, l;
};
using Row = std::array<int, W>;
using Projection = std::array<Row, N>;
using Mask = std::bitset<G>;
using Line = std::array<int64_t, N>;
std::array<Relation, G> eq;
struct Stats {
  std::array<uint64_t, W + 1> counts{};
  int64_t centers = 0;
  std::array<int64_t, K + 1> prefixes{};
};
thread_local Stats local;

bool relation(const Projection &X, int d, Relation r) {
  auto [i, j, k, l] = r;
  for (int h = 0; h < d; ++h)
    if (X[i][h] + X[l][h] != X[j][h] + X[k][h])
      return false;
  return true;
}
using System = std::array<Relation, K>;

int64_t eval(Relation u, const Line &x) {
  return x[u.i] + x[u.l] - x[u.j] - x[u.k];
}
// The columns are those of the inverse multiplied by the absolute determinant.
// A switched row has norm <= 2+sqrt(6) < 5. The endpoint rows are units.
// Hence determinants and cofactors have absolute value at most 5^9.
struct Inverse {
  int64_t scale = 1;
  std::array<Line, N> col{};
};
// Replacing row i by row + delta gives determinant ratio d / scale.
// The new column j is computed from the old columns i and j.
void update_column(const Inverse &old, Inverse &next, int i, int j, int64_t d,
                   int64_t delta) {
  for (int a = 0; a < N; ++a) {
    int64_t value = d * old.col[j][a] - delta * old.col[i][a];
    if (value % old.scale)
      throw std::logic_error("nonintegral cofactor");
    next.col[j][a] = value / old.scale;
  }
}
bool possible(const Line &z, const Line &x) {
  if (x.front() || x.back() <= 0)
    throw std::logic_error("invalid endpoints");
  if (!std::is_sorted(x.begin(), x.end()))
    return false;
  for (int i = 0; i < N; ++i)
    for (int j = i + 1; j < N; ++j)
      for (int k = j + 1; k < N; ++k) {
        auto m = x[i] + x[k] - 2 * x[j];
        if (m && ((m > 0) != (z[i] + z[k] > 2 * z[j])))
          return false;
      }
  return true;
}
// Rows 0 and N-1 fix the endpoints. Only the columns with index above i
// are needed once the first i equations have been switched.
bool switch_one(const Line &z, const Inverse &old, Inverse &next, int i,
                Relation b, int sign) {
  int64_t d = old.scale + sign * eval(b, old.col[i]);
  if (d <= 0)
    return false;
  int64_t q = sign * eval(b, old.col[W]);
  Line x{};
  for (int a = 0; a < N; ++a)
    x[a] = d * old.col[W][a] - q * old.col[i][a];
  if (!possible(z, x))
    return false;
  next.scale = d;
  for (int j = i + 1; j < N; ++j)
    update_column(old, next, i, j, d, sign * eval(b, old.col[j]));
  return true;
}
void switches(const Line &z, const System &sys, int t,
              const std::vector<Inverse> &previous) {
  ++local.prefixes[t];
  if (t == K) {
    for (auto x : z)
      std::cerr << x << " ";
    throw std::logic_error("unresolved family");
  }
  auto [i, j, k, l] = sys[t];
  std::vector<Inverse> children(previous.size() * 2);
  for (int a = 0; a < N; ++a)
    for (int h = a; h < N; ++h) {
      if ((a == i && h == l) || (a == j && h == k))
        continue;
      for (auto b : {Relation{i, a, h, l}, Relation{j, a, h, k}}) {
        bool ok = true;
        for (size_t y = 0; y < previous.size(); ++y) {
          if (!switch_one(z, previous[y], children[2 * y], t + 1, b, -1) ||
              !switch_one(z, previous[y], children[2 * y + 1], t + 1, b, 1)) {
            ok = false;
            break;
          }
        }
        if (ok)
          switches(z, sys, t + 1, children);
      }
    }
}
// Grow a basis by replacing a still unused coordinate row by the next
// equation. A row can be inserted exactly when one such pivot is nonzero.
void choose(const Line &z, const std::vector<Relation> &relations, System &sys,
            int first, int t, const Inverse &old) {
  if (t == K) {
    switches(z, sys, 0, {old});
    return;
  }
  int i = t + 1;
  for (int a = first; a <= int(relations.size()) - (K - t); ++a) {
    auto u = relations[a];
    int p = i;
    while (p <= K && !eval(u, old.col[p]))
      ++p;
    if (p > K)
      continue;
    Inverse perm = old;
    std::swap(perm.col[i], perm.col[p]);
    int64_t d = eval(u, perm.col[i]);
    int s = d > 0 ? 1 : -1;
    Inverse next;
    next.scale = s * d;
    for (int j = 1; j < N; ++j) {
      auto delta = eval(u, perm.col[j]) - (j == i ? old.scale : 0);
      update_column(perm, next, i, j, s * d, s * delta);
    }
    sys[t] = u;
    choose(z, relations, sys, a + 1, t + 1, next);
  }
}
void check(const Projection &X) {
  ++local.centers;
  Line z{};
  for (int i = 0; i < N; ++i)
    z[i] = X[i][0];
  std::vector<Relation> relations;
  for (auto e : eq)
    if (!eval(e, z))
      relations.push_back(e);
  Inverse initial;
  for (int i = 0; i < N; ++i)
    initial.col[i][i] = 1;
  System sys{};
  choose(z, relations, sys, 0, 0, initial);
}
// The labels equal X times the d remaining free gaps divided by denom.
// Before the next extension reject every newly implied midpoint. The tag
// is a single linear projection to skip impossible identities quickly.
// All potential identities are checked on the full rows.
void visit(const Projection &X, int d, int denom, int start, Mask satisfied,
           int first = -1) {
  Line tag{};
  for (int i = 1; i < N; ++i)
    for (int h = 0; h < d; ++h)
      tag[i] += int64_t(X[i][h]) * (h + 1) * (h + 1) * (2 * h + 3);
  for (int j = 1; j < N - 1; ++j)
    for (int i = 0; i < j; ++i)
      for (int k = j + 1; k < N; ++k) {
        if (tag[i] + tag[k] == 2 * tag[j] && relation(X, d, {i, j, j, k}))
          return;
      }
  // Keep only the greedy basis of the eventual span. The most recent
  // extension cannot imply a new earlier equation, which would have been
  // chosen first. The mask records every earlier equation already implied.
  for (int a = 0; a < start - 1; ++a) {
    auto [i, j, k, l] = eq[a];
    if (tag[i] + tag[l] == tag[j] + tag[k] && !satisfied[a] &&
        relation(X, d, eq[a]))
      return;
  }
  if (first <= 0)
    ++local.counts[d];
  if (d == 1) {
    check(X);
    return;
  }
  for (int a = start; a <= G - (d - 1); ++a) {
    auto [i, j, k, l] = eq[a];
    if (first >= 0 && a != first)
      continue;
    Row u{};
    int q = -1;
    bool pos = false, neg = false;
    for (int h = 0; h < d; ++h) {
      int t = X[i][h] + X[l][h] - X[j][h] - X[k][h];
      u[h] = t;
      if (t > 0)
        pos = true;
      if (t < 0)
        neg = true;
      if (q < 0 && t)
        q = h;
    }
    if (q == -1) {
      satisfied.set(a);
      continue;
    }
    if (!pos || !neg)
      continue;
    if (u[q] < 0)
      for (int h = 0; h < d; ++h)
        u[h] = -u[h];
    // Eliminate one free gap. The common denominator for the child
    // is the absolute value of the selected pivot in u.
    Projection Y;
    Y[0] = {};
    bool ok = true;
    for (int t = 1; t < N; ++t) {
      bool any = false;
      for (int h = 0; h < d - 1; ++h) {
        int r = h + (h >= q);
        int64_t v = int64_t(X[t][r]) * u[q] - int64_t(X[t][q]) * u[r];
        if (v % denom)
          throw std::logic_error("nonintegral elimination");
        v /= denom;
        if (v > 1000000 || v < -1000000)
          throw std::overflow_error("coefficient");
        Y[t][h] = int(v);
        if (v > Y[t - 1][h])
          any = true;
      }
      if (!any) {
        ok = false;
        break;
      }
    }
    if (!ok)
      continue;
    satisfied.set(a);
    visit(Y, d - 1, u[q], a + 1, satisfied);
    satisfied.reset(a);
  }
}
} // namespace
int main() {
  int n = 0;
  for (int i = 0; i < N; ++i)
    for (int j = i + 1; j < N; ++j)
      for (int k = j + 1; k < N; ++k)
        for (int l = k + 1; l < N; ++l)
          eq[n++] = {i, j, k, l};
  Projection X{};
  for (int i = 1; i < N; ++i)
    for (int k = 0; k < i; ++k)
      X[i][k] = 1;
  Stats total;
#ifdef _OPENMP
#pragma omp parallel
#endif
  {
#ifdef _OPENMP
#pragma omp for schedule(dynamic)
#endif
    for (int i = 0; i < G; i++)
      visit(X, W, 1, 0, {}, i);
#ifdef _OPENMP
#pragma omp critical
#endif
    {
      for (int i = 0; i <= W; i++)
        total.counts[i] += local.counts[i];
      total.centers += local.centers;
      for (int i = 0; i <= K; i++)
        total.prefixes[i] += local.prefixes[i];
    }
  }
  std::cout << "Candidate spans by rank";
  for (int d = W; d > 0; --d)
    std::cout << " " << total.counts[d];
  std::cout << "\n" << total.centers << " midpoint-free centers\nPrefixes";
  for (auto k : total.prefixes)
    std::cout << " " << k;
  std::cout << "\n";
}
