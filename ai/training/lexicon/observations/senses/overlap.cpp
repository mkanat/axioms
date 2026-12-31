// Match consecutive alphabetic positions. Compare raw IDs on every hash hit.
#include "books.hpp"
#include <algorithm>
#include <bit>
#include <limits>

constexpr Id none = std::numeric_limits<Id>::max();
constexpr Count factor = 1000000007;
using Window = std::array<Id, 6>;
using Flags = std::array<int, 4>;

struct Query {
  Window word;
  std::size_t hash;
  Id size;
  Id item;
  Id field;
  Id next;
};

struct Cases {
  std::vector<std::string> labels;
  std::vector<Flags> flags;
  std::vector<Query> queries;
  std::vector<Id> first;
  Window seen{};
  std::array<bool, 7> active{};
  unsigned have = 0;

  void add(const Id *w, Id size, Id item, Id field) {
    Query q{{}, 0, size, item, field, none};
    for (Id i = 0; i < size; ++i) {
      q.word[size - i - 1] = w[i];
    }
    for (Id i = 0; i < size; ++i)
      q.hash = q.hash * factor + q.word[i];
    active[size] = true;
    queries.push_back(q);
  }
  explicit Cases(const Path &path) {
    std::ifstream f(path);
    std::string key;
    Id pivot, n;
    while (f >> key >> pivot >> n) {
      require(4 <= n && pivot < n && n < 1000000, "invalid query");
      std::vector<Id> words(n);
      for (auto &w : words)
        require(bool(f >> w) && w, "empty position");
      Id item = labels.size();
      labels.push_back(key);
      flags.push_back({});
      Id width = std::min(n, 6u);
      for (unsigned i = 0; i + width <= n; ++i)
        add(words.data() + i, width, item, 0);
      for (unsigned i = 0; i + 4 <= n; ++i)
        if (i <= pivot && pivot < i + 4)
          add(words.data() + i, 4, item, 2);
    }
    require(f.eof() && !queries.empty() && queries.size() < none, "no queries");
    first.assign(std::bit_ceil(2 * queries.size()), none);
    for (Id i = 0; i < queries.size(); ++i) {
      auto &q = queries[i];
      auto &j = first[bucket(q.hash)];
      q.next = j;
      j = i;
    }
    std::cout << "cases " << labels.size() << " windows " << queries.size()
              << '\n';
  }
  Count bucket(Count hash) const {
    return (hash ^ (hash >> 32)) & (first.size() - 1);
  }
  void step(Id word, Id source) {
    if (!word) {
      have = 0;
      return;
    }
    for (unsigned i = 5; i; --i)
      seen[i] = seen[i - 1];
    seen[0] = word;
    have = std::min(have + 1, 6u);
    Count hash = 0;
    for (unsigned n = 1; n <= have; ++n) {
      hash = hash * factor + seen[n - 1];
      if (!active[n])
        continue;
      for (Id i = first[bucket(hash)]; i != none; i = queries[i].next) {
        auto &q = queries[i];
        if (q.hash == hash && q.size == n &&
            std::equal(seen.begin(), seen.begin() + n, q.word.begin()))
          flags[q.item][q.field + source] = 1;
      }
    }
  }
  void write(const Path &path) const {
    std::ofstream out(path);
    for (std::size_t i = 0; i < labels.size(); ++i) {
      out << labels[i];
      for (auto bit : flags[i])
        out << '\t' << bit;
      out << '\n';
    }
    out.close();
    require(bool(out), "writing matches");
  }
};

int main(int argc, char **argv) {
  require(argc == 3, "expected work folder, book stream");
  Path work = argv[1];
  auto alpha = load<unsigned char>(work / "alpha.bin");
  std::vector<Id> counts(alpha.size());
  Cases check(work / "segments.tsv");
  books(argv[2], work / "books.tsv", alpha.size(),
        [&](bool use, bool start, const std::vector<Id> &row) {
          if (start)
            check.step(0, 0);
          for (auto w : row) {
            if (use)
              ++counts[w];
            if (alpha[w])
              check.step(w, 0);
          }
        });
  dump(work / "exposure.bin", counts);
  Stream earlier(work / "previous.bin");
  Id token;
  check.step(0, 1);
  while (earlier.next(token))
    check.step(token, 1);
  check.write(work / "overlap.tsv");
}
