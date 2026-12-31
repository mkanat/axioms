# How often is the answer already in training?

[Similarity from Symbols](../../../symbols.md) treats a Collection as a possible
unit in its own right. Six familiar Masses can therefore pose two different
questions. Has the writer seen **this Collection**, and how much of it can be
assembled out of smaller Collections it has seen?

These checks use the [shared prose positions](../files.md). A writer has no
access to the answers used for evaluation. Each ledger is sealed before its
proposals are assessed. We compare case-folded tokens, including punctuation and
numbers, within one paragraph at a time. Periods can lie inside a Collection.
Paragraph boundaries cannot. The [plan](plan.md) fixes the tests and explains
how to verify both presences and absences.

## English Wikipedia development check

The source has 3,391,170,214 training tokens in 48,642,388 paragraphs. Every
nonempty opening in 494,077 separate development paragraphs gets a turn.
2,914,693 openings have fewer than six real positions left. Keep those separate
when asking whether a six-position reply has been seen.

| Development paragraphs                   |    Rows | Openings with six left | Six absent | Absent rate |
| ---------------------------------------- | ------: | ---------------------: | ---------: | ----------: |
| All                                      | 494,077 |             31,573,483 | 23,972,324 |      75.93% |
| At least 32 consecutive positions shared |  20,929 |              2,165,525 |    526,425 |      24.31% |
| Entire short row found                   |  22,483 |                 87,718 |          0 |          0% |
| Clear of both conditions                 | 450,665 |             29,320,240 | 23,445,899 |      79.96% |

A clear paragraph can still contain a familiar answer. In fact, 5,874,341 of its
eligible openings have such answers. Keeping only clear paragraphs removes many
repeated passages, but a separate answer check is essential for claims about
constructing new Collections.

Of 27,190 entire paragraphs found, 4,707 also shared a run of at least 32. The
[independent boundary check](../../corpus/links/overlap.py) found 23,737 with
the same two paragraph boundaries. Requiring matching boundaries would miss
3,453 complete paragraphs embedded inside longer ones.

In the [development counts](results/dev.txt) all 48,119 positive paragraph
witnesses and 7,601,159 six-position witnesses were checked against the integer
streams. A further 1,870 spans were checked against the original tokenized
files. Save [these digests](results/dev.sha256) to compare local regenerations.
Adjacent cuts share most positions. Treat counts as descriptions of these texts,
with many dependent observations.

## What parts of a new answer have we seen?

Use the longest contiguous match ending at each of the answer's six positions.
For example, to check its four-position pieces require lengths of at least four
at positions 4, 5 and 6. Each piece can come from a different location. A
separate search using the sealed one-site literal observations agreed with the
direct search for **every** six, whole paragraph and 32-position run decision,
including absences, across all 34,488,176 openings.

The [piece counts](results/dev.txt) put each answer in its largest matching
width. This table cumulates them among the 23,972,324 unseen sixes. The last row
shows how much can remain unseen even when every proper uninterrupted part of an
answer already appeared.

| Every contiguous piece known up to |  New sixes |  Share |
| ---------------------------------- | ---------: | -----: |
| One position                       | 23,569,911 | 98.32% |
| Two positions                      | 19,986,438 | 83.37% |
| Three positions                    | 11,715,327 | 48.87% |
| Four positions                     |  4,852,298 | 20.24% |
| Five positions                     |  1,378,874 |  5.75% |

The counts record opportunities to assemble larger Collections. They say nothing
about whether a writer will choose the right one. The follow-ups ask different
parts of that question.

- [Signed pairs](pairs/README.md) compare internal order and which reply belongs
  to which opening.
- [Joint positions](collections/README.md) ask what a third Mass adds when every
  candidate already satisfies every signed pair.
- [Larger Collections](depth/README.md) repeat the same comparison through six
  positions, including every subset with gaps.
- [Shared surroundings](frames/README.md) leave an intact local interval
  unchanged while testing more distant origins on both sides.
- [Emitted replies](replies/README.md) check a writer's actual output against
  training and everything already supplied in its article.
- [Direct queries](lookup.md) measure the cost of asking about arbitrary
  positions, including gaps.

## Interpreting the distinctions

A **Mass** here is a case-folded token. This loses distinctions carried only by
capitalization. We can preserve the same multiset of Masses while changing their
positions. The first experiment permutes the middle of a genuine answer. The
exchanges preserve whole local phrases while changing which opening goes with
which reply.

For **Mobility**, if B is three steps after A, A is three steps before B. The
[signed cells](pairs/development.md) retain both directions from a single
occurrence. The additional question is whether a third Mass occurs in its
assigned place relative to **that pair together**. The operation can be
repeated, preserving the displacements of a larger Collection. On 15,584
openings with at least two fully pair-supported orders, counting all
three-position observations gave 78.37% credit for the author's order.
Four-position observations gave 84.46% and five-position observations 62.03%. A
[control with four questions per size](depth/equal.md) shows how the comparison
changes when every smaller question already has a positive answer.

For **Meaning**, the [surrounding words](frames/README.md) give a more demanding
check than arbitrary permutations. Two different alphabetic words both work in
exactly the same local wording, and in the strictest cases both intact local
sequences occurred in training. Evidence farther away can still favor the
author's placement. The test leaves open whether this is about different
concepts, habitual expressions, names, grammar or topic. There are no sense
labels.

Finally, the actual [constructed replies](replies/construction.md) distinguish a
familiar answer from a possible assembly. The primary return ledger exactly
matched 8,842 six-position continuations absent from training and supplied
article text. Every one could be formed from two or three intact pieces from
training and the opening. In 2,062 of them at least one adjacent pair had never
occurred there. Treating an unobserved position as forbidden would reject those
correct combinations.

The [more selective return](replies/development.md) retained 6,871 of these
complete exact answers. On its own unsupplied proposals with six actual
positions left, the exact fraction was 10.01%. Taking only
[nonoverlapping proposals](replies/construction.md) selected before considering
the author's next positions gave 5.08%. The first such proposal per article gave
6.19%. These are conditional development comparisons on selected openings.

## Reproduce

From the repository root with the shared streams ready, use Python 3.12 or later
and a C++20 compiler. The first two commands need the training text and starts.
The last two also need the sealed literal table with minimum support of one
occurrence.

```bash
sha256sum --quiet -c ai/training/prose/overlap/before.sha256
python3 -m unittest ai.training.prose.overlap.test_overlap
python3 -m ai.training.prose.overlap.run dev
python3 -m ai.training.prose.overlap.audit dev
sha256sum --quiet -c ai/training/prose/overlap/results/dev.sha256
python3 -m ai.training.prose.overlap.audit dev --literal
python3 -m ai.training.prose.overlap.pieces dev
```

Add `--pilot` to the four development commands to check the
[small copy](../pilot.py). It also needs the original positional index for
exhaustive independent comparison. The full scan took about five minutes on one
CPU with peak resident size 1.15 GiB. Its three large binary outputs stay under
`tmp/symbols/prose/overlap` in the [shared format](../files.md).

For proposed six-position answers use
`python3 -m ai.training.prose.overlap.run --queries INPUT OUTPUT` with
headerless groups of six positive four-byte little-endian IDs. Omit End and
short replies. Each output record is one four-byte training start, or zero for
absence. This only tests occurrence. A familiar answer may fit poorly and an
unseen one may fit well.

For a quick consistency check without the corpus, run
`python3 -m unittest ai.training.prose.overlap.test_reports`. This compares the
saved counts across different experiments using the same positions. It checks
the exchanges, the author and reply partitions, and the independent width
counts. It cannot substitute for verifying the training witnesses.
