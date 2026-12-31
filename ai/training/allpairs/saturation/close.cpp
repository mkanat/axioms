// Exhaust all synchronized shifts on casefolded, space-separated rows.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>
using namespace std;

struct Position {
  int row, col;
};
struct Corpus {
  vector<vector<int>> rows;
  unordered_map<string, int> ids;
  vector<string> words;
  vector<vector<Position>> uses;
  int width = 0;
  Corpus() {
    string line, word;
    while (getline(cin, line)) {
      istringstream in(line);
      int r = rows.size();
      auto &row = rows.emplace_back();
      while (in >> word) {
        auto [it, inserted] = ids.try_emplace(word, words.size());
        if (inserted) {
          words.push_back(word);
          uses.emplace_back();
        }
        int id = it->second;
        uses[id].push_back({r, int(row.size())});
        row.push_back(id);
      }
      width = max(width, int(row.size()));
    }
  }
};

struct Pairs {
  int blocks;
  vector<uint64_t> data;
  explicit Pairs(int n) : blocks((n + 63) / 64), data(size_t(n) * blocks) {}
  bool has(int x, int y) const {
    return x == y ||
           (blocks && ((data[size_t(min(x, y)) * blocks + max(x, y) / 64] >>
                        (max(x, y) % 64)) &
                       1));
  }
  void add(int x, int y) {
    if (x < y)
      data[size_t(x) * blocks + y / 64] |= uint64_t(1) << (y % 64);
  }
  long long count() const {
    long long total = 0;
    for (auto v : data)
      total += popcount(v);
    return total;
  }
};

// Every target entry has either one supporting row or at least two (-1).
// For sorted targets, keep a running mask of larger IDs, temporarily
// excluding the entries confined to the current target's only row.
void column(Pairs &out, vector<pair<int, int>> &entries) {
  if (entries.size() < 2)
    return;
  sort(entries.begin(), entries.end());
  int n = 0;
  for (auto [x, r] : entries) {
    if (!n || entries[n - 1].first != x)
      entries[n++] = {x, r};
    else if (entries[n - 1].second != r)
      entries[n - 1].second = -1;
  }
  if (n <= out.blocks) {
    for (int i = 0; i < n; i++)
      for (int j = i + 1; j < n; j++)
        if (entries[i].second < 0 || entries[i].second != entries[j].second)
          out.add(entries[i].first, entries[j].first);
    return;
  }
  unordered_map<int, vector<int>> unique;
  for (int i = 0; i < n; i++)
    if (entries[i].second >= 0)
      unique[entries[i].second].push_back(entries[i].first);
  vector<uint64_t> mask(out.blocks);
  auto toggle = [&](int y) { mask[y / 64] ^= uint64_t(1) << (y % 64); };
  for (int i = n - 1; i >= 0; i--) {
    auto [x, r] = entries[i];
    auto exclude = [&]() {
      if (r >= 0)
        for (int y : unique[r])
          if (y > x)
            toggle(y);
    };
    exclude();
    auto dest = &out.data[size_t(x) * out.blocks];
    for (int j = x / 64; j < out.blocks; j++)
      dest[j] |= mask[j];
    exclude();
    toggle(x);
  }
}

Pairs first(const Corpus &c) {
  Pairs seen(c.words.size());
  vector<vector<pair<int, int>>> slots(c.width * 2);
  for (const auto &uses : c.uses) {
    if (uses.size() < 2)
      continue;
    for (auto [r, i] : uses) {
      const auto &row = c.rows[r];
      for (int j = 0; j < int(row.size()); j++)
        if (i != j)
          slots[c.width + j - i].emplace_back(row[j], r);
    }
    for (auto &slot : slots) {
      column(seen, slot);
      slot.clear();
    }
  }
  return seen;
}

struct Witness {
  int left = -1, right = -1;
  Position a{}, b{};
  int shift = 0;
};

