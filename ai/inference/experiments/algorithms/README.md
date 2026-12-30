# Which inference algorithm should we use?

Given a consistent list of decisions and a new Similarity question, return
**every possible answer**. If B could favor A or tie, returning "unforced" would
leave out the fact that B can't favor C.

The [follow-up study](combinations/) tests seven additional algorithms and
combinations, including specialized procedures for two-member Collections and
three-Entity problems. The [propagation study](propagation/) tests which rules
to combine, when to repeat them and when a direct solver is faster. The
[algorithm selection study](selection/) times the entire choice of method,
including setup, and compares CPU and GPU implementations on the word data. The
[compiler experiments](compiler/) measure the cost of saving and reusing an
index and examine what changes when every individual answer is forced.

In the first study we implemented seven algorithms and ran 48 paired trials on
each of ten workloads. Three findings matter for
[Algorithms for Inferring from Similarity](../../../algorithms.md).

1. **The number of questions matters.** With 96 Entities and 9,024 decisions,
   following chains as needed won for one question. Computing all the chains in
   advance won by about 28 times for 256 questions. On the much sparser Space AI
   word data, searching as needed still won for 3,000 questions.
2. **Sometimes we can skip most of the work of matching.** On questions
   comparing nested Collections, a scan of an ordering with an exact cut
   calculation when needed beat weighted matching by about six times.
3. **Try equality first when doing geometry.** Once a tie is possible, we can
   set all known strict preferences aside when checking the other two answers.
   Our hybrid combines this with other shortcuts. It finished 46 of 48 mixed
   questions within 250 ms. Direct geometry finished 29. This comparison
   measures the combined effect of the shortcuts.

