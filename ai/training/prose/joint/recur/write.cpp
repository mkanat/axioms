// Prepare independent starts. Only the completed comparison panel sees
// author words after an opening. The reader itself sees just the prefix.
#include "record.hpp"
#include <cstring>
#include <iostream>

namespace {
using namespace reapply;
template <class T> bool equal_record(const T &a, const T &b) {
  return std::memcmp(&a, &b, sizeof(T)) == 0;
}

struct Trigger {
  File<Written> records;
  Id at = 0, prior = missing;
  explicit Trigger(const Path &file) : records(file) {}
  const Written *next(Id request) {
    if (at == records.size() || records[at].number != request)
      return nullptr;
    return &records[at++];
  }
  bool first(Id page) {
    if (prior == page)
      return false;
    prior = page;
    return true;
  }
};

void verify(const Council &proposal, Span words, const Literal &one,
            const gap::Decision &gap, const Written *column,
            const Written *whole) {
  if (!equal_record(proposal.one, one) || !equal_record(proposal.gap, gap))
    throw std::runtime_error("Earlier ballot disagrees");
  for (bool first : {false, true}) {
    const auto &a = proposal.move(first);
    auto expected = first ? column : whole;
    if (bool(expected) != bool(a && a->accepted()) ||
        (expected && a->transferred(words) != expected->proposal))
      throw std::runtime_error("Confirmed transfer disagrees");
  }
}

void run(Source s, const Path &gap_file, const Path &exchange, bool pilot,
         const Path &dest) {
  Writer generator(s.root);
  Text target(s.target());
  File<Literal> one(s.table("literal", "one"));
  File<Id> pages(s.target() / "pages");
  File<gap::Answer> gap(gap_file);
  Trigger whole(exchange / "whole.replies"), next(exchange / "column.replies");
  Binary replies(dest), traces(dest.string() + ".trace");
  Id pos = 0, count = 0;
  std::array<Id, 3> kinds{};
  for (Id row = 0; row < target.rows(); ++row) {
    Id page = pages[row];
    auto text = target.row(row);
    for (Id cut = 1; cut <= text.size(); ++cut) {
      Id i = target.starts[row] + cut - row - 3;
      auto x = whole.next(i), y = next.next(i);
      Id flags = !(i * 11400714819323198485ULL >> (pilot ? 58 : 54));
      if (x && whole.first(page))
        flags |= 2;
      if (y && next.first(page))
        flags |= 4;
      if (!flags)
        continue;
      while (pos < gap.size() && gap[pos].request < i)
        ++pos;
      auto raw = pos < gap.size() && gap[pos].request == i
                     ? gap[pos].choices[gap::joint]
                     : gap::Decision{};
      auto first = generator.begin(text.first(cut));
      verify(first, generator.text(), one[i], raw, y, x);
      auto result = generator.continue_from(i, flags, first);
      replies.add(result);
      traces.add(generator.trace());
      for (Id k = 0; k < kinds.size(); ++k)
        kinds[k] += (flags >> k) & 1;
      if (++count % 5000 == 0)
        std::cout << count << " openings\n" << std::flush;
    }
  }
  replies.close();
  traces.close();
  require(next.at == next.records.size() && whole.at == whole.records.size(),
          "Unconsumed evidence");
  std::cout << count << " starts, " << kinds[0] << " sampled, " << kinds[1]
            << " first whole, " << kinds[2] << " first column, "
            << generator.queries() << " actual readings\n";
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 7, "Expected base split gap exchange pilot out");
  run({argv[1], argv[2]}, argv[3], argv[4], bool(std::stoul(argv[5])), argv[6]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
