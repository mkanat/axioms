# Continuing an article from its earlier paragraphs

When two paragraphs begin alike, a difference early in the new one can tell us
which words to change later. The most useful evidence came from the article
itself. Reusing an earlier paragraph with the changed intervals carried forward
recovered **4,205** endings against **2,860** by copying that paragraph. Letting
other earlier paragraphs propose alternatives and checking them against training
raised the total to **5,877 of 26,900**.

Those counts are for selected Wikipedia openings with a visible opportunity to
make a transfer. They measure the author's next six positions or an earlier
paragraph boundary. We also tested [less selective openings](breadth/README.md),
generated complete endings and asked [blind readers](readings/README.md) about
other plausible continuations.

## What a change in the opening predicts

Try these two paragraphs with the repository alone. Leave the second one
unfinished.

```sh
printf '%s\n' \
  'Hausdorff maximal principle: Every partially ordered set has a maximal chain. Equivalently, in any partially ordered set, every chain can be extended to a maximal chain.' \
  'Antichain principle: Every partially ordered set has a maximal antichain. Equivalently, in any partially ordered' |
  python3 -m ai.training.parallel.articles.suggest --emit through_end
```

The program writes
`set , every antichain can be extended to a maximal antichain .` and stops. This
is exactly the development continuation in
[the article on the axiom of choice](https://en.wikipedia.org/?curid=840), row
115 after position 18. Its ten alphabetic words were absent as a sequence from
the training corpus and the visible article, ignoring case and removing
punctuation and numbers. The first paragraph above is row 113.

In [Similarity from Symbols](../../../symbols.md), a **Mass** is the written
form. Shared Masses such as `a maximal` give this pair of openings their
alignment. Where the first had `chain`, the second has `antichain`. Repeating
that substitution twice in the old ending tests **Mobility**. Can the new symbol
occupy those other positions too? Here it can. The two terms denote different
concepts. Matching placements alone could not have established equivalent
**Meaning**.

[Try other prompts](live/README.md), including a single opening of your own with
the article index, or [reproduce the measurements](REPRODUCE.md).

## Which openings qualify?

We used [complete English Wikipedia articles](../../corpus/articles/README.md)
from November 2023. Outside observations come from 3,559,279,376 positions on
6,249,159 training pages. Each prompt can also contain up to 16 preceding
paragraphs from its own held-out page. The [plan](PLAN.md) was fixed before this
study opened its test articles. Other experiments share these pages.

Try each cut after positions 4 through 64, even if the paragraph actually ends
there. Require a prior paragraph with the same three final Masses at some cut,
at least five ordered matches covering at least half the longer opening, and a
word from the old opening repeated just beyond the old cut and missing from the
new prefix. The existence of another token in the **new** paragraph is hidden.

This selects **32,005 of 22,626,278** trial cuts, about 0.14%, on 4,542 of
63,625 test pages. After making predictions, remove openings where the target or
any competing donor is a whole paragraph repeat or shares 32 consecutive
case-folded tokens with training. That leaves **26,900 openings**, 11,451 target
paragraphs and 3,797 articles. Many are lists or records. Nearby cuts of the
same paragraph can have much of their answer in common.

## How to write without the ending

1. **Carry a difference forward.** Hold the three final matching Masses fixed.
   Align as many earlier Masses in order as possible. The
   [original donor](origins.py) is the strongest qualifying earlier paragraph by
   fraction aligned, number of matches and further ties in the plan. When a
   whole interval between matches occurs again in the old remainder, replace it
   with its counterpart from the new opening.
2. **Ask the other paragraphs.** A different old paragraph may agree on a longer
   final stretch. [Use one alignment per matching paragraph](history/README.md),
   including those that have no recurring word. Try a copy, an interval transfer
   and transfers from either edge. Rank proposals by longest shared suffix,
   number of supporting paragraphs, diversity of their original endings and
   quality of alignment. A paragraph has at most one vote per distinct answer.
3. **Compare direct training evidence.** The
   [direct controls](literal/README.md) see only the unfinished paragraph. One
   chooses the most common whole continuation at that suffix, the other chooses
   one position and realigns repeatedly. Compare local origins of up to three
   positions with extensions up to twelve. If a training suffix is longer than
   the best earlier one, prefer its whole continuation **only when** both direct
   procedures agree, two training pages give that entire path after this suffix
   and none give the local answer there.
4. **Try one more substitution.** When the direct switch fails, take one
   transferred interval in the local answer as a new origin. Compare
   observations on both sides of it in training. The
   [reciprocal check](reciprocal/README.md) can replace another interval of one
   to three words. Exclude any training paragraph containing the opening's final
   three consecutive Masses. The prompt's missing text supplies no positions.

Steps 3 and 4 together give the combined procedure. Their evidence requirements
differ. The direct switch asks for the prompt suffix. The reciprocal check
excludes it. These are concrete tests of the paper's suggestions. None uses a
dictionary, grammar labels or fitted weights.

## Recovery on the selected openings

Each column counts exact matches ignoring case and keeping punctuation and
numbers. End counts once. The first three require three available positions,
possibly including End. The six text tokens exclude End. A new word sequence
requires at least two alphabetic words in the target through six or End. They
must be absent as a unit from **all** training paragraphs, earlier paragraphs of
this article and the visible opening, after dropping every nonalphabetic token.
The [word scan](words/README.md) checks the entire sequence in order.

| Procedure                         |   Next | First three | Through six or End | Six text tokens | New word sequence |
| --------------------------------- | -----: | ----------: | -----------------: | --------------: | ----------------: |
| Requests                          | 26,900 |      25,649 |             26,900 |          19,609 |             9,147 |
| Copy original donor               | 15,171 |       6,384 |              2,860 |           2,146 |                 0 |
| Transfer its intervals            | 16,117 |       7,776 |              4,205 |           2,734 |               636 |
| Strongest single donor            | 16,860 |       8,705 |              5,401 |           3,289 |               594 |
| Agreement among donors            | 16,899 |       8,785 |              5,591 |           3,403 |               611 |
| Greedy, three positions           |  8,649 |       1,160 |                519 |             120 |                 0 |
| Greedy, up to twelve              | 10,161 |       2,840 |              1,595 |             585 |                 0 |
| Whole, three positions            |  6,191 |       1,201 |              1,152 |             308 |                 0 |
| Whole, up to twelve               |  8,604 |       2,583 |              1,934 |             659 |                 0 |
| Prefer longer training suffix     | 16,136 |       8,328 |              5,487 |           3,282 |               552 |
| Require confirmation              | 16,926 |       8,914 |              5,848 |           3,474 |               588 |
| Reciprocal revision               | 16,897 |       8,797 |              5,628 |           3,425 |               611 |
| Combine confirmation and revision | 16,926 |       8,924 |              5,877 |           3,490 |               588 |

With the original donor, moving entire intervals beat copying in 311 articles
and lost in 82. The net gain of 1,345 remained 1,047 without the ten largest
articles. Agreement improved on the strongest earlier paragraph by 190, with 97
pages better and 38 worse.

Simply switching to the longer training suffix cost 104 exact recoveries.
Requiring confirmation gained 257. Combining confirmation with the second
substitution gained 286 over agreement, on 175 better and 81 worse articles. The
net was 199 without the ten largest articles and 220 without the single most
helpful one. Only 87 of the 286 additional recoveries remained when requiring
six actual positions. Much of the improvement involves short answers and knowing
when to stop.

The [detailed results](results/README.md) include every comparison, failures,
checks for training overlap and the first selected cut per paragraph.

The ranking changed when the target words had never appeared together.
Transferring the original intervals recovered 636, agreement 611, and the
combined rule 588. Also allowing
[corresponding positions within equally long intervals](results/COMPONENTS.md)
recovered **671** while lowering overall recovery to 3,988. That rule issued
9,166 new proposals to recover those 671, compared with 6,745 to recover 636
from whole intervals. The program cannot know that a target will be new before
seeing it.

Among the [new proposals actually written](ISSUED.md), including wrong ones,
agreement recovered 611 of 4,763 and the combined procedure 588 of 4,207.
Extended greedy training realignment produced 1,022 new suggestions and no exact
match among them. Of the 611 new correct proposals from agreement, 596 used
[words individually present in training](EXPOSURE.md). The remaining 15 borrowed
words from the article that the training vocabulary lacked.

## What does this add over all paragraphs?

The [fixed-cut comparison](breadth/README.md) asks after position ten of
**every** held-out paragraph long enough, even the first in an article. There
were 614,226 such requests, 560,239 after screening. Treat every inactive
request as unchanged from the whole direct training answer. Measure the
difference over all requests. No assumption about the direct answer's accuracy
outside the active set is necessary.

| Requirement on an earlier paragraph      | Active | Agreement exact | Direct exact on those | Additional recoveries per 10,000 screened cuts |
| ---------------------------------------- | -----: | --------------: | --------------------: | ---------------------------------------------: |
| Same last three positions                | 51,959 |          12,885 |                 5,861 |                                         125.38 |
| Also ordered alignment                   | 33,850 |          10,746 |                 4,483 |                                         111.79 |
| Also recurring word as in the main study |  2,037 |             365 |                   135 |                                           4.11 |

Most of the gain was also available from far simpler rules. On the 33,850
ordered openings, copying the strongest earlier paragraph gave 10,455 matches.
Transferring from it gave 10,624. Voting among transfers alone gave 10,743. Only
**63** exact agreement answers on this set were new word sequences, contributing
1.12 per 10,000 screened cuts. All 63 were recovered even with the strict
recurrence requirement. One article supplied 20. Restricting the calculation to
paragraphs of at least 32 tokens lowered the overall advantage over the direct
answer to 21.70 per 10,000 such cuts. The
[longer suffix check](recheck/README.md) asks what confirmation adds on the same
broader population.

In the ordered comparison confirmation gained 201 and lost 204 against earlier
agreement, leaving 10,743 correct answers. When just the last three positions
were required it gained 168 instead. The advantage of confirmation on the
selected openings did not generalize to the primary fixed-cut comparison.

## Use a transferred Mass as a new origin

After a transfer, can a second position change to a word missing from the
prompt? One development example from
[Schlossberg](https://en.wikipedia.org/?curid=3679501) has a hill in
Brandenburg, Germany, followed by a parallel opening for Graz. The earlier
paragraph suggests `Graz , Germany`. Look up placements relative to both
Brandenburg and Graz, excluding every training paragraph with the visible cue
`a hill in`.

| Required positions            | Observed occupant | Distinct pages with occupant | All spelling-page pairs |
| ----------------------------- | ----------------- | ---------------------------: | ----------------------: |
| `in Brandenburg , X` then End | Germany           |                           41 |                      45 |
| `in Graz , X` then End        | Austria           |                           18 |                      18 |

The crossed placements are both absent even when dropping `in`. The program
therefore writes `Graz , Austria` and End, matching the author. The
[demonstration](live/README.md) also shows the direct training answers. The
evidence here concerns a relation between two positions in a particular use. It
supplies neither a definition of Graz nor a general rule about countries.

The stricter revision turned 41 test misses into exact matches and spoiled four
answers. The 41 wins came from 17 target paragraphs in ten articles.
[Every decisive change](reciprocal/CASES.md) is listed, including a change to
the **left** of a moved interval. Every success involved a place name. In one
failure, four training pages agreed on the new local wording and the program
produced `a rural municipalities`. The decisive observations covered `rural` but
did not require the preceding `a`.

An attempt to use signed neighbors to choose **part of** a changed interval
worked less well. Projecting the new neighbors gave 3,840 exact answers. Keeping
the old neighbors gave 3,837, reversing the new ones gave 3,367, and the simpler
interval transfer gave 4,205. Preserving direction helped relative to reversal.
This particular use of external evidence hurt relative to leaving the transfer
alone.

### A tempting example that the screen removes

In the development [Azores article](https://en.wikipedia.org/?curid=3226), row
760 after position 16, one old island name aligns with the sequence
`Pico , Faial` in the new opening. A transfer of that entire interval gives
`Horta on Pico , Faial .`. Projecting the new neighboring positions yields the
author's `Horta on Faial .` and End. Even excluding paragraphs containing
`the capital at`, two training articles
([4655069](https://en.wikipedia.org/?curid=4655069) and
[12315927](https://en.wikipedia.org/?curid=12315927)) place `Faial` after
`Horta on`. Neither that corpus search nor any other eligible training paragraph
supplied `Horta on Pico`. Keeping the old neighboring positions or reversing the
neighbors picks Pico. Taking the right edge alone also works.

The **entire target paragraph** occurs in
[another training article](https://en.wikipedia.org/?curid=10685576). The screen
excludes it. This was useful for designing the comparison and provides no
independent test evidence.

## Plan the entire remainder

Take a whole remainder as a Collection, and include End in that Collection.
Choose independently of the six-position forecast. There is no maximum remainder
length. Each matching earlier paragraph can offer its unchanged remainder or a
transfer of its repeated intervals. A vote counts each source at most once per
proposed complete ending. New sequence now requires the entire normalized
remainder to be absent from both training and the visible article.

| Complete ending              |    All | At least 12 tokens | New sequence | New and at least 12 |
| ---------------------------- | -----: | -----------------: | -----------: | ------------------: |
| Requests                     | 26,900 |             12,959 |       15,101 |              11,121 |
| Copy original donor          |  1,492 |                272 |            0 |                   0 |
| Transfer original intervals  |  2,608 |                379 |          396 |                 146 |
| Copy strongest donor         |  2,339 |                345 |            0 |                   0 |
| Transfer strongest intervals |  3,472 |                470 |          388 |                 152 |
| Vote among copies            |  2,373 |                337 |            0 |                   0 |
| Vote among transfers         |  3,529 |                459 |          384 |                 147 |
| Vote among both              |  3,547 |                467 |          384 |                 147 |

Voting among both kinds of complete endings gained 75 matches over the strongest
single transfer and 1,174 over voting among copies. With at least twelve actual
positions left, the strongest individual transfer led by three. In that group
the single transfer recovered 152 new sequences and the joint vote 147.

One [test article](https://en.wikipedia.org/?curid=65370672), row 1245558 after
position 21, begins with Ellested Church where an earlier paragraph had Aunslev
Church. It ends with the same phrase as the earlier opening,
`It is the only national church in`. The procedure wrote all twelve remaining
positions, `Ellested Parish . The church has a churchyard with a cemetery .`,
and stopped correctly. The word sequence was new even though all but one of
these positions followed the earlier text exactly.

We also [realigned after each generated token](feedback/README.md). It could
recruit an earlier paragraph that did not match before. One response changed
`Miami , China` to `Miami , Florida`. But with a common screen checking every
newly consulted source, repeating the whole-ending vote cost 15 exact recoveries
and raised adjacent repetition from 81 to 180 endings. Only two exact answers
combined words from different sources into sequences missing from all initial
plans. Both had appeared in earlier article text.

## What a reader accepts

On 64 test articles where the strongest earlier paragraph and agreement
disagreed, both [blind agent readers](readings/README.md) found the answer
natural and free of visible conflict on 55 for agreement, 39 for the single
paragraph, 34 for the direct whole continuation and 61 for the author. Agreement
matched the author exactly on only 18. Each reader saw only one continuation per
article. These small, deliberately selected comparisons measure local flow. They
cannot validate facts or establish human preferences.

## What the three components explain here

- **Mass** made it possible to align occurrences before assigning any Meaning.
  The same name could serve as a new origin even when absent from training. In
  93 exact agreement responses the author had used at least one such missing
  word.
- **Mobility** showed up in the transfer of repeated intervals. In the
  [two-interval test](results/README.md) 17 new agreement continuations on six
  articles required two distinct changes. In a separate
  [construction from different paragraphs](history/synthesis/README.md), no
  single prior paragraph supplied both necessary words. That procedure recovered
  16 of 283 selected continuations, only two more than the best direct copying
  rule.
- **Meaning** remains the harder inference. The two-sided placement observations
  sometimes recovered which other word belonged with a new participant,
  especially in place names. This supports narrow relations in observed uses. It
  gives no procedure here for choosing among all meanings of a Mass. The losses
  from changing a date or breaking agreement with a word outside a frame are
  concrete limits.

The local transfer, external check around a moved word and realignment after
emission test three different uses of recursion in
[the paper](../../../symbols.md#a-recursive-process-for-learning). Their results
differ even on the same articles. The strongest evidence here is for reusing
structure when a prompt already exhibits it.

The text examples shorten and tokenize material from the linked articles by
English Wikipedia contributors in the November 2023 snapshot,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
