// Re-discover rows with one vote per aligned position, regardless of exposure.
#include "../../../discover/origins.hpp"

namespace {
using Counts = std::vector<Site>;

struct Inventory {
  std::vector<Counts> bags, posting;
  Words lengths;

  Inventory(const Rows &text, int vocabulary) : posting(vocabulary) {
    for (int i = 0; i < size_of(text); ++i) {
      auto row = text[i];
      lengths.push_back(size_of(row));
      std::ranges::sort(row);
      auto &bag = bags.emplace_back();
      for (int word : row) {
        if (bag.empty() || bag.back().first != word)
          bag.emplace_back(word, 0);
        bag.back().second++;
      }
      if (bag.size() >= 2)
        for (auto [word, count] : bag)
          posting[word].emplace_back(i, count);
    }
  }
};

bool distinct(const Words &text, const Span &path, bool left) {
  int first = 0;
  for (auto [i, j] : path) {
    int w = text[left ? i : j];
    if (first && w != first)
      return true;
    first = w;
  }
  return false;
}

struct Search {
  const Text &c;
  Inventory a, b;

  explicit Search(const Text &text)
      : c(text), a(c.a, size_of(c.word)), b(c.b, size_of(c.word)) {}

  Words winners(const Words &links, bool left) const {
    const Inventory &source = left ? a : b;
    const Inventory &target = left ? b : a;
    Words inverse(links.size());
    for (int x = 1; x < size_of(links); ++x)
      if (int y = links[x]) {
        if (inverse[y])
          throw std::runtime_error("Expected one-to-one word links");
        inverse[y] = x;
      }
    const Words &partners = left ? links : inverse;
    Words upper(target.bags.size()), chosen(source.bags.size(), -1);
    for (int i = 0; i < size_of(source.bags); ++i) {
      if (source.bags[i].size() < 2)
        continue;
      // Each x/y link can use at most the smaller count of x and y in the
      // two rows. Summing those bounds ignores order and may count the same
      // occurrence twice. It cannot underestimate an ordered alignment.
      std::ranges::fill(upper, 0);
      for (auto [x, count] : source.bags[i]) {
        auto add = [&](int y) {
          for (auto [j, occurrences] : target.posting[y])
            upper[j] += std::min(count, occurrences);
        };
        add(x);
        if (partners[x] && partners[x] != x)
          add(partners[x]);
      }
      const int n = source.lengths[i];
      int first = -1;
      for (int j = 0; j < size_of(upper); ++j) {
        if (upper[j] < 2)
          continue;
        upper[j] = std::min({upper[j], n, target.lengths[j]});
        if (first < 0 || int64_t(upper[j]) * (n + target.lengths[first]) >
                             int64_t(upper[first]) * (n + target.lengths[j]))
          first = j;
      }
      if (first < 0)
        continue;
      // Try a largest bound first. Always reconstruct the path in the same
      // orientation, including during the search on behalf of the right side.
      Best best;
      auto offer = [&](int j) {
        const auto &x = c.a[left ? i : j], &y = c.b[left ? j : i];
        auto path = align(x, y, c.weight, links);
        if (distinct(x, path, true) && distinct(y, path, false))
          best.offer(j, size_of(path), n + target.lengths[j]);
      };
      offer(first);
      for (int j = 0; j < size_of(upper); ++j)
        if (j != first && upper[j] >= 2 &&
            int64_t(upper[j]) * best.den >=
                int64_t(best.num) * (n + target.lengths[j]))
          offer(j);
      chosen[i] = best.id;
    }
    return chosen;
  }

  Pairs reciprocal(const Words &links) const {
    if (std::ranges::any_of(c.weight, [](int w) { return w != 1; }))
      throw std::runtime_error("Unit weights required");
    auto l = winners(links, true), r = winners(links, false);
    Pairs picked;
    for (int i = 0; i < size_of(l); ++i)
      if (int j = l[i]; j >= 0 && r[j] == i)
        picked.push_back({i, j, align(c.a[i], c.b[j], c.weight, links)});

    // On small inventories run the original search as an independent check.
    if (c.a.size() * c.b.size() <= 1000000) {
      const auto check = retrieve(c, links);
      if (check.size() != picked.size())
        throw std::runtime_error("Different reciprocal count");
      for (int i = 0; i < size_of(check); ++i)
        if (check[i].s != picked[i].s || check[i].t != picked[i].t ||
            check[i].anchors != picked[i].anchors)
          throw std::runtime_error("Different reciprocal result");
    }
    return picked;
  }
};

void save(const Text &c, const std::string &path, const Words &links) {
  std::ofstream out(path);
  for (int i = 1; i < size_of(links); ++i)
    if (links[i])
      out << c.word[i] << '\t' << c.word[links[i]] << '\n';
  if (!out)
    throw std::runtime_error("Cannot store links");
}
} // namespace

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected two texts and an output directory");
  Text c(argv[1], argv[2]);
  const std::string out = std::string(argv[3]) + "/";
  const Words literal(c.word.size());
  Words screened;
  {
    // A separate control reuses the ordinary frequency-screened links.
    Evidence original(c);
    original.collect(retrieve(c, literal), false);
    screened = original.strongest(edge);
  }
  std::ranges::fill(c.weight, 1);
  std::ranges::fill(c.narrow, 1);
  c.narrow[0] = 0;
  const Search search(c);
  auto issue = [&](const std::string &name, const Words &links) {
    save(c, out + name + ".words", links);
    auto rows = search.reciprocal(links);
    save_rows(out + name + ".rows", rows);
    std::cout << name << '\t' << rows.size() << std::endl;
    return rows;
  };
  auto first = issue("first", literal);
  Words normalized, partners, anywhere, crossed;
  {
    Evidence e(c);
    e.collect(first, true);
    // Compare with retaining the original link denominator alone.
    normalized = e.strongest(edge);
    // With constant denominators a link competes on support alone.
    std::ranges::fill(c.left, 1);
    std::ranges::fill(c.right, 1);
    partners = e.strongest(edge);
    anywhere = e.strongest(topic);
    crossed = e.strongest(opposite);
  }
  auto second = issue("second", partners);
  Evidence more(c);
  more.collect(second, false);
  issue("third", more.strongest(edge, partners));
  issue("topic", anywhere);
  issue("opposite", crossed);
  issue("rotate", rotate(c, partners));
  issue("normalized", normalized);
  issue("screened", screened);
}
