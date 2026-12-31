# Pilot on the older editions

The [original search](../discover/) used the Bible in Basic English (BBE) and
Young's Literal Translation (YLT). These are two rather different
[English renderings](../../corpus/editions/README.md#sources-and-relationships).
Here the writer gets only pairs recovered from their 22,875 training passages.
We asked for wording in **both directions** on 3,327 development passages. The
main comparison in the [new study](README.md) uses other editions and other
books.

## What did a second round find?

First aligns identical spellings. It found 14,472 correct passage pairs and 410
incorrect ones. From positions in those pairs, the procedure
[proposed 1,057 word correspondences](results/pilot.transfer.tsv). Allowing them
as new origins changed which passages could count as corresponding examples.

| Training evidence       | Proposed pairs | Correct by address | Incorrect |
| ----------------------- | -------------: | -----------------: | --------: |
| First                   |         14,882 |             14,472 |       410 |
| Second                  |         17,219 |             16,889 |       330 |
| Third                   |         17,376 |             17,039 |       337 |
| Whole-row word evidence |         17,190 |             16,851 |       339 |

Second [added 2,620 correct pairs and lost 203](results/pilot.changes.tsv). Of
the additions, 2,393 involved **two passages used in no First pair**. Of these,
216 shared no uncommon spelling. Such passages still contributed to the counts
of how often each word appears. The writer did not get the learned word pairs or
the earlier alignments. It had to find changes of wording from the selected
whole passages.

There were [1,842 corresponding pairs](results/pilot.coverage.tsv) with no
shared uncommon spelling. Second found 234 of these. It missed many even in the
class for which its extra word links made discovery possible. The
[pairing table](results/pilot.pairings.tsv) includes all discovery controls.

Of the 1,057 word links used to find Second, both words appeared in the
development books in 687 cases. In 653, each appeared somewhere without the
other reading also using it. In 478 they appeared this way **at the same
address**, compared with 82 of 590 for partners reassigned within frequency
groups. This checks a possible use of a word link on other books. It leaves open
whether the two words mean the same thing there.

## Which examples helped writing?

There were 148,978 nonempty openings with six real positions left. In 77,062 of
these, the six itself was novel, the passage passed the earlier-wording screen,
and two different lexical spellings in the answer were absent from the complete
source and opening. The columns give exact agreement with the next six
positions, including punctuation.

| Training pairs or change of writer                                  | All sixes | Hard sixes |
| ------------------------------------------------------------------- | --------: | ---------: |
| First                                                               |     5,377 |        261 |
| Second                                                              |     5,522 |        306 |
| Third                                                               |     5,523 |        307 |
| Second at First's pair count                                        |     5,364 |        266 |
| Whole-row word evidence                                             |     5,537 |        298 |
| One-way selections                                                  |     5,473 |        294 |
| Second, reassigned to nearby target wordings by length and spelling |     2,965 |         15 |
| Second, reassigned by a shuffle                                     |     2,459 |          0 |
| Second, independent neighbor substitutions                          |     1,945 |         15 |
| Second, writer using only literal divisions                         |     5,288 |        231 |
| Second, stop changing after one exchange                            |     4,569 |         51 |
| Every true pair                                                     |     5,546 |        306 |

Second gained 328 exact sixes and lost 183 against First, for a gain of 67 in
one direction and 78 in the other. Eight development books gained, three lost
and one was level. On the hard set it gained 63 and lost 18. The
[paired counts](results/pilot.comparisons.tsv) also give two limits to the
interpretation.

- When we took only 14,882 Second pairs, matching First in size, the overall
  gain disappeared. The identities of the pairs matter greatly relative to
  shuffling. A large part of the further improvement from rediscovery is
  consistent with simply having more useful examples.
- Counting words anywhere in the whole associated passage and using the
  resulting links as new origins beat Second by 15 sixes overall. Second won by
  eight on the harder cases. This gives little evidence for needing exactly the
  chosen rule for equal displacements from an interval edge.

## Can correcting discoveries recover the lost replies?

On the hard set, Second and training with every true pair both gave 306 correct
answers. They agreed on **267 successes**. Each got another 39 right where the
other writer missed. Equal totals can hide different answers.

Deleting the 330 false pairings raised the count of exact sixes from 5,522 to
5,534. Fixing the partners of the same sources instead gave 5,517. Fixing the
partners of the same targets gave 5,492. The
[crossed outcomes](results/pilot.repairs.tsv) locate the individual differences.
Among the 296 sixes recovered with every true pair but missed by Second, **257**
stayed wrong under all three repairs. That includes 37 of 39 such hard sixes.
Correcting isolated wrong assignments often left the writer short of the
evidence available from the full collection.

## How can a word about water change a word about the earth?

Take Micah 1:2. The BBE source says “O earth and everything in it”. The YLT
opening supplied to the writer ends in `attend ,`. The six positions we want are
`o earth , and its fulness`. We can trace this exact reply through three
distinct observations.

1. Five First passage pairs support aligning `streams` and `floods`. For
   example, each comes two words after `of` in Ezekiel 29:5.
2. In Ezekiel 30:12 that link helps line up “the Nile streams” with “made
   floods”. This lets Second discover the correspondence of the passages.
   Farther on, the same passages align `everything in it` with `its fulness`.
3. Isaiah 42:10 supplies the same exchange. When asked about Micah, the writer
   has two votes out of three for it at the position in question.

Here are the results of preparing the evidence again from scratch for that
request. Case and punctuation spacing are normalized throughout.

| Preparation                                                    | Next six                    |
| -------------------------------------------------------------- | --------------------------- |
| First                                                          | `o earth , and all in`      |
| Second                                                         | `o earth , and its fulness` |
| Second without Ezekiel 30:12                                   | `o earth , and all in`      |
| Discover again without the `streams` and `floods` link         | `o earth , and all in`      |
| Give back just the Ezekiel 30:12 pair                          | `o earth , and its fulness` |
| Discover again without the `feasts` and `seasons` link instead | `o earth , and its fulness` |

Both removed links had five first-round witnesses. Removing each link cost three
training pairs. Only one removal changed this reply.
[Try either selection](try.md#use-the-existing-collections) with the example
command.

The same process can spoil an answer. Going the other way in Micah 6:16, First
wrote `family of ahab , and you`, exactly as in BBE. A link between `fear` and
`afraid` admitted Leviticus 25:17, providing a second witness for replacing
`ye do` with `do`. The sixth position became `do`. Removing the link restored
`you`. Restoring just the Leviticus pair made it `do` again.

We selected these two changes after scoring, using a
[fixed procedure](plan.md#follow-one-change). The
[record](results/bbe-ylt.trace.txt) includes the complete sources, openings,
evidence and control removals. These examples establish that a particular
discovery can help or hurt. They do not tell us how common these chains are.

## Complete replies

From Start, Second matched 45 of 6,654 whole replies. Of these, only six
differed from the source. None of 6,404 requiring at least two different new
lexical spellings matched. Giving six opening positions led to 17 exact endings
of at least six positions among 6,361. Three of the 17 required two different
new lexical spellings. Simply copying the entire source gave 56 complete matches
from Start. Even the nearby reassignment gave 60, including four changed
replies. The [complete count table](results/pilot.writing.tsv) shows the same
checks by direction, including initial positions, stopping and all writing
controls.
