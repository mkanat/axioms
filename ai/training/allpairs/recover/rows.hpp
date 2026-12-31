#pragma once
// A certificate search over actual rows for small sufficient joint orders.
// Input: the uint32 text table of ai/training/completion/index.py.
// To show the required count queries (one key per row type), pass --trace.
// At order 2 this is a Mass. Higher orders use positive (position, Mass) pairs.
// No case here infers that absence of a certificate implies a collision.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using Id = std::uint32_t;
using Ids = std::vector<Id>;

struct Row {
  Id start, width, copies;
};

// For singleton groups only, XOR recovers the remaining member's address.
struct Group {
  Id count = 0, member = 0;
  void include(Id row, Id n) {
    count += n;
    if (n & 1)
      member ^= row;
  }
  void exclude(Id row, Id n) {
    if (count < n)
      throw std::logic_error("Multiplicity underflow");
    count -= n;
    if (n & 1)
      member ^= row;
  }
};

struct Bag {
  Ids text, labels;
  std::vector<Row> rows;
  std::vector<Group> buckets;
  std::vector<Ids> marked;
  std::vector<std::vector<Ids>> postings;
  Id vocab = 0, left = 0, types = 0;
  bool trace;
  std::ostream *receipt = nullptr;
  Id order = 0, rounds = 0;
  Ids path, removable;

  explicit Bag(const char *name, bool verbose) : trace(verbose) {
    std::ifstream file(name, std::ios::binary | std::ios::ate);
    auto bytes = file.tellg();
    if (!file || bytes < 4 * 4 || bytes % 4 ||
        bytes / 4 >= std::numeric_limits<Id>::max())
      throw std::runtime_error("Invalid table length");
    text.resize(bytes / 4);
    file.seekg(0);
    file.read(reinterpret_cast<char *>(text.data()), bytes);
    if (!file || text[0] || text[1] || text.back())
      throw std::runtime_error("Bad boundaries");
    Ids starts;
    for (Id i = 2, start = 2; i < text.size(); ++i) {
      if (!text[i]) {
        if (i == start)
          throw std::runtime_error("Empty row");
        starts.push_back(start);
        start = i + 1;
      }
      vocab = std::max(vocab, text[i]);
    }
    if (vocab > text.size())
      throw std::runtime_error("Expected compact vocabulary");
    left = starts.size();
    auto compare = [&](Id i, Id j) {
      for (; text[i] && text[i] == text[j]; ++i, ++j) {
      }
      return text[i] < text[j];
    };
    std::sort(starts.begin(), starts.end(), compare);
    for (Id i : starts) {
      if (!rows.empty() && !compare(rows.back().start, i)) {
        ++rows.back().copies;
      } else {
        Id n = 0;
        while (text[i + n])
          ++n;
        rows.push_back({i, n, 1});
      }
    }
    types = rows.size();
  }

  Ids live() const {
    Ids list;
    list.reserve(types);
    for (Id i = 0; i < rows.size(); ++i)
      if (rows[i].copies)
        list.push_back(i);
    return list;
  }

  void report() const {
    Id longest = 0, most = 0;
    std::uint64_t tokens = 0, distinct = 0, n = 0;
    for (const auto &r : rows)
      if (r.copies) {
        tokens += std::uint64_t(r.width) * r.copies;
        ++distinct;
        n += r.copies;
        longest = std::max(longest, r.width);
        most = std::max(most, r.copies);
      }
    if (n != left || distinct != types)
      throw std::logic_error("Residual mismatch");
    std::cout << order << '\t' << left << '\t' << types << '\t' << tokens
              << '\t' << longest << '\t' << most << '\t' << rounds << std::endl;
  }

  void remove(Id id, const Ids &positions) {
    const auto &r = rows[id];
    if (!r.copies)
      throw std::logic_error("Already removed");
    if (receipt) {
      if (positions.empty() || positions.size() > 2 || order > 4)
        throw std::logic_error("Binary proof only supports orders 2 to 4");
      Id record[] = {order,
                     r.start,
                     r.width,
                     r.copies,
                     positions[0],
                     positions.size() == 2 ? positions[1]
                                           : std::numeric_limits<Id>::max()};
      receipt->write(reinterpret_cast<const char *>(record), sizeof(record));
    }
    if (trace) {
      std::cerr << order;
      if (order == 2)
        std::cerr << ' ' << positions.front();
      else
        for (auto pos : positions)
          std::cerr << ' ' << pos << ' ' << text[r.start + pos];
      std::cerr << '\n';
    }
    left -= r.copies;
    --types;
    rows[id].copies = 0;
  }

