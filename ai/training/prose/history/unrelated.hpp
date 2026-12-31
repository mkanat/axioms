#pragma once
#include "history.hpp"
namespace history {
// Rebuild exactly the previously chosen unrelated prefix. Its last partial
// paragraph need only expose the remaining 6-j positions of the new reply.
struct Unrelated {
  File<Id> starts;
  View text;
  Id source = missing, row = 0, first = 0, next = 0, n = 0;

  Unrelated(const Files &f, View train)
      : starts(f.index() / "starts"), text(train) {}
  template <class Index> void start(Counterpart from, Index &index) {
    if (!from.words || from.first != source || n > from.words) {
      source = from.first;
      row = source;
      n = 0;
      next = first = starts[row];
      index.clear();
    }
    while (n < from.words) {
      Id end = starts[row + 1] - 1;
      Id step = std::min(end - next, from.words - n);
      index.add(text, next, next + step, row);
      next += step;
      n += step;
      if (next == end) {
        ++row;
        first = next = end + 1;
      }
    }
  }
};
} // namespace history
