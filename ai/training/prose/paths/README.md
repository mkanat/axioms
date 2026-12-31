# When can a writer leave its first training passage?

A writer can vote again after every word and still be limited to copying one
passage. The key decision is **how much of the old alignment it keeps**.

[Similarity from Symbols](../../../symbols.md#using-sentence-matrixes-to-construct-sentences)
lets us place a Mass using its observed positions relative to other Masses, then
use the new Collection as the next origin. We studied one particular
restriction. Start with the longest ending of the visible paragraph found in
training. Require each addition to occur together with that ending in one
training paragraph. Call this rule **One**.

Every added word extends the longest match by exactly one. Any larger gain would
imply a longer match _before_ adding that word. The new sites are exactly those
old sites that supplied the chosen word, advanced by one position. Repeating the
vote can change which site leads. It can never bring back a site that has
disappeared.

**Some single original site witnesses the entire continuation.** This applies to
the [literal votes](../literal/controls.md) at One, including shorter-width tie
breaking, and to any mixture of one-word and six-word commitments that keeps the
same restriction. Every such path must stop by the longest remainder at its
original sites. The [argument and counterexamples](argument.md) give the
conditions for this conclusion. Other ways of using the paper's matrices can
have quite different limits.

## A construction that needs three changes

Suppose our training paragraphs are the following four lines.

```text
the river froze
a river rose above its banks
water rose above the rail
the road flooded
```

After **the river** One can write **froze**. To construct **rose above the
road** by matching some positive ending at every step, the writer can proceed as
follows.

| Keep       | Write      | Give up    |
| ---------- | ---------- | ---------- |
| river      | rose above | the        |
| rose above | the        | river      |
| the        | road       | rose above |

The original training sites are gone with the first addition. After two
additions the reply still occurs with **river**. After three it occurs by
itself. After four it is absent from every row. Every adjacent pair is attested,
including the pair across the opening.

Three changes are necessary here and four older positions must be released in
total. If `W` is the longest supported ending and `h` real positions have been
written, the minimum total release on a feasible path is
`W_before + h - W_after`. The minimum _number_ of changes can be calculated
separately. These limits concern which choices could work when we know the
author's words. A writer must choose without seeing them.

## What if we demand more evidence?

**Three** chooses the longest ending found on three training articles. Only one
site need supply its proposed continuation. That choice can cost the earlier
three-article support, inviting different sites at the next vote. We also tried
requiring three articles for the ending **and** the proposed next Mass, or for
the ending and an entire six-position reply. If nothing qualifies, release one
old position at a time until something does. Keep at least one position,
otherwise stay silent.

This change can have a surprising effect. In development request 25,543,689, the
new next-position writer reached **i don't know . i don't know .** after nine
decisions. It then took the following steps.

| Current width | Keep | Write | New width |
| ------------: | ---: | ----- | --------: |
|             8 |    8 | i     |         9 |
|             9 |    6 | don't |         7 |
|             7 |    7 | know  |         8 |
|             8 |    7 | .     |         8 |

The same eight Masses now form the entire maximal supported ending. They
determine the next decision and every subsequent decision. The writer will
repeat those four words and marks forever. Each choice has three articles of
evidence at its retained width. Across the four steps it releases exactly four
positions. This is a [proved cycle](follow.md), selected for illustration after
reviewing [the development counts](results/dev/cycles.tsv). The four spelling
IDs in the local `extra` file are 276, 6003, 6119 and 27.

## Using the paper's displacement sets directly

The [matrix comparison](matrix/) drops the requirement that the same training
site supply all the evidence. It gives a different test of whether a
continuation is possible and a way of detecting when the next Mass is forced.
Some observed literal completions are excluded when the larger set of eligible
origins imposes more constraints.

[What the matrix forgets](matrix/closure.md) shows two training collections with
identical pair counts at **every pair of absolute positions**. Yet after each
possible two-letter opening the only observed third letter is different. Even
adding compatible rows without changing any displacement set has limits. A
proposed row can lengthen the opening's own match and thereby rule itself out.

When can every compatible collection require **the same completion**?
[The complete finite check](matrix/worlds.md) gives a criterion and a worked
example. Recording End can make the difference between an optional next word and
a forced one.

## Evidence and limits

We kept case-folded spelling as Mass and counted observed positions as evidence
about Mobility. An unobserved sequence may be a useful way to express a Meaning.
The same sequence observed on several pages can also be wrong in the new
setting. Neither exact author agreement nor a return to familiar words
establishes that two expressions signify the same thing.

- The [plan](plan.md) distinguishes what a writer could do from what it did.
- The [development results](development.md) cover every opening for the limits,
  the ordinary votes and complete endings. Actual writing from new choices uses
  a fixed sample.
- The [additional checks](follow.md) and [64-decision subset](nested.md) test
  what happens when the writer continues after a disagreement.
- [Reproduction instructions](reproduce.md) include the finite enumeration,
  raw-position recounts and the column definitions.
