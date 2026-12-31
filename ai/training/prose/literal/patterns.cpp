// Count complete integer strings in one forward pass over the raw training
// text. No article, prompt, vote or position index is available to this check.
#include "tables.hpp"
#include <iostream>
#include <unordered_map>

namespace literal {
class Patterns {
  struct Node {
    std::unordered_map<Id, Id> child;
    Id count = 0;
  };
  static constexpr size_t capacity = 1u << 22;
  std::vector<bool> wanted = std::vector<bool>(capacity);
  std::unordered_map<Wide, Id> pair;
  std::vector<Node> nodes;
  std::vector<Id> ends;

  static Wide key(Id x, Id y) { return (Wide{x} << 32) | y; }
  static Id bucket(Id x, Id y) { return (x * 1000003u + y) % capacity; }

public:
  explicit Patterns(View records) {
    while (!records.empty()) {
      Id n = records.front();
      if (n < 2 || n >= records.size())
        throw std::runtime_error("Invalid string length");
      auto pattern = records.subspan(1, n);
      if (std::find(pattern.begin(), pattern.end() - 1, 0) != pattern.end() - 1)
        throw std::runtime_error("A string extends beyond End");
      records = records.subspan(n + 1);
      Id a = pattern[0], b = pattern[1];
      wanted[bucket(a, b)] = true;
      auto [p, fresh] = pair.try_emplace(key(a, b), nodes.size());
      if (fresh)
        nodes.emplace_back();
      Id node = p->second;
      for (Id x : pattern.subspan(2)) {
        auto [q, added] = nodes[node].child.try_emplace(x, nodes.size());
        node = q->second;
        if (added)
          nodes.emplace_back();
      }
      ends.push_back(node);
    }
  }

  void scan(View text) {
    if (text.size() >= UINT32_MAX)
      throw std::runtime_error("Training counts exceed the file format");
    for (size_t i = 1; i < text.size(); ++i) {
      Id x = text[i - 1], y = text[i];
      if (!wanted[bucket(x, y)])
        continue;
      auto p = pair.find(key(x, y));
      if (p == pair.end())
        continue;
      Id node = p->second;
      size_t next = i + 1;
      for (;;) {
        auto &z = nodes[node];
        ++z.count;
        if (z.child.empty() || next == text.size())
          break;
        auto q = z.child.find(text[next++]);
        if (q == z.child.end())
          break;
        node = q->second;
      }
    }
  }

  void write(const Path &out) const {
    std::ofstream f(out, std::ios::binary);
    f.exceptions(std::ios::badbit | std::ios::failbit);
    for (auto i : ends)
      f.write(reinterpret_cast<const char *>(&nodes[i].count), sizeof(Id));
    f.close();
  }
};
} // namespace literal

int main(int argc, char **argv) try {
  if (argc != 4)
    throw std::runtime_error("Give training text, strings and output file");
  literal::Patterns wanted(literal::Map<literal::Id>(argv[2]).data());
  wanted.scan(literal::Map<literal::Id>(argv[1]).data());
  wanted.write(argv[3]);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
