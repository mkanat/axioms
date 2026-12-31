// Gather every alphabetic origin before asking any question of an example.
// Temporary partitions bound memory while retaining the exact book order.
#include "rows.hpp"
#include <limits>

constexpr Count part_rows = 12000000;
constexpr Id impossible = std::numeric_limits<Id>::max();

struct Slot {
  Id origin;
  Row row;
};
static_assert(sizeof(Slot) == sizeof(Id) + sizeof(Row));

struct Sample {
  Id uses;
  Id size;
  Id seen = 0;
  Id kept = 0;
  Id next = size ? midpoint(uses, size, 0) : impossible;

  bool take() {
    if (seen++ != next)
      return false;
    ++kept;
    next = kept < size ? midpoint(uses, size, kept) : impossible;
    return true;
  }
};

struct Partition {
  Path path;
  Count begin;
  Count end;
  std::ofstream out;

  Partition(Path path, Count begin)
      : path(path), begin(begin), end(begin), out(path, std::ios::binary) {
    require(bool(out), "cannot create temporary table");
  }

  void finish(std::ofstream &table, std::vector<Count> &cursor) {
    out.close();
    require(bool(out), "writing temporary table");
    std::ifstream file(path, std::ios::binary);
    std::vector<Row> sorted(end - begin);
    Slot s;
    Count n = 0;
    while (file.read(reinterpret_cast<char *>(&s), sizeof(s))) {
      auto p = cursor.at(s.origin)++;
      require(begin <= p && p < end, "wrong origin partition");
      sorted[p - begin] = s.row;
      ++n;
    }
    require(file.eof() && !file.gcount() && n == sorted.size(),
            "incomplete partition");
    file.close();
    table.write(reinterpret_cast<char *>(sorted.data()), n * sizeof(Row));
    require(bool(table), "writing aligned observations");
    std::filesystem::remove(path);
  }
};

int main(int argc, char **argv) {
  require(argc == 3, "expected work folder, book stream");
  Path work = argv[1];
  auto alpha = load<unsigned char>(work / "alpha.bin");
  std::vector<Id> uses(alpha.size());
  books(argv[2], work / "books.tsv", alpha.size(),
        [&](bool use, bool, const std::vector<Id> &row) {
          if (use)
            for (auto w : row)
              ++uses[w];
        });
  dump(work / "exposure.bin", uses);
  auto starts = index_rows(alpha, uses);
  dump(work / "records.bin", starts);
  std::vector<Partition> parts;
  std::vector<Id> part;
  std::vector<Sample> samples;
  part.reserve(uses.size());
  samples.reserve(uses.size());
  Count centers = 0, total = 0;
  for (Id w = 0; w < uses.size(); ++w) {
    auto size = Id(starts[w + 1] - starts[w]);
    if (parts.empty() || starts[w + 1] - parts.back().begin > part_rows)
      parts.emplace_back(
          work / ("part-" + std::to_string(parts.size()) + ".bin"), starts[w]);
    parts.back().end = starts[w + 1];
    part.push_back(parts.size() - 1);
    samples.push_back(Sample{uses[w], size});
    if (size) {
      ++centers;
      total += uses[w];
    }
  }
  std::cout << "alphabetic origins " << centers << " uses " << total << " rows "
            << starts.back() << " temporary parts " << parts.size()
            << std::endl;
  books(argv[2], work / "books.tsv", alpha.size(),
        [&](bool use, bool, const std::vector<Id> &row) {
          if (!use)
            return;
          for (std::size_t i = 0; i < row.size(); ++i) {
            Id w = row[i];
            if (!samples[w].take())
              continue;
            Slot s{w, around(row, i)};
            parts[part[w]].out.write(reinterpret_cast<const char *>(&s),
                                     sizeof(s));
          }
        });
  for (auto &s : samples)
    require(s.seen == s.uses && s.kept == s.size, "wrong sample size");
  auto cursor = starts;
  std::ofstream result(work / "positions.bin", std::ios::binary);
  for (auto &partition : parts)
    partition.finish(result, cursor);
  result.close();
  require(bool(result), "writing positions");
  for (Id w = 0; w < uses.size(); ++w)
    require(cursor[w] == starts[w + 1], "row count mismatch");
}
