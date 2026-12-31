// Find Collections with opposite signed displacements in the two paragraphs.
// Each Mass is exactly the sequence of bytes between two spaces. Character
// classes never determine whether two Masses are equal.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <tuple>
#include <unordered_map>
#include <vector>

namespace {
using Word = std::string_view;
using Row = std::vector<Word>;
using Count = std::uint64_t;
constexpr int span_limit = 28, row_limit = 4096, outside_limit = 8, side = 5;

struct Stats {
  Count rows{}, equal{}, skipped{}, openings{}, windows{}, ambiguous{},
      crossed{}, overlap{}, used{};
  void show() const {
    std::cerr << "rows " << rows << "\nequal " << equal << "\nskipped "
              << skipped << "\nopenings " << openings << "\nwindows " << windows
              << "\nambiguous " << ambiguous << "\ncrossed " << crossed
              << "\noverlap " << overlap << "\nused " << used << '\n';
  }
};

Row split(Word text) {
  Row result;
  while (!text.empty()) {
    auto k = text.find(' ');
    if (k == 0)
      throw std::runtime_error("Repeated space");
    result.push_back(text.substr(0, k));
    if (k == Word::npos)
      break;
    text.remove_prefix(k + 1);
  }
  return result;
}

Word join(const Row &words, int left, int right) {
  if (left == right)
    return {};
  if (left < 0 || right < left || right > int(words.size()))
    throw std::runtime_error("Invalid interval");
  const char *a = words[left].data();
  auto last = words[right - 1];
  return {a, size_t(last.data() + last.size() - a)};
}

bool distinctive(Word word) {
  for (auto c : word)
    if (('A' <= c && c <= 'Z') || ('a' <= c && c <= 'z') ||
        ('0' <= c && c <= '9'))
      return true;
  return false;
}

struct Interval {
  int i, j, z, q;
  bool conflicts(Interval b) const {
    return (i < b.z && b.i < z) || (j < b.q && b.j < q);
  }
};

struct Block {
  int a, b, w;
  bool operator==(const Block &) const = default;
};

struct Movement {
  Interval d;
  Block x, y;
  auto priority() const {
    return std::tuple{d.z - d.i + d.q - d.j, d.i, d.j, d.z, d.q};
  }
  void show(Word metadata, const Row &a, const Row &b,
            std::ostream &out = std::cout) const {
    // U X M Y V -> P Y N X Q. The two facing edges of X and Y
    // can move different distances. Retain independent start coordinates.
    out << metadata << '\t' << d.i << '\t' << d.j << '\t'
        << join(a, std::max(0, d.i - side), d.i) << '\t'
        << join(a, d.z, std::min(int(a.size()), d.z + side)) << '\t'
        << join(a, d.i, x.a) << '\t' << join(a, x.a, x.a + x.w) << '\t'
        << join(a, x.a + x.w, y.a) << '\t' << join(a, y.a, y.a + y.w) << '\t'
        << join(a, y.a + y.w, d.z) << '\t' << join(b, d.j, y.b) << '\t'
        << join(b, y.b + y.w, x.b) << '\t' << join(b, x.b + x.w, d.q) << '\n';
  }
};

struct Location {
  int first = -1, second = -1;
  static void mark(int &old, int at) { old = old == -1 ? at : -2; }
};

class Observer {
  Stats &stats;
  std::ofstream &complete;
  std::unordered_map<Word, Location> near;
  std::vector<std::pair<int, int>> left, right;
  std::vector<Movement> candidates, taken;
  std::vector<Block> runs;

  void boundaries(const Row &a, const Row &b) {
    // A shared two-word Collection must have one position in each row.
    int n = int(a.size()), m = int(b.size());
    near.clear();
    for (int i = 0; i + 1 < n; ++i)
      Location::mark(near[join(a, i, i + 2)].first, i);
    for (int j = 0; j + 1 < m; ++j) {
      auto it = near.find(join(b, j, j + 2));
      if (it != near.end())
        Location::mark(it->second.second, j);
    }
    left.clear();
    right.clear();
    if (a.front() != b.front())
      left.emplace_back(0, 0);
    else if (a[1] != b[1])
      left.emplace_back(1, 1);
    if (a.back() != b.back())
      right.emplace_back(n, m);
    else if (a[n - 2] != b[m - 2])
      right.emplace_back(n - 1, m - 1);
    for (auto &[key, both] : near) {
      int i = both.first, j = both.second;
      if (i < 0 || j < 0)
        continue;
      if (i + 2 < n && j + 2 < m && a[i + 2] != b[j + 2])
        left.emplace_back(i + 2, j + 2);
      if (i > 0 && j > 0 && a[i - 1] != b[j - 1])
        right.emplace_back(i, j);
    }
    stats.openings += left.size();
  }

