// A nominated displacement d stands for the next six positions at a+d
// in the supplied older text. No author continuation enters the nomination.
#include "exchanges.hpp"
#include <iostream>

using namespace revision;
using Field = Id Basis::*;
constexpr std::array<Field, 14> fields{
    &Basis::direct,         &Basis::pivots,       &Basis::unrelated,
    &Basis::double_support, &Basis::forward,      &Basis::backward,
    &Basis::other,          &Basis::alternatives, &Basis::placed,
    &Basis::reversed,       &Basis::unplaced,     &Basis::paired,
    &Basis::shared,         &Basis::independent};

struct Proposed {
  Question q;
  std::array<Id, fields.size()> decisions{};
};
static_assert(sizeof(Proposed) == 90 * sizeof(Id));

Id choose(const Question &q, Field field) {
  Id selected = 0;
  std::tuple<Id, Id> best{};
  for (Id d = 1; d <= 3; ++d) {
    Id support = q.support[d - 1].*field;
    auto key = std::tuple(support, missing - distance(d, q.gap));
    if (support && key > best) {
      selected = d;
      best = key;
    }
  }
  return selected;
}

int main(int argc, char **argv) try {
  require(argc == 4, "Expected training folder, question folder and output");
  File<Observation> table(Path(argv[1]) / "exchanges");
  Leads next(argv[2]);
  Binary out(argv[3]);
  Id n = 0, offered = 0, direct = 0, inferred = 0, free = 0;
  for (Id i = 0; i < next.current.rows(); ++i) {
    auto now = next.current.row(i);
    auto old = next.old.row(i);
    Trace trace(old);
    for (Id word : now) {
      trace.add(word);
      auto q = ask_about(table.view(), old, now.first(trace.cut()),
                         trace.anchor().a, trace.gap());
      q.number = n++;
      if (!q.available)
        continue;
      ++offered;
      Proposed record{q};
      for (Id j = 0; j < fields.size(); ++j)
        record.decisions[j] = choose(q, fields[j]);
      direct += record.decisions[0] != 0;
      inferred += !record.decisions[0] && record.decisions[1];
      free += !record.decisions[0] && record.decisions[2];
      out.add(record);
    }
  }
  out.close();
  std::cout << n << " cuts, " << offered << " possible intervals, " << direct
            << " observed, " << inferred
            << " proposed through a third spelling, " << free
            << " with disjoint edges\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
