# How many judgments force one particular answer?

In Pythia-70M's input table, is `orange` nearer to `human` or to `train`?
Withhold that question and allow every other comparison among the 15
[tokens](../../behavior/failed/judgments/words.py). A shortest proof uses four
other answers.

1. For human, orange is nearer than bed.
2. For bed, human is nearer than apple.
3. For apple, bed is nearer than train.
4. For train, apple is nearer than orange.

Together they force orange to favor human. We can see this by writing the
[Ordering](../../../../../space/space_from_reason_alone.md#41-ordering) of the
five differences, using the same difference at either endpoint.

$$
D(\text{orange},\text{human})
< D(\text{human},\text{bed})
< D(\text{bed},\text{apple})
< D(\text{apple},\text{train})
< D(\text{train},\text{orange}).
$$

No chain of two or three available answers suffices. This result concerns the
measured geometry. The words need have no corresponding relationship in ordinary
language.

## A tight bound

Take the [paper's](../../../../inference.md#discovering-a-particular-answer)
consistent universe of $n\ge3$ Entities. Allow every other Similarity answer as
a possible premise, with no numerical distances or coordinates. **If the target
answer is inferrable, a shortest proof uses between 2 and $n-1$ other answers.**
Both extremes are attainable.

Make each unordered pair of Entities a vertex. For each available judgment draw
an arrow from the nearer difference to the farther one. Draw both directions for
a tie. Remove the target question in both directions.

- A path containing a strict step forces a strict answer. A path of ties forces
  equality.
- If no path exists in either direction, the two differences can be ordered
  either way or tied. Contract the ties and extend the resulting partial order.
  Each extension is [realizable](../identification/).
- Every sufficient set of premises must therefore include a path. The length of
  a shortest path is the minimum number of other answers needed. It must use at
  least two since the direct question was withheld.

Write a shortest path as $e_0,e_1,\ldots,e_k$, where each $e_i$ is an unordered
pair of Entities. Suppose $k\ge3$. Two nonconsecutive pairs on the path cannot
share an Entity, except for $e_0,e_k$. If they did, the corresponding judgment
would be available. Its direction agrees with the path by consistency, so it
would give a shortcut. This also works across a run of ties.

Now join the path ends using their common Entity. The $k+1$ successive
intersections around this cycle must all be different. A repeated Entity would
belong to two nonconsecutive pairs on the cycle. Thus $k+1\le n$. The case $k=2$
already satisfies the bound.

For sharpness take the edges of a simple cycle on all $n$ Entities, place them
in strict increasing order around the cycle and put every remaining difference
above them. Withhold the comparison of the first edge with the last. No larger
difference can lead back down to the last edge. Among the cycle edges, only
successive ones meet apart from the missing question. All $n-1$ steps are
needed. Two steps are attained by an ordered triangle with the comparison of its
extremes withheld.

The upper bound uses **availability of all other answers**. If only a particular
subset is available, even a valid shortcut may be missing. A proof in the
[saved CSV](evidence/) may therefore take more steps. The bound counts the
answers used in a proof once found. It leaves the
[search cost](../../../heuristic/) open.

## Individual necessity and the minimum set

A Necessary answer cannot be deduced even from every other answer. This property
is independent of which algorithm selects a minimum set.

- With no ties, the Necessary answers are precisely the covers of the order on
  differences. They give the unique minimum set.
- With ties, a tied judgment is Necessary exactly when deleting that edge
  disconnects its endpoints in the graph of ties. A strict judgment is Necessary
  exactly when it is the only question realizing a cover between two groups of
  tied differences. Any other question realizing that cover supplies an
  alternative path through ties.

When all three Entities answer `equal`, any two judgments force the third. The
minimum is two, and no one answer is Necessary. The same phenomenon occurs in
**57 of the 3,147** four-Entity universes. Each of those 57 requires five
premises and has no individually Necessary answer. Dropping all individually
inferrable answers at once can discard the entire proof.

## Measured shortest proofs

We used the same [checkpoint tables and token lists](README.md) as the column
deletion tests. The measured comparisons are all strict. For each target, all
other judgments are available directly. Different proofs may use one another's
conclusions.

| Tokens | Model                 | Necessary | 2 steps | 3 steps | 4 steps | 5 steps | 6 steps | 7 steps | 8 steps | 9 steps | 10 steps |
| -----: | --------------------- | --------: | ------: | ------: | ------: | ------: | ------: | ------: | ------: | ------: | -------: |
|     15 | Pythia-70M            |       167 |   1,186 |      10 |       2 |       0 |       0 |       0 |       0 |       0 |        0 |
|     15 | SmolLM2-135M          |       161 |   1,187 |      13 |       4 |       0 |       0 |       0 |       0 |       0 |        0 |
|     15 | SmolLM2-360M-Instruct |       160 |   1,190 |      12 |       2 |       1 |       0 |       0 |       0 |       0 |        0 |
|     15 | GPT-2                 |       160 |   1,186 |      18 |       0 |       1 |       0 |       0 |       0 |       0 |        0 |
|    120 | Pythia-70M            |    13,329 | 828,557 |     329 |     148 |      93 |      38 |      19 |       7 |       0 |        0 |
|    120 | SmolLM2-135M          |    13,204 | 828,521 |     481 |     145 |     112 |      38 |      13 |       4 |       1 |        1 |
|    120 | SmolLM2-360M-Instruct |    13,208 | 828,580 |     403 |     150 |     114 |      33 |      19 |       8 |       3 |        2 |
|    120 | GPT-2                 |    13,064 | 828,531 |     579 |     141 |     138 |      32 |      22 |       9 |       2 |        2 |

Most questions can be answered by two other judgments at the same anchor. The
interesting cases are consecutive neighbors at the anchor, where every proof
needs another anchor.

[The calculation](particular.py) counts nonconsecutive alternatives at each
anchor as two steps, then does a breadth-first search with the direct question
removed for consecutive alternatives. Above 15 tokens it skips the search for
known strict covers. [Independent tests](test_basis.py) enumerate the possible
answer sheets for three and four Entities. For each individual question they
check whether the other answers allow a change, and if they exclude a change,
search subsets in order of increasing size. The resulting minima agree with the
shortest chains. The tests also construct the extremal cycle at every size from
3 through 16.

The first command reproduces the opening proof using the saved premises alone.
Only the last command needs the four checkpoints.

```sh
uv run --locked --group inference python -m ai.inference.experiments.compression.tokens.learn ai/inference/experiments/compression/tokens/evidence/pythia.csv --ask orange human train
python3 -m unittest ai.inference.experiments.compression.tokens.test_basis
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.compression.tokens.scale pythia smol instruct gpt2 --particular
```
