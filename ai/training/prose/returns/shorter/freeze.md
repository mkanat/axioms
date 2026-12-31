# Decisions fixed before testing on the held-out articles

Development informed each choice below. The separate [shortening](plan.md),
[continuation](continue.md) and [link comparison](links.md) notes describe the
sequence of questions and the development results that prompted later questions.
The exact [writer](issue.cpp), [conditions](decide.hpp), checks and plans are
listed in the [file digest](before.sha256).

## What to write

All training occurrences have their original paragraph and article boundaries.
The writer sees only the recipient paragraph through the cut. It can use the
case-folded Masses it has written as it goes. Start and End are boundaries and
punctuation has positions. Use the [common numbering](../../files.md). The
changes are confined to the One whole writer.

Let W be the width of the longest literal ending C seen in training, and T the
longest width seen in three distinct training articles. Keep the existing
[One support decision](../support/plan.md) unconditionally. At every other
opening, try the following in order.

1. **Confirm an existing placement.** Where the unrestricted One whole writer
   proposed a transfer with W greater than three, start three positions back
   from the visible cut. Use the [two searches](method.md) for outside articles.
   Drop every article containing C. The proposed placement is `D X E` in place
   of the donor's `D Y E`. A witness must have its own Z, distinct from X and Y,
   in both places. Match the two earlier neighbors, the length and spelling of
   D, and the complete recurrence of Z. Accept if any one of the following
   holds.

   - At least one witness agrees on the six-position reply after substituting X
     for Z, including any earlier End. Alternatively it agrees on the next Mass
     after the complete return **and** on either the fourth position back from
     the cut or the distance from the earlier phrase to its return. In either
     case, veto this route if Y occurs on its own at least once and has strictly
     more article support than X. Use the three positions before the later Y and
     the raw F, Y and X counts from the [fixed phrase study](../fixed/plan.md),
     which exclude the donor article. This veto uses a less restrictive
     condition than that study's own rule.
   - More than half of the outside articles with the earlier position and D
     return their own Z. None puts Y at the proposed position.
   - Considering only the same earlier distance as X, more than half return
     their own Z, and more return Z than put Y there.

2. **Offer a new placement.** When 3 ≤ T < W, take the
   [independently selected marked reply](method.md) from T. The complete list of
   sites must be available at both widths, with at most 256 per width. Exclude
   all W articles. At least two remaining articles using different Zs must agree
   on the full marked reply **and** exact placement. Their article count
   including any other supporting articles must strictly exceed the winning
   literal Three reply's site count, before exclusions. Finally, either W = T +
   1, or the earlier X is entirely before C and D agrees with the literal One
   answer. The first alternative can use part of C itself for X.
3. Otherwise keep the literal One answer, including any abstention.

Both decisions are also recorded independently on openings left by support. Keep
the confirmation on any conflict. No intervention consults a target label,
number of hidden positions, overlap, future text or reference. Run on every
opening. Save all choices before measuring their success.

## What to test

- **Primary comparison.** Does the combined writer improve the number of exact
  replies of six real positions over the prior One support writer? Count both
  gains and losses including every affected opening. Expect a net gain also when
  keeping just the first changed six per article, excluding shared paragraphs or
  32-position runs, and considering each of the two new decisions separately.
  Compare unrestricted returns and the combined rule to literal One on the same
  split.
- **Placement.** Expect more complete X occurrences at the proposed signed
  displacement than at the adjacent positions. Inspect the cases where Y
  actually stayed, and compare shifting the placement, copying a neighboring
  Collection and inserting X with no removal. Count successes among outputs
  absent from training. Use the [fixed contrasts](bench.cpp) and
  [paired examples](match.cpp) to compare weak and strong observations. In
  particular, a single outside use gives no denominator. Expect the transfers to
  do better where a majority of observed opportunities return Z than where at
  most one in ten do.
- **Secondary continuation comparison.** Require agreement of the actual donor
  and the recorded witnesses through at least three positions beyond X and at
  least six in total. Use the longer of these commitments, then allow another
  decision. Compare exact twelve-position gains and losses against the support
  writer, then against applying precisely the same requirement while asking
  again after six. Expect positive differences. Keep the concentration and
  overlap checks. The [remaining comparisons](continue.md), including
  twenty-four positions, examine the scope of any effect.
- **References.** Ask whether the width change correctly moves linked
  destinations after X. Compare unequal widths at six and through the longer
  twenty-four-position projection, holding the donor fixed. Inspect agreement
  with other occurrences of the same Mass and the coverage of aliases. Keep
  these [outcomes](links.md) separate from every choice of words.

These are paired counts. Consecutive openings overlap. Distinct donor and
recipient articles can share substantial text. The tables include many
diagnostic subsets. An isolated favorable subset carries little weight,
especially where only a few articles account for its successes.
