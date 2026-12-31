// Show the rightmost alignment at a request and after the writer adds one
// token. Remove only that inferred link from query placement as a further
// check. Keep all training decisions and votes fixed in this intervention.
#include "replay.hpp"

int main(int argc, char **argv) try {
  if (argc != 2)
    throw std::runtime_error("Supply the paired training file");
  Lexicon lex;
  std::vector<Pair> rows;
  std::string line;
  std::ifstream file(argv[1]);
  while (std::getline(file, line))
    rows.push_back(lex.pair(line, true));
  if (!file.eof() || rows.empty())
    throw std::runtime_error("Missing training material");
  std::array<Evidence, 3> train;
  for (int i = 0; i <= 2; ++i) {
    auto p = train[i].gather(rows, train[std::max(0, i - 1)].known);
    if (i < 2)
      train[i + 1].known = std::move(p);
  }
  const auto &known = train[2].known;
  std::cout
      << "cut\torigin\tanchorA\tanchorB\tevidence\tforecast\tquery_omission\n";
  while (std::getline(std::cin, line)) {
    auto [a, b] = lex.pair(line, false);
    for (int i = 0; i < 2; ++i) {
      Prompt p{train, a, b};
      p.cap = span;
      auto selected = match(View(a).substr(0, a.size() - 1), b, known);
      auto origin = last_origin(a, b, known);
      auto reply = p.trace(origin, 2, strong);
      std::cout << b.size() << '\t' << origin.first << ',' << origin.second
                << '\t';
      std::string removed = "-";
      if (selected.empty()) {
        std::cout << "-\t-\t-";
      } else {
        auto [x, y, w, h] = selected.back();
        auto u = a.substr(x, w), v = b.substr(y, h);
        std::cout << x << ' ' << lex.show(u) << '\t' << y << ' ' << lex.show(v)
                  << '\t';
        if (u == v)
          std::cout << "Mass";
        else {
          auto subset = known;
          if (subset.at(u).first != v)
            throw std::logic_error("Unexpected anchor");
          std::cout << subset.at(u).second;
          subset.erase(u);
          removed =
              lex.show(p.trace(last_origin(a, b, subset), 2, strong).output);
        }
      }
      std::cout << '\t' << lex.show(reply.output) << '\t' << removed << '\n';
      if (reply.output.front() == finish)
        break;
      b += reply.output.front();
    }
  }
  if (!std::cin.eof() || !std::cout)
    throw std::runtime_error("Interrupted replay");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
