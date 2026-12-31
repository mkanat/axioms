# How far does a recursive matrix go?

[Experiment 1 judged for logical completions](logical/README.md)

Give the writer `The ___ way Fiedler could` and the rest of that Brown sentence.
The closest consecutive matches prefer `same`. No one or two visible positions
together identify a single answer across at least two training documents. But
try three positions together.

| Open             | Require at the same origin  | Result                                           |
| ---------------- | --------------------------- | ------------------------------------------------ |
| First cell       | `the` at −1 and `way` at +1 | Several possible words                           |
| Inside that cell | `could` at +3               | Three occurrences in three documents, all `only` |

This is the recorded word. Let each clue use a separate occurrence of the
proposed Mass and **16** words qualify. The exact joint question has one
observed answer.

A failure looks just as convincing. For `we will do well ___ establish the` the
first level and the consecutive rule give the recorded `to`. The deeper search
requires `well` at −1 and `the` at both +2 and −8. It finds three occurrences in
three different documents, all **as**. They overrule the correct answer. Both
illustrations were selected after scoring. [Replay](review.py) scans all Brown
training rows and prints their coordinates for test questions 104 and 1,345.

[Open an example by hand](../explorer/README.md) · [Protocol](plan.md) ·
[Larger replication](../condition_scale/README.md)

## A matrix whose cells are matrices

