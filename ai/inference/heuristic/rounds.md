# How does the number of rounds affect the number of questions?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Let $Q_r(n)$ be the minimum number of individual Similarity questions that
guarantees every answer on $n$ Entities in at most $r$ rounds. We start with no
knowledge. Each round can use every answer from earlier rounds. Its size is
unrestricted. We count the total questions across all rounds.

**For each fixed number of rounds $r$, the power of $n$ is $2+1/r$.** There are
additional logarithmic factors for deterministic strategies. A randomized
strategy that always finishes correctly can avoid them in its expected question
count on every fixed input.

| Rounds | Deterministic worst case, ignoring logarithmic factors | Optimal worst-input expected count with randomness |
| -----: | -----------------------------------------------------: | -------------------------------------------------: |
|      1 |                                                  $n^3$ |                                      $\Theta(n^3)$ |
|      2 |                                              $n^{5/2}$ |                                  $\Theta(n^{5/2})$ |
|      3 |                                              $n^{7/3}$ |                                  $\Theta(n^{7/3})$ |
|      4 |                                              $n^{9/4}$ |                                  $\Theta(n^{9/4})$ |

The [two-round note](two_rounds.md) gives a direct proof that a single chance to
adapt lets us ask a vanishing fraction of all questions. Here we use results on
sorting in rounds to narrow the gap between the bounds.

## Why sorting gives both bounds

For an upper bound, sort all $n$ lists of $n-1$ alternatives concurrently. One
sorting comparison is one permitted question. Break ties by label to run a
strict sorting algorithm, keeping the actual answers. Every adjacent pair in the
final strict order must have been compared, since swapping an unasked adjacent
pair would leave all answers unchanged. Hence we can restore the ties from the
comparisons between consecutive entries.

For a lower bound, split the Entities into $a=\lfloor n/2\rfloor$ on the left
and $b=n-a$ on the right. Give each left Entity a separate interval in the
ordering of differences, containing its $b$ differences to right Entities. Put
all other differences in a fixed order outside those intervals.

For example, with Alice and Bob on the left and Carol, David and Eve on the
right, we have to sort both $AC,AD,AE$ and $BC,BD,BE$. Put every member of the
first triple before every member of the second. Asking Carol about Alice and Bob
will tell us nothing about either internal ordering.

Each interval can have any strict internal order. A legal question either
compares two entries of a single interval or has a predetermined answer. We have
embedded $a$ independent sorting problems in one universe.

For deterministic algorithms the worst-case costs of those problems add. In each
interval choose an answer pattern for this batch that leaves the largest minimum
worst-case cost for its remaining rounds. The cost of this batch plus that
remaining cost is at least the current optimum in the interval. Those choices
are simultaneously consistent because the intervals are independent. Summing
over intervals and rounds proves the claim.

Thus if $S_r(m)$ is the deterministic cost of sorting $m$ distinct items in at
most $r$ rounds, then

$$
a S_r(b) \le Q_r(n) \le n S_r(n-1).
$$

## Deterministic guarantees

For fixed $r\ge 2$,
[Alon and Azar's lower bound](https://doi.org/10.1137/0401028) and
[Bollobás's upper bound](https://doi.org/10.1016/0012-365X(88)90190-2) give the
following bounds after applying the reduction above. The constants can depend on
$r$.

$$
\begin{aligned}
Q_r(n) &= \Omega\!\left(n^{2+1/r}(\log n)^{1/r}\right), \\
Q_r(n) &= O\!\left(
n^{2+1/r}\frac{(\log n)^{2-2/r}}{(\log\log n)^{1-1/r}}
\right).
\end{aligned}
$$

In particular, with two rounds we need at least order $n^{5/2}\sqrt{\log n}$
questions and can guarantee completion with order
$n^{5/2}\log n/\sqrt{\log\log n}$. These bounds leave a gap. Even the upper
bound divided by the total number of questions approaches zero.

## Randomized strategies

Consider the largest expected count over all fixed universes. Only the
algorithm's choices are random. The procedure must recover the correct answers
in at most $r$ rounds on every run.

### An algorithm that attains the bound

Use the
[randomized sorting algorithm of Alon and Azar, Theorem 3.1](https://www.tau.ac.il/~nogaa/PDFS/Publications2/Tight%20complexity%20bounds%20for%20parallel%20comparison%20sorting.pdf)
on each list. For a group of $m$ entries with $s$ rounds left, finish
immediately if there is at most one entry. If $s=1$, compare every pair.
Otherwise choose $\lceil m^{1/s}\rceil-1$ distinct references uniformly at
random. Compare each reference with every other entry, including the other
references, in one batch. Ask each pair only once.

These answers order the references and place every other entry into a gap
between or beyond them. Sort all gaps concurrently with $s-1$ rounds left. The
theorem gives $O_r(m^{1+1/r})$ expected questions for one initial list. Summing
over lists gives $O_r(n^{2+1/r})$.

### Why fewer questions cannot suffice in expectation

Choose independent uniform permutations inside the $a$ intervals above. Focus on
one interval. Fix all the other permutations and the random choices of the
algorithm. Outside answers can now be simulated for free. The strategy must
still distinguish all $b!$ possible orders inside the interval.

In a batch of $q$ comparisons on $b$ entries, direct each edge from the smaller
entry to the larger one. The counts of incoming arrows determine the whole
orientation. If two orientations had identical counts, the edges on which they
differ would have equal incoming and outgoing counts at each vertex. Any
nonempty such set contains a directed cycle, impossible in a strict order.

An entry incident to $d$ comparisons has at most $d+1$ possible counts. The
degrees sum to $2q$. By the arithmetic-geometric mean inequality the batch
therefore has at most $(1+2q/b)^b$ outcomes.

If the mean number of comparisons in this interval is $T$, at least half the
orders finish in at most $2T$ comparisons. Keep just these paths through the
decision tree. At each step follow the child containing the most retained
orders. To end with a single order, the product of the outcome bounds along that
path must be at least $b!/2$. Applying the same inequality to the $r$ batch
sizes along the path, padding with empty rounds, gives

$$
\frac{b!}{2} \le \left(1+\frac{4T}{rb}\right)^{rb}.
$$

Since $b!\ge (b/e)^b$, this yields $T=\Omega_r(b^{1+1/r})$ for fixed $r$.
Average over the choices we fixed, then sum over the $a$ intervals. At least one
input therefore costs $\Omega_r(n^{2+1/r})$ in expectation, matching the
randomized upper bound.

All fixed-round results here concern large $n$ with $r$ held constant. They
imply that no fixed number of rounds achieves the fully adaptive $O(n^2\log n)$
question count for arbitrarily large universes. Substituting a growing $r$
directly into the fixed-round estimates would ignore their dependence on $r$.
