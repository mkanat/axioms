// Throughput on nonnegative 64-bit words. Validate every result outside timing.
#include "patterns.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <tuple>
#include <utility>
#include <vector>
using namespace std;
using Word = uint64_t;
using Pair = pair<Word, Word>;
namespace {
Word euclid(Word a, Word b) {
  while (b) {
    auto r = a % b;
    a = b;
    b = r;
  }
  return a;
}
Word binary(Word a, Word b) {
  if (!a || !b)
    return a | b;
  int common = countr_zero(a | b);
  a >>= countr_zero(a);
  do {
    b >>= countr_zero(b);
    if (a > b)
      swap(a, b);
    b -= a;
  } while (b);
  return a << common;
}
// Unsigned differences wrap by definition. The absolute value and the
// trailing-zero count can be evaluated independently by the processor.
Word difference(Word a, Word b) {
  if (!a || !b)
    return a | b;
  int common = countr_zero(a | b);
  a >>= countr_zero(a);
  b >>= countr_zero(b);
  while (a != b) {
    Word d = a - b;
    Word small = min(a, b);
    b = (a < b ? -d : d) >> countr_zero(d);
    a = small;
  }
  return a << common;
}
Word hybrid(Word a, Word b) {
  if (a < b)
    swap(a, b);
  if (!b)
    return a;
  return difference(b, a % b);
}
Word adaptive(Word a, Word b) {
  Word small = min(a, b), large = max(a, b);
  if (!small)
    return large;
  if ((large >> 8) >= small)
    return difference(small, large % small);
  return difference(small, large);
}
Word library(Word a, Word b) {
  return gcd(a, b);
}
using Fn = Word (*)(Word, Word);
constexpr array<Fn, 6> algorithms = {euclid, binary, difference, hybrid, adaptive, library};
constexpr array<const char *, 6> names = {"remainder", "binary",   "difference",
                                          "hybrid",    "adaptive", "std_gcd"};
using Data = vector<Pair>;
void verify(Word a, Word b) {
  auto want = euclid(a, b);
  for (auto fn : algorithms)
    if (fn(a, b) != want)
      throw logic_error("incorrect gcd");
}
template <Fn fn> [[gnu::noinline]] Word batch(const Data &data) {
  Word sum = 0;
  for (auto [a, b] : data)
    sum += fn(a, b);
  return sum;
}
void measure(const string &name, Data &data, mt19937_64 &rng) {
  shuffle(data.begin(), data.end(), rng);
  Word checksum = 0;
  for (auto [a, b] : data) {
    verify(a, b);
    checksum += euclid(a, b);
  }
  constexpr array jobs = {batch<euclid>, batch<binary>,   batch<difference>,
                          batch<hybrid>, batch<adaptive>, batch<library>};
  // Every kernel occupies every order position twice, plus an untimed warmup.
  for (int trial = -1; trial < 12; trial++)
    for (int column = 0; column < 6; column++) {
      int j = (trial + 1 + column) % 6;
      using Clock = chrono::steady_clock;
      auto begin = Clock::now();
      auto value = jobs[j](data);
      auto ns = chrono::duration_cast<chrono::nanoseconds>(Clock::now() - begin).count();
      if (value != checksum)
        throw logic_error("bad checksum");
      if (trial >= 0)
        cout << name << "," << data.size() << "," << names[j] << "," << trial << "," << ns
             << "," << value << "\n";
    }
  cout.flush();
}
} // namespace
int main(int argc, char **argv) {
  mt19937_64 rng(0x493a5);
  for (Word i = 0; i <= 512; i++)
    for (Word j = 0; j <= 512; j++)
      verify(i, j);
  for (Word i : array<Word, 5>{0, 1, 2, Word(1) << 63, ~Word(0)}) {
    verify(i, ~Word(0));
    verify(0, i);
    verify(i, i);
  }
  verify(~Word(0) - 2, 1);
  verify(17, ~Word(0));
  cout << "distribution,count,kernel,trial,total_ns,checksum\n";
  if (argc == 2 && string(argv[1]) == "--patterns") {
    gcd_patterns::workloads([&](const string &name, Data &data) { measure(name, data, rng); });
    return 0;
  }
  if (argc != 1)
    throw invalid_argument("usage: native [--patterns]");
  Data data;
  for (Word q = 2; q <= 1024; q++)
    for (Word p = 1; p < q; p++)
      if (gcd(p, q) == 1)
        data.emplace_back(p, q - p);
  measure("cutoff1024", data, rng);
  Data fib;
  for (Word a = 1, b = 1; a + b > b;) {
    if (a >= Word(1) << 44)
      fib.emplace_back(a, b);
    Word c = a + b;
    a = b;
    b = c;
  }
  for (string name : {"uniform", "skew", "multiples", "shared_twos", "fibonacci"}) {
    data.clear();
    for (int i = 0; i < 262144; i++) {
      Word a = rng(), b = rng();
      if (name == "skew")
        b = 1 + rng() % 65535;
      if (name == "multiples") {
        a = 1 + rng() % 0xffffffff;
        b = a * (1 + rng() % 0xffffffff);
      }
      if (name == "shared_twos") {
        a <<= 32;
        b <<= 32;
      }
      if (name == "fibonacci")
        tie(a, b) = fib.at(rng() % fib.size());
      if (rng() & 1)
        swap(a, b);
      data.emplace_back(a, b);
    }
    measure(name, data, rng);
  }

  for (int gap : {0, 2, 4, 6, 8, 10, 12, 16, 24, 32, 40, 48, 56}) {
    data.clear();
    for (int i = 0; i < 65536; i++) {
      Word a = rng() | (Word(1) << 63), b = (rng() | (Word(1) << 63)) >> gap;
      if (rng() & 1)
        swap(a, b);
      data.emplace_back(a, b);
    }
    measure("gap" + to_string(gap), data, rng);
  }
}
