// Search across all eligible training spellings without any reference labels.
#include "columns.hpp"

struct Best {
  Id score = 0, ties = 0;
  int winner = -1;
  void see(Id u, Id n) {
    if (n > score) {
      score = n;
      ties = 1;
      winner = u;
    } else if (n && score == n) {
      ties++;
      winner = -1;
    }
  }
};

struct Answers {
  Id available = 0;
  Best best[Count];
  void add(Id v, Scores s) {
    available += s.value[Loose] != 0;
    for (Id i = 0; i < Count; i++)
      best[i].see(v, s.value[i]);
  }
  void write(std::ostream &out, Id u, Id level) const {
    out << u << ' ' << level << ' ' << available;
    for (auto &b : best)
      out << ' ' << b.winner << ' ' << b.score << ' ' << b.ties;
    out << '\n';
  }
};

void nominate(const fs::path &path, const std::string &mode) {
  auto forms = comparison(path);
  Samples views(path, forms.size());
  Matrix matrix(path / (mode + ".groups"), forms.size());
  auto out = create(path / (mode + ".proposals"));
  std::vector<Scores> scores(forms.size());
  Text candidates;
  std::vector<Id> seen(forms.size(), UINT32_MAX);
  for (Id u = 0; u < forms.size(); u++) {
    candidates.clear();
    for (auto [g, m] : matrix.profile[u]) {
      auto column = matrix.members(g);
      for (auto [v, n] : column) {
        if (u == v)
          continue;
        if (seen[v] != u) {
          seen[v] = u;
          candidates.push_back(v);
          scores[v] = {};
        }
        scores[v].add(column.size(), m, n);
      }
    }
    Answers broad, restricted;
    for (Id v : candidates) {
      if (overlap(forms[u].folded, forms[v].folded) ||
          !disjoint(views[u], views[v]))
        continue;
      broad.add(v, scores[v]);
      if (strict(forms[u], forms[v]))
        restricted.add(v, scores[v]);
    }
    broad.write(out, u, 0);
    restricted.write(out, u, 1);
  }
  out.close();
  std::cout << mode << " " << forms.size() << " queries, "
            << matrix.columns.size() << " observed groups\n";
}

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected training tables and window");
  nominate(argv[1], argv[2]);
}
