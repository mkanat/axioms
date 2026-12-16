#include "bisect-compiler.hpp"
#include "dyadic.hpp"
#include "line.hpp"
#include "paired.hpp"
#include "policy.hpp"
#include "run.hpp"
#include "single.hpp"
#include "two.hpp"
#include <charconv>
using namespace gcd_search;

static int number(string_view arg, int limit, int low = 1) {
  int n = 0;
  auto [end, error] = from_chars(arg.begin(), arg.end(), n);
  if (error != errc{} || end != arg.end() || n < low || n > limit)
    throw invalid_argument("expected an integer in [" + to_string(low) + "," +
                           to_string(limit) + "]");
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
    cout << "gcd-search N [--jobs J] [--seconds S] [--max-work W] [--exhaustive] "
            "[--construct|--line|--mediant|--dyadic|--median|--guided|--bisect] [--minimize "
            "W|R|F|C] "
            "[--verify] "
            "[--run P "
            "Q] [--quiet]\n"
            "             [--reads R] [--decisions F] [--creations C] [--feasible]\n"
            "             [--save FILE] [--load FILE] [--checkpoint DIR]\n";
    return argc < 2 ? 1 : 0;
  }
  int n = number(argv[1], (INT_MAX - 1) / 4);
  if (n < 2)
    throw invalid_argument("N must be at least 2");
  int jobs = min(16, omp_get_max_threads()), seconds = 0, limit = INT_MAX;
  Limits caps{INT_MAX, INT_MAX, INT_MAX, INT_MAX};
  bool bisect = false, guided = false, median = false, dyadic = false, line = false,
       mediant = false;
  bool feasible = false;
  string save, load, checkpoint;
  int a = 0, b = 0;
  Objective objective = Objective::Work;
  bool exhaustive = false, construct = false, quiet = false, check = false;
  for (int i = 2; i < argc; i++) {
    string opt = argv[i];
    if (opt == "--feasible") {
      feasible = true;
      continue;
    }
    if (opt == "--verify") {
      check = true;
      continue;
    }
    if (opt == "--run" && i + 2 < argc) {
      a = number(argv[++i], INT_MAX - 1);
      b = number(argv[++i], INT_MAX - a);
      continue;
    }
    if (opt == "--bisect") {
      bisect = true;
      continue;
    }
    if (opt == "--guided") {
      guided = true;
      continue;
    }
    if (opt == "--median") {
      median = true;
      continue;
    }
    if (opt == "--dyadic") {
      dyadic = true;
      continue;
    }
    if (opt == "--mediant") {
      mediant = true;
      continue;
    }
    if (opt == "--line") {
      line = true;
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
      if (metric == "W")
        objective = Objective::Work;
      else if (metric == "R")
        objective = Objective::Reads;
      else if (metric == "F")
        objective = Objective::Decisions;
      else if (metric == "C")
        objective = Objective::Creations;
      else
        throw invalid_argument("expected W, R, F or C");
    } else if (opt == "--jobs")
      jobs = number(argv[++i], 1024);
    else if (opt == "--seconds")
      seconds = number(argv[++i], INT_MAX);
    else if (opt == "--max-work")
      limit = number(argv[++i], INT_MAX - 1, 0);
    else if (opt == "--reads")
      caps.r = number(argv[++i], INT_MAX - 1, 0);
    else if (opt == "--decisions")
      caps.f = number(argv[++i], INT_MAX - 1, 0);
    else if (opt == "--creations")
      caps.c = number(argv[++i], INT_MAX - 1, 0);
    else if (opt == "--save")
      save = argv[++i];
    else if (opt == "--load")
      load = argv[++i];
    else if (opt == "--checkpoint")
      checkpoint = argv[++i];
    else
      throw invalid_argument("unknown option " + opt);
  }
  if ((line || mediant || dyadic || median || guided || bisect) &&
      ((int(line) + int(mediant) + int(dyadic) + int(median) + int(guided) + int(bisect) > 1) ||
       construct || exhaustive || feasible || !checkpoint.empty() || !load.empty() ||
       objective != Objective::Work))
    throw invalid_argument("choose one constructor with optional cost limits");
  if (construct && exhaustive)
    throw invalid_argument("--construct and --exhaustive are mutually exclusive");
  if (check && !construct && !line && !mediant && !dyadic && !median && !guided && !bisect)
    throw invalid_argument("--verify is only needed with --construct");
  if (((construct || !load.empty()) && (feasible || !checkpoint.empty())) ||
      (!load.empty() && (exhaustive || construct || objective != Objective::Work)))
    throw invalid_argument("choose a search, construction, or saved-plan replay");
  if (feasible && objective != Objective::Work)
    throw invalid_argument("choose --feasible or --minimize");
  const int requestedReads = caps.r;
  // A block between placements never needs the same question twice (§10.14).
  // Saturate arithmetic before converting to the integer search counters.
  if (caps.c < INT_MAX && caps.f < INT_MAX && caps.r == INT_MAX) {
    int64_t s = int64_t(caps.c) + 3;
    int64_t horizon = 1;
    for (auto factor : vector<int64_t>{s, s, s, 2, int64_t(caps.c) + caps.f + 1})
      horizon = min<int64_t>(INT_MAX, horizon * factor);
    caps.r = int(horizon);
  }
  auto total = int64_t(caps.r) + caps.f + caps.c;
  if (total < limit)
    limit = int(total);
  caps.w = limit;
  bool direct_creations = !construct && !exhaustive && objective == Objective::Creations &&
                          n <= 128 && limit == INT_MAX && caps.f == INT_MAX &&
                          caps.r == INT_MAX;
  if (!direct_creations && !construct && (feasible || objective != Objective::Work) &&
      limit == INT_MAX)
    throw invalid_argument("supply --max-work or finite --decisions and --creations");
  using Clock = Control::Clock;
  auto start = Clock::now();
  auto elapsed = [&] { return chrono::duration<double>(Clock::now() - start).count(); };
  Control ctl;
  if (seconds)
    ctl.deadline = start + chrono::seconds(seconds);
  auto verify_plan = [&](const Plan &p, Limits allowance) {
    ctl.stop = false;
    auto stats = replay(ctl, n, p, jobs);
    if (!stats.same_maxima(profile(p)) || !allowance.accepts(stats))
      throw logic_error("plan failed budget replay");
    return stats;
  };
  cout << "cutoff " << n << "  workers " << jobs << "  limits W,R,F,C";
  for (int x : {caps.w, caps.r, caps.f, caps.c})
    cout << " " << (x == INT_MAX ? "any" : to_string(x));
  cout << endl;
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
  auto publish = [&](const Plan &p) {
    if (!save.empty())
      save_plan(save, n, p);
    present(p);
  };
  if (!load.empty()) {
    auto p = load_plan(load, n);
    auto stats = verify_plan(p, caps);
    cout << "replayed work " << stats.work();
    print_costs(stats);
    publish(p);
    return 0;
  }
  if (mediant || dyadic || median || guided || bisect) {
    auto plan = bisect   ? bisect_plan(n, caps.c <= 4 ? 4 : 5)
                : guided ? Dyadic(n).guided(requestedReads)
                : median ? Dyadic(n).median()
                : dyadic ? Dyadic(n).build()
                         : Mediant(n).build();
    auto name = bisect   ? "bisect"
                : guided ? "guided"
                : median ? "median"
                : dyadic ? "dyadic"
                         : "mediant";
    if (!plan || !caps.accepts(profile(plan))) {
      cout << "unresolved: " << name << " candidate exceeds the specified limits" << endl;
      return 2;
    }
    auto stats = verify_plan(plan, caps);
    cout << "verified " << name << " upper bound " << stats.work();
    print_costs(stats);
    publish(plan);
    return 0;
  }
  if (line) {
    LineBuilder search(n, ctl);
    auto plan = search.build(caps);
    if (!plan) {
      cout << "unresolved in line search: "
           << (search.exhausted() ? "state limit" : "no candidate") << endl;
      return 2;
    }
    auto stats = verify_plan(plan, caps);
    cout << "verified line upper bound " << stats.work();
    print_costs(stats);
    publish(plan);
    return 0;
  }
  Builder builder(objective);
  auto upper = builder.build(n);
  auto candidate = builder.emit(*upper);
  auto costs = profile(candidate);
  if (!costs.same_maxima(upper->cost))
    throw logic_error("cost mismatch");
  auto consider = [&](const Plan &alternative) {
    auto price = profile(alternative);
    auto rank = [&](const Profile &p) { return pair{score(objective, p), p.work()}; };
    if (caps.accepts(price) && (!caps.accepts(costs) || rank(price) < rank(costs))) {
      candidate = alternative;
      costs = price;
    }
  };
  if (!construct && n == 6)
    consider(sixths());
  if (!construct && n >= 4 && n <= 6)
    consider(fewer_reads(n));
  if (!construct && !exhaustive && n >= 7 && n <= 19 && caps.f >= 2 && caps.c >= 2 &&
      caps.w >= 7) {
    LineBuilder search(n, ctl);
    if (auto alternative = search.build(caps))
      consider(alternative);
  }
  if (!construct && !exhaustive && n >= 7 && n <= 128 && caps.c >= 2 &&
      (objective == Objective::Creations || caps.c == 2) &&
      (costs.c > 2 || !caps.accepts(costs))) {
    consider(Dyadic(n).build());
    if (n <= 32)
      consider(Mediant(n).build());
  }
  if (!construct && !exhaustive && n >= 7 && n <= 128 && caps.c >= 4 &&
      objective != Objective::Creations) {
    consider(bisect_plan(n, 4));
    if (caps.c >= 5)
      consider(bisect_plan(n, 5));
  }
  bool fits = caps.accepts(costs);
  // When the unrestricted creation lower bound is attained, no larger
  // work horizon could improve the answer. Never infer this from a
  // restricted candidate alone.
  if (direct_creations && caps.c >= floor_creations(n)) {
    if (!fits || costs.c != floor_creations(n))
      throw Interrupted("missing witness for the creation lower bound");
    caps.w = costs.work();
  }
  if (construct) {
    if (!fits)
      throw invalid_argument("restricted candidate exceeds requested limits");
    if (check || !save.empty())
      verify_plan(candidate, caps);
    cout << "constructive upper bound " << costs.work();
    print_costs(costs);
    if (check || !save.empty())
      cout << "verified upper bound only   " << ctl.queries << " arithmetic checks\n";
    publish(candidate);
    return 0;
  }
  auto field = [&](Limits &b) -> int & {
    switch (objective) {
    case Objective::Reads:
      return b.r;
    case Objective::Decisions:
      return b.f;
    case Objective::Creations:
      return b.c;
    default:
      return b.w;
    }
  };
  const char *metric = objective == Objective::Reads       ? "R"
                       : objective == Objective::Decisions ? "F"
                       : objective == Objective::Creations ? "C"
                                                           : "W";
  int floor = exhaustive ? 1 : floor_work(n);
  int lower = objective == Objective::Work ? floor : 0;
  if (objective == Objective::Creations && !exhaustive)
    lower = floor_creations(n);
  if (feasible)
    lower = caps.w;
  int high = min(field(caps), caps.w);
  if (fits && !feasible && !exhaustive)
    high = min(high, score(objective, costs));
  if (!exhaustive && (caps.w < floor || caps.r == 0 || (n >= 4 && (!caps.c || !caps.f)) ||
                      (n >= 5 && caps.f < 2) || (n >= 6 && caps.c == 1 && caps.f < 3) ||
                      caps.c < floor_creations(n)))
    high = -1;
  if (fits && !exhaustive) {
    cout << "candidate work " << costs.work();
    print_costs(costs);
  }
  optional<SingleBound> single;
  for (; lower <= high && lower < INT_MAX; ++lower) {
    auto allowed = caps;
    field(allowed) = lower;
    auto budget = allowed.trim();
    ctl.stop = false;
    try {
      cout << "trying W,R,F,C " << budget.w << " " << budget.r << " " << budget.f << " "
           << budget.c << endl;
      Plan plan;
      if (!exhaustive && budget.accepts(costs))
        plan = candidate;
      else if (budget.w >= floor) {
        bool possible = true;
        if (!exhaustive && budget.c == 1 && n >= 6 && budget.f < 3) {
          possible = false;
          cout << "excluded by the outer-third test" << endl;
        } else if (!exhaustive && budget.c == 1 && n >= 5 && budget.w <= 8) {
          if (!single)
            single.emplace(ctl, n);
          possible = single->possible(budget.w, budget.r);
          if (!possible)
            cout << "excluded by the one-helper comparison game" << endl;
        }
        if (possible)
          plan = trial(n, budget, jobs, ctl, checkpoint);
      }
      if (plan) {
        auto stats = verify_plan(plan, budget);
        if (!feasible && score(objective, stats) != lower)
          throw logic_error("first success disagrees with requested objective");
        if (feasible)
          cout << "feasible";
        else
          cout << "optimum " << metric << "=" << lower;
        cout << "  work " << stats.work();
        print_costs(stats);
        publish(plan);
        cout << "verified   " << ctl.queries << " arithmetic checks   " << elapsed() << " s\n";
        return 0;
      }
      cout << "excluded " << metric << "<=" << lower << "  " << ctl.nodes << " nodes  "
           << elapsed() << " s" << endl;
    } catch (const Interrupted &e) {
      cout << "unresolved at " << metric << "=" << lower << "  " << e.what() << "  "
           << ctl.nodes << " nodes  " << ctl.queries << " checks  " << elapsed() << " s"
           << endl;
      return 2;
    }
  }
  if (high == INT_MAX)
    throw overflow_error("search horizon exhausted");
  cout << "infeasible under the stated limits" << endl;
  return 3;
} catch (const Interrupted &e) {
  cout << "unresolved  " << e.what() << endl;
  return 2;
} catch (const exception &e) {
  cerr << e.what() << "\n";
  return 1;
}