Use the [paper’s signed columns](../../../symbols.md#4-combining-the-matrices)
with zero at a proposed alphabetic occurrence. A label $a=(d,w)$ asks for Mass
$w$ at signed offset $d$. Write $I_a$ for the set of all training origins
$(r,i)$ satisfying that request. Both endpoints must be in row $r$. Let $Q$ be
the visible labels of one prompt.

A matrix $F(E)$ has one axis for each of two choices from $Q$. It has access to
the actual occurrences $E$ and their Masses. Its entries are

$$
F(E)_{ab}=F(E\cap I_a\cap I_b).
$$

The top contains all eligible origins. Diagonal cells ask a single question. An
empty child has no observations. This rule fixes the origin while asking more
and more joint questions.
[Opening the internal parts of two Collections](../recursive/README.md) is a
different operation.

Order of opening does not matter to the final intersection. Two paths that
retain the same occurrence IDs give identical future intersections, even if the
paths have different lengths. Store the matrix once and keep how it was
requested separately. Counts alone are insufficient. High frequency can mean
many observations of a word in unrelated uses. Even two occurrences in one
sentence can each supply a different half of a question.

### Why the search is complete

Let $m_i\subseteq Q$ be all labels satisfied at training origin $i$, with row
identity understood. The evidence and its common labels are

$$
E(S)=\{i:S\subseteq m_i\},\qquad
C(S)=\bigcap_{i\in E(S)}m_i.
$$

When the evidence is nonempty, $S\subseteq C(S)$ and every witness still
qualifies. Thus $E(C(S))=E(S)$. Two nonempty evidence sets are identical exactly
when the sets of common labels coincide. Intersecting with another column
preserves that equality. The [search](cells.cpp) groups occurrences with
identical $m_i$ and visits each different nonempty $C(S)$ once, using the full
set of its witness groups.

Adding one label at a time in breadth-first order gives the smallest number $k$
of individual labels for each result. Every two such steps can be taken as one
matrix cell. Conversely no cell takes more than two steps. The least required
depth for a nonempty path is therefore $\lceil k/2\rceil$. We require at least
one clue to answer, even if all occurrences share the clue. Repeating a path
never increases support.

All other labels in the corpus can be left out **for this particular request**.
Their deletion leaves every intersection over $Q$ unchanged. The restriction
must apply before choosing a shortest path. For instance, $I_a\cap I_b=I_c$ in
training does not authorize using $c$ on a prompt that supplies only $a,b$. When
a new observation arrives, either equality can break. Keep the original
observations.

### There is no universal depth

For any positive $d$, supply $2d$ labels. Give two training origins with answer
A all the labels. For each label give an origin with answer B all but that one.
Until we use every label at least one B remains. Depth $d$ is necessary and
sufficient to isolate A. Each subset leaves a different set of occurrences, so
storing every matrix can take exponential space. The
[Python version](reference.py) opens an arbitrary path without a width limit.
The [tests](test_condition.py) exercise 66 levels and check every single
omission in that construction.

Real prompts were much sparser. Across 4,908 Brown two-sided test gaps there
were 55,681,808,702,996 possible nonempty subsets, counting each prompt
separately. These led to **1,493,838 distinct nonempty states** summed across
prompts, median 176, maximum 4,728. No reachable state required more than seven
individual labels. Two cells already settled most of the decisions. This is an
observation on prompts with at most 39 visible labels. It cannot set a limit on
other questions or longer documents.

## What did the writer choose?

All rules use the same [prepared training rows](../../corpus/README.md) within
each corpus. A state is decisive if all its witnesses have the same word at zero
in at least two training documents. Prefer more documents, then fewer required
labels, then the earliest witness in corpus order. Each of the depth rules uses
this same priority. If none qualifies, use the adjacent vote. **Agree** also
requires all decisive states to propose the same answer across the entire
search. **Loose** removes the two-document requirement. These are experiments in
choosing a comparison. The paper supplies no such priorities.

The **adjacent** control takes the most consecutive matching positions touching
the gap, adding the lengths on both sides. **Most matches** counts all visible
positions that match at their offsets, allowing gaps. Take the most frequent
answer among occurrences attaining the maximum, breaking ties by first training
position. Zero matches give the overall mode. Earlier studies have used these
splits. Documents are separate across training, development and test. Brown has
396 training files and 52 test files. Books has seven training books and just
two test books. The two views of a gap reuse the same answer.

| Rule or diagnostic                         | Brown both | Brown left | Books both | Books left |
| ------------------------------------------ | ---------: | ---------: | ---------: | ---------: |
| Questions                                  |      4,908 |      4,908 |      3,983 |      3,983 |
| Adjacent                                   |    **852** |    **636** |        832 |    **543** |
| Most matches                               |        331 |        357 |        381 |        345 |
| One level                                  |        815 |        622 |        823 |        543 |
| Two levels                                 |        800 |        616 |        770 |        532 |
| All levels                                 |        800 |        616 |        768 |        532 |
| Agree                                      |        835 |        622 |        817 |        540 |
| Loose                                      |        558 |        365 |        562 |        329 |
| Revision only, secondary                   |        828 |        623 |    **833** |    **543** |
| Hindsight, any decisive word at one level  |        280 |         76 |        247 |         49 |
| Hindsight, any decisive word at all levels |        537 |        123 |        574 |         97 |
| Hindsight, any decisive word or adjacent   |      1,023 |        660 |      1,017 |        571 |

The left-only prompts end immediately before the missing word. They provide no
future words but are selected where an alphabetic next word has a right
neighbor. [Writing on one's own words](../continuing/README.md) is a separate
test. Hindsight rows use the answer for evaluation only. They measure what could
be recovered by a perfect choice among the offered words.

### The primary comparison

With both sides visible on Brown, one level spoke on 986 gaps with 265 correct
before fallback. All levels spoke on **2,199** with **465** correct. Pooling by
Mass admitted multiple words on 2,168 of those 2,199 paths, with a median of 92.
Within the exact search, different decisive questions proposed conflicting words
on 858 prompts. Each question was unanimous on its own.

Using the same fallback, All corrected 88 one-level errors and spoiled 103 hits.
It improved 16 files and hurt 25, leaving 11 even. Against two levels, the
remaining depth changed 16 answers for two wins and two losses. Against the
adjacent rule, All won 134 and lost 186.

| What changed from one level to full search? | Brown both | Brown left | Books both | Books left |
| ------------------------------------------- | ---------: | ---------: | ---------: | ---------: |
| First decisive evidence arrived             |      1,213 |        339 |      1,186 |        336 |
| Wins / losses in those cases                |    69 / 97 |    15 / 22 |   67 / 132 |    14 / 25 |
| Different decisive word selected            |         54 |          1 |         25 |          0 |
| Wins / losses in those cases                |     19 / 6 |      1 / 0 |     13 / 3 |      0 / 0 |

A descendant of a unanimous cell can only repeat its word or become empty.
**Every reversal came from a different branch.** That branch needed more
supporting documents to displace a shorter path. The
[secondary rule](revision.md), specified after development and before test, uses
deeper evidence only to revisit a one-level answer. It improved both two-sided
one-level scores. On Brown it still lost 89 versus 65 wins against adjacent
voting. Books finished one answer ahead on only two test documents. The larger
[article check](../condition_scale/README.md) again found fewer recoveries than
adjacent voting with both sides visible on the large panel. Neither the
hand-picked examples nor the secondary result establish a general decision rule.

## Reproduce

After [preparing Brown and Books](../../corpus/README.md), run from the
repository root with Python 3.12+ and `g++` supporting C++20.

```sh
python3 -m unittest ai.training.allpairs.condition.test_condition
for split in dev test; do
  python3 -m ai.training.allpairs.condition.run "$split"
  python3 -m ai.training.allpairs.condition.score "$split"
done
python3 -m ai.training.allpairs.condition.review
```

[Development comparisons](dev.tsv) · [Development details](dev-details.tsv) ·
[Test comparisons](test.tsv) · [Test details](test-details.tsv) ·
[Hindsight and revisions](review.tsv)

`spoke` and `direct` count answers and hits before fallback. `hits` includes the
fallback. Signs compare summed correct answers within each document in that
slice. In the details, `first`, `chosen`, `hit` and `reachable` use the number
of labels, with zero denoting absence. `origins` counts occurrences matching at
least one supplied clue. `groups` counts distinct nonempty match masks. The
engine supports up to 64 labels and 512 documents in this panel. Larger inputs
require a different encoding. [The driver](run.py) sends only the ordered
visible labels and an opaque number, writes the answers and records
[development](dev.sha256) and [test](test.sha256) digests before
[scoring](score.py). The independent article implementation reproduced all 3,118
forecasts of its smallest panel with the same inputs under both engines.
