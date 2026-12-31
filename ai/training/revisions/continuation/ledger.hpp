// Keep the actual words issued before reading evaluation labels. Many
// alternatives give exactly the same answer. Store it once at that cut.
#pragma once
#include "writer.hpp"

namespace revision {
struct Receipt {
  Record record;
  Id offset;
  std::array<Byte, rules> ids;
  Byte size;
  std::array<Byte, 3> padding;
};
static_assert(sizeof(Receipt) == 204);
class Issue {
  Binary receipts, words;
  Id at = 0;

public:
  explicit Issue(const Path &folder)
      : receipts(folder / "receipts"), words(folder / "words.bin") {}
  void add(const Summary &summary) {
    Receipt r{};
    r.record = summary.record;
    r.offset = at;
    Set entries{};
    for (Id k = 0; k < rules; ++k) {
      const auto &answer = summary.responses[k];
      Id j = 0;
      while (j < r.size && entries[j] != answer)
        ++j;
      if (j == r.size) {
        entries[j] = answer;
        ++r.size;
        words.add(answer);
        ++at;
      }
      r.ids[k] = j;
    }
    receipts.add(r);
  }
  void close() {
    receipts.close();
    words.close();
  }
};
struct Issued {
  File<Receipt> receipts;
  File<Reply> words;
  explicit Issued(const Path &folder)
      : receipts(folder / "receipts"), words(folder / "words.bin") {
    require(receipts.size() && receipts[0].offset == 0 &&
                receipts[receipts.size() - 1].offset +
                        receipts[receipts.size() - 1].size ==
                    words.size(),
            "Incomplete ledger");
  }
  const Reply &reply(Id i, Id r) const {
    const auto &item = receipts[i];
    return words[item.offset + item.ids.at(r)];
  }
};
} // namespace revision
