// Independent parser for every link and title read by the frozen scorer.
#pragma once
#include "format.hpp"
#include <string_view>

namespace references {
using namespace prose;
using Field = std::string_view;

struct Rows {
  File<uint64_t> index;
  File<char> bytes;
  explicit Rows(Path p)
      : index(p.string() + ".idx"), bytes(p.string() + ".tsv") {
    require(index.size() && !index[0] &&
                index[index.size() - 1] == bytes.size(),
            "Incorrect terminal offset");
  }
  Field get(size_t row) const {
    uint64_t x = index[row], y = index[row + 1];
    if (x == y)
      return {};
    if (y <= x || y > bytes.size() || bytes[y - 1] != '\n')
      throw std::runtime_error("Incomplete line");
    return {&bytes[x], y - x};
  }
};

inline Field field(Field &s, char delimiter) {
  auto n = s.find(delimiter);
  if (n == s.npos)
    throw std::runtime_error("Missing field");
  Field f = s.substr(0, n);
  s.remove_prefix(n + 1);
  return f;
}

inline Id number(Field source) {
  uint64_t n = 0;
  if (source.empty())
    throw std::runtime_error("Empty number");
  for (char c : source) {
    n = n * 10 + (c - '0');
    if (c < '0' || c > '9' || n > UINT32_MAX)
      throw std::runtime_error("Expected a nonnegative integer");
  }
  return n;
}

struct Titles {
  Rows names;
  explicit Titles(Path path) : names(path) {}
  bool exact(Id key) const {
    auto line = names.get(key - 1);
    Id id = number(field(line, '\t'));
    Field page = field(line, '\t');
    Field status = field(line, '\t');
    bool found = status == "exact";
    if (key != id || !key ||
        (found ? !number(page)
               : (page != "-" ||
                  (status != "ambiguous" && status != "unresolved"))))
      throw std::runtime_error("Inconsistent destination");
    return found;
  }
};

struct Link {
  Id begin{}, end{}, key{};
  explicit operator bool() const { return begin != end; }
  Id width() const { return end - begin; }
  Span display(Span data) const { return data.subspan(begin, width()); }
};
using Links = std::vector<Link>;
struct Labels {
  Rows data;
  Span origins;
  Labels(Path file, const Text &text)
      : data(file.string() + ".links"), origins(text.starts.view()) {
    require(data.index.size() == origins.size(), "Wrong link row count");
  }
  Links read(Id row) const {
    auto part = data.get(row);
    Links out;
    Id stop = 0;
    while (!part.empty()) {
      auto line = field(part, '\n');
      Id n = number(field(line, '\t'));
      Id a = number(field(line, '\t'));
      Id b = number(field(line, '\t'));
      Id key = number(field(line, '\t'));
      if (n != row || a < stop || b <= a ||
          b >= origins[row + 1] - origins[row] || !key)
        throw std::runtime_error("Link boundaries");
      out.push_back({origins[row] + a, origins[row] + b, key});
      stop = b;
    }
    return out;
  }
};

inline Link at(const Links &links, Id address) {
  auto p = std::ranges::lower_bound(links, address, {}, &Link::begin);
  return p != links.end() && p->begin == address ? *p : Link{};
}
} // namespace references
