# Compare the positions that distinguish two words

Suppose the two examples say `erase` and `inscribe`. The current prompt says
`efface`. Which report should we follow? Positions seen with **both** earlier
words might establish that either is possible without telling us which is closer
to `efface`. We can discard those and ask how much of each remaining set
`efface` can occupy.

On a fresh test of 120 contrasts, this comparison gave **201/240 complete
endings and 81/120 pairs**. The [previous comparison](../contrast/README.md)
using the overlap of immediate neighbors with both directions pooled got 177/240
and 63/120 pairs on these same questions. The advantage **did not carry back**
to our [harder decisions](../later/README.md). It is useful for a class of
closely related wordings. It can still confuse an approval and a refusal.

## A worked example

> The tag is Valo. The mason was asked to erase the date on the stone lintel.
> The entry reads Mino for Valo.
>
> The tag is Kera. The mason was asked to inscribe the date on the stone lintel.
> The entry reads Reno for Kera.
>
> The tag is Zoro. The mason was asked to efface the date on the stone lintel.
> The entry reads

The [alignment](../blocks.py) offers `Mino for Zoro.` and `Reno for Zoro.` Both
are new combinations. The three corresponding words are located by
[aligning each pair](../signals.py). The writer gets only one version of this
prompt at a time, with no hint about the other possible new word.

For each of the three Masses take up to 20,000 occurrences, evenly spaced in the
PG-19 training index. For each occurrence record the Mass at each signed offset
−2, −1, +1 and +2. Keep a row boundary as an observation and never cross it.
Make one **set** of distinct `(offset, Mass)` positions for each word. For
example, a position with `the` at +1 counts once even if we saw it thousands of
times. This is one use of the matrix of observed Mobility in
[Similarity from Symbols](../../../../symbols.md). A position missing here may
appear with more observations.

Let $A$, $B$ and $C$ be these sets in prompt order. For the first choice count

$$
\frac{|(A \setminus B) \cap C|}{|A \setminus B|}.
$$

For the second, exchange $A$ and $B$. Give zero for an empty denominator. Take
the report with the greater fraction. A tie returns both. These choices are
experimental. The paper gives a set of positions, leaving the comparison to be
investigated.

| Word in this [case](manor.tsv) | Positions of `erase` alone also seen here | Positions of `inscribe` alone also seen here | Result           |
| ------------------------------ | ----------------------------------------: | -------------------------------------------: | ---------------- |
| `efface`                       |                                 332 / 941 |                                    159 / 877 | `Mino for Zoro.` |
| `carve`                        |                                 219 / 941 |                                    226 / 877 | `Reno for Zoro.` |

In [another case](books.tsv) an author `inserted` or `erased` a line of verse.
`added` went with `inserted`, as intended. But `deleted` also went with
`inserted`, with 151/8,293 against only 17/1,074. The rule recovered both
reports in 81 pairs and gave the same answer twice in **all 39** remaining
pairs. No two reports were jointly reversed in this run.

## What was reserved

The comparison was selected from forty alternatives on other requests. We saved
[the plan](plan.md), [author brief](authors.md), [earlier terms](earlier.txt)
and [digests](before.sha256) before reading this new panel or scoring it. Twelve
authors each wrote ten examples. These used 372 spellings across the four
varying words, none of the 359 reserved terms. The two demonstrated reports
exchange order on alternate items. Two of ten separate reviewers saw each pair
with opposite order and the [same rubric](../contrast/readers.md).
[Both grades](grades.tsv) supported the author's pairing in all 120. Authors and
readers were agents in the same model family. Repeated vocabulary and clustered
topics remain.

As [before](../contrast/README.md), match the entire ending including case and
punctuation, splitting credit among ties. On a pair both endings must be
uniquely correct. The direct comparison was between the first two rows.

| Evidence                                     | Credit out of 240 | Both right | Both reversed | Same output | Any tie |
| -------------------------------------------- | ----------------: | ---------: | ------------: | ----------: | ------: |
| Distinctive positions up to two places       |           **201** |     **81** |             0 |          39 |       0 |
| Share overlap of immediate neighbors, pooled |               177 |         63 |             6 |          51 |       0 |
| Same, signed                                 |               175 |         61 |             6 |          53 |       0 |
| Share overlap up to two places, pooled       |               189 |         71 |             2 |          47 |       0 |
| Same, signed                                 |               175 |         59 |             4 |          57 |       0 |
| Distinctive, keep distance only              |             200.5 |         80 |             0 |          39 |       1 |
| Distinctive, keep sign only                  |               196 |         79 |             3 |          38 |       0 |
| Distinctive, immediate only                  |               187 |         68 |             2 |          48 |       2 |
| Include positions seen with both old words   |               169 |         50 |             1 |          69 |       0 |
| Omit the denominators                        |               171 |         52 |             1 |          67 |       0 |
| Weight earlier positions by occurrences      |               188 |         71 |             3 |          46 |       0 |
| Compare shares after counting each cell once |               173 |         60 |             7 |          53 |       0 |
| Shared letters in order                      |             138.5 |         31 |            14 |          63 |      12 |

