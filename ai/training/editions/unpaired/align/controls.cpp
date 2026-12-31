// Alternative origins and one-sided choices on the same unlabelled rows.
#include "../../discover/origins.hpp"

namespace {
Words load(const Text &c, const std::string &path) {
  std::ifstream src(path);
  Words links(c.word.size());
  std::string x, y;
  if (!src)
    throw std::runtime_error("Missing " + path);
  while (src >> x) {
    auto &w = links.at(c.lookup.at(x));
    if (!(src >> y) || w)
      throw std::runtime_error("Incomplete or repeated source in " + path);
    w = c.lookup.at(y);
  }
  if (!src.eof())
    throw std::runtime_error("Invalid " + path);
  return links;
}

// Retrieve() drops both one-sided inventories after taking their intersection.
// Repeat the second round, retaining those separate inventories. The wrapper
// verifies equality of their intersection to the original reciprocal set.
void directed(const Text &c, const Words &links, const std::string &out) {
  Rows posting(c.word.size());
  Words lengths;
  for (int j = 0; j < size_of(c.b); ++j) {
    for (int w : separate(c.b[j]))
      if (c.narrow[w])
        posting[w].push_back(j);
    lengths.push_back(total(c.b[j], c.weight));
  }
  std::vector<Best> left(c.a.size()), right(c.b.size());
  Words hits(c.b.size());
  for (int i = 0; i < size_of(c.a); ++i) {
    const auto &a = c.a[i];
    const int length = total(a, c.weight);
    Words candidates;
    for (int w : separate(a))
      if (c.narrow[w])
        for (int v : {w, links[w]})
          for (int j : posting[v])
            if (!hits[j]++)
              candidates.push_back(j);
    for (int j : candidates) {
      if (std::exchange(hits[j], 0) < 2)
        continue;
      const auto &b = c.b[j];
      int score = 0;
      std::set<int> u, v;
      for (auto [p, q] : align(a, b, c.weight, links)) {
        int x = a[p], y = b[q];
        if (c.narrow[x] && c.narrow[y]) {
          u.insert(x);
          v.insert(y);
        }
        score += std::min(c.weight[x], c.weight[y]);
      }
      if (u.size() >= 2 && v.size() >= 2) {
        left[i].offer(j, score, length + lengths[j]);
        right[j].offer(i, score, length + lengths[j]);
      }
    }
  }
  auto record = [&](int i, int j) {
    return Match{i, j, align(c.a[i], c.b[j], c.weight, links)};
  };
  Pairs forward, backward;
  for (int i = 0; i < size_of(left); ++i)
    if (left[i].id >= 0)
      forward.push_back(record(i, left[i].id));
  for (int j = 0; j < size_of(right); ++j)
    if (right[j].id >= 0)
      backward.push_back(record(right[j].id, j));
  std::ranges::sort(backward, {},
                    [](const Match &m) { return Site{m.s, m.t}; });
  save_rows(out + "forward.rows", forward);
  save_rows(out + "backward.rows", backward);
}
} // namespace

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error(
        "Expected two projected texts and output directory");
  Text c(argv[1], argv[2]);
  const std::string out = std::string(argv[3]) + "/";
  const Words literal(c.word.size());
  const auto edge_links = load(c, out + "edge.words");
  directed(c, edge_links, out);
  auto issue = [&](const std::string &name, const Words &links) {
    save_rows(out + name + ".rows", retrieve(c, links));
  };
  for (const std::string name : {"topic", "opposite", "rotate", "divide",
                                 "unused", "different", "letters"})
    issue(name, load(c, out + name + ".words"));
  // Keep the original exposure test for eligibility. Change just the votes.
  std::ranges::fill(c.weight, 1);
  issue("order", literal);
  issue("flat", edge_links);
  c.finish();
  for (auto &r : c.b)
    std::ranges::reverse(r);
  issue("mirror", literal);
  // Sorting both sides by common symbol IDs retains the multiplicities.
  for (auto *side : {&c.a, &c.b})
    for (auto &r : *side)
      std::ranges::sort(r);
  issue("words", literal);
}
