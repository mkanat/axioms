# What should go between two words?

Give a writer an earlier version of a paragraph and the later one with some
words removed. Leave **no marks** where they were. Do not supply the length of
the intended paragraph or say whether anything was removed. Can the writer put
the complete paragraph back together? What if it was already complete?

This follows
[the paper's example of aligning Collections](../../../../symbols.md#alignment-of-collections).
If two visible Masses once enclosed other words, we have an observed way of
filling that interval. We can also observe them adjacent. Which arrangement is
now wanted is a separate question.

On development, transferring the earlier intervals on one greatest ordered
alignment restored **39,005 of 62,713** complete first paragraphs. Where neither
input alone was right, it restored 6,296 of 29,885. It also damaged **9,188**
paragraphs when shown the same later versions with nothing removed. We need to
account for all three outcomes. The
[additional training comparison](observations/README.md) asks whether natural
contractions of the same interval on other pages can tell the writer when to
decline an insertion.

Five [worked examples](examples.md) show what the writer actually produced. The
[wording comparison](text/README.md) asks whether disagreement on the position
of a comma can leave the complete wording unambiguous.

## What the writer receives

Use the [first extracted paragraphs](../../../corpus/revisions/README.md) on
every common page with material in both Wikipedia releases. The main trial
removes later occurrences by a one-in-eight hash of page and position, including
punctuation, with no minimum number. Every remaining token stays in order. Three
other presentations of the same pages remove entire spelling families, remove
groups of four positions together or keep the complete later text. Initial and
final groups can be shorter. The [rules](plan.md) specify the comparisons, and
[reproduction](reproduce.md) gives the exact hashes.

The writer receives two arrays of integers. A repeated integer means the same
case-sensitive spelling **within this question**. The earlier array is complete.
The later one has only the visible Masses. There are no labels, addresses or
treatment indicators. Words concealed in the earlier
[location study](../README.md) kept a position. Here both the word and its
position have disappeared.

The earlier paragraph and all surviving later words supply a great deal of
information. This tests construction given that information. In
[continuation](../../continuation/design.md) only an initial part of the later
paragraph is visible.

## Construct a paragraph

Try the [local demonstration](__main__.py) at the repository root with Python
3.12 or later. These examples need no corpus files. The first uses two different
observations. The second has an ambiguity caused by repetition.

```bash
python3 -m ai.training.revisions.locations.construct \
    'the train reached the western platform before sunset.' \
    'the train reached the platform after sunset.'
python3 -m ai.training.revisions.locations.construct 'A X X B' 'A X B'
```

For an illustration, suppose the writer sees these two sequences.

```text
earlier     the train reached the western platform before sunset .
visible     the train reached the platform after sunset .
```

Aligning `the` and `platform` permits inserting `western` between them. `after`
is still visible and has no earlier partner. It must remain in the output. This
gives a new paragraph containing material from both versions. If the writer of
the later version removed `western` on purpose, the very same evidence supports
a mistaken insertion.

1. Match positions at equal Masses. In the primary experiment take a greatest
   set of matches in order, never using a position twice. If several choices
   have that size, take the lexicographically earliest sequence of pairs of
   earlier and visible positions. Independently repeat from the other end.
2. Treat Start and End as enclosing both rows. If two successive visible
   positions correspond to consecutive origins on the earlier side in the same
   order, transfer **all** earlier occupants of their open interval. Otherwise
   transfer nothing there. The outer boundaries follow the same rule. A visible
   word can never be replaced or removed.
3. Repeat this readout with other origins. A greedy comparison takes the next
   matching use of each visible Mass from left to right, skipping any for which
   none remains. The [earlier position procedures](../README.md) begin with
   unique Masses or with equal counts, expand the correspondences and then use
   the same rule for deciding insertions.
4. Also keep every greatest alignment. Where their proposed sequences differ,
   ask whether the writer does better leaving the gap alone. Try requiring
   agreement between only the two extreme paths as a separate control.

A simple conditional copy returns the earlier paragraph if the visible words
occur in it in order, otherwise the visible text. When that condition holds, any
greatest alignment matches **all** visible positions, so filling its intervals
recovers exactly the earlier paragraph. Every gain of the primary writer over
this copy therefore occurs outside that easy case.

## How many words are missing?

Consider earlier `A X X B` and visible `A X B`. The visible `X` can match either
occurrence. One path proposes an insertion before it, the other an insertion
after it. **Both** produce the same earlier text. Both insert exactly one word.
Combining the possible decisions at each gap independently would allow two
insertions, which no one path supports. Requiring agreement at each gap would
insert none. This distinction affects real examples too.

In [Barton End](examples.md#two-readings-of-the-same-comma) two possible
positions for a surviving comma lead to the same restored place name. In a
secondary study we promoted intervals whenever the **complete text** between two
fixed origins agreed. Against requiring agreement at each gap, this gained 546
and lost 617 complete development paragraphs on individual omissions. Hiding
blocks of four gave 3,674 gains and 899 losses. Hiding all occurrences of each
selected spelling made any gain
[impossible](text/README.md#why-no-gain-is-possible-on-whole-spelling-families).

[The calculation](paths.py) keeps every pair whose best prefix and suffix can
join into a greatest alignment. Put it in a layer by the number of matches
through that pair. Advance between consecutive layers only where both
coordinates increase. At each pair remember the set of counts accumulated by
compatible paths.

- When a transition permits a transfer of `k` words, add `k` to each previous
  count. Union the resulting sets at the destination pair. With every transfer
  required this gives the **required counts**.
- If the writer can decline individual transfers, also propagate the old counts
  without adding `k`. These are the **optional counts**. Preserve gaps in the
  set. For instance, an interval of two words can give zero or two with no
  evidence for one.
- At scoring time we can ask whether a path can produce the **exact words**,
  preserving only compatible prefixes of the reference. This is a
  [diagnostic of possibility](support-plan.md). The writer does not see those
  prefixes.

On [development](results/dev/support.tsv), required counts included the real
count on 40,558 of 62,713 occurrence questions. They gave a single answer on
59,162. That single answer was right on only **39,838**. Even eliminating every
tie in the count would leave substantial uncertainty about whether an earlier
interval belongs in the new text. Optional counts included the real count on
45,983 questions. They had 488,391 alternatives in total, against 70,885 for
required counts.

| Development questions | Number | Exact using primary path | Some greatest path, all transfers required | Some greatest path, transfers optional |
| --------------------- | -----: | -----------------------: | -----------------------------------------: | -------------------------------------: |
| All first paragraphs  | 62,713 |                   39,005 |                                     39,151 |                                 41,561 |
| Both copies wrong     | 29,885 |                    6,296 |                                      6,432 |                                  8,733 |

Each method that transfers earlier words has a basic limitation. In 14,765
questions at least one missing spelling was absent from the earlier paragraph.
Even in the both-copies-wrong subset, only 15,120 of 29,885 had every missing
spelling available.

## Which origins help?

Use one score per full paragraph. The first two columns of results below use the
same 62,713 development pages, with 411,877 later positions removed in the
occurrence experiment. The middle column isolates cases where **neither** the
earlier nor the visible sequence gives the correct answer. The final column uses
the same writer on the naturally intact later versions.

| Writer                                       | Exact with omissions | Exact when both copies fail | Intact paragraphs damaged |
| -------------------------------------------- | -------------------: | --------------------------: | ------------------------: |
| Visible text                                 |                2,670 |                           0 |                         0 |
| Earlier text                                 |               32,426 |                           0 |                    30,287 |
| Conditional copy                             |               32,772 |                           0 |                     1,643 |
| Greedy from Start                            |               37,258 |                       4,572 |                    13,584 |
| Equal counts by ordinal                      |               25,204 |                       3,235 |                     4,400 |
| Repeat local counts in aligned intervals     |               38,701 |                       6,386 |                     5,428 |
| Local counts plus reciprocal positions       |               38,617 |                       5,936 |                     6,635 |
| Primary greatest alignment                   |               39,005 |                       6,296 |                     9,188 |
| Agreement of every greatest path at each gap |               39,213 |                       6,902 |                     6,484 |

The [paired comparison](results/dev/scores.tsv) gives **6,296 gains and 63
losses** against conditional copy for the primary method. Requiring every
greatest path to agree gained 793 and lost 585 against that method. Comparing
only the extreme paths reached 39,214 correct, just one more in aggregate. The
changed-text and untouched comparisons measure different risks. No mixture of
those risks is assumed.

The [gap counts](results/dev/gaps.tsv) locate the failures more precisely. There
were 361,335 real missing runs. The primary writer proposed 317,924 insertions.
Of these 301,043 restored the entire run at the exact position, 4,766 supplied
the wrong words at a real omission and 12,115 inserted at a position where
nothing was removed. Another 276 whole paragraphs were exactly right despite
different gap placements, as in the repeated `X` example.

## Can a proposed insertion check itself?

[Rebuild the paragraph](confirmation-plan.md), align it again by equal
occurrence counts, local counts and reciprocal positions, then require every
inserted word to correspond to its particular earlier donor position. Drop all
failures together and repeat. This check can only withdraw a span.

It **made little difference**. On occurrence questions a single check gained
three and lost one against the primary method. Repetition changed 17 outputs
relative to the first check with no further change of correctness. On intact
presentations the final check prevented 73 of the 9,188 damaged outputs in net
terms. In 1,643 cases the intact later text was a proper subsequence of the
earlier version. The primary construction restored the earlier text and
therefore passed its own return check, despite being wrong on every one. See the
[complete control counts](results/dev/confirm-scores.tsv). In that table `local`
and `order` describe the procedure used **after** constructing a proposed text.

The [cross-page experiment](observations/README.md) asks whether these gaps were
left empty on other pages with the same earlier wording. Observing a single
contraction is often misleading. Of 43,723 proposals with a training example of
contraction, 43,469 also had a counterexample in which the interval stayed
filled. The few cases with no such counterexample changed 247 complete
paragraphs and gained 54 correct answers while losing 21.

## Other forms of omission and whole pages

| Presentation                                 | Removed positions | Exact by conditional copy | Exact by primary alignment | Exact by all-path agreement |
| -------------------------------------------- | ----------------: | ------------------------: | -------------------------: | --------------------------: |
| Whole spelling families                      |           517,024 |                    32,892 |                     39,095 |                      39,946 |
| Groups of four                               |           412,285 |                    37,433 |                     44,764 |                      42,340 |
| All prose paragraphs, individual occurrences |         3,737,348 |                   247,809 |                    276,545 |                     274,779 |

The family and block presentations include different numbers of untouched
paragraphs. They also favor different methods. In particular, local counts alone
reached 40,014 exact family presentations, while requiring agreement between all
paths lost ground on the block presentations.

For all prose we ask about **every later paragraph**, including those with no
usable earlier match. First contract every later row. Then choose an earlier
paragraph on that page using the greatest number of disjoint, ordered,
three-token Collections unique in both articles. Resolve ties by first earlier
position. At zero support supply an empty earlier row. The intact comparisons
from the corpus never choose these donors. This includes 428,549 questions. The
lead studies overlap this panel.

Across 62,713 development pages the primary writer recovered **every later prose
paragraph** on 24,525, against 19,950 by conditional copy. Counting the number
correct within each page first, it improved 17,851 pages and harmed 233. This
result assumes that the later paragraph boundaries and their order are supplied.
See [page counts](results/dev/pages.tsv) and
[independent verification](reproduce.md).
