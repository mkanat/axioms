// Exact multi-terminal binary decisions on the index or two word numbers.
// Each internal node tests a single bit. Child numbers may skip tests.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

using Id = uint32_t;
using Bytes = std::vector<uint8_t>;
using Children = std::array<Id, 2>;

constexpr Id N = 6119;
constexpr Id Pairs = N * (N - 1) / 2;
constexpr Id Empty = UINT32_MAX;
constexpr Id Terminals = 16;

enum Order : uint8_t { Index, Rows, Interleaved, LowFirst };

Id spread(Id x) {
  // Interleave two 13-bit words by first inserting a zero between bits.
  x = (x | (x << 8)) & 0x00ff00ffu;
  x = (x | (x << 4)) & 0x0f0f0f0fu;
  x = (x | (x << 2)) & 0x33333333u;
  return (x | (x << 1)) & 0x55555555u;
}

Id key(Order order, Id a, Id b, Id index) {
  if (order == Index)
    return index;
  if (order == Rows)
    return (a << 13) | b;
  Id x = (spread(a) << 1) | spread(b);
  if (order == Interleaved)
    return x;
  // Reverse 2-bit groups, keeping A before B.
  x = (x << 16) | (x >> 16);
  x = ((x << 8) & 0xff00ff00u) | ((x >> 8) & 0x00ff00ffu);
  x = ((x << 4) & 0xf0f0f0f0u) | ((x >> 4) & 0x0f0f0f0fu);
  x = ((x << 2) & 0xccccccccu) | ((x >> 2) & 0x33333333u);
  return x >> 6;
}

Bytes read(const std::string &path) {
  std::ifstream in(path, std::ios::binary);
  Bytes buf(10 + (Pairs + 1) / 2);
  std::array<uint8_t, 10> expected = {'S', 'R', '0', '1', 231, 23, 0, 0, 16, 4};
  if (!in.read(reinterpret_cast<char *>(buf.data()), buf.size()) ||
      in.peek() != EOF ||
      !std::equal(expected.begin(), expected.end(), buf.begin()))
    throw std::runtime_error("Expected the SR01 four-bit 6119-word record");
  Bytes ranks(Pairs);
  for (Id p = 0; p < Pairs; p++)
    ranks[p] = (buf[10 + p / 2] >> (4 * (p % 2))) & 15u;
  return ranks;
}

void write32(Bytes &out, Id x) {
  for (int shift = 0; shift < 32; shift += 8)
    out.push_back(x >> shift);
}
Id read32(const Bytes &in, size_t pos) {
  Id x = 0;
  for (int i = 0; i < 4; ++i)
    x |= Id(in.at(pos + i)) << (8 * i);
  return x;
}

Bytes compile(const Bytes &ranks, Order order) {
  unsigned height = order == Index ? 25 : 26;
  std::vector<Id> labels(size_t(1) << height, Empty);
  Id index = 0;
  for (Id a = 0; a < N; ++a)
    for (Id b = a + 1; b < N; ++b) {
      labels[key(order, a, b, index)] = ranks[index];
      ++index;
    }

  Bytes out = {'B', 'D', '0', '1', order};
  write32(out, N);
  write32(out, 0); // Placeholder for root ID.
  Id total = Terminals, previous = 0;
  for (unsigned bit = 0; bit < height; ++bit) {
    std::unordered_map<uint64_t, Id> identifiers;
    std::vector<Children> nodes;
    for (size_t i = 0; i < labels.size(); i += 2) {
      Id x = labels[i], y = labels[i + 1];
      if (x == y || y == Empty)
        labels[i / 2] = x;
      else if (x == Empty)
        labels[i / 2] = y;
      else {
        auto [it, fresh] = identifiers.try_emplace((uint64_t(x) << 32) | y,
                                                   total + nodes.size());
        if (fresh)
          nodes.push_back({x, y});
        labels[i / 2] = it->second;
      }
    }
    labels.resize(labels.size() / 2);
    // IDs follow the order of first occurrence. An edge to the next new
    // child at the preceding layer can be represented by a single bit.
    unsigned width = std::bit_width(total - 1);
    Id next = previous;
    size_t matched = 0;
    for (auto pair : nodes)
      for (Id id : pair) {
        matched += (id == next);
        next = std::max(next, id + 1);
      }
    bool flags = matched * width > 2 * nodes.size();
    write32(out, Id(nodes.size()) | (Id(flags) << 31));
    next = previous;
    previous = total;
    uint64_t word = 0;
    unsigned filled = 0;
    for (auto pair : nodes)
      for (Id id : pair) {
        bool implicit = flags && id == next;
        if (flags) {
          word |= uint64_t(implicit) << filled;
          ++filled;
          next = std::max(next, id + 1);
        }
        if (!implicit) {
          word |= uint64_t(id) << filled;
          filled += width;
        }
        while (filled >= 8) {
          out.push_back(word & 255);
          word >>= 8;
          filled -= 8;
        }
      }
    if (filled)
      out.push_back(word);
    total += nodes.size();
  }
  for (int i = 0; i < 4; ++i)
    out[9 + i] = labels[0] >> (8 * i);
  return out;
}

