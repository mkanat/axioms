# Moving a word or Collection without filling a blank

In [Position vs Mobility](../../symbols.md#position-vs-mobility), the dog can
run with `quickly` on either side of `ran`. The paper also gives us the dog
running without `quickly`. Can we discover which written forms behave like that,
then use what we learn to rewrite a different sentence?

**19 of the 20 leading single-word movers ended in `ly`.** This pattern emerged
from position changes alone. Transferring movement by that ending produced 25
acceptable rewrites preserving Meaning in a sample of 40, compared with three of
40 controls according to two AI readers. [Fresh readings](recheck/README.md)
with an ordering clue removed gave 19 and three. A further test held both words
and the direction of movement fixed. Readers accepted 59 of 210 edits when both
checks on the surrounding words passed. They accepted exactly as many when
neither check passed.

## Three observed rows

Align on B. Require all three local arrangements in training, retaining the
identities of X and Y. These are real examples from the experiment.

| X     | A before B  | B        | A after B   | Y     |
| ----- | ----------- | -------- | ----------- | ----- |
| was   | prominently | featured |             | in    |
| was   |             | featured | prominently | in    |
| was   |             | featured |             | in    |
| which | in turn     | was      |             | based |
| which |             | was      | in turn     | based |
| which |             | was      |             | based |

Seeing both orders alone leaves the roles interchangeable. Observing `X B Y`
supports the interpretation that A can move while B stays in the shorter row. To
give B the same privilege we look for `X A Y`. Neither omission nor exchange
guarantees that Meaning survives.

For each A count distinct triples (X, B, Y) witnessing these three rows. Divide
by occurrences of A, including uses outside such rows. This is the number of
distinct observed movements per use. One occurrence can contribute to several
triples, including overlapping windows. For the ranking, require three triples
and break ties alphabetically. These choices extend the paper's observed
position sets.

A and B may each be a word or an ordered two-word Collection, with at most three
words total. The interior words must be distinct so their displacement is
visible. X and Y are single words. All are contiguous and alphabetic after case
folding. No punctuation is skipped, and no window crosses a supplied row
boundary.

## From Mobility to Mass

The discovery text has 21,918,642 tokens. Combine all Brown and Books training
rows with one fifth of Wiki training articles (numeric article ID divisible by
five). Wiki rows here are paragraphs. There are 5,790 choices of (X, A, B, Y)
with both orders and 3,458 after the omission check. These give 1,104 distinct
movers, including 917 single words.

Look at the written forms **after** ranking by movement. The most frequent pair
of final letters among the leading 20 words is `ly`. It occurs in 19 of them,
with `otherwise` the exception. The first five are `prominently`, `variously`,
`collectively`, `digitally` and `unsuccessfully`. Leading the two-word
Collections are `in turn` and `as far`.

| Population                             | Ends in `ly` |   Total |
| -------------------------------------- | -----------: | ------: |
| Alphabetic words                       |        3,429 | 214,201 |
| At least one movement                  |          123 |     917 |
| At least three movements               |           49 |     229 |
| First 20 by distinct movements per use |           19 |      20 |

Compare two ways to treat a single word B as a pivot. Count each B where the
word A has appeared at both −1 and +1 relative to B, then divide by uses of A.
Require three such pivots. None of the leading 20 words end in `ly`. Counting
the three-row witnesses for single-word B instead gives 19 of 20. The
opportunities to count differ. A can have many witnesses for one B. For example,
`prominently` has four distinct witnesses in 187 uses, all around `featured`.

The paper's `quickly` has five witnesses. One includes
`storm quickly weakened over`, `storm weakened quickly over` and
`storm weakened over`. The other pivots are `promoted`, `respond`, `returned`
and another `weakened`. This tells us nothing decisive about `ran`, which has no
matching triple with `quickly` here.

The two flanks do much of the work. Keeping the flanks but dropping the omission
check, with both pivot widths allowed, still gives 18 of 20. The ending was
noticed during exploration. We then froze the test of the last two letters and
repeated the ranking from scratch on each remaining fifth of Wiki training
articles. The leading lists have considerable overlap. We found repeated
articles under different IDs. Drop each exact case-folded paragraph from later
partitions if it occurred in an earlier one, starting with discovery. This
removes 19,405 paragraphs. Repeated passages within a partition and
near-duplicates can remain. During development we also checked local phrase
occurrences across these texts. The four repetitions are internal checks on a
pattern noticed in this collection.

## From Mass back to Mobility

Among words seen in discovery with no witnessed movement, do those with the
ending acquire a witness on different articles? For each `ly` word take all
other endings at exactly the same discovery count. Compute the fraction that
acquired a witness, then sum those fractions across the `ly` words to get the
comparison count. Exclude seven words without a match. A stricter check also
requires both words to occur at least twice in the new text and to share an
occurrence band there (2–3, 4–7, 8–15 and so on). Only this retrospective
comparison uses the later counts.

| Wiki remainder mod 5 |     Tokens | `ly` in first 20 | `ly` among entries new to first 20 | New movers among 3,299 | Comparison |
| -------------------- | ---------: | ---------------: | ---------------------------------: | ---------------------: | ---------: |
| 1                    | 19,794,792 |               18 |                                4/5 |                     34 |       2.04 |
| 2                    | 19,510,079 |               18 |                                5/6 |                     19 |       3.38 |
| 3                    | 19,412,682 |               18 |                                7/8 |                     23 |       1.66 |
| 4                    | 19,478,291 |               17 |                                6/8 |                     32 |       1.36 |

With the extra band check we get the following counts. Words with fewer than two
uses are excluded before checking for an unmatched word.

| Partition | Matched words | Unmatched | New movers | Comparison |
| --------- | ------------: | --------: | ---------: | ---------: |
| 1         |         1,697 |        10 |         34 |       1.45 |
| 2         |         1,657 |        14 |         19 |       3.91 |
| 3         |         1,641 |        10 |         23 |       1.93 |
| 4         |         1,715 |         9 |         32 |       1.30 |

The four partitions test the same discovery vocabulary. A word can be a new
mover in several partitions. The effect is large relative to the comparison.
Absolute recovery is sparse. Even the best partition produced witnesses for only
about one in a hundred of the original 3,299 words.

## Rewriting complete rows

Try both orders of neighboring blocks in the Brown and Books test rows. Require
the shorter row `X B Y` in discovery, and exclude every rewrite whose complete
local result (including X and Y) already occurred there. Keep the first instance
of each distinct choice of X, A, B, Y and direction, Brown first. Different
moving roles can propose the same text.

- **Direct** requires an observed movement of A around B elsewhere and at least
  three movements of A in total. Rank by movements per use. Report single words
  and swaps involving a two-word Collection separately.
- **Transfer** considers single words ending in the discovered pair. Require
  that at least two distinct words with the ending moved around this same B,
  each sharing X or Y with the current row. Even the new adjacent pair, without
  either flank, must be absent in discovery.
- **Control** uses the same transfer rule for words with other endings. For each
  transfer, choose a remaining control with the same B and direction, minimizing
  the difference in the movers' discovery counts. This changes the mover and can
  change both flanks.

Sample transfer and control pairs first, then direct words, then Collections.
Order transfers and break all ties by a stable hash of source location and
output. Allow each mover at most three times per group and each source row once
overall. These scores apply only to the selected rewrites. Of 40 transfers, 31
used a word with no witnessed movement around any pivot in discovery.

Two agents independently read the 140 original/rewrite pairs, interleaved
without method labels. They assessed ordinary written English in the original
style, ignoring token spacing. [Judgments](judgments.tsv) are keyed by case ID.
The codes are `r` for acceptable with Meaning retained (changes in emphasis
allowed), `g` for acceptable with changed Meaning, scope or speech act, `x` for
ungrammatical or incoherent, and `?` for unable to judge. The readers agreed on
137/140. These are AI judgments with potentially shared biases. The effect of
the ending can also be visible to the readers.

We later noticed a second clue. We had used the same digest to order transfers
for selection and to order the readings. The final 40 rows had 26 controls and
no transfers. The [second reading](recheck/README.md) gives the same texts to
fresh readers in independent orders. The counts below describe the first
reading.

| Method                   | Candidates | Read | Both `r` | Both `g` | Both `x` | Disagreed |
| ------------------------ | ---------: | ---: | -------: | -------: | -------: | --------: |
| Direct words             |      2,502 |   40 |       32 |        4 |        4 |         0 |
| Direct with a Collection |         52 |   20 |        2 |        6 |       12 |         0 |
| Transfer                 |         81 |   40 |       25 |        2 |       10 |         3 |
| Control                  |      1,552 |   40 |        3 |        4 |       33 |         0 |

Five of the transfer/control pairs had discovery counts more than a factor of
two apart. Restricting to the other 35 pairs, both readers accepted 21 transfers
and one control as retaining Meaning.

A further split suggests a useful direction for another experiment. Both readers
accepted all nine transfers whose mover already had at least one witnessed
movement around a _different_ pivot. They accepted 16/31 when only the written
ending connected the mover to this behavior, versus 1/35 controls without prior
movement. These small subgroups were examined after scoring.

Some short excerpts show what survives an exchange.

| Case       | Source                         | Rewrite                        | Both readers |
| ---------- | ------------------------------ | ------------------------------ | ------------ |
| Direct     | was again empty                | again was empty                | Retained     |
| Collection | it is no longer possible       | it no longer is possible       | Retained     |
| Transfer   | has been alternately described | has alternately been described | Retained     |
| Transfer   | is not necessarily congruent   | is necessarily not congruent   | Changed      |
| Collection | Western Europe and Japan       | Europe and Western Japan       | Changed      |
| Collection | one of the doors               | the one of doors               | Rejected     |

In the successful transfer, the training rows include
`has been frequently called`, `has frequently been called` and
`has been called`. Another such triple uses `commonly` and `associated`. Both
share `has` with the new row. The word `alternately` appeared 69 times without a
single witnessed movement in discovery. Even the pair `alternately been` was
new.

As a check after scoring, search the four other Wiki partitions for each new
order. The inner pair occurs somewhere for 9/40 transfers and 12/40 controls. By
that test alone the controls would appear better. With both flanks included,
only one transfer and no controls occur. That one is
`has alternately been described`, found at zero-based Wiki training row 571021
in partition four.

The same search finds the swapped interiors of 37/40 direct word rewrites, four
with both flanks. **All 20 swapped three-word interiors** occur in the other
Wiki partitions, **none** with both flanks. Only two of these rewrites passed
the Meaning check. The same words can do different work in their new
surroundings.

The geography example pinpoints a limit of this operation. The blocks `Western`
and `Europe and` have a witness between `in` and `North`. Both orders can occur
because `Western` can describe different places. Declaring `Europe and` an
intact block hides the change of referent. Case folding can also hide
distinctions between uses. The two successes involving a Collection both moved
`no longer`. Keeping a span intact is weak evidence that it functions as a unit.

## Reproduction

Prepare [all three corpora](../corpus/README.md). From the repository root, run
the following with Python 3.12 or later.

```sh
python3 -m ai.training.movement.test_moves
python3 -m ai.training.movement.run --replicate
```

Omit `--replicate` for discovery and rewrite judgments alone. Use `--split dev`
to inspect development proposals. Under `tmp/symbols/movement/`, `witnesses.tsv`
contains X, A, B, Y and `test.tsv` contains ID, source and rewrite. The script
prints the method and row locations with the same IDs. The code uses the
standard library. The full run took about three minutes on one CPU core with
about 1 GB peak memory here.
