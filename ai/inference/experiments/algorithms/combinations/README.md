# Which algorithms work well together?

The [first study](../) compared seven ways of finding every possible answer to a
Similarity question. We tested six more procedures inspired by
[Space AI](https://github.com/mkanat/space-ai/tree/f2d6e7a50080626c5c8ce443108fed2437f1224b/space)
and a seventh procedure that combines Agreement and Weighted Matching. The
[paper](../../../../algorithms.md#choosing-an-algorithm) gives instructions for
using them.

**Simplify before choosing a solver.** We found three reasons to change our
choice.

- A record of Collection answers can reduce entirely to Entity comparisons. In
  that case we can go back to the graph. Cancellation can also make two
  apparently unrelated questions refer to the same alternatives.
- For a pair comparing two individual Entities, checking the two possible
  matchings directly won on both samples from the Space AI word data.
- Even if the record contains many Entities, sometimes only three remain after
  simplification. Use Triangle Inference on those three.

We found no reason to change the earlier advice for individual Entity questions
or for large balanced Collections without repeated structure. We didn't measure
a single program that tries every shortcut in sequence.

## When the subject is a pair

We kept all 34,691 Entity decisions from the
[word record](../#following-chains). We generated 1,000 questions per trial
asking a pair of words to compare two other words. All four words are distinct.

In the first sample we chose pairs of subjects that had both compared the same
alternatives. In the second we replaced one subject with a random word. Of
48,000 questions in each sample, 27,921 and 116 respectively had a forced
answer. We checked that all four algorithms returned identical answer sets.

| Sample                                     | Ordering and Cuts | Weighted Matching | Agreement then Weighted Matching | Two-Member Matching |
| ------------------------------------------ | ----------------: | ----------------: | -------------------------------: | ------------------: |
| Both members had compared the alternatives |             37.32 |             40.86 |                            11.11 |                9.05 |
| One member chosen at random                |             35.66 |             38.48 |                            39.56 |               21.91 |

Times are median milliseconds for the entire batch including index construction.
Ordering and Cuts used Transitive Closure. The other three used Graph Search.
The [implementation](word_pairs.py) calls Two-Member Matching `Cross`.

When Agreement fails, ordinary Weighted Matching starts the comparison over.
Two-Member Matching checks just the other pairing. Compared with Ordering and
Cuts, the fastest prior method here, that saved a factor of **4.14** [3.99,
4.30] and **1.63** [1.59, 1.69] respectively. In the random sample, trying
Agreement before ordinary Weighted Matching actually cost 3% extra.

These are new Collection questions constructed from recorded individual answers.
The first study's “two pairs” workload had an individual subject choosing
between two pairs. Two-Member Matching doesn't apply there.

[Raw word trials](word_pairs.csv)

### Does it matter how we follow the paths?

We [repeated the pair comparison](dense_pairs.py) on the original study's dense
record of 9,024 decisions about 96 Entities. Each question uses four randomly
chosen distinct Entities. Here both general methods use Transitive Closure. We
tried Two-Member Matching with each index.

| Questions | Ordering and Cuts (ms) | Weighted Matching (ms) | Two-Member Matching with Graph Search (ms) | Two-Member Matching with Transitive Closure (ms) |
| --------- | ---------------------: | ---------------------: | -----------------------------------------: | -----------------------------------------------: |
| 1         |                   4.61 |                   4.62 |                                       2.96 |                                             4.60 |
| 128       |                   5.18 |                   5.44 |                                     186.17 |                                             4.75 |

For one question, searching as needed was fastest. For 128, using Transitive
Closure made Two-Member Matching **38.90** times as fast [37.51, 40.94]. With
the same index the gain over Ordering and Cuts was much smaller, a factor of
**1.086** [1.081, 1.097]. The index choice mattered more than the matching
procedure on this batch.

[Raw dense pair trials](dense_pairs.csv)

## When several decisions concern the same alternatives

We gave 64 subjects independent preferences about two alternatives. Each subject
and a partner tied as a pair. We recorded either the subject's preference or the
partner's opposite preference. That gave us 128 decisions. Each of the 48
questions per trial had a nested Collection of eight subjects. On a miss, seven
favored one alternative and one favored the other. The magnitudes can vary
independently, so all three answers are possible there.

[Agreement](agreement.py) looks up the required members recursively. `Forward`
uses only Agreement. `Both` can also infer a member's answer from the partner
and the pair. Both build a Linear Feasibility solver only on the first
unanswered question and reuse it thereafter.

| How many questions the two rules settle | Linear (ms) | Forward (ms) | Both (ms) | Linear time / Both time |
| --------------------------------------- | ----------: | -----------: | --------: | ----------------------: |
| All, with member answers given          |       26.37 |        0.155 |     0.170 |    154.7 [149.3, 160.4] |
| All, with only partner answers given    |       26.43 |        26.75 |     0.193 |    136.2 [131.5, 140.6] |
| Half, with only partner answers given   |       26.71 |        27.04 |     15.00 |       1.79 [1.78, 1.80] |
| None                                    |       26.97 |        27.26 |     27.32 |    0.986 [0.982, 0.989] |

If we already have all the needed individual answers, forward Agreement alone
was fastest. If we need to recover those answers, the reverse step makes the
difference. With no local proofs the two rules cost about 1.5%.

### Cancel first, then use both directions

We [repeated the partner experiment](composed.py) with a different common member
T around each comparison. For example, we replaced A comparing B and C by
$(A,T)$ comparing $(B,T)$ and $(C,T)$. The implementation looks for Agreement
with individual alternatives. Cancellation exposes B and C again. The following
columns give the median time of Linear Feasibility divided by the time with each
change.

| Questions settled locally | Both directions alone | Cancellation alone | Cancellation then both directions |
| ------------------------- | --------------------: | -----------------: | --------------------------------: |
| All 48                    |                  1.00 |               1.02 |              107.0 [100.9, 111.3] |
| 24                        |                  1.00 |               1.02 |                 1.82 [1.80, 1.83] |
| None                      |                  1.00 |               1.02 |              1.004 [0.996, 1.011] |

Even against cancellation alone, combining the procedures won by **104.9**
[99.0, 109.2] when all 48 had local proofs. When none did, cancellation alone
won by about 1.7%. The combined result in that last row was indistinguishable
from direct Linear Feasibility after adjustment.

[Raw Agreement trials](agreement.csv) and [raw combination trials](composed.csv)

## When cancellation changes the solver

We used 840 individual decisions on 30 Entities from the
[original generator](../cases.py). We tested [cancellation](cancellation.py) on
both the questions and the decisions.

| Change to the input                                                          | Baseline           | With cancellation                | Baseline time / new time |
| ---------------------------------------------------------------------------- | ------------------ | -------------------------------- | -----------------------: |
| Same eight-member Collection around all participants in each of 96 questions | Ordering and Cuts  | Strip before expansion           |        1.57 [1.51, 1.60] |
| Same 96-question design without that Collection                              | Ordering and Cuts  | Check anyway                     |     0.946 [0.906, 0.982] |
| Three common Entities regrouped differently in every decision, 24 questions  | Linear Feasibility | Reduce and use Ordering and Cuts |     13.78 [12.35, 15.98] |

For the third row, expanding the squared distances leaves a single term on each
side of every decision with the same multiplicity. That lets us use a graph
again. We also added an 841st decision that couldn't be reduced. Retaining the
first 840 reductions for Linear Feasibility was **1.30** times as fast [1.11,
1.50] as throwing them away and starting over. Compared with going straight to
Linear Feasibility, the advantage was less certain (1.21 [0.978, 1.46], adjusted
$p=0.033$).

[Raw cancellation trials](cancellation.csv)

## When the drawing matters

### Count the remaining Entities

[Triangle Inference](triangle.py) replaces Hybrid's solver on a three-Entity
component with one-variable tests. Hybrid already uses the triangle inequality
in squared distances and a general polynomial solver for this case. Both methods
simplify and discard disconnected decisions.

| Decisions and questions per trial                                  | Hybrid (ms) | Triangle (ms) | Hybrid time / Triangle time |
| ------------------------------------------------------------------ | ----------: | ------------: | --------------------------: |
| One balanced decision, eight unbalanced questions                  |       19.76 |         0.303 |        65.77 [47.26, 73.12] |
| Four mixed decisions, eight questions                              |       19.35 |         0.818 |        23.24 [21.18, 26.04] |
| Seven Entities reduced to three, one question allowing two answers |        3.09 |         0.204 |        15.33 [14.64, 16.54] |

The last case embeds the paper's example in a common Collection and adds six
unrelated decisions. The results say nothing about seven Entities that all
remain connected after simplification.

[Raw triangle trials](triangle.csv)

### Check for alternatives that coincide

We asked two subjects in each of four groups to compare an Entity with a nested
midpoint. Each group had three decisions. Either the decisions made the
alternatives coincide or all three answers were possible. We compared
[Coincident Marks](marks.py) with a version of Hybrid that also expands the 12
decisions just once for all eight questions.

| Forced coincidences | Cached Hybrid (ms) | With Coincident Marks (ms) | Cached time / new time |
| ------------------- | -----------------: | -------------------------: | ---------------------: |
| 8 of 8              |              29.15 |                      0.357 |   81.37 [77.12, 86.42] |
| 2 of 8              |              32.24 |                      25.10 |      1.27 [1.25, 1.30] |
| 0 of 8              |              33.20 |                      33.40 |   0.992 [0.989, 0.997] |

Caching alone saved about 3% even in the last row. Without the cache-only
control we'd have credited the coincidence check with a gain on misses.

[Raw coincidence trials](marks.csv)

### Try a bounded amount of Linear Elimination

In a chain each neighbor is at least twice as far from A as the preceding one. A
compares the first neighbor with the midpoint of A and the midpoint of A and the
last neighbor. The chain determines the result, including ties for some
four-Entity cases.

[Linear Elimination](elimination.py) projects the linear conditions onto the
difference of the two sums. It stops if more than 24 distance variables are
involved or if a step would exceed the limit of 64 bounds or bound pairs. If it
stops or fails to force an answer, Hybrid gets the remaining time. Each method
has 250 ms for one question.

- With four Entities, both completed all 48 trials. Elimination saved a factor
  of **28.74** [23.95, 32.38].
- With seven Entities, Elimination finished **48 of 48** with a median of 0.156
  ms. Hybrid alone finished **0 of 48** (adjusted $p<10^{-12}$). Its uncapped
  running time is unknown.
- On mixed four-Entity cases and the embedded two-answer cases, both completed
  every trial. Neither timing difference was significant (adjusted $p=1$ for
  each).

[Raw elimination trials](elimination.csv)

## What the measurements establish

The [runner](runner.py) discarded one warm-up and randomized workload and method
order in each of 48 blocks per experiment. Each method got a fresh index and
identical questions within a pair. We timed setup and answering, excluding
generation, validation and imports. Each experiment ran on one pinned logical
CPU of an AMD Ryzen 9 9950X under Linux with Python 3.13.15 and Z3 4.16.0. Some
experiments ran concurrently on separate cores. Compare methods within a row.

Across 25 workloads there were 132,000 question occurrences. All completed
methods agreed on the full answer set for each question they both answered. The
two pair experiments compared the four methods against one another. The other
generators also supplied exact expectations or drawing witnesses. The
seven-Entity chain had an independent expected answer even when Hybrid timed
out. A timeout supplies no answer.

The [analysis](compare.py) checks the pairs and reports
[all 76 timing comparisons and four completion comparisons](comparisons.csv).
Ratios are medians of paired total times. Above one favors the second method.
Brackets give distribution-free 95% simultaneous intervals for the median ratios
using Bonferroni across the 76 timing comparisons. We charged each timeout 250
ms in the CSV. This gives a budgeted cost ratio only.

Two-sided exact paired sign tests for time and exact McNemar tests for
completion omit ties. Holm adjustment covers all 80 tests together. The
intervals and tests use different corrections, so their cutoffs may differ. The
sampling unit is the independently generated batch. The word trials resample a
single fixed corpus. The controlled cases deliberately vary how often a shortcut
works. They don't estimate how often it will work in an application. These tests
compare our implementations on static records. We didn't time the production
Space AI program or incremental updates.

## Reproduction

Run from the repository root. In the raw files the bits 1, 2 and 4 of each digit
in `masks` mean the first preference, a tie and the second preference. An empty
field marks a timeout.

```bash
D=ai/inference/experiments/algorithms/combinations
M=ai.inference.experiments.algorithms.combinations
python3 -m "$M.compare" | cmp - "$D/comparisons.csv"
uv run --locked --group gcd-search python -m unittest discover -s "$D"
```

To collect new timings, choose an available CPU and use the same
[Space AI snapshot](../#following-chains). A fresh output directory protects the
recorded measurements.

```bash
export INFERENCE_RESULTS=$(mktemp -d)
for run in triangle agreement cancellation elimination marks composed dense_pairs
do
  taskset -c 8 uv run --locked --group gcd-search python -m "$M.$run"
done
taskset -c 8 uv run --locked --group gcd-search python -m "$M.word_pairs" "$HOME/projects/space-ai/space/words.csv"
python3 -m "$M.compare" > "$INFERENCE_RESULTS/comparisons.csv"
```
