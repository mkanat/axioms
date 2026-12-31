// Reorder pages by the earlier snapshot with one sequential read per text.
// Use a private temporary directory. No link targets are inputs.
#include "match.hpp"
#include <bit>
#include <charconv>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <string>

using namespace revisions;
using Path = std::filesystem::path;
using Bytes = uint64_t;
using Clock = std::chrono::steady_clock;
using Counts = std::map<std::string, Bytes>;
static_assert(std::endian::native == std::endian::little);

namespace {
using Input = std::ifstream;
using Output = std::ofstream;
Input open_file(const Path &name) {
  Input f(name, std::ios::binary);
  if (!f)
    throw std::runtime_error("Cannot open " + name.string());
  f.exceptions(std::ios::badbit);
  return f;
}
Output create(const Path &path) {
  Output out(path, std::ios::binary);
  out.exceptions(std::ios::badbit | std::ios::failbit);
  return out;
}
void exact(Input &file, char *out, size_t n) {
  file.read(out, n);
  require(bool(file), "Truncated file");
}
template <class T> std::vector<T> table(const Path &path) {
  auto n = std::filesystem::file_size(path);
  require(n % sizeof(T) == 0, "Incomplete lookup entry");
  std::vector<T> items(n / sizeof(T));
  Input stream = open_file(path);
  exact(stream, reinterpret_cast<char *>(items.data()), n);
  return items;
}
Id field(Line &line) {
  auto i = line.find('\t');
  require(i != Line::npos, "Short page record");
  Id n = 0;
  auto [p, err] = std::from_chars(line.data(), line.data() + i, n);
  require(err == std::errc{} && p == line.data() + i, "Invalid number");
  line.remove_prefix(i + 1);
  return n;
}

struct Order {
  Widths ids, rows, blocks;
  std::vector<Bytes> offsets;
  explicit Order(const Path &folder, Bytes limit)
      : ids(table<Id>(folder / "ids")), rows(table<Id>(folder / "rows")),
        offsets(table<Bytes>(folder / "text")) {
    require(!ids.empty() && rows.size() == ids.size() + 1 &&
                offsets.size() == rows.size() && !rows.front() &&
                !offsets.front() && limit,
            "Invalid source index");
    blocks.push_back(0);
    for (Id i = 0; i < ids.size(); ++i) {
      require(ids[i] && offsets[i] < offsets[i + 1] && rows[i] < rows[i + 1],
              "Empty earlier page");
      if (offsets[i + 1] - offsets[blocks.back()] >= limit)
        blocks.push_back(i + 1);
    }
    if (blocks.back() != ids.size())
      blocks.push_back(ids.size());
  }
};

// Each record precedes exactly 'bytes' case-preserving bytes from the new
// stream. store is private to one invocation. A missing revision flags a
// page which was present only in the earlier snapshot.
struct Entry {
  Id page = 0, rev = 0, number = 0, first = 0, stop = 0, bytes = 0;
};
static_assert(sizeof(Entry) == 6 * sizeof(Id));
struct Item {
  Entry info;
  std::string text;
};
struct Sources {
  Path old, fresh, work;
  std::string split;
  Path earlier_leads, early_output;
  Path file(const Path &dir, const std::string &name) const {
    return dir / (split + "." + name);
  }
  Path group(Id i, bool head = false) const {
    return work / ((head ? "head." : "part.") + std::to_string(i));
  }
};

void arrange(const Order &order, const Sources &src, Output &missing,
             Counts &counts) {
  Widths index(1u + *std::max_element(order.ids.begin(), order.ids.end()));
  Widths groups(order.ids.size());
  std::vector<Output> parts, heads;
  for (Id i = 0; i + 1 < order.blocks.size(); ++i) {
    parts.push_back(create(src.group(i)));
    if (!src.early_output.empty())
      heads.push_back(create(src.group(i, true)));
    for (Id j = order.blocks[i]; j < order.blocks[i + 1]; ++j) {
      auto &slot = index[order.ids[j]];
      require(!slot, "Duplicate earlier page");
      slot = j + 1;
      groups[j] = i;
    }
  }
  auto pages = open_file(src.file(src.fresh, "pages"));
  auto body = open_file(src.file(src.fresh, "txt"));
  std::string raw, row, text;
  Id next = 0;
  auto &pages_later = counts["pages_2026"];
  auto &missing_earlier = counts["only_2026"];
  auto &shared = counts["shared_ids"];
  while (std::getline(pages, raw)) {
    Line line = raw;
    ++pages_later;
    Entry h;
    h.page = field(line);
    h.rev = field(line);
    field(line);
    field(line);
    h.first = field(line);
    h.stop = field(line);
    require(h.page && h.rev && h.first == next && h.stop >= h.first,
            "Invalid later page");
    text.clear();
    for (; next < h.stop; ++next) {
      require(bool(std::getline(body, row)) && !row.empty() && !body.eof(),
              "Missing later paragraph");
      text.append(row).push_back('\n');
    }
    if (h.page >= index.size() || !index[h.page]) {
      ++missing_earlier;
      missing << h.page << "\tonly_2026\n";
      continue;
    }
    h.number = index[h.page] - 1;
    require(text.size() <= UINT32_MAX, "Page too long");
    h.bytes = text.size();
    auto &out = parts[groups[h.number]];
    out.write(reinterpret_cast<const char *>(&h), sizeof(h));
    out.write(text.data(), h.bytes);
    if (!heads.empty() && !text.empty()) {
      auto &head = heads[groups[h.number]];
      h.bytes = text.find('\n');
      head.write(reinterpret_cast<const char *>(&h), sizeof(h));
      head.write(text.data(), h.bytes);
    }
    ++shared;
  }
  require(pages.eof() && body.peek() == EOF, "Unassigned later material");
  for (auto &part : parts)
    part.close();
  for (auto &head : heads)
    head.close();
  counts["paragraphs_2026"] = next;
}

std::vector<Item> restore(const Order &order, const Sources &src, Id block,
                          bool head = false) {
  auto start = order.blocks[block], end = order.blocks[block + 1];
  std::vector<Item> items(end - start);
  auto path = src.group(block, head);
  auto input = open_file(path);
  while (input.peek() != EOF) {
    Entry h;
    exact(input, reinterpret_cast<char *>(&h), sizeof(h));
    require(h.number >= start && h.number < end &&
                h.page == order.ids[h.number],
            "Wrong block");
    auto &item = items[h.number - start];
    require(!item.info.rev, "Duplicate later page");
    item.info = h;
    item.text.resize(h.bytes);
    exact(input, item.text.data(), h.bytes);
  }
  input.close();
  // Release each private staging file as soon as its block is in memory.
  std::filesystem::remove(path);
  return items;
}

// An optional early release makes the first-paragraph study independent
// of alignment time. This reads the earlier lead export, then the full run
// reconstructs the same file from complete pages and verifies its digest.
void first_paragraphs(const Order &order, const Sources &src) {
  auto ids = open_file(src.file(src.earlier_leads, "ids"));
  auto old = open_file(src.file(src.earlier_leads, "txt"));
  auto temp = src.work / "early";
  auto out = create(temp);
  std::string id, line;
  for (Id block = 0; block + 1 < order.blocks.size(); ++block) {
    const auto items = restore(order, src, block, true);
    Id n = order.blocks[block];
    for (const auto &item : items) {
      require(std::getline(ids, id) && id == std::to_string(order.ids[n]) &&
                  std::getline(old, line) && !line.empty(),
              "Inconsistent lead exports");
      const auto &h = item.info;
      if (h.rev)
        out << id << '\t' << h.rev << '\t' << order.rows[n] << '\t' << h.first
            << '\t' << line << '\t' << item.text << '\n';
      ++n;
    }
  }
  require(ids.peek() == EOF && old.peek() == EOF, "Unassigned leads");
  out.close();
  std::filesystem::rename(temp, src.early_output);
}

struct Publication {
  Output leads, pairs, evidence, missing;
  Counts counts;
  std::array<Bytes, 6> outcomes{};
  explicit Publication(const Sources &src)
      : leads(create(src.file(src.work, "leads.tsv"))),
        pairs(create(src.file(src.work, "pairs.tsv"))),
        evidence(create(src.file(src.work, "evidence.tsv"))),
        missing(create(src.file(src.work, "missing.tsv"))) {}

