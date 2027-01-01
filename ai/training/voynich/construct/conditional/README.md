# What do we learn by keeping positions together?

**Keep the witnesses for each position.** On full Brown, asking whether two
relationships occurred around the _same use_ of a word resolved 103,352
otherwise tied comparisons. It favored the recorded word in 92,601. A fourth or
fifth position rarely helped in this test.

**The [grammar review](grammar/README.md) credited every grammatical
alternative.** On full Brown, estimated grammatical successes per attempt rose
from 83.69% to 85.16% with triples. Four and five positions gave 85.15%. The
original word recovery tables below answer a separate question. The transfer
study's new neighbors still lack grammatical judgments. The
[Voynich placements](placements/README.md) show every change of choice with the
complete line and separate abstentions from alternatives.

To check **Meaning**, we also asked which uses of one spelling express the same
concept. There the joint evidence was less reliable. Even when two procedures
agreed on the answer across three large sets of books, **1,126 of 2,284**
answers agreed with the annotated senses. Chance on that test is one in three.

These studies follow [Similarity from Symbols](../../../../symbols.md), the
[original alignment experiment](../similarity.md) and the
[first reciprocal cycle](../reciprocity.md). They ask different questions on
shared texts. An occurrence, a placement and a decision about two concepts are
different units of evidence.

## What a recursive matrix retains

Consider these two sets of observations from the
[conditional relationships study](dependencies/README.md).

| One collection | Another collection |
| -------------- | ------------------ |
| he is a        | he is in           |
| it is in       | it is a            |
| he was in      | he was a           |
| it was a       | it was in          |

The pair `he is` occurs once on each side. So does `he … a`. The same holds for
**every pair**, including counts and signed distance. Even a complete matrix of
those counts loses which of these two collections we saw. The first collection
had more witnesses in all five English held groups. Other contrasts went the
other way. One frequent contrast accounted for more than half of all witness
sets across the full experiment.

For each origin and signed position, keep the set of **occurrence IDs** in its
cell. A request for another condition intersects that set with another cell. The
matrix inside a cell consists of the positions still witnessed in that
restricted set. Repeating the operation answers deeper questions without storing
a separate copy of every possible matrix. In this study an ID distinguishes two
occurrences of the same word even within one sentence.

The [depth experiment](depth/README.md) checked 4,800 cell counts against direct
inspection. It then compared the recorded center to a similarly frequent
alternative given four nearby origins. A triple uses the center and two of those
origins. Ties retain the previous decision. An unresolved choice earns half
credit.

| Evidence retained, including counts   |   Pairs | Triples | Four positions | Five positions |
| ------------------------------------- | ------: | ------: | -------------: | -------------: |
| Five manuscript-sized English samples | 73.989% | 74.047% |        74.048% |        74.048% |
| Full Brown                            | 80.883% | 82.642% |        82.624% |        82.624% |
| Voynich                               | 59.818% | 59.917% |        59.917% |        59.917% |
| Voynich with uncertain gaps joined    | 58.279% | 58.246% |        58.246% |        58.246% |

The opening comparison isolates presence alone, with both candidates supported
at exactly the same individual positions, at least two each. Of 156,727 such
full Brown comparisons, 53,375 stayed tied. The count table covers **all**
eligible cases, including easier ones. The rival might also be valid. We are
checking a recorded relationship.

**Use a common witness to favor a choice.** Making it mandatory would discard
7,972 of 8,707 examined Voynich placements where the two individual
relationships were observed in training and the combination appeared on a held
folio. This is a particularly expensive mistake on a short text.

## Does this isolate Meaning?

Two independent kinds of annotation let us check different claims. Neither one
enters the position matrices.

- [Which word is closer to X?](meaning/README.md) Compare alternatives already
  matched on aspects of Mobility, spelling and count. WordNet checks a shared
  noun sense or immediate parent. A spelling can have such a sense without
  expressing it in a particular passage.
- [Which two uses go together?](uses/README.md) Take four occurrences of the
  same spelling, lemma and part of speech in different documents, two apiece of
  two annotated senses. Which of three pairings agrees with SemCor? On 9,661
  questions the best single Brown rule compared the two sides separately and
  earned 43.86%. Giving priority to same-occurrence evidence earned 39.60%.
  Across three batches of books, joint evidence was most promising on the 3,859
  questions with no repeated immediate neighbor. Its advantage over separate
  sides disappeared when each spelling had equal weight.

In all five manuscript-sized English samples, joint positions did worse on the
noun comparison than individual positions. On full Brown the direction reversed
in every fold. Averaging folds, scores rose from **59.06% to 60.90%** when any
sense counted. The gain survived
[matching the number of dictionary senses and entries](ambiguity.md). With first
senses alone the averages were 66.48% and 66.44%. The evidence supports finding
words related in _some_ use. It leaves open which use a particular passage
contains.

## Can we use a reliable relationship again?

The [reciprocal test](transfer/README.md) required two different groups of
training documents and their union to yield the same unique mutual choice before
exchanging origins. The two neighbors had to be witnessed together, with
variation on both sides. The system then used those links on other documents and
tried to discover new ones there. It kept the last documents apart for grading.

One English comparison aligned `her job on` with `his work in` through
independently learned relationships between `her / his` and `on / in`. This
helped prefer `job` to `mind` as a relative of `work`. The same procedure also
wrongly favored `policy` over `present` for `future`. On Brown the first
transfer improved the shared-position check from 52.12% to 52.49%. Comparing
sides separately scored 54.65%. A second transfer produced both new decisions
and mistakes, with no consistent improvement on Brown or the book panels.

**Neither reading of Voynich supplied a link that passed this test.** The
[previous `chedy / shedy` result](../reciprocity.md) used single neighbors and
overlapping checks. Here both neighbors must agree in independent portions of
the manuscript. That stronger claim remains open. We have no verified Meaning
for either form.

## Data and scope

[Input code](corpus.py) · [All 40 splits](inventory.tsv) ·
[Document checks](test_corpus.py)

Use the [earlier input preparation](../english/README.md#reproduction). The five
small samples use 100 different Brown documents apiece. Each has 35,069
alphabetic words with the original sentence divisions and a possibly shortened
final sentence per excerpt. The large comparison uses all 981,591 filtered words
of the same 500 documents, holding each document out with its excerpt. These two
sizes are related. The two Voynich readings share the same 4,130 transcription
lines and keep the foldout together. We retain the supplied boundaries for these
tests without assuming a gap marks a word or a line marks a grammatical
sentence.

WordNet checks use the [earlier archive](../similarity.md#reproduction). The
[SemCor check](uses/README.md#reproduction) and
[book transfers](transfer/README.md#reproduction) give their own commands. The
304 books of the transfer study also occur in the larger use study. Each child
report links to its plan, code, held scores and limitations. These are
exploratory comparisons of relationships, with no prose generation. The many
repeated choices and overlapping training folds preclude treating every score as
an independent observation.

## Verification

From the repository root, run the shared checks and the five study suites in
Bash after preparing the inputs.

```bash
python3 -m unittest ai.training.voynich.construct.conditional.{test_corpus,test_reports,dependencies.test_cross,depth.test_depth,meaning.test_meaning,transfer.test_transfer,uses.test_uses}
```
