# Can we choose the fastest Similarity algorithm automatically?

**Choose the method for the actual questions.** On the same 34,691 Space AI
decisions, 3,000 individual questions favored Graph Search. For 3,000 questions
with half involving Collections, Transitive Closure won. Even a single question
about two Collections of eight could justify computing the whole reachability
table on a dense record.

We implemented a selector for the [algorithms paper](../../../../algorithms.md).
We measured the cost of inspecting the decisions, choosing the method, building
its index and returning **every possible answer**. We also tested two ways to
[run inference on an integrated GPU](#does-the-gpu-help) and compared
[multicore vector instructions](vector/) with ordinary graph search.

## What would we use?

- When we know every question is about individual Entities, call Graph Search or
  Transitive Closure directly. For a pair comparing two other Entities, call
  Two-Member Matching on that same graph.
- For a batch of different kinds of questions, use [Batch](batch.py). It looks
  at the shapes of the questions before paying for an index.
- When questions arrive one at a time, [Promote](promote.py) can switch indexes
  when nesting first appears. Give it an estimate of the question count. A
  mistaken estimate affects the cost.
- For arbitrary Collection decisions, simplify first. Keep any comparisons the
  graph can prove. Try Agreement when alternatives recur. Use the remaining
  decisions to choose between a linear, three-Entity or general geometric test.

Here is an example with the first two decisions in the
[word record](../#following-chains). Each Entity has an integer ID. A tuple
denotes a Collection. An answer of −1 favors the first alternative, 0 is a tie
and 1 favors the second.

```python
from ai.inference.experiments.algorithms.selection.batch import batch

cat, kitten, lion, dog = range(4)
facts = [(cat, kitten, lion, -1), (cat, dog, lion, 1)]
questions = [(cat, kitten, dog), ((cat, lion), kitten, dog)]
model = batch(facts, questions)
for question in questions:
    print(model.answer(*question))
```

The first answer is forced. All three answers to the second question are
possible. The program receives no distances.

## What changed when we tested the whole procedure?

Our first [selector](dispatch.py), **Select**, uses the size of the batch and a
density estimate to choose a graph index. **Rules** adds a repeated inference
pass on unresolved mixed records. **Adaptive** checks the first question for
nesting, raises the density threshold and uses more selective rules on mixed
records. None of these three sees the rest of the questions.

On a [mixed word batch](words.py) of 1,000 questions, Adaptive took 24.19 ms
including setup. Weighted Matching with Graph Search took 34.86 ms. Ordering and
Cuts with Transitive Closure took 39.36 ms. On batches of one kind, calling the
applicable specialist directly saved work. Adaptive took 1.06 to 1.15 times as
long as direct Search or Two-Member Matching across the four individual and pair
samples.

We used the first trials to identify three problems, then tried changes on fresh
draws.

### One expensive question can arrive last

On dense graphs, matching nested Collections can require many searches. In one
trial design each batch contained just four questions, one each about
individuals, a pair, disjoint distances and nested Collections. Adaptive could
choose Search three questions before it saw the expensive one.

In a [second experiment](promote.py), switching to Closure when the nested
question arrived made these batches 15.2 times as fast for 48 Entities and 20.5
times as fast for 72. Switching even for an individual comparing two simple
pairs cost extra when that question came last.

If the whole batch is available, we can avoid building the first index. Here are
[fresh trials](batch.csv) including the time to preview the questions. All times
in this study are median milliseconds per batch. The ratios are medians of
paired ratios with simultaneous 95% intervals.

| Four questions                                   | Adaptive | Promote | Batch | Adaptive time / Batch time |
| ------------------------------------------------ | -------: | ------: | ----: | -------------------------: |
| Dense, 56 Entities, including nesting            |    38.79 |    2.88 |  1.90 |        19.92 [1.05, 38.11] |
| Sparse, 112 Entities, including nesting          |     0.27 |    0.27 |  0.27 |          1.00 [0.88, 1.13] |
| Dense, 64 Entities, ending with two simple pairs |     2.84 |    2.85 |  2.88 |          0.99 [0.96, 1.02] |

Always choosing Closure took 2.27 ms in the last row. There's still room to
improve the choice for small Collections.

### The useful life of an index matters

We [reused each index](reuse.py) for one, three or six independently sampled
batches on the unchanged word record. Each 1,000 questions included 500
individual questions with two-step answers, 400 pair-subject questions, 50
disjoint comparisons and 50 comparisons between Collections of four. This is a
constructed workload. The mix in an application may differ.

| Questions per index | Search | Closure | Search time / Closure time |
| ------------------- | -----: | ------: | -------------------------: |
| 1,000               |  21.70 |   34.58 |          0.63 [0.50, 0.75] |
| 3,000               |  48.84 |   37.59 |          1.25 [1.07, 1.51] |
| 6,000               |  93.99 |   41.34 |          2.27 [2.11, 2.63] |

On fresh batches of 3,000, Batch chose Closure for the mix and Search for
individual questions. It took 40.34 ms for the mix against Adaptive's 48.72 ms
(adjusted $p=0.012$). It took 20.81 ms for individual questions against 36.39 ms
if forced to use Closure.

### One extra decision can hide an entire graph

We ordered all 120 distances among 16 Entities using 119 decisions. Then we
added one Collection decision comparing sums. Adaptive sent the whole record to
Linear Feasibility. [Retain](retain.py) kept the graph and used it whenever it
forced an answer. Every unresolved question still went to the full solver.

On 24 questions Retain took 0.54 ms against 7.18 ms for Adaptive, a paired gain
of 13.42 [12.82, 14.06]. Keeping only 60 of the 119 orders left no clear
advantage. We included this shortcut in Batch. On a fresh complete ordering with
the extra decision, Batch took 0.62 ms against Adaptive's 8.10 ms.

## How much should we use the rules?

[Balanced trials](balanced.csv) showed the cost of applying rules
indiscriminately. When graph paths and Agreement settled all 24 questions,
Adaptive took 0.38 ms, Select 10.17 ms and Rules 25.58 ms. Calling the
specialized graph and Agreement combination directly took 0.11 ms. On random
balanced records, Linear Feasibility alone took 2.62 ms against Adaptive's 3.16
ms.

On [questions with a 250 ms deadline](timed.py), the result depended on whether
the decisions led to another useful inference. Each row counts complete answers
returned in time out of 48 questions.

| Decisions                          | Hybrid | Select | Rules | Adaptive |
| ---------------------------------- | -----: | -----: | ----: | -------: |
| Three Entities on a grid           |     48 |     48 |    48 |       48 |
| Four on a grid                     |     48 |     48 |    48 |       48 |
| Four on a line                     |     47 |     47 |    47 |       47 |
| Five on a grid                     |     34 |     46 |    46 |       46 |
| Four, forced by combining rules    |     48 |     48 |    48 |       48 |
| Four, one preference reversed      |     48 |     48 |    48 |       48 |
| Five, substitution exposes a proof |      2 |      9 |    48 |       48 |
| Four, exactly two answers possible |     48 |     48 |    48 |       48 |
| Total                              |    323 |    342 |   381 |      381 |

On the five-Entity substitution example, Adaptive's completion advantage over
Hybrid survived correction for multiple comparisons ($p<10^{-10}$). On five
random Entities the gain from 34 to 46 was inconclusive after correction
($p=0.089$). The
[earlier dedicated restart experiment](../propagation/#retrying-the-same-drawing-with-different-labels)
used a larger independent sample.

For the four-Entity forced example Adaptive took 0.46 ms against Hybrid's 3.15
ms. Reversing one preference left the answer open and made Adaptive about 13%
slower than Hybrid. Both Adaptive and Rules missed the same three questions as
every other timed method. Separate untimed tests established the answers.

## Does the GPU help?

We tried two operations on the integrated Radeon of a Ryzen 9 9950X. Both
experiments use only individual Entity decisions and questions. We number the
Entities, give each observed unordered pair an ID and merge tied IDs. The
numbers identify the things being compared. We still need the decisions to tell
us which way the comparisons go.

In [Graph Search](gpu/search/), one GPU invocation handles one question. It
returns a three-bit set of possible answers or asks the CPU to finish the
search. Only 118 of the largest word batch needed retries. On dense synthetic
data 93% did.

With a reusable graph we asked all 756,915 distinct questions on the word record
for which both pairs were observed, choosing one orientation each. Both methods
include converting Entity triples to group IDs on the stated number of CPU
cores. GPU time includes transfers and retries.

| CPU cores | C++ Search (ms) | Radeon Search (ms) | Radeon time / CPU time |
| --------: | --------------: | -----------------: | ---------------------: |
|         1 |          15.740 |             13.717 |   0.868 [0.835, 0.901] |
|         4 |           4.758 |              8.138 |   1.711 [1.551, 1.891] |
|        16 |           2.475 |              6.778 |   2.787 [1.536, 3.448] |

The Radeon beat one core on this batch. With 3,000 questions having two-step
proofs, one core took 0.080 ms and the Radeon took 0.302 ms.

In [packed Transitive Closure](gpu/closure/), each GPU invocation computes 32
reachability bits. The GPU built the 92.2 MB word table in 4.81 ms against 5.42
ms for one CPU core. Both needed 30.64 ms of common graph preparation. Including
preparation and answering the questions left a 1–2% GPU advantage on fresh word
batches. One CPU core answered questions faster on an existing table on all four
workloads.

The hardware comparisons use native code and separate experiments. Compare
methods within each experiment. The earlier Python timings also cover Collection
questions and the cost of selecting an algorithm.

## Can we use several CPU cores and vector instructions together?

On a Ryzen 9 9950X we [tested two ways of storing Transitive Closure](vector/).
For words, we can usually fit all the groups reachable from one group into a
single 512-bit register. A vector comparison checks up to 32 group IDs at once.
For dense data we can store the full Boolean matrix and process 16 questions
together.

On 16 cores with the indexes ready, the 756,915 word questions took 1.20 ms with
sparse rows, 1.45 ms with the matrix and 2.83 ms with Graph Search in the same
trial. On 262,144 dense synthetic questions, the matrix won even with
construction included, taking 0.87 ms against 5.16 ms for Search. On 3,000 word
questions with two-step proofs, Search won with construction included. These
tests are for individual Entity decisions and questions only.

## How does Batch choose?

These are experimental cutoffs. For individual decisions let $m$ be the number
of decisions and $n$ the number of Entities in them. We call the record dense if
$m$ is at least $n(n-1)/2$.

1. If there are fewer than six questions, check for a Collection containing
   another Collection. On a dense record, even one such question selects
   Closure.
2. For at least $\max(512,\lfloor m/12\rfloor)$ questions, choose Closure if at
   least a quarter involve Collections.
3. Otherwise [Adaptive](dispatch.py) chooses Closure for at least
   $\max(512,\lfloor m/6\rfloor)$ questions or for at least six questions on a
   dense record. Use Search for the rest.
4. [Reuse that graph](graph.py) for individual comparisons, Two-Member Matching
   and cancellations. For more general balanced questions, use Ordering and Cuts
   with Closure or Weighted Matching with Search.

When the decisions include Collections, the [mixed solver](mixed.py) simplifies
them first. If three quarters or more of the remaining balanced decisions
compare individual distances, Batch can [keep their graph](retain.py) for proofs
on multi-question batches with fewer than 10,000 such comparisons. The other
decisions still apply when the graph leaves the answer open.

Adaptive tries Agreement on balanced batches when the same alternatives occur at
least four times. Two or more Collection ties on an unbalanced record trigger
repeated inference. Remaining balanced problems go to Linear Feasibility. For
the rest, isolate the connected problem and choose Triangle, Hybrid or Restart
according to its size.

The implementation assumes consistent decisions. The mixed solver has a default
budget of 250 ms per question. If an unresolved unbalanced problem would require
expanding coordinates for more than 128 connected Entities, it raises
`TimeoutError` before allocating them. A timeout gives no information about
which answers are possible.

## How did we measure the selectors?

The [design](design.csv) lists 59 workloads. The
[runner](../combinations/runner.py) discards a warm-up, then uses 48 paired
blocks per workload with shuffled workload and method order. Every method in a
block sees the same decisions and questions and builds its own index. The
1,303,104 question occurrences count each input once per block, including
repetitions across blocks. No two completed answer sets disagreed. We also
[replayed](replay.py) the 821,184 Batch and index reuse questions against
separate solvers.

For the eight deadline workloads the 250 ms covers both setup and inference. We
charge the full budget for a miss. The [analysis](compare.py) applies Holm
correction jointly to 478 paired sign tests of time and 77 paired completion
tests. The intervals for median ratios use Bonferroni correction across the 478
timing comparisons. See [all comparisons](comparisons.csv) and the linked GPU
experiments for their separate statistical analyses.

We pinned each Python run to a single core. Some experiments ran concurrently on
different cores. These trials describe one machine, one word snapshot and the
stated synthetic distributions. We chose follow-up workloads after seeing
earlier results and used fresh seeds. The totals give every workload equal
weight, including the substitution example that accounts for 46 of Adaptive's 58
extra completions over Hybrid.

## Reproduction

Run from the repository root. Use an empty output directory for fresh trials.
Adjust the CPU numbers as needed. To check the saved trials instead, leave
`INFERENCE_RESULTS` unset and run the comparison and replay modules, passing the
saved [timed.csv](timed.csv) to the timed module.

```bash
uv sync --locked --group gcd-search
export PYTHONHASHSEED=0
export INFERENCE_RESULTS="$(mktemp -d)"
pkg=ai.inference.experiments.algorithms.selection
words="$HOME/projects/space-ai/space/words.csv"
taskset -c 3 .venv/bin/python -m "$pkg.batches"
taskset -c 4 .venv/bin/python -m "$pkg.words" "$words"
taskset -c 5 .venv/bin/python -m "$pkg.timed"
taskset -c 6 .venv/bin/python -m "$pkg.balanced"
taskset -c 3 .venv/bin/python -m "$pkg.promote"
taskset -c 2 .venv/bin/python -m "$pkg.retain"
taskset -c 4 .venv/bin/python -m "$pkg.reuse" "$words"
taskset -c 2 .venv/bin/python -m "$pkg.batch" "$words"
.venv/bin/python -m "$pkg.compare" > "$INFERENCE_RESULTS/comparisons.csv"
.venv/bin/python -m "$pkg.timed" "$INFERENCE_RESULTS/timed.csv"
.venv/bin/python -m "$pkg.replay" "$words"
```
