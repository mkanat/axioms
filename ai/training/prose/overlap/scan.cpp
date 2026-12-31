// Compare exact sequences only. Hashes select candidates for a full comparison.
// This program reads training paragraphs and held-out answers for measurement.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <span>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using Id = std::uint32_t;
using Key = std::uint64_t;
using Path = std::filesystem::path;
using Words = std::span<const Id>;
using Text = std::vector<Id>;

constexpr Id none = std::numeric_limits<Id>::max();
constexpr Id reply = 6;
constexpr Id block = 16;
constexpr Id run = block * 2;
constexpr Id chunk = 4'194'304;
static_assert(std::endian::native == std::endian::little);

void require(bool condition, const char *message) {
  if (!condition)
    throw std::runtime_error(message);
}

std::size_t entries(const Path &path) {
  auto bytes = std::filesystem::file_size(path);
  require(bytes % sizeof(Id) == 0 && bytes / sizeof(Id) < none,
          "Invalid table size");
  return bytes / sizeof(Id);
}

void take(std::ifstream &stream, Id *out, std::size_t n) {
  require(bool(stream.read(reinterpret_cast<char *>(out), n * sizeof(Id))),
          "Short input file");
}

Text read(const Path &path) {
  Text data(entries(path));
  std::ifstream stream(path, std::ios::binary);
  if (!data.empty())
    take(stream, data.data(), data.size());
  return data;
}

void write(const Path &path, Words data) {
  std::ofstream stream(path, std::ios::binary);
  stream.write(reinterpret_cast<const char *>(data.data()), data.size_bytes());
  stream.close();
  require(bool(stream), "Could not write table");
}

Text offsets(const Path &dir) {
  auto a = read(dir / "starts");
  require(!a.empty() && a[0] == 2 && a.back() == entries(dir / "text"),
          "Incomplete row table");
  for (std::size_t i = 1; i < a.size(); ++i)
    require(a[i - 1] < a[i], "Unordered rows");
  return a;
}

struct Paragraphs {
  Text starts, text;
  explicit Paragraphs(const Path &dir)
      : starts(offsets(dir)), text(read(dir / "text")) {
    require(!text[0] && !text[1], "Missing initial markers");
    for (Id pos : starts)
      require(!text[pos - 1], "Missing final marker");
    require(std::count(text.begin(), text.end(), 0u) ==
                std::ptrdiff_t(starts.size()) + 1,
            "Extra marker");
  }

  Id size() const { return starts.size() - 1; }
  Id count(Id row) const { return starts[row + 1] - starts[row] - 1; }
  Id tokens() const { return text.size() - size() - 2; }
};

template <Id n> Key key(const Id *p) {
  Key h = 0;
  for (Id j = 0; j < n; ++j)
    h = (h + p[j]) * 0x9e3779b185ebca87ULL;
  h ^= h >> 29;
  h *= 0xbf58476d1ce4e5b9ULL;
  return h ^ (h >> 32);
}

// One chained table entry per query, even for repeated words. Unlink each
// answered query. In a left-to-right scan its first whole occurrence is final.
template <Id n, class Query> class Table {
  struct Record {
    Id tag, next;
    Query q;
  };
  Text head;
  std::vector<Record> records;
  Id mask;

public:
  explicit Table(std::size_t capacity) {
    auto size = std::bit_ceil(std::max<std::size_t>(1024, capacity * 2));
    require(size < none, "Too many simultaneous queries");
    head.resize(size);
    mask = size - 1;
    records.reserve(capacity + 1);
    records.emplace_back();
  }

  void add(const Id *p, Query q) {
    Key h = key<n>(p);
    auto &bucket = head[h & mask];
    records.push_back({Id(h >> 32), bucket, q});
    bucket = records.size() - 1;
  }

  template <class F> void visit(Words data, F found) {
    // Chunks may include paragraph markers. Every actual answer must pass
    // exact equality with a query that contains no markers.
    if (data.size() < n)
      return;
    constexpr std::size_t batch = 128;
    Key keys[batch];
    for (std::size_t begin = 0; begin + n <= data.size(); begin += batch) {
      auto len = std::min(batch, data.size() - n + 1 - begin);
      for (std::size_t i = 0; i < len; ++i) {
        keys[i] = key<n>(&data[begin + i]);
        __builtin_prefetch(&head[keys[i] & mask]);
      }
      for (std::size_t i = 0; i < len; ++i) {
        auto h = keys[i];
        Id *link = &head[h & mask];
        while (*link) {
          auto &record = records[*link];
          if (record.tag == Id(h >> 32) && found(Id(begin + i), record.q))
            *link = record.next;
          else
            link = &record.next;
        }
      }
    }
  }
};

