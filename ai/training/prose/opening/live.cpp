// One visible opening per input line, independent of all scoring files.
// Input: literal width, token count, alphabetic flags for the first five,
// then that many IDs. Missing frames produce a single zero. Otherwise we
// emit both the whole and column decisions, even if One is preferred.
#include "ballots.hpp"
#include <sstream>

using namespace opening;

struct Live {
  Evidence s;
  Directory table;

  Live(const Path &root, const Path &out)
      : s({root, "train"}, out, strict), table(s.frames.view()) {}

  Query align(Span prefix, const std::string &letters) const {
    Query best{};
    if (prefix.size() < 6 || letters.front() == '0')
      return best;
    bool distinctive = false;
    std::vector<Site> positives;
    for (Byte w = 1; w <= width_limit && w + 5u <= prefix.size(); ++w) {
      if (letters[w - 1] == '0')
        continue;
      distinctive |= s.train.frequency(prefix[w - 1]) < limit[strict];
      if (!distinctive)
        continue;
      auto i = table.index.find(key(prefix, prefix.size(), w));
      if (i == table.index.end() || s.frames[i->second].tier != strict)
        continue;
      Query x{0, 0, Id(prefix.size()), i->second, 0, w};
      positives.clear();
      for (auto y : s.pool(x.frame))
        if (y.tier == strict && y.step < horizon)
          positives.push_back(y);
      anchors(s.train, prefix.subspan(w), x, positives);
      if (x.strength() > best.strength())
        best = x;
    }
    return best;
  }
  std::pair<Id, Pair> evaluate(Query x, Span prefix) const {
    auto p = prefix.subspan(x.w);
    std::pair<bool, Id> best{};
    std::vector<Id> choices;
    Id first = s.frames[x.frame].first;
    auto group = s.pool(x.frame);
    for (Id i = 0; i < group.size(); ++i) {
      auto y = group[i];
      if (y.tier != strict || y.cut - y.w < x.b + x.c)
        continue;
      auto d = y.middle(s.train);
      if (!std::ranges::equal(p.first(x.b), d.first(x.b)) ||
          !std::ranges::equal(p.last(x.c), d.last(x.c)))
        continue;
      auto f = fit(p, d, x.b, x.c);
      if (f > best) {
        choices.clear();
        best = f;
      }
      if (f == best)
        choices.push_back(first + i);
    }
    if (choices.empty())
      throw std::runtime_error("Missing witnesses");
    return {best.second, count(s, choices, x.w, true)};
  }

  void run(std::string line) const {
    std::istringstream in(line);
    Id w, n;
    std::string letters;
    if (!(in >> w >> n >> letters) || !n || n >= mark || w > n ||
        letters.size() != std::min(n, width_limit) ||
        letters.find_first_not_of("01") != std::string::npos)
      throw std::runtime_error(
          "Expected literal width, prompt length, alphabetic flags and IDs");
    std::vector<Id> prompt;
    for (Id i = 0; i < n; ++i) {
      Id z;
      if (!(in >> z) || !z || z >= mark)
        throw std::runtime_error("Invalid prompt ID");
      if (i < width_limit && z < s.train.letters.size() &&
          letters[i] - '0' != s.train.letters[z])
        throw std::runtime_error("Alphabetic flags changed");
      prompt.push_back(z);
    }
    in >> std::ws;
    if (!in.eof())
      throw std::runtime_error("Unexpected extra fields");
    auto x = align(prompt, letters);
    if (!x.w) {
      std::cout << "0\n";
      return;
    }
    auto [L, ballot] = evaluate(x, prompt);
    auto emit = [&](Choice choice, bool first) {
      auto y = s.records[choice.first];
      std::cout << int(L > w || y.step < horizon);
      if (first)
        std::cout << ' ' << L << ' ' << Id(x.w) << ' ' << Id(x.b) << ' '
                  << Id(x.c);
      Id origin = s.train.rows.starts[y.row] + y.cut - 1;
      std::cout << ' ' << Id(y.step) << ' ' << choice.count << ' ' << choice.tie
                << ' ' << origin << ' ' << Id(y.w);
      for (Id token : surface(proposal(s.train, y, x.w), prompt))
        std::cout << ' ' << token;
    };
    emit(ballot.whole, true);
    std::cout << ' ';
    emit(ballot.column, false);
    std::cout << '\n';
  }
};

int main(int argc, char **argv) try {
  require(argc <= 3, "Expected [root [training_directory]]");
  Path root = argc > 1 ? argv[1] : "tmp/symbols";
  Live writer(root, argc > 2 ? Path(argv[2]) : root / "prose" / "opening");
  std::string line;
  while (std::getline(std::cin, line)) {
    writer.run(line);
    std::cout.flush();
  }
  if (!std::cin.eof())
    throw std::runtime_error("Input failure");
} catch (const std::exception &e) {
  std::cerr << e.what() << "\n";
  return 1;
}
