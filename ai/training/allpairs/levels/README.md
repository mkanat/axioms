# Which row followed which?

Counting shared words and punctuation recovered the original pairings in 60.75%
of Brown sentence trials and 73.11% of WikiText paragraph trials. Turning the
overlap into a new symbol transferred across documents, but direct overlap did
at least as well on whole rows.

## What a row contributes

From six consecutive rows of a document take the first two A,B and last two C,D.
Supply two starts A,C and their two followers. Try to recover AB and CD against
the crossed assignment AD and CB. Every row serves in exactly the same role on
both sides. Any score additive in the separate rows cancels. The remaining
evidence concerns relationships between them.

A [Mass](../../../symbols.md) has a document, row and token coordinate for each
occurrence. Fix the first three and last three positions per row. Examine every
ordered pair of positions across each join. In training count each ordered Mass
pair at row distance +1 ($p$) versus +5 and −3 pooled ($n$). These are equal
numbers of opportunities. Score each cell by $(p-n)/(p+n)$ with missing cells
worth zero. Sum over positions and joins. This contrast and the assignments are
extensions of the paper. Only real adjacencies count toward $p$.

The **flat** table also requires the exact signed token distance under
concatenation of the two rows, even in the crossed control. **Nested** requires
both exact positions relative to their own Start or End. The same flat distance
can arise from distinct nested positions. The same nested positions can have
different flat distances when a row changes length. **Row** keeps just the two
Masses and the row contrast. **Shuffled** randomly relabels the six nested
positions independently per row. In **common** keep a slot pair only when all
four joins have all four tables represented in training.

## Turn a relationship into a symbol

Form a binary row-by-Mass incidence matrix $X$. The entry $S_{ij}$ of $XX^T$
counts distinct Masses shared by rows $i,j$. Compute it by set intersection.
Equivalently, retain just equal-Mass edges of each cross matrix and count each
matching Mass once. Compare assignments by adding their two entries
(**shared**). The sign can be read directly from which assignment has more such
edges in training.

For a single Mass with incidence bits $a,b,c,d$, its contribution is

$$
ab+cd-ad-cb=(a-c)(b-d).
$$

A Mass can decide only if present on exactly one start and exactly one follower.
A word used on three or four rows cancels automatically. This holds even if all
four rows contain many repetitions of the word.

Promote each entry to a discrete symbol and compare its $p,n$ counts as above
(**total**). Alternatively split each entry into a triple counting shared Masses
present in exactly two, three and four displayed rows (**diagram**). This
retains a relationship to the other rows. Its nonlinear score can use even the
terms that previously canceled. **Noise** builds the same table with row roles
shuffled in each training trial. This is one round of promotion. The choice to
inspect equality and the low dimensional summaries was supplied.

## Results

Use [prepared](../../corpus/README.md) Brown sentences and WikiText paragraphs.
Fold case and keep punctuation. Train separately on Brown and the first 1,000
Wiki articles. Training yields 32,136 and 21,993 trials. Require at least six
tokens in each displayed row. This leaves 4,228 of 5,515 test windows in 52
Brown files and 1,584 of 1,781 in 57 of 59 Wiki articles. Give ties half credit.
Chance is 50%.

| Evidence                                          |      Brown |       Wiki |
| ------------------------------------------------- | ---------: | ---------: |
| Flat                                              |     52.79% |     51.74% |
| Row                                               |     53.93% |     50.38% |
| Nested                                            |     52.21% |     49.18% |
| Shuffled                                          |     51.80% |     50.13% |
| Flat, common                                      |     53.15% |     51.07% |
| Nested, common                                    |     52.70% |     50.54% |
| Shared, same six tokens                           |     54.84% |     55.27% |
| Total, six                                        |     54.88% |     55.15% |
| Diagram, six                                      |     54.66% |     55.33% |
| Noise, six                                        |     51.96% |     49.46% |
| Shared, spaced across each row with equal budgets |     57.07% |     67.83% |
| Shared, full                                      | **60.75%** | **73.11%** |
| Total, full                                       |     60.36% |     66.07% |
| Diagram, full                                     |     60.16% |     66.98% |
| Noise, full                                       |     50.64% |     50.54% |

Each of the first four methods had 608,832 and 228,096 test lookups. Nested
found more matches than flat (308,136 vs 246,843 and 96,765 vs 58,174). Common
retained just 23,873 of 152,208 and 5,118 of 57,024 slot pairs. Neither
comparison shows a consistent benefit from nesting positions.

With six tokens, training joins had more shared Masses than crossed joins
(77,793 vs 72,292 and 64,313 vs 59,369). That direction held on whole rows too.
Compared with flat on six tokens, shared changed 595 losses to wins and 491 wins
to losses in Brown, 257 and 178 in Wiki. But it tied 1,881 and 701 trials.
Promoting the triple found training keys for 16,909 of 16,912 and all 6,336
joins. Even with that coverage it stayed close to direct overlap.

The larger improvement came from **reading more of the row**. Using whole rows
improved shared in 40 files and hurt in 9 in Brown, improved in 48 and hurt in 3
in Wiki. Longer rows allow more opportunities to match. Taking as many equally
spaced positions as the shortest row (include endpoints, round indices down)
retained part of the gain with equal opportunities per join. Whole-row diagram
improved 88 outright errors but reversed 183 wins in Wiki. It also had 283
missing keys. Whole-row total had only eight missing keys and still lost ground.

Where at least one candidate join shared a Mass absent from the training
vocabulary (528 and 717 full-row trials), even counting **only** those unseen
Masses gave 63.54% and 71.27%. Counting only seen ones gave 60.42% and 74.41%.
Those numbers condition on availability. With six tokens only 97 and 108 trials
qualified, and unseen alone gave 52.58% and 56.48%.

This reconstructs nearby pairs within a document. It supplies both alternatives,
cannot establish whether the swap is also coherent and gives no evidence for
ordering either pair internally from symmetric overlap. Vocabulary can change
completely under consistent renaming without changing the equality matrix. These
comparisons give no meanings to the new names. Windows overlap and these splits
have been used before.

## Reproduction

See the [plan](plan.md), [development counts](dev.txt) and
[test counts](test.txt). Changes are measured against the first row of each
group. A change of two flips a strict decision and one moves into or out of a
tie. Document counts compare summed credit within each contributing document.
From the root with prepared Brown and Wiki files, allow about 1.1 GiB.

```sh
python3 -m unittest ai.training.allpairs.levels.test_run
python3 -m ai.training.allpairs.levels.run dev
python3 -m ai.training.allpairs.levels.run test
```