template <class F> void stream_training(const Path &dir, F search) {
  // I/O chunks always contain complete paragraphs.
  auto starts = offsets(dir);
  std::ifstream stream(dir / "text", std::ios::binary);
  Id padding[2];
  take(stream, padding, 2);
  require(!padding[0] && !padding[1], "Invalid initial markers");
  std::size_t row = 0;
  Text data;
  for (Id part = 0; row + 1 < starts.size(); ++part) {
    auto lo = starts[row];
    auto first = row;
    do {
      ++row;
    } while (row + 1 < starts.size() && starts[row + 1] - lo <= chunk);
    data.resize(starts[row] - lo);
    take(stream, data.data(), data.size());
    for (auto r = first; r < row; ++r)
      require(!data[starts[r + 1] - lo - 1], "Missing paragraph break");
    require(std::count(data.begin(), data.end(), 0u) ==
                std::ptrdiff_t(row - first),
            "Extra paragraph break");
    search(Words(data), lo);
    if (part % 32 == 31 || row + 1 == starts.size())
      std::cerr << starts[row] << " / " << starts.back() << " positions\n";
  }
}

struct Six {
  Words text;
  Table<reply, Id> lookup;
  Text answer;

  explicit Six(const Paragraphs &p)
      : text(p.text), lookup(questions(p)), answer(text.size(), none) {
    for (Id r = 0; r < p.size(); ++r) {
      Id end = p.starts[r + 1] - 1;
      for (Id j = p.starts[r] + 1; end >= reply && j <= end - reply; ++j) {
        answer[j] = 0;
        lookup.add(&text[j], j);
      }
    }
  }

  static Id questions(const Paragraphs &p) {
    Id total = 0;
    for (Id r = 0; r < p.size(); ++r)
      if (p.count(r) > reply)
        total += p.count(r) - reply;
    return total;
  }

  // Standalone six-token queries, e.g. proposed continuations.
  explicit Six(Words raw)
      : text(raw), lookup(raw.size() / reply), answer(raw.size()) {
    require(raw.size() % reply == 0 &&
                std::find(raw.begin(), raw.end(), 0u) == raw.end(),
            "Expected groups of six positive IDs");
    for (Id j = 0; j < text.size(); j += reply)
      lookup.add(&text[j], j);
  }

  void scan(Words data, Id lo) {
    lookup.visit(data, [&](Id at, Id j) {
      if (!std::equal(text.begin() + j, text.begin() + (j + reply),
                      data.begin() + at))
        return false;
      answer[j] = lo + at;
      return true;
    });
  }

  void save(const Paragraphs &p, const Path &prefix) const {
    Text out;
    out.reserve(p.tokens());
    for (Id r = 0; r < p.size(); ++r) {
      // j is one after the last visible token, even just before End.
      for (Id j = p.starts[r] + 1; j < p.starts[r + 1]; ++j)
        out.push_back(answer[j]);
    }
    require(out.size() == p.tokens(), "Incomplete prefix inventory");
    auto missing = std::count(out.begin(), out.end(), 0u);
    auto available = questions(p);
    std::cout << "prefixes " << p.tokens() << " six " << available << " absent "
              << missing << " present " << available - missing << '\n';
    write(prefix.string() + ".six", out);
  }
};

struct Anchor {
  Id row, start;
};

struct Rows {
  const Paragraphs &p;
  Table<1, Anchor> short_rows;
  Table<block, Anchor> long_rows;
  Text result, local;