  void write(const Order &order, Id n, const Item &item, Line old) {
    auto h = item.info;
    if (!h.rev || !h.bytes) {
      const auto *reason = h.rev ? "empty_2026" : "only_2023";
      missing << order.ids[n] << '\t' << reason << '\n';
      ++counts[reason];
      return;
    }
    Id first = order.rows[n];
    auto x = lines(old, order.rows[n + 1] - first);
    auto y = lines(item.text, h.stop - h.first);
    require(!x.empty() && !y.empty() && !x[0].empty() && !y[0].empty(),
            "Invalid shared leading paragraph");
    auto row = [&](Output &out, Id i, Id j) {
      out << h.page << '\t' << h.rev << '\t' << first + i << '\t' << h.first + j
          << '\t' << x[i] << '\t' << y[j] << '\n';
    };
    row(leads, 0, 0);
    ++counts["leads"];
    counts["leads_equal"] += x[0] == y[0];
    counts["old_rows_on_shared_pages"] += x.size();
    counts["new_rows_on_shared_pages"] += y.size();
    Alignment a(x, y);
    bool has_pair = false;
    for (Id i = 0; i < x.size(); ++i) {
      auto state = a.check(i);
      ++outcomes[state];
      if (state != Alignment::retained)
        continue;
      has_pair = true;
      auto [score, rival, j] = a.forward[i];
      row(pairs, i, j);
      evidence << first + i << '\t' << h.first + j << '\t' << a.old[i] << '\t'
               << a.fresh[j] << '\t' << score << '\t' << rival << '\t'
               << a.reverse[j].rival << '\n';
      ++counts["pairs"];
      counts["pairs_equal"] += x[i] == y[j];
      counts["pairs_also_leads"] += i == 0 && j == 0;
      counts["pairs_ordinal"] += i == j;
      counts["pairs_old_tokens"] += a.old[i];
      counts["pairs_new_tokens"] += a.fresh[j];
      counts["pairs_changed_old_tokens"] += x[i] != y[j] ? a.old[i] : 0;
      counts["pairs_changed_new_tokens"] += x[i] != y[j] ? a.fresh[j] : 0;
    }
    counts["pages_with_pair"] += has_pair;
  }

