// Offline possibility checks. Inputs include the published description.
// This program emits integer diagnostic fields only. It cannot issue replies.
#include "../channel.hpp"
#include "possible.hpp"

namespace {
using namespace support;

void evaluate(const Data &data, Span prompt, Span truth,
              const Written &fallback) {
  require(!prompt.empty() && !truth.empty(),
          "Expected a complete labelled pair");
  std::vector<Proposal> candidates;
  for (auto site : align(data, prompt))
    candidates.emplace_back(data, prompt, site);
  bool space = false;
  for (auto how : {Filter::widest, Filter::all})
    for (auto kind : {raw, repeated, less}) {
      auto pool = filter(candidates, kind, {}, how);
      for (Id x : Summary(truth, pool, fallback).report()) {
        if (space)
          std::cout << ' ';
        std::cout << x;
        space = true;
      }
    }
  std::cout << std::endl;
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 2, "Expected training index");
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  Data data(argv[1]);
  auto fallback = Literal(data).ask({}).largest;
  Request q;
  while (q.read())
    evaluate(data, q.prompt, q.known, fallback);
  require(std::cin.eof(), "Input error");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
