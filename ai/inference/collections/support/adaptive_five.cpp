// Exact adaptive bounds for five Entities. Read adaptive_five.md for the proof.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using Bits = std::uint32_t;
using Key = std::uint64_t;
constexpr Bits all = (Bits{1} << 30) - 1;

struct Sheet {
  Bits answers, necessary;
  std::uint16_t disjoint[2];
};
using Sheets = std::vector<Sheet>;

// Label the 10 differences by their two endpoints. Number the 30 individual
// questions first, then the 15 comparisons of disjoint pairs.
int edge[5][5], question[10][10];
void number_questions() {
  int ends[10], k = 0;
  for (int a = 0; a < 5; ++a)
    for (int b = a + 1; b < 5; ++b) {
      ends[k] = (1 << a) | (1 << b);
      edge[a][b] = edge[b][a] = k++;
    }
  k = 0;
  for (bool shared : {true, false})
    for (int i = 0; i < 10; ++i)
      for (int j = i + 1; j < 10; ++j)
        if (bool(ends[i] & ends[j]) == shared)
          question[i][j] = question[j][i] = k++;
}

// Group strict Orderings by their individual answers, recording whether each
// disjoint question can have each answer within the group.
Sheets all_sheets() {
  std::array<int, 10> rank{0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
  std::unordered_map<Bits, Sheet> groups;
  do {
    Key ordering = 0;
    for (int i = 0; i < 10; ++i)
      for (int j = i + 1; j < 10; ++j)
        if (rank[i] < rank[j])
          ordering |= Key{1} << question[i][j];
    Sheet &s = groups[ordering & all];
    s.answers = ordering & all;
    s.disjoint[0] |= (~ordering >> 30) & 0x7fff;
    s.disjoint[1] |= ordering >> 30;
  } while (std::next_permutation(rank.begin(), rank.end()));

  Sheets result;
  for (auto [answers, s] : groups) {
    // If two sheets differ on just one bit, only that individual question
    // can separate them when no disjoint comparison is available.
    for (Bits bit = 1; bit <= all; bit <<= 1)
      if (groups.contains(answers ^ bit))
        s.necessary |= bit;
    result.push_back(s);
  }
  return result;
}

// Images of the 30 questions under each relabeling of the five Entities.
// The high half records which questions are fixed, the low half their values.
Key image[120][30][2];
void relabelings() {
  std::array<int, 5> p{0, 1, 2, 3, 4};
  unsigned id = 0;
  do {
    int renamed[10];
    for (int a = 0; a < 5; ++a)
      for (int b = a + 1; b < 5; ++b)
        renamed[edge[a][b]] = edge[p[a]][p[b]];
    for (int i = 0; i < 10; ++i)
      for (int j = i + 1; j < 10; ++j) {
        int q = question[i][j];
        if (q >= 30)
          continue;
        int a = renamed[i], b = renamed[j];
        Key bit = Key{1} << question[a][b];
        image[id][q][a < b] = (bit << 32) | bit;
        image[id][q][a > b] = bit << 32;
      }
    ++id;
  } while (std::next_permutation(p.begin(), p.end()));
}

Key canonical(Bits fixed, Bits answers) {
  Key best = ~Key{0};
  for (const auto &map : image) {
    Key key = 0;
    for (Bits bits = fixed; bits; bits &= bits - 1) {
      int i = std::countr_zero(bits);
      key |= map[i][(answers >> i) & 1];
    }
    // Reversing the entire Ordering complements every fixed answer.
    best = std::min({best, key, key ^ (key >> 32)});
  }
  return best;
}

// extra = 0 for individual questions only, 1 for one disjoint question still
// available, and 2 through 31 for a previously given disjoint answer.
std::unordered_set<Key> failed[32][22];

bool solve(const Sheets &sheets, unsigned left, unsigned extra) {
  unsigned size = sheets.size();
  if (size <= left + 1)
    return true;
  if (size > (1u << left))
    return false;

  Bits first = sheets.front().answers, varying = 0;
  for (const Sheet &s : sheets)
    varying |= first ^ s.answers;
  Bits fixed = all ^ varying;
  Key key = extra == 0 && left >= 14 ? canonical(fixed, first)
                                     : (Key{fixed} << 32) | (first & fixed);
  auto &cache = failed[extra][left];
  if (left >= 9 && cache.contains(key))
    return false;

  Bits allowed = varying;
  if (extra == 0) {
    for (const Sheet &s : sheets) {
      Bits forced = varying & s.necessary;
      unsigned need = std::popcount(forced);
      if (need > left)
        return false;
      if (need == left)
        allowed &= forced;
      if (!allowed)
        return false;
    }
  }

  unsigned count[2][45] = {};
  for (const Sheet &s : sheets) {
    for (int i = 0; i < 30; ++i)
      count[1][i] += (s.answers >> i) & 1;
    if (extra == 1)
      for (unsigned side : {0u, 1u})
        for (int i = 0; i < 15; ++i)
          count[side][30 + i] += (s.disjoint[side] >> i) & 1;
  }
  struct Split {
    unsigned cost, index;
  };
  std::vector<Split> splits;
  for (unsigned i = 0; i < (extra == 1 ? 45u : 30u); ++i) {
    if (i < 30) {
      if (!(allowed & (1u << i)))
        continue;
      count[0][i] = size - count[1][i];
    }
    unsigned cost = std::max(count[0][i], count[1][i]);
    if (cost <= (1u << (left - 1)) && cost < size)
      splits.push_back({cost, i});
  }
  std::sort(splits.begin(), splits.end(),
            [](Split a, Split b) { return a.cost < b.cost; });
  for (auto [cost, i] : splits) {
    Sheets child[2];
    for (unsigned side : {0u, 1u})
      child[side].reserve(count[side][i]);
    for (const Sheet &s : sheets) {
      if (i < 30)
        child[(s.answers >> i) & 1].push_back(s);
      else
        for (unsigned side : {0u, 1u})
          if ((s.disjoint[side] >> (i - 30)) & 1)
            child[side].push_back(s);
    }
    auto works = [&](unsigned side) {
      unsigned next = i < 30 ? extra : 2 + 2 * (i - 30) + side;
      return solve(child[side], left - 1, next);
    };
    unsigned larger = count[1][i] == cost;
    if (works(larger) && works(1 - larger))
      return true;
  }
  if (left >= 9)
    cache.insert(key);
  return false;
}

int main() {
  number_questions();
  relabelings();
  auto sheets = all_sheets();
  std::cout << sheets.size() << " strict individual sheets" << std::endl;
  if (sheets.size() != 542880 || solve(sheets, 20, 0))
    return 1;
  std::cout << "20 individual questions fail" << std::endl;
  if (!solve(sheets, 21, 0))
    return 1;
  std::cout << "21 individual questions suffice" << std::endl;
  if (!solve(sheets, 20, 1))
    return 1;
  std::cout << "20 suffice with one disjoint comparison allowed" << std::endl;
}
