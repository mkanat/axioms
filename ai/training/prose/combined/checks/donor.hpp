#pragma once
#include "presence.hpp"
#include "tables.hpp"
namespace audit {
using Byte = std::uint8_t;

// Read only public physical locations from the original component ledgers.
// We do not import the writer or score implementations.
struct Transfer {
  Id number, site, x, y, left, right;
  Byte w, v, h, flags;
  Id total, votes, decision;
  Six chosen, literal, late;
};
struct Choice {
  Id number, row, cut, frame, repeat;
  Byte w, b, c, reserved;
  std::array<Id, 24> fields;
  Id donor() const {
    return fields[20];
  } // move.first at field 29 in the ledger
};
struct Location {
  Id row, cut;
  Byte v, h, tier, reserved;
};
static_assert(sizeof(Transfer) == 112 && sizeof(Choice) == 120 &&
              sizeof(Location) == 12);

template <class T> const T &located(const Table<T> &data, Id n) {
  auto result = std::ranges::lower_bound(data.view(), n, {}, &T::number);
  need(result != data.view().end() && result->number == n,
       "Missing original vote");
  return *result;
}
inline bool occurs(Words text, Words part) {
  return !std::ranges::search(text, part).empty();
}

using Twelve = std::array<Id, 12>;
struct Exchange {
  Id donor, h;
  Words x, y;
  // donor is the final token of C. The earlier opening X is always
  // fully available to the writer, even when the six positions truncate it.
  Twelve continue_from(Words words, bool move) const {
    Twelve reply{};
    Id k = donor;
    for (Id j = 0; j < reply.size(); ++j) {
      if (move && j >= h && j < h + x.size()) {
        reply[j] = x[j - h];
        continue;
      }
      if (move && j == h + x.size())
        k += y.size();
      need(++k < words.size(), "Missing End after donor");
      reply[j] = words[k];
      if (!reply[j])
        break;
    }
    return reply;
  }
  Id change() const {
    return y.size() < x.size() ? 1 : y.size() == x.size() ? 2 : 4;
  }
};

struct Evidence {
  Table<Transfer> moves;
  Table<Choice> openings;
  Table<Location> locations;
  Table<Origin> literals;
  Table<Id> train_starts, train_pages, starts, pages, words;
  explicit Evidence(const Paths &p)
      : moves(p.file("returns", "one.all")),
        openings(p.file("opening", "votes")),
        locations(p.file("opening", "votes").parent_path() / "sites"),
        literals(p.file("literal", "one")),
        train_starts(p.training() / "starts"),
        train_pages(p.base() / "prose" / "train" / "pages"),
        starts(p.targets() / "starts"), pages(p.targets() / "pages"),
        words(p.targets() / "text") {}

  Words prefix(const NovelReply &q) const {
    Id start = starts[q.row], stop = q.n + q.row + 3;
    need(stop >= start + 3 && stop < starts[q.row + 1] &&
             q.page == pages[q.row],
         "Bad opening");
    return words.view().subspan(start, stop - start);
  }
  Words article(const NovelReply &q) const {
    auto b =
        std::ranges::lower_bound(pages.view(), q.page) - pages.view().begin();
    auto begin = starts[b];
    return words.view().subspan(begin, q.n + q.row + 3 - begin);
  }
  std::pair<Id, Id> original_page(Id donor) const {
    auto root = train_starts.view();
    auto row = std::ranges::upper_bound(root, donor) - root.begin() - 1;
    auto entries = train_pages.view();
    auto range = std::ranges::equal_range(entries, train_pages[row]);
    return {train_starts[range.begin() - entries.begin()],
            train_starts[range.end() - entries.begin()]};
  }

  Exchange selected(const NovelReply &q, Words training) const {
    auto prompt = prefix(q);
    if (q.method == confirmed) {
      auto &v = located(moves, q.n);
      need(v.decision & 1, "Return did not move");
      need(v.chosen == q.reply && v.x + v.w <= prompt.size() - 3,
           "Unconfirmed replacement");
      need(v.y + v.v <= v.site - 2, "Prior Y touched C");
      return {v.site, v.h, prompt.subspan(v.x, v.w),
              training.subspan(v.y, v.v)};
    }
    if (q.method == opening) {
      auto &v = located(openings, q.n);
      auto &site = locations[v.donor()];
      need(v.row == q.row && v.cut == prompt.size() && v.w + 3u <= v.cut &&
               site.v + 3u <= site.cut,
           "Invalid opening vote");
      return {train_starts[site.row] + site.cut - 1, site.h, prompt.first(v.w),
              training.subspan(train_starts[site.row], site.v)};
    }
    need(q.method == rest, "New six from an unsupported intervention");
    auto origin = literals[q.n][5];
    auto before = after(training, origin);
    Id h = 0;
    while (h < 6 && before[h] == q.reply[h])
      ++h;
    need(h < 5, "No observed replacement with a right flank");
    return {origin, h, Words(q.reply).subspan(h, 1),
            training.subspan(origin + 1 + h, 1)};
  }
};

inline bool prior_occurrence(Words text, Id site, Words y) {
  // Search earlier in this paragraph only, strictly before the triple.
  Id start = site - 2;
  while (text[start - 1])
    --start;
  return occurs(text.subspan(start, site - 2 - start), y);
}

inline void check(const Exchange &x, const NovelReply &q, Words c, Words all,
                  Words training) {
  need(x.h < 6 && x.x.size() && x.x.size() <= 5 && x.y.size() &&
           x.y.size() <= 5,
       "Span outside protocol");
  need(occurs(all, x.x) && !std::ranges::equal(x.x, x.y),
       "Unknown or unchanged exchange");
  need(std::ranges::equal(c, training.subspan(x.donor - 2, 3)),
       "Last three do not match");
  need(std::ranges::equal(x.y, training.subspan(x.donor + 1 + x.h, x.y.size())),
       "Wrong Y");
  auto full = x.continue_from(training, true);
  need(std::equal(q.reply.begin(), q.reply.end(), full.begin()),
       "Replacement differs from the written reply");
}

struct Further {
  Twelve reference{}, literal{}, moved{}, unchanged_offset{};
  Further(const Exchange &e, const NovelReply &q, const Evidence &context,
          Words training) {
    literal = e.continue_from(training, false);
    moved = e.continue_from(training, true);
    unchanged_offset = literal;
    std::ranges::copy(q.reply, unchanged_offset.begin());
    Id pos = q.n + q.row + 2;
    for (Id &x : reference) {
      x = context.words[++pos];
      if (!x)
        break;
    }
    need(bool(q.exact) ==
             std::equal(q.reply.begin(), q.reply.end(), reference.begin()),
         "Mismatch in continuation");
  }
};
} // namespace audit
