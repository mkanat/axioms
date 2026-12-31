// Measure live calls and check each measured result against the batch ledgers.
#include "live.hpp"
#include <chrono>
#include <iostream>
#include <type_traits>

namespace literal {
using Clock = std::chrono::steady_clock;

Wide nanos(Clock::time_point since) {
  return std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() -
                                                              since)
      .count();
}
struct Records {
  Map<Reply> basic;
  Map<Id> witnesses;
  size_t next = 0;
  Records(const Path &dir, const std::string &key)
      : basic(dir / key), witnesses(dir / (key + ".witnesses")) {}
  void skip(Id i) {
    auto &c = basic.base[i];
    if (c.compact())
      next += c.sites;
  }
  void compare(Id i, const Evidence &e) {
    auto &c = basic.base[i];
    if (std::memcmp(&c, &e.record, sizeof(c)) ||
        !std::ranges::equal(e.witnesses, witnesses.data().subspan(
                                             next, c.compact() ? c.sites : 0)))
      throw std::runtime_error("Wrong vote or witnesses at " +
                               std::to_string(i));
  }
  void reset() {
    if (next != witnesses.n)
      throw std::runtime_error("Unexpected witness total");
    next = 0;
  }
};

template <class Engine>
void run(const Path &base, const std::string &split, Id step, Id repeats) {
  Path dir = base / "prose" / "literal", target = base / "prose" / split;
  Records a(dir, split + ".one"), b(dir, split + ".three");
  Map<check::Extra> extra(dir / (split + ".extra"));
  Map<ties::Both> ties(dir / (split + ".ties"));
  Map<Id> text(target / "text"), starts(target / "starts");
  if (a.basic.n != b.basic.n || a.basic.n != extra.n || a.basic.n != ties.n ||
      a.basic.n != text.n - starts.n - 1)
    throw std::runtime_error("Unequal request sets");
  auto start = Clock::now();
  Engine engine(base);
  Wide startup = nanos(start);
  bool live = std::is_same_v<Engine, ::literal::live::Continuations>;
  if constexpr (std::is_same_v<Engine, ::literal::live::Continuations>)
    if (!engine.accelerated())
      throw std::runtime_error("Build the catalog first or request --plain");
  std::cout << "reader\tpass\tstep\trequests\tstartup_ns\tqueries_ns\tmedian_"
               "ns\tp95_ns\tp99_ns\tmax_ns\n";
  for (Id trial = 1; trial <= repeats; ++trial) {
    std::vector<Wide> times;
    times.reserve((a.basic.n + step - 1) / step);
    Wide total = 0;
    Id i = 0;
    for (Id r = 0; r + 1 < starts.n; ++r) {
      Id first = starts.base[r];
      for (Id p = first + 1; p < starts.base[r + 1]; ++p, ++i) {
        if (i % step == 0) {
          auto visible = text.data().subspan(first, p - first);
          auto before = Clock::now();
          auto reply = engine.ask(visible);
          auto elapsed = nanos(before);
          times.push_back(elapsed);
          total += elapsed;
          a.compare(i, reply.one);
          b.compare(i, reply.three);
          auto expected = study::select(a.basic.base[i], b.basic.base[i],
                                        extra.base[i], ties.base[i]);
          if (expected != reply.origins)
            throw std::runtime_error("Choice mismatch at " + std::to_string(i));
          for (Id origin : reply.origins) {
            auto words = engine.words(origin);
            if ((!origin) != words.empty() || words.size() > horizon ||
                (origin && words.size() < horizon && words.back() != 0))
              throw std::runtime_error("Invalid reply length");
          }
        }
        a.skip(i);
        b.skip(i);
      }
    }
    if (i != a.basic.n || times.empty())
      throw std::runtime_error("Bad run length");
    a.reset();
    b.reset();
    std::sort(times.begin(), times.end());
    auto percentile = [&](Id x) { return times[(x * times.size() - 1) / 100]; };
    std::cout << (live ? "live" : "plain") << '\t' << trial << '\t' << step
              << '\t' << times.size() << '\t' << startup << '\t' << total
              << '\t' << percentile(50) << '\t' << percentile(95) << '\t'
              << percentile(99) << '\t' << times.back() << '\n'
              << std::flush;
  }
}
} // namespace literal

int main(int argc, char **argv) try {
  if (argc != 6)
    throw std::runtime_error("Expected base, split, step, repeats and reader");
  unsigned step = std::stoul(argv[3]), times = std::stoul(argv[4]);
  if (!step || !times)
    throw std::runtime_error("Choose a positive step and number of passes");
  if (std::string(argv[5]) == "plain")
    literal::run<literal::Continuations>(argv[1], argv[2], step, times);
  else
    literal::run<literal::live::Continuations>(argv[1], argv[2], step, times);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
