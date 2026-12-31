// Verify step sufficiency without using the search's groups or row numbering.
// Each record names an example, number of copies, and the requested key.
// Rebuild the bag independently. Later records are exactly the competitors
// at any one step, including all the unresolved rows at the end of the file.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using Id = std::uint32_t;
using Ids = std::vector<Id>;
constexpr Id none = std::numeric_limits<Id>::max();
struct Step {
  Id order, start, width, copies, a, b;
};
static_assert(sizeof(Step) == 24);

void require(bool ok, const char *reason) {
  if (!ok)
    throw std::runtime_error(reason);
}

template <class T> std::vector<T> read_all(const char *name) {
  std::ifstream in(name, std::ios::binary | std::ios::ate);
  auto bytes = in.tellg();
  require(bytes > 0 && bytes % sizeof(T) == 0 && bytes / sizeof(T) < none,
          "Invalid length");
  std::vector<T> v(bytes / sizeof(T));
  in.seekg(0);
  in.read(reinterpret_cast<char *>(v.data()), bytes);
  require(bool(in), "Incomplete input");
  return v;
}

struct Span {
  Id start = 0, size = 0;
};
struct Key {
  Span first, second;
};
struct Column {
  Id previous = none, count = 0, base = none, added = 0;
};

struct Checker {
  Ids words;
  std::vector<Step> steps;
  Id vocab = 0;
  Id first3 = 0, first4 = 0;
  std::uint64_t tokens4 = 0;

  Checker(const char *text, const char *proof)
      : words(read_all<Id>(text)), steps(read_all<Step>(proof)) {
    Id phase = 2;
    first3 = first4 = steps.size();
    for (Id i = 0; i < steps.size(); ++i) {
      const auto &t = steps[i];
      Id k = t.order == 0 ? 5 : t.order;
      require(k >= phase && k <= 5 && t.order <= 4, "Invalid order");
      phase = k;
      require(t.copies > 0 && t.width && t.start >= 2 &&
                  size_t(t.start) + t.width < words.size() &&
                  !words[t.start - 1] && !words[t.start + t.width],
              "Invalid row");
      if (k >= 3)
        first3 = std::min(first3, i);
      if (k >= 4) {
        first4 = std::min(first4, i);
        tokens4 += t.width;
      }
      if (k == 2)
        require(t.a > 0 && t.b == none && t.copies == 1, "Bad rare key");
      if (k == 3 || k == 4)
        require(t.a < t.width &&
                    (t.b == none || (k == 4 && t.a < t.b && t.b < t.width)),
                "Bad position key");
    }
    require(tokens4 < none, "Use a wider posting offset");
  }

  // Match the sorted list of every original row to the expanded proof bag.
  // No digest or probabilistic equality check.
  void verify_bag(const char *out) {
    require(words.size() >= 4 && !words[0] && !words[1] && !words.back(),
            "Bad text");
    Ids starts;
    for (Id i = 2, p = 2; i < words.size(); ++i) {
      vocab = std::max(vocab, words[i]);
      if (!words[i]) {
        require(p != i, "Empty row");
        starts.push_back(p);
        p = i + 1;
      }
    }
    require(vocab <= words.size(), "Noncompact codes");
    auto before = [&](Id a, Id b) {
      while (words[a] && words[a] == words[b]) {
        ++a;
        ++b;
      }
      return words[a] < words[b];
    };
    std::sort(starts.begin(), starts.end(), before);
    Ids index(steps.size());
    std::iota(index.begin(), index.end(), 0);
    std::sort(index.begin(), index.end(), [&](Id a, Id b) {
      return before(steps[a].start, steps[b].start);
    });
    std::ofstream tail(out);
    size_t used = 0;
    Id prev = 0, remaining = 0;
    for (Id id : index) {
      const Step &t = steps[id];
      require(!prev || before(prev, t.start), "Repeated type");
      prev = t.start;
      auto text = words.data() + t.start;
      require(std::find(text, text + t.width, 0) == text + t.width,
              "Row crosses boundary");
      for (Id j = 0; j < t.copies; ++j) {
        require(used < starts.size(), "Too many copies");
        Id pos = starts[used++];
        require(size_t(pos) + t.width < words.size() &&
                    std::equal(text, text + t.width + 1, words.data() + pos),
                "Bag mismatch");
      }
      if (!t.order) {
        tail << t.copies;
        for (Id j = 0; j < t.width; ++j)
          tail << ' ' << text[j];
        tail << '\n';
        ++remaining;
      }
    }
    tail.close();
    require(used == starts.size() && bool(tail), "Missing rows or output");
    std::cout << "rows\t" << used << "\ntypes\t" << steps.size()
              << "\nremaining_types\t" << remaining << std::endl;
  }

