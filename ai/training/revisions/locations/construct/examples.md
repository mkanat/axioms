# Reconstructing words without a marked gap

These are short examples chosen after reading the development results. They
illustrate individual decisions in the [construction](README.md),
[training](observations/README.md) and [interval wording](text/README.md)
comparisons. The passages are from English Wikipedia contributors, with spelling
and punctuation as tokenized in the
[paired extractions](../../../corpus/revisions/README.md). Each link identifies
the exact later revision. The earlier release gives the page ID alone.

## Use new material without losing the subject

For [Zipaetis](https://en.wikipedia.org/w/index.php?oldid=1241927912), the
earlier lead names the subject and ends after `butterflies`. The later text adds
information about the range. Two separate omissions produce this prompt.

```text
is genus of satyrid butterflies found in southern Asia .
```

A greatest alignment supplies `Zipaetis` between Start and `is` and supplies `a`
between `is` and `genus`. It preserves every word about the range, recovering
the complete target. Of 71,258 eligible training paragraphs with `is a genus`,
70,251 kept it and one had the empty interval `is genus` instead. Rejecting
anything with even one observed contraction would remove `a` here. Requiring a
prior example of `Zipaetis is` at Start would lose the subject.

## Two readings of the same comma

In [Barton End](https://en.wikipedia.org/w/index.php?oldid=1312192127) the
earlier text used `village` and the visible prompt says `hamlet`. Keep that
change. The earlier ending has two commas and the prompt has just one.

```text
Earlier    Nailsworth , Gloucestershire , England .
Visible    Nailsworth , England
```

- Match the first comma and insert `Gloucestershire ,` after it.
- Match the second comma and insert `, Gloucestershire` before it.

Both alignments add the period. **Both restore the same three tokens when every
earlier interval must transfer.** The two correspondences differ, yet the
complete wording agrees. Requiring agreement separately at each gap inserts just
the period. This example prompted the
[comparison of whole intervals](text/plan.md).

## The opposite failure

An introduction to
[Mbasakana](https://en.wikipedia.org/w/index.php?oldid=1282793243) changes the
order of `Solomon Islands` and `Malaita Province`. The presentation hides `an`
between `is` and `island`. Both the first alignment and gap agreement recover
`an`. The first also transfers seven earlier tokens ending in
`Malaita Province`, which the visible text has already mentioned. Checking that
each inserted word maps back to its earlier donor allows that repetition.

The possible counts with every transfer required are eight and nine. The
possible counts with optional transfers are zero, one, seven, eight and nine.
Checking complete words between shared origins accepts `an` and leaves the
reordered material alone.

## An earlier word that should stay out

The introduction to
[Chang-hoon](https://en.wikipedia.org/w/index.php?oldid=1312032944) lost its
first word under the experimental omissions. The earlier extraction also had
`male` between `Korean` and `given`. The unassisted writer adds both words. On
**all 19** eligible training pages with that filled interval, the newer
extraction has `Korean given` with no `male` between. The training check
withdraws `male` and keeps `Chang-hoon`. Neither a copy of the visible text nor
a copy of the earlier introduction could give this answer.

## When other pages mislead

In
[Craighead Electric Cooperative](https://en.wikipedia.org/w/index.php?oldid=990845357)
the experiment removed three words in the course of one short phrase. The
earlier paragraph supplied each one. But the only eligible training page with
`owned electric company` had changed to `owned company`. The same rule that
helped above withheld `electric`, spoiling a complete reconstruction. In fact
the whole earlier paragraph matched the intact later extraction on this page.

## Replay

Rebuild the [construction outputs](reproduce.md) and
[training observations](observations/reproduce.md) on development first.
[The trace](trace.py) replays the original first-path and gap decisions, checks
each training query and shows the count of eligible training pages, retentions
and contractions. For a comparison of complete words use the
[standalone demonstration](README.md#construct-a-paragraph).

```sh
python3 -m ai.training.revisions.locations.construct.trace \
    36622110 12773142 22630238 39499028 2690528
```
