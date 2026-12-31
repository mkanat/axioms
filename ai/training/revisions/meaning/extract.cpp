// Find different occupants between identical Collections of two Masses
// on either side. No term categories or dictionaries are available here.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace {
using Text = std::string_view;
using Id = std::uint32_t;
using Wide = std::uint64_t;
constexpr Id max_width = 3;

struct Interval {
  Id start, end;
  bool meets(Interval x) const { return start < x.end && x.start < end; }
};

struct Row {
  std::vector<Text> words;
  // Lists for locating two-token origins. We compare both Masses even
  // when their bucket matches.
  std::vector<Id> top, previous;

  Id bucket(Id i) const {
    return std::hash<Text>{}(words[i - 2]) * 31 +
           std::hash<Text>{}(words[i - 1]);
  }

  void read(Text text) {
    words.clear();
    words.emplace_back("\1");
    while (!text.empty()) {
      auto n = text.find(' ');
      if (!n)
        throw std::runtime_error("Empty token");
      words.push_back(text.substr(0, n));
      if (n == Text::npos)
        break;
      text.remove_prefix(n + 1);
    }
    words.emplace_back("\2");
    if (words.size() > UINT32_MAX / 2)
      throw std::runtime_error("Long row");
    top.assign(std::bit_ceil(words.size() * 2), 0);
    previous.resize(words.size());
    for (Id i = 2; i + 2 < words.size(); ++i) {
      auto &head = top[bucket(i) & (top.size() - 1)];
      previous[i] = head;
      head = i;
    }
  }

  bool equal(Id i, const Row &other, Id j) const {
    return words[i] == other.words[j] && words[i + 1] == other.words[j + 1];
  }

  Id first(Id hash) const { return top[hash & (top.size() - 1)]; }

  bool unique(Interval a) const {
    for (Id i = first(bucket(a.start)); i; i = previous[i]) {
      if (!equal(i - 2, *this, a.start - 2))
        continue;
      for (Id j = i + 1; j <= i + max_width && j + 1 < words.size(); ++j) {
        if ((i != a.start || j != a.end) && equal(j, *this, a.end))
          return false;
      }
    }
    return true;
  }

  Text phrase(Interval a) const {
    const char *s = words[a.start].data();
    Text end = words[a.end - 1];
    return Text(s, end.data() + end.size() - s);
  }
};

struct Pair {
  Interval x, y;
  bool reject = false;
  bool conflicts(const Pair &b) const {
    return x.meets(b.x) || y.meets(b.y) ||
           ((x.start < b.x.start) != (y.start < b.y.start));
  }
};

struct Study {
  Row old, recent;
  std::vector<Pair> accepted;
  Wide rows = 0, changed = 0, possible = 0, unique = 0, complete = 0;
  void search() {
    accepted.clear();
    for (Id j = 2; j + 2 < recent.words.size(); ++j) {
      for (Id i = old.first(recent.bucket(j)); i; i = old.previous[i]) {
        if (old.words[i] == recent.words[j] || !old.equal(i - 2, recent, j - 2))
          continue;
        for (Id b = i + 1; b <= i + max_width && b + 1 < old.words.size();
             ++b) {
          for (Id d = j + 1; d <= j + max_width && d + 1 < recent.words.size();
               ++d) {
            // Forbid extending a change over identical edges.
            if (old.words[b - 1] == recent.words[d - 1] ||
                !old.equal(b, recent, d))
              continue;
            ++possible;
            Pair candidate{{i, b}, {j, d}};
            if (!old.unique(candidate.x) || !recent.unique(candidate.y))
              continue;
            ++unique;
            for (auto &p : accepted) {
              if (p.conflicts(candidate))
                p.reject = candidate.reject = true;
            }
            accepted.push_back(candidate);
          }
        }
      }
    }
  }

  void read(Text line) {
    ++rows;
    auto prefix = line;
    for (Id i = 0; i < 4; ++i) {
      auto n = line.find('\t');
      if (n == Text::npos)
        throw std::runtime_error("Missing page or position");
      line.remove_prefix(n + 1);
    }
    prefix.remove_suffix(line.size());
    auto t = line.find('\t');
    if (t == Text::npos || line.find('\t', t + 1) != Text::npos)
      throw std::runtime_error("Invalid pair");
    Text a = line.substr(0, t), b = line.substr(t + 1);
    if (a == b)
      return;
    ++changed;
    old.read(a);
    recent.read(b);
    search();
    for (const Pair &p : accepted) {
      if (p.reject)
        continue;
      ++complete;
      auto [i, j] = p.x;
      auto [u, v] = p.y;
      bool same_left =
          std::equal(old.words.begin(), old.words.begin() + i,
                     recent.words.begin(), recent.words.begin() + u);
      bool same_right =
          std::equal(old.words.begin() + j, old.words.end(),
                     recent.words.begin() + v, recent.words.end());
      std::cout << prefix << i - 1 << '\t' << u - 1 << '\t' << same_left << '\t'
                << same_right << '\t' << old.phrase(p.x) << '\t'
                << recent.phrase(p.y) << '\t' << old.words[i - 2] << '\t'
                << old.words[i - 1] << '\t' << old.words[j] << '\t'
                << old.words[j + 1] << '\n';
    }
  }
};
} // namespace

int main() try {
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  std::string line;
  Study study;
  while (std::getline(std::cin, line))
    study.read(line);
  if (!std::cin.eof())
    throw std::runtime_error("Incomplete input");
  std::cout.flush();
  if (!std::cout)
    throw std::runtime_error("Incomplete output");
  std::cerr << "rows changed possible unique compatible\n"
            << study.rows << ' ' << study.changed << ' ' << study.possible
            << ' ' << study.unique << ' ' << study.complete << '\n';
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
