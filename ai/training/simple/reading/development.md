# What changed during development?

These counts guided the design. They are useful for understanding the controls
and should be interpreted as development findings. No reader rated either
development partition.

## A very accurate answer can ignore almost all the evidence

In [training B](results/training/positions.tsv) there were 15,253 articles with
two chosen four-digit Masses. Before changing either account, **14,903** already
had them in the same order. A procedure that always aligned the first with the
first would get 97.7% right. Hiding the two spellings from the placement
comparisons left 350 opportunities in the other direction.

| Strict reciprocal agreement                  | Correct | Unresolved | Wrong | Right among the 350 reversed pages |
| -------------------------------------------- | ------: | ---------: | ----: | ---------------------------------: |
| Learned signed pairs in A                    |   3,286 |     11,957 |    10 |                                220 |
| Deliberately crossed in A                    |      45 |     14,233 |   975 |                                  1 |
| Literal agreement at the same signed offsets |  12,115 |      3,132 |     6 |                                230 |
| Same preceding Masses in any order           |  13,053 |      2,193 |     7 |                                244 |

This gives a way to get promising new assignments from Mass alone. Feeding the
first row's decisions back into the position table did little for
[calibration](results/calibrate/positions.tsv). Giving earlier and later
positions equal weight with half credit for ties, the first pass scored 69.4% on
the single-position question and the second scored 69.3%. Matching literal words
in the preceding six positions in any order scored 86.2%. Among the 92
calibration articles on which both orders of words and values were balanced and
both three-place training witnesses existed, the two literal comparisons each
scored 85.9%. See the [balanced challenge](balanced.md).

## Gaps can imitate the effect of a correspondence

We used the 13,060 strict decisions in the last row above to extend the
[disjoint comparison](unshared.md). Even after withholding every spelling shared
between editions within four neighboring windows, the extended table scored
73.1% with equal weight on each orientation in
[calibration](results/calibrate/unshared.tsv). Only 49 of 1,721 pages supported
the estimate for the reversed direction. All 37 decisions there were right and
12 tied.

Two [retrospective controls](gaps.md) undermine a simple interpretation. Taking
the reversed order when just the second ordinary window contained `olympics`
gave **77.7%**. Counting only the number of retained positions before and after
each origin gave **72.2%**. With the four Olympic spellings excluded, these
counts scored 69.8% against the main result of 62.4%.
[All controls](results/calibrate/gaps.tsv) are retained.

A further check uses two articles with the same orientation and the same topic
flag. With a
[common mask across all eight windows](results/calibrate/partners.tsv), the
extended table preferred the right articles on 293 of 859 pairs, tied 507 and
preferred the wrong ones on 59. The [independent replay](verify/README.md) found
186 of the 293 wins came with one entire account empty. A sum can win by
exclusion. Only 24 pairs retained at least one word in each window.

## Which changes can the writer actually make?

Give the [final free writer](../write/procedure.md) the ordinary opening. Try
the original numbers and then exchange their positions. The
[unrestricted writer](results/calibrate/carry.tsv) can issue anything it likes.
Each column below requires exact wording **through the value in both runs**. Its
heading identifies how many words must be provided.

| Procedure             | One word, 2,365 pages | Four words, 2,355 pages | Four words with no direct source run, 702 pages |
| --------------------- | --------------------: | ----------------------: | ----------------------------------------------: |
| Paired                |                 1,874 |                   1,436 |                                              11 |
| Base                  |                 1,755 |                   1,346 |                                               3 |
| Copy                  |                 1,992 |                   1,458 |                                               0 |
| Simple training alone |                     0 |                       0 |                                               0 |

The zeroes in the last row are required by the intervention. An unchanged reply
cannot give two different values at the same position.

Now give the [four-word procedure](collections.md) the length and final shape
explicitly. On the 702 cases where the answer could not be copied, it supplied
18 exact continuations. Retaining each previously observed three-word Collection
as three fixed spellings supplied 55, with only eight wins common to both
procedures. [Counts](results/calibrate/collections.tsv) and
[article comparisons](results/calibrate/collections_changes.tsv) include the
complete set as well as these cases.

In the [competition replay](results/calibrate/competition.tsv) the intended
answer was admissible 329 times. In 294 it lost to another option, and it tied
for first 17 times. Asking explicitly for a change raised 18 wins to 125.
Requiring an actual move to a different position gave 71 wins. Across all 2,355
pages, requiring a change also lost 569 previously correct answers. On 128 pages
the complete four-word run was absent from the ordinary source and its first
three words never occurred together in Simple training. None of those required
answers was admissible. The [invented example](demo.md) illustrates a capacity
that these measurements did not demonstrate in that group.

## The readers need separate tasks

The [packet audit](audit/README.md) found the deterministic Start control
supplied the same reply on all 64 articles at that cut. The first revision gave
an identical flow display to only two readers, once each. The
[second revision](allocation.md) distributed all source judgments across 128
short packets so that no reader saw an identical opening and continuation twice.
No ratings were used in deciding the procedure.

See the complete [dev](results/dev/) and [calibration](results/calibrate/)
ledgers for the two development partitions. The [column guide](methods.md)
describes the comparisons and the overlapping subsets.

## Does a source override a remembered claim?

Eight additional fresh sessions judged [invented passages](practice.md) before
either held-out partition was opened. Two sessions per rubric agreed on all 37
displays. Both readers of the supplied source marked an unstated geographic fact
unsupported. They accepted a deliberately false statement of a capital because
the source said exactly that. Both number readers accepted the value explicitly
assigned to a role despite an impossible chronology. They also declined to
supply a missing familiar year.

The two flow readers each disagreed with the recorded expectations twice. Both
assigned a 1 for awkward wording and a P for plausibility when a list of career
facts ended with the subject's birth. I had expected a 2 for wording. The
[complete codes](ratings/practice/checks.tsv) show why perfect agreement among
these readers cannot stand in for independent evidence of validity. The rubrics
and scores were left intact.
