#pragma once
#include "source.hpp"
#include <unordered_map>

struct Inventory {
  std::vector<Form> form;
  std::vector<Frequency> freq;
  std::vector<Id> single;
  std::vector<uint8_t> flags;
  std::unordered_map<Form, Id, FormHash> multi;

  explicit Inventory(const fs::path &p) : flags(load<uint8_t>(p / "flags")) {
    auto counts = load<Frequency>(p / "counts");
    single.assign(flags.size(), UINT32_MAX);
    std::ifstream in(p / "inventory");
    Frequency f;
    Form x;
    Id low = UINT32_MAX;
    while (in >> x[0] >> x[1] >> x[2] >> f.tokens >> f.pages) {
      Id id = form.size();
      if (x[1])
        multi.emplace(x, id);
      else
        single[x[0]] = id;
      form.push_back(x);
      freq.push_back(f);
      low = std::min(low, f.pages);
    }
    if (!in.eof() || form.empty())
      throw std::runtime_error("Missing candidate inventory");
    for (Id i = 1; i < flags.size(); i++)
      if (counts[i].pages < low)
        flags[i] = 0;
  }

  template <class F> void all(Line a, F visit) const {
    for (Id i = 0; i < a.size(); i++) {
      Id u = single[a[i]];
      if (u != UINT32_MAX)
        visit(i, u);
    }
    capitals(a, flags, [&](Id i, Form x) {
      auto it = multi.find(x);
      if (it != multi.end())
        visit(i, it->second);
    });
  }
};
