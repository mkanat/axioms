// Random access to a packed four-bit sequence through block palettes.
// The input is frozen before fitting the palettes. All learned state
// needed for lookup lives in the byte vector returned by encode().
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <iterator>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

using Bytes = std::vector<uint8_t>;
using Clock = std::chrono::steady_clock;
using U = uint32_t;
constexpr U Header = 10;
constexpr U Dictionary = 16 * 16;
constexpr U Start = Header + Dictionary;

template <typename T> T load(const uint8_t *data) {
  T value;
  std::memcpy(&value, data, sizeof(value));
  return value;
}
static_assert(std::endian::native == std::endian::little);
U plain(const Bytes &data, U i) {
  return (data[Header + i / 2] >> ((i % 2) * 4)) & 15;
}

// A histogram sums to at most the group count, also during the
// subset transform. The transform counts groups fitting each palette.
std::array<U, 16> fit(const std::vector<U> &sets) {
  constexpr U limit = 65536;
  std::vector<U> freq(limit), score(limit);
  for (auto s : sets)
    freq[s]++;
  std::array<U, 16> chosen{};
  for (U w = 0; w <= 4; w++) {
    for (U tag = 0; tag < 16; tag++) {
      if (U(std::popcount(tag)) != w)
        continue;
      score = freq;
      for (U bit = 1; bit < limit; bit *= 2)
        for (U base = 0; base < limit; base += 2 * bit)
          for (U j = base; j < base + bit; j++)
            score[j + bit] += score[j];
      U best = (1u << (1u << w)) - 1;
      for (U p = 1; p < limit; p++)
        if (U(std::popcount(p)) == (1u << w) && score[p] > score[best])
          best = p;
      chosen[tag] = best;
      for (U p = 0; p < limit; p++)
        if (!(p & ~best))
          freq[p] = 0;
    }
  }
  return chosen;
}

// One 64-bit word of selectors and one byte offset for 16 groups.
// Two final zero bytes allow a read even for a last zero-width group.
template <U G> Bytes encode(const Bytes &raw, U n) {
  static_assert(G % 8 == 0);
  U groups = (n + G - 1) / G;
  std::vector<U> sets(groups);
  for (U i = 0; i < n; i++)
    sets[i / G] |= 1u << plain(raw, i);
  auto masks = fit(sets);
  std::array<U, 65536> tags{};
  Bytes data(Start + 12 * ((groups + 15) / 16));
  std::copy_n(raw.begin(), Header, data.begin());
  data[1] = 'P';
  data[2] = G;
  data[3] = 1;
  U code[16][16]{};
  for (U tag = 0; tag < 16; tag++) {
    U t = 0;
    for (U rank = 0; rank < 16; rank++)
      if (masks[tag] & (1u << rank)) {
        data[Header + 16 * tag + t] = rank;
        code[tag][rank] = t++;
      }
  }
  for (U p = 1; p < 65536; p++) {
    U best = 15;
    for (U tag = 0; tag < 15; tag++)
      if (!(p & ~masks[tag]) && std::popcount(tag) < std::popcount(best))
        best = tag;
    tags[p] = best;
  }
  for (U g = 0; g < groups; g++) {
    U slot = Start + 12 * (g / 16);
    if (g % 16 == 0) {
      U offset = data.size();
      std::memcpy(data.data() + slot + 8, &offset, 4);
    }
    U tag = tags[sets[g]], w = std::popcount(tag);
    data[slot + (g % 16) / 2] |= tag << ((g % 2) * 4);
    if (!w)
      continue;
    U acc = 0, count = 0;
    for (U i = g * G; i < (g + 1) * G; i++) {
      U val = i < n ? code[tag][plain(raw, i)] : 0;
      acc |= val << count;
      count += w;
      if (count >= 8) {
        data.push_back(acc & 255);
        count -= 8;
        acc >>= 8;
      }
    }
  }
  data.push_back(0);
  data.push_back(0);
  return data;
}

template <U G> U read(const Bytes &data, U i) {
  U g = i / G;
  const auto *directory = data.data() + Start + 12 * (g / 16);
  auto selectors = load<uint64_t>(directory);
  U bit = (g % 16) * 4;
  U tag = (selectors >> bit) & 15;
  U width = std::popcount(tag);
  U earlier = std::popcount(selectors & ((uint64_t(1) << bit) - 1));
  U offset = load<U>(directory + 8) + (G / 8) * earlier;
  U position = (i % G) * width;
  U word = load<uint16_t>(data.data() + offset + position / 8);
  U local = (word >> (position % 8)) & ((1u << width) - 1);
  return data[Header + 16 * tag + local];
}

using Read = U (*)(const Bytes &, U);
template <Read f>
void run(const Bytes &data, const std::vector<U> &idx, Bytes &out) {
  for (U i = 0; i < idx.size(); i++)
    out[i] = f(data, idx[i]);
}
struct Strategy {
  std::string name;
  Bytes data;
  Read lookup;
  decltype(&run<plain>) batch;
};

void test(const char *path, const char *name, bool prewarm) {
  std::ifstream f(path, std::ios::binary);
  Bytes raw{std::istreambuf_iterator<char>(f), {}};
  if (raw.size() < Header || std::memcmp(raw.data(), "SR01", 4) || raw[9] != 4)
    throw std::runtime_error("Unexpected input");
  uint64_t words = load<U>(raw.data() + 4);
  if (words < 3 || words > 8192)
    throw std::runtime_error("Unsupported size");
  U n = words * (words - 1) / 2;
  if (raw.size() != Header + (n + 1) / 2)
    throw std::runtime_error("Wrong length");
  Strategy options[] = {{"packed", raw, plain, run<plain>},
                        {"8", encode<8>(raw, n), read<8>, run<read<8>>},
                        {"16", encode<16>(raw, n), read<16>, run<read<16>>},
                        {"32", encode<32>(raw, n), read<32>, run<read<32>>},
                        {"64", encode<64>(raw, n), read<64>, run<read<64>>}};
  for (const auto &op : options) {
    for (U i = 0; i < n; i++)
      if (op.lookup(op.data, i) != plain(raw, i))
        throw std::runtime_error("Mismatch");
    std::cerr << name << ' ' << op.name << ' ' << op.data.size() << '\n';
  }
  std::mt19937 rng(173);
  std::uniform_int_distribution<U> choose(0, n - 1);
  constexpr U size = 1 << 18;
  std::vector<U> indices(size), warm(size);
  Bytes expected(size), out(size);
  for (U rep = 0; rep <= 32; rep++) {
    for (auto &i : indices)
      i = choose(rng);
    if (prewarm)
      for (auto &i : warm)
        i = choose(rng);
    run<plain>(raw, indices, expected);
    std::shuffle(std::begin(options), std::end(options), rng);
    for (auto &op : options) {
      if (prewarm)
        op.batch(op.data, warm, out);
      auto start = Clock::now();
      op.batch(op.data, indices, out);
      auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
                    Clock::now() - start)
                    .count();
      if (out != expected)
        throw std::runtime_error("Query mismatch");
      if (rep)
        std::cout << name << ',' << rep << ',' << op.name << ','
                  << op.data.size() << ',' << double(ns) / size << '\n';
    }
  }
}
int main(int argc, char **argv) {
  if (argc != 3 && argc != 4)
    return 1;
  std::cout << "table,trial,group,bytes,ns_per_lookup\n";
  test(argv[1], "graph", argc == 3);
  test(argv[2], "semantic", argc == 3);
}
