// Find where exact first-letter Collections and equal single Masses
// occur together. Align the second expression on its two outer neighbours.
#include "../units.hpp"

struct Layout {
  Id first, gap, before, after;
  auto operator<=>(const Layout &) const = default;
};
struct Event {
  Layout pattern;
  Id whole, page;
  auto operator<=>(const Event &) const = default;
};

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected source, training tables and output");
  fs::path root(argv[2]), folder(argv[3]);
  auto rows = boundaries(argv[1]);
  Inventory inv(root);
  std::ifstream in(folder / "equal");
  Text initial(inv.form.size(), 0);
  Id x, y;
  while (in >> x >> y) {
    if (width(inv.form.at(x)) < 2 || width(inv.form.at(y)) != 1)
      throw std::runtime_error("Invalid initial-letter Collection");
    initial[x] = inv.form[y][0];
  }
  if (!in.eof())
    throw std::runtime_error("Incomplete equalities");
  std::vector<Event> events;
  scan(root, rows, [&](Id page, Id, Id, Line words) {
    inv.all(words, [&](Id at, Id u) {
      Id word = initial[u];
      if (!word)
        return;
      Id end = at + width(inv.form[u]);
      for (Id d = 1; d <= 8; d++) {
        if (end + d + 1 < words.size() && words[end + d] == word)
          events.push_back(
              {{0, d, words[end + d - 1], words[end + d + 1]}, u, page});
        if (at > d && end < words.size() && words[at - d - 1] == word)
          events.push_back({{1, d, words[at - 1], words[end]}, u, page});
      }
    });
  });
  std::sort(events.begin(), events.end());
  auto out = create(folder / "layouts");
  auto used = create(folder / "used");
  std::vector<bool> seen(initial.size(), false);
  for (size_t i = 0; i < events.size();) {
    auto pattern = events[i].pattern;
    Id n = 0, varied = 0;
    while (i < events.size() && events[i].pattern == pattern) {
      Id u = events[i].whole;
      seen[u] = true;
      n++;
      while (i < events.size() && events[i].pattern == pattern &&
             events[i].whole == u) {
        Id page = events[i].page;
        do
          i++;
        while (i < events.size() && events[i].pattern == pattern &&
               events[i].whole == u && events[i].page == page);
        varied++;
      }
    }
    out << pattern.first << ' ' << pattern.gap << ' ' << pattern.before << ' '
        << pattern.after << ' ' << n << ' ' << varied << '\n';
  }
  for (Id u = 0; u < seen.size(); u++)
    if (seen[u])
      used << u << ' ' << inv.single[initial[u]] << '\n';
  out.close();
  used.close();
  std::cout << events.size() << " observations "
            << std::count(seen.begin(), seen.end(), true)
            << " different equalities\n";
}
