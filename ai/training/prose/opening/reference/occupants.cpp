// Restrict the physical table to requested columns. Adding a question to the
// batch can add columns but cannot change the contents of any column.
#include "contexts.hpp"

namespace reference {
class Needed {
  const Questions &q;
  std::vector<uint16_t> mask;

public:
  explicit Needed(const Questions &questions)
      : q(questions), mask(q.allowed.size()) {}
  void collect(const std::string &view) {
    q.each(view, [&](const Triple &t) {
      for (const auto &c : t)
        q.cues(c, [&](Id u, int h) {
          mask[u] |= (1u << (radius + h)) | (1u << (radius - h));
        });
    });
  }
  uint16_t operator[](Id u) const { return mask[u]; }
  void estimate() const {
    uint64_t cues = 0, occurrences = 0, cells = 0, slots = 0;
    for (Id u = 1; u < mask.size(); ++u)
      if (mask[u]) {
        Id n = q.counts[u + 1] - q.counts[u];
        ++cues;
        occurrences += n;
        cells += std::popcount(mask[u]);
        slots += uint64_t(n) * std::popcount(mask[u]);
      }
    std::cout << "cues " << cues << "\noccurrences " << occurrences
              << "\ncells " << cells << "\nslots " << slots << "\nmax_bytes "
              << slots * sizeof(Id) + cells * sizeof(Cell) << "\n";
  }
};

// The positions index is sorted by neighboring spellings. Re-sort one
// spelling at a time by page order, then count a page once for a given Z.
class Articles {
  std::vector<Id> first;
  std::vector<Id> blocks;
  static constexpr Id step = 64;

public:
  Articles(const Text &t, const Path &folder) {
    File<Id> pages(folder / "pages");
    require(pages.size() == t.rows(), "Missing paragraph identifiers");
    for (Id r = 0; r < pages.size(); ++r) {
      if (!r || pages[r] != pages[r - 1]) {
        require(!r || pages[r] > pages[r - 1], "Articles not in source order");
        first.push_back(t.starts[r]);
      }
    }
    first.push_back(t.words.size());
    Id p = 0;
    for (uint64_t pos = 0; pos < t.words.size(); pos += step) {
      while (first[p + 1] <= pos)
        ++p;
      blocks.push_back(p);
    }
  }
  Id page(Id pos) const {
    Id p = blocks[pos / step];
    while (first[p + 1] <= pos)
      ++p;
    return p + 1;
  }
};

struct Tally {
  Id previous = 0, count = 0;
};
class Matrix {
  const Questions &q;
  const Needed &needed;
  Text train;
  File<Id> positions;
  Articles articles;
  std::vector<Tally> state;
  std::vector<Id> sorted, unique, output;
  std::vector<Codes> observations;
  std::ofstream data;
  Binary headers;
  uint64_t total = 0, many = 0;

public:
  Matrix(Source s, const Questions &questions, const Needed &requested,
         const Path &out)
      : q(questions), needed(requested), train(s.index()),
        positions(s.index() / "positions"), articles(train, s.dir() / "train"),
        state(q.allowed.size()), data(out / "alternatives", std::ios::binary),
        headers(out / "columns") {
    require(positions.size() == q.counts[q.counts.size() - 1],
            "Wrong positions index");
    data.exceptions(std::ios::badbit | std::ios::failbit);
  }

  void neighbors(Id u) {
    auto part =
        positions.view().subspan(q.counts[u], q.counts[u + 1] - q.counts[u]);
    sorted.assign(part.begin(), part.end());
    std::sort(sorted.begin(), sorted.end());
    observations.clear();
    for (Id pos : sorted) {
      require(train.words[pos] == u, "Posting does not point to its spelling");
      Codes cells{};
      cells[radius] = articles.page(pos);
      for (int sign : {-1, 1})
        for (int i = 1; i <= radius; ++i) {
          Id z = train.words[pos + sign * i];
          if (!z)
            break;
          if (q.allowed[z])
            cells[radius + sign * i] = z;
        }
      observations.push_back(cells);
    }
  }

  void emit(Id u, int h) {
    unique.clear();
    for (const Codes &cells : observations) {
      Id z = cells[radius - h]; // h from Z to U means -h from U to Z
      if (!z)
        continue;
      auto &t = state[z];
      if (t.count < 3 && t.previous != cells[radius]) {
        if (!t.count)
          unique.push_back(z);
        t.previous = cells[radius];
        ++t.count;
      }
    }
    output.clear();
    for (Id z : unique)
      if (state[z].count == 3)
        output.push_back(z);
    Id high = output.size();
    for (Id z : unique) {
      if (state[z].count < 3)
        output.push_back(z);
      state[z] = {};
    }
    require(output.size() == unique.size(), "Duplicate column entry");
    headers.add(
        Cell{total, code(u, h), high, static_cast<Id>(output.size()), 0});
    if (!output.empty())
      data.write(reinterpret_cast<const char *>(output.data()),
                 output.size() * sizeof(Id));
    total += output.size();
    many += high;
  }

  void run() {
    uint64_t done = 0;
    for (Id u = 1; u < q.allowed.size(); ++u) {
      if (!needed[u])
        continue;
      neighbors(u);
      for (int h = -radius; h <= radius; ++h)
        if (needed[u] & (1u << (radius + h)))
          emit(u, h);
      if (done / 25000000 != (done + sorted.size()) / 25000000)
        std::cerr << "Occurrences " << done + sorted.size() << "\n";
      done += sorted.size();
    }
    data.close();
    headers.close();
    std::cout << "supported " << total << "\nthree_articles " << many << "\n";
  }
};

} // namespace reference

int main(int argc, char **argv) {
  using namespace reference;
  require(argc == 5, "Use occupants root split folder action");
  Source s{argv[1], argv[2]};
  Questions q(s, argv[3]);
  Needed needed(q);
  needed.collect("plain");
  needed.collect("both");
  needed.estimate();
  if (std::string(argv[4]) == "estimate")
    return 0;
  Matrix m(s, q, needed, argv[4]);
  m.run();
}