Both main comparisons solved 52 pairs. The distinctive sets alone solved 29 and
the immediate overlap alone 11. On the 72 pairs retained greedily in digest
order without reusing any word, the scores were 51 and 41, with 18 and 8 solved
exclusively. There is much less evidence for a specific benefit of sign. Five
pairs needed signed positions and four were lost by using them, compared with
keeping absolute distance.

| Theme                    | Distinctive pairs out of 10 | Immediate pooled pairs |
| ------------------------ | --------------------------: | ---------------------: |
| [Barracks](barracks.tsv) |                           9 |                      8 |
| [Books](books.tsv)       |                           3 |                      5 |
| [Concert](concert.tsv)   |                          10 |                      8 |
| [Courtesy](courtesy.tsv) |                           6 |                      3 |
| [Debate](debate.tsv)     |                           5 |                      4 |
| [Farm](farm.tsv)         |                           8 |                      7 |
| [Forest](forest.tsv)     |                           5 |                      4 |
| [Hospital](hospital.tsv) |                           8 |                      3 |
| [Law](law.tsv)           |                           5 |                      6 |
| [Manor](manor.tsv)       |                           7 |                      5 |
| [Merchant](merchant.tsv) |                           8 |                      5 |
| [Ocean](ocean.tsv)       |                           7 |                      5 |

A separate diagnostic supplies both new words together and requires using each
report once. The assignment with the larger sum of fractions was correct on
113/120, compared with 99 for immediate pooled overlap. The second word and the
requirement to use both reports are absent during individual completion.

## Does corpus size matter?

| Corpus                       | Pairs with any unknown | Distinctive credit / pairs | Immediate pooled credit / pairs |
| ---------------------------- | ---------------------: | -------------------------: | ------------------------------: |
| PG-19 first 1 million tokens |                     43 |                   121 / 11 |                        133 / 17 |
| 10 million                   |                     10 |                   159 / 42 |                      152.5 / 38 |
| 100 million                  |                      3 |                 177.5 / 58 |                      175.5 / 60 |
| 1 billion                    |                      0 |                   200 / 80 |                        176 / 61 |
| 2.38 billion                 |                      0 |                   201 / 81 |                        177 / 63 |
| Same, sample by text order   |                      0 |                   200 / 80 |                        176 / 62 |
| Same, all occurrences        |                      0 |                   197 / 78 |                        181 / 66 |
| Tatoeba                      |                      3 |                 155.5 / 46 |                        152 / 46 |

When the reference words are sparse, many of their apparent differences may be
accidental absences. The advantage on these questions is clearest after a
billion tokens. The nested prefixes are from a single training order and also
change the range of books available. Sampling by index normally orders
observations by the two preceding words. The alternate sample orders them by
absolute position. The uncapped result includes one pair with both choices
reversed.

## Where the result stops

On these questions the words around the decision never change. Finding the right
three words is easy. After that the choice uses only these three words.
[A separate test](../context/README.md) fixes the word itself and changes the
surrounding evidence.

As an exploratory transfer test, [transfer.py](transfer.py) also returns to
[32 decision cases](../later/README.md) using the exact same 20,000 cap. When
both previous reports are tied on complete sentences, align the changing
positions and let each give one vote to the better proposal. On the 32 repeated
decisions all pairs still pass. For the reworded decisions this gave **43/64
individual and 13/32 pairs**. Immediate pooled gave 45 and 13. Immediate signed
gave 44 and 13, compared with 48 and 16 at the earlier, larger cap. On the first
sixteen [reworded cases](../README.md) the distinctive procedure gave only 16.5
and one pair.

For the relay case, `granted` still matched `denied` better than `approved`,
1,061/5,856 versus 898/6,699. Opposing decisions can be expressed with very
similar surrounding words. We cannot infer that the lexically closest choice is
generally a good way to resolve a disputed fact.

## Reproduce

Use the [corpus and index setup](../contrast/README.md), then run from the
repository root. `check --details` includes the frequencies and margins for each
wording. `transfer --prompt "..."` accepts one report request, with `--trace`
for the competing wordings and fractions. [reader.py](reader.py) regenerates the
blind displays with `make`. The stored grades use F to indicate agreement with
the author.

```bash
sha256sum --quiet -c ai/training/parallel/revision/confirm/before.sha256
for corpus in pg1m pg10m pg100m pg1000m pg19 tatoeba
do
    python3 -m ai.training.parallel.revision.confirm.check --details --corpus "$corpus"
done
python3 -m ai.training.parallel.revision.confirm.check --chronology
python3 -m ai.training.parallel.revision.confirm.check --cap 0
python3 -m ai.training.parallel.revision.confirm.transfer --trace
python3 -m unittest ai.training.parallel.revision.confirm.test_check
```