  void finish(const Sources &src) {
    leads.close();
    pairs.close();
    missing.close();
    evidence.close();
    std::array<const char *, 6> names{"none",   "few",        "sparse",
                                      "margin", "reciprocal", "retained"};
    for (Id i = 0; i < names.size(); ++i)
      counts[std::string("old_") + names[i]] = outcomes[i];
    require(counts["pages_2023"] == counts["leads"] + counts["only_2023"] +
                                        counts["empty_2026"] &&
                counts["shared_ids"] ==
                    counts["leads"] + counts["empty_2026"] &&
                counts["pages_2026"] ==
                    counts["shared_ids"] + counts["only_2026"] &&
                counts["old_retained"] == counts["pairs"],
            "Inconsistent overall counts");
    auto log = create(src.file(src.work, "counts.tsv"));
    for (const auto &[key, value] : counts)
      log << key << '\t' << value << '\n';
    log.close();
  }
};

void prepare(const Sources &src, Bytes size) {
  auto start = Clock::now();
  auto progress = [&]() {
    auto time =
        std::chrono::duration_cast<std::chrono::seconds>(Clock::now() - start);
    std::cerr << time.count() << "s ";
  };
  Order order(src.old / "locations" / src.split, size);
  Publication out(src);
  out.counts["pages_2023"] = order.ids.size();
  out.counts["paragraphs_2023"] = order.rows.back();
  arrange(order, src, out.missing, out.counts);
  progress();
  std::cerr << "Prepared " << out.counts["shared_ids"] << " shared pages\n";
  if (!src.early_output.empty()) {
    first_paragraphs(order, src);
    progress();
    std::cerr << "Released " << src.early_output << "\n";
  }
  auto text = open_file(src.file(src.old, "txt"));
  std::string original;
  for (Id block = 0; block + 1 < order.blocks.size(); ++block) {
    auto items = restore(order, src, block);
    Id first = order.blocks[block], stop = order.blocks[block + 1];
    for (Id n = first; n < stop; ++n) {
      original.resize(order.offsets[n + 1] - order.offsets[n]);
      exact(text, original.data(), original.size());
      out.write(order, n, items[n - first], original);
    }
    progress();
    std::cerr << "Aligned " << stop << " pages, " << out.counts["pairs"]
              << " pairs\n";
  }
  require(text.peek() == EOF, "Unassigned earlier material");
  out.finish(src);
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 6 || argc == 8,
          "Expected old, new, work, split, block bytes [leads output]");
  prepare({argv[1], argv[2], argv[3], argv[4], argc == 8 ? argv[6] : "",
           argc == 8 ? argv[7] : ""},
          std::stoull(argv[5]));
} catch (const std::exception &error) {
  std::cerr << error.what() << "\n";
  return 1;
}
