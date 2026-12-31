// Publish answers without reading the corresponding other account.
#include "evidence.hpp"
#include <sstream>
namespace {
using namespace shapes;
struct Reader {
  Source source;
  bool split;
  Bank direct, reverse, extra, all;
  Words mark, empty;
  Reader(std::istream &input, bool splitting)
      : source(input), split(splitting), mark{source.mark} {
    Id tag, a, b;
    while (input >> tag >> a >> b) {
      auto l = read(input), r = read(input), x = read(input), y = read(input),
           u = read(input), v = read(input);
      if (tag > 1 || std::ranges::count(u, source.mark) ||
          std::ranges::count(v, source.mark) != 1)
        throw std::runtime_error("Invalid boundary observation");
      if (!split) {
        std::swap(l, x);
        std::swap(r, y);
        std::swap(a, b);
        std::swap(u, v);
      }
      Bank &current = tag ? extra : direct;
      current.add(a, u, v, l, r);
      if (!tag)
        reverse.add(b, v, u, x, y);
      all.add(a, u, v, l, r);
    }
    if (!input.eof())
      throw std::runtime_error("Truncated catalog");
    for (auto *bank : {&direct, &reverse, &extra, &all})
      bank->ready();
  }

  Ballot choose(Bank &database, View t, bool single,
                bool mirror = false) const {
    int n = t.size();
    int middle = std::ranges::find(t, source.mark) - t.begin();
    if ((middle == n) != single)
      throw std::runtime_error("Unexpected number of units");
    Ballot answer{};
    int a = single ? 2 : std::max(2, middle - 3);
    int b = single ? n - 2 : middle;
    for (int i = a; i <= b; ++i) {
      int stop = std::min(single ? i + 5 : middle + 6, n - 2);
      for (int j = single ? i : middle + 1; j <= stop; ++j) {
        if (!source.possible(t, i, j))
          continue;
        Words original(t.begin() + i, t.begin() + j);
        auto found = database.inputs.find(original);
        if (found == database.inputs.end())
          continue;
        auto &bucket = found->second;
        bucket.compare(t, i, j, mirror);
        answer.add(t, i, j, bucket, source);
      }
    }
    return answer;
  }

  Step cycle(const Ballot &votes, const Words &text) {
    for (auto &decision : votes.joint) {
      if (!decision.step)
        break;
      auto words = decision.step.apply(text);
      auto next = choose(reverse, words, !split);
      if (next.first().apply(words) == text)
        return decision.step;
    }
    return {};
  }

  void issue(std::ostream &out, const Words &text) {
    View t(text);
    int center =
        split ? t.size() / 2 : std::ranges::find(t, source.mark) - t.begin();
    auto previous = choose(direct, t, split);
    auto base = previous.first();
    auto midpoint =
        split ? Step{center, center, &mark} : Step{center, center + 1, &empty};
    Step own, only;
    if (base) {
      auto &b = direct.inputs.at(Words(t.begin() + base.i, t.begin() + base.j));
      own = {base.i, base.j, &b.alternatives[b.common].inserted};
      only = {base.i, base.j, split ? &mark : &empty};
    }
    auto inverse = cycle(previous, text);
    auto changed = choose(all, t, split);
    auto fallback = previous.longest.step;
    auto mirrored = choose(direct, t, split, true);
    auto only_extra = choose(extra, t, split);
    for (auto choice : {Step{},
                        midpoint,
                        previous.frequent.step,
                        fallback,
                        previous.prior.or_else(fallback),
                        previous.later.or_else(fallback),
                        previous.adjacent.or_else(fallback),
                        mirrored.first(),
                        own,
                        only,
                        previous.across.or_else(fallback),
                        base,
                        previous.both.step,
                        previous.group.step,
                        inverse ? inverse : base,
                        inverse,
                        changed.first(),
                        only_extra.first(),
                        changed.both.step,
                        previous.repeated.step,
                        previous.substantial.step,
                        previous.independent.step,
                        previous.safe.step,
                        previous.guarded.step,
                        changed.repeated.step,
                        changed.substantial.step,
                        changed.independent.step,
                        changed.safe.step,
                        changed.guarded.step})
      choice.print(out);
    out << '\n';
  }
};
} // namespace

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error("Expected catalog, direction, input, output");
  std::ifstream training(argv[1]), queries(argv[3]);
  std::ofstream out(argv[4]);
  out.exceptions(std::ios::badbit | std::ios::failbit);
  if (!training || !queries)
    throw std::runtime_error("Missing file");
  Reader writer(training, std::string_view(argv[2]) == "split");
  unsigned n = 0;
  std::string identity;
  while (queries >> identity) {
    out << identity;
    writer.issue(out, read(queries));
    if (++n % 1000 == 0)
      std::cerr << n << " queries\n";
  }
  if (!queries.eof())
    throw std::runtime_error("Incomplete requests");
  out.close();
  std::cerr << n << " total\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
