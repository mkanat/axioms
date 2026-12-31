// Evidence used only after all decisions have been issued.
#pragma once
#include "ledger.hpp"

namespace revision {
struct Seen {
  // Longest exact ending in either training version or previously in
  // this paragraph without overlap. The old lead has its own column in
  // the independent literal ledger.
  Id old_train, current_train, earlier, overlap_one;
  bool join_fresh(Id width) const {
    return std::max({old_train, current_train, overlap_one}) < width;
  }
  bool fresh(Id width) const {
    return std::max({old_train, current_train, earlier}) < width;
  }
};
struct Page {
  Id past, current;
};

class Exposure {
  Leads training;
  Posting a, b;

public:
  explicit Exposure(const Path &folder)
      : training(folder), a(folder, "old", training.old),
        b(folder, "current", training.current) {}
  Seen widths(Span words) const {
    return {a.ending(training.old.words.view(), words).left,
            b.ending(training.current.words.view(), words).left, 0, 0};
  }
  // Treat X→Y as exposed even if the two intervals are far apart.
  // Search the less frequent side first. A nonzero answer points to
  // an entire matching training pair, regardless of its alignment.
  Id together(Span x, Span y) const {
    auto now = b.ending(training.current.words.view(), y);
    if (now.left < y.size())
      return 0;
    if (x.empty())
      return training.current.row_at(now.positions.front()) + 1;
    auto past = a.ending(training.old.words.view(), x);
    if (past.left < x.size())
      return 0;
    bool left = past.positions.size() < now.positions.size();
    Span at = left ? past.positions : now.positions;
    auto &source = left ? training.old : training.current;
    auto &target = left ? training.current : training.old;
    Span pattern = left ? y : x;
    for (auto p : at) {
      Id page = source.row_at(p);
      auto text = target.row(page);
      if (std::search(text.begin(), text.end(), pattern.begin(),
                      pattern.end()) != text.end())
        return page + 1;
    }
    return 0;
  }
  bool new_to_training(Span words) const {
    auto z = widths(words);
    return std::max(z.old_train, z.current_train) < words.size();
  }
  bool new_to_writer(Span words, Span past, Span visible) const {
    auto missing = [&](Span text) {
      return std::search(text.begin(), text.end(), words.begin(),
                         words.end()) == text.end();
    };
    return missing(past) && missing(visible) && new_to_training(words);
  }
};
} // namespace revision
