# When is a position more useful than a word?

Suppose the same kind of opening has attracted seven votes to take the Mass two
places earlier. It matters whether all seven voters used the same actual word.
They could be showing where _that particular word_ goes. Now suppose that all
seven used different words. The shared displacement is a plausible way to place
a previously unseen Mass.

The [main writer](../procedure.md) can move along the ordinary account from its
current origin. The [first extension](plan.md) allows a movement backwards as
well and tests taking a word observed just once in its ordinary account. The
[second extension](variation.md) looks inside the winning displacement to see
which spellings provided the votes.

## What led to the additional comparison

On development and calibration, making signed movement more widely available
hurt overall. On calibration `expand` recovered 70,020 exact sixes against the
primary writer's 70,521, winning 969 and losing 1,470. Restricting to the 18,698
cases where the author next supplied a decimal digit string, it won 116 and lost
10 at that position. The writer has no digit rule.

Direction mattered a great deal against one particular control. In 1,364
backward projections a sign reversal could be made and supplied a different
Mass. The proposed direction got 1,142 right and its mirror just six. But taking
the most frequent actual next word of the same aligned observations got 1,143
right. The original writer got 1,150. Receiving the right answer after moving in
a particular direction does not by itself establish the need to move.

Keep the original writer unless both alignments agree on the very same valid
nonzero signed movement under expand. Call this `transfer`. Try requiring
evidence for _different_ Masses making that move, examined separately inside the
winning votes of both alignments.

| Restriction on transfer                  | Calibration next gains / losses | Development next gains / losses | Calibration six gains / losses |
| ---------------------------------------- | ------------------------------: | ------------------------------: | -----------------------------: |
| All actual spellings in each group agree |                        72 / 344 |                         14 / 78 |                       83 / 710 |
| At least two spellings each way          |                        274 / 47 |                         58 / 12 |                       195 / 69 |
| No individual spelling holds a majority  |                        246 / 34 |                          51 / 7 |                       152 / 49 |
| Same, accepting only earlier positions   |                          93 / 7 |                          18 / 1 |                        70 / 10 |

Every comparison in this table is against the original chosen writer. The
no-majority check (`diffuse`) was the designated comparison for the follow-up.
Most of the 387,337 calibration openings did not change. Just 393 next decisions
changed. Gains outnumbered losses on 229 pages and losses outnumbered gains
on 31. In the different-title calibration cohort the same rule made 44 changes
among 51,671 openings with 23 gains and four losses. These checks reuse
development text and could depend on shared templates.

## Implementation and interpretation

[The implementation](motion.hpp) compares the two registers at the same origins
as the original writer. A winning vote is first interpreted at the new ordinary
origin. The record retains its signed displacement separately, so agreeing about
an answer by different movements is distinguishable from agreement on the same
movement.

The least restrictive `one` and `popular` controls are included. Widening the
number of opportunities can increase correct answers on previously unseen sixes
even when the total number of correct answers drops. Inspect both.

The [evaluator](review.py) checks each six-position primary and unpaired reply,
position by position through End and padding, before comparing alternatives. The
output checks the number of next words, real sixes and sixes through End.
Negative and positive groups concern the winning Simple-first movement of
`expand`. `flippable` requires a valid and different mirror. `both` requires the
very same instruction in the ordinary-first vote. `mixed` collects different
instructions projecting to the same answer. `earlier_only` asks for a real word
present before the current ordinary origin and absent from there on. Group
membership uses the initial decision. Subsequent words always come from the
method's own reply.

The [result tables](../results/) retain each cohort separately. Run
[the directional commands](../run.md) to rebuild the full set, including the
less common diagnostics.