  void sections(const Row &a, const Row &b, Interval d) {
    // Only a unique matching Mass in the interval can start a comparison.
    // Extend the correspondence in both directions as far as the words agree.
    runs.clear();
    for (int u = d.i; u < d.z; ++u) {
      Word word = a[u];
      if (!distinctive(word))
        continue;
      int v = d.j;
      while (v < d.q && b[v] != word)
        ++v;
      if (v == d.q)
        continue;
      if (std::count(a.begin() + d.i, a.begin() + d.z, word) != 1 ||
          std::find(b.begin() + v + 1, b.begin() + d.q, word) !=
              b.begin() + d.q)
        continue;
      int l = 0, r = 1;
      while (u > d.i + l && v > d.j + l && a[u - l - 1] == b[v - l - 1])
        ++l;
      while (u + r < d.z && v + r < d.q && a[u + r] == b[v + r])
        ++r;
      Block run{u - l, v - l, l + r};
      if (std::find(runs.begin(), runs.end(), run) == runs.end())
        runs.push_back(run);
    }
  }

  void cross(const Row &a, const Row &b, Interval d) {
    ++stats.windows;
    sections(a, b, d);
    int most = 0;
    Movement winner{};
    bool tied = false;
    for (auto x : runs)
      for (auto y : runs) {
        if (x.a + x.w > y.a || y.b + y.w > x.b)
          continue;
        int total = x.w + y.w;
        if (std::max(d.z - d.i, d.q - d.j) - total > outside_limit)
          continue;
        if (total > most) {
          most = total;
          winner = {d, x, y};
          tied = false;
        } else if (total == most)
          tied = true;
      }
    if (tied)
      ++stats.ambiguous;
    else if (most) {
      candidates.push_back(winner);
      ++stats.crossed;
    }
  }

public:
  Observer(Stats &s, std::ofstream &f) : stats(s), complete(f) {}
  void process(Word metadata, Word old, Word current) {
    ++stats.rows;
    if (old == current) {
      ++stats.equal;
      return;
    }
    auto a = split(old), b = split(current);
    if (a.size() < 2 || b.size() < 2 || a.size() > row_limit ||
        b.size() > row_limit) {
      ++stats.skipped;
      return;
    }
    boundaries(a, b);
    candidates.clear();
    for (auto [i, j] : left)
      for (auto [z, q] : right)
        if (z - i >= 2 && q - j >= 2 && z - i <= span_limit &&
            q - j <= span_limit)
          cross(a, b, {i, j, z, q});
    taken.clear();
    std::ranges::sort(candidates, {}, &Movement::priority);
    for (auto &p : candidates) {
      if (std::ranges::any_of(
              taken, [&](const Movement &a) { return p.d.conflicts(a.d); }))
        ++stats.overlap;
      else
        taken.push_back(p);
    }
    std::ranges::sort(taken, {}, [](const Movement &m) { return m.d.i; });
    for (auto &p : taken) {
      p.show(metadata, a, b);
      // The same movement can restore its entire paragraph only when
      // both full exterior Collections agree, even beyond the flanks.
      auto d = p.d;
      if (complete.is_open() && d.i == d.j &&
          join(a, 0, d.i) == join(b, 0, d.j) &&
          join(a, d.z, a.size()) == join(b, d.q, b.size()))
        p.show(metadata, a, b, complete);
      ++stats.used;
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  Stats stats;
  std::ofstream complete;
  if (argc == 2) {
    complete.open(argv[1]);
    if (!complete)
      throw std::runtime_error("Cannot write complete movements");
  } else if (argc != 1)
    throw std::runtime_error("Expected optional file for complete movements");
  Observer observe(stats, complete);
  std::string line;
  while (std::getline(std::cin, line)) {
    Word row = line;
    for (int i = 0; i < 4; ++i) {
      auto tab = row.find('\t');
      if (tab == Word::npos || !tab)
        throw std::runtime_error("Missing metadata");
      row.remove_prefix(tab + 1);
    }
    auto tab = row.find('\t');
    if (tab == Word::npos || row.find('\t', tab + 1) != Word::npos)
      throw std::runtime_error("Expected exactly two paragraphs");
    observe.process(Word(line).substr(0, line.size() - row.size() - 1),
                    row.substr(0, tab), row.substr(tab + 1));
  }
  if (!std::cin.eof())
    throw std::runtime_error("Input read error");
  std::cout.flush();
  if (!std::cout)
    throw std::runtime_error("Observation write error");
  if (complete.is_open()) {
    complete.close();
    if (!complete)
      throw std::runtime_error("Incomplete whole file");
  }
  stats.show();
} catch (const std::exception &ex) {
  std::cerr << ex.what() << '\n';
  return 1;
}
