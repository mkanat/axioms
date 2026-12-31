// Collect training origins for sampled triples in a single forward scan.
// This tool has no postings, ballots or evidence files as inputs.
#include "tables.hpp"
#include <iostream>
#include <unordered_map>

namespace literal {
using Triple = std::array<Id, 3>;
struct Address {
  size_t operator()(const Triple &t) const {
    return (size_t(t[0]) * 1000003 + t[1]) * 1000003 + t[2];
  }
};

void sample(const Path &text, const Path &wanted, const Path &out, Id limit) {
  Map<Id> training(text);
  Map<Triple> queries(wanted);
  std::unordered_map<Triple, std::vector<Id>, Address> groups;
  constexpr size_t capacity = 1u << 20;
  std::vector<bool> needed(capacity);
  for (auto key : queries.data()) {
    needed[Address{}(key) % capacity] = true;
    groups.try_emplace(key);
  }
  // Membership in the small table can only avoid a lookup. Every positive
  // lookup still requires equality of all three spelling identifiers.
  auto t = training.data();
  for (Id i = 4; i < t.size(); ++i) {
    Triple key{t[i - 2], t[i - 1], t[i]};
    if (needed[Address{}(key) % capacity]) {
      auto p = groups.find(key);
      if (p != groups.end() && p->second.size() <= limit)
        p->second.push_back(i);
    }
  }
  std::ofstream stream(out, std::ios::binary);
  stream.exceptions(std::ios::badbit | std::ios::failbit);
  for (auto key : queries.data()) {
    auto &hits = groups.at(key);
    Id count = hits.size();
    stream.write(reinterpret_cast<const char *>(&count), sizeof(count));
    if (count && count <= limit)
      stream.write(reinterpret_cast<const char *>(hits.data()),
                   count * sizeof(Id));
  }
  stream.close();
}
} // namespace literal

int main(int argc, char **argv) try {
  if (argc != 5)
    throw std::runtime_error(
        "Give training text, triples, output and site limit");
  literal::sample(argv[1], argv[2], argv[3], std::stoul(argv[4]));
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
