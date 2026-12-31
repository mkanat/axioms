#pragma once
#include "../input.hpp"

// Use every direct and several-position offer, including an agreement
// with One. Keep the other sparse sources as changes. A second way to
// measure the independent evidence of an article is to see if omitting
// the article itself would change a tied outcome.
namespace corroboration {
using namespace combined;
enum Action : Id {
  fallback,
  confirmed,
  shorter,
  direct,
  first,
  partner,
  several,
  tied,
  restored,
  training,
  actions
};
constexpr std::array names{"fallback", "confirmed", "shorter", "direct",
                           "first",    "partner",   "several", "tied",
                           "restored", "training"};
static_assert(actions == names.size());
enum Tie { revise, none, full, alternative, regardless };
enum Initial { whole_only, both, neither };
struct Choices {
  bool ignore_direct = false, ignore_joint = false, echo = false,
       no_short = false, joint_first = false, ties_first = false;
  Tie tie = revise;
  Initial start = whole_only;
  bool permit_end = false;
};
struct Offers {
  Table primary;
  bool has_direct, has_joint;
  Reply transfer, train, local_vote, elected;
  const Reply &answer(Action what) const {
    switch (what) {
    case fallback:
      return primary.reply[strong];
    case confirmed:
      return primary.reply[moved];
    case shorter:
      return transfer;
    case direct:
      return primary.reply[article];
    case first:
      return primary.reply[opening];
    case partner:
      return primary.reply[agreement];
    case several:
      return primary.reply[joint];
    case tied:
      return local_vote;
    case restored:
      return elected;
    case training:
      return train;
    default:
      throw std::logic_error("Bad action");
    }
  }
  Action choose(Choices opt = {}) const {
    auto &t = primary;
    auto &r = t.reply;
    if (!opt.permit_end && !r[strong][0])
      return fallback;
    if (t.changes & bit(moved))
      return confirmed;
    if (t.whole && !opt.no_short && transfer != r[plain])
      return shorter;
    bool use_direct = has_direct &&
                      (!opt.ignore_direct || (t.changes & bit(article))) &&
                      (opt.echo || t.visible.earlier[0] == missing ||
                       r[article] != t.visible.earlier);
    bool use_joint =
        has_joint && (!opt.ignore_joint || (t.changes & bit(joint)));
    if (use_joint && opt.joint_first)
      return several;
    if (use_direct)
      return direct;
    if ((opt.start == both || (t.whole && opt.start == whole_only)) &&
        t.visible.first && (t.changes & bit(opening)))
      return first;
    if (!t.whole && (t.changes & bit(agreement)))
      return partner;
    if (use_joint && !opt.ties_first)
      return several;
    if (!t.whole || t.visible.column == t.visible.one) {
      if (opt.tie == regardless && t.differs(elected, r[plain]))
        return restored;
      if (opt.tie == full && t.differs(local_vote, train))
        return tied;
      if ((opt.tie == alternative || opt.tie == revise) &&
          t.differs(elected, train)) {
        if (opt.tie == alternative)
          return training;
        return elected == local_vote ? tied : restored;
      }
    }
    return use_joint ? several : fallback;
  }
};
} // namespace corroboration