// Enumerate possible last steps backwards. A productive alignment contains
// another key distinct from the queried key, reached or otherwise.
bool parent(const Corpus &c, const Pairs &seen, int x, int y, bool &productive,
            Witness *record = nullptr) {
  for (auto a : c.uses[x])
    for (auto b : c.uses[y]) {
      if (a.row == b.row)
        continue;
      const auto &l = c.rows[a.row], &r = c.rows[b.row];
      int stop = min(int(l.size()) - a.col, int(r.size()) - b.col);
      for (int d = -min(a.col, b.col); d < stop; d++) {
        if (d == 0)
          continue;
        int p = l[a.col + d], q = r[b.col + d];
        if ((p == x && q == y) || (p == y && q == x))
          continue;
        productive = true;
        if (seen.has(p, q)) {
          if (record)
            *record = {p, q, a, b, -d};
          return true;
        }
      }
    }
  return false;
}

int depth(const vector<Pairs> &history, int x, int y) {
  if (x == y)
    return 0;
  for (int k = 0; k < int(history.size()); k++)
    if (history[k].has(x, y))
      return k + 1;
  return -1;
}

void trace(const Corpus &c, const vector<Pairs> &history, int x, int y) {
  int pass = depth(history, x, y);
  cout << "depth " << pass << " " << c.words[x] << " " << c.words[y] << '\n';
  while (pass >= 1) {
    Witness w;
    bool eligible = false;
    Pairs empty(0);
    // Pass one uses only identical parents.
    if (!parent(c, pass == 1 ? empty : history[pass - 2], x, y, eligible, &w))
      throw logic_error("missing parent");
    cout << "step " << pass << " " << w.a.row << " " << w.a.col << " "
         << w.b.row << " " << w.b.col << " " << w.shift << " "
         << c.words[w.left] << " " << c.words[w.right] << '\n';
    x = w.left;
    y = w.right;
    pass--;
  }
}

int main(int argc, char **argv) {
  Corpus c;
  int n = c.words.size();
  cout << "rows " << c.rows.size() << " masses " << n << " pairs "
       << 1LL * n * (n - 1) / 2 << endl;
  vector<Pairs> history;
  history.push_back(first(c));
  long long total = history.back().count(), productive = total;
  cout << "pass 1 new " << total << " total " << total << endl;
  while (true) {
    const Pairs &seen = history.back();
    Pairs next = seen;
    int example_x = -1, example_y = -1;
    for (int x = 0; x < n; x++)
      for (int y = x + 1; y < n; y++) {
        if (seen.has(x, y))
          continue;
        bool possible = false;
        if (parent(c, seen, x, y, possible)) {
          next.add(x, y);
          if (example_x < 0) {
            example_x = x;
            example_y = y;
          }
        }
        if (history.size() == 1 && possible)
          productive++;
      }
    if (history.size() == 1)
      cout << "productive " << productive << endl;
    auto count = next.count();
    cout << "pass " << history.size() + 1 << " new " << count - total
         << " total " << count << endl;
    if (count == total)
      break;
    total = count;
    history.push_back(std::move(next));
    if (argc == 2 && string(argv[1]) == "--examples")
      trace(c, history, example_x, example_y);
  }
  if (argc == 2 && string(argv[1]) == "--dump") {
    for (int x = 0; x < n; x++)
      for (int y = x + 1; y < n; y++)
        cout << "pair " << c.words[x] << " " << c.words[y] << " "
             << depth(history, x, y) << '\n';
  } else if ((argc - 1) % 2 == 0) {
    for (int i = 1; i + 1 < argc; i += 2)
      if (c.ids.contains(argv[i]) && c.ids.contains(argv[i + 1]))
        trace(c, history, c.ids.at(argv[i]), c.ids.at(argv[i + 1]));
      else {
        cerr << "Unknown Mass, use casefolded training tokens.\n";
        return 1;
      }
  } else if (argc != 2 || string(argv[1]) != "--examples") {
    cerr << "Supply zero or more pairs of tokens.\n";
    return 1;
  }
}
