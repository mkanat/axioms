// Post-hoc experiment on the remaining rows. At fixed order k, look for
// k-1 positions anywhere with exactly one (row type, placement) pair.
// On success the last position reads every other Mass relative to that key.
#include "rows.hpp"
#include <array>

template <Id H> struct Pattern {
  std::array<Id, 2 * H - 1> key;
  Id row, anchor;
};

template <Id H>
void placements(const Bag &b, Id id, Id first, Id depth, Pattern<H> key,
                std::vector<Pattern<H>> &all) {
  const auto &row = b.rows[id];
  if (depth == H) {
    all.push_back(key);
    return;
  }
  for (Id pos = first; pos + H - depth <= row.width; ++pos) {
    if (!depth)
      key.anchor = pos;
    else
      key.key[2 * depth - 1] = pos - key.anchor;
    key.key[2 * depth] = b.text[row.start + pos];
    placements(b, id, pos + 1, depth + 1, key, all);
  }
}

template <Id H> bool remove_placed(Bag &b, bool log) {
  std::vector<Pattern<H>> table;
  size_t n = 0;
  auto active = b.live();
  for (Id id : active) {
    const auto &r = b.rows[id];
    if (r.width < H)
      continue;
    size_t c = 1;
    for (Id j = 1; j <= H; ++j)
      c = c * (r.width + 1 - j) / j;
    n += c;
  }
  table.reserve(n);
  for (Id id : active)
    placements(b, id, 0, 0, Pattern<H>{{}, id, 0}, table);
  if (table.size() != n)
    throw std::logic_error("Missing patterns");
  std::sort(table.begin(), table.end(),
            [](const auto &a, const auto &b) { return a.key < b.key; });
  bool progress = false;
  for (size_t i = 0; i < n; ++i) {
    const auto &t = table[i];
    if (!b.rows[t.row].copies || (i > 0 && table[i - 1].key == t.key) ||
        (i + 1 < n && table[i + 1].key == t.key))
      continue;
    if (log) {
      std::cerr << 'R' << b.order << " 0";
      for (Id v : t.key)
        std::cerr << ' ' << v;
      std::cerr << '\n';
    }
    b.remove(t.row, {});
    progress = true;
  }
  return progress;
}

int main(int argc, char **argv) try {
  if (argc < 4 || argc > 5 || (argc == 5 && std::string(argv[4]) != "--trace"))
    return 2;
  bool trace = argc == 5;
  Id k = std::stoul(argv[2]);
  if (k < 3 || k > 5)
    return 2;
  Bag b(argv[1], trace);
  std::cout << "order\trows\ttypes\ttokens\tlongest\tmost_copies\tpasses\n";
  for (b.order = 2; b.order <= k && b.types; ++b.order) {
    b.rounds = 0;
    if (b.order <= 3)
      b.singles();
    else
      b.several();
    b.report();
  }
  b.order = k;
  while (b.types) {
    b.trace = false;
    bool found = (k == 5 && remove_placed<4>(b, trace)) ||
                 (k >= 4 && remove_placed<3>(b, trace)) ||
                 remove_placed<2>(b, trace) || remove_placed<1>(b, trace);
    if (!found)
      break;
    b.trace = trace;
    b.rounds = 0;
    if (k == 3)
      b.singles();
    else {
      if (k == 4)
        b.postings.clear();
      b.several();
    }
    b.report();
  }
  std::ofstream file(argv[3]);
  for (Id id : b.live()) {
    const auto &r = b.rows[id];
    file << r.copies;
    for (Id i = 0; i < r.width; ++i)
      file << ' ' << b.text[r.start + i];
    file << '\n';
  }
  if (!file)
    throw std::runtime_error("Residual write failed");
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
