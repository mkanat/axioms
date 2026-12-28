// Exhaust the four-question lower-bound test in README.md. No floating point.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <utility>
#include <vector>

using namespace std;
using Row = array<int, 6>;
using Factors = array<Row, 2>;
using Case = array<Factors, 4>;

Row normalize(Row a) {
  int d = 0;
  for (int x : a)
    d = gcd(d, x);
  if (d) {
    for (int x : a)
      if (x) {
        if (x < 0)
          d = -d;
        break;
      }
    for (int &x : a)
      x /= d;
  }
  return a;
}

Factors canonical(Row a, Row b) {
  a = normalize(a);
  b = normalize(b);
  if (b < a)
    swap(a, b);
  return {a, b};
}

// Each participant is its contribution vector multiplied by two.
set<Factors> questions() {
  vector<Row> pts;
  for (int i = 0; i < 6; i++)
    for (int j = i; j < 6; j++) {
      Row v{};
      v[i]++;
      v[j]++;
      pts.push_back(v);
    }
  set<Factors> result;
  for (auto p : pts)
    for (auto q : pts)
      for (auto r : pts) {
        if (p == q || p == r || q >= r)
          continue;
        int support = 0;
        Row u, v;
        for (int i = 0; i < 6; i++) {
          support += bool(p[i] + q[i] + r[i]);
          u[i] = q[i] - r[i];
          v[i] = 2 * p[i] - q[i] - r[i];
        }
        if (support >= 3)
          result.insert(canonical(u, v));
      }
  return result;
}

Factors rename_question(Factors pair, Row perm) {
  Row u, v;
  for (int i = 0; i < 6; i++) {
    u[i] = pair[0][perm[i]];
    v[i] = pair[1][perm[i]];
  }
  return canonical(u, v);
}

int dot(Row a, Row b) {
  return inner_product(a.begin(), a.end(), b.begin(), 0);
}

// Signed minors of the first three equations. Multiplication by the fourth
// row yields the signed maximal minors of the four-row system with t[5]=0.
struct Cofactors {
  int z[5][5] = {};
  Cofactors() = default;
  Cofactors(Row a, Row b, Row c) {
    for (int i = 0; i < 5; i++)
      for (int j = i + 1; j < 5; j++) {
        int t[3], l = 0;
        for (int k = 0; k < 5; k++)
          if (k != i && k != j)
            t[l++] = k;
        auto [x, y, w] = t;
        int f = a[x] * (b[y] * c[w] - b[w] * c[y]) -
                a[y] * (b[x] * c[w] - b[w] * c[x]) +
                a[w] * (b[x] * c[y] - b[y] * c[x]);
        z[i][j] = (i + j) % 2 ? f : -f;
        z[j][i] = -z[i][j];
      }
  }
  Row direction(const Row &a) const {
    Row v{};
    for (int i = 0; i < 5; i++)
      for (int j = 0; j < 5; j++)
        v[i] += z[i][j] * a[j];
    return v;
  }
};

// Only used in the final small set of common-direction cases.
using Matrix = array<array<int64_t, 5>, 5>;
int64_t det(const Matrix &a, int n, int columns = 31) {
  if (!n)
    return 1;
  int sign = 1;
  int64_t s = 0;
  for (int j = 0; j < 5; j++)
    if (columns & (1 << j)) {
      s += sign * a[n - 1][j] * det(a, n - 1, columns ^ (1 << j));
      sign = -sign;
    }
  return n % 2 ? s : -s;
}
bool positive_gram(const Case &rows) {
  // Gram matrix of the symmetric forms u v' + v u', bordered with their traces.
  Matrix a{};
  for (int i = 0; i < 4; i++) {
    auto [u, v] = rows[i];
    a[i][4] = a[4][i] = 2 * dot(u, v);
    for (int j = 0; j < 4; j++) {
      auto [x, y] = rows[j];
      a[i][j] = 2 * (dot(u, x) * dot(v, y) + dot(u, y) * dot(v, x));
    }
  }
  a[4][4] = 1;
  return det(a, 4, 15) > 0 && det(a, 5) > 0;
}

