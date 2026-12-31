# Selecting literal continuations on development

We chose [two rules](selected.hpp) from the [32 declared controls](controls.md)
using **all** the development cuts in the [prose comparison](README.md). The
separate clear panel excludes whole-paragraph matches and passages with a shared
run of at least 32 tokens. The two choices are also first there. The development
results measure the data used to select them.

## What the alignments allow

Of 34,488,176 openings, One found a continuation on 34,403,518 and Three on
34,331,251. The longest alignments spanned 1,372 and 314 written positions,
respectively. With the overlap screen, both maxima fell to 31. One reached at
least three matching positions on 27,801,106 turns, of which 25,518,415 survived
the screen.

One had just one possible training site on 7,924,639 turns. Among the 26,478,879
turns with several sites, the type of question made a substantial difference.

| Evidence at that ending               |  Next Mass | Complete reply |
| ------------------------------------- | ---------: | -------------: |
| All sites agreed                      |  2,710,254 |        707,521 |
| One reply led, with some disagreement | 18,048,711 |     12,368,581 |
| Several replies tied for the lead     |  5,719,914 |     13,402,777 |

The first position tied on 21.60% of these turns. The complete continuation tied
on 50.62%. Looking at just one position joins rows that diverge later. The
choice of ballot changed the first Mass on 10,710,834 turns and at least one
position of the reply on 13,552,059.

## Which controls led?

For **next**, use Short Column. When the ending that reaches three articles is
exactly one position shorter and One's leading first Mass has only one vote, use
the three-article ending. Otherwise use One. This is `extra_short_col`. Its
nearest rival, `distinct_col`, made 11,139 fewer hits.

For **six**, use Short Whole at One's longest matching ending, `short_one`. Its
lead over `majority_priority` was 888 hits out of 31,573,483 eligible turns.
Several alternatives made almost the same number of exact matches. The small
separation matters when interpreting this ranking.

| Decision               |  All turns |    Correct | Clear turns |   Correct |
| ---------------------- | ---------: | ---------: | ----------: | --------: |
| Next, Three Column     | 34,488,176 | 10,252,408 |  32,016,615 | 9,001,001 |
| Next, One Column       | 34,488,176 | 10,950,083 |  32,016,615 | 9,085,166 |
| Next, Short One Column | 34,488,176 | 11,260,613 |  32,016,615 | 9,388,946 |
| Next, selected         | 34,488,176 | 11,477,984 |  32,016,615 | 9,615,946 |
| Six, Three Whole       | 31,573,483 |    957,482 |  29,320,240 |   382,240 |
| Six, One Whole         | 31,573,483 |  1,889,376 |  29,320,240 |   616,610 |
| Six, selected          | 31,573,483 |  1,908,914 |  29,320,240 |   632,965 |

The next-position selection gained 1,010,460 and lost 482,559 against ordinary
One Column. On the clear subset it gained 986,352 and lost 455,572. The
six-position selection gained 32,732 and lost 13,194 against ordinary One Whole.
On the clear subset it gained 25,641 and lost 9,286.

The same width change can matter differently for the two questions. On clear
openings where One gained exactly one more written position than Three, its
Column gained 414,867 and lost 657,721 next positions. Its Whole gained 38,225
and lost 15,525 sixes. On a gain of two positions, Column gained 183,949 and
lost 166,720 next positions.

The count at Three also matters. On the same clear one-position gap, a unique
leader with less than half the votes at Three gave two different results. Moving
to One gained 279,337 and lost 448,164 **next** positions when counting the
first column. It gained 19,557 and lost 9,321 **sixes** when counting the full
reply. With a strict majority short of unanimity for the full reply at Three,
One gained only 1,599 and lost 2,789 sixes. Each comparison uses the votes for
its own kind of question. The groups can therefore include different turns.

## Do repeats within one article help?

At least three occurrences can come from fewer than three articles. On 210,601
clear openings this allowed Sites to retain more written positions than Three.
The Column reply gained 23,578 and lost 15,495 next positions. The Whole reply
gained 2,978 and lost 555 sixes on the 191,836 openings with room for six
tokens. Some gains came from cases where Three was silent.

