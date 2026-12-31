// One question and one line of answers. The caller supplies positive IDs
// and the explicit lengths of the visible rows, never withheld lengths.
#pragma once
#include "literal.hpp"
#include <iostream>
#include <string_view>

namespace descriptions {
struct Request {
  Seq prompt, known;
  void receive(Seq &v, Id n) {
    v.resize(n);
    for (auto &w : v)
      if (!(std::cin >> w) || !w || w == missing)
        throw std::runtime_error("Invalid Mass");
  }
  bool read() {
    Id n, k;
    if (!(std::cin >> n))
      return false;
    if (!(std::cin >> k))
      throw std::runtime_error("Missing prefix size");
    receive(prompt, n);
    receive(known, k);
    return true;
  }
};

inline void emit(std::string_view label, const Written &answer) {
  static constexpr std::array names{"end", "limit", "pass"};
  std::cout << '\t' << label << ' ' << answer.donor << ' '
            << names[Id(answer.state)];
  for (auto &w : answer.words)
    std::cout << ' ' << w;
}
} // namespace descriptions
