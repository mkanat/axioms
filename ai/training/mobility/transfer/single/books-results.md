# Which substitutions work again in new books?

The three pairs in the question were good examples. The strongest evidence for
transfer came from checking their grammaticality directly on unfamiliar uses.
**621 of 628** passed. The simple rule for finding pairs from Brown training
missed all three.

## The proposed pairs

Brown training provides these distinct positions. “Left” and “right” below refer
to the first and second words, respectively. The two kinds of shared evidence
count separate signed positions and whole witnessed frames.

| Words          | Left positions | Right positions | Shared | Shared complete frames |
| -------------- | -------------: | --------------: | -----: | ---------------------: |
| dog, cat       |             68 |              23 |      6 |                      2 |
| jumped, leaped |             34 |              23 |     10 |                      1 |
| fence, wall    |             23 |             100 |      8 |                      5 |

In the first 91 books there were 50 eligible uses, counting at most one per
direction per book. Both readers passed all 50. We then
[specified a retest](retest.md) using **another** 1,000 books. The 628 eligible
uses came from 382 of those books. None of the changes was a copy. Every use
required at least one previously unobserved signed adjacency. There were 209
where neither required adjacency had ever appeared in Brown training.

| Change          | Grammatical / uses | Failed | Unclear | Grammatical with two new sides |
| --------------- | -----------------: | -----: | ------: | -----------------------------: |
| dog → cat       |            153/154 |      1 |       0 |                          50/51 |
| cat → dog       |              65/65 |      0 |       0 |                          19/19 |
| jumped → leaped |            114/115 |      1 |       0 |                          54/55 |
| leaped → jumped |              81/82 |      0 |       1 |                          25/26 |
| fence → wall    |              39/39 |      0 |       0 |                            8/8 |
| wall → fence    |            169/173 |      2 |       2 |                          47/50 |
| All             |        **621/628** |  **4** |   **3** |                    **203/209** |

Both readers independently accepted 617 of the 628. The whole paragraph had to
pass. A problem can predate the substitution. For example, the source in
`pg41913`, row 917 already reads “This rock … are remembered.” Both readers
failed the result of replacing `wall` with `fence` later in the paragraph. The
judgment does not show that `fence` caused the error. The [manifest](retest.tsv)
and [votes](retest-votes.tsv) retain these cases.

These pairs were chosen by a speaker of English. The results show what useful
choices can do. The [rankings at larger scales](../scale/examples.md) show how
hard it was for the program to identify them unaided. In particular, `jumped`
and `leaped` did independently select each other at 10M and 100M with the
complete-frame union score.

## The exception in the directional table

One [band](bands.md) went three for three. We kept its only three mappings and
counted **all other eligible Brown uses** in both held splits. We also used the
same 1,000-book retest as the examples. The Brown question required a new frame.
The book question required at least one new signed adjacency.

| Change              | Other Brown uses |     Book uses |
| ------------------- | ---------------: | ------------: |
| your → the          |          124/139 |       192/217 |
| our → the           |          132/142 |       338/376 |
| any → the           |          117/137 |       279/419 |
| All                 |      **373/418** | **809/1,012** |
| Definite failures   |               43 |           194 |
| Both readers failed |               39 |           188 |
| Uncertain           |                2 |             9 |

The 418 uses span 91 Brown documents, the book uses 627 books. The test split
alone gave 196/221. See [all remaining Brown counts](remaining-results.tsv) and
[the book counts](retest-results.tsv). The 3/3 was a real result on those three
uses. It did not persist for the same words in other places.

## Can the program select reliable transfers?

We tried two requirements together. Each word must be the other's best choice by
intersection over union on **both** signed immediate positions and whole
witnessed frames, with the original digest tie break. Require 20 training
occurrences apiece and five different shared frames. Brown furnished
[23 pairs](book-maps.tsv). We also defined a stronger subset by a minimum score
of 0.20 on immediate positions and 0.075 on witnessed frames. The
[book plan](books.md) split the pairs within each stratum before any book votes.
Use only new signed positions throughout.