To separate those gains, keep only cases where Three could also answer. Each row
below requires Sites to reach a longer ending than Three. The article count
refers to the longer ending.

| Articles | Question | Clear turns | Sites gained | Sites lost |
| -------: | -------- | ----------: | -----------: | ---------: |
|        1 | Next     |      28,339 |        3,626 |      2,142 |
|        2 | Next     |     167,755 |       17,711 |     13,353 |
|        1 | Six      |      25,890 |          462 |         99 |
|        2 | Six      |     152,528 |        2,421 |        456 |

These observations support keeping some repeated uses from one article. Sites
and Three give each occurrence a vote. This comparison measures how the **choice
of ending** changes when articles supply several votes. It cannot decide how
each vote should count at a fixed ending.

## The effect of counting many cuts from the same page

On clear openings, One Column had 84,165 more correct next positions than Three
Column. Counting the articles on which each did better gives a different result.
One led on 26,500 articles and Three on 30,693. On just the first changed
proposal per article, One gained 13,805 and lost 9,629. Evidence can also
accumulate differently within a page. At six positions, One Whole led on 20,493
articles and Three Whole on 6,349.

The separate next-position choice made on development beat One Column on 48,024
clear articles and lost on 7,636. At six, Short Whole beat One Whole on 10,492
clear articles and lost on 3,521. Here each page contributes its clear
paragraphs, so a page can still contribute even if some paragraphs were screened
out.

## What could be seen by the time of the cut?

The clear screen uses the entire paragraph, including its unwritten part. A
writer can instead check if One has already matched at least 32 consecutive
positions at this cut or an earlier cut in the same paragraph. On all
development rows with different One and Three widths, the effect was large.

| Already matched 32 | Question |      Turns | One gained | One lost |
| ------------------ | -------- | ---------: | ---------: | -------: |
| Yes                | Next     |    795,019 |    357,778 |   14,467 |
| No                 | Next     | 10,323,249 |  1,280,891 |  926,527 |
| Yes                | Six      |    718,017 |    381,335 |    4,846 |
| No                 | Six      |  9,407,083 |    594,324 |   38,919 |

The long matches need no help from the author’s later words to identify.
However, the second row in each comparison still includes cuts before a later
long match and cuts in repeated short paragraphs. This distinction matters when
interpreting what is recoverable on a fresh opening.

## Which position separated two tied choices?

Take only the clear cuts where Short changed the ordinary choice. The
[tie diagnostic](changes.md) counts the observations for those two candidates at
each shorter alignment. Column counts the first Mass and Whole counts the
complete reply. How many of the earliest matched positions had to be released
for the new choice to lead the old one?

| One, positions released | Next changed |  Gained |    Lost | Six changed | Gained |  Lost |
| ----------------------- | -----------: | ------: | ------: | ----------: | -----: | ----: |
| One                     |    2,459,590 | 362,020 | 116,214 |   1,844,659 | 10,153 | 3,066 |
| Two                     |      614,803 |  67,198 |  23,821 |   1,128,367 |  5,493 | 1,824 |
| Three                   |      180,909 |  16,343 |   6,735 |     696,851 |  3,384 | 1,323 |
| Four or more            |      103,504 |  10,416 |   5,427 |     659,445 |  6,611 | 3,073 |

One release was enough on 73.23% of the 3,358,806 next changes and 42.61% of the
4,329,322 eligible six changes. In 456,560 next changes and 1,650,348 six
changes the counts remained equal until only the last visible Mass was required.

What happens when the two counts separate sooner and then **reverse**? In the
following rows the last Mass alone favored the old choice. The longer ending
where the counts first differed favored the new one.

| Ballot      | Changed | Gained |   Lost | Articles ahead | Behind |
| ----------- | ------: | -----: | -----: | -------------: | -----: |
| One, next   | 492,026 | 60,671 | 38,533 |         19,279 |  9,763 |
| Three, next | 488,315 | 56,380 | 38,366 |         18,100 | 10,324 |
| One, six    |  80,613 |  1,602 |  1,202 |          1,034 |    746 |
| Three, six  | 106,144 |  1,988 |  1,434 |          1,345 |    916 |

