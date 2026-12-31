# What if the gaps already tell us the answer?

The [disjoint-window study](unshared.md) is vulnerable to two concrete
shortcuts. An independent reviewer found these on development material. This
supplement traces them before opening either held-out partition. The original
scores are retained.

1. Choosing the reversed assignment exactly when the second ordinary window
   contains `olympics` scored **77.7%** with equal weight on order directions in
   `calibrate`. The principal disjoint comparison scored **73.1%**. `dev` had
   only seven reversed pages. Six had this pattern.
2. The act of removing all shared words creates visible gaps. Retaining **only**
   the counts of survivors to the left and right in each window was enough for
   **72.2%** on `calibrate`. The prior control for bare positions in the
   [original plan](unshared.md) observed the training words before the removal.
   It could not learn which gaps occur together _after_ removal.

Both shortcuts were discovered retrospectively. The reviewer considered five
ways of summarizing the remaining positions with three tally comparisons. For
the new measurements keep the two descriptions below and all three comparisons.
The one-word shortcut is an intentionally unfair **diagnostic** of topic and
order dependencies. No such word list is supplied to a writer.

## How much can one infer from the pattern of holes?

Use the [same four positions](positions.md) in each A article and the same mask
as in the questions. Replace each surviving window by one of two descriptions.

- The two counts of surviving positions before and after the origin.
- The complete set of surviving signed positions.

For each pair of descriptions count articles witnessing them in their actual
roles and separately when the roles are deliberately crossed. Count an article
only once per pair. Include empty windows. Apply the same mask to questions.
With counts `a` and `b`, compare using `a - b`, the sign of that difference, and
the difference divided by `a + b` when nonzero. Use zero for unseen pairs. These
are comparisons of the two sets of observations, with no word identity remaining
after masking. Use only the sum over each possible assignment. Empty windows can
support a proposal explicitly here.

Keep all eligible pages, those with four nonempty windows and those with no
removed words distinct. Compare with the signed word counts from A alone and the
principal extension. Separately show pages with any of `olympic`, `olympics`,
`olympian` or `olympians` among the four **unmasked** windows and the much
larger remainder. These are literal case-folded spellings. Evaluate the
one-sided shortcut on the second ordinary window after masking.

## Is the information specific to an article?

There is another way for these tests to succeed. One highly repeated description
can occur before the earlier value in almost every biography. Any counterpart
with a similar shape could be as useful as the real one. To check this, put
pages into four groups by whether the values are aligned in the original order
and whether one of the four spellings above appeared. Pair pages consecutively
after a separate hash shuffle within each group. Leave the last one out for
groups of odd size. Use each page at most once.

Mask again across **all eight** windows. No Simple word in this pair of pages
can now coincide with any ordinary word in it. Keep exactly the same windows
when swapping the two ordinary accounts across pages. Compare the total support
for each page's two intended matches with the total when it is given the other
ordinary account. Both pages already have the same known orientation. Supplying
that orientation tests **which article** the clues describe, separately from
their ability to recover an order. A criterion using only one edition has
identical totals under this exchange.

The principal question asks whether the two real accounts together receive more
support than the two wrong accounts. Also test strict reciprocal preference by
the two Simple and the two ordinary origins, and replace total support with its
excess over the opposite orientation. Use the signed A table, the main extension
and its swapped and mirrored probes, the unordered and occupancy controls, and
the two normalized gap comparisons. Record wins, ties and losses per pair of
articles, including those with no usable words. Report how often all eight
windows contribute at least one word. The controls are deliberately close to the
main study and therefore cannot serve as an independent corpus replication.
