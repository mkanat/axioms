# Can a short ending grow without losing the sense?

**The writer kept the words more reliably than it kept the thought.** Given only
an opening, it found a complete short ending, then inserted two or three words
into it. It answered 94 of 96 openings, producing 66 distinct endings. All
passed the reuse checks. Readers accepted 24 short versions and 14 expanded
ones. The insertion spoiled ten and rescued none.

The hardest test involved 48 pairs of openings. Change one earlier word, leave
at least four words unchanged at the end, then ask whether **both** new endings
make sense and **each** can be matched to its own opening in isolation. No
interior insertion solved a pair. An
[earlier construction](../completion/exchange.md) solved two, including one that
passed a stricter second reading.

## How a word led to an ending

> A fox had strayed into the garden and was looking for a

In two books we find `fox` before `a woodland den` and before `a new den`. The
new word `den` can go two positions after `a` in both observations. A third book
has `looking for a good den in which to spend the winter`. Keep the eight words
after `a`.

| Training paragraph        | What it supplies                      |
| ------------------------- | ------------------------------------- |
| 13,976,049 and 13,405,913 | `fox` followed later by `a _ den`     |
| 1,064,801                 | good den in which to spend the winter |
| 8,353,262                 | which to **dine and** spend the       |
| 7,493,063                 | come and **dine and** let her         |
| 2,657,958                 | come and let her                      |

In a sample of other uses of `dine and`, the writer found forty sets of four
surrounding words that occurred both with and without this addition. That gave
it evidence that the interval can widen. The result reads “A fox had strayed
into the garden and was looking for a **good den in which to dine and spend the
winter**.” The longest consecutive run of the new ending in training is six of
ten words. The new words came from a passage about a place to spend an evening.

