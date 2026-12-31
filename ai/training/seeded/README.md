# Does a small starting dictionary help?

Try assigning `flitting` and `uninteresting` to `strictly ___` and
`sparrows ___`. All four possible adjacencies are absent from our PG-19 training
sample. Aligning on 512 common Masses, then on the Mobility of the words that
followed `strictly` and `sparrows`, recovers **strictly uninteresting** and
**sparrows flitting**. Reversing direction, shifting the origins or retaining
just the number of observed positions gives the reverse assignment. This example
comes from one of 21,755 paired assignments. The procedure earned **80.98%**
with no supplied spellings or Meaning links in training.

It also gave `weary chair` and `electric circle`, swapping the two continuations
of `weary circle` and `electric chair`. All three controls got that one right.

[Alignment by Meaning](../../symbols.md#alignment-by-meaning) suggests starting
from some known relationships. Do those help? We gave the system a small list of
intended Meaning pairs. This changes the role of the
[handwritten probes](../meaning/README.md) from evaluation to **input**. The
tests use positions found in held-out English. For a recursive procedure that
discovers its own links, see [reciprocity](../reciprocity/README.md).

- At an origin on the list, the supplied partner usually beat the crossed
  partners. The [stronger comparison](#does-the-origin-need-a-partner) used the
  origin's own followers. On the same 2,440 PG-19 assignments this raised credit
  from 57.68% to 77.87% without adding partner links.
- At an origin **outside** the list, the supplied pairings added little.
  Matching positions by exact Mass already allowed useful transfer.
- Choosing between supplied words and discovering a new word for a position are
  different problems. The [last test](#choosing-without-supplied-answers)
  removes the two answers.

## One new position, twice

Use only paragraph rows from the [shared corpora](../corpus/README.md). PG-19
uses the first 100,000,002 training tokens, stopping at a paragraph boundary and
testing on the [59 screened books](../corpus/overlap.md). WikiText uses its full
99,203,929 training tokens and test articles separately. Fold case, keep
punctuation and count no positions across paragraph boundaries.

Take two distinct pairs `p x` and `q y` found in the same held-out document.
Supply the origins `p` and `q` to the voter and offer the words `x` and `y`
alphabetically. Which word should follow which origin? Require **four distinct
Masses and zero observations** of any of `p x`, `p y`, `q x` and `q y` in
training. Thus raw +1 positions give a tie. The test asks whether an alignment
suggests which new positions were actually used. More than one assignment can
make sense.

The [first list](../meaning/probes.txt) consists of 128 quartets, covering 461
distinct words. Call these words seeds. All other words used as origins, answers
or witnesses must be alphabetic and have 128 through 8,191 training occurrences.
Both answers must be outside the seed list and in the same frequency band,
128–255, 256–511 and so on. In the first experiment both origins are seeds. In
the second neither is.

Keep the first occurrence of each distinct eligible pair, including its document
ID. Group by document, task and answer count band, in order of first occurrence.
Shuffle a list of **indices** within each group with one Python `Random(0)`
stream. Take the first two indices together, then the next two and so on.
Discard an unmatched last index. If a draw fails the four-word or novelty
requirements above, discard both entries. The shuffle reads no spellings, and
rejected draws never trigger replacements.

The answers enter eligibility checks. The voter sees only training evidence, two
origins and the two alphabetized alternatives. Each original pair enters at most
once. Each correctly restored order gets one point, a tie half a point and a
reversal zero. The comparisons reuse words, positions and documents.

### Checking for a shortcut

An earlier version sorted pairs by the SHA-256 of their two words joined by a
space. It paired the highest remaining number with the lowest compatible one.
This disclosed information about the answer. Write `h(p x)` for that number.
Without reading any training text, prefer the assignment with the greater
`h(p x) − h(q y)`. On the old 23,496 PG-19 assignments using frequent origins,
that earned **83.64%**. Comparing absolute differences earned **66.73%** even
without the order of the origins.

On the new 21,755 assignments those checks earn **49.59%** and **50.53%**. On
the corresponding 1,368 WikiText assignments they earn 50.22% and 49.71%. On
PG-19 with the first list they earn 49.06% and 48.36% at supplied origins,
50.18% and 50.07% outside the list.

The position rule with frequent origins never used the hash values. Its PG-19
credit went from 81.58% to 80.98%. We changed both the draw and whether a
rejected entry could find another partner, so the difference cannot be
attributed to either change alone. All paired results below use the revised
draws on the same underlying test texts. The open test never used this pairing.

## At a supplied origin

For each quartet `a b c d` the author associated `a` with `b` and `c` with `d`.
These can be two kinds of things, similar roles, near synonyms or two words at
the same end of a contrast. Treat the association as an experimental license to
align on the pair. It carries no guarantee of interchangeability. All
comparisons preserve every endpoint once per quartet.

- **Meaning** uses the author's pairing. **Cross 1** pairs `a c` and `b d`.
  **Cross 2** pairs `a d` and `b c`. The crossed links can still be reasonable.
- **Mobility** picks the pairing maximizing the sum of two shared fractions.
  Each fraction is the intersection over union of the words' observed signed
  immediate positions relative to all adjacent Masses, including punctuation. An
  empty union scores zero. **Size** instead compares the smaller occurrence
  count divided by the larger. Ties use the lexicographically first sorted list
  of sorted pairs. Both controls know which four words to compare. Mobility
  chose the supplied pairing on 90 of 128 PG-19 quartets and 94 of 128 WikiText
  quartets.
- **Mirror** uses Meaning but looks one place before each partner.

At each origin give each alternative a point for having appeared immediately
after the partner of that origin. For a repeated seed, average over all quartets
containing it. Compare the totals of the two assignments.

Consider two questions from book `pg26183`. Training contains
`french patriotism` four times and `frequently available` once. These positions
give one vote each for `german patriotism` and `often available`. In another
question, two occurrences of `french promises` supply the only vote, favoring
`german promises`. The source reads `work promises` and `german chanced`.

| Corpus and list  | Trials | Meaning | Cross 1 | Cross 2 |   Size | Mobility | Mirror |
| ---------------- | -----: | ------: | ------: | ------: | -----: | -------: | -----: |
| PG-19            |  2,440 |  57.68% |  54.59% |  54.41% | 56.25% |   57.62% | 50.78% |
| WikiText         |     91 |  59.89% |  53.85% |  54.40% | 56.59% |   57.14% | 50.55% |
| PG-19, second    |    869 |  56.39% |  51.78% |  51.50% | 55.29% |   57.13% | 50.86% |
| WikiText, second |     18 |  52.78% |  63.89% |  58.33% | 69.44% |   61.11% | 47.22% |

On PG-19 with the first list, Meaning was right 554 times, wrong 179 times and
tied 1,707 times. Relative to averaging the two crossed pairings, it did better
in 39 books, worse in 16 and tied in three. One other book had no paired
questions. Omitting any one contributing book left an advantage of 3.02–3.76
percentage points over the crossed mean. Its margin against Mobility ranged from
−0.04 to +0.32 points under those same omissions.

The [second list](../meaning/replication.txt) has 64 quartets, 256 distinct
words and 19 intended pairs in common with the first list. It changes the
eligible questions as well as the links. Only five WikiText questions had a
strict Meaning preference with this list.

## Beyond the supplied words

Now remove every seed from the questions. Use the alignment in three steps.

1. For each remaining word `x`, record every seed seen one place before or after
   `x`, retaining direction. A seed that occurs in several quartets contributes
   a column for each. A column counts only once regardless of how often the word
   occupies that position.
2. For every distinct eligible word `z` ever observed at +1 from `p`, compare
   the position sets of `z` and `x`, then `z` and `y`, by the fraction of their
   union they share. Give one vote to the alternative with greater overlap. An
   empty union scores zero and a tie casts no vote.
3. Take the vote difference divided by the number of distinct witnesses, using
   zero if none. Repeat for `q`. Assign `x` to the origin with the greater net
   preference for `x`, and `y` to the other. A tie stays a tie.

Mass requires the same seed at the same signed position. The other pairings
allow either the same seed **or its partner**. This collapses each pair to one
column per direction. It changes the intersection and the union. For example, if
`a` and `b` are partners, `a z` and `b x` supply one common position for `z` and
`x`. With `p z` also observed, `z` can vote for the untested `p x`. The
[tiny test](test_run.py) constructs a question that starts tied and is resolved
this way.

| Corpus and list  | Trials |   Mass | Meaning | Cross 1 | Cross 2 |   Size | Mobility |
| ---------------- | -----: | -----: | ------: | ------: | ------: | -----: | -------: |
| PG-19            | 20,106 | 81.96% |  81.68% |  81.40% |  81.30% | 81.46% |   81.84% |
| WikiText         |  1,273 | 80.05% |  77.77% |  78.83% |  78.08% | 78.40% |   78.00% |
| PG-19, second    | 20,802 | 77.40% |  76.90% |  77.13% |  76.55% | 76.84% |   77.00% |
| WikiText, second |  1,334 | 71.89% |  71.78% |  71.66% |  72.45% | 72.26% |   71.63% |

On PG-19 with the first list, Mass gave 16,474 right, 3,624 wrong and eight
ties. Meaning did better than Mass in 22 books, worse in 31 and tied in six. Its
margin over the crossed mean was 0.33 percentage points on PG-19 and −0.69 on
WikiText. Book `pg45313` supplied 4,829 of the 20,106 assignments. Giving every
contributing book equal weight gives 82.46% for Mass and 82.23% for Meaning.
There is little evidence here that supplying the associations is necessary once
the literal positions can be used.

**The assignments did change.** Meaning turned 685 wrong answers into right ones
and 741 right answers into wrong ones. The
[single-link check](#one-link-can-change-the-answer) shows one of each.

We can require the compared origin to change to its partner at every comparison.
Swap each seed column with its partner's column on the candidate side only. This
preserves every row size and drops automatic credit for the same spelling. On
the first PG-19 list, Meaning now achieved 79.12%, the two crossings 76.83% and
75.65%, and Mobility 79.14%. On WikiText these were 74.90%, 70.19%, 69.68% and
75.49%. The identity of the partner matters more when literal agreement is
withheld.

## One link can change the answer

In book `pg45313`, assign `spontaneously` and `lactic` to `remedied ___` and
`develops ___`. Neither alternative followed either origin in training.

1. Training did contain `remedied travellers`, so `travellers` gets a vote at
   `remedied`. Only two eligible words had followed this origin.
2. `travellers` shared 1/63 of its combined positions with `spontaneously` and
   1/51 with `lactic`. It favored `lactic`.
3. Training also contained `give travellers` and `offer spontaneously`. Supply
   just the link `give` with `offer`. The first fraction becomes 2/62 (1/31) and
   the second stays at 1/51. The witness now favors `spontaneously`.

| Links                     | Preference for `spontaneously` after `remedied` | After `develops` | Assignment to `remedied` |
| ------------------------- | ----------------------------------------------: | ---------------: | ------------------------ |
| None                      |                                            −1/2 |             0/14 | lactic                   |
| Only give and offer       |                                             1/2 |             0/14 | spontaneously            |
| All except give and offer |                                            −1/2 |            −1/14 | lactic                   |
| All                       |                                             1/2 |            −1/14 | spontaneously            |

This restores `remedied spontaneously` and `develops lactic`. The latter comes
from `develops lactic acid`. A correct assignment need not mean the witness was
a good paraphrase for either alternative.

One link can help and hurt. In the same book, linking `frequently` and `often`
alone restores `inclination grows` and `nutrition embrace`. The preference for
`grows` over `embrace` after `inclination` stays at 17/29. After `nutrition` it
drops from 12/14 to 8/14 because `determine` and `implied` change their votes.

In book `pg3247`, that same link spoils `cameron gaily` and
`trappings fluttering`. The witness `arousing` after `trappings` originally
shared no positions with `gaily` and 1/52 with `fluttering`. Training included
`frequently arousing` and `often gaily`. This gives `gaily` 1/28 after linking,
enough to take the vote. A second witness, `corresponded`, also switches.

These are selected examples. After scoring the first PG-19 list, we inspected
the 100 strict reversals with the fewest total witnesses at the two origins. We
tried each link alone and with just that link omitted. This explains particular
decisions. It gives no estimate of the effect of adding a link to a new
question.

## What is doing the work?

For the unseeded questions, **Mirror** reverses directions on the answer side
only. **Shift** shifts the ordered origin list by half its length on that side,
retaining direction. **Widths** keeps only the number of positions occupied on
each side. Its intersection for each direction is the smaller of the two counts
and its union the larger, summing both directions before division.

As a further control, replace the entire list with the 512 most frequent
alphabetic training words, resolving ties alphabetically. Use no probes or links
in this run. The inventory changes, so this produces new questions. On PG-19 the
512 frequent words gave 17,575 right, 4,094 wrong and 86 ties.

| Origins    | Corpus   | Trials |   Mass | Mirror |  Shift | Widths |
| ---------- | -------- | -----: | -----: | -----: | -----: | -----: |
| First list | PG-19    | 20,106 | 81.96% | 52.49% | 53.17% | 60.41% |
| First list | WikiText |  1,273 | 80.05% | 43.64% | 54.56% | 58.37% |
| Frequent   | PG-19    | 21,755 | 80.98% | 42.10% | 54.08% | 60.37% |
| Frequent   | WikiText |  1,368 | 78.00% | 41.30% | 48.54% | 55.48% |

Requiring both proposed answers to have the same width bands on each side kept
1,633 first-list PG-19 questions. Bands are zero, one, two to three, four to
seven and so on. Mass scored 81.02% and Widths 54.44%. The frequent-word check
retained 7,111 questions and gave 79.60% versus 56.97%. Even when the amounts of
evidence were similar, which Masses occupied which positions mattered. These
choices can distinguish very different grammatical roles, as in the opening
example. Restoring an order does not establish that the words in it have any
particular Meaning.

### How many origins are needed?

Keep exactly the same questions and witnesses from the frequent-word run. In a
further check let the comparison use only the first or last few of the 512
origins in descending frequency order. Both signs remain available for each
retained origin.

| Columns retained | PG-19 / 21,755 | WikiText / 1,368 |
| ---------------- | -------------: | ---------------: |
| First 1          |         58.07% |           57.89% |
| Last 1           |         53.11% |           54.93% |
| First 8          |         70.07% |           68.27% |
| Last 8           |         59.61% |           61.59% |
| First 64         |         77.70% |           75.66% |
| Last 64          |         74.82% |           75.15% |
| All 512          |         80.98% |           78.00% |

The most frequent word in each corpus is `the`. With this origin alone, each
word's row records whether it appeared immediately before or after `the`. On
PG-19 that suffices for 6,000 correct and 2,490 incorrect assignments, with
13,265 ties. Adding seven more origins, `of`, `and`, `to`, `a`, `in`, `that` and
`was`, cuts the ties to 1,419. The opening example ties with `the` alone,
reverses with the first eight origins and succeeds with the first 64. The method
still uses the entire inventory of eligible observed followers of each prefix,
even in the one-origin trial.

Could the remaining origins help when the first eight fail to distinguish the
answers at all? In a further check, keep only questions where the two answers
have identical signed positions around those eight words. Every vote using just
those positions must tie. On the 1,293 remaining PG-19 questions, using the
first 64 gave 71.81% and all 512 gave 76.88%. Widths alone gave 61.14%. On the
50 WikiText questions, both 64 and 512 gave 74%, compared with 44% for Widths.

### How much does the draw matter?

Repeat the first-list and frequent-word runs with shuffle seeds 0 through 9.
Keep the original voters fixed. These ranges include the default draw. They
describe sensitivity to matching the same source material ten ways.

| Comparison                                          |          PG-19 |        WikiText |
| --------------------------------------------------- | -------------: | --------------: |
| Mass with 512 frequent origins                      |   80.78–81.59% |    78.00–80.51% |
| At supplied origins, Meaning minus the crossed mean | +3.06 to +4.88 | +2.53 to +10.06 |
| At supplied origins, Meaning minus Mobility         | −0.37 to +0.35 |  +2.25 to +6.25 |
| Outside the list, Meaning minus Mass                | −0.40 to +0.10 |  −2.28 to −0.43 |

Differences are in percentage points. Both hash checks on the frequent-origin
runs stayed between 49.59% and 50.64% on PG-19 and between 46.37% and 53.19% on
WikiText. The direct comparison to Mobility looks better for Meaning on
WikiText, where each draw has only 80–93 direct assignments.

## Does the origin need a partner?

The first two experiments changed both the questions and the method. In a
follow-up we returned to the **same supplied origins** in the first-list test.
Instead of checking only the words after an origin's partner, let every eligible
word already seen after that origin vote by its Mobility, as in
[the second experiment](#beyond-the-supplied-words). This works even when the
origin itself is a seed. Neither candidate is among its witnesses because both
placements are new.

| Corpus   | Trials | Direct partner |   Mass | Meaning | Cross 1 | Cross 2 | Mobility |
| -------- | -----: | -------------: | -----: | ------: | ------: | ------: | -------: |
| PG-19    |  2,440 |         57.68% | 77.87% |  78.28% |  76.68% |  77.66% |   76.93% |
| WikiText |     91 |         59.89% | 74.73% |  81.32% |  74.73% |  74.73% |   76.92% |

On PG-19 the comparison using the origin's own followers resolved every
question. It got 1,900 right without pairing any seeds and 1,910 with the
supplied pairings. Most of the improvement over the direct test was available
from the positions of those followers. On WikiText adding links moved the total
from 68 to 74 right, on a much smaller set.

### What if both words appeared in the same paragraph?

Even when `p x` has never occurred, `p` and `x` can occur far apart. Count the
training paragraphs containing both words, in either order and at any distance.
Count each paragraph once. For each proposed assignment take the sum of its two
counts, or add one to each count and take their product. The extra one lets
evidence for one pair count when the other has no observations. Neither
comparison uses signed positions. The last column uses the origin's followers
with literal Mass alignment. Supplied and Outside use the first list. Frequent
uses the 512 common words as reference points.

| Origins  | Corpus   | Trials |    Sum | Product |   Mass |
| -------- | -------- | -----: | -----: | ------: | -----: |
| Supplied | PG-19    |  2,440 | 61.25% |  64.41% | 77.87% |
| Outside  | PG-19    | 20,106 | 63.62% |  64.75% | 81.96% |
| Frequent | PG-19    | 21,755 | 63.73% |  65.00% | 80.98% |
| Supplied | WikiText |     91 | 52.20% |  58.24% | 74.73% |
| Outside  | WikiText |  1,273 | 60.41% |  60.96% | 80.05% |
| Frequent | WikiText |  1,368 | 60.49% |  63.01% | 78.00% |

Both paragraph rules beat the direct Meaning rule on supplied PG-19 origins. Yet
among the frequent-origin questions, there were 392 for which **none** of the
four proposed pairs shared even a paragraph in the PG-19 sample. Mass earned
81.12% there. WikiText had only 26 such questions, with 84.62% credit. The
paragraph rules necessarily tied throughout these subsets.

### How new are the placements?

Keep the original PG-19 decisions fixed. Screen the four proposed adjacencies
against all 2,379,580,332 PG-19 training tokens. Among the 21,755
frequent-origin assignments only 2,253 passed this stricter requirement. The
original Mass rule earned 76.54% on those and the paragraph product earned
57.12%. The opening example drops out because `sparrows flitting` appeared
later. This screen uses later training books only to restrict the questions. It
measures no effect of retraining.

Require both restrictions together. **All four adjacencies must be absent across
2.38 billion training tokens, and no proposed pair can have shared a paragraph
in the original 100 million.** This left 159 frequent-origin questions in 38
books. Mass got 132 right, 25 wrong and two tied, for 83.65% credit. The largest
contributor supplied 27. Giving books equal weight gave 79.92%.

In this subset, the rule restored `tradesmen snoring` and `lean boatmen` in book
`pg10321`, but gave `rattling corridors` and `unfriendly weights` in place of
`rattling weights` and `unfriendly corridors` in the same book. It also restored
`relatively palatable` and `busily trotting` in `pg47581`.

The small subsets depend on the inventory and draw. With the first list, 2,165
questions outside the supplied words passed the full adjacency screen. Mass
earned 75.52% and Meaning 75.45%. Only 166 passed both screens, giving 72.89%
and 71.08% respectively.

## Choosing without supplied answers

After the assignment test, we asked for a **new** follower of a given word. Use
the first list again. Take the 256 most frequent eligible nonseed training
words, resolving ties alphabetically. Each is a one-word prefix `p`. Offer every
other eligible nonseed word `x` except those already observed at +1 from `p`. No
test question supplies a candidate list, a second prefix or a right boundary.
The inventory before exclusions has 21,960 words on PG-19 and 25,776 on
WikiText.

For each candidate, sum the sizes of the intersections of its position set with
the position sets of all the eligible observed followers of `p`. Divide by the
sum of the sizes of the corresponding unions. This replaces the vote between two
supplied answers with a single ranking. Require positive support. Take one
answer or five, splitting credit equally at a tied cutoff. For comparison, also
take the most frequent eligible new followers, using their total training
counts.

The test deliberately selects positions by the answer's novelty. In PG-19,
73,514 positions followed these prefixes, 9,766 contained a different eligible
word and 2,917 contained an eligible word unseen at that position. There were
2,531 distinct new pairs. The corresponding WikiText counts were 4,277, 749, 177
and 167. These are narrow subsets. The experiment gives no general next-word
accuracy for prose.

The first two numeric columns give expected **counts** of exact answers. After
seeing how low those counts were, we kept every score and supplied one competing
word. Average over every eligible alternative in the true word's training count
band, excluding the answer itself. A tie gets half credit, including when
neither word had support. The other word need not be plausible. This directly
measures how much easier the same ranking problem becomes with just two choices
under that sampling rule.

| Rule      | PG-19 first / 2,917 | PG-19 top five / 2,917 | Against one |
| --------- | ------------------: | ---------------------: | ----------: |
| Frequency |                   1 |                      4 |      54.79% |
| Mass      |                   3 |                     10 |      71.86% |
| Meaning   |                   0 |                     17 |      71.80% |
| Cross 1   |                   3 |                     17 |      71.63% |
| Cross 2   |                   5 |                      8 |      71.57% |
| Mobility  |                   0 |                     13 |      71.59% |

Mass recovered `soft spots`, `floor bore` and `journey presented`. With the
supplied pairings, the first choices after those prefixes were `image`, `shows`
and `gets` respectively. Six of the 17 Meaning top-five hits were
`process begins` in a single book. Counting distinct new pairs once leaves eight
top-five Mass hits and ten Meaning hits. The crossed controls got ten and six,
respectively.

On the 177 WikiText positions every first choice missed. Meaning and Mobility
each got one top-five hit. The other rules had none. Against one alternative the
same scores gave 72.94% for Mass, 71.94% for Meaning and 57.16% for frequency.

The large gap between the one-competitor result and the first-choice result
concerns exactly the same scores on exactly the same positions. Identifying
which of two words has more suitable Mobility can be useful without determining
which of thousands to write.

The one competitor also came from the answer's count band.
[Holding the pool fixed](choices.md) lets us vary just the number offered.
Drawing from all eligible PG-19 words gave Mass 77.04% with two choices, 26.43%
with twenty and 1.61% with a thousand. Even when given the count band and asked
to search only there, the first choice recovered 10 of 2,917.

## Reproduce

Prepare [PG-19 and WikiText](../corpus/README.md), then run from the repository
root with Python 3.12 or newer. The tests need no corpus.

```sh
python3 -m unittest ai.training.seeded.test_run
for corpus in pg19 wiki; do
    python3 -m ai.training.seeded.run "$corpus" test
    python3 -m ai.training.seeded.run "$corpus" test --replication
    python3 -m ai.training.seeded.run "$corpus" test --frequent
    python3 -m ai.training.seeded.follow "$corpus" test
done
python3 -m ai.training.seeded.controls wiki test
python3 -m ai.training.seeded.controls pg19 test --full
python3 -m ai.training.seeded.follow pg19 test --prompt soft
python3 -m ai.training.seeded.witness pg19 \
    --show give offer remedied spontaneously develops lactic \
    --show frequently often inclination grows nutrition embrace \
    --show frequently often cameron gaily trappings fluttering
```

Use `dev` in place of `test` for development text. For the ranges, rerun each
assignment command except `--replication` with `--pair-seed 1` through
`--pair-seed 9` in addition to the default 0. The output includes both hash
checks for each set of questions. Add `--trace` to
[the assignment command](run.py) to print every question and decision. Each line
gives document, first prefix and answer, second prefix and answer, then results
in the order printed in the header. Positive means correct, negative means
reversed and zero indicates a tie. The summary gives right, wrong, tied and
credit, then the mean over contributing documents. The [open command](follow.py)
with `--trace` prints the rule, prefix, number of choices, credit and all
selected words alphabetically, including cutoff ties. The
[witness command](witness.py) takes a seed pair followed by `p x q y` and uses
only training evidence. It displays the vote fractions and which witnesses
change their preference when that pair alone is linked.

The [controls command](controls.py) repeats the default draw with the first list
and frequent origins. Drop `--full` to skip reading the remaining PG-19 training
books. Add `--trace` to see the paragraph counts for all four placements on each
question, whether all four adjacencies remained absent (`1` for yes, `0` for no,
`.` if unchecked) and the original Mass decision.

Signed positions, changes of origin and the three types of alignment come from
[Similarity from Symbols](../../symbols.md). The matchings, counts, voting rules
and study design are experimental. Development used the screened PG-19
development books. The width and shift checks were prompted by those results.
The frequent-word and open tests, repeated draws and stricter controls are
follow-ups on the same test texts.
