// Repeated writing only sees the actual prefix once. After that the
// writer's own decisions become available positions.
#pragma once
#include "ledger.hpp"
#include <map>

namespace revision {
constexpr Id limit = 36;
enum Stop : Id { full, ended, abstained, skipped };
struct Draft {
  Stop reason{};
  Id n{};
  std::array<Id, limit> words{};
};
static_assert(sizeof(Draft) == 38 * sizeof(Id));
constexpr std::array<Rule, 11> methods{
    literal, base,    bridge,   marked,     combined,    base,
    marked,  columns, base_col, marked_col, combined_col};
constexpr std::array<Id, methods.size()> strides{6, 6, 6, 6, 6, 1,
                                                 1, 1, 1, 1, 1};
constexpr Id old_copy = methods.size(), wrong = old_copy + 1, once = wrong + 1,
             fixed_origin = once + 1, fixed_donor = fixed_origin + 1,
             writers = fixed_donor + 1;
constexpr std::array<std::string_view, writers> writers_names{
    "current6",   "base6",       "bridge6",       "marked6",
    "combined6",  "base1",       "marked1",       "columns1",
    "base_col1",  "marked_col1", "combined_col1", "copy",
    "wrong_old6", "once6",       "origin6",       "donor6"};
constexpr Id fifth = 1, difference = 2, pair = 4, switch_reply = 8;
struct PanelDrafts {
  Id number{}, flags{}, swapped{};
  std::array<Draft, writers> written{};
  // Bit k records a decision after k six-position replies by marked6.
  Id offers{}, returns{}, changes{};
};

static_assert(sizeof(PanelDrafts) == 614 * sizeof(Id));
using Words = std::vector<Id>;
class Session {
  Archive &archive;
  Span past, start;
  Trace initial;
  std::map<Words, Summary> memory;
  const Summary &summary(const Words &visible, const Trace &trace) {
    Words generated(visible.begin() + start.size(), visible.end());
    auto [it, created] = memory.try_emplace(generated);
    if (created)
      it->second = ask(archive, past, visible, trace);
    return it->second;
  }

  Reply offer(Rule method, const Words &visible, const Trace &trace) {
    if (method == literal || method == columns) {
      auto counted = archive.current_only(visible).poll.raw;
      return (method == literal ? counted.whole : counted.column).key;
    }
    if (trace.literal.width &&
        (method == base || method == base_col || method == marked ||
         method == marked_col || method == bridge))
      return take(past, trace.literal.near);
    return summary(visible, trace).responses.at(method);
  }

public:
  Session(Archive &source, Span old, Span visible)
      : archive(source), past(old), start(visible), initial(old) {
    for (Id w : visible)
      initial.add(w);
  }
  Draft generate(Rule method, Id stride, Reply first = abstention(),
                 bool verify = false) {
    Draft result;
    auto trace = initial;
    Words visible(start.begin(), start.end());
    while (result.n < limit) {
      auto next = offer(method, visible, trace);
      if (verify && !result.n && first != next)
        throw std::logic_error("Different opening vote in live reader");
      if (next.front() == missing) {
        result.reason = abstained;
        return result;
      }
      for (Id i = 0; i < stride && result.n < limit; ++i) {
        if (!next[i]) {
          result.reason = ended;
          return result;
        }
        result.words[result.n++] = next[i];
        visible.push_back(next[i]);
        trace.add(next[i]);
      }
    }
    return result;
  }
  // First preserve the entire selected proposal, then copy continuously
  // from the same older source or the original training witness.
  static Draft extend(const Draft &selected, Id used, Span after) {
    if (used > selected.n)
      return selected; // joint End inside proposal
    Draft result{};
    std::copy_n(selected.words.begin(), used, result.words.begin());
    result.n = used;
    for (Id w : after) {
      if (result.n == limit || !w)
        break;
      result.words[result.n++] = w;
    }
    result.reason = result.n == limit ? full : ended;
    return result;
  }
  void alternatives(PanelDrafts &result) {
    const Draft &draft = result.written[3];
    auto &first = result.written[once];
    auto &old = result.written[fixed_origin];
    auto &donor = result.written[fixed_donor];
    first = old = donor = draft;
    auto trace = initial;
    Words visible(start.begin(), start.end());
    Id first_end = missing;
    for (Id at = 0; at <= draft.n && at < limit; at += horizon) {
      if (!trace.literal.width) {
        const auto &question = summary(visible, trace);
        const auto &r = question.record;
        if (r.flags & 1) {
          Id flag = 1U << (at / horizon);
          result.offers |= flag;
          if (r.before < horizon)
            result.returns |= flag;
          if (question.responses[marked] != question.responses[base])
            result.changes |= flag;
          if (first_end == missing) {
            first_end = at + horizon;
            Id source = r.site + 1;
            Span text = archive.data.current.words.view();
            for (Id i = 0; i < horizon && text[source]; ++i)
              ++source;
            old = donor = extend(draft, first_end, text.subspan(source));
            if (r.before < horizon) {
              Id next = r.anchor + r.resume + horizon - r.before;
              old = extend(draft, first_end,
                           past.subspan(std::min<size_t>(next, past.size())));
            }
          }
        }
      }
      for (Id j = at; j < std::min(at + horizon, draft.n); ++j) {
        trace.add(draft.words[j]);
        visible.push_back(draft.words[j]);
      }
    }
    // Never call the paired rule after its first eligible proposal.
    if (first_end <= draft.n && first_end < limit) {
      auto state = initial;
      Words opening(start.begin(), start.end());
      first = {};
      for (; first.n < first_end; ++first.n) {
        Id w = first.words[first.n] = draft.words[first.n];
        opening.push_back(w);
        state.add(w);
      }
      while (first.n < limit) {
        auto block = offer(base, opening, state);
        for (Id word : block) {
          if (word == missing || word == 0) {
            first.reason = word ? abstained : ended;
            return;
          }
          first.words[first.n++] = word;
          opening.push_back(word);
          state.add(word);
        }
      }
    }
  }
  Draft straight() const {
    Id pos = initial.literal.width ? initial.literal.near : initial.anchor().a;
    auto more = past.subspan(pos);
    Draft result;
    result.n = std::min<size_t>(limit, more.size());
    std::ranges::copy(more.first(result.n), result.words.begin());
    result.reason = result.n == limit ? full : ended;
    return result;
  }
};
} // namespace revision
