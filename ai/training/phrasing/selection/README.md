# Which evidence should choose the next name?

> Bill English was preceded as New Zealand prime minister by **John Key**
>
> Bill English was succeeded as New Zealand prime minister by **Jacinda Ardern**
>
> The film The Shawshank Redemption was shot by **Roger Deakins**

The same procedure produced these three [continuations](choices.tsv), seeing one
beginning at a time. It could also produce `Lake` for
`This completely unknownly madeupstring`. It has no dependable way to tell when
a name is called for or whether its evidence is adequate.

**This is exploratory.** We had already inspected results from each procedure on
its own examples. We wrote a [plan](plan.md) for combining them, saved the plan
and code [digests](protocol.sha256), then ran both procedures on the same 1,000
starts from the three completed studies. Each has served in previous testing or
development. This measures the opportunity to use the two readings together. An
estimate for new tasks would need a fresh test.

## How to choose

Both readings build on [the paper](../../../symbols.md) by moving the origin
from a position in the prompt to positions in other Collections. A whole name
can fill the open position.

- The **description** starts from observed names and their introductions. Can
  the words in the prompt describe the proposed answer? Can observed positions
  suggest another word to try? The
  [description study](../descriptions/README.md) shows how `cinematographer`
  made Roger Deakins available.
- The **signed** reading asks how a shared Mass changes position between two
  introductions. It infers which order to use from pairs found elsewhere. The
  [order study](../ordering/README.md) shows how `from 2016` in one introduction
  and `to 2016` in another can yield John Key.

Use the description unless **both** checks pass.

1. The learned change of left neighbor has support from at least two distinct
   Masses and at least twice as many as the reverse change.
2. Applying that direction and its reverse to the same prompt yields two
   different names supported by two different shared Masses. For the first
   example, the reverse reading yields Jacinda Ardern with `2017`.

These are design choices. The [procedure](run.py) has no supplied list of roles,
dates, or acceptable names for any question. It only needs the current prompt
and the indexed training introductions with their headings. A tie uses the
alphabetically first name and the first strongest placement recorded for that
name. The signed reading can change the subject article as well as the answer.

## What changed?

There are 250 subjects with four distinct beginnings each, drawn from
[the first study](../prompts.tsv) (480 starts),
[the description study](../descriptions/prompts.tsv) (400) and
[the order study](../ordering/prompts.tsv) (120). These give two phrasings per
request and two requests with different answers per subject. Exact means the
whole reference name after the same tokenization and case folding. Pairs require
both phrasings, switches require both different answers under a given phrasing,
and a complete subject requires both. A blank always fails.

| Selection                            | Exact /1,000 | Pairs /500 | Switches /500 | All four /250 |
| ------------------------------------ | -----------: | ---------: | ------------: | ------------: |
| 2026 Description                     |          451 |        196 |           111 |            39 |
| 2026 Signed alone                    |          151 |         73 |            49 |            24 |
| 2026 Signed whenever available       |          446 |        169 |           116 |            37 |
| 2026 First check alone               |          500 |        208 |           139 |            51 |
| 2026 Second check alone              |          477 |        187 |           125 |            40 |
| 2026 **Both checks**                 |          509 |        213 |           143 |            52 |
| 2026 Opposite answer on same choices |          371 |        145 |            96 |            29 |
| 2026 Rotate choices                  |          458 |        173 |           108 |            28 |
| 2023 Description                     |          230 |         97 |            36 |            12 |
| 2023 Signed alone                    |           74 |         23 |            14 |             0 |
| 2023 Signed whenever available       |          249 |         87 |            34 |             4 |
| 2023 First check alone               |          282 |        110 |            46 |            11 |
| 2023 Second check alone              |          269 |         99 |            42 |             8 |
| 2023 **Both checks**                 |          289 |        114 |            48 |            12 |
| 2023 Opposite answer on same choices |          221 |         93 |            34 |            12 |
| 2023 Rotate choices                  |          274 |        104 |            41 |             9 |