Keeping more of the visible ending still helped. Often both answers missed. For
example, just 2,804 of the 80,613 One comparisons matched either six-token
choice. Another candidate could have beaten both replies at width one, so this
comparison says only which of the two observed choices did better.

Stopping also mattered. Across the 4,695,823 clear changes to One Whole, Short
gained 99,924 and lost 11,099 complete replies. At 366,501 of those cuts the
author reached End before six real tokens. This smaller group accounted for
74,283 gains and 1,813 losses. It contributed 81.59% of the net gain through
End. The six-token measure excludes those cuts.

## Two decisions in context

These are the first clear development cases in each direction where Short Whole
changed One's six-word continuation and exactly one choice matched the author.
For readability we required a matched ending of at least three positions, at
most eight occurrences and only alphabetic tokens in that ending and the two
proposals. This selection illustrates the counts. It cannot estimate how often
each kind of answer works.

### When a narrower description is lost

On
[18th North Carolina Infantry Regiment](https://en.wikipedia.org/wiki/18th_North_Carolina_Infantry_Regiment)
([revision](https://en.wikipedia.org/w/index.php?oldid=1196639619)), the ending
`the accidental shooting of stonewall` matched two training rows. Both continue
with `jackson during the`.

| Where the continuation came from                                                                                                               | Next six words                                | Votes at widths 5, 4, 3, 2, 1 |
| ---------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------- | ----------------------------- |
| [William Henry Palmer](https://en.wikipedia.org/wiki/William_Henry_Palmer) ([revision](https://en.wikipedia.org/w/index.php?oldid=1352358648)) | jackson during the battle of chancellorsville | 1, 1, 1, 1, 2                 |
| [Friendly fire](https://en.wikipedia.org/wiki/Friendly_fire) ([revision](https://en.wikipedia.org/w/index.php?oldid=1353603163))               | jackson during the american civil war         | 1, 1, 1, 1, 4                 |

One's earliest row reproduced all six words. Short had to release every
condition except `stonewall` to break the tie. The extra evidence favored a
broader description of the event. That choice had the correct first three words
and missed the six-word target.

### When a recurring description helps

On [Abacetus harpaloides](https://en.wikipedia.org/wiki/Abacetus_harpaloides)
([revision](https://en.wikipedia.org/w/index.php?oldid=1148941721)), three
training rows matched `harpaloides is a species`. Each complete continuation had
one vote. Here are the two that the writers chose.

| Where the continuation came from                                                                                                           | Next six words                    | Votes at widths 4, 3, 2, 1 |
| ------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------- | -------------------------- |
| [Ocys harpaloides](https://en.wikipedia.org/wiki/Ocys_harpaloides) ([revision](https://en.wikipedia.org/w/index.php?oldid=1321471765))     | of ground beetle native to europe | 1, 69, 69, 69              |
| [Metius harpaloides](https://en.wikipedia.org/wiki/Metius_harpaloides) ([revision](https://en.wikipedia.org/w/index.php?oldid=1322271038)) | of ground beetle in the subfamily | 1, 4103, 4103, 4104        |

Releasing only `harpaloides` broke the tie. The second reply then led by 4,103
to 69. It matched the author's next six words. Each writer used the same
original four-position observation. The shorter count let one of them prefer a
much more common form of the description.

The excerpts above adapt the linked English Wikipedia contributors' text by
tokenizing and case-folding it. They retain the
[CC BY-SA 4.0 license](https://creativecommons.org/licenses/by-sa/4.0/). The
[source notes](../../corpus/links/README.md) describe the edition and selection
of paragraphs. To inspect the underlying origins and [recount](evidence.py)
support independently, run the following commands after preparing the
development ledgers.

```sh
python3 -m ai.training.prose.literal.evidence dev 118 13 --profile
python3 -m ai.training.prose.literal.evidence dev 720 5 --profile
```

## Tables

[Widths and votes](results/dev.widths.tsv) ·
[All 32 controls](results/dev.totals.tsv) ·
[Paired comparisons](results/dev.paired.tsv) ·
[Repeat sites](results/dev.repeated.tsv) ·
[Ties at shorter endings](results/dev.changes.tsv)