| Algorithm in the paper                                                          | Name in the code and timing tables |
| ------------------------------------------------------------------------------- | ---------------------------------- |
| [Euclidean Inference](../../../algorithms.md#the-euclidean-inference-algorithm) | `Euclidean`                        |
| [Graph Search](../../../algorithms.md#the-graph-search-algorithm)               | `Search`                           |
| [Transitive Closure](../../../algorithms.md#the-transitive-closure-algorithm)   | `Closure`                          |
| [Weighted Matching](../../../algorithms.md#the-weighted-matching-algorithm)     | `Matching`                         |
| [Ordering and Cuts](../../../algorithms.md#the-ordering-and-cuts-algorithm)     | `Ideals`                           |
| [Linear Feasibility](../../../algorithms.md#the-linear-feasibility-algorithm)   | `Linear`                           |
| [Hybrid Inference](../../../algorithms.md#the-hybrid-inference-algorithm)       | `Hybrid`                           |

## Following chains

[Search and Closure](chains.py) both represent a given preference by an arrow
from the shorter difference to the longer one. Equality gives arrows in both
directions. Search follows arrows when asked. Closure merges tied differences
and stores the differences reachable from each remaining one as a bitset. When
only individual Entities are involved, all three answers are possible if neither
difference can reach the other.

Times are median milliseconds **including construction of the index**. The last
column gives the median of the paired time ratios and a simultaneous confidence
interval. This can differ from dividing the two medians.

| Record and questions per trial                | Search | Closure | Faster method and factor      |
| --------------------------------------------- | -----: | ------: | ----------------------------- |
| 96 Entities, 1 question                       |   2.29 |    4.54 | Search 2.05× [1.76, 2.33]     |
| 96 Entities, 256 questions                    | 131.60 |    4.66 | Closure 27.93× [27.37, 28.87] |
| 3,000 held-out word decisions                 |  19.76 |   34.89 | Search 1.78× [1.69, 1.85]     |
| 3,000 new word questions with two-step proofs |  18.85 |   29.74 | Search 1.61× [1.53, 1.67]     |

On the full word record, Closure spent a median 28.94 ms building its index and
0.84 ms answering the 3,000 questions. Search spent 5.94 ms and 12.51 ms. A
program that keeps the same index for later batches could make a different
choice. Closure can require quadratic space in the number of distinct
differences. These trials don't measure memory or the cost of adding decisions
to an existing index.

The synthetic generator assigns a random integer rank to each unordered pair,
including ties. It gives adjacent comparisons in each Entity's sorted list. This
forces all the answers. Such ranks are realizable by a small perturbation of
equally spaced points in sufficiently many dimensions.

The
[Space AI snapshot](https://github.com/mkanat/space-ai/tree/f2d6e7a50080626c5c8ce443108fed2437f1224b)
has 34,691 decisions on 6,119 labels. Each holdout removes 3,000 random rows.
Only 10 of the 144,000 held-out question occurrences were forced by the
remaining rows. Every recorded answer was allowed. For a complementary test, we
kept the entire record and sampled from 27,812 oriented questions with a
two-step proof at one subject and no recorded direct answer. All were forced.
Both experiments resample the same corpus. Their results are specific to this
corpus and sampling procedure.

## Comparing Collections

A question is **balanced** if it would tie were all the individual Entities
equally far apart. The [matching paper](../../../slop/collection_inference.md)
explains how to write such a question as a comparison of two equally weighted
sums of squared differences.

- [Matching](matching.py) tries to pair each term on one side with an equal or
  larger term on the other. It uses augmenting paths to undo earlier choices
  when needed.
- [Ideals](ideals.py) constructs one possible ordering of the differences from
  the recorded answers, longest first. It keeps ties together and can choose
  either order for two differences it can't compare. Imagine increasing all the
  differences in an initial segment of the ordering. Which side gains more? If
  different segments favor opposite sides, all three answers are possible.
  Otherwise it tries to prove the remaining direction by pairing terms in order,
  then uses a minimum cut if that fails. The cut considers every set of
  differences that can increase together without leaving a known longer
  difference behind.
- [Linear](linear.py) independently expands the question and uses Z3 to test
  strict preferences by linear arithmetic. It also works when the prior
  decisions include balanced Collection questions. The graph methods here
  require prior decisions about individual Entities.

The first two methods share the same Closure index and expansion. Each builds
its own index inside the timer. The first two rows use 30 Entities and 840
decisions. An Entity compares two disjoint Collections of the indicated size.
Half the questions are random. For the other half we choose groups whose
internal and external differences give a proof by matching. Of 2,304 questions
per row, 1,610 and 1,152 respectively were forced.

| 48 questions per trial                      | Matching (ms) | Ideals (ms) | Linear (ms) | Matching time / Ideals time |
| ------------------------------------------- | ------------: | ----------: | ----------: | --------------------------- |
| Two pairs                                   |          0.94 |        0.79 |       71.70 | 1.20× [1.17, 1.23]          |
| Two Collections of eight                    |         14.07 |        2.24 |      194.99 | 6.19× [6.00, 6.47]          |
| Three Collections of eight, 9,024 decisions |         83.88 |        7.46 |           — | 10.15× [5.15, 11.27]        |
| Three Collections of eight, 3,008 decisions |          5.31 |        3.29 |           — | 1.61× [1.59, 1.63]          |

The last two rows are follow-up experiments. We chose 24 distinct Entities at
random out of 96 and made the subject and both alternatives nested Collections
of eight. We used all the adjacent comparisons or a random third of them. Only
12 of the 2,304 questions in the full case and none in the sparse case were
forced. The linear method served as an untimed cross-check in these rows.

## When the questions don't balance

[Euclidean and Hybrid](geometry.py) accept arbitrary finite combinations of
Entity and Collection decisions within the implementation's resource limits.
Euclidean writes down coordinates, fixes translation, rotation and scale, and
asks Z3 about each answer separately.

Hybrid cancels common terms, discards disconnected evidence and checks for the
same comparison already on record. It uses linear arithmetic for balanced
systems, exact conditions on squared distances for triangles and tetrahedra, and
coordinates for larger remaining systems. It tests a tie first.

- If equality is impossible, one test distinguishes the two preferences.
- If equality is possible, keep only the known equalities when testing the
  preferences. To see why, take a drawing that gives the target tie and
  satisfies all the decisions. Add a small scaled copy of a drawing satisfying
  just the equalities in new perpendicular directions. Each squared distance
  gains a small multiple of the second drawing's squared distance. The original
  strict preferences survive, and the second drawing breaks the target tie
  whichever way it can.

| One question per trial               | Euclidean finished | Hybrid finished | Adjusted p for completion |
| ------------------------------------ | -----------------: | --------------: | ------------------------: |
| Four Entities, seven mixed decisions |              29/48 |           46/48 |                 0.0000153 |
| Seven Entities, known partial answer |              13/48 |           48/48 |            0.000000000175 |

The first workload samples integer positions and questions with up to two levels
of nesting. We use seven answers from that drawing and ask an eighth question,
allowing all dimensions when inferring the answer. Across the 48 cases, ten
answers were forced and 38 questions allowed all three answers.

The second workload hides the paper's semicircle example inside one to four
applications of the same midpoint operation to all three participants, with six
unrelated decisions on another three Entities. Both possible answers are known
in advance. This deliberately tests simplification and independence. Seven
mutually interacting Entities could be much harder.

Each method had a 250 ms wall-clock budget per question. A timeout supplies no
answer. The raw files include solver overshoot. For timing comparisons we
charged every missed deadline 250 ms. The median paired ratios of these budgeted
costs were 3.69 [1.46, 42.87] and 63.76 [46.78, 66.44] respectively. We cannot
infer the uncapped speed ratios from these trials.

## Checks and statistical method

[The runner](benchmark.py) compares the entire returned sets for each question
and checks available witnesses or exact expectations. The unit tests include all
4,683 weak orders of the six differences among four Entities, 1,024
configurations of a comparison tree, coincident marks and deep nesting.

[An untimed replay](replay.py) checks the follow-up Collections with all three
methods. For every four-Entity case it independently writes a Gram matrix of
three vectors and checks all three signs with every premise in place. It retries
equivalent Entity labelings if elimination stalls. This provides a second
formulation using the same Z3 solver. The replay never changes the recorded
timeouts.

The main run and follow-up each used one discarded warm-up block and 48 measured
blocks. Within each block we randomized workload and method order, generated a
fresh case per workload and gave each method exactly the same inputs. The
sampling unit is a paired batch, even when it contains 3,000 questions. We
measured elapsed time on one pinned logical CPU of an AMD Ryzen 9 9950X under
Linux, CPython 3.13.15 and Z3 4.16.0. Input generation, loading the CSV,
importing modules and validation are outside the timer.

[The analysis](analyze.py) uses two-sided exact paired sign tests for times and
exact McNemar tests for deadline completion. Both omit tied pairs. Holm
adjustment covers all 14 pairwise timing comparisons and both completion
comparisons, including the follow-up. All adjusted p-values were below 0.00002.
The order-statistic intervals for the median paired ratios have at least 95%
simultaneous coverage across the 14 timing comparisons by Bonferroni. These
tests assume independent trials within each workload. They describe repeated
runs on this machine and these input distributions. We did not benchmark the
production Space AI implementation or establish a universal winner.

## Reproduction

Run from the repository root. [Main timings](results.csv) and
[follow-up timings](extra.csv) include the seeds and nanosecond measurements.
The analysis uses only the standard library.

```bash
D=ai/inference/experiments/algorithms
M=ai.inference.experiments.algorithms
python3 "$D/analyze.py" "$D/results.csv" "$D/extra.csv"
uv run --locked --group gcd-search python -m unittest discover -s "$D"
uv run --locked --group gcd-search python -m "$M.replay" "$D/results.csv" "$D/extra.csv"
```

To collect fresh measurements, use the pinned word snapshot and choose an
available CPU. The existing dependency group supplies the Z3 Python bindings.
The runner checks the input checksum and requires new output files.

```bash
WORDS="$HOME/projects/space-ai/space/words.csv"
mkdir -p tmp
taskset -c 8 uv run --locked --group gcd-search python -m "$M.benchmark" "$WORDS" tmp/main.csv
taskset -c 8 uv run --locked --group gcd-search python -m "$M.benchmark" "$WORDS" tmp/extra.csv --extra
python3 "$D/analyze.py" tmp/main.csv tmp/extra.csv
```
