# When does an earlier expression belong in the continuation?

[Prose study](../README.md) · [Original decision](plan.md) ·
[Variation and boundaries](support/plan.md) ·
[When to keep a word](fixed/plan.md)

**An observed repetition is a poor reason on its own to move a new spelling into
the same place.** The conclusion changes if different spellings in different
articles already make the same move, or if the surrounding positions match up to
an edge. The rules were chosen using development. The reserved run uses the
[same openings](../files.md) and literal comparison for each rule.

## The proposed move

An article has already mentioned X. Its visible ending C also occurs in a
training paragraph. There, Y appears once before C and again soon after. Choose
words on the two sides of X and use their signed positions to locate Y. When
they agree, the earlier X might occupy the second position of Y too. Several
contributors can vote for the same positions even if they disagree on the
spelling of Y. The writer supplies X from the opening after voting. X and Y may
have different widths.

The [original rule](plan.md) allowed a change wherever that proposal won. The
[follow-up](support/plan.md) accepts it under either condition.

- In distinct articles, **different expressions make the same return**. Each
  maps the same complete X to the same later position. The other words of the
  two replies may differ.
- The winning alignment around X is continuous to both Start and C. When the
  widths agree, continuity to just one of these boundaries suffices.

Both are experimental ways of distinguishing a position seen once from the range
of positions a Collection can occupy. They require no grammatical categories or
list of names.

## Does the move help?

A correct answer needs all six actual positions. The comparison, One, uses the
longest matched ending with at least one training occurrence. In each row the
writer keeps One whenever the corresponding rule offers no change.

| Split and rule                                                      | Exact sixes |  Gains | Losses | Net change |
| ------------------------------------------------------------------- | ----------: | -----: | -----: | ---------: |
| [Development unrestricted](tables/dev.primary.broad.tsv)            |   1,882,624 | 13,672 | 20,424 |     −6,752 |
| [Development with either check](support/tables/dev.whole.broad.tsv) |   1,897,497 | 10,141 |  2,020 |     +8,121 |
| [Reserved unrestricted](tables/test.primary.broad.tsv)              |   1,925,637 | 13,456 | 21,083 |     −7,627 |
| [Reserved with either check](support/tables/test.whole.broad.tsv)   |   1,940,763 |  9,932 |  2,433 |     +7,499 |

One recovered 1,889,376 of 31,573,483 on development and 1,933,264 of 31,567,164
on reserved articles. The gain on the latter is **0.024 percentage points**. Its
size is easiest to understand by looking at where the intervention applies. Of
88,917 six-position opportunities passing a check, 87,703 replies changed. Exact
matches went from 3,014 to 10,513. There were 2,439 articles with a net gain and
469 with a net loss. Excluding the ten most favorable articles left a gain of
7,083.

[The first position](support/tables/test.column.broad.tsv) is a separate choice.
Counting columns instead of whole replies raised it from 10,983,228 to
10,990,235 of 34,462,828 possible starts including End. In contrast,
[a different source requirement](tables/test.three.all.marked.broad.tsv) that
seeks three training articles for C and allows unrestricted transfers lost
11,585 sixes relative to One. More witnesses to C need not agree on what to put
after it.

**The source of the unrestricted loss matters.** Removing paragraphs that
occurred whole in training or contained a training run of 32 positions left
29,257,430 eligible reserved openings. On those, unrestricted transfers actually
gained 675 sixes (9,960 gains and 9,285 losses). They lost 8,302 net on the
excluded openings, where an exact match can already be very good. The selective
rule gained 6,512 on the remaining openings and 987 on those excluded. The
development partition shows the same change of sign. This screen uses the full
paragraph for analysis only. A writer cannot know whether its unfinished
paragraph will pass it.

## Why checking both places matters

The [reserved comparisons](support/tables/test.whole.effects.tsv) distinguish
the two reasons a reply could qualify. The rows here are disjoint.

| Evidence                     | Six positions available | Gains | Losses |
| ---------------------------- | ----------------------: | ----: | -----: |
| Variable returns alone       |                  39,748 | 2,181 |    235 |
| Matching to a boundary alone |                  34,562 | 3,385 |  2,073 |
| Both                         |                  14,607 | 4,366 |    125 |

The effect survives three ways of narrowing the question.

- **One change per article.** Use the first change without consulting the
  author. Of 24,096 with six positions left, 1,670 gained and 288 lost.
- **Limit long copies.** Exclude paragraphs seen whole or with 32 positions
  together in training. The net gain is 6,512. The writer also recovered 4,776
  of 57,816 selected sixes with this exclusion and the author's six absent from
  training. The words could still occur earlier in the article.
- **Match the amount of evidence.** Look within votes for the very same complete
  marked reply across articles. Match 691 pairs on literal width, number of
  sites, articles, votes, tie status, sizes, placement, edges and agreement with
  the literal source. Do this before checking how much text remains, with no
  article reused. Varied spellings had 90 gains and two losses in 658
  six-position cases. The same spelling repeated had 16 gains and 32 losses in
  641 cases. This is an observational contrast. The two groups can still differ
  in what kinds of words they contain.

## What if the original spelling belongs to the phrase?

In a [pilot error](fixed/plan.md), the writer carried `North Carolina` forward
to give `Army of Northern North Carolina`. The phrase `Army of Northern` can
predict the following name even when it has never appeared earlier in that
paragraph. To test this, keep the original name if a majority of other articles
with the same preceding three positions go on to use it, more than use the
proposed substitute, and at least three do so without having used the original
name earlier in that paragraph.

This separate check starts from **unrestricted** returns. On
[development](fixed/tables/dev.whole.effects.tsv) it corrected 1,453 sixes and
damaged 142. On [reserved articles](fixed/tables/test.whole.effects.tsv) it
changed 16,889 answers and gained 1,403 sixes against 101 losses. It still
[lost 6,325](fixed/tables/test.whole.broad.tsv) compared with One. Evidence that
a word belongs to its local surroundings can catch mistakes. The test of whether
a move was justified in the first place helped much more.

## Reproduce

Follow the [shared file setup](../files.md) and
[literal commands](../literal/reproduce.md). The
[overlap search](../overlap/README.md) is needed for measurement. Run the index
once per training corpus. The stages write to `tmp/symbols/prose/returns/`. The
original and follow-up rules both use the same independent source rows.

```bash
set -e
p=ai.training.prose.returns
python3 -m "$p.run" index
for s in dev test
do
    for kind in one three
    do
        for step in find vote
        do
            python3 -m "$p.run" "$step" --split "$s" --kind "$kind"
        done
        python3 -m "$p.report" emit --split "$s" --kind "$kind"
    done
    python3 -m "$p.support.run" "$s"
    for kind in one three
    do
        python3 -m "$p.report" measure --split "$s" --kind "$kind"
    done
    python3 -m "$p.support.report" "$s"
    python3 -m "$p.fixed.batch" "$s"
    python3 -m "$p.fixed.run" "$s" --verify 503
    python3 -m "$p.fixed.report" "$s"
done
```

The `broad` tables use all openings and several overlapping subsets. `details`
and `effects` describe the proposed changes. The report checks the winners and
denominators with a second counting procedure. On the reserved partition the
direct check of the separate fixed-spelling rule examined 1,206 whole and 1,234
column decisions against the batch search.
[Independent checks](checks/README.md) and [shorter origins](shorter/README.md)
are separate studies with their own coverage.
