#include "policy.hpp"
#include <charconv>
using namespace gcd_search;

// Rebuild independently at each cutoff and for each objective. This checks
// the score against the emitted tree, without the symbolic replay of --verify.
static Profile construct(int n, Objective metric) {
  Builder builder(metric);
  auto policy = builder.build(n);
  auto costs = profile(builder.emit(*policy));
  if (!costs.same_maxima(policy->cost))
    throw logic_error("constructed plan disagrees with dynamic program");
  return costs;
}

int main(int argc, char **argv) try {
  if (argc != 2)
    throw invalid_argument("usage: sweep MAX_N");
  string_view arg = argv[1];
  int limit = 0;
  auto [end, ec] = from_chars(arg.begin(), arg.end(), limit);
  if (ec != errc{} || end != arg.end() || limit < 2 || limit > (INT_MAX - 1) / 4)
    throw invalid_argument("invalid cutoff");
  vector<string> rows(limit + 1);
  vector<exception_ptr> errors(limit + 1);
#pragma omp parallel for schedule(dynamic, 1)
  for (int n = limit; n >= 2; --n) {
    try {
      auto w = construct(n, Objective::Work);
      int r = construct(n, Objective::Reads).r;
      int f = construct(n, Objective::Decisions).f;
      int c = construct(n, Objective::Creations).c;
      if (w.r < r || w.f < f || w.c < c)
        throw logic_error("inconsistent component minima");
      rows[n] = to_string(n);
      for (int value :
           {w.work(), w.r, w.f, w.c, w.rounds, w.witness.r, w.witness.f, w.witness.c, r, f, c})
        rows[n] += "," + to_string(value);
    } catch (...) {
      errors[n] = current_exception();
    }
  }
  cout << "N,W,R,F,C,rounds,path_R,path_F,path_C,min_R,min_F,min_C\n";
  for (int n = 2; n <= limit; ++n) {
    if (errors[n])
      rethrow_exception(errors[n]);
    cout << rows[n] << "\n";
  }
} catch (const exception &e) {
  cerr << e.what() << "\n";
  return 1;
}
