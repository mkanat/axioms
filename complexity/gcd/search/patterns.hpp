#pragma once
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <random>
#include <string>
#include <utility>
#include <vector>

// Paired 64-bit workloads for geometric and native GCD. Changing the
// longer arm by two preserves both parities. Keep both pairs coprime.
namespace gcd_patterns {
using Word = std::uint64_t;
using Data = std::vector<std::pair<Word, Word>>;
template <typename Visit> void workloads(Visit visit) {
  std::mt19937_64 rng(0x803f5);
  for (std::string pattern : {"4", "34", "3", "23", "2"}) {
    Data repeated, nearby;
    while (repeated.size() < 65536) {
      Word x = 1 + rng() % 4095, y = 1 + rng() % 4095;
      if (x > y)
        std::swap(x, y);
      if (x + y < 2048 || x + y > 4095 || std::gcd(x, y) != 1)
        continue;
      for (;;) {
        Word a = x, b = y;
        bool fits = true;
        for (char level : pattern) {
          Word factor = (Word(1) << (level - '0')) + 1;
          Word total = a + b;
          if (total > (~Word(0) - 2 - a) / factor) {
            fits = false;
            break;
          }
          b = (factor - 1) * total + a;
          a = total;
        }
        if (!fits)
          break;
        x = a;
        y = b;
      }
      if (std::gcd(x, y + 2) != 1)
        continue;
      bool flip = rng() & 1;
      repeated.emplace_back(flip ? y : x, flip ? x : y);
      nearby.emplace_back(flip ? y + 2 : x, flip ? x : y + 2);
    }
    visit("repeat" + pattern, repeated);
    visit("nearby" + pattern, nearby);
  }
}
} // namespace gcd_patterns