  void rare() const {
    Ids count(vocab + 1);
    for (Id i = steps.size(); i--;) {
      const auto &r = steps[i];
      Id hits = 0;
      for (Id p = 0; p < r.width; ++p) {
        Id w = words[r.start + p];
        count[w] += r.copies;
        hits += w == r.a;
      }
      if (r.order == 2)
        require(hits == 1 && r.a <= vocab && count[r.a] == 1,
                "Rare key has another witness");
    }
    std::cout << "unique_mass\t" << first3 << std::endl;
  }

  // At each position visit the still-long-enough rows in reverse proof order.
  // A one-position key must be new. For two positions cache the list of
  // competitors with that value at each position, as a slice of one array.
  void absolute() const {
    Ids active(steps.size() - first3);
    std::iota(active.rbegin(), active.rend(), first3);
    std::vector<Column> data(vocab + 1);
    std::vector<Key> targets(steps.size() - first4);
    Ids store(tokens4);
    struct Entry {
      Id id, word;
    };
    std::vector<Entry> current;
    current.reserve(steps.size() - first4);
    Id offset = 0, single = 0, pairs = 0;
    for (Id pos = 0; !active.empty(); ++pos) {
      current.clear();
      for (Id i : active) {
        const auto &t = steps[i];
        Id w = words[t.start + pos];
        auto &col = data[w];
        if (t.order && t.b == none && t.a == pos) {
          require(col.previous != pos, "Non-unique absolute column");
          ++single;
        }
        if (col.previous != pos)
          col = {pos, 0, none, 0};
        if (i >= first4) {
          current.push_back({i, w});
          ++col.count;
        }
      }
      for (auto [i, w] : current) {
        auto &col = data[w];
        if (col.base == none) {
          col.base = offset;
          offset += col.count;
        }
        const auto &t = steps[i];
        if (t.order && t.b != none) {
          auto &q = targets[i - first4];
          if (t.a == pos)
            q.first = {col.base, col.added};
          if (t.b == pos)
            q.second = {col.base, col.added};
        }
        store[col.base + col.added++] = i;
      }
      std::erase_if(active, [&](Id i) { return steps[i].width == pos + 1; });
    }
    require(offset == store.size(), "Incomplete occurrence lists");
    std::uint64_t checks = 0;
    for (Id i = first4; i < steps.size(); ++i) {
      const auto &t = steps[i];
      if (!t.order || t.b == none)
        continue;
      ++pairs;
      auto [x, y] = targets[i - first4];
      Id other = t.b;
      if (y.size < x.size) {
        x = y;
        other = t.a;
      }
      Id need = words[t.start + other];
      for (Id j = 0; j < x.size; ++j) {
        const auto &r = steps[store[x.start + j]];
        require(other >= r.width || words[r.start + other] != need,
                "Non-unique absolute pair");
      }
      checks += x.size;
    }
    std::cout << "unique_column\t" << single << "\nunique_pair\t" << pairs
              << "\ncompetitors_checked\t" << checks << std::endl;
  }
};

int main(int argc, char **argv) try {
  if (argc != 4)
    return 2;
  Checker check(argv[1], argv[2]);
  check.verify_bag(argv[3]);
  check.rare();
  check.absolute();
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << std::endl;
  return 1;
}
