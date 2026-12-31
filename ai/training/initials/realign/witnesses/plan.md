# Which word starts the name?

This check of the [initials study](../../plan.md) uses boundaries marked by
other authors within the text. Its target is the start of a Collection whose
Mass corresponds to an observed short spelling.
[Similarity from Symbols](../../../../symbols.md) suggests looking for the same
Collection in different positions and changing the origin. A reversal of written
order can reveal the extent of a name even when two different first words supply
the same letter. A matching spelling can also stand for different Meanings, so
the check is fallible.

This plan follows the training and development coverage survey. It precedes
scoring any proposed alignment here and reading the test split for this check.
The articles are shared with other studies. The choice of delimiters, widths and
checks belongs to this experiment.

## Population and independent evidence

Take every opening parenthesis followed by two to seven ASCII capitals in a
single token and a closing parenthesis. Call the capitalized token `S`.
Enumerate all ordered subsets of the ten preceding tokens in the paragraph
ending at the immediate neighbor, using the first ASCII letter of each selected
token only if that letter occupies its first position. Require those letters to
spell `S` after uppercasing. Check that the candidate widths match the parent's
enumeration. Keep queries with at least two different possible starting
positions. Each position defines a whole candidate `L`, including all
intervening tokens up to the mark.

Scan **training paragraphs** separately for these shapes before comparing
letters. In both searches the long span has two through ten tokens and contains
no parentheses. Retain all other punctuation.

- **Reverse** is the primary check. In `S ( L )` the two marks bound the span.
- **Start** requires `L ( S )` at the absolute beginning of a paragraph. Also
  repeat this check separately on the first paragraph of each article and on
  subsequent paragraphs. An introductory word can belong to the paragraph
  without belonging to the name.

Within each check, require the exact same `S` and one and only one candidate `L`
in its original case. Any competing width disqualifies the query in that check.
Count such conflicts. An arbitrary interior occurrence of `L ( S )` would
automatically support every shorter suffix. Neither search uses that criterion,
nor does it choose an alignment in a witness. Support pages may repeat, and the
independent check may disagree with an article title.

**Agree** requires Reverse and Start each to be unique, to mark the same width,
and to have witnesses on two different pages. Count disagreements among
individually unique labels separately. Also repeat Reverse and Start after
Unicode case folding of `L`, retaining the same exact `S`. Record the reference
page, paragraph and opening column. Check all reported locations against the
original tokenized text. The split rule keeps query and witness articles
disjoint.

## Exposure and coverage

Development has 3,153 ambiguous starts. Training supplies 1,062 unique Reverse
and 1,408 Start labels. Only 10 Reverse labels lack any prior forward appearance
of that literal pair in training. This design favors common names and
abbreviations. The label source is separate from the query but may be among the
articles used to learn positions.

- For Reverse, score all labels and report separately the first query in corpus
  order per distinct pair of `S` and folded `L`, queries outside the
  [repeated paragraph or 32-token span list](../../../corpus/articles/README.md),
  labels supported by at least two distinct witness pages, and labels lacking
  prior forward appearance. Count the stronger exclusion of prior appearances of
  **any** candidate. These exclusions look for the literal suffix and its
  parenthesized spelling anywhere in training, ignoring case in the suffix and
  ignoring the saved alignment.
- In separate Reverse and Start checks use only witness pages in training
  portions 2 and 3 to evaluate choices learned only in portions 0 and 1. This
  removes direct page reuse. Another check on the test queries uses only
  development pages as witnesses for Reverse, Start and Agree. Identical names
  or duplicated passages can still occur across pages.

## Comparisons

Match the parent's sealed positions by zero-based paragraph and column. A
success means the proposed bit string starts at the independently indicated
width. This leaves the choice among internal positions unresolved and supplies
no direct evidence about open writing.

The primary comparison is **single vs near** on exact Reverse. Expect gains on
names where a short common word can supply the initial. Compare single also with
far, caps, keep and both to see whether direction, case or omission tendencies
suffice. Compare cross with single, later with cross and forward with fresh for
any additional change from reciprocal reassignment. Repeat these contrasts on
the other checks and Reverse subsets above. On the separate checks from portions
2 and 3 compare 01 with near, far, caps, keep01 and both01 so that the learned
positions and omissions all exclude the witness pages.

Record correct counts, changes in the mask and in the start, paired wins and
losses, and counts of query pages and distinct folded name pairs with a positive
or negative balance of successes. A repeated name can dominate a difference.
Report the actual denominators and treat small differences and overlapping
subsets as descriptive. Freeze these rules before test access. No witness
participates in choosing or updating a reader.

Before scoring or test access the parent added a short spelling exclusion.
Report **otherS vs single** and **otherS vs near** on the main Reverse check.
The former learns only from singleton training examples in the opposite half of
a split by `S`, with its own omissions. On the Reverse and Start checks from
portions 2 and 3 report **otherS01 vs 01** and **otherS01 vs near, caps and
both01**. Here otherS01 excludes both the witness pages and every training
example with the query's short spelling. This also reduces the available
training data. These are descriptive comparisons of transfer.
