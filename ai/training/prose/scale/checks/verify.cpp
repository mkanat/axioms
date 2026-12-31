// Independent checks on the completed projections. No extraction, sampling,
// continuation or answer code is called.
#include "../../position.hpp"
#include <iostream>
#include <memory>
#include <tuple>
#include <vector>

namespace {
using namespace prose;
using Wide = std::uint64_t;

// Buffer sequential input. A truncated word or an incomplete final block fails.
template <class T = Id> class In {
  std::ifstream in;
  std::vector<T> data;
  size_t remaining, first = 0, last = 0;

public:
  explicit In(const Path &path) : in(path, std::ios::binary), data(65536) {
    in.exceptions(std::ios::badbit | std::ios::failbit);
    auto bytes = std::filesystem::file_size(path);
    require(bytes % sizeof(T) == 0, "Truncated array at " + path.string());
    remaining = bytes / sizeof(T);
  }
  bool empty() const { return first == last && !remaining; }
  T next() {
    if (first == last) {
      if (!remaining)
        throw std::runtime_error("Missing record");
      last = std::min(remaining, data.size());
      remaining -= last;
      in.read(reinterpret_cast<char *>(data.data()), last * sizeof(T));
      first = 0;
    }
    return data[first++];
  }
};

struct Paragraphs {
  In<> words, starts, pages;
  size_t n = 2, rows = 0;
  explicit Paragraphs(const Path &dir)
      : words(dir / "links/index/text"), starts(dir / "links/index/starts"),
        pages(dir / "prose/train/pages") {
    require(words.next() == 0 && words.next() == 0 && starts.next() == 2,
            "Bad initial boundary");
  }
  Id boundary(size_t length) {
    n += length + 1;
    ++rows;
    if (!length || starts.next() != n)
      throw std::runtime_error("Incorrect paragraph boundary");
    return pages.next();
  }
  void end() const {
    require(words.empty() && starts.empty() && pages.empty(),
            "Unmatched input");
  }
};

struct Subset : Paragraphs {
  File<Id> original;
  explicit Subset(const Path &dir)
      : Paragraphs(dir), original(dir / "prose/train/original") {}
  void compare(Span row, Id article) {
    Id local = boundary(row.size());
    if (original[local] != article)
      throw std::runtime_error("Paragraph assigned to another article");
    for (Id w : row) {
      if (words.next() != w)
        throw std::runtime_error("Different ordered spelling");
    }
    if (words.next())
      throw std::runtime_error("Expected End");
  }
};

constexpr std::array<const char *, 10> tags{"a4096", "a512", "a64", "a8", "a2",
                                            "b4096", "b512", "b64", "b8", "b2"};

// Recover each source row directly from the zeros, independent of its
// recorded start and length. Then visit all copies required by its article.
void check_rows(const Path &base) {
  Paragraphs source(base);
  auto root = base / "prose/scale";
  File<uint8_t> membership(root / "groups");
  std::array<std::unique_ptr<Subset>, tags.size()> parts;
  for (size_t i = 0; i < tags.size(); ++i)
    parts[i] = std::make_unique<Subset>(root / tags[i]);
  Id previous = 0;
  std::vector<Id> row;
  while (!source.words.empty()) {
    Id w = source.words.next();
    if (w) {
      row.push_back(w);
      continue;
    }
    Id article = source.boundary(row.size());
    if (article < previous)
      throw std::runtime_error("Reordered source paragraphs");
    previous = article;
    auto first = membership[article];
    if (first >= tags.size())
      throw std::runtime_error("Invalid group");
    for (size_t k = first; k < (first < 5 ? 5 : 10); ++k)
      parts[k]->compare(row, article);
    row.clear();
  }
  source.end();
  require(row.empty(), "Unterminated source row");
  std::cout << "tag\trows\tpositions\n";
  std::cout << "full\t" << source.rows << '\t' << source.n - source.rows - 2
            << '\n';
  for (size_t i = 0; i < tags.size(); ++i) {
    auto &p = *parts[i];
    p.end();
    std::cout << tags[i] << '\t' << p.rows << '\t' << p.n - p.rows - 2 << '\n';
  }
}

// Check integer order against actual Masses at each posted site. An address
// has exactly one (w,-1,-2,p) key, so strict order forbids duplicates. A
// matching total then proves all real addresses occur, including singletons.
size_t check_postings(const Path &dir, Span text, Span starts, Span counts) {
  In<> postings(dir / "links/index/positions");
  require(text.size() > 2 && !text[0] && !text[1] && !text.back(),
          "Wrong boundaries");
  require(starts.size() > 1 && starts.back() == text.size() && starts[0] == 2,
          "Bad starts");
  require(counts.size() > 1 && !counts[0] && !counts[1] &&
              counts.back() + starts.size() + 1 == text.size(),
          "Posting total");
  size_t used = 0;
  for (size_t x = 1; x + 1 < counts.size(); ++x) {
    if (counts[x] > counts[x + 1])
      throw std::runtime_error("Descending offsets");
    if (counts[x] == counts[x + 1])
      continue;
    ++used;
    std::tuple<Id, Id, Id> prior{};
    for (Id r = counts[x]; r < counts[x + 1]; ++r) {
      Id p = postings.next();
      if (p < 2 || p >= text.size() || text[p] != x)
        throw std::runtime_error("Wrong word at posting");
      Id near = text[p - 1];
      auto key = std::tuple{near, near ? text[p - 2] : 0u, p};
      if (key <= prior)
        throw std::runtime_error("Duplicate or misordered posting");
      prior = key;
    }
  }
  require(postings.empty(), "Excess postings");
  return used;
}

// Use a direct closest-site comparison at every real position. The
// compressed links are read in site order, including the empty bit blocks.
size_t check_returns(const Path &dir, Span text, Span starts, Span counts) {
  auto folder = dir / "prose/returns";
  File<uint8_t> letters(dir / "prose/train/letters");
  require(letters.size() + 1 == counts.size() && !letters[0],
          "Different alphabets");
  In<Wide> blocks(folder / "bits");
  In<> offsets(folder / "offset"), previous(folder / "earlier");
  std::vector<Id> last(letters.size());
  std::vector<uint8_t> candidate(letters.size());
  for (size_t x = 1; x < letters.size(); ++x)
    candidate[x] =
        letters[x] && Wide(counts[x + 1] - counts[x]) * 3100 < counts.back();
  size_t n = 0, row = 0;
  Wide flags = 0;
  for (size_t p = 0; p < text.size(); ++p) {
    if (p % 64 == 0) {
      if (flags || offsets.next() != n)
        throw std::runtime_error("Bad return block");
      flags = blocks.next();
    }
    bool present = flags & 1;
    flags >>= 1;
    Id w = text[p];
    if (!w) {
      if (p > 1 && (++row >= starts.size() || starts[row] != p + 1))
        throw std::runtime_error("Wrong paragraph start");
      if (present)
        throw std::runtime_error("Return at boundary");
      continue;
    }
    if (w >= last.size())
      throw std::runtime_error("Unknown training spelling");
    bool recurrent = candidate[w] && last[w] >= starts[row];
    if (recurrent != present)
      throw std::runtime_error("Incorrect return bit");
    if (present) {
      if (previous.next() != last[w])
        throw std::runtime_error("Incorrect previous position");
      ++n;
    }
    last[w] = p;
  }
  require(row + 1 == starts.size() && !flags && offsets.next() == n &&
              blocks.empty() && offsets.empty() && previous.empty(),
          "Excess or incomplete returns");
  return n;
}
void check_index(const Path &dir) {
  auto index = dir / "links/index";
  File<Id> text(index / "text"), counts(index / "counts"),
      starts(index / "starts");
  // A sequential pass also warms the smaller text before arbitrary postings.
  // Validate offsets first, before any lookup depending on the alphabet.
  require(starts.size() > 1 && text.size() > 2 && starts[0] == 2 &&
              starts[starts.size() - 1] == text.size() && !text[0] &&
              !text[1] && !text[text.size() - 1],
          "Empty or unbounded text");
  require(counts.size() > 1 && std::ranges::is_sorted(counts.view()),
          "Invalid offsets");
  size_t n = check_returns(dir, text.view(), starts.view(), counts.view());
  size_t used = check_postings(dir, text.view(), starts.view(), counts.view());
  std::cout << dir.filename().string() << '\t' << counts[counts.size() - 1]
            << '\t' << used << '\t' << n << '\n';
}
} // namespace

int main(int argc, char **argv) try {
  require(argc == 3, "Expected rows BASE or index DRAW");
  if (std::string(argv[1]) == "rows")
    check_rows(argv[2]);
  else if (std::string(argv[1]) == "index")
    check_index(argv[2]);
  else
    throw std::runtime_error("Unknown test");
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
