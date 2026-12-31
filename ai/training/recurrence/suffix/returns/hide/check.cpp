// Recount the Hidden side without the original voting code. One complete
// pass per (C, b, w) lets unmarked and moved spellings compete directly.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using Id = uint32_t;

template <typename T> std::vector<T> load(std::string path) {
  std::ifstream f(path, std::ios::binary | std::ios::ate);
  auto bytes = f.tellg();
  if (bytes <= 0 || bytes % sizeof(T))
    throw std::runtime_error("Invalid data in " + path);
  std::vector<T> values(bytes / sizeof(T));
  if (!f.seekg(0).read(reinterpret_cast<char *>(values.data()), bytes))
    throw std::runtime_error("Truncated array");
  return values;
}

struct Site {
  Id row, next;
  std::array<int, 6> step;
};

using Phrase = std::array<int, 6>;
struct Hash {
  size_t operator()(const Phrase &a) const {
    size_t total = 0;
    for (int x : a)
      total ^= std::hash<int>{}(x) + 0x9e3779b9 + (total << 6) + (total >> 2);
    return total;
  }
};
struct Tally {
  Id count = 0;
  std::array<Id, 4> first;
};

struct Replay {
  std::vector<Id> text, starts, bounds;
  std::vector<char> alpha;
  Replay(std::string index, std::string main)
      : text(load<Id>(index + "/text")), starts(load<Id>(index + "/starts")),
        bounds(load<Id>(index + "/counts")),
        alpha(load<char>(main + "/characters")) {}

  Site site(Id p, Id c) const {
    Id r =
        std::upper_bound(starts.begin(), starts.end(), p) - starts.begin() - 1;
    Id begin = starts.at(r), end = starts.at(r + 1) - 1;
    if (p >= end || begin + c > p + 1)
      throw std::runtime_error("C outside paragraph");
    Site s{r, p + 1, {}};
    s.step.fill(-1);
    if (!alpha[text[begin]])
      return s;
    auto x = text.begin() + begin;
    for (Id d = 1; d <= 5 && begin + d + c <= p + 1; d++) {
      if (!alpha[x[d - 1]])
        continue;
      if (std::none_of(x, x + d, [&](Id w) {
            return alpha[w] && bounds[w + 1] - bounds[w] < 100000;
          }))
        continue;
      // Find the first complete return. Up to d-1 of its final positions
      // may lie beyond the requested six.
      Id last = std::min(end, s.next + 5 + d);
      auto left = text.begin() + s.next, right = text.begin() + last;
      auto z = std::search(left, right, x, x + d);
      s.step[d] = z == right ? 6 : z - left;
    }
    return s;
  }

  std::string verify(const std::vector<Site> &matches, Id c, Id b, Id w) const {
    std::unordered_map<Phrase, Tally, Hash> counts;
    Id n = 0, pages = 0, previous = UINT32_MAX, positive = 0;
    for (auto &s : matches) {
      Id cut = s.next - starts[s.row];
      for (Id d = 1; d <= 5 && d + b + c <= cut; d++) {
        if (s.step[d] < 0)
          continue;
        Id h = s.step[d];
        pages += previous != s.row;
        previous = s.row;
        positive += h != 6;
        n++;
        Phrase vote{};
        for (Id j = 0; j < 6; j++) {
          if (j >= h && j < h + w)
            vote[j] = -1 - int(j - h);
          else {
            Id k = j < h ? j : j - w + d;
            vote[j] = text[s.next + k];
            if (!vote[j])
              break;
          }
        }
        auto &item = counts[vote];
        if (!item.count++)
          item.first = {s.row, cut, d, h};
      }
    }
    if (counts.empty())
      throw std::runtime_error("No hidden votes");
    auto best =
        std::max_element(counts.begin(), counts.end(), [](auto &a, auto &b) {
          const auto &x = a.second, &y = b.second;
          if (x.count != y.count)
            return x.count < y.count;
          return x.first > y.first;
        });
    bool tied = std::any_of(counts.begin(), counts.end(), [&](auto &entry) {
      return entry.second.count == best->second.count &&
             entry.first != best->first;
    });
    std::ostringstream out;
    out << n << ' ' << pages << ' ' << positive << ' ' << best->second.count
        << ' ' << tied;
    for (auto x : best->second.first)
      out << ' ' << x;
    for (auto x : best->first) {
      out << ' ' << x;
      if (!x)
        break;
    }
    return out.str();
  }

  void run(std::string stem) const {
    std::ifstream input(stem + ".inputs"),
        positions(stem + ".positions", std::ios::binary),
        answers(stem + ".tsv");
    Id c, n, m, total = 0;
    uint64_t visits = 0;
    while (input >> c >> n >> m) {
      std::vector<Site> sites;
      sites.reserve(n);
      Id last = 0;
      for (Id j = 0; j < n; j++) {
        Id p;
        if (!positions.read(reinterpret_cast<char *>(&p), sizeof(p)) ||
            p <= last)
          throw std::runtime_error("Invalid positions");
        sites.push_back(site(p, c));
        if (j && !std::equal(text.begin() + last + 1 - c,
                             text.begin() + last + 1, text.begin() + p + 1 - c))
          throw std::runtime_error("Different C spellings");
        last = p;
      }
      std::map<std::pair<Id, Id>, std::string> expected;
      for (Id j = 0; j < m; j++) {
        Id b, w;
        if (!(input >> b >> w))
          throw std::runtime_error("Truncated frame");
        std::string skip, answer;
        std::getline(input, skip);
        if (!std::getline(answers, answer))
          throw std::runtime_error("Missing result");
        auto [i, fresh] = expected.try_emplace({b, w});
        if (fresh) {
          ++total;
          visits += n;
          i->second = verify(sites, c, b, w);
        }
        if (answer.substr(answer.find('\t') + 1) != i->second)
          throw std::runtime_error("Different hidden ballot");
      }
    }
    if (!input.eof() || positions.peek() != EOF || answers.peek() != EOF ||
        !total)
      throw std::runtime_error("Incomplete ballot files");
    std::cout << total << " hidden ballots, " << visits << " site visits\n";
  }
};

int main(int argc, char **argv) {
  if (argc != 4)
    throw std::runtime_error("Expected index, metadata and split prefix");
  Replay(argv[1], argv[2]).run(argv[3]);
}
