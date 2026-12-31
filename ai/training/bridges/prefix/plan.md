# Can a writer use a new position in an actual prompt?

In the [earlier study](../README.md), observing `y z` in books raised a question
about `x z`. We checked whether the new pair ever appeared somewhere in other
books. Here a particular passage supplies a position we have never seen. What
can we write **after** it?

We set this plan after checking the procedure on PG-19 development passages,
before scoring the PG-19 test passages for this task or reading these
continuations. Other experiments have used the same books and measures of
closeness. In particular, the [additional uses](../select/README.md) study also
drew its _sources_ of rewrites from the test books. Treat our results as a test
of a different question on the same material.

## Which prefixes?

Use the same 410 sets of four, Tatoeba training text A and first 1,218 PG-19
training books B as before. Build a separate [index for B](index.py), stopping
precisely at a book boundary. Compare every token against the same prefix of the
full index. The writer may see all positions in B, including punctuation and
paragraph ends. It cannot see later books in the training set or any of the
held-out positions beyond the prompt.

Use the 59 test books surviving the [overlap screen](../../corpus/overlap.md).
Treat **every** prefix of at least four tokens within a paragraph as a possible
input, including a prefix that turns out to be the entire paragraph. Retain the
last ten tokens or all when shorter. Write this as `V u x`, where `x` belongs to
one of the sets, `u` consists of letters and `u x` has **never** appeared in A
or B. Determine eligibility from the visible words alone. The [writer](write.py)
receives only their B spelling numbers and the three possible donors, in order.
Unfamiliar spellings get a special value distinct from End which cannot match a
training position.

## Completions

At any step let T be the Collection we have produced so far. It starts empty.
Extend by one spelling or End and repeat up to six times. Break remaining count
ties by the spelling that first entered B, with End first. These choices for
combining and ranking columns are tests of the [paper](../../../symbols.md),
which leaves the choice of a writing procedure open.

- **Last.** Choose the most frequent Mass immediately following `x T`.
- **Earlier.** Compare the signed positions further back. Hold `x T` fixed,
  leave the single position of `u` open and extend one step at a time to the
  left, matching V exactly. Keep the longest such alignment for which at least
  one follower occurs in two different B books. Choose the most frequently
  witnessed follower there. The two-book condition admits a **length**. The
  winning spelling itself could have many occurrences in one book. If no
  extension qualifies, use Last on the current T.
- **Reverse.** Reverse only V and repeat Earlier. **Keep** retains the Last
  answer whenever it still has even one witness in the longer alignment.
- **Align.** Keep Earlier's column. For each direct observation of a Mass z,
  count it separately on its own and once for each other observation of
  `u y T z` with that same earlier extent of V. Here y is the partner of x
  inferred from other utterances. Thus with a direct count a and a borrowed
  count b, prefer the largest `a (1 + b)`, then the largest a. **Boost** does
  this on the Last column, ignoring V. **Concur** maximizes `a b` in the longer
  case, falling back on Earlier without agreement.
- **Swap.** Allow an entirely new `x T`. If `u y` occurred, continue from
  `u y T` instead. Rank by b only, ignoring V and using direct support for
  `x T z` to break ties. Otherwise use Earlier. Every step must continue to have
  a witness in the chosen column.

For all four uses of a partner, compare against the mean when using each of the
two other members of the quartet, and pooling all three donors. In the latter
case sum counts across alternative spellings. The requirement on the whole
proposed T ensures that each answer after x comes from a passage. Only Swap can
write a new combination of x and T. In every case `u x` is new.

The separate [first-column experiment](columns.py) studies the cost of
intersecting independent columns for `x` at −1 and `u` at −2. Its original
borrowing rule used the largest product of these two counts as fallback when y
offered nothing. Keep this comparison separate from Swap.

## What would count as evidence?

1. **Does looking past the unfamiliar word help?** Compare Earlier with Last and
   Reverse on exact next-token recovery on all eligible prefixes.
2. **Does the inferred partner add anything?** Compare Align with Earlier on
   those exact same prompts, then with the two alternative pairings and pooling.
   Include unchanged attempts. Show the trade between gains and losses and how
   many books favor each. Assess separately on prompts where the donor can help,
   where any can and where all three can. The first of those conditions favors
   the proposed partner. Also separate prior double approvals of the pair in the
   _utterance_ and the rest, using those judgments only for analysis.
3. **Can we write more?** Report exact first two, three and six positions on all
   prompts long enough to score them. End counts once. A premature stop fails.
   Have a separate scan check how many author endings are obtainable under the
   requirement of an observed Collection. The first development run hit 3,184 of
   18,218 next positions for both Earlier and Align, against 3,057 for Last.
   Only 106 of 17,088 six-step targets could be reached by continuing x alone.
   The two hits both came from one book.
4. **How much of this is repeated?** Report the first prompt per distinct
   visible spelling pair, counting unknown words by their actual spelling. Show
   the alphabetic targets on their own. As checks on the change of source, apply
   the same rules to the separate Brown and WikiText test sets. Preserve their
   tokenization. These can share content with other corpora.
5. **What about different but plausible answers?** For each of three
   comparisons, Earlier vs Last, Align vs Earlier, Swap vs Earlier, keep up to
   120 distinct disagreements in the PG-19 test books. Use any change among the
   six positions, independent of the actual ending. For each comparison sort by
   a digest of source and position. Avoid repeating identical visible prefixes.
   Score both sides and the author's continuation with two new agent readings
   per distinct display. Hide method and other completions of the same prompt.
   Require both readers to agree that the continuation is locally well formed
   and plausible given the prompt. Keep unreadable inputs in the denominator.
   These are conditional readings of differences, with no evidence about the
   vast number of agreements.

Raw counts and sensitivity to particular books matter here. Results on two
prefixes of the same paragraph, or on a repeated use of `the`, need not be
independent. An exact hit can be stock wording. A different completion can also
make sense.
