// Verify that transferring a position actually depends on that position,
// even if many training witnesses could supply the same visible word.
#include "ledger.hpp"
#include <iostream>

using namespace revision;
constexpr Id fresh = marker - 1;

namespace {
bool replace_one(Archive &archive, Span old, Span prefix, Id index, Id changed,
                 const Record &r, Reply expected) {
  if (index >= old.size() ||
      std::ranges::find(prefix, old[index]) != prefix.end())
    return false;
  if (std::ranges::find(old, fresh) != old.end() ||
      std::ranges::find(prefix, fresh) != prefix.end())
    throw std::runtime_error("Fresh ID is occupied");
  std::vector<Id> modified(old.begin(), old.end());
  modified[index] = fresh;
  Trace trace(modified);
  for (Id w : prefix)
    trace.add(w);
  auto issued = ask(archive, modified, prefix, trace);
  auto &t = issued.record;
  require(t.anchor == r.anchor && t.gap == r.gap && t.n1 == r.n1 &&
              t.l1 == r.l1 && t.r1 == r.r1 && t.site == r.site &&
              t.current == r.current && t.before == r.before &&
              t.resume == r.resume,
          "Control positions changed");
  if (changed < horizon) {
    require(expected[changed] == old[index], "Marker and older Mass disagree");
    expected[changed] = fresh;
  }
  require(issued.responses[marked] == expected,
          "Unrelated reply positions changed");
  return true;
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 3, "Expected training and question folders");
  Archive archive(argv[1]);
  Leads query(argv[2]);
  Issued ledger(Path(argv[2]) / "written");
  Id accepted = 0, changed = 0, control = 0, n = 0, pages = 0;
  std::array<Id, horizon> at{};
  for (Id row = 0; row < query.current.rows(); ++row) {
    auto old = query.old.row(row), now = query.current.row(row);
    bool active = false;
    for (Id cut = 1; cut <= now.size(); ++cut, ++n) {
      auto r = ledger.receipts[n].record;
      if (!(r.flags & 1) || r.before == horizon)
        continue;
      ++accepted;
      // Keep even the first mismatching column fixed and replace a Mass
      // absent from the opening. This leaves every alignment observable.
      Id next = r.anchor + r.resume;
      Id safe = r.anchor + r.r1 + 1;
      Id stop = next + horizon - r.before;
      for (Id p = std::max(next, safe); p < stop && p < old.size(); ++p) {
        Id j = r.before + p - next;
        if (!replace_one(archive, old, now.first(cut), p, j, r,
                         ledger.reply(n, marked)))
          continue;
        ++changed;
        ++at[j];
        active = true;
        for (Id q = stop; q < old.size(); ++q)
          if (replace_one(archive, old, now.first(cut), q, horizon, r,
                          ledger.reply(n, marked))) {
            ++control;
            break;
          }
        break;
      }
    }
    pages += active;
  }
  std::cout << "returns\tchanged\tpages\toutside";
  for (Id k = 1; k <= horizon; ++k)
    std::cout << "\tposition_" << k;
  std::cout << '\n'
            << accepted << '\t' << changed << '\t' << pages << '\t' << control;
  for (Id x : at)
    std::cout << '\t' << x;
  std::cout << '\n';
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