Change `fox` to `lamb`. We get “a **dry path through the weeds and mud**.” The
winning earlier word was `strayed`. Four readers accepted each sentence, but the
readers attempting the assignment could only place the first ending confidently.
The second could just as well concern a fox. A further problem with the first
answer emerged when we
[checked for reprints](#what-if-the-second-book-reprints-the-first).

### When all four surroundings agree

> The waiter came back a few minutes later carrying **a tray with the steaming
> breakfast**.

This time `waiter` supported `tray` two positions after `carrying`. The short
ending passed all four readers. Paragraph 35,359,726 describes how to treat a
photographic print. It supplies “a tray **and flooded** with the”. The result,
“carrying **a tray and flooded with the steaming breakfast**,” fails. Even the
word `tray` itself changed uses across the observations. See
[the exact witnesses](trace.py) with `--pair 7`.

A selected **development** success is worth separating from the test. In the
[earlier study of replacing words](../interiors/plan.md), the prompt about a
manager handing over a key produced `go to the lock in which he was dressed`.
Keeping all the words of `lock up for the night` and inserting `rest of that`
now gives `lock up for the rest of that night`. We inspected this particular
case while choosing the procedure. Changing the key to a microphone produced
`help him down from town to his cabin`.

## What was fixed before the new readings?

Two agents independently wrote [everyday](one.tsv) and [storybook](two.tsv)
openings. We used the earlier 40 pairs for development. We fixed the
[plan](plan.md), writing rules and controls before inspecting the new panel. The
writer receives no answer choices, length of the intended ending, indication of
which word differs or other member of the pair. It uses case-folded PG-19
training positions. No whole opening occurred in training.

[Similarity from Symbols](../../symbols.md) gives us signed positions, changing
origins and aligning Collections including the empty and occupied intervals in
`the fox` and `the quick brown fox`. The following restrictions, counts,
priorities and limits are our choices. They use no grammar labels, dictionary or
reader feedback.

1. **Short ending.** From each of the last one, two and three prompt Masses as
   an ordered Collection, sample at most 16,384 occurrences. Take the alphabetic
   words immediately following it through a period. Require five to eight words,
   all distinct. Reject a first word in the prompt's last three and reuse of any
   prompt word with at most 1.5 million occurrences. Keep the widest actual
   suffix match for each ending, breaking ties by total aligned prompt
   positions, then earliest observation. As in
   [the two-sentence study](../beyond/README.md), require at least one in twenty
   sampled periods after the final word to close a paragraph. Use at most 256
   such periods. These samples use every $k$th posting starting with the first,
   at the smallest stride respecting the limit, in the
   [index order](../completion/README.md).
2. **Earlier origin.** Take up to three least frequent distinct alphabetic
   Masses before the final four positions, restricted to 32 through 1.5 million
   occurrences. For each $x$ sample up to 32,768 occurrences. Count up to 24
   positions forward before a period, question mark, exclamation point or row
   boundary. Let $y$ be a new word absent from the prompt at position $j$ among
   the first three words of the ending and let $F$ be the final prompt Mass.
   Require two books other than the short ending's source in which the same
   observation has $x$, then $F$, then $y$ exactly $j$ positions after $F$.
   Count all sampled books with $x$ followed by $y$ within the window, excluding
   the source, as $c$. Give the qualifying position $(c-1)/(f_x+f_y)$, where $f$
   counts occurrences in the entire training corpus. Sum for each $x$ and keep
   the largest sum. This uses nearby occurrences as evidence of a possible
   connection in Meaning. The signed position is an additional condition on its
   use.
3. **Priority.** Multiply the sum by the square of the suffix match width capped
   at three. Double it if the whole short ending through the period occurs in
   another book. Break ties as in step 1. In order, try the first sixteen
   positive choices. Take the first that admits a permitted addition.
4. **Insert a Collection.** Preserve the first $j$ words through the strongest
   contributing position. For each remaining gap between words, align the two
   words immediately before and two immediately after it. These can include $F$
   and the period. In another book require exactly those four positions with two
   or three alphabetic words inserted at the gap. Sample up to 16,384 positions
   from the less frequent pair. Require all words in the expanded ending to be
   distinct and keep the same ban on repeats from the prompt. Remove obvious
   overlong copies on either side. Take up to 48 additions per short ending by
   distinct supporting books. Keep the first sampled position in each book and
   break ties by the earliest of those positions. Check the resulting seven to
   eleven words alone against **all** training positions. Reject a continuous
   match over three quarters of them, or a passage differing by at most one word
   insertion, deletion or substitution.
5. **Check other positions.** Sample up to 128 uses of each proposed addition
   outside the question of whether it fits here. Ignore the two source books.
   For every other distinct set of two alphabetic words on either side, try to
   find those four words together without the addition in a further book. Count
   a set once using its first eligible sampled occurrence. Require at least two
   successes, prefer the largest count, and break ties by step 4. Reuse the
   observation of the short ending only as a proposal. Generated words are never
   entered as training observations.

The [writer](run.py) separates [choice of short ending](bases.py),
[expansion](expand.py) and [reuse checks](novel.py). A successful construction
retains an entire earlier sequence as a subsequence. In aggregate 562 of 774
words come from those short versions. Seventy additions have two words and 24
have three. Across these endings, the longest consecutive matches account for
538 of 774 words. The [audit](audit.py) recounts the longest matches and
independently checks one-word edits using two disjoint endpoint triples. One
must survive any single edit. Keeping punctuation and ignoring case defines the
comparison. These checks leave open longer edits and reuse across gaps.

## What changed in the comparisons?

- **Base** keeps the short ending that actually led to Inside's answer. It can
  be a second or later choice. Inside used the first choice 74 times.
- **Direct** uses the very same base, gap and number of new words. Take the
  first passing the reuse check in step 4, without step 5's preference among
  those additions.
- **Near** drops the condition involving $F$ from step 2. It still needs two
  books for $x$ preceding $y$. **Shifted** keeps the condition and takes the
  earlier origins from eleven pairs ahead within author, wrapping and flipping
  the sides by hash. Both retain the original list of short endings and
  restrictions on repeated words.
- **Period** puts the addition between the final word and the period, using
  three words before and the period after. Apply the same arrangement when
  checking other contexts. Require the new final word to pass the paragraph-end
  check too. This can select a different short ending.
- **Early** runs the earlier [two-piece exchange](../completion/exchange.md)
  unmodified. Its six to eight words can overlap on a single word. It has no
  one-edit restriction during construction. None of its 96 results were within
  one edit in the audit.

The two authors' 48 openings apiece were pooled. Each whole sentence got two
independent [blind judgments](reading.md), then every unanimous approval got two
further readings. We mixed these with their counterparts after switching the
early words and 64 other displays selected by hash. Strict requires all four
approvals. Readers agreed on 525/551 first grades and 170/174 rechecks. Distinct
versions from the same pair went to different readers. Each reader was an agent
from the same model family. Shared errors are possible. There were no human
judgments.

| Rule    | Wrote /96 | Formed | Accepted | Strict | Strict and matched singly | Of these, rejected when crossed |
| ------- | --------: | -----: | -------: | -----: | ------------------------: | ------------------------------: |
| Inside  |        94 |     80 |       14 |     11 |                         6 |                               3 |
| Base    |        94 |     88 |       24 |     18 |                         7 |                               4 |
| Direct  |        94 |     80 |       10 |      7 |                         5 |                               2 |
| Near    |        96 |     85 |       13 |     10 |                         5 |                               3 |
| Shifted |        95 |     73 |        4 |      3 |                         1 |                               1 |
| Period  |        94 |     74 |       10 |      6 |                         2 |                               1 |
| Early   |        96 |     70 |        7 |      5 |                         5 |                               5 |

The strongest evidence in favor of checking whether the interval can widen comes
from Direct. The two versions differed on 55 of 94 answers. Inside gained four
strict approvals and lost none. Even so, **every strict success of Inside was
already a strict success of Base**. Seven other strict successes of Base were
lost. Checking the distance from the final prompt word gained one strict
approval over Near and lost none on their shared attempts. The difference from
Shifted is larger, nine gains and one loss. These counts reuse prompts, passages
and readers. Only a few judgments account for the differences, so their size on
other stories is uncertain.

### Can readers recover the opening from a single ending?

For each rule, set aside pairs with a missing answer, identical answers or
either changed Mass in either ending. For the rest show **one** ending with both
openings. Two other readers see opposite opening orders. A specific clue is
sufficient for choosing, even in a broken sentence. Require agreement, counting
abstentions and disagreements as unclear. Readers agreed on 240/254 distinct
questions. In the last column of the preceding table both fresh sentence readers
also rejected the same ending attached to the other opening.

| Rule    | Missing pairs | Identical | Literal | Eligible pairs | Single correct / wrong / unclear | Both assigned | Both assigned and accepted | Both assigned and strict |
| ------- | ------------: | --------: | ------: | -------------: | -------------------------------- | ------------: | -------------------------: | -----------------------: |
| Inside  |             1 |        28 |       0 |             19 | 15 / 3 / 20                      |             3 |                          0 |                        0 |
| Base    |             1 |        28 |       0 |             19 | 15 / 2 / 21                      |             3 |                          1 |                        0 |
| Direct  |             1 |        28 |       0 |             19 | 15 / 3 / 20                      |             3 |                          0 |                        0 |
| Near    |             0 |        31 |       0 |             17 | 15 / 4 / 15                      |             3 |                          0 |                        0 |
| Shifted |             1 |        28 |       0 |             19 | 3 / 7 / 28                       |             0 |                          0 |                        0 |
| Period  |             1 |        30 |       0 |             17 | 12 / 4 / 18                      |             2 |                          0 |                        0 |
| Early   |             0 |        11 |       2 |             35 | 45 / 3 / 22                      |            16 |                          2 |                        1 |

Count the last three columns against **all 48 pairs**. For Inside, 94 of 96
openings offered the changed word as a possible earlier origin. It supplied the
winning evidence only 26 times. **All 15 correct individual assignments** were
in this group, including all six that also passed strict reading. One of the six
came from the everyday panel and five from the storybook panel. The missing pair
had 2,939 candidate short endings on each side and zero with the required
earlier positions for either `plumber` or `mailman`.

### The pair that survived

For “I slipped into the **garden** before breakfast to see if”, Early supplied
“**I could find a few wild flowers**.” Changing `garden` to `kitchen` gave “**I
approved of the cook and scullery maids**.” Each ending passed all four sentence
readers, identified its opening alone and failed both fresh readers with the
openings crossed.

| Earlier word | Paragraph continuing the prompt    | Paragraph near the earlier word                | Longest training run |
| ------------ | ---------------------------------- | ---------------------------------------------- | -------------------: |
| garden       | 9,595,841 · I could find **a few** | 22,727,459 · **a few** wild flowers            |                  5/7 |
| kitchen      | 10,900,197 · I approved **of the** | 6,336,182 · **of the** cook and scullery maids |                  6/8 |

One source already tells of looking for flowers in an orchard. This helps
explain the first success. The other opening source describes approval of
someone's manner. In the kitchen paragraph the writer is making inquiries. Early
joined two Collections in each case. It also produced 89 endings that failed at
least one of the first two sentence readers.

## What if the second book reprints the first?

**Exploratory follow-up.** On 61 of 94 answers the writer recorded the short
ending in another book. In sixteen of these cases the two books gave the very
same passage. For example, paragraphs 1,064,801 and 14,162,754 come from
different book IDs but give the same surrounding discussion of finding a den.
Four of the 94 pairs of earlier-word witnesses also shared a passage.

[Remove the doubling](repetition.py) in step 3 unless at least one other
occurrence of that entire ending and period lies outside a shared contiguous run
of 24 or more tokens aligned at its first word. Apply this to **every** ranked
short ending and search again. Keep all other evidence, including the
earlier-word counts. This checks the effect of a single use of repetition. The
corpus can still include other reprints and shorter overlaps.

Fifteen of the 94 answers changed, including four of the six previously strict
and correctly assigned ones. Without the doubling, the fox got the same dry path
as the lamb. Give the original and revised outputs together to new readers and
repeat all three tasks. They agreed on 109/109 first grades, 44/46 assignments
and 39/42 rechecks. The rows below use only these fresh readings.

| Rule                               | Accepted /96 | Strict | Strict and matched singly | Both assigned and strict /48 |
| ---------------------------------- | -----------: | -----: | ------------------------: | ---------------------------: |
| Inside again                       |           14 |      9 |                         5 |                            0 |
| Exclude reprints from the doubling |           12 |      8 |                         3 |                            0 |

On the strict single-ending comparison the revised rule lost three and gained
one. Even on unchanged text the strict count varied between readings. The data
leave little basis for preferring an elaborate ranking of positions over simpler
evidence of nearby words.

## Reproduce the study

Use Python 3.12 or later. The small tests need no downloads. For generation
[prepare PG-19](../corpus/README.md) and
[build its index](../completion/README.md) if needed. All commands start at the
repository root.

```sh
python3 -m unittest ai.training.insertion.test_insertion
sha256sum -c ai/training/insertion/freeze.sha256
python3 -m ai.training.insertion.run 'When the manager handed me the key I knew it was time to'
python3 -m ai.training.insertion.study test
python3 -m ai.training.insertion.audit
python3 -m ai.training.insertion.report --examples
python3 -m ai.training.insertion.trace --pair 26
python3 -m ai.training.insertion.trace --pair 15 --method early
python3 -m ai.training.insertion.repetition
python3 -m ai.training.insertion.repetition --report
python3 -m ai.training.insertion.report --again
```

For a four-process run of `study test` or `repetition`, run the command four
times with `--part 0 --step 4` through `--part 3 --step 4`, then wait for all
four to finish. The study leaves positions and counts for each prompt in
`tmp/symbols/insertion/test/`. A second full run reproduced all 96 files byte
for byte. In opening order their concatenated SHA-256 is
`8d8c61b5e32e578ddfb261737f80fedbe5853a7b0581cc731dbce0c93fdbef48`. The
[trace](trace.py) takes a zero-based pair number or an arbitrary `--prompt`.
Paragraph numbers and token positions are zero-based.

[Recreate the displays](blind.py) with
`python3 -m ai.training.insertion.blind whole match strict` and add `--again`
for the follow-up. The reports check every display ID against the saved
[whole-sentence](whole.tsv), [assignment](match.tsv) and [strict](strict.tsv)
readings or their `again-` counterparts. The `--collect` option is only for
saving new readings. For that purpose collect `whole` before preparing `strict`.
The [reader instructions](reading.md) describe the exact labels.
