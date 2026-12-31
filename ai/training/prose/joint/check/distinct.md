# When neither side has been seen at the ending

On development, 53,816 original changes offered a real Y satisfying two absence
checks. The [set of positions](confirm.md) retained 24,532 of them. This
produced 5,894 correct choices lost by One, against 2,917 losses. The original
primary rule gained only 43 net at those 53,816 openings. This motivates two
additional checks. We specified these after that development result, before
collecting these finer breakdowns or viewing test outcomes. Nothing here alters
the live writer or its fallback.

## Two separate confirmations

Keep the previously defined checks **separate** on all primary changes. In the
first, keep the change when cells agrees. In the second, keep it when nearest
agrees. Both fall back to One. Nearest uses every row with the longest
uninterrupted agreement immediately before the opening, among all rows with X at
−d. Cells compares the sets of other signed positions witnessed for each Y.
Neither writer can see the absence checks, the overlap screen, article identity
or the author's next Mass.

For the original primary proposal, call the ending unsupported on both sides
when

- X was never observed at −d before the entire W ending, and
- Y is a real Mass never observed immediately after that ending.

Y may be familiar after a shorter ending. X and Y must be familiar together at
this precise displacement and at least the final visible position must match.
Every confirming vote is drawn from these training observations.

Count all primary changes, the independent [overlap screen](../../files.md)
alone, both absences alone and their intersection. The screen requires no
complete training paragraph match and no shared run of 32 real tokens in the
same training split. The screen can use the entire paragraph after writing. It
cannot exclude shorter copied passages. For each group keep all pages and also
the pages outside the original sample. Include a fully alphabetic subset of the
intersection. Require eight visible positions and require those eight, the
author's next Mass, the primary proposal and One's choice to be alphabetic.

For every comparison, take the first eligible cut per article as well. Separate
agreement by both votes, cells only, nearest only and neither. Count exact next
positions, gains, losses and article directions against One and against one
another. In a disagreement between the checks, the choice is always between the
primary Mass and One. Count all other author choices as misses on both sides.
This breakdown covers the same primary changes even when both checks would keep
One.

## Illustrations fixed by outcome

Use development examples only. Take the first qualifying cut in request order
per case, with different evaluation articles. Use the fully alphabetic
intersection on pages outside the sample. Also require alphabetic raw cells and
nearest choices. Use three cases.

1. Cells alone accepts and the primary choice is correct.
2. Cells alone accepts and One is correct.
3. Nearest alone accepts and One is correct.

In the first two cases prefer the subset where the union of distances supporting
Y extends the single best aligned occurrence. If none qualifies for a case, use
the earliest otherwise qualifying example for that case. The goal is to
illustrate both gains and errors. The cases are selected by outcome so their
proportions cannot estimate performance.

Check the exact training occurrences for the selected origins using the position
index. Cite the evaluation paragraph and the primary witness. Where a second
witness adds a distance or supports a different Mass, cite one such observation
too. Use short, case-folded fragments with attribution and revision links from
the [paragraph reader](../../../corpus/links/lookup.py).
