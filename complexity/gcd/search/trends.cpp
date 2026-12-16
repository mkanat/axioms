#include "bisect.hpp"
#include "median-cost.hpp"
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <omp.h>
#include <string>
#include <vector>
using namespace gcd_cost;
namespace {
constexpr array<int, 7> waits = {0, 1, 2, 3, 4, 8, -1};
constexpr array<const char *, 16> names = {
    "fixed",  "switch1", "switch2", "switch3", "switch4", "switch8", "subtract", "mediant",
    "dyadic", "median",  "guided",  "guided1", "guided2", "guided3", "bisect4",  "bisect5"};
struct Witness {
  int f = -1, q = 0, p = 0;
  void include(Witness w) {
    if (w.f > f || (w.f == f && tie(w.q, w.p) < tie(q, p)))
      *this = w;
  }
};
struct Summary {
  int64_t count = 0, rs = 0, fs = 0, cs = 0;
  int r = 0, f = 0, c = 0, w = 0;
  vector<array<Witness, 6>> groups;
  void include(Charge cost, int p, int q, int copies = 1) {
    count += copies;
    rs += copies * int64_t(cost.r);
    fs += copies * int64_t(cost.f);
    cs += copies * int64_t(cost.c);
    r = max(r, cost.r);
    f = max(f, cost.f);
    c = max(c, cost.c);
    w = max(w, cost.work());
    if (int(groups.size()) <= r)
      groups.resize(r + 1);
    groups[cost.r][cost.c].include({cost.f, q, p});
  }
  void merge(const Summary &other) {
    count += other.count;
    rs += other.rs;
    fs += other.fs;
    cs += other.cs;
    r = max(r, other.r);
    f = max(f, other.f);
    c = max(c, other.c);
    w = max(w, other.w);
    if (groups.size() < other.groups.size())
      groups.resize(other.groups.size());
    for (size_t i = 0; i < other.groups.size(); i++)
      for (int j = 0; j < 6; j++)
        groups[i][j].include(other.groups[i][j]);
  }
  // Retain every componentwise maximal actual cost triple, including
  // non-extreme ones. Nonnegative prices cannot require a discarded run.
  void print(int n, const string &name, ofstream &summary, ofstream &paths) const {
    summary << n << "," << name << "," << count << "," << r << "," << f << "," << c << "," << w
            << "," << rs << "," << fs << "," << cs << "\n";
    array<int, 6> top;
    top.fill(-1);
    int worst = 0;
    for (int i = r; i >= 0; i--)
      for (int j = c; j >= 0; j--) {
        auto x = groups[i][j];
        if (x.f <= top[j])
          continue;
        for (int k = 0; k <= j; k++)
          top[k] = max(top[k], x.f);
        worst = max(worst, i + x.f + j);
        paths << n << "," << name << "," << i << "," << x.f << "," << j << "," << x.p << ","
              << x.q - x.p << "\n";
      }
    if (worst != w)
      throw logic_error("lost maximum");
  }
};
using Row = array<Summary, names.size()>;
void sweep(int n, ofstream &summary, ofstream &paths) {
  Row total{};
#pragma omp parallel
  {
    Row local{};
#pragma omp for schedule(dynamic, 4)
    for (int q = 2; q <= n; q++) {
      for (int p = 1; p * 2 <= q; p++) {
        if (gcd(p, q) != 1)
          continue;
        int copies = p * 2 == q ? 1 : 2;
        // The first seven procedures mirror their drawing on a swap.
        for (size_t i = 0; i < waits.size(); i++)
          local[i].include(Compact{}.measure(p, q - p, waits[i]), p, q, copies);
        for (int cap : {4, 5})
          local[10 + cap].include(Bisect{}.measure(p, q - p, cap), p, q, copies);
        for (int side = 0; side < copies; side++) {
          int m = side ? q - p : p;
          local[7].include(mediant(m, q), m, q);
          local[8].include(dyadic(m, q, n), m, q);
        }
      }
    }
#pragma omp critical
    for (size_t i = 0; i < names.size(); i++)
      total[i].merge(local[i]);
  }
  median_costs(n, total[0].count,
               [&](Charge cost, int p, int q) { total[9].include(cost, p, q); });
  // Run one variant at a time so that only one table of labels is live.
  for (int extra = 0; extra <= 3; ++extra) {
    auto &stats = total[10 + extra];
    median_costs(
        n, total[0].count, [&](Charge cost, int p, int q) { stats.include(cost, p, q); },
        extra);
    if (stats.r > total[9].r + extra || stats.r < total[9].r)
      throw logic_error("incorrect guide depth");
  }
  if (total[9].r != int(bit_width(unsigned(total[9].count))))
    throw logic_error("unbalanced tree");
  for (size_t i = 0; i < names.size(); i++) {
    if (total[i].count != total.front().count)
      throw logic_error("different sample counts");
    total[i].print(n, names[i], summary, paths);
  }
  summary.flush();
  paths.flush();
  cout << "N=" << n << " inputs=" << total.front().count
       << " worst work (fixed, switch1, bisect5) " << total[0].w << " " << total[1].w << " "
       << total[15].w << endl;
}
int number(const string &s) {
  size_t used = 0;
  int n = stoi(s, &used);
  if (used != s.size() || n < 2 || n > 16384)
    throw invalid_argument("cutoff must be 2 through 16384");
  return n;
}
} // namespace
int main(int argc, char **argv) try {
  if (argc < 3)
    throw invalid_argument("usage: trends DIR N... or trends --trace N");
  if (string(argv[1]) == "--trace") {
    int n = number(argv[2]);
    for (int q = 2; q <= n; q++)
      for (int p = 1; p < q; p++)
        if (gcd(p, q) == 1) {
          for (int wait : waits) {
            auto cost = Compact{}.measure(p, q - p, wait);
            cout << p << "," << q - p << "," << wait << "," << cost.r << "," << cost.f << ","
                 << cost.c << "\n";
          }
        }
    return 0;
  }
  filesystem::path dir(argv[1]);
  filesystem::create_directories(dir);
  ofstream totals(dir / "totals.csv"), paths(dir / "paths.csv");
  totals.exceptions(ios::failbit | ios::badbit);
  paths.exceptions(ios::failbit | ios::badbit);
  totals << "N,algorithm,count,R,F,C,W,sumR,sumF,sumC\n";
  paths << "N,algorithm,R,F,C,left,right\n";
  for (int i = 2; i < argc; i++)
    sweep(number(argv[i]), totals, paths);
  return 0;
} catch (const exception &e) {
  cerr << e.what() << "\n";
  return 1;
}
