// Apply an observed arrangement to every training spelling. The first
// three tests exclude initial-letter matches, even across capitalization.
#include "../columns.hpp"

enum Test { Both, Opening, Reverse, Position, Literal, Tests };
struct Hit {
  Id x, y, page, flags;
  auto operator<=>(const Hit &) const = default;
};
struct Best {
  int winner = -1;
  Id score = 0, ties = 0;
  void see(Id u, Id n) {
    if (n > score) {
      winner = u;
      score = n;
      ties = 1;
    } else if (n && n == score) {
      winner = -1;
      ties++;
    }
  }
};
struct Answers {
  Best best[2][Tests][2];
  void observe(Id target, Id role, bool restricted, const Id counts[Tests]) {
    for (Id test = 0; test < Tests; test++) {
      best[0][test][role].see(target, counts[test]);
      if (restricted)
        best[1][test][role].see(target, counts[test]);
    }
  }
};

int main(int argc, char **argv) {
  if (argc != 7)
    throw std::runtime_error(
        "Expected source, training, output and three layout fields");
  fs::path root(argv[2]), folder(argv[3]);
  Id gap = std::stoul(argv[4]), before = std::stoul(argv[5]),
     after = std::stoul(argv[6]);
  auto rows = boundaries(argv[1]);
  Inventory inv(root);
  auto forms = comparison(root);
  auto initials = load<Id>(folder / "initials");
  Text exact(forms.size(), UINT32_MAX);
  std::ifstream equal(folder / "equal");
  Id a, b;
  while (equal >> a >> b)
    exact.at(a) = b;
  if (!equal.eof())
    throw std::runtime_error("Incomplete equalities");
  if (initials.size() != forms.size())
    throw std::runtime_error("Missing initial comparisons");
  std::vector<Hit> events;
  // Track the longest observed spelling on the left. On the right each
  // rule has its own end constraint, applied before choosing the longest.
  Text ends;
  std::vector<std::array<Id, 3>> starts;
  scan(root, rows, [&](Id page, Id, Id, Line words) {
    if (words.size() < gap + 3 ||
        std::none_of(words.begin(), words.end(),
                     [&](Id w) { return w == before || w == after; }))
      return;
    ends.assign(words.size() + 1, UINT32_MAX);
    starts.assign(words.size(), {UINT32_MAX, UINT32_MAX, UINT32_MAX});
    auto keep = [&](Id &k, Id u) {
      if (k == UINT32_MAX || width(inv.form[k]) < width(inv.form[u]))
        k = u;
    };
    inv.all(words, [&](Id i, Id u) {
      Id end = i + width(inv.form[u]);
      keep(ends[end], u);
      if (i <= gap || end >= words.size())
        return;
      if (words[i - 1] == before) {
        keep(starts[i][Opening], u);
        if (words[end] == after)
          keep(starts[i][Both], u);
      }
      if (words[i - 1] == after && words[end] == before)
        keep(starts[i][Reverse], u);
    });
    for (Id i = gap + 1; i + 1 < words.size(); i++) {
      Id x = ends[i - gap];
      if (x == UINT32_MAX)
        continue;
      for (Id test = 0; test < Position; test++) {
        Id y = starts[i][test];
        if (y == UINT32_MAX || overlap(forms[x].folded, forms[y].folded))
          continue;
        bool matches =
            (width(inv.form[x]) == 1 && forms[x].folded[0] == initials[y]) ||
            (width(inv.form[y]) == 1 && forms[y].folded[0] == initials[x]);
        Id flags = matches ? 0 : 1u << test;
        if (test == Both) {
          flags |= 1u << Position;
          if (exact[x] == y || exact[y] == x)
            flags |= 1u << Literal;
        }
        if (flags)
          events.push_back({x, y, page, flags});
      }
    }
  });
  std::sort(events.begin(), events.end());
  std::vector<Answers> result(forms.size());
  Id pairs = 0;
  for (size_t i = 0; i < events.size();) {
    Id x = events[i].x, y = events[i].y;
    Id counts[Tests] = {};
    while (i < events.size() && events[i].x == x && events[i].y == y) {
      Id page = events[i].page, flags = 0;
      do
        flags |= events[i++].flags;
      while (i < events.size() && events[i].x == x && events[i].y == y &&
             events[i].page == page);
      for (Id t = 0; t < Tests; t++)
        counts[t] += bool(flags & (1u << t));
    }
    bool restricted = strict(forms[x], forms[y]);
    result[x].observe(y, 0, restricted, counts);
    result[y].observe(x, 1, restricted, counts);
    pairs++;
  }
  auto out = create(folder / "predictions");
  for (Id u = 0; u < forms.size(); u++)
    for (Id level = 0; level < 2; level++)
      for (Id test = 0; test < Tests; test++)
        for (Id role = 0; role < 2; role++) {
          auto b = result[u].best[level][test][role];
          if (b.score)
            out << u << ' ' << level << ' ' << test << ' ' << role << ' '
                << b.winner << ' ' << b.score << ' ' << b.ties << '\n';
        }
  out.close();
  std::cout << events.size() << " candidate events " << pairs
            << " distinct directed spelling pairs\n";
}