**The two checks gained 104 exact completions and lost 46** relative to the 2026
description. The signed procedure offered 431 answers and left 569 blank. Both
checks passed 280 times, changing 245 proposals. Choosing the opposite reading
on those 280 prompts gave 210 answers to the wrong request across all 1,000
starts and 23 completely reversed subjects. The rotation control sorts eligible
prompts alphabetically and shifts the yes/no choices by half the list. It keeps
the number of times we used the signed method. We only used it for scoring.

In 2023 the two checks gained 68 and lost nine over the description. The signed
procedure offered 315 answers. Both checks passed 160 times, changing 158
proposals. The older source contains overlapping Wikipedia material.

### What could we get by choosing perfectly?

In 2026 there were 413 successes only by description, 113 only by direction and
38 by both. This gives an upper bound of **564** using either answer on each
start. Choosing one procedure per subject could complete 63 subjects. A free
choice per start could complete 66. In 2023 the counts were 229, 73 and one,
giving **303** starts and 12 subjects with either form of choice. These upper
bounds require the keys. They count only the first name proposed by each method.
The table counts hits. “Available” uses the signed answer whenever it exists.

| 2026                        | Starts | Description | Signed | Available | Both checks | Either could |
| --------------------------- | -----: | ----------: | -----: | --------: | ----------: | -----------: |
| Birth and death             |    120 |          30 |      1 |        23 |          27 |           30 |
| Officeholders, first study  |    120 |          21 |     76 |        78 |          78 |           81 |
| Camera, first study         |    120 |          66 |      0 |        66 |          66 |           66 |
| Capitals, first study       |    120 |          80 |      0 |        41 |          58 |           80 |
| Camera, description study   |    100 |          53 |      0 |        53 |          53 |           53 |
| Film scores                 |    100 |          54 |      0 |        43 |          49 |           54 |
| Books                       |    100 |          69 |      1 |        36 |          69 |           69 |
| Capitals, description study |    100 |          52 |      1 |        34 |          43 |           53 |
| Officeholders, order study  |    120 |          26 |     72 |        72 |          66 |           78 |

The two groups asking about political succession account for **all 104 gains**
and seven losses in 2026. In the other 760 prompts the two checks lost 39
correct answers. The benefit varies even within a family. In the second group of
officeholders the checks gave six fewer hits than choosing the signed reading
whenever possible.

## Does the selection distinguish individuals?

These are further checks devised after the original plan. For each source
imagine permuting the choices to use the signed reading among just those prompts
where it supplied a name. Compute the exact mean, keeping the number of choices
fixed. Within any such group, each eligible prompt gets the same chance of using
its signed answer.

| Where choices can move                                               | 2026 exact | 2023 exact |
| -------------------------------------------------------------------- | ---------: | ---------: |
| Anywhere eligible                                                    |     447.75 |     239.65 |
| Same group in the table above                                        |     508.94 |     274.65 |
| Same group and position in the block of four                         |     509.28 |     281.47 |
| Move all four choices together within group and availability pattern |     507.78 |     283.54 |
| **Observed with both checks**                                        |        509 |        289 |

In the last control a subject can exchange its pattern of choices only with
someone whose four positions offered signed names in exactly the same places.
Count every such reassignment equally, including the original. Only 119 of 250
subjects in 2026 and 79 in 2023 could receive a different pattern. The means for
complete subjects were 51.53 and 11.25, close to the observed 52 and 12. **The
2026 advantage over description is largely explained by which groups get signed
answers.** There is little evidence here of an advantage at choosing within a
group.

