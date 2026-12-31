// Produce the same integer positions as completion/index.py. Each temporary
// record keeps the observed Mass at zero and the two immediately before it.
#include "binary.hpp"
#include <array>
#include <compare>
#include <iostream>
#include <queue>

struct Site {
  Id word, left, earlier, pos;
  auto operator<=>(const Site &) const = default;
};

static_assert(sizeof(Site) == 4 * sizeof(Id));

Path bucket(const Path &scratch, size_t id) {
  return scratch / ("bucket-" + std::to_string(id));
}

// Split only between complete spelling lists. A spelling larger than the
// memory limit goes into a dedicated bucket and is merged in pieces below.
std::vector<size_t> partition(const Path &root, const Path &scratch,
                              size_t limit) {
  auto counts = read(root / "counts");
  if (counts.size() < 2 || counts[1] ||
      !std::is_sorted(counts.begin(), counts.end()))
    throw std::runtime_error("Invalid cumulative counts");
  Table assign(counts.size() - 1);
  std::vector<size_t> sizes;
  for (size_t w = 1; w < assign.size(); ++w) {
    size_t n = counts[w + 1] - counts[w];
    if (sizes.empty() || sizes.back() + n > limit)
      sizes.push_back(0);
    assign[w] = sizes.size() - 1;
    sizes.back() += n;
  }
  std::vector<Output<Site>> files;
  files.reserve(sizes.size());
  for (size_t i = 0; i < sizes.size(); ++i)
    files.emplace_back(bucket(scratch, i));
  Input<Id> source(root / "text");
  Id x, p = 0, left = 0, earlier = 0;
  while (source.next(x)) {
    if (x)
      files[assign.at(x)].put({x, left, earlier, p});
    earlier = x ? left : 0;
    left = x;
    ++p;
  }
  for (auto &f : files)
    f.close();
  return sizes;
}

// Stability preserves increasing positions when both predecessors match.
// Sort first by the earlier predecessor, then by the nearer one, then by
// the Mass at zero. Skip byte columns that are constant in this run.
template <Id Site::*field>
void stable(std::vector<Site> &a, std::vector<Site> &b) {
  std::array<std::array<Id, 256>, sizeof(Id)> counts{};
  for (const Site &s : a)
    for (unsigned d = 0; d < sizeof(Id); ++d)
      ++counts[d][(s.*field >> (8 * d)) & 255];
  for (unsigned d = 0; d < sizeof(Id); ++d) {
    auto &next = counts[d];
    if (*std::max_element(next.begin(), next.end()) == a.size())
      continue;
    Id pos = 0;
    for (Id &n : next) {
      Id old = n;
      n = pos;
      pos += old;
    }
    for (const Site &s : a)
      b[next[(s.*field >> (8 * d)) & 255]++] = s;
    a.swap(b);
  }
}

void merge(const std::vector<Path> &runs, Output<Id> &out) {
  using Entry = std::pair<Site, size_t>;
  std::priority_queue<Entry, std::vector<Entry>, std::greater<>> heads;
  std::vector<Input<Site>> files;
  files.reserve(runs.size());
  Site s;
  for (const auto &path : runs) {
    files.emplace_back(path);
    if (files.back().next(s))
      heads.emplace(s, files.size() - 1);
  }
  while (!heads.empty()) {
    auto [record, i] = heads.top();
    out.put(record.pos);
    heads.pop();
    if (files[i].next(s))
      heads.emplace(s, i);
  }
}

void order(const Path &path, size_t n, size_t limit, Output<Id> &out) {
  if (length<Site>(path) != n)
    throw std::runtime_error("Bucket count differs from source");
  std::ifstream input(path, std::ios::binary);
  std::vector<Path> runs;
  while (n) {
    size_t k = std::min(n, limit);
    std::vector<Site> a(k), b(k);
    load(input, a.data(), k);
    stable<&Site::earlier>(a, b);
    stable<&Site::left>(a, b);
    stable<&Site::word>(a, b);
    if (k == n && runs.empty()) {
      for (const Site &s : a)
        out.put(s.pos);
      return;
    }
    runs.emplace_back(path.string() + "." + std::to_string(runs.size()));
    std::ofstream sorted(runs.back(), std::ios::binary);
    sorted.exceptions(std::ios::badbit | std::ios::failbit);
    sorted.write(reinterpret_cast<const char *>(a.data()), k * sizeof(Site));
    sorted.close();
    n -= k;
  }
  merge(runs, out);
}

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error("Expected index, scratch, output and run limit");
  Path root(argv[1]), scratch(argv[2]);
  size_t limit = std::stoull(argv[4]);
  if (limit < 1 || limit > 150000000)
    throw std::runtime_error("Invalid run limit");
  auto sizes = partition(root, scratch, limit);
  Output<Id> out(argv[3]);
  size_t total = 0;
  for (size_t i = 0; i < sizes.size(); ++i) {
    order(bucket(scratch, i), sizes[i], limit, out);
    total += sizes[i];
    std::cout << i + 1 << '/' << sizes.size() << " buckets, " << total
              << " ordered positions" << std::endl;
  }
  out.close();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
