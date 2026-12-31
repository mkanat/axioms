// Read the training Masses in their original order. Bit k records an exact
// forward displacement k. Bit zero records presence, including a lone site.
// Read no vocabulary, frequencies, starts or posting lists.
#include "../../../position.hpp"
#include <iostream>
#include <sstream>
#include <unordered_map>
#include <vector>

namespace {
using namespace prose;
using Triple = std::array<Id, 3>;
struct Hash {
  size_t operator()(Triple t) const {
    return (uint64_t(t[0]) * 65537 + t[1]) * 1000003 + t[2];
  }
};
Triple three(Span s) { return {s[0], s[1], s[2]}; }

struct Question {
  std::vector<Id> sequence;
  bool literal{};
};

struct Six {
  Id offsets{};
  std::vector<size_t> indices;
};
struct First {
  Id offsets{};
  std::unordered_map<Triple, Six, Hash> whole;
};

// The search stays strictly inside a single paragraph, overlaps included.
Id observed(Span from, size_t width) {
  Id shifts = 1;
  for (size_t h = 1; h <= 31 && h + width <= from.size(); ++h)
    if (from[h] == from.front() &&
        std::equal(from.begin() + 1, from.begin() + width,
                   from.begin() + h + 1))
      shifts |= Id{1} << h;
  return shifts;
}

class Scan {
  // Reject absent triples cheaply. Collisions trigger a full comparison.
  static constexpr size_t slots = 1 << 20;
  std::vector<unsigned char> maybe = std::vector<unsigned char>(slots);
  std::unordered_map<Triple, First, Hash> queries;
  std::vector<Question> wanted;
  static size_t bucket(Triple key) { return Hash{}(key) % slots; }

  void add(std::vector<Id> words) {
    auto n = words.size();
    require(n >= 7 && n <= 36 &&
                std::equal(words.begin(), words.begin() + 6, words.end() - 6),
            "Bad repetition");
    auto a = three(words), b = three(Span(words).subspan(3));
    maybe[bucket(a)] = maybe[bucket(b)] = 1;
    queries.try_emplace(b);
    queries[a].whole[b].indices.push_back(wanted.size());
    wanted.push_back({std::move(words)});
  }

  void update(First &f, Span tail) {
    f.offsets |= observed(tail, 3);
    if (tail.size() < 6 || f.whole.empty())
      return;
    auto i = f.whole.find(three(tail.subspan(3)));
    if (i == f.whole.end())
      return;
    auto &s = i->second;
    Id hits = observed(tail, 6);
    s.offsets |= hits;
    if (hits == 1)
      return;
    for (size_t k : s.indices) {
      auto &q = wanted[k];
      auto n = q.sequence.size();
      if (!q.literal && (hits & (Id{1} << (n - 6))) &&
          std::ranges::equal(tail.first(n), q.sequence))
        q.literal = true;
    }
  }

public:
  Scan() {
    std::string line;
    while (std::getline(std::cin, line)) {
      std::istringstream in(line);
      std::vector<Id> words;
      Id t;
      while (in >> t) {
        require(t > 0, "End in repetition");
        words.push_back(t);
      }
      require(in.eof(), "Bad input");
      add(std::move(words));
    }
  }
  void read(Span data) {
    require(data.size() >= 2 && !data.front() && !data[1] && !data.back(),
            "End markers");
    for (size_t i = 2; i < data.size();) {
      size_t end = i;
      while (data[end])
        ++end;
      for (; i + 2 < end; ++i) {
        auto tail = data.subspan(i, end - i);
        Triple a = three(tail);
        if (!maybe[bucket(a)])
          continue;
        auto f = queries.find(a);
        if (f != queries.end())
          update(f->second, tail);
      }
      i = end + 1;
    }
  }

  void output() const {
    for (auto &q : wanted) {
      auto a = three(q.sequence), b = three(Span(q.sequence).subspan(3));
      auto &u = queries.at(a), &v = queries.at(b);
      std::cout << u.whole.at(b).offsets << ' ' << u.offsets << ' ' << v.offsets
                << ' ' << q.literal << '\n';
    }
  }
};
} // namespace

int main(int argc, char **argv) try {
  require(argc == 2, "Usage: shifts training-text");
  Scan scan;
  File<Id> data(argv[1]);
  scan.read(data.view());
  scan.output();
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
