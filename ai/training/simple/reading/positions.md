# Can new words tell us which value occupies a position?

A supplementary test set before reading the paired rows. It builds on the
[controlled exchange](plan.md#same-numbers-different-positions) and the
[paper's recursive process](../../../symbols.md#a-recursive-process-for-learning).
Suppose that one introduction says
`the shop was established in 1812 and closed in 1830` and another says
`it opened in 1812 but shut in 1830`. The four digits allow two alignments.
Repeated observations might justify aligning `opened` with `established` and
`shut` with `closed` elsewhere, when we have to provide the proper numbers
ourselves. Shared nearby positions can also reflect the year of a different
event or very common wording.

## Keep both margins fixed

Use the equal-title training pairs only, with four-digit ASCII Masses. On each
page where at least two distinct such spellings each occur exactly once in both
openings, take a single pair in stable shuffled order. Split pages into two
independently hashed halves A and B. Keep all numeric tokens out of the word
evidence. Positions include punctuation and numbers even when the position is
unavailable as evidence. Admit all other spellings by case-folded Mass,
including punctuation. Also test only words made of letters.

In A use both chosen numbers as origins. Record each spelling at −1 through −6
relative to the number in a Simple introduction and each at −6 through +6 other
than zero relative to the counterpart in the ordinary introduction. Retain the
two signed positions in every observation. For a proposed pair of these rows of
positions, count each of the following separately.

- The number of Simple positions with at least one corresponding ordinary
  position witnessed in at least two other training articles.
- The number of ordinary positions with at least one such Simple position.
- The number of witnessed position pairs.

One article supplies at most one observation per correspondence even if both
numbers supply it. The primary comparison uses the **sum of the first two
counts**. Test each count alone, lower the two-article requirement to one and
count positions even if only the spellings were shared. Report results also when
requiring equality of the spellings of the two neighboring Masses. The opening
width, minimum support and preferences here are choices made for these tests.

Try three ways of assigning the observations in training. Align each number with
its exact counterpart, exchange the counterparts, or pair the first number with
the first and the second with the second. This keeps each side's two rows of
positions identical across the three trials. Measure how often order alone would
have supplied the correct alignment. The comparison of correct with crossed
alignments is the primary test.

## Learn again after suppressing the identifying Masses

In B retain the two chosen positions per side, but hide which number is which.
Give both possible assignments of Simple positions to ordinary positions a turn.
Ask for strict preference for the same assignment **from all four individual
origins**, using the first-half correspondences. Accept those pairs as new
origins despite not giving the algorithm their identifying Masses. Leave ties or
disagreements unresolved. Assess the accepted matches against their real
correspondences. Record how often these additional observations lead to a new
preference or overturn an earlier one on the test pages.

Use exactly the same accepted articles to repeat the second pass with the
assignments reversed, with ordinal pairing and with the correct numbers
revealed. Use all eligible B pages with correct assignments as a separate
comparison. The number of selection opportunities and the availability of exact
numerical matches on the two sides are advantages built into the task.

## Which number should we write?

Give the initial Simple words immediately before the hidden value in every
eligible [exchange](plan.md#same-numbers-different-positions) and the ordinary
text with the two possible candidate positions. Permit neither the words after
the gap on the Simple side nor the identity of the desired value. Compare the
two positions as above. Replacing one value with the other in the source leaves
the choice of position unchanged by construction. This is a test of which
**role** is inferred, not two independent predictions of the same role. Do not
use the training mask information about the right neighbor to make a choice.

- Compare choosing the first available candidate, the nearest distance to Start
  and the longest continuous left agreement. Also count exact same-position
  matches among the six preceding positions, signs reversed on the ordinary
  side, and common spellings in those six preceding positions ignoring order.
- Give a tie half credit and report wins, ties and losses. Score the cases with
  x earlier and x later in the source separately and with equal weight. Keep the
  natural proportions too. Compare cases where the baseline positions tie, cases
  where both numbers can occupy the same two observed slots, and cases where
  matching spellings provide no evidence or disagree with the learned positions.
  Measure changes by article.
- On the subset also containing the second value exactly once in Simple, ask
  whether using the two positions jointly resolves additional cases. Give each
  target the six prior positions with any numeric tokens withheld. Compare the
  two possible assignments by total supported positions and examine the strict
  reciprocal condition separately. This is a second task with more information.
- The [free writer](../write/) is asked separately at the same cuts and three
  positions earlier where possible. It gets the entire ordinary paragraph and no
  shortlist or value markers. Distinguish writing the exact continuation through
  the value from merely hitting that position, both before and after altering
  the source.

Individual article pairs can contain distinct events about the same subject. The
[blind judgments](number.md) help assess the premise and are never used to
choose a position. Use development and calibration to verify the procedures,
then preserve the two held-out partitions separately. Record any changes to this
design before those partitions are opened.
