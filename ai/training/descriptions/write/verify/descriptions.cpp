// Independent counts from the two paired rows in original order. Physical
// offsets in the result allow Python to check each remainder including End.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <span>
#include <sstream>
#include <stdexcept>
#include <sys/mman.h>
#include <unistd.h>
#include <unordered_map>
#include <vector>

namespace {
using U = uint32_t;
using Vector = std::vector<U>;
using Words = std::span<const U>;
using Path = std::filesystem::path;
void check(bool yes, const char *why) {
  if (!yes)
    throw std::runtime_error(why);
}

class File {
  const void *base;
  size_t n;

public:
  explicit File(const Path &p) : n(std::filesystem::file_size(p)) {
    check(n > 0 && n % 4 == 0 && n / 4 < UINT32_MAX, "Unexpected file size");
    int fd = open(p.c_str(), O_RDONLY);
    check(fd >= 0, "Cannot open training input");
    base = mmap(nullptr, n, PROT_READ, MAP_PRIVATE, fd, 0);
    close(fd);
    check(base != MAP_FAILED, "Failed mapping");
  }
  ~File() { munmap(const_cast<void *>(base), n); }
  File(const File &) = delete;
  File &operator=(const File &) = delete;
  Words words() const { return Words(static_cast<const U *>(base), n / 4); }
};
Words until_end(Words t, U p) {
  auto k = std::ranges::find(t.subspan(p), 0);
  return t.subspan(p).first(k - t.subspan(p).begin());
}

struct Hash {
  size_t operator()(Words values) const {
    size_t h = values.size();
    for (auto w : values)
      h = h * 1000003 + w;
    return h;
  }
};
struct Equal {
  bool operator()(Words a, Words b) const { return std::ranges::equal(a, b); }
};
template <class V> using Table = std::unordered_map<Words, V, Hash, Equal>;
struct Count {
  U total = 0;
  U first = 0;
  void note(U pos) {
    if (!total++)
      first = pos;
  }
  bool wins(const Count &other) const {
    return total > other.total || (total == other.total && first < other.first);
  }
};

struct Request {
  U id, cut;
  Vector given;
};

struct Item {
  Vector marks;
  U whole = 0, column = 0, n = 0, batch = UINT32_MAX;
  bool active = false;
  void decide(Words text) {
    if (whole || marks.empty())
      return;
    Count best;
    {
      Table<Count> votes;
      for (auto p : marks)
        votes[until_end(text, p)].note(p);
      for (auto &[_, s] : votes)
        if (s.wins(best))
          best = s;
    }
    whole = best.first;
    for (U k = 0; marks.size() > 1; ++k) {
      std::unordered_map<U, Count> votes;
      for (auto p : marks)
        votes[text[p + k]].note(p);
      U choice = 0;
      Count lead;
      for (auto &[w, vote] : votes)
        if (vote.wins(lead)) {
          choice = w;
          lead = vote;
        }
      std::erase_if(marks, [&](U p) { return text[p + k] != choice; });
      if (!choice)
        break;
    }
    column = marks.front();
    marks.resize(1);
  }
};

void profile(const Path &root, const std::vector<Request> &requests,
             Words shorts, Words starts) {
  File f(root / "source" / "text"), g(root / "source" / "starts"),
      h(root / "observed"), k(root / "frequency");
  auto text = f.words(), src = g.words(), expected = h.words(),
       frequency = k.words();
  check(src.size() == starts.size() && starts.size() == frequency.size() + 1,
        "Row count");
  check(text[0] == 0 && text[1] == 0 && shorts[0] == 0 && shorts[1] == 0 &&
            text.back() == 0 && shorts.back() == 0,
        "Boundary");
  Vector observations(expected.size());
  Vector left, right;
  U a = 2, b = 2;
  Table<Count> names;
  size_t longest = 0;
  for (U r = 0; r < frequency.size(); ++r) {
    check(src[r] == a && starts[r] == b && a < text.size() && b < shorts.size(),
          "Bad start");
    auto x = until_end(text, a), y = until_end(shorts, b);
    check(x.empty() == y.empty(), "Missing side");
    a += x.size() + 1;
    b += y.size() + 1;
    if (y.empty())
      continue;
    names[y].note(r);
    longest = std::max(longest, y.size());
    left.assign(x.begin(), x.end());
    right.assign(y.begin(), y.end());
    auto compact = [](Vector &v) {
      std::ranges::sort(v);
      v.erase(std::unique(v.begin(), v.end()), v.end());
    };
    compact(left);
    compact(right);
    for (U w : left)
      ++observations.at(size_t(w) * 3);
    for (U w : right) {
      ++observations.at(size_t(w) * 3 + 1);
      observations.at(size_t(w) * 3 + 2) += std::ranges::binary_search(left, w);
    }
  }
  check(src.back() == a && a == text.size() && starts.back() == b &&
            b == shorts.size(),
        "Final start");
  check(std::ranges::equal(observations, expected), "Different joint counts");
  for (U r = 0; r < frequency.size(); ++r) {
    auto y = until_end(shorts, starts[r]);
    check((y.empty() ? 0 : names.at(y).total) == frequency[r],
          "Different repetition count");
  }
  for (auto &q : requests)
    if (!q.cut) {
      Words line = q.given;
      for (U i = 0; i < line.size(); ++i) {
        for (U len = 1; len <= longest && i + len <= line.size(); ++len) {
          auto hit = names.find(line.subspan(i, len));
          if (hit == names.end())
            continue;
          auto [n, r] = hit->second;
          std::cout << q.id << " present " << i << " " << len << " " << n << " "
                    << r << "\n";
        }
      }
    }
  std::cerr << frequency.size() << " complete or empty article pairs, "
            << observations.size() / 3 << " vocabulary counts, " << names.size()
            << " different descriptions\n";
}

// All requested descriptions share the same fixed observations. Re-scan
// those observations in bounded groups, keeping physical order for the ties.
template <class Visit>
void at_positions(Table<Item> &wanted, Words text, Words starts, U limit,
                  bool initial, Visit visit) {
  if (wanted.empty())
    return;
  for (U p : starts) {
    if (p == text.size() || !text[p])
      continue;
    auto row = until_end(text, p);
    for (U i = 0; i < (initial ? 1 : row.size()); ++i) {
      for (U k = initial ? 0 : 1; k <= limit && i + k <= row.size(); ++k) {
        auto pos = wanted.find(row.subspan(i, k));
        if (pos != wanted.end())
          visit(pos->second, p + i + k);
        else if (initial)
          break;
      }
    }
  }
}

void count(Table<Item> &wanted, Words text, Words starts, U limit,
           bool initial) {
  at_positions(wanted, text, starts, limit, initial,
               [](Item &item, U) { ++item.n; });
}

void issue(Table<Item> &wanted, Words text, Words starts, U limit,
           bool initial) {
  constexpr U bound = 20'000'000;
  U batch = 0, size = 0;
  for (auto &[_, item] : wanted) {
    if (!item.active || !item.n)
      continue;
    if (size + item.n > bound) {
      ++batch;
      size = 0;
    }
    item.batch = batch;
    size += item.n;
  }
  for (U b = 0; b <= batch; ++b) {
    for (auto &[_, s] : wanted)
      if (s.batch == b)
        s.marks.reserve(s.n);
    at_positions(wanted, text, starts, limit, initial, [&](Item &item, U p) {
      if (item.batch == b)
        item.marks.push_back(p);
    });
    for (auto &[_, s] : wanted)
      if (s.batch == b) {
        check(s.marks.size() == s.n, "Incorrect group size");
        s.decide(text);
        Vector().swap(s.marks);
      }
  }
}

void literal(const std::vector<Request> &requests, Words text, Words starts) {
  Table<Item> initial, fallback;
  initial.try_emplace(Words{}).first->second.active = true;
  U maximum = 0;
  for (auto &q : requests) {
    maximum = std::max(maximum, q.cut);
    for (U k = 1; k <= q.cut; ++k) {
      auto &entry = initial.try_emplace(Words(q.given).first(k)).first->second;
      entry.active |= k == q.cut;
    }
  }
  count(initial, text, starts, maximum, true);
  issue(initial, text, starts, maximum, true);
  for (auto &q : requests)
    if (q.cut && !initial.at(q.given).n)
      for (U i = 0; i < q.cut; ++i)
        fallback.try_emplace(Words(q.given).subspan(i));
  count(fallback, text, starts, maximum, false);
  std::vector<Item *> results;
  for (auto &q : requests) {
    Words w = q.cut ? Words(q.given) : Words{};
    auto *use = &initial.at(w);
    for (U j = 0; j < w.size() && !use->n; ++j)
      use = &fallback.at(w.subspan(j));
    use->active = true;
    results.push_back(use);
  }
  issue(fallback, text, starts, maximum, false);
  for (size_t j = 0; j < requests.size(); ++j) {
    auto &q = requests[j];
    auto *out = results[j];
    check(!out->n || (out->whole && out->column), "Missing result");
    std::cout << q.id << " " << q.cut << " " << out->whole << " " << out->column
              << "\n";
  }
}
} // namespace

int main(int argc, char **argv) try {
  static_assert(std::endian::native == std::endian::little);
  check(argc == 2, "Expected index path");
  Path base = argv[1];
  std::string line;
  std::vector<Request> requests;
  while (std::getline(std::cin, line)) {
    requests.emplace_back();
    auto &q = requests.back();
    std::istringstream in(line);
    U w;
    check(bool(in >> q.id >> q.cut), "Missing request numbers");
    while (in >> w)
      q.given.push_back(w);
    check(in.eof() && (q.cut == 0 || q.cut == q.given.size()),
          "Malformed request");
  }
  File t(base / "short" / "text"), s(base / "short" / "starts");
  profile(base, requests, t.words(), s.words());
  literal(requests, t.words(), s.words());
} catch (const std::exception &e) {
  std::cerr << e.what() << "\n";
  return 1;
}
