// Audit gapped decisions independently by visiting occurrence postings.
// The program never receives expected answers or training witnesses.
#include "lookup.hpp"
#include <array>
#include <iostream>

namespace {
using prose::File;
using prose::Id;
using prose::Path;
using prose::Span;
using Question = std::array<Id, 17>;
using Answer = std::array<Id, 2>;

void search(const Path &path, std::span<const Question> questions, Id cap,
            prose::Binary &out) {
  File<Id> text(path / "text"), counts(path / "counts"),
      positions(path / "positions");
  // Small sparse reads. Avoid bulk readahead on shared training files.
  for (auto table : {text.view(), counts.view(), positions.view()})
    madvise(const_cast<Id *>(table.data()), table.size_bytes(), MADV_RANDOM);
  joint::Lookup db(text.view(), counts.view(), positions.view());
  for (auto &q : questions) {
    Span pattern(q);
    while (!pattern.empty() && pattern.back() == 0)
      pattern = pattern.first(pattern.size() - 1);
    Id n = db.project(pattern).postings.size();
    Id first = n > cap ? prose::missing : 0;
    if (n <= cap)
      db.each(pattern, [&](Id start) {
        if (!first || start < first)
          first = start;
        return true;
      });
    out.add(Answer{n, first});
  }
}
} // namespace

int main(int argc, char **argv) try {
  prose::require(argc == 5, "Usage: spot INDEX QUESTIONS CAP OUTPUT");
  File<Question> queries(argv[2]);
  Id cap = std::stoul(argv[3]);
  prose::Binary out(argv[4]);
  // Release this process's mappings between batches.
  for (std::size_t i = 0; i < queries.size(); i += 64)
    search(argv[1],
           queries.view().subspan(
               i, std::min<std::size_t>(64, queries.size() - i)),
           cap, out);
  out.close();
  return 0;
} catch (const std::exception &error) {
  std::cerr << error.what() << '\n';
  return 1;
}
