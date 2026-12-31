// Group training positions by what occurs there, then by the next Masses.
// These are sorted indexes for finding aligned rows, never rows from a test.
#include "table.hpp"
#include <iostream>

namespace {
using namespace descriptions;

class Writable {
  std::span<Id> words;

public:
  Writable(const Path &path, size_t n) {
    require(n > 0, "No complete training pairs");
    size_t size = n * sizeof(Id);
    int fd = open(path.c_str(), O_RDWR | O_CREAT | O_TRUNC, 0644);
    if (fd < 0 || ftruncate(fd, size) != 0)
      throw std::runtime_error("Cannot create " + path.string());
    auto p = mmap(nullptr, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    if (p == MAP_FAILED)
      throw std::runtime_error("Cannot map " + path.string());
    words = std::span(static_cast<Id *>(p), n);
  }
  Writable(const Writable &) = delete;
  Writable &operator=(const Writable &) = delete;
  ~Writable() { munmap(words.data(), words.size_bytes()); }
  std::span<Id> view() { return words; }
  void sync() {
    require(msync(words.data(), words.size_bytes(), MS_SYNC) == 0,
            "Site write failed");
  }
};

template <class T> void save(const Path &p, const std::vector<T> &data) {
  static_assert(std::is_trivially_copyable_v<T>);
  std::ofstream out(p, std::ios::binary);
  out.exceptions(std::ios::badbit | std::ios::failbit);
  out.write(reinterpret_cast<const char *>(data.data()),
            data.size() * sizeof(T));
  out.close();
}

void observations(const Path &root, Id n) {
  Text a(root / "source"), b(root / "short");
  require(a.rows() == b.rows(), "Unpaired articles");
  std::vector<Observation> obs(n);
  Seq seen(n, missing), named(n, missing);
  for (Id r = 0; r < a.rows(); ++r) {
    bool has = a.starts[r + 1] - a.starts[r] > 1;
    require(has == (b.starts[r + 1] - b.starts[r] > 1),
            "Incomplete training pair");
    if (!has)
      continue;
    for (Id w : a.row(r))
      if (seen.at(w) != r) {
        ++obs[w].source;
        seen[w] = r;
      }
    for (Id w : b.row(r))
      if (named.at(w) != r) {
        ++obs[w].shorter;
        obs[w].both += seen[w] == r;
        named[w] = r;
      }
  }
  save(root / "observed", obs);
}

void positions(const Path &root, Id n, bool names) {
  Path base = root / (names ? "short" : "source");
  Text rows(base);
  auto t = rows.words.view();
  Seq first(n + 1);
  for (Id w : t)
    if (w)
      ++first.at(w + 1);
  for (Id j = 1; j <= n; ++j)
    first[j] += first[j - 1];
  require(first.back() == rows.tokens(), "Mismatched token count");
  Writable buffer(base / "sites.new", rows.tokens());
  auto sites = buffer.view();
  Seq cursor = first;
  for (Id p = 2; p < t.size(); ++p)
    if (Id w = t[p])
      sites[cursor[w]++] = p;
  Id cap = names ? missing : limit;
  auto less = [&](Id a, Id b) {
    for (Id j = 1; j < cap; ++j) {
      if (t[a + j] != t[b + j])
        return t[a + j] < t[b + j];
      if (!t[a + j])
        break;
    }
    return a < b;
  };
  for (Id j = 1; j < n; ++j) {
    if (cursor[j] != first[j + 1])
      throw std::runtime_error("Bad group");
    if (first[j + 1] > first[j] + 1)
      std::sort(sites.begin() + first[j], sites.begin() + first[j + 1], less);
  }
  if (names) {
    Seq initial, frequencies(rows.rows());
    initial.reserve(rows.rows());
    for (Id p : sites)
      if (!t[p - 1])
        initial.push_back(p);
    // Set per-page multiplicity for each observed complete description.
    for (size_t begin = 0; begin < initial.size();) {
      size_t stop = begin + 1;
      Span s = rest(t, initial[begin]);
      while (stop < initial.size() && same(s, rest(t, initial[stop])))
        ++stop;
      for (size_t k = begin; k < stop; ++k)
        frequencies[rows.row_at(initial[k])] = stop - begin;
      begin = stop;
    }
    save(root / "initial", initial);
    save(root / "frequency", frequencies);
  }
  buffer.sync();
  save(base / "counts", first);
  std::filesystem::rename(base / "sites.new", base / "sites");
  std::cout << base << " " << sites.size() << " sites" << std::endl;
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 2, "Expected training folder");
  Path dir = argv[1];
  File<char> words(dir / "words");
  Id n = std::ranges::count(words.view(), '\n');
  observations(dir, n);
  std::cout << n << " vocabulary rows" << std::endl;
  positions(dir, n, true);
  positions(dir, n, false);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
