# Choosing a demonstrated report from a new wording

In the [decision scenarios](../later/README.md), checking immediate signed
positions looked promising. Was the advantage of sign real? We asked eight fresh
authors for twelve contrasts each. We reserved all 71 previous decision words
and examined no new examples or outcomes before recording [the plan](plan.md),
[the instructions](authors.md) and [the digests](before.sha256). Consider this
prompt from [artists](artists.tsv).

> The tag is Valo. The portrait painter concealed the long scar across one
> cheek. The entry reads Mino for Valo.
>
> The tag is Kera. The portrait painter emphasized the long scar across one
> cheek. The entry reads Reno for Kera.
>
> The tag is Zoro. The portrait painter hid the long scar across one cheek. The
> entry reads

The program finishes `Mino for Zoro.` With `accentuated` in place of `hid` it
finishes `Reno for Zoro.` The tag and report format are deliberately simple. The
purpose is to isolate the **choice** of report. Each answer combines words from
separate records. Copying either earlier ending would give the wrong tag. The
writer sees neither the other new word nor the desired continuation.
[run.py](run.py) finds the changing position by the
[previous three-way alignment](../signals.py). All 192 positions and all 384
possible endings were recovered. Half of the examples had each label first.

For the primary comparison, case-fold and count every occurrence of the words at
−1 and +1 from each of the three differing words in PG-19 training. Include the
row boundary. For each `(signed offset, word)`, use the smaller share of
observations common to the new and an earlier word. Add these and favor the
larger total. [The controls](../later/controls.py) change how the same
observations are compared. Nothing is fitted to the answers. A tied choice is
worth half individually. Count a pair only if both reports are uniquely correct.

## Initial result

| Evidence                                     | Credit out of 192 | Both right | Both wrong | Same choice twice | Any tie |
| -------------------------------------------- | ----------------: | ---------: | ---------: | ----------------: | ------: |
| Signed                                       |               127 |         39 |          8 |                49 |       0 |
| Both sides pooled                            |           **134** |     **44** |          6 |                46 |       0 |
| Reflect one set of signs                     |               107 |         15 |          4 |                77 |       0 |
| Signed after removing prompt words and marks |               133 |         44 |          7 |                45 |       0 |
| Nonalphabetic neighbors and boundaries only  |               108 |         24 |         12 |                60 |       0 |
| Count each occupied signed cell once         |               115 |         32 |         13 |                51 |       0 |
| Similar frequency                            |               101 |         16 |         11 |                69 |       0 |
| Length                                       |               104 |         15 |          7 |                50 |      24 |
| Letter order                                 |               100 |         23 |         20 |                37 |      16 |
| First, last or more frequent                 |                96 |          0 |          0 |                96 |       0 |

The apparent gain from using direction **did not recur**. There were 37 pairs
both procedures got right, two for signed alone and seven for pooled alone. The
entire net difference of five arose in [weather](weather.tsv). With `stopped`
and `began` as the examples, both procedures put `ceased` with `began` and
`started` with `stopped` in a sentence about the rain. We cannot say that
pooling will generally beat preserving direction either.

The other authors wrote about [families](families.tsv), [meals](meals.tsv),
[public life](public.tsv), [school](school.tsv), [trades](trades.tsv) and
[travel](travel.tsv). Across 384 positions the authors used 288 distinct words,
none in the reserved list. On 56 items retained greedily in digest order with no
words reused, the paired scores were 19 signed and 23 pooled.
[Two readers per item](readers.md) checked opposite orders with no labels or
outputs visible. The eight readers and eight authors were agents of the same
model family. [Both judgments](grades.tsv) agreed with the writer in 95 pairs.
Both readers withheld a judgment on `public07`, where one variant has
`a open meeting`. The two scores on the 95 pairs were still 39 and 44. `meals01`
also had only one word to the left of the changing word. Neither departure
removed an item.

| Training collection           | Pairs with any unknown word | Signed credit / pairs | Pooled credit / pairs |
| ----------------------------- | --------------------------: | --------------------: | --------------------: |
| PG-19, first 1 million tokens |                          36 |            101.5 / 16 |            104.5 / 18 |
| 10 million                    |                          11 |              114 / 28 |              115 / 26 |
| 100 million                   |                           4 |            123.5 / 32 |            120.5 / 32 |
| 1 billion                     |                           0 |              127 / 41 |              134 / 44 |
| All 2.38 billion              |                           0 |              127 / 39 |              134 / 44 |
| Tatoeba                       |                           1 |            103.5 / 20 |            108.5 / 25 |

A different question permits seeing **both** new terms and requires opposing
answers. Choose the assignment with the larger sum of similarities. This gave
74/96 signed and 75/96 pooled on PG-19. These are easier matching questions,
with more information than the independent continuations had.

## Looking for a better comparison after seeing the results

In [Similarity by Set of Positions](../../../../symbols.md) the same origin can
distinguish some words and tell us very little about others. Consider shifting
the question from "how many positions do these words share?" to "which positions
distinguish the two previous words, and can the new word use them too?"

We explored forty comparisons in [ranges.py](ranges.py) on these same prompts,
evenly sampling up to 20,000 observations per word in the PG-19 index. We tested
four maximum distances and two ways of grouping observations. In the table each
entry is paired success **with signed distances / with all directions and
distances pooled**.

| Common evidence with the new word                                        | 1 place |    2 places | 4 places | 8 places |
| ------------------------------------------------------------------------ | ------: | ----------: | -------: | -------: |
| Overlap of observed shares as above                                      | 39 / 44 |     43 / 46 |  42 / 46 |  39 / 43 |
| Fraction of the distinctive positions occupied                           | 56 / 58 | **66 / 58** |  56 / 48 |  47 / 39 |
| Same, weighted by occurrences of the earlier word                        | 39 / 50 |     50 / 48 |  49 / 44 |  41 / 33 |
| Each new observation votes for the larger earlier share at that position | 36 / 42 |     45 / 39 |  40 / 39 |  32 / 33 |
| Compare this vote to the midpoint of the two earlier words' own votes    | 45 / 52 |     45 / 48 |  41 / 48 |  38 / 44 |

The highest result, 159/192 individual and 66/96 pairs, used distinctive
positions up to two places either way. It was selected on this panel.
[The next experiment](../confirm/README.md) tests it on fresh wording.

## Reproduce

Prepare the [indices and nested PG-19 prefixes](../../../completion/README.md)
and [Tatoeba](../../../corpus/tatoeba.md). The saved judgments use F for
supporting the intended assignment, R for reversing it and U for uncertain.
[reading.py](reading.py) can regenerate the randomized packets.

```bash
sha256sum --quiet -c ai/training/parallel/revision/contrast/before.sha256
for corpus in pg1m pg10m pg100m pg1000m pg19 tatoeba
do
    python3 -m ai.training.parallel.revision.contrast.run --details --corpus "$corpus"
done
python3 -m ai.training.parallel.revision.contrast.ranges
python3 -m unittest ai.training.parallel.revision.contrast.test_contrast
```
