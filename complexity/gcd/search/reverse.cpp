#include "bisect.hpp"
#include <fstream>
#include <gmpxx.h>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
#include <vector>
using namespace gcd_cost;
namespace {
using Z = mpz_class;
using Pair = pair<Z, Z>;
// Ordered by increasing short arm and strictly decreasing long arm.
struct Minimal {
  vector<Pair> rows;
  void add(const Z &x, const Z &y) {
    auto i = lower_bound(rows.begin(), rows.end(), x,
                         [](const Pair &a, const Z &b) { return a.first < b; });
    if (i != rows.begin() && prev(i)->second <= y)
      return;
    if (i != rows.end() && i->first == x && i->second <= y)
      return;
    auto j = i;
    while (j != rows.end() && j->second >= y)
      ++j;
    rows.emplace(rows.erase(i, j), x, y);
  }
};
using Groups = map<int, Minimal>;
using Layer = map<int, Groups>;

// Work backwards from a sorted pair of adjacent arms, in units of their
// GCD. At fixed charges, a larger pair in both coordinates can be dropped.
class Reverse {
  int cap;
  Z limit;
  Layer rest;
  map<pair<int, int>, Pair, greater<>> roots;
  void push(int r, int p, const Z &x, const Z &y) {
    if (x + y <= limit)
      rest[r][p].add(x, y);
  }
  void root(int r, int p, const Z &x, const Z &y) {
    if (x + y > limit)
      return;
    auto [it, fresh] = roots.try_emplace({r, p}, x, y);
    if (!fresh) {
      auto &[a, b] = it->second;
      if (x + y < a + b || (x + y == a + b && x < a))
        it->second = {x, y};
    }
  }
  // The first phase cannot need a replacement midpoint. After
  // an initial near step the long endpoint is still protected too.
  void first(int r, int p, const Z &x, const Z &y) {
    root(r, p, x, y);
    root(r + 1, p + 1, y, x + y);
  }
  void extend(int r, int p, const Z &x, const Z &y) {
    Z s = x + y;
    if (s + y <= limit) {
      push(r + 1, p + 1, y, s);
      root(r + 2, p + 2, s, y + s); // near, near
    }
    for (int i = 1;; ++i) {
      Z b = (s << i) + x;
      if (s + b > limit)
        break;
      int reads = r + 2 * i + 2, places = p + 2 * i + 1;
      first(reads, places, s, b); // long or near, long
      push(reads, places + (cap == 4), s, b);
    }
  }

public:
  Reverse(int cap, Z n) : cap(cap), limit(n) {
    first(1, 0, 1, 1);
    push(1, 0, 1, 1);
    for (int i = 1; (Z(1) << i) + 2 <= limit; ++i) {
      Z b = (Z(1) << i) + 1;
      first(2 * i + 2, 2 * i, 1, b);
      push(2 * i + 2, 2 * i + (i >= 2 && cap == 4), 1, b);
    }
    while (!rest.empty()) {
      auto batch = rest.extract(rest.begin());
      for (auto &[p, group] : batch.mapped())
        for (auto &[x, y] : group.rows)
          extend(batch.key(), p, x, y);
    }
  }
  void report(const Z &n, ofstream &out) const {
    int best = -1, w = 0, checks = 0;
    for (auto &[key, arms] : roots) {
      auto [r, p] = key;
      if (p <= best)
        continue;
      auto &[x, y] = arms;
      if (x + y > n)
        continue;
      // Independent forward execution must attain all three upper
      // charges at once. Never turn an unreached bound into a result.
      auto a = Bisect<SkipTrace, Z>{}.measure(x, y, cap);
      ++checks;
      if (a.r != r || a.f != 2 * p || a.c != cap) {
        throw logic_error("unattained envelope at " + n.get_str() + " cap " + to_string(cap) +
                          " arms " + x.get_str() + "," + y.get_str() + " expected R,P " +
                          to_string(r) + "," + to_string(p) + " found " + to_string(a.r) + "," +
                          to_string(a.f / 2) + "," + to_string(a.c));
      }
      w = max(w, a.work());
      best = p;
      out << n << ",bisect" << cap << "," << a.r << "," << a.f << "," << a.c << "," << x << ","
          << y << "\n";
    }
    if (!checks)
      throw logic_error("missing certificate");
    out.flush();
    cout << "N=" << n << " cap=" << cap << " W=" << w << " paths=" << checks << endl;
  }
};
} // namespace
int main(int argc, char **argv) try {
  if (argc == 4 && string(argv[1]) == "--run") {
    Z a(argv[2], 10), b(argv[3], 10), answer;
    for (int cap : {4, 5}) {
      auto c = Bisect<SkipTrace, Z>{}.measure(a, b, cap, &answer);
      cout << "bisect" << cap << " answer " << answer << " W=" << c.work() << " R,F,C=" << c.r
           << "," << c.f << "," << c.c << endl;
    }
    return 0;
  }
  if (argc < 3)
    throw invalid_argument("usage: reverse output.csv N ... or reverse --run A B");
  vector<Z> cutoffs;
  for (int j = 2; j < argc; ++j) {
    string s = argv[j];
    Z n;
    if (s.starts_with("2^")) {
      size_t pos;
      int b = stoi(s.substr(2), &pos);
      if (pos != s.size() - 2 || b < 1 || b > 128)
        throw invalid_argument("exponent");
      n = Z(1) << b;
    } else
      n = Z(s, 10);
    if (n < 2 || n > (Z(1) << 128))
      throw invalid_argument("cutoff range");
    cutoffs.push_back(n);
  }
  sort(cutoffs.begin(), cutoffs.end());
  cutoffs.erase(unique(cutoffs.begin(), cutoffs.end()), cutoffs.end());
  ofstream out(argv[1]);
  out.exceptions(ios::badbit | ios::failbit);
  out << "N,algorithm,R,F,C,left,right\n";
  for (int cap : {4, 5}) {
    Reverse table(cap, cutoffs.back());
    for (auto &n : cutoffs)
      table.report(n, out);
  }
} catch (exception const &e) {
  cerr << e.what() << "\n";
  return 1;
}
