# Development observations

These observations informed the study. The [registered questions](plan.md)
distinguish the primary checks from the additional comparisons. All counts below
use the full training tables. The
[lead tables](results/dev/leads/comparisons.tsv) and
[matched paragraph tables](results/dev/pairs/comparisons.tsv) overlap.

## A more demanding copying comparison

The training counts explain why a space deserves its own control. Suppose the
visible word ends before the old spelling does. We counted the next token on the
first such occurrence of each remaining suffix per page. Three of the seven most
widely supported suffix responses from `train/spaces.tsv` were

| Remaining suffix | Next token | Supporting pages | Pages with this suffix |
| ---------------- | ---------- | ---------------: | ---------------------: |
| `'s`             | `'`        |          657,003 |                672,916 |
| `-based`         | `-`        |           33,664 |                 37,075 |
| `n't`            | `not`      |            8,942 |                  9,175 |

The first two can be effects of tokenization. In the third, an older `isn't` and
a supplied `is` followed by a space make `not` a candidate even when the rest of
the sentence has never been seen. The test gives the writer no list of such
forms.

In the internal pilot, copying from the longest agreement often gave no reply
just after a change. Continuing after the corresponding old token filled many of
those holes. A separate simple rule was also strong. If the newly completed word
was a shorter prefix of the old one, and a nonletter followed it in the old
spelling, write that nonletter separately and then write the remainder. Both
decisions, and realignment after first-character changes with at least two
unchanged trailing characters, are in the control.

The table counts **all** positions, including positions before End, on
[62,713 leads](results/dev/leads/unconditional.tsv) and
[319,580 matched paragraphs](results/dev/pairs/unconditional.tsv).

| Cumulative decision                         | Leads, out of 3,356,157 | Matched, out of 24,242,638 |
| ------------------------------------------- | ----------------------: | -------------------------: |
| Strong copying control                      |               2,904,444 |                 23,434,377 |
| Use learned evidence at a new space         |               2,904,678 |                 23,435,531 |
| Also transfer to a following initial        |               2,904,877 |                 23,436,436 |
| Also repeat tightly matched earlier changes |               2,904,899 |                 23,436,797 |

The final writer gained 555 and lost 100 lead answers. It improved 486 pages and
hurt 83. Its exact six-token lead answers increased by 234 among 2,979,928
positions with six real tokens left.

### Where the effect stopped

- In the 101 lead opportunities with a later revision date before October 2023,
  the learned split gained 93 and lost none against skipping the suffix. Against
  the nonletter control it gained two and lost one. A large gain is possible
  even with little reason to expect fresh edits.
- Of 4,141 shorter words in leads, 2,837 can be reconstructed by simply
  concatenating the new tokens. On those, using the learned first response
  instead of the nonletter control gained 26 answers and lost 30. On the other
  1,304, it gained 247 and lost 9. The distinction is retrospective.
- Once a predicted token occupies the first part of the old suffix, copying the
  rest was much safer than asking again. Reapplying the rule gained no exact
  six-token continuations and lost 183 on leads. On matched paragraphs the
  corresponding counts were 1 and 701.
- When a previous spelling movement was applicable, repeating it everywhere lost
  16,822 correct lead answers and gained 144. Requiring five matching positions
  gained 52 and lost 30. Of its net gain of 22, only two came from applying the
  change to a _different_ spelling.
- At a possible join, a benchmark that attached the next word after a typed
  nonletter was difficult to beat. The learned rule gained 10 lead answers and
  lost 20 against it.

## Two sizes of movement

For two consecutive old letters, assign each the sign determined by its relative
frequency at Start. In the [training counts](results/letters/initials.tsv), only
two consecutive positive signs supported a majority for a second exchange. That
decision was the same whether learned between words or inside a word. It
therefore makes identical predictions in the two training directions on these
tasks.

On 2,108 lead prompts within a word where another discovered pair followed a
visible exchange, both policies gave 1,666 exact tokens. Against changing just
the displayed character they gained 32 and lost one. At 1,609 openings after a
complete word with an initial exchange, transferring by signs alone gained 187
and lost 128 compared to simply following the old passage. Replacing the sign by
relative rarity tied it on next tokens. Letting observations of the particular
second word or word pair refine the decision gave 217 gains and 34 losses.
Reapplying the refined decision across successive words added 16 exact six-token
responses and lost three.

## Typed continuations and masked links

In 34,496 lead prompts with letters still hidden, the proposed answer recovered
11,785 whole tokens, gaining 180 and losing 128 against the strong benchmark.
Only 294 targets were absent both from training and from the available local
text. Those included 21 successes for the proposed answer and five for the
control.

A separate comparison uses just the supplied prefix, the most frequent matching
training word and a character relationship to decide whether to reuse the old
suffix. When each glyph's direct evidence was withheld, asking for the only
unresolved position gained 913 and lost 39 compared with all same-position
votes. This is a comparison of two restricted character methods. Their absolute
scores are lower than the writer with access to whole-word exchanges.

Under the original quarter partition, the U ↔ u discovery at 1/32 enabled Q ↔ q.
That later link gave
[three extra lead completions](results/dev/leads/scales.late.tsv), with very
little evidence for estimating the size of the effect. Across the
[16 additional masks](results/dev/leads/stability.tsv), later passes improved
the count of recovered lead words under 15 of 16 assignments at each of 1/128
and 1/32. At full size, permitting
[another association](results/dev/leads/conflicts.tsv) improved every
assignment. The same underlying prompts recur across assignments.
