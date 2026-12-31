// Collect every short interval between nominated endpoints with source
// addresses.
#include "rows.hpp"

struct Row {
  Id start = 0, mask = 0;
  Id at(Id word) const { return start + ((word * 2654435769U) & mask); }
};

struct Table {
  std::vector<Row> origins;
  std::vector<Pair> cells;
  explicit Table(const std::string &path) {
    std::ifstream in(path);
    std::vector<Pair> pairs;
    Words counts;
    Id x, y;
    while (in >> x >> y) {
      if (!x || !y || x == y || pairs.size() + 1 >= (1U << 28))
        throw std::runtime_error("Invalid pair");
      pairs.push_back({x, y});
      if (std::max(x, y) >= counts.size())
        counts.resize(std::max(x, y) + 1);
      ++counts[x];
      ++counts[y];
    }
    if (!in.eof() || pairs.empty())
      throw std::runtime_error("No pairs");
    origins.resize(counts.size());
    Id next = 0;
    for (size_t i = 0; i < counts.size(); ++i) {
      if (!counts[i])
        continue;
      auto size = std::bit_ceil(counts[i] * 2);
      origins[i] = {next, size - 1};
      next += size;
    }
    cells.resize(next);
    Id tag = 0;
    for (auto [a, b] : pairs) {
      tag += 16;
      insert(a, b, tag);
      insert(b, a, tag | 8U);
    }
  }
  void insert(Id x, Id y, Id tag) {
    const Row &r = origins[x];
    Id i = r.at(y);
    while (cells[i][0]) {
      if (cells[i][0] == y)
        throw std::runtime_error("Repeated pair");
      i = r.start + ((i - r.start + 1) & r.mask);
    }
    cells[i] = {y, tag};
  }
  Id tag(Row r, Id y) const {
    Id i = r.at(y);
    while (cells[i][0]) {
      if (cells[i][0] == y)
        return cells[i][1];
      i = r.start + ((i - r.start + 1) & r.mask);
    }
    return 0;
  }
};

std::uint64_t observe(const Table &table, const Words &words, Id book, Id start,
                      std::ostream &output) {
  std::uint64_t count = 0;
  for (Id i = 0; i < words.size(); ++i) {
    const auto x = words[i];
    if (x >= table.origins.size())
      continue;
    const Row row = table.origins[x];
    if (!row.mask)
      continue;
    // A zero token terminates every paragraph, including the final one.
    for (Id d = 1; d <= radius && words[i + d]; ++d) {
      const Id t = table.tag(row, words[i + d]);
      if (!t)
        continue;
      Interval rec{t | d, book, start + i};
      if (i)
        rec.left = words[i - 1];
      if (rec.left && i > 1)
        rec.further_left = words[i - 2];
      rec.right = words[i + d + 1];
      if (rec.right)
        rec.further_right = words[i + d + 2];
      std::copy_n(words.begin() + i + 1, d - 1, rec.between);
      output.write(reinterpret_cast<const char *>(&rec), sizeof rec);
      ++count;
    }
  }
  return count;
}

int main(int argc, char **argv) {
  if (argc != 6)
    throw std::runtime_error(
        "Expected PG text, book starts, pairs, output and keep");
  Table table(argv[3]);
  std::ifstream text(argv[1], std::ios::binary), starts(argv[2]);
  std::ofstream out(argv[4], std::ios::binary);
  std::ifstream keep(argv[5]);
  Id book = 0, start, stop;
  if (!(starts >> start))
    throw std::runtime_error("Missing book starts");
  text.seekg(static_cast<std::streamoff>(start) * sizeof(Id));
  Words words;
  std::uint64_t count = 0;
  while (starts >> stop) {
    if (stop <= start)
      throw std::runtime_error("Invalid book boundary");
    words.resize(stop - start);
    if (!text.read(reinterpret_cast<char *>(words.data()),
                   words.size() * sizeof(Id)) ||
        words.back() != 0)
      throw std::runtime_error("Missing book end");
    Id active;
    if (!(keep >> active) || active > 1)
      throw std::runtime_error("No book assignment");
    if (active)
      count += observe(table, words, book, start, out);
    ++book;
    start = stop;
    if (book % 2000 == 0)
      std::cerr << book << " books, " << count << " intervals\n";
  }
  out.close();
  keep >> std::ws;
  if (!out || !starts.eof() || !book || !keep.eof())
    throw std::runtime_error("Incomplete scan");
  std::cout << book << " books, " << count << " intervals\n";
}
