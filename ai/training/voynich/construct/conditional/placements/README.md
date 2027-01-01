# One word at a time on held Voynich lines

We applied the [English grammar review's](../grammar/README.md) two-candidate
rule to the same [Voynich depth questions](../depth/README.md). Here we show the
full resulting lines and separate abstentions from choices. **We can check the
transcription. We cannot independently grade Voynich grammar.** An alternative
might be grammatical. An original could contain an error.

## One placement

At f108r.20 the two nearest words on each side were visible. Brackets mark the
choice. No other token changed.

| Evidence | Result on the main reading                 |
| -------- | ------------------------------------------ |
| Pairs    | dain chey [qokeedy] cholcheey dalkar okedy |
| Triples  | dain chey [qokeey] cholcheey dalkar okedy  |

The first is recorded. Joining uncertain spaces elsewhere changes the
frequency-matched rival from `qokeey` to `chey`. Both methods then select the
recorded word on this same line. This example was picked after inspection. A
change of spacing can change both the evidence and the question.

## Coverage and choices

One candidate is the recorded word. The other is fixed by training frequency.
Each of five folds holds out whole folios including both faces and keeps the
foldout together. For each interior gap, ask which candidate had more support
from pairs of the four signed positions around a single training occurrence.
Break equal support by total witness counts and then the earlier pair decision.
Keep unresolved ties open. Each gap uses a fresh copy of the source line.

| Reading                | Interior gaps | Eligible | Recorded | Alternative | Abstained | Recorded among choices |
| ---------------------- | ------------: | -------: | -------: | ----------: | --------: | ---------------------: |
| Split uncertain spaces |        18,888 |   16,608 |    6,295 |       3,001 |     7,312 |                 67.72% |
| Join uncertain spaces  |        16,504 |   14,006 |    4,600 |       2,290 |     7,116 |                 66.76% |

The omitted centers were unseen during training. Exact recovery per eligible
attempt was 37.90% and 32.84%. The earlier depth table gave ties half credit.
Here an unanswered question contributes no recovery. Among choices on lines
without the [flagged transcription marks](../../data.py), recovery was
2,123/3,114 and 2,036/2,950 respectively. The two readings overlap.

Compared with pairs, triples switched 61 alternatives to originals and 45
originals to alternatives on the main reading. They also answered eleven ties,
six with originals. With uncertain spaces joined the switches were 29 and 36,
with seven originals among nine newly answered ties. Four and five positions
never changed a triple decision. The small change in reproduction is sensitive
to spacing. It gives no reliable ranking of grammatical validity.

## Reproduction

[Code](run.py) · [Counts by fold](paths.tsv) · [All 191 changes](changes.tsv)

With the [transcription prepared](../../reproduce.md), run
`python3 -m ai.training.voynich.construct.conditional.placements.run` at the
repository root. It writes all 30,614 independent placements to
`tmp/voynich/construct/placements.tsv` and checks each fold against the original
depth counts. Offsets start at zero. The four letters in a path give the choices
at depths two through five. R is recorded, A alternative and T unresolved,
displayed as `[_]`. In the counts, s and j pool the split and joined folds
respectively. Clear rows are subsets of all rows.
