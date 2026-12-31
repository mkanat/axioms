// Ask the same questions on the remaining rows. Preserve original
// ordinals so a change in tie order cannot affect any comparison.
#include "align.hpp"
using namespace articles;
namespace {
struct Entry {
  Vote first{};
  Id count = 0;
  void add(Id score, Id row) {
    first.add(score, row);
    ++count;
  }
};
static_assert(sizeof(Entry) == 16);
using Pile = std::vector<Entry>;
struct Choices {
  Pile en, simple;
  Choices(Id n, Id m) : en(n), simple(m) {}
  void load(const Path &dir, const std::string &mode) {
    auto initial = [&](Pile &q, const std::string &lang) {
      std::ifstream f(dir / (mode + "." + lang), std::ios::binary);
      Decisions d{};
      for (auto &entry : q) {
        require(bool(f.read(reinterpret_cast<char *>(&d), sizeof(d))),
                "Incomplete initial choices");
        entry = {d.vote[places], d.candidates};
      }
      require(f.peek() == EOF, "Unexpected trailing records");
    };
    initial(en, "en");
    initial(simple, "simple");
  }
  void save(const Path &dir, const std::string &prefix) const {
    auto write = [&](const Pile &q, const std::string &lang) {
      std::ofstream out(dir / (prefix + "." + lang), std::ios::binary);
      out.exceptions(std::ios::badbit | std::ios::failbit);
      out.write(reinterpret_cast<const char *>(q.data()),
                sizeof(Entry) * q.size());
      out.close();
    };
    write(en, "en");
    write(simple, "simple");
  }
};
struct Removed {
  std::vector<uint8_t> left, right;
  explicit Removed(const Choices &starting)
      : left(starting.en.size()), right(starting.simple.size()) {
    take(starting);
  }
  void take(const Choices &v) {
    for (Id j = 0; j < right.size(); ++j) {
      const auto &s = v.simple[j].first;
      if (s.ties != 1 || !v.en[s.row].first.unique_for(j))
        continue;
      require(!left[s.row] && !right[j], "Repeated assignment");
      left[s.row] = right[j] = 1;
    }
  }
  bool has(Id row) const {
    return row < left.size() ? left[row] : right[row - left.size()];
  }
};
void recount(Origins &old, const Removed &unavailable) {
  auto &all = old.events;
  std::erase_if(all,
                [&](Wide event) { return unavailable.has(event & address); });
  for (auto &row : old.ready)
    row.clear();
  Id n = unavailable.left.size();
  for (Id begin = 0; begin < all.size();) {
    Wide kind = all[begin] >> row_bits;
    Id end = begin + 1;
    while (end < all.size() && (all[end] >> row_bits) == kind)
      ++end;
    if (end - begin <= 2 * common_limit) {
      Id boundary = begin;
      while (boundary < end && (all[boundary] & address) < n)
        ++boundary;
      Id l = boundary - begin, r = end - boundary;
      if (l && r && l <= common_limit && r <= common_limit) {
        Posting item{begin, uint8_t(l), uint8_t(2 * common_limit + 1 - l - r),
                     kind > form};
        for (Id k = boundary; k < end; ++k)
          old.ready[(all[k] & address) - n].push_back(item);
      }
    }
    begin = end;
  }
}
Choices nominate(const Rows &en, const Rows &simple, const Removed &old,
                 const Origins &origins) {
  Choices now(en.size(), simple.size());
  std::vector<Features> evidence(en.size());
  std::vector<Id> found;
  std::vector<Id> positions(std::max(en.vocabulary, simple.vocabulary) + 1,
                            none);
  for (Id j = 0; j < simple.size(); ++j) {
    if (old.right[j])
      continue;
    for (auto t : simple[j].first)
      positions[t.value & form] = t.at;
    found.clear();
    origins.collect(j, evidence, [&](Id i) { found.push_back(i); });
    for (Id i : found) {
      if (!old.left[i]) {
        auto rank = Displacements(en[i], simple[j], positions)
                        .rank(evidence[i])[places];
        now.en[i].add(rank, j);
        now.simple[j].add(rank, i);
      }
      evidence[i] = {};
    }
    for (auto t : simple[j].first)
      positions[t.value & form] = none;
  }
  return now;
}
void run(const Path &folder, const Path &out, bool hidden) {
  std::string mode = hidden ? "hidden" : "visible";
  Rows en(folder / "public" / "en", hidden),
      simple(folder / "public" / "simple", hidden);
  Choices first(en.size(), simple.size());
  first.load(folder / "out", mode);
  Origins origins(en, simple);
  // Recount erases incidence records permanently. Finish the frozen
  // experiment before this branch begins.
  for (bool changed : {false, true}) {
    Removed reserved(first);
    for (Id k : {2, 3}) {
      if (changed)
        recount(origins, reserved);
      auto choices = nominate(en, simple, reserved, origins);
      auto prefix = mode + "." + (changed ? "recount" : "frozen") + "." +
                    std::to_string(k);
      choices.save(out, prefix);
      reserved.take(choices);
    }
  }
}
} // namespace
int main(int argc, char **argv) try {
  require(argc == 3, "Expected directory of observations and a destination");
  for (bool hidden : {true, false})
    run(argv[1], argv[2], hidden);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
