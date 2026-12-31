// No request table, author words or held-out index. Read isolated numeric
// openings. Expose both winning votes before the continuation is truncated.
#include "../record.hpp"
#include <iostream>

namespace {
using namespace reapply;

void report(Binary &out, const Council &a) {
  out.add(a.one);
  out.add(a.gap);
  out.add(a.marked.column.value_or(placement::Record{}));
  out.add(a.marked.whole.value_or(placement::Record{}));
  out.add(a.choices);
}

void inspect(const Path &base, const Path &queries, const Path &answers,
             bool challenge) {
  File<Id> input(queries);
  Binary out(answers);
  Writer writing(base);
  for (size_t p = 0; p < input.size();) {
    Id number = input[p++], flags = input[p++], n = input[p++];
    require(n && p + n <= input.size(), "Incomplete opening");
    auto visible = input.view().subspan(p, n);
    p += n;
    if (!challenge) {
      report(out, writing.begin(visible));
      continue;
    }
    // Vary the physical memory after the prefix and change both metadata
    // fields. Compare every field except those two in the Python check.
    std::vector<Id> nearby(visible.begin(), visible.end());
    for (Id j = 0; j < 7; ++j)
      nearby.push_back(1 + (number + j) % 100);
    auto first = writing.begin(Span(nearby).first(n));
    out.add(writing.continue_from(number ^ 0xaaaaaaaa, flags ^ 7, first));
  }
  out.close();
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 5, "Provide base, isolated queries, output, challenge flag");
  inspect(argv[1], argv[2], argv[3], bool(std::stoul(argv[4])));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
