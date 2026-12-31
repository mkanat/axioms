// Follow one writer. The ballots are read before each new Mass is placed.
#include "writer.hpp"
namespace {
using namespace prose_pair;
std::string show(const Alphabet &words, Id id) {
  if (id == end)
    return "[End]";
  if (id == pass)
    return "[Pass]";
  if (id == start)
    return "[Start]";
  return words.mass.at(id);
}
std::string ballot(const Alphabet &words, const Decision &d, Row a, Origin o) {
  if (!d.columns)
    return "-";
  std::ostringstream out;
  auto b = d.marked;
  out << d.columns << " cols " << b.n << '/' << b.total << ' ';
  if (b.value >= role)
    out << '+' << (b.value - role) << " gives ";
  out << show(words, project(d, a, o));
  if (!b.majority())
    out << " (no majority)";
  return out.str();
}
void explain(Writer &writer, Alphabet &words, const std::string &line,
             Id steps) {
  auto [source, text] = pair_text(line);
  auto a = words.read(source), p = words.read(text);
  auto o = align(a, p);
  std::cout << "Source";
  for (Id i = 0; i < a.size(); ++i)
    std::cout << "  " << i << ' ' << show(words, a[i]);
  std::cout << "\nOpening  " << text << "\n";
  std::cout << "turn\torigin\twidth\tstale\tcopy\ttarget_"
               "width\ttarget\tindependent\tSimple_first\tordinary_"
               "first\tactual_plurality\tdecision\toutput\n";
  for (Id i = 1; i <= steps; ++i) {
    auto t = writer.think(a, p, o);
    auto v = writer.answer(a, p, t);
    auto x = t.bridge.three, y = t.reverse;
    bool accepted = x.marked.majority() && y.marked.majority() &&
                    project(x, a, o) != pass &&
                    project(x, a, o) == project(y, a, o);
    auto use =
        accepted ? (v[base] == v[paired] ? "agreed" : "changed") : "fallback";
    std::cout << i << '\t' << o.a << '\t' << (o.aligned(p) ? o.width : 0)
              << '\t' << p.size() - o.b << '\t' << show(words, v[copy]) << '\t'
              << t.target_vote.width << '\t' << show(words, v[target]) << '\t'
              << show(words, v[base]) << '\t' << ballot(words, x, a, o) << '\t'
              << ballot(words, y, a, o) << '\t' << show(words, x.literal.value)
              << '\t' << use << '\t' << show(words, v[paired]) << '\n';
    Id next = v[paired];
    if (next == end || next == pass)
      break;
    p.push_back(next);
    o.extend(a, p);
  }
}
} // namespace
int main(int argc, char **argv) try {
  check(argc == 5 && method(argv[3]) == concur,
        "Expected the selected writer and a number of steps");
  Alphabet words;
  auto data = train(argv[1], words);
  Writer writer(data, words, "-", {method(argv[2]), concur});
  Id n = std::stoul(argv[4]);
  check(n && n <= 36, "Expected one to 36 positions");
  for (std::string line; std::getline(std::cin, line);)
    explain(writer, words, line, n);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
