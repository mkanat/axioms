// Reuse only the sealed answers and compare them with the author after writing.
#pragma once
#include "chain.hpp"
#include <memory>
namespace chains {
struct Stream {
  std::unique_ptr<File<Written>> file;
  Id next = 0;
  void load(const Path &p) { file = std::make_unique<File<Written>>(p); }
  Reply take(Id i, const Reply &base) {
    if (next < file->size() && (*file)[next].number == i)
      return (*file)[next++].proposal;
    return base;
  }
  void check() const {
    require(!file || next == file->size(), "Out of order or excess answers");
  }
};

struct Ledger {
  File<combined::Prior> prior;
  std::array<Stream, options> inputs{};
  Id total;
  Ledger(Source s, bool pilot, const Path &extra)
      : prior(s.table("combined", "prior")) {
    auto other = pilot ? s.root.parent_path() / "history" / "pilot"
                       : s.dir() / "history";
    bool more = extra != "-";
    total = more ? modes : modes - 4;
    for (Id col = 0; col < 2; ++col) {
      std::string task = col ? "next" : "six";
      inputs[writer(strong, col)].load(
          s.table("literal", (pilot ? "short_" : "strong_") + task));
      inputs[writer(article, col)].load(
          other / (s.split + (col ? ".change" : ".sixchange")));
      inputs[writer(unified, col)].load(s.table("combined", task));
      if (more)
        inputs[writer(additional, col)].load(extra.string() + "." + task);
    }
  }
  static void validate(const Reply &a) {
    if (a[0] == missing) {
      require(a == abstention(), "Malformed abstention");
      return;
    }
    bool stopped = false;
    for (auto w : a) {
      if (w == missing || (w && stopped))
        throw std::runtime_error("Malformed reply");
      stopped |= !w;
    }
  }
  void read(Id number, Span row, bool first, std::vector<Answers> &answers) {
    answers.resize(row.size());
    for (Id i = 0; i < row.size(); ++i) {
      auto &a = answers[i];
      auto &p = prior[i + number];
      if (p.first != first)
        throw std::runtime_error("Paragraph mismatch");
      if (i + 1 >= horizon) {
        if (!std::equal(p.earlier.begin(), p.earlier.end(),
                        row.begin() + i + 1 - horizon))
          throw std::runtime_error("Wrong visible ending");
      } else if (p.earlier != abstention())
        throw std::runtime_error("Excess visible ending");
      for (Id col = 0; col < 2; ++col) {
        auto &base = a[writer(one, col)];
        base = col ? p.column : p.one;
        for (Id j = writer(strong, col); j < total / 2; j += 2) {
          if (j == writer(guarded, col)) {
            auto &chosen = a[writer(article, col)];
            a[j] = chosen == p.earlier && chosen[0] != missing ? base : chosen;
          } else {
            a[j] = inputs[j].take(i + number, base);
          }
          validate(a[j]);
        }
        validate(base);
      }
    }
  }
  void check(Id n) const {
    require(n == prior.size(), "Unexpected number of openings");
    for (auto &x : inputs)
      x.check();
  }
};
} // namespace chains
