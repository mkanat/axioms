// All later choices see the method's previous answers in the same trial.
// A cache shares computations only when these entire generated prefixes agree.
#pragma once
#include "reader.hpp"

namespace reapply {
struct Transcript {
  Id number = 0, groups = 0;
  Id site = 0, d = 0, mask = 0, x = 0;
  Id current = 0, same_place = 0;
  Variants direct{}, again{};
};
static_assert(sizeof(Transcript) == 80 * sizeof(Id));

// Asked only on the first proposed return in the original whole choice.
// This extra trace does not feed any response back to the reader.
enum Outcome : Id {
  no_initial_claim,
  prefix_changed,
  alignment_lost,
  longer_alignment,
  unmarked,
  other_position,
  support_lost,
  preserved,
  outcomes
};
constexpr std::array descriptions{
    "no_initial_claim", "prefix_changed", "alignment_lost", "longer_alignment",
    "unmarked",         "other_position", "support_lost",   "preserved"};
static_assert(descriptions.size() == outcomes);
struct Trace {
  Id number, exact, unknown;
  Outcome status;
  Id original, current, width, place, differences;
};
static_assert(sizeof(Trace) == 9 * sizeof(Id));

class Writer {
  struct Reuse {
    Reply prefix;
    Council council;
  };
  std::vector<Id> visible;
  std::vector<Reuse> cache;
  Reader reader;
  Id calls = 0;
  Trace last{};

  const Council &reading(Reply key, Id n) {
    for (auto &entry : cache)
      if (entry.prefix == key)
        return entry.council;
    ++calls;
    check_prefix(key, n);
    auto cut = visible.size();
    visible.insert(visible.end(), key.begin(), key.begin() + n);
    cache.push_back({key, reader.ask(visible)});
    visible.resize(cut);
    return cache.back().council;
  }
  static void check_prefix(Reply key, Id n) {
    if (n >= horizon ||
        !std::ranges::all_of(Span(key).first(n),
                             [](Id x) { return x && x != missing; }) ||
        (n + 1 < horizon && key[n + 1]))
      throw std::runtime_error("Invalid generated prefix");
  }

public:
  explicit Writer(const Path &base) : reader(base) {
    cache.reserve(methods * horizon);
  }
  Council begin(Span prompt) {
    visible.assign(prompt.begin(), prompt.end());
    ++calls;
    return reader.ask(prompt);
  }
  Transcript continue_from(Id i, Id group, const Council &first) {
    Transcript out{};
    out.number = i;
    out.groups = group;
    last = {};
    last.number = i;
    auto &whole = first.marked.whole;
    if (whole && whole->accepted()) {
      out.site = whole->site;
      out.d = whole->d;
      out.mask = whole->mask;
      out.x = whole->x;
      last.exact = whole->exact.varied();
      last.unknown = !whole->frequency;
      last.original = whole->length;
      last.status = prefix_changed;
    }
    out.direct = first.choices;
    cache.clear();
    for (Id k = 0; k < methods; ++k) {
      auto &path = out.again[k];
      for (Id j = 0; j < horizon; ++j) {
        const auto &vote = j ? reading(path, j) : first;
        if (k == move_whole) {
          auto &m = vote.marked.whole;
          if (out.mask && Id(std::countr_zero(out.mask)) == j &&
              std::equal(path.begin(), path.begin() + j,
                         out.direct[move_whole].begin())) {
            last.width = vote.one.width;
            last.current = vote.gap.length;
            if (m) {
              last.place = m->place.count;
              last.differences = m->place.differences;
            }
            if (last.current < last.original + j)
              last.status = alignment_lost;
            else if (last.current > last.original + j)
              last.status = longer_alignment;
            else if (!m)
              last.status = unmarked;
            else if (m->d != out.d + j || !(m->mask & 1u))
              last.status = other_position;
            else
              last.status = m->accepted() ? preserved : support_lost;
          }
          if (m && m->accepted() && (m->mask & 1u)) {
            out.current |= 1u << j;
            if (out.mask && m->d == out.d + j)
              out.same_place |= 1u << j;
          }
        }
        path[j] = vote.choices[k][0];
        if (path[j] == missing)
          std::fill(path.begin() + j, path.end(), missing);
        if (!path[j] || path[j] == missing)
          break;
      }
    }
    if (out.direct[one_column] != out.again[one_column])
      throw std::runtime_error("Literal columns changed after realignment");
    return out;
  }
  const Trace &trace() const { return last; }
  Id queries() const { return calls; }
  Span text() const { return reader.words(); }
};
} // namespace reapply
