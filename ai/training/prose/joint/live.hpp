// These three methods have the same inputs. Supply the exact literal
// One record from the visible words only. Positive addresses include End.
#pragma once
#include "selected.hpp"
#include <memory>

namespace joint_writer {
class Live {
  struct Storage {
    File<Id> text, counts, positions;
    explicit Storage(const Path &index)
        : text(index / "text"), counts(index / "counts"),
          positions(index / "positions") {}
  };
  std::unique_ptr<Storage> owned;
  Span text, offsets, positions;
  Search rare_search;
  ::gap::Access index;
  ::gap::Search gap_search;

  static Literal query(Span prompt, Id width, Id first_votes, Id votes,
                       Id flags) {
    if (prompt.empty() || prompt.size() >= missing || width > prompt.size() ||
        std::ranges::find(prompt, 0) != prompt.end())
      throw std::invalid_argument("Expected a nonempty visible prefix");
    return {width, 0, 0, 0, votes, 0, first_votes, flags};
  }

  static Preference preference(bool whole) {
    return whole ? selected_six : selected_next;
  }

public:
  explicit Live(const Path &base)
      : owned(std::make_unique<Storage>(base / "links" / "index")),
        text(owned->text.view()), offsets(owned->counts.view()),
        positions(owned->positions.view()), index(text, offsets, positions),
        gap_search(text) {}
  Live(Span words, Span counts, Span sites)
      : text(words), offsets(counts), positions(sites),
        index(text, offsets, positions), gap_search(text) {}

  Row rare_evidence(Span prompt, Id width) {
    auto q = visible(prompt);
    auto a = choose(q, offsets, width);
    if (!a.x)
      return {};
    auto where =
        positions.subspan(offsets[a.x], offsets[a.x + 1] - offsets[a.x]);
    rare_search.align(text, where, a.x);
    return {0, a.d, rare_search.write(q, a.d)};
  }

  ::gap::Answer gap_evidence(Span prompt, Id width) {
    Id n = prompt.size();
    ::gap::Recent recent;
    if (width + 2 > std::min(n, ::gap::longest))
      return {};
    for (Id i = n - std::min(n, ::gap::longest); i < n; ++i)
      recent.add(index.ending(prompt.first(i + 1)));
    auto trial = ::gap::plan(recent, width, n);
    return gap_search.write(0, prompt, width, trial);
  }

  Id rare(Span prompt, Id width, Id first_votes, Id votes, Id flags,
          bool whole) {
    auto a = query(prompt, width, first_votes, votes, flags);
    return apply(rare_evidence(prompt, width), a)[preference(whole).anchored];
  }
  Id gap(Span prompt, Id width, Id first_votes, Id votes, Id flags,
         bool whole) {
    auto a = query(prompt, width, first_votes, votes, flags);
    auto site = ::gap::choose(gap_evidence(prompt, width), a,
                              whole)[preference(whole).single_gap];
    return site ? site + 1 : 0;
  }
  Id complete(Span prompt, Id width, Id first_votes, Id votes, Id flags,
              bool whole) {
    auto mode = preference(whole).order;
    Id a = mode == gap_only
               ? 0
               : rare(prompt, width, first_votes, votes, flags, whole);
    Id b = mode == rare_only
               ? 0
               : gap(prompt, width, first_votes, votes, flags, whole);
    return combine(text, a, b, mode, whole);
  }
};
} // namespace joint_writer
