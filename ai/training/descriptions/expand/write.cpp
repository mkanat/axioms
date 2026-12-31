// Hold the author out of the writing process. Each input line contains
// only the short row, visible prose and an opaque ledger position.
#include "reuse.hpp"
#include "rules.hpp"
#include <chrono>
#include <iostream>

namespace {
using namespace expand;
struct Observed {
  Id number, cut, articles, exact, matched;
};
struct Answer {
  Result evidence;
  Reply words;
};
static_assert(sizeof(Observed) == 5 * sizeof(Id));
static_assert(sizeof(Answer) == 19 * sizeof(Id));

void run(Path base, Path input, Path output, bool mask, Id minimum) {
  Texts data(base);
  Prose plain(data);
  Lookup compare(data, mask, minimum);
  Transfer aux;
  std::ifstream in(input);
  require(bool(in), "Missing input");
  prose::Binary out(output);
  auto start = std::chrono::steady_clock::now();
  Request q;
  uint64_t sites = 0, items = 0, queries = 0, chosen = 0;
  while (read(in, q)) {
    auto p = plain.write(q.opening);
    auto a = compare.count(q);
    out.add(Observed{q.number, Id(q.opening.size()), a.eligible, a.exact,
                     a.agreement});
    sites += a.eligible;
    queries += a.eligible > 0;
    auto replies = propose(data, q, p, a);
    chosen += replies[reciprocal].placement != missing;
    for (auto &answer : replies) {
      Reply words = prose::abstention();
      if (!answer.source.absent()) {
        auto plan = answer.source.plan;
        auto text = data.apply(q, plan, aux);
        words = following(text, plan.cut);
      }
      out.add(Answer{answer, words});
    }
    if (++items % 2000 == 0) {
      auto elapsed = std::chrono::duration<double>(
          std::chrono::steady_clock::now() - start);
      std::cerr << items << " openings, " << sites << " sites, "
                << elapsed.count() << " seconds\n";
    }
  }
  out.close();
  std::cout << items << " openings, " << queries << " aligned descriptions, "
            << sites << " sites, " << chosen << " moved replies\n";
}
} // namespace
int main(int argc, char **argv) try {
  if (argc != 5 && argc != 6)
    throw std::invalid_argument(
        "Expected index, input, output, kept or masked");
  run(argv[1], argv[2], argv[3], std::string_view(argv[4]) == "masked",
      argc == 6 ? std::stoul(argv[5]) : prose::missing);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
