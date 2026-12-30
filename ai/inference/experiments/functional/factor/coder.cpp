// Independent byte rANS blocks, conditioned on the predicted 1/16-rank bucket.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>

namespace {
#ifndef BLOCK_SIZE
#define BLOCK_SIZE 1024
#endif
constexpr uint32_t L = 1u << 23, M = 4096, B = BLOCK_SIZE;
using Bytes = std::vector<uint8_t>;
using Histogram = std::array<uint32_t, 16>;
using Frequencies = std::array<std::array<uint16_t, 16>, 256>;
struct Table {
  Frequencies start{}, freq{};
  std::array<std::array<uint8_t, M>, 256> decode{};
  explicit Table(const Frequencies &stored) : freq(stored) {
    for (unsigned i = 0; i < 256; i++) {
      unsigned x = 0;
      for (unsigned j = 0; j < 16; j++) {
        start[i][j] = x;
        std::fill_n(decode[i].begin() + x, freq[i][j], j);
        x += freq[i][j];
      }
      if (x != M)
        throw std::logic_error("normalization");
    }
  }
};
void put(Bytes &dst, uint32_t x) {
  for (unsigned s = 0; s < 32; s += 8)
    dst.push_back(x >> s);
}
uint32_t get(const uint8_t *src) {
  uint32_t result = 0;
  for (unsigned s = 0; s < 32; s += 8)
    result |= uint32_t(*src++) << s;
  return result;
}
Frequencies count(const Bytes &s, const Bytes &ctx) {
  std::array<Histogram, 256> counts{};
  for (size_t i = 0; i < s.size(); i++)
    counts[ctx[i]][s[i]]++;
  Frequencies result{};
  for (unsigned i = 0; i < 256; i++) {
    auto &h = counts[i];
    uint64_t n = std::max(1u, std::accumulate(h.begin(), h.end(), 0u));
    uint32_t remain = M;
    for (unsigned j = 0; j < 16; j++) {
      result[i][j] = 1 + (M - 16) * uint64_t(h[j]) / n;
      remain -= result[i][j];
    }
    result[i][std::max_element(h.begin(), h.end()) - h.begin()] += remain;
  }
  return result;
}
Bytes encode(const Bytes &s, const Bytes &ctx) {
  auto freqs = count(s, ctx);
  Table t(freqs);
  size_t blocks = (s.size() + B - 1) / B;
  Bytes out(sizeof(freqs));
  std::memcpy(out.data(), &freqs, sizeof(freqs));
  Bytes payload;
  for (size_t i = 0; i < blocks; i++) {
    put(out, payload.size());
    uint32_t state = L;
    for (size_t p = std::min(s.size(), B * (i + 1)); p > i * B;) {
      --p;
      uint32_t f = t.freq[ctx[p]][s[p]], base = t.start[ctx[p]][s[p]];
      while (state >= ((L / M) << 8) * f) {
        payload.push_back(state & 255);
        state >>= 8;
      }
      state = state / f * M + state % f + base;
    }
    put(out, state);
  }
  out.insert(out.end(), payload.begin(), payload.end());
  return out;
}
void verify(const Bytes &s, const Bytes &ctx, const Bytes &stream) {
  Frequencies freqs;
  std::memcpy(&freqs, stream.data(), sizeof(freqs));
  Table t(freqs);
  const auto *index = stream.data() + sizeof(freqs);
  size_t blocks = (s.size() + B - 1) / B;
  const auto *payload = index + 8 * blocks;
  for (size_t i = 0; i < blocks; i++) {
    const auto *begin = payload + get(index + 8 * i);
    const auto *ptr = i + 1 < blocks ? payload + get(index + 8 * (i + 1))
                                     : stream.data() + stream.size();
    uint32_t state = get(index + 8 * i + 4);
    for (size_t p = i * B; p < std::min(s.size(), (i + 1) * B); p++) {
      uint32_t c = ctx[p], slot = state % M, symbol = t.decode[c][slot];
      if (symbol != s[p])
        throw std::logic_error("wrong symbol");
      state = state / M * t.freq[c][symbol] + slot - t.start[c][symbol];
      while (state < L) {
        if (ptr == begin)
          throw std::logic_error("short block");
        state = state * 256 + *--ptr;
      }
    }
    if (ptr != begin || state != L)
      throw std::logic_error("surplus bytes");
  }
}
} // namespace
int main(int argc, char **argv) {
  if (argc != 2)
    return 1;
  Bytes ranks(std::stoul(argv[1])), ctx(ranks.size());
  for (auto *b : {&ranks, &ctx})
    if (!std::cin.read(reinterpret_cast<char *>(b->data()), b->size()))
      return 2;
  if (*std::max_element(ranks.begin(), ranks.end()) >= 16)
    return 3;
  Bytes result = encode(ranks, ctx);
  verify(ranks, ctx, result);
  std::cout << result.size() << '\n';
}
