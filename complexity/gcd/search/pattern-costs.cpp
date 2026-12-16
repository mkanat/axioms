#include "bisect.hpp"
#include "patterns.hpp"
#include <bit>
#include <gmpxx.h>
#include <iostream>

using namespace gcd_patterns;
int main() {
  std::cout << "distribution,count,R,F,C,W,divisions,binary_steps\n";
  workloads([](const std::string &name, const Data &data) {
    Word reads = 0, decisions = 0, creates = 0, divisions = 0, steps = 0;
    for (auto [a, b] : data) {
      mpz_class answer;
      auto cost = gcd_cost::Bisect<gcd_cost::SkipTrace, mpz_class>{}.measure(
          a, b, 5, &answer);
      if (answer != 1)
        throw std::logic_error("input not reduced");
      reads += cost.r;
      decisions += cost.f;
      creates += cost.c;
      Word x = a, y = b;
      while (y) {
        Word next = x % y;
        x = y;
        y = next;
        ++divisions;
      }
      a >>= std::countr_zero(a);
      b >>= std::countr_zero(b);
      while (a != b) {
        Word next = std::max(a, b) - std::min(a, b);
        a = std::min(a, b);
        b = next >> std::countr_zero(next);
        ++steps;
      }
    }
    std::cout << name << "," << data.size() << "," << reads << "," << decisions
              << "," << creates << "," << reads + decisions + creates << ","
              << divisions << "," << steps << std::endl;
  });
}
