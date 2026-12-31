// Repeated Collections and the Masses on either side of their earlier uses.
#pragma once
#include "../position.hpp"
#include <vector>

namespace returns {
using namespace prose;
constexpr Id limit = 5;
constexpr Id look = horizon + limit - 1;
using Wide = uint64_t;

// A distinctive Mass may also be previously unseen. Use only its number of
// training observations. Zero is never a word.
struct Spellings {
  File<Id> offsets;
  File<uint8_t> alphabet;
  std::vector<uint8_t> rare;
  explicit Spellings(Source s)
      : offsets(s.index() / "counts"), alphabet(s.target() / "letters"),
        rare(alphabet.size()) {
    require(offsets.size() <= alphabet.size() + 1 && offsets.size() >= 2 &&
                offsets[1] == 0 && !alphabet[0],
            "Incorrect training vocabulary");
    Id n = offsets[offsets.size() - 1];
    for (Id i = 1; i < rare.size(); ++i) {
      Id count = i + 1 < offsets.size() ? offsets[i + 1] - offsets[i] : 0;
      rare[i] = alphabet[i] && Wide(count) * 3100 < n;
    }
  }
  bool letter(Id w) const { return alphabet[w]; }
  bool special(Id w) const { return rare.at(w); }
};

// Every earlier X and Y, their widths w and v, the training origin p,
// the offset of the return from the start of the proposed continuation h,
// and the observed widths on either side. x is prompt-relative.
// The other text positions p and y are absolute training addresses.
struct Pair {
  Id number, p, x, y, left, right;
  uint8_t w, v, h, flags;
  bool start() const { return flags & 1; }
  bool joined() const { return flags & 2; }
  bool unchanged() const { return flags & 4; }
};
static_assert(sizeof(Pair) == 28);

inline Path output(Source s) { return s.dir() / "returns"; }
inline Path name(Source s, const std::string &kind, const std::string &role) {
  return output(s) / (s.split + "." + kind + "." + role);
}
} // namespace returns
