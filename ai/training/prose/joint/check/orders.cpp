// Enumerate distinct arrangements of up to six free Masses, keeping both
// the last visible Mass and the chosen earlier origin at their original sites.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>

namespace {
using Id = uint32_t;
using Path = std::filesystem::path;
using Opening = std::array<Id, 8>; // nearest first, zero-padded
struct Request {
  Id n, width, d, size;
  Opening q;
};
struct Excerpt {
  Id offset;
  std::array<Id, 21> text;
};
struct Observation {
  Id address, mass, group;
  Opening q;
};
struct Record {
  Id n, flags, y = 0, site = 0, votes = 0, total = 0, rank = 0, tie = 0,
               alternatives = 0;
};
static_assert(sizeof(Request) == 48 && sizeof(Excerpt) == 88 &&
              sizeof(Record) == 36);
static_assert(std::endian::native == std::endian::little);

void check(bool ok) {
  if (!ok)
    throw std::runtime_error("Unexpected ordering input or placement");
}

template <class T> std::vector<T> read(Path file) {
  size_t bytes = std::filesystem::file_size(file);
  check(!(bytes % sizeof(T)));
  std::vector<T> rows(bytes / sizeof(T));
  std::ifstream f(file, std::ios::binary);
  check(bool(f.read(reinterpret_cast<char *>(rows.data()), bytes)));
  return rows;
}

using Index = std::unordered_map<Id, std::vector<Id>>;
struct Counts {
  Id n = 0, first = 0;
};

class Comparison {
  const Request &r;
  const std::vector<Id> &freq;
  std::vector<Observation> sites;
  std::vector<Id> kept, words;
  std::vector<Counts> totals;

  // Priority is the number of agreeing positions beyond X, then the number
  // of successive agreements immediately before the answer up to X.
  Id strength(const Opening &a, const Opening &b) const {
    Id matched = 0, run = 0;
    for (Id i = 0; i < r.size; ++i) {
      if (i + 1 == r.d || a[i] != b[i])
        continue;
      ++matched;
      if (run == i)
        ++run;
    }
    return matched * 8 + run;
  }

  // Requiring W+1 fixed positions also preserves the point at which no
  // training row can extend the visible continuous ending. Check X again.
  bool same(const Opening &a) const {
    if (!std::equal(a.begin(), a.begin() + r.width + 1, r.q.begin()))
      return false;
    Id best = 2049, d = 0;
    for (Id i = r.width + 1; i < r.size; ++i) {
      Id n = a[i] < freq.size() ? freq[a[i]] : 0;
      if (n && n < best) {
        best = n;
        d = i + 1;
      }
    }
    return d == r.d;
  }

  Record evaluate(const Opening &q, Id flags) {
    Record rec{r.n, flags};
    kept.clear();
    for (Id i = 0; i < sites.size(); ++i) {
      Id strength_here = strength(q, sites[i].q);
      if (!strength_here || strength_here < rec.rank)
        continue;
      if (strength_here > rec.rank) {
        kept.clear();
        rec.rank = strength_here;
      }
      kept.push_back(i);
    }
    rec.total = kept.size();
    words.clear();
    for (Id i : kept) {
      Id category = sites[i].group;
      auto &count = totals[category];
      if (!count.n) {
        words.push_back(category);
        count.first = i;
      }
      ++count.n;
    }
    rec.alternatives = words.size();
    for (Id category : words) {
      auto &count = totals[category];
      if (count.n > rec.votes) {
        rec.votes = count.n;
        rec.site = sites[count.first].address;
        rec.y = sites[count.first].mass;
        rec.tie = 0;
      } else if (count.n == rec.votes)
        rec.tie = 1;
      count.n = 0;
    }
    return rec;
  }

public:
  Comparison(const Request &request, const std::vector<Excerpt> &data,
             const std::vector<Id> &indices, const std::vector<Id> &frequency)
      : r(request), freq(frequency) {
    check(r.width + 2 <= r.d && r.d <= r.size && r.size <= 8);
    Id x = r.q[r.d - 1], step = 7 + r.d;
    check(freq.at(x) == indices.size() && same(r.q));
    std::unordered_map<Id, Id> groups;
    for (Id k : indices) {
      const auto &row = data[k];
      check(row.text[7] == x);
      auto &line = row.text;
      if (std::find(line.begin() + 7, line.begin() + step, 0) !=
          line.begin() + step)
        continue;
      auto category =
          groups.try_emplace(line[step], Id(groups.size())).first->second;
      Observation site{row.offset + r.d, line[step], category, {}};
      for (Id i = 0; i < r.size && line[step - i - 1]; ++i)
        site.q[i] = line[step - i - 1];
      check(sites.empty() || site.address > sites.back().address);
      sites.push_back(site);
    }
    totals.resize(groups.size());
  }

  void write(std::ofstream &f) {
    std::vector<Id> free;
    for (Id j = 1; j < r.size; ++j)
      if (j + 1 != r.d)
        free.push_back(r.q[j]);
    auto materialize = [&](const auto &permutation) {
      Opening q = r.q;
      Id at = 0;
      for (Id j = 1; j < r.size; ++j)
        if (j + 1 != r.d)
          q[j] = permutation[at++];
      return q;
    };
    std::reverse(free.begin(), free.end());
    auto reverse = materialize(free);
    std::sort(free.begin(), free.end());
    do {
      auto q = materialize(free);
      Id flags = (q == r.q) + 2 * (q == reverse) + 4 * same(q);
      auto record = evaluate(q, flags);
      f.write(reinterpret_cast<const char *>(&record), sizeof(record));
    } while (std::next_permutation(free.begin(), free.end()));
  }
};
} // namespace

int main(int argc, char **argv) try {
  check(argc == 2);
  Path path = argv[1];
  auto requests = read<Request>(path / "changed_sample");
  auto contexts = read<Excerpt>(path / "contexts");
  auto frequency = read<Id>(path / "frequency");
  Index index;
  for (Id k = 0; k < contexts.size(); ++k)
    index[contexts[k].text[7]].push_back(k);
  std::ofstream f(path / "orders", std::ios::binary);
  for (const auto &q : requests)
    Comparison(q, contexts, index.at(q.q.at(q.d - 1)), frequency).write(f);
  f.close();
  check(bool(f));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
