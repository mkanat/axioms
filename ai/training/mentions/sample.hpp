#pragma once
#include "matrix.hpp"

// At most MaxPages first uses in different training articles per alignment.
// File order is fixed. The midpoint of each equal interval decides which page.
constexpr Id MaxPages = 64;
constexpr Id Ahead = Width - 1;

struct Request {
  Id group = 0, width = 0, fragment = 1, caps = 1;
};
struct Pool {
  Id first = 0, n = 0, pages = 0;
};
struct Site {
  Id page = 0, row = 0, start = 0;
  std::array<Id, Ahead> next{};
  Id lead = 0, caps = 0;
};
static_assert(sizeof(Request) == 16 && sizeof(Pool) == 12 &&
              sizeof(Site) == 48);
Id encode(Id left, Id right) { return left * Width + right; }

struct Prompt {
  const std::vector<Cell> cells;
  const Table table;
  const std::vector<uint8_t> flags;
  explicit Prompt(const std::string &dir)
      : cells(read<Cell>(dir + "/cells")), table(read<Chain>(dir + "/table")),
        flags(read<uint8_t>(dir + "/case")) {}
  // Read only spans ending at i. Neither the row length nor its successor
  // participates in the suffix, fragment or capitalization decision.
  Request request(Id i) const {
    Request q;
    if (!(flags[i] & 2))
      return q;
    for (Id k = 0; k < Width && table[i][k]; k++) {
      auto &s = cells[table[i][k]];
      if (s.pages < 3)
        break;
      q.width = k + 1;
      if (s.begin && (flags[i - k] & 2))
        q.fragment = k + 1;
    }
    if (flags[i] & 1)
      while (q.caps < Width && i >= q.caps && (flags[i - q.caps] & 1))
        q.caps++;
    return q;
  }
};
