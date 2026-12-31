// Invert the position table. Each neighbour pair has a set of occupants,
// each with the actual ordered positions it exhibited.
#include "groups.hpp"

constexpr Id capacity = 32;
struct Hit {
  Pair key;
  Id unit, mask;
  auto operator<=>(const Hit &) const = default;
};

template <class F>
void collect(const Inventory &inv, const Samples &samples,
             const std::vector<uint8_t> &letters, const std::string &mode,
             F f) {
  for (Id u = 0; u < inv.form.size(); u++)
    for (auto &obs : samples[u]) {
      if (mode != "near" && (!obs.far.front() || !obs.far.back()))
        continue;
      auto words = mode == "far" ? obs.far : obs.near;
      paired(inv.form[u], letters, words,
             [&](Pair x, Id mask) { f(Hit{x, u, mask}); });
    }
}

std::vector<Hit> occurrences(const fs::path &path, const std::string &mode) {
  Inventory inv(path);
  Samples samples(path, inv.form.size());
  auto letters = load<uint8_t>(path / "flags");
  size_t n = 0;
  collect(inv, samples, letters, mode, [&](Hit) { n++; });
  std::cerr << mode << " " << n << " raw word pairs\n";
  if (n > 320000000)
    throw std::runtime_error("Split lookup required");
  std::vector<Hit> all;
  all.reserve(n);
  collect(inv, samples, letters, mode, [&](Hit h) { all.push_back(h); });
  return all;
}

int main(int argc, char **argv) {
  if (argc != 3)
    throw std::runtime_error("Expected training tables and window");
  fs::path path(argv[1]);
  std::string mode(argv[2]);
  if (mode != "near" && mode != "far" && mode != "complete")
    throw std::runtime_error("Unknown window");
  auto all = occurrences(path, mode);
  std::sort(all.begin(), all.end());
  auto groups = create(path / (mode + ".groups"));
  Total counts[capacity + 2] = {}, members = 0;
  for (size_t i = 0; i < all.size();) {
    Pair key = all[i].key;
    Member found[capacity];
    Id n = 0;
    while (i < all.size() && key == all[i].key) {
      Id mask = 0, u = all[i].unit;
      do
        mask |= all[i++].mask;
      while (i < all.size() && key == all[i].key && all[i].unit == u);
      if (n < capacity)
        found[n] = {u, mask};
      n++;
    }
    counts[std::min(n, capacity + 1)]++;
    if (n < 2 || n > capacity)
      continue;
    members += n;
    emit(groups, Header{key, n});
    for (Id j = 0; j < n; j++)
      emit(groups, found[j]);
  }
  groups.close();
  std::cout << mode << " occupants " << members << " counts";
  for (Id j = 1; j < capacity + 2; j++)
    std::cout << " " << counts[j];
  std::cout << '\n';
}
