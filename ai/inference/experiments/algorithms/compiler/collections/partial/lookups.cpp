// Warm, randomized lookup of observed pair IDs in sorted closure rows.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/resource.h>
#include <vector>

using Id = uint32_t;
using Data = std::vector<Id>;
using Path = std::filesystem::path;
using Clock = std::chrono::steady_clock;

Data load(const Path &path) {
  std::ifstream f(path, std::ios::binary);
  f.exceptions(std::ios::badbit | std::ios::failbit);
  Data words(file_size(path) / 4);
  f.read(reinterpret_cast<char *>(words.data()), words.size() * 4);
  return words;
}

struct Query {
  Id u, v, expected;
};

template <class Elem> struct Index {
  std::vector<Elem> codes, offsets, entries;
  Id bits;
  explicit Index(const Path &file, Id copies) {
    auto input = load(file);
    Id pairs = input.at(0), groups = input.at(1), n = input.at(2);
    bits = input.at(3);
    if (pairs != 30206 || bits > 4 || input.size() != 5 + pairs + groups + n)
      throw std::runtime_error("bad input");
    if ((uint64_t(groups) * copies << bits) - 1 >
            std::numeric_limits<Elem>::max() ||
        n * copies > std::numeric_limits<Elem>::max())
      throw std::runtime_error("overflow");
    offsets.reserve(groups * copies + 1);
    codes.reserve(pairs * copies);
    entries.reserve(n * copies);
    for (Id copy = 0; copy < copies; copy++) {
      for (Id i = 0; i < pairs; i++)
        codes.push_back(input[4 + i] + ((groups * copy) << bits));
      for (Id i = 0; i < groups; i++)
        offsets.push_back(input[4 + pairs + i] + n * copy);
      for (Id i = 0; i < n; i++)
        entries.push_back(input[5 + pairs + groups + i] + groups * copy);
    }
    offsets.push_back(entries.size());
  }

  template <unsigned Bits>
  void ask(const std::vector<Query> &questions, Data &answers) const {
    for (size_t i = 0; i < questions.size(); ++i) {
      const auto &q = questions[i];
      auto left = codes[q.u], right = codes[q.v];
      if (left == right) {
        answers[i] = 2;
        continue;
      }
      auto a = left >> Bits, b = right >> Bits;
      auto x = std::min(a, b), y = std::max(a, b);
      // Distinct tags in the same row cannot reach one another.
      answers[i] = std::binary_search(entries.begin() + offsets[x],
                                      entries.begin() + offsets[x + 1], y)
                       ? (a < b ? 1 : 4)
                       : 7;
    }
  }

  auto run(const std::vector<Query> &questions, Data &answers) const {
    auto start = Clock::now();
    switch (bits) {
    case 0:
      ask<0>(questions, answers);
      break;
    case 1:
      ask<1>(questions, answers);
      break;
    case 4:
      ask<4>(questions, answers);
      break;
    default:
      throw std::runtime_error("unexpected tag width");
    }
    auto end = Clock::now();
    for (size_t i = 0; i < questions.size(); i++)
      if (answers[i] != questions[i].expected)
        throw std::runtime_error("answer mismatch");
    return std::chrono::duration_cast<std::chrono::nanoseconds>(end - start)
        .count();
  }
};

int main(int argc, char **argv) {
  if (argc != 2)
    return 2;
  Path root = argv[1];
  auto input = load(root / "questions");
  if (input.size() != 3 * 756915)
    throw std::runtime_error("incomplete input");
  std::vector<Query> questions;
  for (size_t i = 0; i < input.size(); i += 3)
    questions.push_back({input[i], input[i + 1], input[i + 2]});
  Data answers(questions.size());
  std::array names = {"base", "strict", "merge", "two", "tag"};
  std::mt19937 rng(511207);
  std::cout << "copies,block,mode,query_ns\n";
  for (Id copies : {1, 164}) {
    std::vector<Index<Id>> graphs;
    for (auto name : names)
      graphs.emplace_back(root / name, copies);
    for (int block = -1; block < 32; ++block) {
      std::shuffle(questions.begin(), questions.end(), rng);
      if (copies > 1) {
        for (auto &q : questions) {
          auto offset =
              std::uniform_int_distribution<Id>(0, copies - 1)(rng) * 30206;
          q.u = q.u % 30206 + offset;
          q.v = q.v % 30206 + offset;
        }
      }
      std::array order = {0, 1, 2, 3, 4};
      std::shuffle(order.begin(), order.end(), rng);
      for (int j : order) {
        auto ns = graphs[j].run(questions, answers);
        if (block >= 0)
          std::cout << copies << ',' << block << ',' << names[j] << ',' << ns
                    << '\n';
      }
    }
  }
  // The full set of tags does not fit in the 16-bit code here.
  {
    std::vector<Index<uint16_t>> small;
    Index<uint32_t> base(root / "base", 1);
    for (int j = 0; j < 4; ++j)
      small.emplace_back(root / names[j], 1);
    for (auto &q : questions) {
      q.u %= 30206;
      q.v %= 30206;
    }
    for (int block = -1; block < 32; ++block) {
      std::shuffle(questions.begin(), questions.end(), rng);
      std::array order = {0, 1, 2, 3, 4};
      std::shuffle(order.begin(), order.end(), rng);
      for (int j : order) {
        auto ns = j == 4 ? base.run(questions, answers)
                         : small[j].run(questions, answers);
        if (block >= 0)
          std::cout << 1 << ',' << block << ','
                    << (j == 4 ? "reference32" : std::string(names[j]) + "16")
                    << "," << ns << '\n';
      }
    }
  }
  rusage r{};
  getrusage(RUSAGE_SELF, &r);
  std::cerr << "Peak KiB " << r.ru_maxrss << "\n";
}