We also checked the shared Mass that supported the signed name. All 104 gains in
2026 used strings of digits. The 196 choices using digits cost eight answers.
The remaining 84 choices cost 38 and gained none. In 2023, 66 of 68 gains used
digits and all nine losses used something else. The decision never checked for
digits or interpreted a date. Different strings still fail to distinguish
several officeholders in the same year. For instance the 2026 reading used
`1993` to complete the successor of Brian Mulroney with Jean Chrétien. The
description had correctly given
[Kim Campbell](https://repertoire-ministeres.canada.ca/en/canadian-ministries).

## Can a repeated spelling hide a change of subject?

For `Brazil has its capital in the city of`, the description starts on training
row 6,847,800, Brazil. The signed reading sees the same spelling and switches to
row 6,615,621, Brazil, Indiana. Even with 148 distinct Masses supporting a
change of neighbor from `in` to `of` against 31 in reverse, this led to
Evansville. The description gave
[Brasília](https://www.gov.br/g20/pt-br/sobre-o-g20/cidades-sede/brasilia-df).

We checked actual subject row numbers afterwards. In 2026 the readings used
different rows on 101 of 280 choices, with **the same visible spelling on 68**.
The changes of article gained six answers and lost 38. In 2023 the corresponding
figures were 44 of 160, 25 with the same spelling, six gains and eight losses.
We then tried requiring article agreement before changing the answer. The
figures below are exploratory and include this extra decision made after seeing
results.

| Extra condition                   | Exact /1,000 | Pairs /500 | Switches /500 | All four /250 |
| --------------------------------- | -----------: | ---------: | ------------: | ------------: |
| 2026 same article alone           |          523 |        225 |           147 |            53 |
| 2026 same article and both checks |          541 |        243 |           157 |            62 |
| 2023 same article alone           |          270 |         99 |            38 |             5 |
| 2023 same article and both checks |          291 |        116 |            48 |            12 |

The more restrictive choice still depends heavily on the topic. Of the 179
signed choices left in 2026, 174 concerned political succession. In 2023 that
was 115 of 116. Permuting these revised choices in whole blocks as above gave
means of 532.98 and 280.57 exact hits, and 57.77 and 12.00 complete subjects
respectively. We learned to recognize a particular use of a shared endpoint in
these articles. Many other relationships still lack evidence that distinguishes
their two directions.

## Inspect or reproduce

With Python 3.12 or later, inspect the [saved first answers](choices.tsv) and
their scores without downloading a corpus.

```sh
python3 -m ai.training.phrasing.selection.trace 'Bill English' 'Chris Hipkins' 'The Shawshank Redemption'
python3 -m ai.training.phrasing.selection.trace --source encyclopedia
python3 -m unittest ai.training.phrasing.selection.test_run
```

The columns are prompt number (zero-based), then each source's first
description, first signed answer, choice of signed answer (1 or 0), and the two
subject article rows. Empty means no answer. Rows start at zero. We recorded
them only for prompts with a signed answer, using `-1` for missing rows. The
first 480 prompts follow the original order, then the next 400, then the
last 120. At scoring the [reader](trace.py) joins them to the
[first](../answers.tsv), [description](../descriptions/answers.tsv) and
[order](../ordering/answers.tsv) answer keys. The full experiment retains tied
names, support counts, spellings and reversed readings.

To try new continuations, prepare the
[training indexes](../README.md#reproduce). Allow time for the first search on a
new origin. The command optionally shows the evidence and restores
capitalization from the training headings where possible. The second command
applies the extra article agreement check.

```sh
python3 -m ai.training.phrasing.selection.ask --trace \
  'Bill English was preceded as New Zealand prime minister by' \
  'Bill English was succeeded as New Zealand prime minister by' \
  'The film The Shawshank Redemption was shot by'
python3 -m ai.training.phrasing.selection.ask --trace --same-article \
  'Brazil has its capital in the city of'
```

To repeat the full experiment, first run the
[description](../descriptions/README.md#reproduce) and
[order](../ordering/README.md#reproduction) comparisons. The scorer checks the
earlier results on all common prompts including tied names. Run from the
repository root.

```sh
for source in structured encyclopedia
do
  python3 -m ai.training.phrasing.selection.run --source "$source"
  python3 -m ai.training.phrasing.selection.score --source "$source"
  python3 -m ai.training.phrasing.selection.audit --source "$source"
  python3 -m ai.training.phrasing.selection.subjects --source "$source"
done
python3 -m ai.training.phrasing.selection.trace --check
sha256sum -c ai/training/phrasing/selection/protocol.sha256
```
