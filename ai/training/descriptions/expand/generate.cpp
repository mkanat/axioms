// Follow exactly one donor, or reconsider the question after each six
// written positions. In the second case all later positions of that
// donor remain ordinary candidates, never visible words.
#include "rules.hpp"
#include <iostream>

namespace {
using namespace expand;
constexpr Id steps = 6;
constexpr std::array choices{plain,      column, aligned,  forward,
                             reciprocal, near,   together, backed};
struct Draft {
  Id number, method, reopen, count = 0, size = 0, halt = 0;
  std::array<Id, steps * horizon> written{};
  std::array<Result, steps> decisions{};
};
static_assert(sizeof(Draft) == (6 + steps * (horizon + 13)) * sizeof(Id));

class Compose {
  Texts train;
  Prose positions;
  Descriptions descriptions;
  Paired paired;
  Transfer change;
  std::map<Seq, Slate> previous;
  std::span<const Change> sites;
  Tallies ballots(const Request &q) {
    // All eight drafting rules skip the fixed-position short-only ballot.
    // With an exact D, the three remaining paired ballots coincide.
    if (sites.empty() || !sites.front().exact())
      return paired.tally(q, sites);
    paired.full.clear();
    for (auto d : sites)
      paired.full.add(align(q.opening, train.row(d.page), d, literal));
    Tallies tally{};
    tally.eligible = sites.size();
    tally.exact = 1;
    tally.agreement = q.description.size();
    tally.aligned = tally.forward = tally.reciprocal =
        paired.full.choose(train);
    return tally;
  }
  const Slate &evidence(const Request &q) {
    auto [p, fresh] = previous.try_emplace(q.opening);
    if (fresh)
      p->second = propose(train, q, positions.write(q.opening), ballots(q));
    return p->second;
  }
  Draft next(Request q, Method method, bool feedback) {
    Draft draft{q.number, method, feedback};
    while (draft.size < draft.written.size()) {
      auto result = evidence(q)[method];
      draft.decisions.at(draft.count++) = result;
      if (result.source.absent()) {
        draft.halt = 2;
        break;
      }
      auto p = result.source.plan;
      auto text = train.apply(q, p, change).subspan(p.cut);
      size_t width = feedback ? horizon : draft.written.size();
      size_t take = std::min(text.size(), width);
      std::ranges::copy(text.first(take), draft.written.begin() + draft.size);
      draft.size += take;
      if (take < width) {
        draft.halt = 1;
        break;
      }
      q.opening.insert(q.opening.end(), text.begin(), text.begin() + take);
    }
    return draft;
  }

public:
  explicit Compose(Path base)
      : train(base), positions(train), descriptions(train), paired(train) {}
  void run(Path source, Path destination) {
    std::ifstream inputs(source);
    require(bool(inputs), "Missing prompts");
    prose::Binary output(destination);
    Request q;
    Id n = 0, calls = 0;
    while (read(inputs, q)) {
      previous.clear();
      sites = descriptions.find(q.description);
      for (auto method : choices)
        for (bool reopen : {false, true}) {
          auto d = next(q, method, reopen);
          output.add(d);
        }
      calls += previous.size();
      if (++n % 200 == 0)
        std::cerr << n << " starts, " << calls << " distinct openings\n";
    }
    output.close();
    std::cout << n << " starts, " << calls << " distinct openings\n";
  }
};
} // namespace
int main(int argc, char **argv) try {
  if (argc != 4)
    throw std::invalid_argument("Expected index, input, output");
  Compose program(argv[1]);
  program.run(argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