struct Diagram {
  Order order;
  Id root;
  std::vector<Children> nodes;
  std::vector<uint8_t> bits;

  explicit Diagram(const Bytes &data)
      : order(Order(data[4])), root(read32(data, 9)) {
    size_t offset = 13;
    Id previous = 0;
    for (unsigned bit = 0; bit < (order == Index ? 25 : 26); ++bit) {
      Id field = read32(data, offset);
      bool flags = field >> 31;
      Id count = field & 0x7fffffffu;
      Id next = previous;
      previous = Terminals + nodes.size();
      offset += 4;
      unsigned width = std::bit_width(Id(Terminals + nodes.size() - 1));
      uint64_t word = 0;
      unsigned filled = 0;
      for (Id j = 0; j < count; ++j) {
        Children pair{};
        for (Id &id : pair) {
          if (flags) {
            if (!filled) {
              word = data.at(offset++);
              filled = 8;
            }
            bool implicit = word & 1;
            word >>= 1;
            --filled;
            if (implicit) {
              id = next++;
              continue;
            }
          }
          while (filled < width) {
            word |= uint64_t(data.at(offset++)) << filled;
            filled += 8;
          }
          id = word & ((1u << width) - 1);
          word >>= width;
          filled -= width;
          next = std::max(next, id + 1);
        }
        nodes.push_back(pair);
        bits.push_back(bit);
      }
    }
    if (offset != data.size())
      throw std::runtime_error("Unexpected diagram size");
  }

  Id lookup(Id a, Id b, Id index) const {
    Id x = key(order, a, b, index);
    Id id = root;
    while (id >= Terminals) {
      Id p = id - Terminals;
      id = nodes[p][(x >> bits[p]) & 1u];
    }
    return id;
  }
};

void trial(const std::string &name, const Bytes &ranks) {
  for (Order order : {Index, Rows, Interleaved, LowFirst}) {
    auto file = compile(ranks, order);
    Diagram graph(file);
    Id p = 0;
    for (Id a = 0; a < N; ++a)
      for (Id b = a + 1; b < N; ++b) {
        if (graph.lookup(a, b, p) != ranks[p])
          throw std::runtime_error("Rank mismatch");
        ++p;
      }
    std::cout << name << ','
              << std::array{"index", "rows", "interleaved", "low"}[order] << ','
              << graph.nodes.size() << ',' << file.size() << ',' << p
              << std::endl;
  }
}

int main(int argc, char **argv) {
  if (argc != 3)
    return 1;
  std::cout << "input,order,internal_nodes,encoded_bytes,checked_pairs\n";
  Bytes word = read(argv[1]), semantic = read(argv[2]);
  trial("word", word);
  trial("semantic", semantic);
  std::mt19937 random(51731);
  for (Id i = Pairs; i > 1; --i)
    std::swap(semantic[i - 1], semantic[random() % i]);
  trial("permuted", semantic);
  Id p = 0;
  for (Id a = 0; a < N; ++a)
    for (Id b = a + 1; b < N; ++b) {
      word[p] = std::bit_width(a ^ b) - 1;
      semantic[p] = (b - a) & 15u;
      ++p;
    }
  trial("hierarchy", word);
  trial("periodic", semantic);
}