For 12 pairs in 91 discovery books, 654/748 passed, 88 failed and six were
uncertain. For the stronger subset it was 190/214, 21 and three. The
[other 11 pairs](replica-coverage.tsv) went to a new panel of 1,000 books.
Separately we retested three individual directions chosen by their
[discovery results](books-results.tsv). No proposal could be changed after
seeing its new use.

| Fresh question      | Eligible | Passed / tested | Failed | Unclear | Both failed | Reject at | Support at most |
| ------------------- | -------: | --------------: | -----: | ------: | ----------: | --------: | --------------: |
| All 11 new pairs    |    7,127 |         354/400 |     44 |       2 |          37 |        33 |               9 |
| Stronger four pairs |    1,713 |         298/350 |     50 |       2 |          40 |        28 |               8 |
| men → people        |      440 |     **249/250** |      1 |       0 |           1 |        19 |               6 |
| then → now          |      596 |     **248/250** |      2 |       0 |           1 |        20 |               5 |
| now → then          |      650 |         243/250 |      7 |       0 |           5 |        20 |               5 |

The last two columns give counts of **definite failures** needed to reject 95%,
and the largest count of **all nonpasses** supporting better than 95%. These are
[exact finite-population tests](replica-plan.tsv) with a family allowance of 5%
across both tails and all five questions. Power is at least 90.4% at 10%
definite failures, and at least 99.4% at 1% nonpasses. Each draw is without
replacement in a separate digest order treated as uniform. The columns concern
the listed inventories and a fixed set of judgments. The stronger subset is
sampled separately and overlaps the first question. It is not a paired
comparison.

Both aggregate claims failed, even using unanimous failures. **Two individual
directions passed the positive test**, even if we require both initial readers
to agree on a success (248/250 and 247/250). The reverse `now → then` remained
undecided. For instance, `now that` can link a reason to a clause. Changing it
to `then that` failed in `pg52715`, row 2343. In another pair, `come → go` often
produced `had go`. In the all-pair draw `come → go` passed 18/30, `go → come`
18/20. See [all sampled counts by direction](replica-results.tsv).

## Coverage, review and replay

These are transfers from **Brown** to PG-19. Use complete 6–45 token paragraphs
with an initial capital and a terminal punctuation token, excluding exact
duplicates and original rows in Brown training. Use the 91 unflagged PG-19
holdout IDs, then successive 1,000-book blocks after the 200M cutoff in the
[specified ordering](books.md). Repeated editions and shorter shared passages
can remain. The three panels have disjoint book IDs. At most one use per
direction per book was selected by digest. Individual opportunities are weighted
equally. A book can contribute to several directions. The first panel includes
the examples, the second the new and repeated choices, the last the examples and
three-case exception.

| Panel                               | Internal alphabetic positions | With a mapping | New signed side |
| ----------------------------------- | ----------------------------: | -------------: | --------------: |
| [Discovery](books-coverage.tsv)     |                       342,150 |         34,461 |          16,884 |
| [Replication](replica-coverage.tsv) |                     3,901,312 |        136,555 |          72,923 |
| [Retest](retest-coverage.tsv)       |                     3,746,018 |         14,880 |           6,176 |

The [same readers' protocol](README.md#review-and-reproduction) gave 15
disagreements in 898 displays, 26 in 1,579 and 21 in 1,740. The 100 hidden
unchanged controls per panel received 99, 99 and 100 passes. The remaining two
were one uncertainty and one failure. Brown's remaining 418 displays had four
disagreements. Reader error, damaged text and foreign-language fragments can
matter even with a census. No held word was added to a training set. The
preselected direction checks use earlier judgments to decide which hypotheses to
test a second time.

Run the [Brown replay](README.md#review-and-reproduction) first. The following
commands regenerate the book inventories and results with saved votes. Rows in
book manifests are zero-based within `pg19/parts/<book>`.

```sh
m=ai.training.mobility.transfer.single
python3 -m "$m.books" discovery
python3 -m "$m.books" score
python3 -m "$m.books" replicate
python3 -m "$m.books" score replica
python3 -m "$m.books" retest
python3 -m "$m.books" score retest
```