enum Result { basic, shear, gram, unresolved };
Result classify(const array<Cofactors, 8> &planes, const Case &rows) {
  Row first = planes[0].direction(rows[3][0]);
  int pivot = 0;
  while (pivot < 6 && !first[pivot])
    pivot++;
  if (pivot == 6)
    return basic;
  Row other{};
  uint64_t left = 0, right = 0;
  for (int s = 1; s < 16; s++) {
    Row t = planes[s / 2].direction(rows[3][s % 2]);
    if (t == Row{})
      return basic;
    bool same = true;
    for (int j = 0; j < 6; j++)
      if (first[j] * t[pivot] != t[j] * first[pivot]) {
        same = false;
        break;
      }
    if (same)
      continue;
    // Fast rejection before building the full masks of 60 comparisons.
    for (int i = 0; i < 6; i++)
      for (int j = 0; j < i; j++) {
        int x = abs(first[i] - first[j]), y = abs(t[i] - t[j]);
        for (int k = 0; k < 6; k++)
          if (k != i && k != j) {
            if ((x - abs(first[i] - first[k])) * (y - abs(t[i] - t[k])) < 0)
              return basic;
            if ((x - abs(first[j] - first[k])) * (y - abs(t[j] - t[k])) < 0)
              return basic;
          }
      }
    for (int w = other == Row{} ? 0 : 1; w <= 1; w++) {
      const Row &v = w ? t : first;
      uint64_t a = 0, b = 0;
      for (int i = 0; i < 6; i++)
        for (int j = 0; j < 6; j++)
          if (i != j)
            for (int k = 0; k < j; k++)
              if (i != k) {
                int x = abs(v[i] - v[j]) - abs(v[i] - v[k]);
                a = 2 * a + (x < 0);
                b = 2 * b + (x > 0);
              }
      left |= a;
      right |= b;
      if (left & right)
        return basic;
    }
    other = t;
  }
  if (other == Row{}) {
    for (auto [u, v] : rows)
      if (dot(u, first) || dot(v, first))
        return unresolved;
    for (int i = 0; i < 6; i++)
      for (int j = 0; j < i; j++)
        if (first[i] == first[j])
          return basic;
    return positive_gram(rows) ? gram : unresolved;
  }
  // The two directions agree on a collision. Only one question changes
  // under the shear, and the other direction separates its active factor.
  for (int i = 0; i < 6; i++)
    for (int j = 0; j < i; j++) {
      if (first[i] != first[j] || other[i] != other[j])
        continue;
      int active = 0;
      for (auto [u, v] : rows) {
        if (dot(v, first))
          swap(u, v);
        if (dot(u, first)) {
          if (dot(v, first) || !dot(v, other))
            return unresolved;
          active++;
        }
      }
      if (active == 1)
        return shear;
    }
  return unresolved;
}

int main() {
  Row perm{0, 1, 2, 3, 4, 5};
  vector<Row> group;
  do {
    group.push_back(perm);
  } while (next_permutation(perm.begin(), perm.end()));
  auto left = questions();
  vector<Factors> q;
  map<Factors, int> index;
  vector<int> firsts;
  while (!left.empty()) {
    firsts.push_back(q.size());
    set<Factors> orbit;
    for (auto g : group)
      orbit.insert(rename_question(*left.begin(), g));
    for (auto p : orbit) {
      index[p] = q.size();
      q.push_back(p);
      left.erase(p);
    }
  }
  const int n = q.size();
  vector<vector<int>> g(group.size(), vector<int>(n));
  for (int h = 0; h < (int)group.size(); h++)
    for (int j = 0; j < n; j++)
      g[h][j] = index.at(rename_question(q[j], group[h]));
  // A lexicographically minimal sorted quadruple has minimal prefixes.
  vector<pair<int, int>> jobs;
  for (int i : firsts)
    for (int j = i + 1; j < n; j++) {
      bool ok = true;
      for (auto &image : g) {
        int a = image[i], b = image[j];
        if (min(a, b) == i && max(a, b) < j) {
          ok = false;
          break;
        }
      }
      if (ok)
        jobs.emplace_back(i, j);
    }
  cout << n << " factor pairs, " << firsts.size() << " orbits\n";
  long long total = 0, moved = 0, projected = 0, failed = 0;
#pragma omp parallel for schedule(dynamic)                                     \
    reduction(+ : total, moved, projected, failed)
  for (int job = 0; job < (int)jobs.size(); job++) {
    auto [i, j] = jobs[job];
    vector<int> sym;
    for (int h = 0; h < (int)group.size(); h++)
      if (g[h][i] == i || g[h][j] == i)
        sym.push_back(h);
    for (int k = j + 1; k < n; k++) {
      bool ok = true;
      for (int h : sym) {
        int b = g[h][i] + g[h][j] - i, c = g[h][k];
        if (min(b, c) < j || (min(b, c) == j && max(b, c) < k)) {
          ok = false;
          break;
        }
      }
      if (!ok)
        continue;
      array<Cofactors, 8> planes;
      for (int t = 0; t < 8; t++)
        planes[t] = Cofactors(q[i][t / 4], q[j][t / 2 % 2], q[k][t % 2]);
      Case rows{q[i], q[j], q[k], {}};
      for (int l = k + 1; l < n; l++) {
        rows[3] = q[l];
        total++;
        Result result = classify(planes, rows);
        moved += result == shear;
        projected += result == gram;
        failed += result == unresolved;
      }
    }
  }
  cout << total << " cases, " << moved << " shears, " << projected
       << " Gram tests, " << failed << " unresolved\n";
  return failed || !total;
}
