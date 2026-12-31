// A direct exposure control over all training articles, including occurrences
// outside the equal-size page samples. The request file gives unordered
// inventory IDs only.
#include "views.hpp"

struct Edge {
  Id other, index;
};
struct PairCount {
  Id pages = 0, together = 0;
  Id first = UINT32_MAX, row = UINT32_MAX, previous = UINT32_MAX;
  Total lower = 0, higher = 0;
};
int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error(
        "Expected articles, inventory, requests and output");
  fs::path root(argv[2]);
  Inventory inv(root);
  Samples sample(root, inv.form.size());
  if (sample.size > 64)
    throw std::runtime_error("Too many sampled pages for the mask");
  auto rows = boundaries(argv[1]);
  std::ifstream in(argv[3]);
  std::vector<std::vector<Edge>> links(inv.form.size());
  std::vector<PairCount> hits;
  std::vector<bool> active(inv.form.size());
  Id x, y;
  while (in >> x >> y) {
    if (x >= y || y >= links.size())
      throw std::runtime_error("Invalid request");
    if (inv.freq[x].tokens > inv.freq[y].tokens)
      std::swap(x, y);
    links[x].push_back({y, Id(hits.size())});
    active[x] = active[y] = true;
    hits.emplace_back();
  }
  if (!in.eof())
    throw std::runtime_error("Truncated requests");
  Text pages(links.size(), UINT32_MAX), lines(pages), page_units, line_units;
  Text visit(links.size());
  std::vector<Total> local(links.size());
  scan(root, rows, [&](Id page, Id row, Id, Line words) {
    inv.all(words, [&](Id at, Id u) {
      if (!active[u])
        return;
      if (pages[u] != page) {
        pages[u] = page;
        local[u] = 0;
        Id k = visit[u];
        if (k < sample.size && sample[u][k].page == page) {
          if (sample[u][k].row != row || sample[u][k].offset != at)
            throw std::runtime_error("Inconsistent first use");
          local[u] = Total(1) << k;
          visit[u]++;
        }
        if (!links[u].empty())
          page_units.push_back(u);
      }
      if (lines[u] != row) {
        lines[u] = row;
        if (!links[u].empty())
          line_units.push_back(u);
      }
    });
    for (Id u : line_units)
      for (auto [v, j] : links[u])
        if (lines[v] == row) {
          auto &h = hits[j];
          if (h.previous != page) {
            if (!h.together)
              h.row = row;
            h.together++;
            h.previous = page;
          }
        }
    line_units.clear();
    if (row + 1 == rows[page + 1]) {
      for (Id u : page_units)
        for (auto [v, j] : links[u])
          if (pages[v] == page) {
            auto &h = hits[j];
            if (!h.pages)
              h.first = page;
            h.pages++;
            // Restore the identity of each spelling after the speed-only
            // reordering by exposure. The request file always has x < y.
            h.lower |= local[std::min(u, v)];
            h.higher |= local[std::max(u, v)];
          }
      page_units.clear();
    }
  });
  for (Id u = 0; u < active.size(); u++)
    if (active[u] && visit[u] != sample.size)
      throw std::runtime_error("Lost a sampled page");
  auto out = create(argv[4]);
  for (auto h : hits) {
    if (h.together > h.pages)
      throw std::runtime_error("Article incidence too low");
    out << h.pages << ' ' << h.together << ' ' << h.first << ' ' << h.row << ' '
        << h.lower << ' ' << h.higher << '\n';
  }
  out.close();
}