  explicit Rows(const Paragraphs &p)
      : p(p), short_rows(p.size()), long_rows(p.tokens() / block),
        result(2 * p.size()), local(p.size(), none) {
    for (Id row = 0; row < p.size(); ++row) {
      auto n = p.count(row);
      const Id *q = p.text.data() + p.starts[row];
      if (!n)
        continue;
      if (n < block) {
        // Any one position covers an exact match. The largest ID often
        // belongs to a less frequent Mass. No frequency assumption is needed.
        Id j = std::max_element(q, q + n) - q;
        short_rows.add(q + j, {row, j});
      } else {
        for (Id j = 0; j + block <= n; j += block)
          if (!j || n >= run)
            long_rows.add(q + j, {row, j});
      }
    }
  }

  bool match(Words data, Id lo, Id at, Anchor a) {
    Id n = p.count(a.row);
    Id &whole = result[2 * a.row], &span = result[2 * a.row + 1];
    const Id *q = p.text.data() + p.starts[a.row];
    if (n < block) {
      if (at < a.start || n > data.size() - (at - a.start) ||
          !std::equal(q, q + n, data.data() + (at - a.start)))
        return false;
      whole = lo + at - a.start;
      return true;
    }

    if (a.start && span)
      return true;
    if (!std::equal(q + a.start, q + a.start + block, data.data() + at))
      return false;
    if (!a.start && !whole && n <= data.size() - at &&
        std::equal(q + block, q + n, data.data() + at + block))
      whole = lo + at;

    // Each 32-token interval includes an aligned 16-token anchor with
    // between zero and fifteen positions to its left. Extend that anchor,
    // then demand all remaining positions on its right, in the same row.
    if (!span && n >= run) {
      Id l = 0;
      while (l < block - 1 && l < a.start && l < at &&
             q[a.start - 1 - l] == data[at - 1 - l])
        ++l;
      Id need = run - l;
      if (n - a.start >= need && data.size() - at >= need &&
          std::equal(q + a.start + block, q + a.start + need,
                     data.data() + at + block)) {
        span = lo + at - l;
        local[a.row] = a.start - l;
      }
    }
    return (a.start || whole) && (span || n < run);
  }

  void scan(Words data, Id lo) {
    auto found = [&](Id at, Anchor a) { return match(data, lo, at, a); };
    short_rows.visit(data, found);
    long_rows.visit(data, found);
  }

  void save(const Path &prefix) const {
    Id whole = 0, span = 0, both = 0, short_only = 0;
    for (Id r = 0; r < p.size(); ++r) {
      bool a = result[2 * r], b = result[2 * r + 1];
      require(!a || p.count(r) < run || b, "Whole row without run");
      require(b == (local[r] != none), "Wrong start offset");
      whole += a;
      span += b;
      both += a && b;
      short_only += a && p.count(r) < run;
    }
    std::cout << "paragraphs " << p.size() << " whole " << whole << " span "
              << span << " both " << both << " short_whole " << short_only
              << " clear " << p.size() - whole - span + both << '\n';
    write(prefix.string() + ".rows", result);
    write(prefix.string() + ".starts", local);
  }
};

int main(int argc, char **argv) try {
  if (argc != 4 && !(argc == 5 && std::string(argv[4]) == "--queries")) {
    std::cerr
        << "Expected training directory, held-out directory or query file, "
           "and output prefix or file\n";
    return 1;
  }
  if (argc == 5) {
    auto input = read(argv[2]);
    Six six{Words(input)};
    stream_training(argv[1], [&](Words data, Id lo) { six.scan(data, lo); });
    Text matches;
    for (Id j = 0; j < input.size(); j += reply)
      matches.push_back(six.answer[j]);
    write(argv[3], matches);
    return 0;
  }
  Paragraphs held(argv[2]);
  Six six(held);
  Rows rows(held);
  stream_training(argv[1], [&](Words data, Id lo) {
    rows.scan(data, lo);
    six.scan(data, lo);
  });
  six.save(held, argv[3]);
  rows.save(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
