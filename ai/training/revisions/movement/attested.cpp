// Search for every emitted old and new interval, including optional Start and
// End positions. Read the case-folded training stream once in order.
#include "../../prose/position.hpp"
#include <iostream>
#include <sstream>
#include <unordered_map>
#include <vector>

namespace {
using namespace prose;
using Phrase = std::vector<Id>;
struct Need {
  Id line, offset;
};
struct Bucket {
  std::vector<Need> entries;
  bool forward;
};
struct Probe {
  // A search always checks the complete string. Only the order of the probes
  // depends on which adjacent pair is used as the starting position.
  std::unordered_map<std::uint64_t, Bucket> pending;
  std::vector<Id> forward, backward, found;
  std::vector<Phrase> queries;

  static std::uint64_t key(Id a, Id b) { return (std::uint64_t(a) << 32) | b; }

  Probe(const Path &source, const Path &requests) {
    std::unordered_map<std::string, Id> names;
    std::vector<Id> actual{0};
    std::ifstream phrases(requests);
    std::string line, w;
    while (std::getline(phrases, line)) {
      std::istringstream in(line);
      Phrase query;
      while (in >> w) {
        if (w == "_Start" || w == "_End") {
          query.push_back(0);
          continue;
        }
        auto [it, inserted] = names.try_emplace(w, actual.size());
        if (inserted)
          actual.push_back(missing);
        query.push_back(it->second);
      }
      require(query.size() >= 2 &&
                  std::ranges::any_of(query, [](Id x) { return x != 0; }),
              "Expected at least one adjacent pair and a word");
      for (Id i = 1; i + 1 < query.size(); ++i)
        require(query[i], "Internal boundary");
      queries.push_back(std::move(query));
    }
    require(phrases.eof() && queries.size() < missing, "Invalid phrases");
    std::ifstream words(source / "words");
    Id n = 0;
    while (std::getline(words, line)) {
      if (auto p = names.find(line); p != names.end())
        actual[p->second] = n;
      ++n;
    }
    File<Id> counts(source / "counts");
    require(words.eof() && n + 1 == counts.size(), "Inconsistent vocabulary");
    forward.resize(n);
    backward.resize(n);
    found.resize(queries.size());
    auto freq = [&](Id v) { return v ? counts[v + 1] - counts[v] : missing; };
    for (Id i = 0; i < queries.size(); ++i) {
      auto &q = queries[i];
      for (auto &v : q)
        v = actual.at(v);
      if (std::ranges::find(q, missing) != q.end())
        continue;
      Id k = 0;
      auto cost = [&](Id j) {
        Id a = freq(q[j]), b = freq(q[j + 1]);
        return std::pair{std::min(a, b), std::max(a, b)};
      };
      for (Id j = 1; j + 1 < q.size(); ++j)
        if (cost(j) < cost(k))
          k = j;
      Id a = q[k], b = q[k + 1];
      auto &bucket = pending[key(a, b)];
      bucket.entries.push_back({i, k});
      bucket.forward = freq(a) <= freq(b);
      if (bucket.forward)
        ++forward[a];
      else
        ++backward[b];
    }
  }

  void test(Span data, Id i, Id &remain, bool direction) {
    auto it = pending.find(key(data[i], data[i + 1]));
    if (it == pending.end() || it->second.forward != direction)
      return;
    auto &entries = it->second.entries;
    for (size_t j = 0; j < entries.size();) {
      auto [id, k] = entries[j];
      auto &q = queries[id];
      if (i > k && i - k + q.size() <= data.size() &&
          std::ranges::equal(q, data.subspan(i - k, q.size()))) {
        found[id] = i - k;
        entries[j] = entries.back();
        entries.pop_back();
        if (!remain)
          throw std::logic_error("Too many matches");
        --remain;
      } else
        ++j;
    }
    if (entries.empty())
      pending.erase(it);
  }

  void scan(const Path &source) {
    File<Id> text(source / "text");
    Span data = text.view();
    require(data.size() >= 2 && data.size() < missing && !data[0] && !data[1],
            "Invalid training text");
    madvise(const_cast<Id *>(data.data()), data.size_bytes(), MADV_SEQUENTIAL);
    for (Id i = 1; i < data.size(); ++i) {
      Id w = data[i];
      if (w >= forward.size())
        throw std::runtime_error("Invalid position");
      if (forward[w] && i + 1 < data.size())
        test(data, i, forward[w], true);
      if (backward[w])
        test(data, i - 1, backward[w], false);
    }
    for (Id at : found)
      std::cout << at << '\n';
    std::cout.flush();
    require(bool(std::cout), "Incomplete output");
  }
};
} // namespace

int main(int argc, char **argv) try {
  std::ios::sync_with_stdio(false);
  prose::require(argc == 3, "Expected INDEX PHRASES");
  Probe probe(argv[1], argv[2]);
  probe.scan(argv[1]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
