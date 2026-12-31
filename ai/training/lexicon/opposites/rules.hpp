#pragma once
#include "rows.hpp"
#include <unordered_map>

using Gap = std::array<Id, radius - 1>;
struct Mix {
  std::size_t operator()(const Gap &gap) const {
    std::size_t h = 0;
    for (auto w : gap)
      h = h * 1000003U + w;
    return h;
  }
};

struct Rule {
  Id id, mask, earlier, between, left = 0, extra = 0;
  Gap gap{};

  bool admits(Id previous, Id before) const {
    return (!earlier || previous == left) && (earlier < 2 || before == extra);
  }
};

std::vector<Rule> rules(const std::string &path) {
  std::ifstream in(path);
  std::vector<Rule> table;
  Id id;
  while (in >> id) {
    Rule r{};
    r.id = id;
    in >> r.mask >> r.earlier >> r.between;
    if (!in || r.earlier > 2 || !r.between || r.between >= radius || !r.mask ||
        r.mask >= 256)
      throw std::runtime_error("Invalid marker");
    if (r.earlier == 2)
      in >> r.extra;
    if (r.earlier)
      in >> r.left;
    for (Id j = 0; j < r.between; ++j)
      if (!(in >> r.gap[j]) || !r.gap[j])
        throw std::runtime_error("Missing gap");
    table.push_back(r);
  }
  if (!in.eof() || table.empty())
    throw std::runtime_error("Missing rules");
  return table;
}

template <class T> void store(std::ostream &f, const T &record) {
  f.write(reinterpret_cast<const char *>(&record), sizeof record);
}
