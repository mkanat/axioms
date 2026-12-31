// Keep an exact record of all the column comparisons these uses need.
// The shard is scanned once, with six overlapping words at each block edge.
// Counts reserve each panel's place in the file before the first block.
#include "row.hpp"

struct Writer {
  Lookup tags;
  Word expected = 0, sent = 0, end = 0;
  std::streamoff position = 0;
  std::vector<Row> rows;

  void start(std::ofstream &out, Word n) {
    expected = n;
    out.write(reinterpret_cast<const char *>(&n), sizeof(n));
    position = out.tellp();
    out.seekp(position + std::streamoff(n) * sizeof(Row));
  }
  void flush(std::ofstream &out) {
    if (rows.empty())
      return;
    sent += rows.size();
    if (sent > expected)
      throw std::runtime_error("Surplus records");
    out.seekp(position);
    out.write(reinterpret_cast<const char *>(rows.data()),
              rows.size() * sizeof(Row));
    position = out.tellp();
    rows.clear();
  }
  void add(std::ofstream &out, Word p, const Word *text, Word next, Word stop) {
    Row row{};
    row.position = p;
    if (p >= end) {
      row.position |= first_on_page;
      end = stop;
    }
    row.next = next;
    for (int i = 1; i <= radius && text[-i]; ++i)
      row.code[radius - i] = tags[text[-i]];
    for (int i = 1; i <= radius && text[i]; ++i)
      row.code[radius + i - 1] = tags[text[i]];
    rows.push_back(row);
    if (rows.size() == 2048)
      flush(out);
  }
};

void record(const std::string &directory, const std::string &work,
            const std::vector<Panel> &panels, const std::string &path) {
  auto common = read_words(work + ".ids"), ends = read_words(work + ".pages"),
       bounds = read_words(directory + "/counts");
  if (common.size() + 1 != bounds.size() || ends.back() >= first_on_page)
    throw std::runtime_error("Unexpected index");
  std::vector<Word> local(*std::max_element(common.begin(), common.end()) + 1),
      handler(common.size());
  for (Word n = 0; n < common.size(); ++n)
    local[common[n]] = n;
  std::vector<Writer> writers(panels.size());
  std::ofstream out(path, std::ios::binary);
  for (Word k = 0; k < panels.size(); ++k) {
    auto &q = panels[k];
    auto &writer = writers[k];
    Byte tag = 0;
    for (auto &line : q)
      for (auto t : line) {
        ++tag;
        if (t.mass < local.size() && local[t.mass])
          writer.tags.add(local[t.mass], tag);
      }
    Word center = q[0][radius].mass;
    Word w = center < local.size() ? local[center] : 0;
    if (w) {
      if (handler[w])
        throw std::runtime_error("Repeated central spelling");
      handler[w] = k + 1;
    }
    writer.start(out, bounds[w + 1] - bounds[w]);
  }
  constexpr Word block = 1u << 22;
  std::ifstream source(directory + "/text", std::ios::binary);
  Word page = 0;
  for (Word lo = 0; lo < ends.back(); lo += block) {
    Word hi = std::min(ends.back(), lo + block), base = lo ? lo - radius : 0,
         stop = std::min(ends.back(), hi + radius);
    source.seekg(base * sizeof(Word));
    auto text = read_values<Word>(source, stop - base);
    for (Word p = lo; p < hi; ++p) {
      Word k = handler[text[p - base]];
      if (!k)
        continue;
      while (p >= ends[page])
        ++page;
      auto *t = text.data() + (p - base);
      writers[k - 1].add(out, p, t, common[t[1]], ends[page]);
    }
  }
  std::uint64_t total = 0;
  for (auto &writer : writers) {
    writer.flush(out);
    if (writer.sent != writer.expected)
      throw std::runtime_error("Incomplete records");
    total += writer.sent;
  }
  out.close();
  if (!out)
    throw std::runtime_error("Failed output");
  std::cout << path << ' ' << total << " observed positions" << std::endl;
}

int main(int argc, char **argv) {
  if (argc != 5)
    throw std::runtime_error("Expected folder, split.seed, shard, index");
  std::string root = std::string(argv[1]) + "/", batch = root + argv[2],
              part = argv[3];
  record(argv[4], root + part, load(batch), batch + "." + part + ".rows");
}
