// Find frames in which several different opening Collections reappear.
// Revisit them on *every* training prefix, including those without a repeat.
#include "matrix.hpp"
#include <algorithm>
#include <iostream>
#include <unordered_map>

struct Site {
  Id row, cut, width;
  Key key(const Corpus &c) const {
    auto a = c.line(row);
    return {a[width], a[width + 1], a[cut - 3], a[cut - 2], a[cut - 1]};
  }
};

template <class Function> void each_width(const Corpus &c, Line a, Function f) {
  if (a.size() < 6 || !c.letters(a[0]))
    return;
  bool distinctive = false;
  for (Id w = 1; w <= max_width && w + 5 <= a.size(); w++) {
    auto y = a[w - 1];
    if (c.letters(y)) {
      if (c.count(y) < 100000)
        distinctive = true;
      if (distinctive)
        f(w);
    }
  }
}

struct Example {
  Key key;
  Id row, width;
  bool operator<(const Example &b) const {
    if (key != b.key)
      return key < b.key;
    return row < b.row;
  }
};

std::vector<Key> discover(const Corpus &c) {
  std::vector<Example> all;
  for (Id r = 0; r < c.rows(); r++) {
    auto a = c.line(r);
    each_width(c, a, [&](Id w) {
      Id unused = w + 5;
      for (Id j = unused; j + w <= a.size(); ++j) {
        if (a[j] != a[0] ||
            !std::equal(a.begin(), a.begin() + w, a.begin() + j))
          continue;
        // q can see its first complete recurrence at positions q ... q+5.
        for (Id q = std::max(unused, j - horizon + 1); q <= j; q++)
          all.push_back({Site{r, q, w}.key(c), r, w});
        unused = j + 1;
      }
    });
  }
  std::cerr << "Aligned repeat positions " << all.size() << '\n';
  std::sort(all.begin(), all.end());
  std::vector<Key> keys;
  // Demand at least three distinct pages and three distinct values of X.
  // A page can have several sites or supply more than one width.
  size_t i = 0;
  while (i < all.size()) {
    size_t j = i;
    Id pages = 0, distinct = 0;
    Line seen[3];
    while (j < all.size() && all[j].key == all[i].key) {
      if (j == i || all[j].row != all[j - 1].row)
        pages++;
      if (distinct < 3) {
        Line x = c.line(all[j].row).first(all[j].width);
        auto is_x = [x](Line y) { return std::ranges::equal(x, y); };
        if (std::none_of(seen, seen + distinct, is_x))
          seen[distinct++] = x;
      }
      j++;
    }
    if (pages >= 3 && distinct == 3)
      keys.push_back(all[i].key);
    i = j;
  }
  std::cerr << "Frames " << keys.size() << '\n';
  return keys;
}

// A negative bit test can skip lookups. All matches require equality on five
// IDs, regardless of which hashes happen to collide.
constexpr Id mask = (1u << 24) - 1;
size_t triple(Id x, Id y, Id z) {
  return (x * 0x9e3779b1u + y * 0x85ebca6bu + z * 0xc2b2ae35u) & mask;
}
struct Hash {
  size_t operator()(Key k) const {
    size_t h = 1;
    for (Id w : k)
      h = h * 1000003 + w;
    return h;
  }
};
struct Frame {
  Id repeats = 0;
  std::vector<Occurrence> sites;
};
void collect(const Corpus &c, const std::string &out,
             const std::vector<Key> &keys) {
  std::vector<uint8_t> mark(mask + 1, 0);
  std::unordered_map<Key, Frame, Hash> frames;
  for (auto k : keys) {
    mark[triple(k[2], k[3], k[4])] = 1;
    frames.try_emplace(k);
  }
  for (Id r = 0; r < c.rows(); r++) {
    auto a = c.line(r);
    Id widths[max_width], count = 0;
    each_width(c, a, [&](Id w) { widths[count++] = w; });
    if (!count)
      continue;
    for (Id q = widths[0] + 5; q <= a.size(); q++) {
      if (!mark[triple(a[q - 3], a[q - 2], a[q - 1])])
        continue;
      for (Id i = 0; i < count && widths[i] + 5 <= q; i++) {
        Id w = widths[i];
        auto f = frames.find(Site{r, q, w}.key(c));
        if (f == frames.end())
          continue;
        Id step = horizon;
        for (Id j = q; j < q + horizon && j + w <= a.size(); j++)
          if (std::equal(a.begin(), a.begin() + w, a.begin() + j)) {
            step = j - q;
            f->second.repeats++;
            break;
          }
        f->second.sites.push_back({r, q, w, step});
      }
    }
  }
  std::ofstream table(out + "/frames"), data(out + "/sites", std::ios::binary);
  static_assert(sizeof(Occurrence) == 16);
  Count total = 0, matched = 0;
  for (auto k : keys) {
    auto &frame = frames.at(k);
    for (Id m : k)
      table << m << ' ';
    table << total << ' ' << frame.sites.size() << ' ' << frame.repeats << '\n';
    data.write(reinterpret_cast<const char *>(frame.sites.data()),
               frame.sites.size() * sizeof(Occurrence));
    total += frame.sites.size();
    matched += frame.repeats;
  }
  table.close();
  data.close();
  if (!data || !table)
    throw std::runtime_error("Incomplete frames or sites file");
  std::cerr << "All positions " << total << " with a repeat " << matched
            << '\n';
}
int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected corpus and work folders");
  Corpus c(argv[1], argv[2]);
  collect(c, argv[2], discover(c));
}
