// Count paired changes at +1 or for six real positions. This pass may read
// the author's words and screens. The writing processes see neither.
#pragma once
#include "select.hpp"
#include <ostream>

namespace gap_scoring {
using namespace gap;
using Name = std::string_view;
struct Check {
  Id page, row, cut;
  Reply truth;
  bool six;
  bool same(Reply a, Reply b, bool whole) const {
    return whole ? a == b : a.front() == b.front();
  }
};

struct Total {
  Id n = 0, hit = 0;
  void consider(bool right) {
    n++;
    hit += right;
  }
};

struct Panel {
  Id n = 0, changed = 0, previous = missing, pages = 0;
  Id before = 0, after = 0, gain = 0, loss = 0, ahead = 0, behind = 0;
  int delta = 0, high = 0, low = 0;
  void close() {
    ahead += delta > 0;
    behind += delta < 0;
    high = std::max(high, delta);
    low = std::min(low, delta);
    delta = 0;
  }
  void add(Id page, bool from, bool to, bool different) {
    if (page != previous) {
      close();
      previous = page;
      pages++;
    }
    n++;
    changed += different;
    before += from;
    after += to;
    gain += to && !from;
    loss += from && !to;
    delta += int(to) - int(from);
  }
  static void header(std::ostream &out) {
    out << "horizon\tgroup\tmethod\tn\tpages\tchanged\tbefore\tafter\tgain\tlos"
           "s"
           "\tup\tdown\tlargest\tsmallest\tall_n\tall_before\tall_after\n";
  }
  void show(std::ostream &out, bool whole, Name group, Name name, Total base) {
    close();
    require(before + gain == after + loss && n >= changed &&
                changed >= gain + loss && pages >= ahead + behind &&
                base.n >= n && base.hit >= loss,
            "Impossible paired counts");
    out << (whole ? 6 : 1) << '\t' << group << '\t' << name << '\t' << n << '\t'
        << pages << '\t' << changed << '\t' << before << '\t' << after << '\t'
        << gain << '\t' << loss << '\t' << ahead << '\t' << behind << '\t'
        << high << '\t' << low << '\t' << base.n << '\t' << base.hit << '\t'
        << base.hit + gain - loss << '\n';
  }
};

struct Adjustments {
  File<Written> changes;
  Id at = 0;
  explicit Adjustments(const Path &path) : changes(path) {}
  Reply reuse(Id i, Reply prior) {
    if (at < changes.size() && changes[at].number == i)
      return changes[at++].proposal;
    return prior;
  }
  void done() const { require(at == changes.size(), "Unconsumed control"); }
};
} // namespace gap_scoring
