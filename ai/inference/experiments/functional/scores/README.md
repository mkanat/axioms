# Storing all individual answers as scores

At one million Entities we can store all the individual answers in **22 bits per
unordered pair**, including ties. This is an archive format. Recovering the
answers can be expensive. It also gives up the original rank numbers and any
extra information about disjoint pairs.

For instance, suppose AB and CD have the two lowest ranks and every other pair
has a higher rank. Interchanging the ranks of AB and CD changes the rank list.
Every question with an individual subject and two individual alternatives still
has the same answer. The scores below are identical in both cases.

## Computing the scores

Start with a complete, symmetric table of ranks on $n$ Entities. Lower means
closer. Make a graph with one vertex per unordered pair. Two vertices are
neighbors when the pairs share an Entity. Each graph edge represents one
individual question, counting reversed alternatives once.

Each vertex $i$ has $D=2(n-2)$ neighbors. Store

$$
z_i=\sum_{j\sim i}\operatorname{sign}(r_i-r_j).
$$

In words, count how many neighboring pairs have a lower rank and subtract how
many have a higher rank. A tie contributes zero. Store $z_i+D$ as an unsigned
integer with $\lceil\log_2(2D+1)\rceil$ bits.

We can compute the scores without listing every question. For each subject, sort
its alternatives by rank. A group of tied alternatives with $a$ entries before
the group and $b$ after it contributes $a-b$ to each corresponding pair. Add the
contributions from both endpoints. Comparison sorting takes $O(n^2\log n)$ total
time and $O(n)$ temporary entries beyond the input and output.

## Decoding without ties

If there are no ties between neighbors, store just the number with a lower rank.
This takes $\lceil\log_2(D+1)\rceil$ bits per pair. Direct every edge from the
lower rank to the higher one. The stored counts are indegrees.

Take a vertex with count zero. All its remaining neighbors have higher rank.
Remove it and decrement each remaining neighbor's count. Repeat until the graph
is empty. This gives a valid ordering since every remaining subgraph has a
vertex of minimum rank.

With ties this rule fails. For four Entities, give AB rank zero and all other
pairs rank one. Now give CD rank zero and all other pairs rank one. In both
cases AB and CD have count zero, and the remaining four pairs have count one
each. Yet A first favors B over C and then ties them.

## Decoding with ties

We assume that the scores came from a valid table. Send one unit of flow along
every strict edge from the lower rank to the higher rank, and zero along every
tie. At each vertex, incoming flow minus outgoing flow is exactly its score.

Only the scores are available to the decoder. It can recover the answers as
follows.

1. Give each edge capacity one in each direction. Find any integral flow with
   the prescribed net inflows $z_i$. For example, connect a new source to each
   negative-score vertex with capacity $-z_i$, and each positive-score vertex to
   a new sink with capacity $z_i$. Use augmenting paths to saturate these
   capacities, then discard the new source and sink. The flow above shows
   feasibility.
2. Cancel opposite flows. Direct each edge with nonzero flow in the flow's
   direction. Give each edge with zero flow both directions.
3. Find the strongly connected components. Two adjacent vertices in the same
   component tie. Edges between components point toward the higher rank.
   Numbering components in topological order gives one compatible rank list.

To see why the decoder works, take any net flow from step 2 and let $f_{ij}$ be
its signed value from $i$ to $j$, using $i<j$ to count each edge once. The
original ranks satisfy

$$
\sum_{i<j,\ i\sim j} f_{ij}(r_j-r_i)
=\sum_i z_i r_i
=\sum_{i<j,\ i\sim j}|r_j-r_i|.
$$

The first equality collects the flow at each vertex. The second follows from the
score definition. Since $|f_{ij}|\le 1$, every term on the left must achieve its
individual maximum. Thus every strict comparison carries one unit in the correct
direction.

Subtracting those forced flows leaves balanced flow on ties. Every remaining
nonzero arc lies on a directed cycle, since a balanced finite flow decomposes
into cycles. Every zero edge has both directions. Thus the endpoints of each tie
lie in one strongly connected component. No directed cycle can use a strict
edge, since ranks never decrease along a directed path. This proves the stated
decoding rule.

This is an application of the relation between graph orientations and net degree
vectors described by
[Zaslavsky, Section 4](https://people.math.binghamton.edu/zaslav/Tpapers/osg.eujc.pdf#page=9).
For related flow constructions see
[Bang-Jensen and Gutin, Section 11.7.1](https://bpb-us-w2.wpmucdn.com/u.osu.edu/dist/0/72768/files/2020/02/DIGRAPHS-2.pdf#page=70).

## Storage and decoding costs

|  Entities |                    Strict counts |             Scores allowing ties |
| --------: | -------------------------------: | -------------------------------: |
|     6,119 |        14 bits, 32,756,537 bytes |        15 bits, 35,096,290 bytes |
| 1,000,000 | 21 bits, 1,312,498,687,500 bytes | 22 bits, 1,374,998,625,000 bytes |

Sizes include only the packed payload. For comparison, an arbitrary complete set
of individual answers can require
[at least 1.11 TB](../../algorithms/compiler/dense/#capacity-at-one-million-entities)
in the worst case at one million Entities. In the two 6,119-word experiments,
ranks already fit in four bits each. Keep that cheaper representation.

The graph for a million Entities has 499,998,500,001,000,000 edges. The explicit
flow decoder would be impractical on one machine. Even the strict decoder visits
every edge in a direct implementation. Comparing the scores themselves can give
the wrong answer. This construction bounds how much data we need to retain,
without establishing a fast lookup scheme.

## Exhaustive check on four Entities

The following Python check uses NetworkX 3.7. Six ranks from zero through five
can represent every ordering of the six pairs, including all ties. Across all
46,656 lists, there were 426 strict answer sheets and 3,147 answer sheets in
total. The decoder matched every sheet. Storing counts of strictly shorter
neighbors alone gave only 2,628 different codes.

```python
from itertools import combinations, product
import networkx as nx

pairs = list(combinations(range(4), 2))
edges = [(i, j) for i, j in combinations(range(6), 2) if set(pairs[i]) & set(pairs[j])]


def decode(score):
    graph = nx.DiGraph()
    for i, demand in enumerate(score):
        graph.add_node(i, demand=demand)
    for i, j in edges:
        graph.add_edge(i, j, capacity=1)
        graph.add_edge(j, i, capacity=1)
    flow = nx.min_cost_flow(graph)
    signs = [flow[j][i] - flow[i][j] for i, j in edges]
    for (i, j), sign in zip(edges, signs):
        if sign:
            u, v = (i, j) if sign > 0 else (j, i)
            graph.remove_edge(u, v)
    components = nx.strongly_connected_components(graph)
    group = {i: k for k, members in enumerate(components) for i in members}
    return [0 if group[i] == group[j] else sign for (i, j), sign in zip(edges, signs)]


decoded = {}
strict = {}
counts = set()
for ranks in product(range(6), repeat=6):
    score = [0] * 6
    smaller = [0] * 6
    answers = []
    for i, j in edges:
        x = (ranks[i] > ranks[j]) - (ranks[i] < ranks[j])
        score[i] += x
        score[j] -= x
        smaller[i] += x == 1
        smaller[j] += x == -1
        answers.append(x)
    key = tuple(score)
    if key not in decoded:
        decoded[key] = decode(score)
    assert decoded[key] == answers
    counts.add(tuple(smaller))
    if 0 not in answers:
        assert strict.setdefault(tuple(smaller), answers) == answers
print(len(strict), len(decoded), len(counts))
```
