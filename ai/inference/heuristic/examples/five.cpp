// Verify that 21 adaptive questions suffice for five Entities. See bounds.md.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <unordered_set>
#include <utility>
#include <vector>

using Sheet = std::uint32_t;
using Sheets = std::vector<Sheet>;

// Each shared endpoint gives one binary question on strict inputs.
Sheets all_sheets() {
  std::array<unsigned, 10> endpoints{}, rank{};
  unsigned k = 0;
  for (unsigned a = 0; a < 5; ++a)
    for (unsigned b = a + 1; b < 5; ++b) {
      endpoints[k] = (1u << a) | (1u << b);
      rank[k] = k;
      ++k;
    }
  std::unordered_set<Sheet> unique;
  do {
    Sheet sheet = 0;
    for (int i = 0; i < 10; ++i)
      for (int j = i + 1; j < 10; ++j)
        if (endpoints[i] & endpoints[j])
          sheet = 2 * sheet + (rank[i] < rank[j]);
    unique.insert(sheet);
  } while (std::next_permutation(rank.begin(), rank.end()));
  return {unique.begin(), unique.end()};
}

// Failed states are identified by the questions asked and their answers.
// Every visit starts from the same total budget, so the mask determines depth.
std::unordered_set<std::uint64_t> failed;

bool solve(const Sheets &sheets, unsigned remaining, Sheet asked) {
  // Any nonconstant bit eliminates at least one sheet.
  if (sheets.size() <= remaining + 1)
    return true;
  if (sheets.size() > (1u << remaining))
    return false;
  auto key = (std::uint64_t{asked} << 32) | (asked & sheets.front());
  if (failed.contains(key))
    return false;

  std::array<unsigned, 30> ones{};
  for (Sheet s : sheets)
    for (int i = 0; i < 30; ++i)
      ones[i] += (s >> i) & 1;

  // Try balanced splits first. Neither child can exceed its leaf budget.
  const unsigned size = sheets.size();
  std::vector<std::pair<unsigned, int>> choices;
  for (int i = 0; i < 30; ++i) {
    unsigned larger = std::max(ones[i], size - ones[i]);
    if (larger < size && larger <= (1u << (remaining - 1)))
      choices.emplace_back(larger, i);
  }
  std::sort(choices.begin(), choices.end());
  for (auto [larger, i] : choices) {
    Sheets parts[2];
    for (Sheet s : sheets)
      parts[(s >> i) & 1].push_back(s);
    bool first = ones[i] == larger;
    Sheet next = asked | (1u << i);
    if (solve(parts[first], remaining - 1, next) &&
        solve(parts[!first], remaining - 1, next))
      return true;
  }
  failed.insert(key);
  return false;
}

int main() {
  auto sheets = all_sheets();
  std::cout << sheets.size() << " strict answer sheets\n";
  if (sheets.size() != 542880 || !solve(sheets, 21, 0))
    return 1;
  std::cout << "21 questions suffice\n";
}
