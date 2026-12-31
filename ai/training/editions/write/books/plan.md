# Can an origin discovered elsewhere help divide this passage?

The [worked intervention](../examples.md) shows that treating two Collections as
corresponding can expose more occurrences of that same correspondence. There may
be useful evidence in the newly separated intervals. There is also a risk of
confirming our own earlier divisions. Here we separate which rows can first
suggest an origin from which rows it is applied to.

This is an exploratory follow-up, designed **after** the original results on
development and test, including the case in Judges. We fix its procedures before
running the new divisions on the test inputs. The previous comparison already
reported both of the common controls here. No new held-out split is implied.

## What stays constant

Use all 30 directions with the
[same training and test books](../../../corpus/editions/README.md) and the same
punctuation-inclusive nonempty openings. Use the
[primary rules](../procedure.md) for learning suggested correspondences from
paired passages, then reading observed votes. Two observations are required to
infer an origin even when we halve the amount of evidence. Every training
passage can ultimately supply votes. There is only one table of positions per
writer.

In all arms place the supplied target opening by **literal** Masses alone and
then apply the Strong vote rule, repeatedly using the newly written words. This
keeps the choice of training origins separate from the choice of opening.
Confirm the two common controls on every forecast against the original sealed
ledgers.

- Raw uses only literal alignments in training. It must agree with Seed.
- Once and Twice infer correspondences from the full training corpus, each time
  starting over from literal divisions to try the new anchors. Twice must agree
  with Training in the [previous results](../results.md).

Every remaining comparison is made both after one and after two rounds of
inferred origins. In each case the same restriction applies to both rounds. It
also applies to the votes used to discover those origins. We relax it only in
the final table for actual writing.

## Matched comparisons

1. **Away**. For every training book K, derive the candidate origins using only
   training books other than K. Then align K using those candidates. Keep these
   divisions of K to supply the votes of that book. Repeat over all 37 training
   books.
2. **Size**. Keep K when deriving origins. Remove as many rows as K has from the
   remaining books, in fixed digest order. Use the resulting origins when
   dividing K. Evidence counts are matched per book in rows. Taking out mixed
   rows and taking out a whole book can still have different effects.
3. **Book halves**. Divide the 37 books into two disjoint sets such that 11,437
   verses in each contribute to discovery. The odd row in the larger set
   participates only in the final voting table and is aligned as part of its own
   book. Use [this subset search](split.py) three times with independently
   specified orderings. In each split align the observations on either side
   using only origins discovered on the **same** side, then only origins
   discovered on the **other** side.
4. **Alternating rows**. Repeat the halves comparison once with alternating rows
   in place of whole books. This allows discovery from nearby verses in the same
   book even on the other side.

Both halves contribute to a single corpus of votes. The observed words of a
particular row still determine its eventual alignment and its vote. Separation
applies only to the choice of additional origins. No training book or address
goes into the vote matrix.

## Readout

The main contrasts are Away against Size after two rounds, and Other against
Same separately in each book split after two rounds. Compare exact six real
positions and the Hard subset of the [primary study](../plan.md), including
gains, losses and breadth across directions. Compare also with Raw and Twice. Do
not pool the three splits as independent test cases. Record next tokens, sixes
at six, new lexical words, whole endings and the numbers of observed training
intervals and changed row divisions. A change of division can leave all issued
words unchanged.

We used only asv to bbe development for a preliminary run. Among 77,126 eligible
openings Raw gave 9,501 sixes, Twice 9,670, Away 9,707 and Size 9,674. Other
against Same in the three book splits gave 9,732 against 9,639, 9,711 against
9,666 and 9,740 against 9,705. Alternating rows gave 9,690 against 9,713. These
figures helped motivate reporting each split separately.
