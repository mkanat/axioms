// Exhaust a small vocabulary against direct search at every real starting
// position. Cover unknown Masses, repeats and both meanings of a final
// wildcard.
#include "lookup.hpp"
#include <iostream>
#include <vector>

using prose::Id;
using prose::require;
using prose::Span;
using Words = std::vector<Id>;
constexpr Id any = prose::missing;

Words direct(Span text, Span query, bool allow) {
  Words result;
  for (Id start = 2; start + query.size() <= text.size(); ++start) {
    bool fits = true;
    for (Id j = 0; j < query.size(); ++j) {
      Id x = text[start + j], q = query[j];
      if (q == any) {
        if (!x && (!allow || j + 1 < query.size()))
          fits = false;
      } else if (x != q)
        fits = false;
    }
    if (fits)
      result.push_back(start);
  }
  return result;
}

int main() try {
  const Words text{0, 0, 1, 1, 2, 2, 1, 3, 0, 2, 0, 3,
                   1, 2, 3, 1, 2, 3, 0, 3, 1, 3, 1, 0};
  Words counts{0, 0}, positions;
  for (Id mass = 1; mass <= 3; ++mass) {
    for (Id p = 2; p < text.size(); ++p)
      if (text[p] == mass)
        positions.push_back(p);
    auto key = [&](Id p) {
      return text[p - 1] ? text[p - 1] * 4 + text[p - 2] : 0;
    };
    std::stable_sort(positions.begin() + counts[mass], positions.end(),
                     [&](Id a, Id b) { return key(a) < key(b); });
    counts.push_back(positions.size());
  }
  joint::Lookup db(text, counts, positions);
  std::size_t checks = 0;
  Words pattern;
  auto inspect = [&](bool allow) {
    Words matches;
    auto visits = db.each(
        pattern,
        [&](Id start) {
          matches.push_back(start);
          return true;
        },
        allow);
    auto expected = direct(text, pattern, allow);
    std::sort(matches.begin(), matches.end());
    require(matches == expected && visits == expected.size(),
            "Hit list disagrees");
    require(db.contains(pattern, allow) == !expected.empty(),
            "Existence disagrees");
    require(db.each(
                pattern, [](Id) { return false; }, allow) == !expected.empty(),
            "Early return disagrees");
    ++checks;
  };
  auto generate = [&](auto &self, bool fixed) -> void {
    if (fixed) {
      inspect(false);
      inspect(true);
      pattern.push_back(0);
      inspect(false);
      pattern.pop_back();
    }
    if (pattern.size() == 6)
      return;
    for (Id mass : {1u, 2u, 3u, 4u, any}) {
      pattern.push_back(mass);
      self(self, fixed || mass != any);
      pattern.pop_back();
    }
  };
  generate(generate, false);
  for (const Words &bad :
       {Words{}, Words{any, any}, Words{0}, Words{1, 0, 1}, Words{4, 0, 1}}) {
    bool rejected = false;
    try {
      db.contains(bad);
    } catch (const std::invalid_argument &) {
      rejected = true;
    }
    require(rejected, "Accepted malformed query");
  }
  std::cout << checks << " direct comparisons\n";
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
