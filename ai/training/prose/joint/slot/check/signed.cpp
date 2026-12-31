// Check the offered Mass against each of the original interior positions.
// No evaluation file is needed. The original donor contains the whole Q.
#include "../../../overlap/lookup.hpp"
#include "../slot.hpp"
#include <iostream>
#include <unordered_map>

namespace {
using namespace prose;
using Key = std::array<Id, 3>;

struct Hash {
  size_t operator()(Key key) const {
    uint64_t v = key[0];
    for (auto n : {key[1], key[2]})
      v = v * 11400714819323198485ULL + n;
    return v ^ (v >> 28);
  }
};

class Evidence {
  Span text;
  joint::Lookup lookup;
  std::unordered_map<Key, bool, Hash> known;

  bool find(Id a, Id b, Id d) const {
    std::array<Id, slot::upper> pattern;
    pattern.fill(missing);
    pattern[0] = a;
    pattern[d] = b;
    auto request = Span(pattern).first(d + 1);
    if (d > 1) {
      // Common words can have millions of postings sorted by the preceding
      // two Masses. Try widely spaced sites, then exhaust every unresolved
      // list.
      auto [sites, offset] = lookup.project(request);
      if (sites.size() >= 16384) {
        for (size_t j = 0; j < sites.size(); j += sites.size() / 4096) {
          if (sites[j] < offset + 2)
            continue;
          auto p = sites[j] - offset;
          if (p + d < text.size() && text[p] == a && text[p + d] == b &&
              std::ranges::all_of(
                  text.subspan(p, d + 1), [](Id x) { return x != 0; }))
            return true;
        }
      }
    }
    return lookup.contains(request);
  }

  bool pair(Id a, Id b, Id d) {
    if (known.size() >= 500000)
      known.clear();
    auto [it, added] = known.try_emplace({a, b, d});
    if (added)
      it->second = find(a, b, d);
    return it->second;
  }

public:
  Evidence(Span words, Span counts, Span positions)
      : text(words), lookup(words, counts, positions) {}

  Id mask(Span q, Id f) {
    if (!f)
      return 0;
    if (q.empty() || q.size() >= slot::upper)
      throw std::invalid_argument("Invalid intervening width");
    Id n = q.size(), bits = 0;
    for (Id h = 1; h <= n; ++h) {
      auto u = q[n - h];
      Id alternate = h == 1 ? 1 : n + 2 - h;
      bits |= Id(pair(u, f, h)) << (h - 1);
      bits |= Id(pair(f, u, h)) << (4 + h - 1);
      bits |= Id(pair(u, f, alternate)) << (8 + h - 1);
    }
    std::array<Id, slot::upper> words{};
    std::ranges::copy(q, words.begin());
    words[n] = f;
    auto sequence = Span(words).first(n + 1);
    if (lookup.contains(sequence)) {
      require((bits & ((1u << n) - 1)) == (1u << n) - 1,
              "A continuous ending must satisfy every position");
      bits |= 1u << 12;
    }
    if (n >= 2 && lookup.contains(sequence.last(3))) {
      require((bits & 3) == 3, "Final two separate positions missing");
      bits |= 1u << 13;
    }
    return bits;
  }
};

void run(const Path &index, const Path &frames, const Path &out) {
  File<Id> words(index / "text"), counts(index / "counts"),
      positions(index / "positions");
  Evidence test(words.view(), counts.view(), positions.view());
  File<slot::Frame> observations(frames);
  Binary stream(out);
  Id cases = 0;
  for (auto &r : observations.view()) {
    auto x = r.methods[slot::exact].f;
    auto y = r.methods[slot::other].f;
    if (!x && !y)
      continue;
    auto all = r.methods[slot::every].f;
    require(r.d >= 2 && r.d <= slot::upper && (!x || all),
            "Missing position or comparison");
    auto q = words.view().subspan(r.donor + 2 - r.d, r.d - 1);
    require(words[r.donor + 1] == r.z &&
                std::ranges::all_of(q, [](Id u) { return u != 0; }),
            "Missing training donor");
    stream.add(std::array<Id, 4>{r.i, test.mask(q, x),
                                 test.mask(q, x ? all : 0), test.mask(q, y)});
    ++cases;
  }
  stream.close();
  std::cout << cases << " openings with at least one proposal\n";
}
} // namespace

int main(int argc, char **argv) try {
  prose::require(argc == 4, "Expected training index, observations and output");
  run(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