  // Replace each occurrence's (position, Mass) by a dense integer.
  // The group totals count distinct remaining types, irrespective of copies.
  void columns() {
    labels.resize(text.size());
    buckets.clear();
    buckets.emplace_back();
    Ids next(vocab + 1), list = live();
    for (Id pos = 0; !list.empty(); ++pos) {
      for (Id id : list) {
        Id i = rows[id].start + pos;
        Id &code = next[text[i]];
        if (!code) {
          code = buckets.size();
          buckets.emplace_back();
        }
        labels[i] = code;
        buckets[code].include(id, 1);
      }
      for (Id id : list)
        next[text[rows[id].start + pos]] = 0;
      std::erase_if(list, [&](Id id) { return rows[id].width <= pos + 1; });
    }
  }

  // Exhaust single occurrences (order 2) or single column keys (order 3).
  void singles() {
    if (order == 2) {
      buckets.resize(vocab + 1);
      for (Id id : live()) {
        const auto &r = rows[id];
        for (Id i = r.start; i < r.start + r.width; ++i)
          buckets[text[i]].include(id, r.copies);
      }
    } else {
      columns();
    }
    const auto &ids = order == 2 ? text : labels;
    Ids queue;
    for (Id b = 1; b < buckets.size(); ++b)
      if (buckets[b].count == 1)
        queue.push_back(b);
    while (!queue.empty()) {
      Ids batch = std::move(queue);
      queue.clear();
      bool changed = false;
      for (Id b : batch) {
        if (!buckets[b].count)
          continue;
        Id id = buckets[b].member;
        const auto &r = rows[id];
        Id key = std::numeric_limits<Id>::max();
        for (Id p = 0; p < r.width; ++p) {
          Id v = ids[r.start + p];
          if (v == b)
            key = p;
          auto &g = buckets[v];
          g.exclude(id, order == 2 ? r.copies : 1);
          if (g.count == 1)
            queue.push_back(v);
        }
        if (key == std::numeric_limits<Id>::max())
          throw std::logic_error("Bad singleton key");
        remove(id, {order == 2 ? b : key});
        changed = true;
      }
      rounds += changed;
    }
  }

  // Intersect the current type list with each later column in turn.
  // Test each positive key at most once per pass, in position order.
  // A branch where every type is already certified can be skipped.
  void search(const Ids &list, Id start, Id depth) {
    auto &groups = postings[depth];
    Ids touched;
    for (Id id : list) {
      const auto &r = rows[id];
      for (Id pos = start; pos < r.width; ++pos) {
        Id code = labels[r.start + pos];
        auto &group = groups[code];
        if (group.empty())
          touched.push_back(code);
        group.push_back(id);
      }
    }
    for (Id code : touched) {
      auto &group = groups[code];
      if (group.size() == 1) {
        Id id = group[0];
        if (marked[id].empty()) {
          const auto &r = rows[id];
          Id p = start;
          while (p < r.width && labels[r.start + p] != code)
            ++p;
          if (p == r.width)
            throw std::logic_error("Key not present");
          marked[id] = path;
          marked[id].push_back(p);
          removable.push_back(id);
        }
      }
    }
    for (Id code : touched) {
      auto &group = groups[code];
      if (depth + 1 < postings.size() && group.size() > 1 &&
          std::any_of(group.begin(), group.end(),
                      [&](Id id) { return marked[id].empty(); })) {
        const auto &r = rows[group[0]];
        Id p = start;
        while (p < r.width && labels[r.start + p] != code)
          ++p;
        if (p == r.width)
          throw std::logic_error("Invalid group");
        path.push_back(p);
        search(group, p + 1, depth + 1);
        path.pop_back();
      }
      group.clear();
    }
  }

  void several() {
    if (order == 4) {
      marked.resize(rows.size());
      columns();
    }
    while (postings.size() < order - 2)
      postings.emplace_back(buckets.size());
    while (types) {
      removable.clear();
      search(live(), 0, 0);
      if (removable.empty())
        return;
      ++rounds;
      for (Id id : removable)
        remove(id, marked[id]);
    }
  }
};
