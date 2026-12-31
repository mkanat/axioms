// Evaluation only. At every endpoint of an author continuation, ask whether
// each earlier occurrence of that Mass was visible at the original cut.
#pragma once
#include "tables.hpp"
#include <unordered_map>
namespace audit {

constexpr Id cap = 38; // six real positions plus up to 32 on the left
using Length = std::uint8_t;
using Widths = std::array<Length, 6>;
constexpr Id train_seen = 1, earlier_seen = 2, opening_seen = 4;
constexpr std::array sets{"absent", "T", "E", "TE", "P", "TP", "EP", "TEP"};
constexpr std::array left_bins{"absent",
                               "alone",
                               "one",
                               "two",
                               "three_to_five",
                               "six_to_eleven",
                               "twelve_to_thirty_one",
                               "thirty_two_plus"};
constexpr Id extension(Id width, Id required) {
  if (width < required)
    return 0;
  Id k = width - required;
  return k < 3 ? k + 1 : k < 6 ? 4 : k < 12 ? 5 : k < 32 ? 6 : 7;
}

struct Entry {
  Length training = 0;
  Length earlier = 0;
  Widths prefix{};
};
struct At {
  Id t, e, p;
  Id available() const { return std::max({t, e, p}); }
  Id sources(Id n) const {
    return (t >= n ? train_seen : 0) | (e >= n ? earlier_seen : 0) |
           (p >= n ? opening_seen : 0);
  }
};

class Prior {
  std::unordered_map<Id, std::vector<Id>> uses;
  std::vector<Entry> current;

public:
  void clear() { uses.clear(); }
  void paragraph(Words text, Id first, Id stop,
                 std::span<const Origin> literal) {
    need(first < stop && stop - first == literal.size() && text[stop] == 0,
         "Incorrect paragraph");
    current.clear();
    for (Id q = first; q < stop; ++q) {
      Entry entry;
      entry.training = std::min(literal[q - first][0], cap);
      auto &history = uses[text[q]];
      for (Id k : history) {
        Id n = 1;
        while (n < cap && text[k - n] && text[k - n] == text[q - n])
          ++n;
        // Earlier complete paragraphs are entirely available. In the same
        // paragraph the earlier copy must end at least d positions behind q.
        Length &last =
            k < first ? entry.earlier : entry.prefix[std::min(q - k, 6u) - 1];
        if (n > last)
          last = static_cast<Length>(n);
      }
      history.push_back(q);
      for (Id d = 5; d > 0; --d)
        entry.prefix[d - 1] = std::max(entry.prefix[d - 1], entry.prefix[d]);
      current.push_back(entry);
    }
  }
  bool first_here(Id offset) const {
    auto &obs = current.at(offset);
    return !obs.earlier && !obs.prefix[0];
  }
  At get(Id offset, Id step) const {
    const auto &h = current.at(offset + step);
    return {h.training, h.earlier, h.prefix[step - 1]};
  }
};

// At each endpoint a matching suffix of size r attests every shorter
// suffix ending there. Remove the longest such suffix and repeat. Trimming
// the end of any cover of the full sequence still covers what remains, so
// this cannot use more pieces than an optimal cover.
inline Id pieces(const Widths &widths) {
  Id count = 0;
  for (Id end = 6; end;) {
    Id size = widths[end - 1];
    if (!size)
      return 0;
    end -= std::min(end, size);
    ++count;
  }
  return count;
}

struct Profile {
  Widths widths{};
  Id longest = 0, following = 0, missing = 0;
  void add(Id step, Id width) {
    widths[step - 1] = static_cast<Length>(std::min(width, cap));
    longest = std::max(longest, std::min(width, step));
    if (width > step)
      following = step;
    if (width < 2)
      missing |= 1u << (step - 1);
  }
  Id interior() const { return std::popcount(missing >> 1); }
};

struct Range {
  Profile t, any;
  Id sources = 0;
  explicit Range(const Prior &prior, Id offset) {
    for (Id j = 1; j <= 6; ++j) {
      At a = prior.get(offset, j);
      t.add(j, a.t);
      any.add(j, a.available());
      if (j == 6)
        sources = a.sources(6);
    }
  }
};
} // namespace audit
