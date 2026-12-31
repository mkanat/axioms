// Independent, read-only linear check against the numeric training paragraphs.
// No writer headers, posting lists, vocabulary counts or overlap labels are
// read.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
using Id = uint32_t;
using Path = std::filesystem::path;
using Tail = std::array<Id, 7>;
using Six = std::array<Id, 6>;
static_assert(std::endian::native == std::endian::little);

void check(bool b) {
  if (!b)
    throw std::runtime_error("Invalid input or unfinished audit");
}

template <class T> size_t count(Path p) {
  auto n = std::filesystem::file_size(p);
  check(n % sizeof(T) == 0 && n / sizeof(T) < UINT32_MAX);
  return n / sizeof(T);
}

template <class T> std::vector<T> load(Path p) {
  std::vector<T> v(count<T>(p));
  std::ifstream in(p, std::ios::binary);
  check(
      bool(in.read(reinterpret_cast<char *>(v.data()), sizeof(T) * v.size())));
  return v;
}
template <class T> void save(Path p, const std::vector<T> &v) {
  std::ofstream out(p, std::ios::binary);
  out.write(reinterpret_cast<const char *>(v.data()), sizeof(T) * v.size());
  out.close();
  check(bool(out));
}

// A finite set of requested endings, represented by paths from right to left.
// Follow the exact symbols in each training paragraph. Each node records
// whether its entire path ever occurred, stopping at the first boundary.
struct Edge {
  Id from = 0, word = 0, to = 0;
};
class Endings {
  std::vector<Tail> queries;
  std::vector<Id> first;
  std::vector<Edge> edges;
  std::vector<uint8_t> seen{0}, extend{0};
  Id node() {
    Id n = seen.size();
    seen.push_back(0);
    extend.push_back(0);
    return n;
  }
  Edge &next(Id parent, Id word) {
    size_t mask = edges.size() - 1;
    size_t k = (word * 0x9e3779b185ebca87ULL + parent * 0xc2b2ae3d27d4eb4fULL);
    k = (k ^ (k >> 32)) & mask;
    while (edges[k].from && (edges[k].from != parent || edges[k].word != word))
      k = (k + 1) & mask;
    return edges[k];
  }
  Id insert(Id parent, Id word) {
    if (!parent) {
      if (!first[word])
        first[word] = node();
      return first[word];
    }
    extend[parent] = 1;
    auto &edge = next(parent, word);
    if (!edge.to)
      edge = {parent, word, node()};
    return edge.to;
  }

public:
  Endings(Path work, size_t vocabulary)
      : queries(load<Tail>(work / "probes")), first(vocabulary),
        edges(std::bit_ceil(14 * queries.size() + 1)) {
    for (auto &path : queries) {
      auto words = path;
      path.fill(0);
      Id parent = 0;
      for (Id n = 0; n < 7; ++n) {
        Id x = words[6 - n];
        if (!x || x >= vocabulary)
          break;
        parent = insert(parent, x);
        path[n] = parent;
      }
    }
  }
  void observe(const Id *at) {
    Id v = first[*at];
    while (v) {
      seen[v] = 1;
      if (!extend[v] || !*--at)
        break;
      v = next(v, *at).to;
    }
  }
  void publish(Path work) const {
    std::vector<uint8_t> widths;
    for (const auto &q : queries) {
      uint8_t w = 0;
      for (Id v : q)
        w += seen[v];
      widths.push_back(w);
    }
    save(work / "widths", widths);
  }
};

// Collect the first Mass immediately after each old choice and the following
// positions from each selected joint site. Sort addresses for one forward read.
struct Label {
  Id at, number;
};
struct Lookups {
  std::vector<Id> original;
  std::vector<Six> selected;
  std::vector<Label> requests;
  size_t done = 0;
  Lookups(Path one, Path work) {
    using Literal = std::array<Id, 8>;
    auto addresses = load<Id>(work / "sites");
    original.resize(count<Literal>(one), UINT32_MAX);
    selected.resize(addresses.size());
    check(original.size() + selected.size() < UINT32_MAX);
    requests.reserve(original.size() + selected.size());
    std::ifstream in(one, std::ios::binary);
    Literal row;
    for (Id i = 0; i < original.size(); ++i) {
      check(bool(in.read(reinterpret_cast<char *>(row.data()), sizeof(row))));
      check((row[0] == 0) == (row[5] == 0));
      if (row[5])
        requests.push_back({row[5] + 1, i});
    }
    for (Id i = 0; i < addresses.size(); ++i)
      requests.push_back({addresses[i], Id(original.size() + i)});
    std::sort(requests.begin(), requests.end(),
              [](Label a, Label b) { return a.at < b.at; });
  }
  void collect(const Id *data, Id start, Id stop) {
    while (done < requests.size() && requests[done].at < stop) {
      auto [pos, i] = requests[done++];
      check(pos >= start);
      auto p = data + (pos - start);
      if (i < original.size())
        original[i] = *p;
      else {
        auto &reply = selected[i - original.size()];
        for (Id j = 0; j < reply.size() && p[j]; ++j)
          reply[j] = p[j];
      }
    }
  }
  void publish(Path work) const {
    check(done == requests.size());
    save(work / "original", original);
    save(work / "selected", selected);
  }
};

void scan(Path base, const std::string &split, Path work) {
  auto letters = base / "prose" / "train" / "letters";
  auto vocabulary = count<uint8_t>(letters);
  std::vector<Id> frequency(vocabulary);
  std::vector<uint8_t> selected(vocabulary);
  for (auto a : load<Id>(work / "anchors"))
    selected.at(a) = 1;
  Endings endings(work, vocabulary);
  Lookups labels(base / "prose" / "literal" / (split + ".one"), work);
  Path text = base / "links" / "index" / "text";
  auto size = count<Id>(text);
  std::ifstream stream(text, std::ios::binary);
  std::ofstream contexts(work / "contexts", std::ios::binary);
  constexpr size_t margin = 16, block = 1 << 21;
  std::vector<Id> data(block + 2 * margin);
  for (size_t lo = 0; lo < size; lo += block) {
    auto hi = std::min(lo + block, size);
    auto first = std::max(lo, margin) - margin,
         last = std::min(hi + margin, size);
    auto *begin = data.data() + margin;
    stream.seekg(first * sizeof(Id));
    check(bool(stream.read(reinterpret_cast<char *>(begin - (lo - first)),
                           (last - first) * sizeof(Id))));
    if (last == size)
      std::fill_n(begin + (last - lo), margin, 0);
    labels.collect(begin, lo, hi);
    for (size_t i = lo; i < hi; ++i) {
      auto p = begin + (i - lo);
      if (!*p)
        continue;
      check(*p < vocabulary);
      ++frequency[*p];
      endings.observe(p);
      if (selected[*p]) {
        // Seven earlier positions and thirteen later. Python independently
        // discards everything across End and checks which sites are eligible.
        Id address = i;
        contexts.write(reinterpret_cast<char *>(&address), sizeof(address));
        contexts.write(reinterpret_cast<char *>(p - 7), 21 * sizeof(Id));
      }
    }
  }
  contexts.close();
  check(bool(contexts));
  endings.publish(work);
  labels.publish(work);
  save(work / "frequency", frequency);
}
} // namespace

int main(int argc, char **argv) try {
  check(argc == 4);
  scan(argv[1], argv[2], argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
