// Recount short lists of winning witnesses for selected, already issued
// replies. The independent reader sees only training texts and the visible
// requests.
#include "../write/checks/replay.hpp"

namespace {
struct Witnesses {
  std::array<Evidence, 3> evidence;
  std::map<const Symbol *, int> ids;

  explicit Witnesses(const std::vector<Pair> &corpus) {
    for (int i = 0; i < int(corpus.size()); ++i)
      ids[corpus[i].first.data()] = i;
    Partners prior;
    for (int i = 0; i <= 2; ++i) {
      auto next = evidence[i].gather(corpus, prior);
      prior = evidence[i].known;
      if (i < 2)
        evidence[i + 1].known = std::move(next);
    }
  }

  void inspect(int number, const Lexicon &v, const Pair &p) const {
    auto &[a, b] = p;
    const auto &e = evidence[2];
    auto origin = last_origin(a, b, e.known);
    auto result = Prompt{evidence, a, b}.trace(origin, 2, strong);
    std::cout << "reply\t" << number << '\t' << v.show(result.output) << '\n';
    std::ranges::replace(result.ledger, ',', ' ');
    std::istringstream steps(result.ledger);
    int x, y, seen, w, h, id, n, total, d;
    while (steps >> x >> y >> seen >> w >> h >> id >> n >> total >> d) {
      if (!n || n > 6)
        continue;
      auto &sites = e.by_first.at(a[x]);
      auto match = std::ranges::find(sites, id, &Site::id);
      if (match == sites.end())
        throw std::logic_error("Missing witness");
      const auto &win = *match;
      auto from = win.a.substr(win.z.a, w);
      auto to = win.b.substr(win.z.b, h);
      if (from == to)
        continue;
      Text visible =
          b + result.output.substr(0, std::max(0, y - int(b.size())));
      if (int(visible.size()) != y + seen)
        throw std::logic_error("Incorrect visible length");
      std::ostringstream rows;
      int all = 0, supporters = 0;
      for (const auto &s : sites) {
        auto [i, j, u, l] = s.z;
        if (View(a).substr(x, u) != s.a.substr(i, u) ||
            View(visible).substr(y, std::min(seen, l)) !=
                s.b.substr(j, std::min(seen, l)) ||
            depth(s, a, visible, x, y, target) < d)
          continue;
        ++all;
        if (u == w && s.b.substr(j, l) == to) {
          if (supporters++)
            rows << ' ';
          rows << ids.at(s.a.data()) << ',' << i << ',' << j;
        }
      }
      if (all != total || supporters != n)
        throw std::logic_error("Witness tally does not reproduce the vote");
      std::cout << "vote\t" << number << '\t' << x << '\t' << y << '\t' << seen
                << '\t' << v.show(from) << '\t' << v.show(to) << '\t' << n
                << '\t' << total << '\t' << d << '\t' << rows.str() << '\n';
    }
    if (!steps.eof())
      throw std::logic_error("Bad steps");
  }
};
} // namespace

int main(int argc, char **argv) {
  if (argc != 2)
    throw std::runtime_error("Expected a file of training pairs");
  Lexicon lex;
  std::vector<Pair> corpus;
  std::string line;
  std::ifstream file(argv[1]);
  while (std::getline(file, line))
    corpus.push_back(lex.pair(line, true));
  if (!file.eof() || corpus.empty())
    throw std::runtime_error("Missing training material");
  Witnesses w(corpus);
  int index = 0;
  while (std::getline(std::cin, line)) {
    auto prompt = lex.pair(line, false);
    w.inspect(index++, lex, prompt);
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Interrupted replay");
}
