// Outcome-only listener for a sequential scan of the training references.
// Matching displays are compared in full. A cache collision can only write a
// duplicate observation, which is idempotent in the subsequent set comparison.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <span>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

class TitleProbe {
  using Word = std::uint32_t;
  using Large = std::uint64_t;
  using Phrase = std::array<Word, 5>;
  struct Hash {
    std::size_t operator()(const Phrase &x) const {
      std::size_t h = 0;
      for (Word w : x)
        h = h * 1000003u + w;
      return h;
    }
  };
  static_assert(std::endian::native == std::endian::little);
  std::unordered_map<Phrase, Word, Hash> vocabulary;
  std::vector<bool> wanted, excluded;
  std::vector<Large> recent;
  std::ofstream out;
  Large observed = 0, matched = 0, stored = 0;

  template <class T> static T read(std::istream &in) {
    T result{};
    if (!in.read(reinterpret_cast<char *>(&result), sizeof(T)))
      throw std::runtime_error("Incomplete reference specification");
    return result;
  }
  static void mark(std::vector<bool> &bits, Word i) {
    if (i >= bits.size())
      bits.resize(std::size_t(i) + 1);
    bits[i] = true;
  }
  void emit(Large value) {
    out.write(reinterpret_cast<char *>(&value), sizeof(value));
  }

public:
  TitleProbe(const std::string &input, const std::string &output)
      : recent(1u << 20), out(output, std::ios::binary) {
    out.exceptions(std::ios::badbit | std::ios::failbit);
    std::ifstream in(input, std::ios::binary);
    Word n = read<Word>(in), skip = read<Word>(in);
    vocabulary.reserve(n);
    for (Word id = 1; id <= n; ++id) {
      auto s = read<Phrase>(in);
      if (!s[0] || !vocabulary.emplace(s, id).second)
        throw std::runtime_error("Invalid requested display");
      mark(wanted, s[0]);
    }
    for (Word i = 0; i < skip; ++i)
      mark(excluded, read<Word>(in));
    if (in.peek() != std::ifstream::traits_type::eof())
      throw std::runtime_error("Trailing reference request data");
  }
  void add(std::span<const std::uint32_t> display, std::uint32_t key,
           std::uint32_t page) {
    ++observed;
    if (display.empty() || display.size() > 5 || display[0] >= wanted.size() ||
        !wanted[display[0]] || (page < excluded.size() && excluded[page]))
      return;
    Phrase seq{};
    std::ranges::copy(display, seq.begin());
    auto k = vocabulary.find(seq);
    if (k == vocabulary.end())
      return;
    if (!key || key >= 0x80000000u)
      throw std::runtime_error("Invalid title key");
    ++matched;
    Large packed = (Large(k->second) << 32) | (Large(key) << 1) | (page & 1u);
    auto &prior = recent[(packed * 11400714819323198485ull) >> 44];
    if (prior != packed) {
      emit(packed);
      prior = packed;
      ++stored;
    }
  }
  void finish() {
    emit(0);
    emit(observed);
    emit(matched);
    emit(stored);
    out.close();
  }
};
