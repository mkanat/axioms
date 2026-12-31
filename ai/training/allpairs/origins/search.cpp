// Enumerate all jointly observed Collections in eight visible positions,
// then a ninth supplied by the writer. Bit 8 always denotes the nearest.
#include <algorithm>
#include <array>
#include <bit>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using namespace std;
constexpr int nearest = 256, limit = 512;
using Positions = vector<int>;

struct Choice {
  int word = -1, count = 0, first = -1;
};

struct Column {
  Choice one, repeated;
  bool reachable = false;
};

struct Tally {
  int count = 0, first = -1;
  bool repeated = false;
};

struct Table {
  array<Column, limit> columns;
  int literal = 0, suffix = 0, local = 0, all = 0, largest = 0;
  int observed = 0, supported = 0;
  void add(int mask, Column col) {
    columns[mask] = col;
    ++observed;
    bool consecutive = ((limit - mask) & (limit - mask - 1)) == 0;
    if (consecutive)
      literal = max(literal, mask);
    if (!col.repeated.count)
      return;
    ++supported;
    if (consecutive)
      suffix = max(suffix, mask);
    if (!(mask & 63))
      local = max(local, mask);
    all = max(all, mask);
    if (pair(popcount(unsigned(mask)), mask) >
        pair(popcount(unsigned(largest)), largest))
      largest = mask;
  }
  int answer(int mask) const { return columns[mask].repeated.word; }
  int carry(int mask) const {
    int next = nearest | (mask >> 1);
    return answer(next) < 0 ? suffix : next;
  }
  // A target reachable under a joint constraint is reachable under
  // each of its singleton constraints.
  bool reaches(int farthest_bit) const {
    for (int bit = nearest; bit >= farthest_bit; bit >>= 1)
      if (columns[bit].reachable)
        return true;
    return false;
  }
};

struct Corpus {
  unordered_map<string, int> ids;
  vector<string> names;
  Positions words, docs;
  vector<array<Positions, 9>> postings;
  vector<Tally> counts;
  array<Positions, 9> scratch;
  int fallback;

  int encode(const string &name) {
    auto [it, added] = ids.emplace(name, ids.size());
    if (added)
      names.push_back(name);
    return it->second;
  }
  void train() {
    string line;
    unordered_map<string, int> doc_ids;
    Positions positions;
    while (getline(cin, line) && !line.empty()) {
      istringstream input(line);
      string name;
      input >> name;
      int doc = doc_ids.emplace(name, doc_ids.size()).first->second;
      int start = words.size();
      while (input >> name) {
        int pos = words.size();
        positions.push_back(pos);
        words.push_back(encode(name));
        docs.push_back(doc);
        postings.resize(names.size());
        for (int d = 1; d <= 9 && pos - d >= start; ++d)
          postings[words[pos - d]][d - 1].push_back(pos);
      }
    }
    counts.resize(names.size());
    fallback = column(positions, -1).repeated.word;
    if (fallback < 0)
      throw runtime_error("no repeated global mode");
  }

  Column column(const Positions &positions, int gold) {
    Column result;
    for (int p : positions) {
      int w = words[p];
      auto &info = counts[w];
      if (!info.count)
        info.first = p;
      ++info.count;
      if (docs[info.first] != docs[p])
        info.repeated = true;
      auto update = [&](Choice &best) {
        if (best.count < info.count ||
            (best.count == info.count && info.first < best.first))
          best = {w, info.count, info.first};
      };
      update(result.one);
      if (info.repeated)
        update(result.repeated);
    }
    if (gold >= 0 && gold < int(counts.size()))
      result.reachable = counts[gold].repeated;
    for (int p : positions)
      counts[words[p]] = {};
    return result;
  }

  // Recursively add each farther origin. Two postings intersect at
  // a training token ID, never just a spelling or a sentence number.
  void extend(Table &table, const Positions &prefix, int gold, int begin,
              int mask, const Positions &parent) {
    for (int d = begin; d < int(prefix.size()); ++d) {
      int word = prefix[prefix.size() - 1 - d];
      if (word >= int(postings.size()))
        continue;
      const Positions &post = postings[word][d];
      auto &child = scratch[d];
      if (mask) {
        child.clear();
        const Positions *small = &post, *large = &parent;
        if (small->size() > large->size())
          swap(small, large);
        if (small->size() * 16 < large->size()) {
          auto it = large->begin();
          for (int p : *small) {
            it = lower_bound(it, large->end(), p);
            if (it == large->end())
              break;
            if (*it == p)
              child.push_back(p);
          }
        } else
          set_intersection(parent.begin(), parent.end(), post.begin(),
                           post.end(), back_inserter(child));
      }
      const auto &rows = mask ? child : post;
      if (rows.empty())
        continue;
      int next = mask | (nearest >> d);
      auto col = column(rows, gold);
      table.add(next, col);
      // Even when only one document remains, still follow the
      // literal branch and count all observed subsets.
      extend(table, prefix, gold, d + 1, next, rows);
    }
  }

  Table search(const Positions &prefix, int gold) {
    Table table;
    table.columns[0].one.word = table.columns[0].repeated.word = fallback;
    extend(table, prefix, gold, 0, 0, {});
    return table;
  }

  void predict(Positions prefix, int first, int second) {
    auto t = search(prefix, first);
    auto reversed = prefix;
    reverse(reversed.begin(), reversed.end() - 3);
    auto r = search(reversed, first);
    prefix.push_back(t.answer(t.all));
    auto u = search(prefix, second);
    cout << t.observed << ' ' << t.supported << ' ' << t.reaches(256) << ' '
         << t.reaches(64) << ' ' << t.reaches(2) << ' ' << r.reaches(2) << ' '
         << u.reaches(256) << ' ' << u.reaches(1);
    auto emit = [&](const Table &table, int mask, bool single = false) {
      auto col = table.columns[mask];
      auto best = single ? col.one : col.repeated;
      cout << ' ' << mask << ' ' << names.at(best.word);
    };
    emit(t, t.literal, true);
    emit(t, t.columns[nearest].repeated.count ? nearest : 0);
    emit(t, t.suffix);
    emit(t, t.local);
    emit(t, t.all);
    emit(t, t.largest);
    emit(r, r.all);
    emit(u, u.suffix);
    emit(u, u.all);
    emit(u, u.carry(t.suffix));
    emit(u, u.carry(t.all));
    cout << ' ' << (u.answer(nearest | (t.all >> 1)) >= 0) << '\n';
  }
};

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  Corpus c;
  c.train();
  string line;
  while (getline(cin, line)) {
    istringstream input(line);
    string word;
    Positions row;
    while (input >> word)
      row.push_back(c.encode(word));
    if (row.size() != 10)
      throw runtime_error("expected 8 visible + 2 hidden");
    c.predict(Positions(row.begin(), row.end() - 2), row[8], row[9]);
  }
}
