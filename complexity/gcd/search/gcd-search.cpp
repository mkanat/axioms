#include "policy.hpp"
#include "run.hpp"
#include <charconv>
using namespace gcd_search;

static int number(string_view arg, int limit) {
  int n = 0;
  auto [end, error] = from_chars(arg.begin(), arg.end(), n);
  if (error != errc{} || end != arg.end() || n < 1 || n > limit)
    throw invalid_argument("expected an integer in [1," + to_string(limit) + "]");
  return n;
}

static void print_costs(const Profile &cost) {
  auto path = cost.witness;
  cout << "  maxima (R,F,C) = (" << cost.r << "," << cost.f << "," << cost.c
       << ")  max instruction rounds " << cost.rounds << "  worst-work path (R,F,C) = ("
       << path.r << "," << path.f << "," << path.c << ")" << endl;
}

int main(int argc, char **argv) try {
  if (argc < 2 || string_view(argv[1]) == "--help") {
    cout << "gcd-search N [--jobs J] [--seconds S] [--max-work W] [--exhaustive] [--construct] "
            "[--minimize R|F|C] [--verify] [--run P Q] [--quiet]\n";
    return argc < 2 ? 1 : 0;
  }
  int n = number(argv[1], (INT_MAX - 1) / 4);
  if (n < 2)
    throw invalid_argument("N must be at least 2");
  int jobs = omp_get_max_threads(), seconds = 0, limit = 4 * (n - 2) + 1;
  int a = 0, b = 0;
  Objective objective = Objective::Work;
  bool exhaustive = false, construct = false, quiet = false, check = false;
  for (int i = 2; i < argc; i++) {
    string opt = argv[i];
    if (opt == "--verify") {
      check = true;
      continue;
    }
    if (opt == "--run" && i + 2 < argc) {
      a = number(argv[++i], INT_MAX - 1);
      b = number(argv[++i], INT_MAX - a);
      continue;
    }
    if (opt == "--construct") {
      construct = true;
      continue;
    }
    if (opt == "--quiet") {
      quiet = true;
      continue;
    }
    if (opt == "--exhaustive") {
      exhaustive = true;
      continue;
    }
    if (i + 1 == argc)
      throw invalid_argument("missing option value");
    if (opt == "--minimize") {
      string metric = argv[++i];
      if (metric == "R")
        objective = Objective::Reads;
      else if (metric == "F")
        objective = Objective::Decisions;
      else if (metric == "C")
        objective = Objective::Creations;
      else
        throw invalid_argument("expected R, F or C");
    } else if (opt == "--jobs")
      jobs = number(argv[++i], 1024);
    else if (opt == "--seconds")
      seconds = number(argv[++i], INT_MAX);
    else if (opt == "--max-work")
      limit = min(limit, number(argv[++i], INT_MAX - 1));
    else
      throw invalid_argument("unknown option " + opt);
  }
  if (construct && exhaustive)
    throw invalid_argument("--construct and --exhaustive are mutually exclusive");
  if (check && !construct)
    throw invalid_argument("--verify is only needed with --construct");
  if (!construct && objective != Objective::Work)
    throw invalid_argument("--minimize requires --construct");
  using Clock = Control::Clock;
  auto start = Clock::now();
  auto elapsed = [&] { return chrono::duration<double>(Clock::now() - start).count(); };
  int lower = exhaustive ? 1 : floor_work(n);
  cout << "cutoff " << n << "  workers " << jobs << "  starting lower bound " << lower << endl;
  Builder builder(objective);
  auto upper = builder.build(n);
  auto candidate = builder.emit(*upper);
  auto costs = profile(candidate);
  if (!costs.same_maxima(upper->cost))
    throw logic_error("constructed plan disagrees with dynamic program");
  if (objective != Objective::Work)
    cout << "restricted component minimum "
         << (objective == Objective::Reads       ? "R"
             : objective == Objective::Decisions ? "F"
                                                 : "C")
         << " = " << score(objective, costs) << "\n";
  cout << "constructive upper bound " << costs.work() << "   " << builder.memo.size()
       << " subproblems";
  print_costs(costs);
  if (costs.work() < lower)
    throw logic_error("conflicting bounds");
  auto present = [&](const Plan &p) {
    if (!quiet)
      print(p, cout);
    if (a) {
      auto r = execute(p, a, b);
      cout << "run " << a << ":" << b << "   answer " << r.measure << "   work "
           << r.cost.work() << "   (R,F,C) = (" << r.cost.r << "," << r.cost.f << ","
           << r.cost.c << ")" << (r.resumed ? "   used handoff" : "") << "\n";
    }
  };
  if (construct) {
    if (check) {
      Control ctl;
      if (seconds)
        ctl.deadline = start + chrono::seconds(seconds);
      auto stats = replay(ctl, n, candidate, jobs);
      if (!stats.same_maxima(costs))
        throw logic_error("cost mismatch");
      cout << "verified upper bound only   " << ctl.queries << " arithmetic checks\n";
    }
    present(candidate);
    return 0;
  }
  limit = min(limit, costs.work());
  for (; lower <= limit; lower++) {
    Control ctl;
    if (seconds)
      ctl.deadline = start + chrono::seconds(seconds);
    try {
      auto plan =
          (!exhaustive && lower == costs.work()) ? candidate : trial(n, lower, jobs, ctl);
      if (plan) {
        ctl.stop = false;
        auto stats = replay(ctl, n, plan, jobs);
        if (stats.work() != lower)
          throw logic_error("work did not match first successful threshold");
        cout << "optimum " << lower;
        print_costs(stats);
        present(plan);
        cout << "verified   " << ctl.queries << " arithmetic checks   " << elapsed() << " s\n";
        return 0;
      }
      cout << "no solution through work " << lower << "   " << ctl.nodes << " nodes   "
           << elapsed() << " s" << endl;
    } catch (const Interrupted &e) {
      cerr << e.what() << " at budget " << lower << " after " << ctl.nodes << " nodes and "
           << ctl.queries << " queries\n";
      break;
    }
  }
  cout << "unresolved   " << lower << " <= optimum <= " << costs.work() << "\n";
  present(candidate);
  return 2;
} catch (const exception &e) {
  cerr << e.what() << "\n";
  return 1;
}
