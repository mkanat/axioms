// Check the closed-subsystem obstruction described in the research note.
// Compile with -DLABELS=n (6 through 10). OpenMP is optional.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <stdexcept>
#include <utility>
#include <vector>
#ifndef LABELS
#define LABELS 10
#endif
namespace {
constexpr int N = LABELS, W = N - 1, K = N - 2, MAX = N * (N + 1);
static_assert(6 <= N && N <= 10);
using Row = std::array<int, N>;
using Projection = std::array<Row, N>;
using Mask = std::bitset<500>;
using Line = std::array<int64_t, N>;

struct Pair {
  int a, b;
  int eval(const Row &x) const { return x[a] + x[b]; }
  bool singleton() const { return a == b; }
  int mask() const { return (1 << a) | (1 << b); }
};
struct Triple {
  Pair a, b, c;
};
std::vector<Triple> catalog;
std::vector<int> reversed;
// Solutions of the equations imposed so far are X times the remaining
// free gaps, divided by denom. The mask records eliminated gaps.
struct Space {
  Projection X{};
  int d = W, denom = 1, removed = 0;
  bool equate(Pair p, Pair q) {
    Row u{};
    int first = -1;
    bool a = false, b = false;
    for (int h = 0; h < d; ++h) {
      int t = X[p.a][h] + X[p.b][h] - X[q.a][h] - X[q.b][h];
      u[h] = t;
      if (t > 0)
        a = true;
      if (t < 0)
        b = true;
      if (first < 0 && t)
        first = h;
    }
    if (first == -1)
      return true;
    if (!a || !b)
      return false;
    if (u[first] < 0)
      for (int h = 0; h < d; ++h)
        u[h] = -u[h];
    int which = first;
    for (int j = 0; j < W; ++j)
      if (!(removed >> j & 1) && which-- == 0) {
        removed |= 1 << j;
        break;
      }
    for (int t = 1; t < N; ++t) {
      bool any = false;
      int lead = X[t][first];
      for (int h = 0; h < d - 1; ++h) {
        int r = h + (h >= first);
        int64_t v = int64_t(X[t][r]) * u[first] - int64_t(lead) * u[r];
        if (v % denom)
          throw std::logic_error("nonintegral elimination");
        v /= denom;
        if (v > 1000000 || v < -1000000)
          throw std::overflow_error("coefficient");
        X[t][h] = int(v);
        if (v > X[t - 1][h])
          any = true;
      }
      if (!any)
        return false;
    }
    --d;
    denom = u[first];
    return true;
  }
  bool implies(Triple t) const {
    auto [a, b, c] = t;
    for (int h = 0; h < d; ++h) {
      int v = X[a.a][h] + X[a.b][h];
      if (v != X[b.a][h] + X[b.b][h] || v != X[c.a][h] + X[c.b][h])
        return false;
    }
    return true;
  }
  // For two free gaps, intersect the open intervals allowed for their ratio.
  bool possible() const {
    if (d != 2)
      return true;
    int64_t ln = 0, ld = 1, hn = 1, hd = 0;
    for (int t = 1; t < N; ++t) {
      int64_t a = X[t][0] - X[t - 1][0], b = X[t][1] - X[t - 1][1];
      if (a < 0 && -a * ld > ln * b) {
        ln = -a;
        ld = b;
      }
      if (b < 0 && a * hd < hn * (-b)) {
        hn = a;
        hd = -b;
      }
    }
    return ln * hd < hn * ld;
  }
};
struct Edge {
  Pair p, q;
  int group, cap;
  int eval(const Row &x) const { return p.eval(x) - q.eval(x); }
};
struct Geometry {
  std::vector<Edge> edges;
  std::vector<std::vector<Pair>> groups;
  int labels = 0;
  int index = 1;
  int complement[K]{};
  int cap = 0;
  bool loop = false;
  int rank = 0;
  explicit Geometry(const Space &s) : rank(W - s.d) {
    std::map<Row, std::vector<Pair>> G;
    Row tag{};
    for (int i = 0; i < N; ++i)
      for (int j = i; j < N; ++j) {
        for (int t = 0; t < s.d; ++t)
          tag[t] = s.X[i][t] + s.X[j][t];
        G[tag].push_back({i, j});
      }
    // Equal pairs must be strictly nested from outside to inside.
    for (const auto &item : G) {
      const auto &g = item.second;
      for (int i = 1; i < int(g.size()); ++i)
        if (g[i - 1].a >= g[i].a || g[i - 1].b <= g[i].b) {
          cap = 0;
          return;
        }
      if (g.size() < 3)
        continue;
      loop |= g.back().singleton();
      int k = g.size() - 2;
      cap += k;
      for (auto p : g) {
        labels |= p.mask();
      }
      for (int i = 0; i < int(g.size()); ++i)
        for (int j = i + 1; j < int(g.size()); ++j)
          edges.push_back({g[i], g[j], int(groups.size()), k});
      groups.push_back(g);
    }
    if (edges.size() > MAX)
      throw std::logic_error("too many arms");
    int a = 0;
    for (int i = 0; i < W; ++i)
      if (s.removed >> i & 1)
        complement[a++] = i;
    // Reduced common denominator of all the label coefficients.
    int g = s.denom;
    for (const auto &row : s.X)
      for (int i = 0; i < s.d; ++i)
        g = std::gcd(g, row[i]);
    index = s.denom / g;
  }
  // Work estimate for optional parallel scheduling only.
  int64_t estimate() const {
    std::array<int64_t, K + 1> f{};
    f[0] = 1;
    for (const auto &g : groups) {
      int cap = g.size() - 2, arms = g.size() * (g.size() - 1) / 2;
      for (int j = rank; j > 0; --j) {
        int64_t c = 1;
        for (int m = 1; m <= cap && m <= j; ++m) {
          c = c * (arms - m + 1) / m;
          f[j] += c * f[j - m];
        }
      }
    }
    return f[rank];
  }
};
struct Counts {
  int64_t spaces = 0, eligible = 0;
};
std::vector<Geometry> jobs;
Counts counts[K + 1];
// A greedy basis of triples suffices to find each candidate kernel. A tag
// is just a linear combination of columns. Verify identities on all columns.
void visit(const Space &s, int start, Mask inherited) {
  if (!s.possible())
    return;
  Line tag{};
  for (int i = 1; i < N; ++i)
    for (int h = 0; h < s.d; ++h)
      tag[i] += int64_t(s.X[i][h]) * (h + 1) * (h + 1) * (2 * h + 3);
  for (int i = 0; i < N; ++i)
    for (int j = 0; j < i; ++j)
      if (tag[i] == tag[j] &&
          std::equal(s.X[i].begin(), s.X[i].begin() + s.d, s.X[j].begin()))
        return;
  Mask known = inherited;
  int total = 0;
  bool canonical = true;
  for (int j = 0; j < int(catalog.size()); ++j) {
    auto [a, b, c] = catalog[j];
    if (tag[a.a] + tag[a.b] != tag[b.a] + tag[b.b] ||
        tag[a.a] + tag[a.b] != tag[c.a] + tag[c.b])
      continue;
    if (!s.implies(catalog[j]))
      continue;
    // A newly implied earlier triple would already have been taken.
    if (j < start && !inherited[j])
      return;
    known.set(j);
    ++total;
  }
  int rank = W - s.d;
  ++counts[rank].spaces;
  if (rank >= 2 && total >= rank) {
    // Test just one member of a reflection pair. Still extend both.
    for (int j = 0; j < int(catalog.size()); ++j)
      if (known[j] != known[reversed[j]]) {
        canonical = known[j];
        break;
      }
    if (canonical) {
      Geometry g(s);
      if (g.cap >= rank && g.loop) {
        ++counts[rank].eligible;
        jobs.push_back(std::move(g));
      }
    }
  }
  if (s.d == 1)
    return;
  for (int j = start; j < int(catalog.size()); ++j) {
    if (known[j])
      continue;
    auto [a, b, c] = catalog[j];
    Space next = s;
    if (!next.equate(a, b) || !next.equate(b, c))
      continue;
    known.set(j);
    visit(next, j + 1, known);
    known.reset(j);
  }
}
struct Stats {
  int64_t bases = 0, candidates = 0, eligible = 0, matrices = 0, peeled = 0,
          powers = 0, unresolved = 0;
};
// Given an unordered basis of positive arms, try both designations of
// the judge and all remaining alternatives at the corresponding mark.
template <int R> struct Trial {
  using Coeff = std::array<int, R>;
  using Matrix = std::array<Coeff, R>;
  using Large = __int128;
  const Geometry &g;
  const std::array<int, R> &selected;
  Stats &stats;
  int d = 0, bound = 0;
  struct Option {
    Coeff l;
    Pair q, p, r;
    int cover;
    bool short_row;
  };
  std::array<std::array<Option, 8>, R> options{};
  Coeff size{}, order{}, load{};
  std::array<int, R + 1> possible{};
  std::array<Option const *, R> choice{};
  static constexpr int LOOP = 1 << N, SHORT = 2 << N;
  const Edge &edge(int i) const { return g.edges[selected[i]]; }
  Trial(const Geometry &g, const std::array<int, R> &rows, int scale, Stats &s)
      : g(g), selected(rows), stats(s) {
    ++s.candidates;

    Matrix A{}, Z{};
    for (int i = 0; i < R; ++i) {
      const auto &a = edge(i);
      for (int j = 0; j < R; ++j) {
        int t = g.complement[j];
        A[i][j] = (a.p.a > t) + (a.p.b > t) - (a.q.a > t) - (a.q.b > t);
      }
      Z[i][i] = 1;
    }
    // Fraction-free Gauss-Jordan elimination gives Z=d A^{-1}.
    d = 1;
    for (int i = 0; i < R; ++i) {
      // Try the rows with fewest options first.
      int h = i;
      while (h < R && A[h][i] == 0)
        ++h;
      if (h == R)
        throw std::logic_error("unexpected dependence");
      if (h != i) {
        std::swap(A[h], A[i]);
        std::swap(Z[h], Z[i]);
      }
      int pivot = A[i][i];
      for (int j = 0; j < R; ++j)
        if (j != i) {
          int x = A[j][i];
          if (!x && pivot == d)
            continue;
          for (int k = i + 1; k < R; ++k)
            A[j][k] = (pivot * A[j][k] - x * A[i][k]) / d;
          for (int k = 0; k < R; ++k)
            Z[j][k] = (pivot * Z[j][k] - x * Z[i][k]) / d;
        }
      d = pivot;
    }
    if (std::abs(d) != scale)
      throw std::logic_error("unexpected determinant");

    // Store T=B A^{-1} as L/d after removing the common denominator.
    d /= g.index;
    bound = d * d;
    std::array<Coeff, N> labels{};
    for (int i = 0; i < R; ++i)
      labels[g.complement[i] + 1] = Z[i];
    for (int i = 1; i < N; ++i)
      for (int j = 0; j < R; ++j)
        labels[i][j] += labels[i - 1][j];
    auto coord = [&](Pair a, int j) { return labels[a.a][j] + labels[a.b][j]; };
    int all = 0;
    for (int i = R - 1; i >= 0; --i) {
      auto a = edge(i);
      int some = 0;
      for (auto r : g.groups[a.group]) {
        if (r.a == a.p.a || r.a == a.q.a)
          continue; // Pairs at one mark have disjoint supports.
        for (int o = 0; o < 2; ++o) {
          Pair q = o ? a.q : a.p, p = o ? a.p : a.q;
          int sign = o ? -1 : 1;
          if (std::abs(coord(r, i) - coord(p, i)) >= scale)
            continue;
          if (size[i] >= int(options[i].size()))
            throw std::logic_error("oversized group");
          auto &item = options[i][size[i]++];
          item.q = q;
          item.p = p;
          item.r = r;
          int norm = 0;
          for (int j = 0; j < R; ++j) {
            int v = sign * (coord(r, j) - coord(p, j));
            if (v % g.index)
              throw std::logic_error("nonintegral geometry");
            v /= g.index;
            norm += v * v;
            item.l[j] = v;
          }
          item.short_row = norm < bound;
          item.cover = q.mask() | (q.singleton() ? LOOP : 0) |
                       (item.short_row ? SHORT : 0);
          some |= item.cover;
        }
      }
      if (!size[i])
        return;
      all |= some;
      // Try the rows with fewest options first.
      int h = i;
      while (h + 1 < R && size[order[h + 1]] < size[i]) {
        order[h] = order[h + 1];
        ++h;
      }
      order[h] = i;
    }
    if (all != (g.labels | LOOP | SHORT))
      return;
    ++s.eligible;
    for (int i = R - 1; i >= 0; --i) {
      int k = order[i], v = possible[i + 1];
      for (int j = 0; j < size[k]; ++j)
        v |= options[k][j].cover;
      possible[i] = v;
    }
    dfs(0, 0);
  }
  // The load of row i is the partial sum of |L_ij L_ji|. Also test
  // the signed principal two-by-two determinants as soon as possible.
  void dfs(int i, int used) {
    if ((used | possible[i]) != possible[0])
      return;
    if (i == R) {
      test();
      return;
    }
    int row = order[i];
    for (int h = 0; h < size[row]; ++h) {
      const auto &x = options[row][h];
      if ((used | x.cover | possible[i + 1]) != possible[0])
        continue;
      bool good = true;
      int here = x.l[row] * x.l[row];
      for (int j = 0; j < i; ++j) {
        int col = order[j];
        const auto &y = *choice[col];
        int p = x.l[col] * y.l[row], a = x.l[row], b = y.l[col];
        if (!p)
          continue;
        if (p < 0) {
          b = -b;
          p = -p;
        }
        here += p;
        if (here >= bound || load[col] + p >= bound ||
            p >= bound + a * b - std::abs(d * (a + b))) {
          good = false;
          break;
        }
      }
      if (!good)
        continue;
      choice[row] = &x;
      load[row] = here;
      for (int j = 0; j < i; ++j) {
        int col = order[j];
        load[col] += std::abs(x.l[col] * choice[col]->l[row]);
      }
      dfs(i + 1, used | x.cover);
      for (int j = 0; j < i; ++j) {
        int col = order[j];
        load[col] -= std::abs(x.l[col] * choice[col]->l[row]);
      }
    }
  }
  // Every principal submatrix needs a short row and a short column.
  bool peel(bool transpose) const {
    int todo = (1 << R) - 1;
    while (todo) {
      int old = todo;
      for (int i = 0; i < R; ++i)
        if (todo >> i & 1) {
          int norm = 0;
          for (int j = 0; j < R; ++j)
            if (todo >> j & 1) {
              int m = transpose ? choice[j]->l[i] : choice[i]->l[j];
              norm += m * m;
            }
          if (norm < bound)
            todo ^= (1 << i);
        }
      if (todo == old)
        return false;
    }
    return true;
  }
  bool determinant(Matrix H) const {
    int64_t denominator = std::abs(d);
    // Starting at |d| divides each h-row minor by |d|^(h-1).
    // These are integers and every leading one must be positive.
    std::array<std::array<int64_t, R>, R> A{};
    for (int i = 0; i < R; ++i)
      for (int j = 0; j < R; ++j)
        A[i][j] = H[i][j];
    for (int h = 0; h < R; ++h) {
      int64_t p = A[h][h];
      if (p <= 0)
        return false;
      for (int i = h + 1; i < R; ++i)
        for (int j = h + 1; j < R; ++j) {
          int64_t num = p * A[i][j] - A[i][h] * A[h][j];
          if (num % denominator)
            throw std::logic_error("nonintegral signed minor");
          A[i][j] = num / denominator;
        }
      denominator = p;
    }
    return true;
  }
  // Every diagonal entry of each power must have magnitude below one.
  bool power(int mask) const {
    std::array<std::array<Large, R>, R> B{};
    for (int i = 0; i < R; ++i)
      B[i][i] = 1;
    Large lim = 1;
    for (int e = 1; e <= 11; ++e) {
      std::array<std::array<Large, R>, R> C{};
      for (int i = 0; i < R; ++i)
        for (int j = 0; j < R; ++j)
          for (int k = 0; k < R; ++k)
            C[i][j] += B[i][k] * (mask >> k & 1 ? -1 : 1) * choice[k]->l[j];
      B = C;
      lim *= std::abs(d);
      for (int i = 0; i < R; ++i)
        if (B[i][i] >= lim || B[i][i] <= -lim)
          return false;
    }
    return true;
  }
  void test() {
    ++stats.matrices;
    if (!peel(true) || !peel(false))
      return;
    ++stats.peeled;
    for (int m = 0; m < (1 << R); ++m) {
      int mask = (m & 1) ? (1 << R) - 1 - (m >> 1) : m >> 1;
      Matrix H;
      for (int i = 0; i < R; ++i)
        for (int j = 0; j < R; ++j)
          H[i][j] = (mask >> i & 1 ? -1 : 1) * choice[i]->l[j] +
                    (i == j ? std::abs(d) : 0);
      if (!determinant(H))
        return;
    }
    ++stats.powers;
    for (int mask = 0; mask < (1 << R); ++mask)
      if (!power(mask))
        return;
    ++stats.unresolved;
    std::cerr << "Unresolved " << d << ":";
    for (const auto &o : choice)
      std::cerr << " " << o->p.a << o->p.b << o->q.a << o->q.b << o->r.a
                << o->r.b;
    std::cerr << "\n";
  }
};

// Grow independent sets of positive arms, ignoring their signs. Each
// column of C is a vector of label values annihilating the chosen rows.
template <int R> struct Search {
  using Matrix = std::array<Row, R>;
  const Geometry &g;
  Stats &s;
  using Indices = std::array<int, R>;
  Indices selected{};
  int stop;
  Search(const Geometry &g, Stats &stats, int first, int end)
      : g(g), s(stats), stop(end) {
    Matrix C{};
    for (int i = 0; i < R; ++i)
      for (int t = g.complement[i] + 1; t < N; ++t)
        C[i][t] = 1;
    grow(0, first, 0, C, 1);
  }
  void grow(int depth, int start, int at, const Matrix &C, int scale) {
    const int size = g.edges.size();
    // Two rows left. Test all pairs using the two remaining columns.
    if (depth == R - 2) {

      int x[MAX], y[MAX];
      int bound = scale * g.index;
      for (int p = start; p < size; ++p) {
        x[p] = g.edges[p].eval(C[depth]);
        y[p] = g.edges[p].eval(C[depth + 1]);
      }
      for (int p = start; p < size - 1 && (depth || p < stop); ++p) {
        const auto &a = g.edges[p];
        int mult =
            depth && g.edges[selected[depth - 1]].group == a.group ? at + 1 : 1;
        if (mult > a.cap || (!x[p] && !y[p]))
          continue;
        for (int q = p + 1; q < size; ++q) {
          if (mult == a.cap && g.edges[q].group == a.group)
            continue;
          int det = std::abs(x[p] * y[q] - x[q] * y[p]);
          if (!det)
            continue;
          ++s.bases;
          if (det % bound)
            throw std::logic_error("index failure");
          // The denominator test in the notes excludes ratios one and two.
          if (det < 3 * bound)
            continue;
          selected[depth] = p;
          selected[depth + 1] = q;
          Trial<R> trial(g, selected, det / scale, s);
        }
      }
      return;
    }
    for (int p = start; p <= size - (R - depth) && (depth || p < stop); ++p) {
      const auto &a = g.edges[p];
      int mult =
          depth && g.edges[selected[depth - 1]].group == a.group ? at + 1 : 1;
      if (mult > a.cap)
        continue;
      int h = depth;
      while (h < R && !a.eval(C[h]))
        ++h;
      if (h == R)
        continue;
      int d = a.eval(C[h]);
      Matrix next;
      for (int j = depth + 1; j < R; ++j) {
        int v = j == h ? depth : j;
        int e = a.eval(C[v]);
        for (int l = 0; l < N; ++l) {
          int num = d * C[v][l] - e * C[h][l];
          if (num % scale)
            throw std::logic_error("nonintegral basis update");
          next[j][l] = num / scale;
        }
      }
      selected[depth] = p;
      grow(depth + 1, p + 1, mult, next, std::abs(d));
    }
  }
};

template <int R> void solve(const Geometry &g, Stats &s, int first, int stop) {
  if (g.rank == R) {
    Search<R> work(g, s, first, stop);
  } else if constexpr (R > 2)
    solve<R - 1>(g, s, first, stop);
}
struct Task {
  int id, first, stop;
  int64_t cost;
  Stats stats{};
};
} // namespace
int main() {
  std::map<Row, int> lookup;
  for (int a = 0; a < N; ++a)
    for (int b = a + 1; b < N; ++b)
      for (int c = b + 1; c < N; ++c)
        for (int d = c; d < N; ++d)
          for (int e = d + 1; e < N; ++e)
            for (int f = e + 1; f < N; ++f) {
              lookup[Row{a, b, c, d, e, f}] = catalog.size();
              catalog.push_back({{a, f}, {b, e}, {c, d}});
            }
  for (auto [x, y, z] : catalog)
    reversed.push_back(
        lookup.at(Row{W - x.b, W - y.b, W - z.b, W - z.a, W - y.a, W - x.a}));
  Space start;
  for (int i = 1; i < N; ++i)
    for (int j = 0; j < i; ++j)
      start.X[i][j] = 1;
  visit(start, 0, {});

  std::vector<Task> tasks;
  for (int j = 0; j < int(jobs.size()); ++j) {
    auto &g = jobs[j];
    int m = g.edges.size();
    auto cost = g.estimate();
    if (cost > 10000000) {
      for (int k = 0; k < m; ++k)
        tasks.push_back({j, k, k + 1, cost / m});
    } else
      tasks.push_back({j, 0, m, cost});
  }
  std::sort(tasks.begin(), tasks.end(),
            [](const Task &a, const Task &b) { return a.cost > b.cost; });
#ifdef _OPENMP
#pragma omp parallel for schedule(dynamic)
#endif
  for (size_t i = 0; i < tasks.size(); ++i) {
    auto &t = tasks[i];
    solve<K>(jobs[t.id], t.stats, t.first, t.stop);
  }
  Stats totals[K + 1];
  for (const auto &t : tasks) {
    auto &s = totals[jobs[t.id].rank];
    s.bases += t.stats.bases;
    s.candidates += t.stats.candidates;
    s.eligible += t.stats.eligible;
    s.matrices += t.stats.matrices;
    s.peeled += t.stats.peeled;
    s.powers += t.stats.powers;
    s.unresolved += t.stats.unresolved;
  }
  std::cout << "rank kernels eligible bases retained options matrices peeled "
               "powers unresolved\n";
  bool failed = false;
  for (int r = 2; r <= K; ++r) {
    const auto &s = totals[r];
    std::cout << r << " " << counts[r].spaces << " " << counts[r].eligible
              << " " << s.bases << " " << s.candidates << " " << s.eligible
              << " " << s.matrices << " " << s.peeled << " " << s.powers << " "
              << s.unresolved << "\n";
    failed |= s.unresolved != 0;
  }
  return failed;
}
