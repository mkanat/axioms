// Positions in every prefix use the coordinates shared by the prose studies.
#pragma once
#include "../position.hpp"
#include <iostream>
#include <unordered_map>
#include <vector>

namespace history {
using prose::File;
using prose::horizon;
using prose::Id;
using prose::missing;
using prose::Path;
using prose::require;
using View = prose::Span;
using Tail = prose::Reply;
using Reply = prose::Literal;
using Wide = std::uint64_t;
using Marks = std::span<const unsigned char>;

Tail read(View text, Id p, Id n = horizon) {
  if (n == horizon)
    return prose::after(text, p);
  require(n && n < horizon && p, "Invalid partial ballot");
  Tail answer{};
  for (Id i = 0; i < n; ++i) {
    require(++p < text.size(), "Unobserved position");
    if (!(answer[i] = text[p]))
      break;
  }
  return answer;
}

struct Next {
  Id width = 0, origin = 0;
};

// For local replies the pages column counts distinct paragraphs.
// Positions throughout use the last visible Mass as origin.
struct Local {
  Reply prior, same, both, shuffled, foreign;
  Next short_same, short_both;
};
static_assert(sizeof(Local) == 44 * sizeof(Id));
struct Counterpart {
  Id first, words;
};

struct Files : prose::Source {
  Path out, scratch;
  Files(Path base, std::string what, Path work, Path writing)
      : prose::Source{base, what}, out(writing), scratch(work) {}
  Path path(std::string name) const { return out / (split + "." + name); }
  Path source(std::string name) const { return scratch / (split + "." + name); }
};

template <class T> class Records {
  std::ifstream stream;

public:
  explicit Records(Path file) : stream(file, std::ios::binary) {
    stream.exceptions(std::ios::badbit | std::ios::failbit);
  }
  T get() {
    T value;
    stream.read(reinterpret_cast<char *>(&value), sizeof(T));
    return value;
  }
  void close() {
    require(stream.peek() == EOF, "Unexpected trailing records");
    stream.close();
  }
};

struct Input : prose::Text {
  File<Id> pages;
  File<unsigned char> flags;
  View text;
  Marks letters;
  explicit Input(const Files &f)
      : prose::Text(f.target()), pages(f.target() / "pages"),
        flags(f.target() / "letters"), text(words.view()),
        letters(flags.view()) {
    require(rows() && pages.size() == rows(), "Bad paragraph boundaries");
  }
  Id first(Id r) const { return starts[r]; }
  Id stop(Id r) const { return starts[r + 1] - 1; }
  bool initial(Id r) const { return !r || pages[r] != pages[r - 1]; }
};

// A reproducible permutation control. Indices here choose control material,
// never words in the actual writer.
Wide mix(Wide n) {
  n += 0x9e3779b97f4a7c15ull;
  n = (n ^ (n >> 30)) * 0xbf58476d1ce4e5b9ull;
  n = (n ^ (n >> 27)) * 0x94d049bb133111ebull;
  return n ^ (n >> 31);
}
} // namespace history
