// Sequential reading only. The two initial zeroes and each row's trailing
// zero are boundaries. Check against the complete start-offset table.
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using namespace std;
using Id = uint32_t;
struct Stream {
  Id next = 0;
  uint64_t tokens = 0;
  template <class F> void scan(const string &folder, Id vocabulary, F visit) {
    ifstream input(folder + "/text", ios::binary),
        starts(folder + "/starts", ios::binary);
    if (!input || !starts)
      throw runtime_error("Cannot open index");
    vector<Id> block(1 << 20), line;
    Id position = 0;
    auto check = [&]() {
      Id offset;
      if (!starts.read(reinterpret_cast<char *>(&offset), 4) ||
          offset != position)
        throw runtime_error("Mismatched boundary");
    };
    while (input) {
      input.read(reinterpret_cast<char *>(block.data()), 4 * block.size());
      auto count = input.gcount();
      if (count % 4)
        throw runtime_error("Truncated token");
      for (Id i = 0; i < count / 4; i++) {
        Id t = block[i];
        ++position;
        if (position <= 2) {
          if (t)
            throw runtime_error("Missing initial boundary");
          if (position == 2)
            check();
        } else if (t) {
          if (t >= vocabulary)
            throw runtime_error("Unknown token in data");
          line.push_back(t);
        } else {
          check();
          visit(line, next++);
          tokens += line.size();
          line.clear();
        }
      }
    }
    if (!input.eof() || position < 2 || !line.empty() || starts.peek() != EOF)
      throw runtime_error("Truncated index");
    cerr << folder << " cumulative rows " << next << " tokens " << tokens
         << endl;
  }
};

// Hash buckets for up to six consecutive Masses. Hashes only select a
// short list. All nonzero candidates must then agree on every Mass.
using Sequence = array<Id, 6>;
template <class Evidence> class Table {
  static constexpr Id mask = (1u << 21) - 1;
  static Id append(Id value, Id word) { return value * 1000003u + word; }
  struct Entry {
    Sequence key;
    Id next, length;
    Evidence evidence;
  };
  vector<Id> buckets;
  vector<unsigned char> lengths;

public:
  vector<Entry> entries;
  Table() : buckets(mask + 1, 0) {}
  Evidence &include(Sequence key, Id n) {
    if (!n || n > 6 || !key[0])
      throw runtime_error("Invalid query");
    if (lengths.size() <= key[0])
      lengths.resize(key[0] + 1);
    lengths[key[0]] |= 1u << n;
    Id hash = 0;
    for (Id i = 0; i < n; i++)
      hash = append(hash, key[i]);
    auto &head = buckets[hash & mask];
    for (Id j = head; j; j = entries[j - 1].next)
      if (entries[j - 1].key == key)
        return entries[j - 1].evidence;
    entries.push_back({key, head, n, {}});
    head = entries.size();
    return entries.back().evidence;
  }
  template <class F> void find(const vector<Id> &ids, F match) {
    for (Id i = 0; i < ids.size(); i++) {
      Id first = ids[i];
      if (!first || first >= lengths.size())
        continue;
      Id mask_len = lengths[first];
      if (!mask_len)
        continue;
      Id hash = 0;
      for (Id n = 1; n <= 6 && i + n <= ids.size(); n++) {
        Id word = ids[i + n - 1];
        if (!word)
          break;
        hash = append(hash, word);
        if (!(mask_len & (1u << n)))
          continue;
        for (Id j = buckets[hash & mask]; j; j = entries[j - 1].next) {
          auto &e = entries[j - 1];
          if (n == e.length &&
              equal(e.key.begin(), e.key.begin() + n, ids.begin() + i)) {
            match(e.evidence, i, n);
            break;
          }
        }
      }
    }
  }
};
