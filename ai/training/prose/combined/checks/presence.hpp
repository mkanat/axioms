// Independent membership check for any contiguous sequence. None of these
// methods uses exposure records or unseen positions from the author.
#pragma once
#include "tables.hpp"
#include <unordered_map>

namespace audit {
class Training {
  Table<Id> starts, sites, words;
  struct Saved {
    std::array<Id, 7> key{};
    bool answer = false;
  };
  // A collision costs another lookup. Check every ID before reusing a result.
  mutable std::vector<Saved> cache;
  Id frequency(Id x) const { return starts[x + 1] - starts[x]; }
  // The postings of a Mass are ordered by its two preceding positions.
  // Positive queries cannot pass an intervening paragraph separator.
  std::pair<Id, Id> range(Words sample) const {
    Id lo = starts[sample.back()], hi = starts[sample.back() + 1];
    for (Id d = 1; d < sample.size(); ++d) {
      Id goal = sample[sample.size() - 1 - d], begin = lo, stop = hi;
      while (begin < stop) {
        Id m = begin + (stop - begin) / 2;
        if (words[sites[m] - d] < goal)
          begin = m + 1;
        else
          stop = m;
      }
      lo = begin;
      stop = hi;
      while (begin < stop) {
        Id m = begin + (stop - begin) / 2;
        if (words[sites[m] - d] <= goal)
          begin = m + 1;
        else
          stop = m;
      }
      hi = begin;
    }
    return {lo, hi};
  }

public:
  explicit Training(const Paths &p)
      : starts(p.training() / "counts"), sites(p.training() / "positions"),
        words(p.training() / "text"), cache(1u << 19) {
    need(starts.size() > 1 && starts[1] == 0 &&
             starts[starts.size() - 1] == sites.size() && words.size() < pass,
         "Invalid posting index");
  }
  Id unknown() const { return starts.size() - 1; }
  Words text() const { return words.view(); }
  Words endings(Words c) const {
    need(c.size() == 3, "Expected a triple");
    for (Id x : c)
      if (!x || x >= unknown())
        return {};
    auto [lo, hi] = range(c);
    return sites.view().subspan(lo, hi - lo);
  }
  bool contains(Words line) const {
    need(line.size() > 0 && line.size() <= 7, "Requested length");
    for (Id x : line)
      if (!x || x >= unknown())
        return false;
    if (line.size() == 1)
      return frequency(line[0]) > 0;
    std::array<Id, 7> key{};
    std::ranges::copy(line, key.begin());
    Id m = 0;
    for (Id x : line)
      m = (m * 1000003u) ^ x;
    Saved &slot = cache[(m * 2654435761u) >> 13];
    if (slot.key != key)
      slot = Saved{key, uncached(line)};
    return slot.answer;
  }

private:
  bool uncached(Words line) const {
    if (line.size() <= 3) {
      auto [lo, hi] = range(line);
      return lo < hi;
    }
    // Select a triple first by the number of postings of its last Mass.
    // For large ranges try other offsets. Only a full exact check accepts.
    Id chosen = 2;
    for (Id i = 3; i < line.size(); ++i)
      if (frequency(line[i]) < frequency(line[chosen]))
        chosen = i;
    auto [lo, hi] = range(line.subspan(chosen - 2, 3));
    Id previous = chosen;
    for (Id j = 2; hi - lo > 64 && j < line.size(); ++j) {
      if (j == previous)
        continue;
      auto [start, stop] = range(line.subspan(j - 2, 3));
      if (stop - start < hi - lo) {
        chosen = j;
        lo = start;
        hi = stop;
      }
    }
    for (Id i = lo; i < hi; ++i) {
      Id site = sites[i];
      if (site < chosen + 2)
        continue;
      Id start = site - chosen;
      if (start + line.size() <= words.size() &&
          !std::memcmp(&words[start], line.data(), line.size_bytes()))
        return true;
    }
    return false;
  }
};

class Supplied {
  Words text;
  std::unordered_map<Id, std::vector<Id>> used;

public:
  explicit Supplied(Words source) : text(source) {}
  void advance(Id p, bool new_page) {
    if (new_page)
      used.clear();
    used[text[p]].push_back(p);
  }
  bool initial(Id word) const { return used.at(word).size() == 1; }
  bool contains(Words line) const {
    auto found = used.find(line.back());
    if (found == used.end())
      return false;
    for (Id q : found->second)
      if (q + 1 >= line.size() && !std::memcmp(&text[q + 1 - line.size()],
                                               line.data(), line.size_bytes()))
        return true;
    return false;
  }
};

struct Direct {
  const Training &t;
  const Supplied &prior;
  bool seen(Words line) const {
    return prior.contains(line) || t.contains(line);
  }
  // Provide the last visible position first, followed by the proposed answer.
  // For an adjacent pair check both orientations with the same cut.
  struct Evidence {
    std::array<Id, 6> widths{};
    Id longest = 0, crossed = 0, missing = 0, reverse_t = 0, reverse_local = 0;
    Id parts() const {
      std::array<Id, 7> best{};
      for (Id j = 1; j <= 6; ++j) {
        best[j] = 8;
        for (Id i = 0; i < j; ++i)
          if (j - i <= widths[j - 1])
            best[j] = std::min(best[j], best[i] + 1);
      }
      return best[6] <= 6 ? best[6] : 0;
    }
  };
  Evidence read(Words seq) const {
    need(seq.size() == 2 || seq.size() == 7, "Malformed question");
    Evidence v;
    for (Id i = 1; i < seq.size(); ++i) {
      Id n = 0;
      while (n <= i && seen(seq.subspan(i - n, n + 1)))
        ++n;
      need(n, "Unattested spelling from the writer");
      v.widths[i - 1] = n;
      v.longest = std::max(v.longest, std::min(n, i));
      if (n > i)
        v.crossed = i;
      if (n < 2) {
        Id bit = 1u << (i - 1);
        v.missing |= bit;
        std::array<Id, 2> reversed{seq[i], seq[i - 1]};
        if (t.contains(reversed))
          v.reverse_t |= bit;
        if (prior.contains(reversed))
          v.reverse_local |= bit;
      }
    }
    return v;
  }
};
} // namespace audit
