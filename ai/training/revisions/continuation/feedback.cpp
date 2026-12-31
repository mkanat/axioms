#include "feedback.hpp"
#include <iostream>

using namespace revision;

namespace {
// Rotate whole older paragraphs of the same length. Current text never
// enters the permutation. Singleton lengths have no matched control.
std::vector<Id> rotation(const Text &past) {
  std::map<Id, std::vector<Id>> by_width;
  for (Id row = 0; row < past.rows(); ++row)
    by_width[past.row(row).size()].push_back(row);
  std::vector<Id> other(past.rows(), missing);
  for (const auto &[n, group] : by_width) {
    if (group.size() < 2)
      continue;
    for (Id k = 0; k < group.size(); ++k)
      other[group[k]] = group[(k + 1) % group.size()];
  }
  return other;
}

PanelDrafts write(Archive &archive, Span past, Span visible, Span other,
                  const Issued &ledger, Id number, Id flags, Id swapped) {
  Session session(archive, past, visible);
  PanelDrafts record{number, flags, swapped};
  for (Id j = 0; j < methods.size(); ++j) {
    auto method = methods[j];
    record.written[j] = session.generate(method, strides[j],
                                         ledger.reply(number, method), true);
  }
  record.written[old_copy] = session.straight();
  session.alternatives(record);
  if (!other.empty())
    record.written[wrong] =
        Session(archive, other, visible).generate(marked, 6);
  else
    record.written[wrong].reason = skipped;
  return record;
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 3, "Expected training and question folders");
  Archive archive(argv[1]);
  Leads data(argv[2]);
  Path output = Path(argv[2]) / "written";
  Issued ledger(output);
  Binary drafts(output / "drafts");
  Id n = 0, total = 0;
  auto others = rotation(data.old);
  for (Id row = 0; row < data.old.rows(); ++row) {
    auto past = data.old.row(row), now = data.current.row(row);
    Id seen = 0;
    for (Id cut = 1; cut <= now.size(); ++cut, ++n) {
      auto c = ledger.receipts[n].record;
      Id flags = cut == 5 ? fifth : 0;
      if (c.state)
        flags |= difference;
      if (c.flags & 1) {
        flags |= pair;
        if (ledger.reply(n, marked) != ledger.reply(n, base))
          flags |= switch_reply;
      }
      flags &= ~seen;
      seen |= flags;
      if (!flags)
        continue;
      Id other = others[row];
      drafts.add(write(archive, past, now.first(cut),
                       other == missing ? Span{} : data.old.row(other), ledger,
                       n, flags, other));
      ++total;
    }
    if ((row + 1) % 2500 == 0)
      std::cerr << row + 1 << " pages, " << total << " prompts\n";
  }
  drafts.close();
  std::cout << n << " positions, " << total << " prompts, " << writers
            << " writers\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
