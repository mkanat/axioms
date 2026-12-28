# How many questions does it take to discover a universe?

Let $m=\binom n2$. For $n$ individual Entities in unrestricted Euclidean
dimension, the optimal worst-case costs from scratch are

$$
\begin{aligned}
Q_{\mathrm{Similarity}}(n)&=\tfrac12 n^2\log_2 n+O(n^2),\\
Q_{\mathrm{Ordering}}(n)&=n^2\log_2 n+O(n^2).
\end{aligned}
$$

**The full Ordering takes asymptotically twice as many questions as the
individual Similarity sheet.** Each bound holds with arbitrary nesting and also
with the natural direct questions for its target. Individual questions alone
attain the first bound. Comparisons of individual differences, including
disjoint pairs, attain the second. These comparisons can all be asked with three
simple pairs.

The reason is that each difference belongs to just two individual lists. **When
placing a difference in a list, give more room in the search tree to positions
supported by more surviving answer sheets.** Each answer shrinks the very same
set of sheets, whichever list we happen to be working on.

## Starting with some answers

Suppose we already know any consistent set of direct comparisons of individual
differences, including ties. Collapse the known ties into classes. Keep the
known strict inequalities between classes and everything they imply by
transitivity. Call this partial order $P$.

For each Entity $i$, make a list of the distinct classes containing at least one
difference incident to $i$. Sorting these lists settles all individual
questions. For the full Ordering use one list containing all classes. In either
case let

- $H$ count distinct target answer sheets obtained from **strict total
  extensions of $P$**. Count a sheet once, even when several extensions agree on
  every required comparison.
- $r_i$ count the classes on list $i$, and $l_i$ the length of a longest chain
  on that list already ordered by $P$. Put $B=\sum_i(r_i-l_i)$, using just one
  term for the full Ordering.

Then the optimal worst-case number of **additional** questions obeys

$$
\lceil\log_2 H\rceil \leq Q(P) \leq \log_2 H+2B.
$$

The lower bound permits arbitrary Collection questions. The upper bound uses
only comparisons within the lists. On an actual run, we can replace $B$ in the
upper bound by the number of insertions with more than one possible position. An
insertion forced by earlier answers is free.

### Why there are at least this many questions

Every strict extension of $P$ can be realized by a small perturbation of the
squared distances of a regular simplex. There is a relatively open set of such
perturbations within the subspace imposing the known ties. Every Collection
question compares squared distances between marks and therefore asks for the
sign of a linear form on this subspace.

Fix any finite strategy. For each target sheet choose one such perturbation
avoiding the finitely many tie hyperplanes that do not contain the whole
subspace. Every question on these inputs is binary or constant. Thus at least
$\lceil\log_2 H\rceil$ questions are necessary in the worst case.

### How to place one difference

Start each list with a longest known chain. For now assume the true Ordering on
the classes is strict. Insert the remaining classes one at a time, in any order,
keeping a **single** set of surviving target sheets across all lists. For the
individual target, each comparison of two classes on a list can use
representatives sharing that list's Entity.

Suppose $h$ sheets survive. The possible insertion positions, from left to
right, have positive counts $h_1,\ldots,h_k$ summing to $h$. Ignore positions
with zero support. There is a binary search that reaches position $j$ in at most

$$
\log_2(h/h_j)+2
$$

questions. To see this, divide $[0,1)$ into consecutive half-open intervals of
lengths $p_j=h_j/h$. For each interval, take the dyadic cell containing its
midpoint at depth

$$
d_j=\lceil\log_2(1/p_j)\rceil+1.
$$

The cell has length $2^{-d_j}\leq p_j/2$, so it lies entirely inside its
interval. The selected cells are disjoint and in the same left-to-right order as
the positions. Descend by successive halvings, skipping any split with all
surviving cells on the same side. Each genuine split separates an initial group
of positions from the remaining positions. A single comparison with the list
member between the two groups makes that split. Position $j$ is reached in at
most $d_j\leq\log_2(h/h_j)+2$ questions.

Once the position is known, $h_j$ sheets survive. The logarithms telescope over
the entire run, starting at $H$ and ending at one. Each nontrivial insertion
contributes at most two additional questions, proving the bound. Computing the
counts may be expensive. This is a bound on questions asked.

### What if new answers tie?

Break new ties consistently by a fixed ordering of the initial classes, and
retain the real answers. The resulting strict extension of $P$ is among the
possibilities covered by the search. At the end, every required comparison
between distinct classes follows from a directed path of known or queried
comparisons in this strict simulation. Otherwise two strict total extensions
could disagree on it. The actual differences along the path are nondecreasing,
and its endpoints tie exactly when every step tied. This recovers all real
answers, even the ones we never asked about.

## Estimating the number of sheets from scratch

For the individual target, $B=n(n-2)$. Write $H_S$ for the number of strict
individual answer sheets. Then

$$
\frac{m!}{\lfloor n/2\rfloor^m}\leq H_S\leq(2n-3)^m.
$$

For the lower bound, reconstruct a strict Ordering from a sheet, always taking a
remaining minimum. Any two candidates are disjoint differences, since the sheet
already compares differences sharing an Entity. So there are at most
$\lfloor n/2\rfloor$ choices at each of $m$ steps.

For the upper bound, form a graph on the $m$ differences, joining two whenever
they share an Entity. A strict sheet orients each edge from the smaller
difference to the larger one. The orientation is acyclic. It is determined by
the number of incoming edges at each vertex. Indeed, if two orientations gave
the same counts, the edges they disagree on would have equal indegree and
outdegree at each vertex in the first orientation. Following these edges would
produce a directed cycle if any existed. Every vertex has $2(n-2)$ neighbors and
therefore $2n-3$ possible counts.

As $\log_2(m!)=m\log_2 m+O(m)$, both estimates give $\log_2 H_S=m\log_2 n+O(m)$.
The additive cost of the insertions is $O(m)$.

For the full Ordering, $B=m-1$ and $H_O=m!$. Thus $\log_2 H_O=2m\log_2 n+O(m)$,
again with only $O(m)$ additional questions. Substituting $m=n(n-1)/2$ gives the
two estimates above.
