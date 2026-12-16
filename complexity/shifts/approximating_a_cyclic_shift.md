# Conditional Lower Bounds for Approximate Shifts and Average-Case Multiplication

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Given a word and a shift, how much work does it take to **certify any answer
that gets more than half the shifted bits right**? Assume the variable-count
form of Weak #ETH. For every fixed $\gamma<1/2$, a Boolean circuit accepting
only answers within Hamming distance $\gamma n$ of the shift, with at least one
answer available on every input, needs $\Omega_\gamma(n\sqrt{\log n})$ gates.
The witness can choose the answer. Distinct witnesses may give different answers
and the exact shift need never be available.

The bound holds even if only a $2^{-\kappa n}$ fraction of the inputs at each of
polynomially many shifts have an answer, for some $\kappa>0$. It adds over
arbitrarily many words with the same shift and a single total error allowance.
Half the bits is the sharp threshold for this approximation task.

A second version allows **arbitrarily wrong answers**, provided that the total
number of distinct input-output pairs admitted at a shift is at most
$2^{(1+\kappa)n}$. It suffices that one answer within the radius be available on
a $2^{-\kappa n}$ fraction of the inputs. The proof uses many masks and then
fixes a few pairs of input and output bits to eliminate wrong answers.

One consequence concerns ordinary multiplication. Under the same hypothesis, a
circuit of size $o(n\sqrt{\log n})$ gets the full product of two independent
uniform $n$-bit integers right with probability at most $2^{-\Omega(n)}$. This
holds even for any fixed block of a linear number of consecutive product bits,
and also for binary polynomials.

We first bound the spectral price of an arbitrarily weighted subset of a
matching. This removes the need to control how many witnesses give a particular
answer. We then check how the errors are distributed across coordinates in a
constant number of trials. A code with a rotation symmetry turns the resulting
promise into a partial matching. The
[finite shift](../knowing/lean/Knowing/NoisyBatch.lean) and
[integer product](../knowing/lean/Knowing/ProductPrice.lean) inequalities are
checked in Lean under explicit hypotheses on the code and the prices.

## 1. The problem

Move the bit at position $i$ to $i+s$ modulo $n$. Write this permutation of
words as $\sigma_s$. A verifier is a Boolean circuit $V(s,x,y,w)$ with arbitrary
gates of fan-in at most two, one output, unrestricted fan-out and no depth
bound. It admits $(s,x,y)$ when some bit string $w$ makes the output one. The
size counts gates. The shift uses $\lceil\log_2 n\rceil$ bits, and we impose
conditions only for $0\le s<n$.

Suppose first that the circuit is to admit every exact answer and exclude
answers that get more than a quarter of the positions wrong. It can behave
arbitrarily between those two cases. A randomized checker can sample five
positions. If all five comparisons succeed, accept. Exact answers always pass.
An answer outside the allowed radius passes with probability at most
$(3/4)^5<1/3$. One comparison takes $O(n)$ gates by multiplexing, including the
address arithmetic. For arbitrary $n$, one can sample a uniform position with a
sufficiently close approximation by reducing a few extra random bits modulo $n$.
For nondeterministic verification, even one accepting witness on an answer
outside the radius is an error.

We will allow an even less demanding task. On a given input the circuit may
choose which of the many accurate answers to admit. For example, it may insist
on always getting the first quarter of the output bits wrong.

**Counting hypothesis.** We use Weak #ETH in the form used by
[Dong and Fan, equation (1.2)](https://arxiv.org/pdf/2612.20597#page=2). For no
fixed $0<\epsilon<1$ is there a deterministic algorithm to count the satisfying
assignments of every 3-CNF with $v$ variables and description length $l$ in time

$$
2^{O(v^{1-\epsilon})}\operatorname{poly}(l).
$$

The
[subexponential counting algorithms](https://github.com/openai/math/tree/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026)
that save powers of $\log v$ in the exponent are compatible with this
hypothesis. We use it only for the placement in §3.

**Theorem 1.** Assume Weak #ETH. Fix $0\le\gamma<1/2$ and $0<\theta\le 1$. There
are $\kappa,c>0$ and $n_0$ such that the following holds for all $n\ge n_0$ and
$B\ge 1$. Let $N=Bn$. The input $x$ and the proposed answer $y$ each consist of
$B$ words of length $n$. Apply the same shift $s$ to every word. Suppose that on
a set of at least $n^\theta$ distinct shifts the following hold for each $s$.

1. Every admitted $(s,x,y)$ satisfies
   $\operatorname{dist}(y,\sigma_s x)\le\gamma N$, counting all $N$ bits
   together.
2. For at least $2^{(1-\kappa)N}$ different $x$ there is some admitted $y$.

Then the circuit has at least $cN\sqrt{\log n}$ gates. We may even use a
different collection of local gate tables at each shift, provided the wiring is
fixed.

In particular the bound holds with $B=1$ and all shifts. It also holds for a
batch with separate shift inputs when it must work on every tuple of shifts. Set
those inputs equal. The constants are uniform in $B$. For the task of producing
some acceptable answer, $\gamma=1/2$ admits a linear-size solution. Check that
$y$ consists entirely of a majority bit of $x$. Counting the bits in a balanced
tree costs $O(N)$ gates, since the operands at height $j$ have $O(j)$ bits and
there are $O(N/2^j)$ additions at that height.

### 1.1 Which parts need new arguments?

[Afshani, Freksen, Kamma and Larsen](https://arxiv.org/abs/1902.10935) used
shifts to study multiplication by way of undirected network coding. The
particular routing conjecture used there now has
[counterexamples](https://arxiv.org/abs/2610.10108).
[OpenAI's uniform destinations lemma](https://github.com/openai/math/blob/main/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf)
(§4.2) obtains a different estimate from the asymptotic spectrum of tensors.
[Dong and Fan](https://arxiv.org/pdf/2612.20597#page=7) gave a simultaneous
placement and applied exact shifts to lower bounds for the quantum Fourier
transform. Their placement already yields the deterministic exact shifting bound
we use as a point of comparison.
[Tomar, Corollaries 5.31, 5.33 and 5.36](https://arxiv.org/pdf/2612.00720#page=61)
proves the bound for fixed wiring and all exact shifts, and for exact integer
and binary polynomial multiplication. That reduction to multiplication can
restrict the second operand to powers of two or monomials. A circuit that
succeeds on almost all input pairs can fail on every one of those operands.
Section 8 gives a reduction that works even in this case.

[The partial transposition theorem for tape machines, §8](https://github.com/openai/math/blob/main/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/paper.pdf)
also prices information at paired terminals on a small set of good inputs. There
each such input must give a scalar multiple of the correct output vector. Its
proof uses a central site to supply the successful inputs. The argument below
first works with a relation supported entirely on a partial matching. Section 7
explains how to obtain that support in the presence of other outputs on the same
inputs.

Turning a Boolean circuit into a sum of products counts all its witnesses. For
unambiguous verification the answer is already zero or one.
[Weis](https://github.com/danielweis/list-distinctness-circuits) discusses this
case for element distinctness.
[Bhattacharjee, §12](https://www.preprints.org/manuscript/202611.0576) also
treats several restrictions on witness counts. Here the positive counts can vary
arbitrarily. Even the set of admitted pairs of words can vary. Section 2 handles
the counts and the missing entries when each input goes to its prescribed
destination. Sections 4–6 handle the freedom to choose other outputs.

We prove the estimate for a slightly stronger model. A fixed bounded-degree
graph may contract arbitrary complex tables. A nonzero entry in its exterior
table means acceptance. In applying our bounds to circuits, nonnegative integer
tables suffice throughout.

## 2. The price of a partial matching

A tensor is an array of field elements with one local index at each of finitely
many sites. A local index can consist of many slots. A restriction applies a
linear map at each site. In particular we can pin slots, delete unused labels
and relabel the remaining local indices. A tensor product pairs up the indices
at each site. A direct sum uses disjoint blocks at **every** site.

We use the price conventions of
[Euclidean geometry in the asymptotic spectrum of tensors, §2](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf).
In a spectral placement on a finite set $J$ of sites, a nonzero tensor has price
$H(T)=\Delta\log_2 F(T)$. Here $F$ is a normalized spectral point. It adds on
direct sums, multiplies on products and cannot increase under restriction. Thus
prices add on products. A nonzero scalar has price zero. Every nonzero tensor
can supply a nonzero scalar, so its price is nonnegative.

Let $\delta(I)$ be the price of a binary label shared at the sites of a nonempty
$I\subseteq J$. In other words, the two terms of this tensor give every site in
$I$ a zero or every site in $I$ a one. We have $\delta(J)=\Delta$. For two sites
the price of their common bit is their distance. A label with $m$ values costs
$\delta(I)\log_2 m$. Indices placed at the same site are grouped. If there is
only one site all prices in use are zero.

### 2.1 A common label

Suppose $T$ has one designated slot at every site in $I$ and its entries vanish
unless these slots agree. Write $T_i$ for the tensor obtained by pinning the
label to $i$. We omit zero slices.

**Lemma 2.** For every probability distribution $p$ on the nonzero slices,

$$
H(T)\ \ge\ \sum_i p_i H(T_i) + \delta(I)\,\mathcal H(p),
\qquad
\mathcal H(p)=-\sum_{i:p_i>0}p_i\log_2 p_i .
$$

**Proof.**
[The copying inequality, Proposition 5.2](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf)
says that appending the common label at one new site $z$ increases price by at
most $(\delta(I\cup\{z\})-\delta(I))\log_2 m$ for $m$ possible labels. Append
copies successively until every site knows the label. The increments telescope
to $(\Delta-\delta(I))\log_2 m$.

Take $a$ tensor copies and retain only label words with exactly $a_i$
occurrences of $i$, where $\sum_i a_i=a$. The same restriction is possible at
every site in $I$. Reindex the retained words by the integers from one to
$M=a!/\prod_i a_i!$. Copy this single label of size $M$ to the other sites. This
produces a full direct sum with $M$ blocks. Every block has price
$\sum_i a_i H(T_i)$, since a reordering of the copies is local. Hence

$$
\Delta\log_2 M+\sum_i a_i H(T_i)
 \le a H(T)+(\Delta-\delta(I))\log_2 M.
$$

Take rational $p_i=a_i/a$ and repeat the counts in a common integer multiple.
The factorial estimate gives $(\log_2 M)/a\to\mathcal H(p)$. Continuity gives
the assertion for all $p$. $\square$

For a binary label and $0<D\le\delta(I)$ this also gives

$$
2^{H(T)/D}\ \ge\ 2^{H(T_0)/D} + 2^{H(T_1)/D}
$$

when both slices occur. Choose probabilities proportional to the two terms on
the right. [The Lean proof](../knowing/lean/Knowing/PriceTypes.lean) uses the
binomial expansion instead. Each of the $a+1$ terms in the $a$th power of the
right side is bounded by $2^{aH(T)/D}$ by the displayed copying argument. The
factor $a+1$ disappears on taking $a$th roots.

The three-site case, with two sites sharing the label, appears as
[the shared-leg entropy inequality, Corollary 3.2](https://github.com/openai/math/blob/main/preprints/Matrix-Multiplication-Nine-Fourths-October-2-2026/paper.pdf)
and in
[Baitian Li's semi-superadditivity theorem, §2](https://arxiv.org/pdf/2611.04175#page=10).
In particular the support-rank exponent of matrix multiplication is already
treated there. We use the copying argument for an arbitrary number of sites and
an arbitrary set of sites sharing the label.

### 2.2 Independent labels and missing entries

Give each hyperedge $e$ a finite alphabet. At every site list the labels of its
incident hyperedges, one slot per incidence. A global label assignment $x$
specifies a basis vector at each site, with the same $x_e$ at every site of $e$.
Let $A$ be any nonempty subset of assignments. Give each $x\in A$ any nonzero
coefficient and all other entries coefficient zero.

**Corollary 3.** For the resulting tensor $T$, every distribution of $X$
supported on $A$ and every ordering of the hyperedges satisfy

$$
H(T)\ \ge\ \sum_e \delta(e)\,\mathcal H(X_e\mid X_{<e}).
$$

Apply Lemma 2 first to the first label, then in each nonempty slice to the
second label under its conditional distribution, and continue. The final nonzero
scalar has price zero. In particular, for full support and uniform independent
labels the lower bound is exactly the price of the unweighted product of the
shared labels. Thus arbitrary nonzero weights cannot lower **any** spectral
price of that product. By the asymptotic rank formula for the spectrum, its
least possible asymptotic rank over such weights is attained by taking every
weight equal to one.

In the application each edge joins two sites and carries one bit. For $D>0$ let
$l$ be the number of edges shorter than $D$. Taking $X$ uniform on $A$ and using
the entropy chain rule gives

$$
H(T)\ \ge\ D\big(\log_2 |A|-l\big). \tag{1}
$$

Indeed the short edges account for at most $l$ bits. No independence assumption
on the bits of $X$ is needed.

## 3. How much can a single wiring do?

A bit tensor network has a binary variable on each edge and an array at each
vertex indexed by the incident bits. Its exterior table is the sum, over
internal bits, of the products of the selected entries. Volume counts vertices
and wires, including external ones. We work with bounded degree, using equality
trees to copy a bit.

To convert a Boolean circuit, give each gate its relation between inputs and
output, pin the final output to one and sum over all the guess bits. An ordinary
binary gate has a table with three slots. Equality trees accommodate arbitrary
fan-out at a cost linear in the number of uses. Each accepting guess has exactly
one internal evaluation. Delete unused guess bits first. The resulting table is
nonzero exactly on the admitted triples. For a circuit of size $s_*$ in Theorem
1 its volume is $O(s_*+N)$.

**Placement fact.** Under Weak #ETH, for every connected bounded-degree graph
with $M$ edges we can place its vertices in a spectral space over $\mathbb C$ so
that

$$
\sum_{ij\in E} d(i,j)^2\le M,\qquad
|\{j:d(i,j)<D\}|\le 2^{C(1+D^2)}
\quad\text{for every vertex }i\text{ and every }D>0. \tag{2}
$$

Here vertices are counted with their names even if they occupy the same point.
The constant depends only on the degree bound. These are the consequences of
[Dong and Fan, Proposition 2.2 and Lemma 2.3](https://arxiv.org/pdf/2612.20597#page=7)
we need. For the second inequality, use their estimate on the average squared
distance from $i$ to the indicated set. Its average is at most $D^2$.

The hypothesis rules out the bounded-degree expanding families called _ports_
for the spectral spaces of characteristic zero. Existence of those families
would give a power saving in the exponent for exact counting by the
[enumerable contraction theorem, Theorem 13.1](https://github.com/openai/math/blob/main/preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026/paper.pdf)
and disjoint sparsification. Once ports are ruled out, the pair-law entropy
estimate and product theorem in the same paper give the placement by minimax.
This explains why we need both the counting assumption and the simultaneous
version of the estimate. We can also take (2) itself as the hypothesis for our
argument.

**Lemma 4.** Consider a fixed topology with $r$ exterior input bits and $r$
exterior output bits. At each of $Q>0$ settings some choice of its tables has
support

$$
\{(x,\pi_t x):x\in A_t\},\qquad |A_t|\ge L\ge 1 .
$$

For each input coordinate $i$ the $Q$ destinations $\pi_t(i)$ are distinct. If
(2) holds and the topology has volume $V$, then for all $D>0$,

$$
O(V)\ \ge\ D\left(\log_2 L-\frac{r}{Q}\,2^{C(1+D^2)}\right). \tag{3}
$$

**Proof.** Give each exterior bit its own leaf. Connect the components by edges
used only for measuring lengths, increasing the maximum degree by at most two.
This takes $M=O(V)$ edges. At the placement (2), the network is a local
contraction of the product of its internal wires, including the new leaf wires.
Its price is at most their total length, at most $M$ by Cauchy–Schwarz. This
holds for every choice of the tables.

Use (1) at each setting. For one input at most $2^{C(1+D^2)}$ settings can send
it less than distance $D$. Sum over the inputs, then average the price bounds
over the settings. This proves (3). $\square$

In particular if $\log_2 L\ge c_0 r$ for a fixed $c_0>0$ and $Q$ grows, take
$D=\sqrt{(\log_2 Q)/(2C)}$. The loss in parentheses is at most $2^C r/\sqrt Q$,
giving $\Omega(r\sqrt{\log Q})$ volume.

For exact shifting with every admitted pair correct, we could stop here. Pin $s$
at each of the available settings. A fixed input position goes to a different
position at every setting and we can use $r=N$. The next steps are for the case
in which all the available answers might have errors.

## 4. Getting an exact answer into the support

For $B$ words, interleave the bits so that position $i$ of word $b$ has index
$Bi+b$, starting at zero. The common shift is a rotation $\sigma$ of the $N$
positions by $Bs$. Every rotation of the interleaved string commutes with
$\sigma$.

Fix positive integers $K,u$ and an integer $k\ge 0$ with

$$
2(k+u)<N,\qquad 4N^2\le Ku^2. \tag{4}
$$

Here $k$ bounds the original number of errors. We will take $K$ constant,
allowing an additional $u$ errors.

**Lemma 5.** Suppose there are $Q$ shifts with at least $P$ active inputs each,
meaning that for each such $x$ at least one $y$ is admitted. Every admitted $y$
is within distance $k$ of $\sigma x$. From $K$ copies of this topology and
$O_K(N)$ additional volume we can obtain a single topology working on at least
$Q/2$ of the shifts. With suitable tables at each retained shift it satisfies
both of the following.

- Every admitted pair $(z,v)$ has $\operatorname{dist}(v,\sigma z)\le k+u$.
- The **exact** pair $(z,\sigma z)$ is admitted for at least a fraction
  $\tfrac12(P/2^N)^K$ of the words $z$.

### 4.1 What to check

Choose $K$ rotations $\tau_j$ once for the whole topology. At each setting
choose $K$ binary masks $b_j$ of length $N$. Guess words $w_j$ and require the
original relation at the following pairs, with $\oplus$ denoting bitwise
exclusive or.

$$
X_j=\tau_j(z\oplus b_j),\qquad
Y_j=\tau_j(w_j\oplus\sigma b_j). \tag{5}
$$

The rotations are fixed wires. Both $b_j$ and $\sigma b_j$ are constants of the
chosen tables. Their use is a restriction after the shift has been fixed, and
requires no circuit for moving a variable mask. By commutation and preservation
of Hamming distance, each $w_j$ is within $k$ of $\sigma z$.

For the proposed answer $v$ let $L_i$ count how many $w_j$ disagree with $v$ at
position $i$. Require

$$
\text{some }0\le a\le K/2
\quad\text{to satisfy}\quad
\sum_{i=1}^N |L_i-a|\le Ku. \tag{6}
$$

This test costs $O_K(N)$ gates. The minimum on the interval occurs at an integer
or at $K/2$ because the sum is piecewise linear with integer breakpoints. Double
the values and test the constant list of possibilities using balanced sums.
There is no need to count several choices of $a$.

![Four answers with two errors each. The column counts become constant when the last two error patterns are rotated by four positions.](figures/misses.svg)

For an example take the exact answer to be eight zeros. Each answer on the left
of the figure is two errors away from both the exact word and $11110000$. The
column counts on the right provide more information. If each position disagrees
with the proposed word exactly once in four runs, changing any one proposed bit
increases the total disagreement by two.

This calculation extends to arbitrary witnesses. Write
$d=\operatorname{dist}(v,\sigma z)$. At a position where $v$ differs from the
truth, the number of disagreements with the truth is $K-L_i$. At every other
position it is $L_i$. Thus the total number of disagreements with the truth
satisfies

$$
Kk\ \ge\ (N-d)a+d(K-a)-Ku
 \ \ge\ K\min(d,N/2)-Ku.
$$

The last bound follows by minimizing over $0\le a\le K/2$. By (4) this forces
$d\le k+u$. The argument uses only the soundness of the individual runs. The
witness is free to coordinate the runs.

### 4.2 One choice of rotations for many shifts

At each of the $Q$ shifts, take $P$ distinct active inputs and choose one
admitted output per input. For the proof consider any ordered $K$-tuple of these
input-output pairs, with repetition allowed. Draw the rotations $\tau_j$
independently and uniformly. For any $z$, (5) can be made to use that tuple by
setting

$$
b_j=z\oplus\tau_j^{-1} X_j,\qquad
w_j=\sigma b_j\oplus\tau_j^{-1}Y_j .
$$

With $v=\sigma z$, run $j$ disagrees at $i$ precisely when $Y_j$ differs from
$\sigma X_j$ at $\tau_j(i)$. The result is independent of $z$. For each $i$,
$L_i$ is a sum of independent indicators with the same mean at every coordinate,

$$
a=\frac{1}{N}\sum_j\operatorname{dist}(Y_j,\sigma X_j)\le K/2.
$$

Its variance is at most $K$. We do not assume independence across coordinates.
Cauchy–Schwarz gives

$$
\mathbb E\left[\left(\sum_i |L_i-a|\right)^2\right]
 \le N\sum_i \mathbb E(L_i-a)^2\le N^2 K .
$$

By (4) and Markov's inequality, at least three quarters of the rotation
schedules pass (6) for this tuple. Average over shifts and tuples. There is one
schedule with at least three quarters overall success. At least half the shifts
then have at least half of their $P^K$ tuples passing. Fix the schedule on all
the wires.

For any such shift, **each** $z$ has at least $P^K/2$ different lists of masks
admitting its exact answer. Indeed (5) recovers the input tuple from the masks
and $z$, and each input in our list had just one chosen output. Averaging over
the $2^{NK}$ possible mask lists proves the claimed fraction for one list fixed
throughout the shift.

Finally, summing over the guesses $w_j$ in a nonnegative network implements
existence. For complex tables, plug in the $K$ original networks and weight each
guessed bit taking value one by a fresh parameter. For fixed exterior data the
result is a polynomial having a different monomial for each tuple of guessed
words. Its nonzero coefficients are products of the original nonzero entries,
with the deterministic test factor one. Thus exactly the desired entries are
nonzero polynomials. The finite product of all of them is nonzero, so there are
simultaneous complex values of the parameters preserving the entire support.
This costs one unary weight per guessed bit. This proves Lemma 5. $\square$

## 5. A code whose coordinates rotate together

We need to enforce a large distance between two distinct words with a linear
amount of circuitry. We also need the code to survive many rotations. We give
the details because the rotations must act on the actual coordinates used by the
verifier.

**Lemma 6.** Fix $0<d<1/2$ and $a_0>0$. For all sufficiently large $l$ and
$1\le q\le l^{a_0}$, there exists a binary linear code $C$ on
$\mathbb Z_q\times\{0,\ldots,m-1\}$ with the following properties.

- Its length is $r=qm$ with $m=\Theta(l)$. Its dimension is at least $\beta r$
  for some fixed $\beta>0$ and its minimum distance is at least $dr$.
- It is invariant under $\rho_t(g,i)=(g+t,i)$ for every $t\in\mathbb Z_q$.
- A circuit with $O(r)$ gates checks membership.

The constants may depend on $d,a_0$.

**Proof.** Use
[Jeronimo, Mittal, O'Donnell, Paredes and Tulsiani, Theorem 1.1](https://arxiv.org/pdf/2112.01647#page=5)
with the regular action of $\mathbb Z_q$. Their construction supplies a
constant-degree regular graph on $v=\Theta(lq)$ vertices with a free action of
this group and a spectral gap bounded below by a positive constant. Indeed
choose a fixed degree $d_0$ with $2\sqrt{d_0-1}+1<d_0$ and take their lift size
$q$. The bound $q\le l^{a_0}$ falls in the stated range for all sufficiently
large $l$. The deck translations preserve edges. The same paper discusses good
quasi-cyclic codes. We include the distance amplification to reach every
$d<1/2$.

Let $P$ be the lazy random walk matrix, with probability one half of staying
put. Its norm on the orthogonal complement of the constants is at most
$\lambda<1$. Interpret each step as one of $2d_0$ choices, including $d_0$
different holding choices. Choose local orderings on orbit representatives and
transport them by the group action. The choices and all their walks then respect
the translations.

### 5.1 A code of positive distance

Fix $\alpha=1/64$. Choose a constant $t$ large enough that $\lambda^t<\alpha/2$.
Between two copies of the vertex set put one edge for each length-$t$ walk from
a left vertex to a right vertex, counting choices. This is a regular bipartite
multigraph of degree $D=(2d_0)^t$ with normalized adjacency from left to right
given by $P^t$.

Put one bit on each of the $vD$ edges. At each vertex on either side require its
$D$ incident bits to belong to the same binary linear code of rate at least
$2/3$ and distance at least $\alpha D$. Such a code exists after increasing $t$
if needed. A random binary matrix with $\lfloor D/3\rfloor$ rows kills any
particular nonzero vector with probability $2^{-\lfloor D/3\rfloor}$. The number
of vectors of weight at most $\alpha D$ is at most
$2^{D\mathcal H(\alpha,1-\alpha)}$, with $\mathcal H(\alpha,1-\alpha)<1/3$. Take
the kernel of a matrix missing all the nonzero vectors of these weights. Order
the incident edges equivariantly, possible because vertices have trivial
stabilizers.

The resulting edge code has dimension at least $vD/3$ by counting the checks. In
a nonzero word let $a,b$ be the fractions of left and right vertices touching a
one. At least $\alpha\max(a,b)$ of the edges carry a one. By the norm estimate,
the fraction of edges joining the two touched sets is at most
$ab+\lambda^t\sqrt{ab}$. To see this, subtract the mean from each indicator,
apply $P^t$ and use Cauchy–Schwarz with the uniform measure on vertices.
Consequently

$$
\alpha\max(a,b)\le ab+\lambda^t\sqrt{ab},\qquad
\min(a,b)\ge\alpha-\lambda^t>\alpha/2.
$$

### 5.2 Distance arbitrarily close to one half

For each original vertex $z$ list all length-$p$ walks starting there. For each
endpoint list all $D$ bits at its left copy. Here $p$ is another fixed constant.
The resulting vector has $f=D(2d_0)^p$ bits. Output at $z$ the $2^f$ parities
indexed by all subsets of these bits. A nonzero vector gives exactly half ones
by pairing subsets that differ at one nonzero bit.

Take a nonzero edge word. If a fraction $b'$ of the starting vertices see no
touched left vertex, the walk mass from this set to the touched left set is
zero. The same norm estimate gives $ab'\le\lambda^p\sqrt{ab'}$, so
$b'\le 2\lambda^{2p}/\alpha$. Choose $p$ making $(1-b')/2\ge d$. The output has
the required distance.

The holding walks and singleton parities let us recover all original edge bits.
A membership circuit can recover them, check the two sets of local constraints,
then compare every output with its prescribed parity. The work per vertex is
constant. In particular the output dimension is still at least $vD/3$. Every
operation respects translations. The $v2^f$ output coordinates are in free
orbits of size $q$, so numbering the orbits gives the claimed indexing with
$m=(v/q)2^f$. $\square$

The constants from this construction are very large. The proof needs only the
membership circuit. It never has to solve the local constraints or decode a word
with errors.

## 6. From the code to a partial matching

Fix $0<\eta$ and $d$ with $\gamma+\eta<d<1/2$. Choose $0<\epsilon<1$ so that
$d(1-\epsilon)^2>\gamma+\eta$. In Theorem 1 let

$$
p=\lfloor n^{\theta/2}\rfloor,\qquad
q=\lfloor n/p\rfloor,\qquad h=Bp,\qquad N=Bn.
$$

For large $n$, $hq\le N$ and $hq/N\ge 1-\epsilon$ uniformly in $B$. Choose the
code of Lemma 6 with

$$
c_1 h\le m\le\epsilon h
$$

for a constant $c_1>0$. Indeed take $a_0>2/\theta$ and $l=\lfloor c_2 h\rfloor$
with sufficiently small fixed $c_2>0$, using the upper constant in
$m=\Theta(l)$. Then $q\le l^{a_0}$ for large $n$. This gives $r=qm=\Theta(N)$.

### 6.1 Selecting shifts and spreading the copies

Write $S$ for the set of available shifts on the original $n$ positions. For
some common $s_0$, at least $q|S|/n$ of

$$
s_0+pt\pmod n,\qquad 0\le t<q,
$$

are in $S$, by averaging over $s_0$. They are distinct and their number is
$\Omega(n^{\theta/2})$. On the interleaved inputs these rotations have
displacements $Bs_0+ht$ modulo $N$. Take $k=\lfloor\gamma N\rfloor$,
$u=\lfloor\eta N\rfloor$, and fix $K>16/\eta^2$. For large $N$ these parameters
satisfy (4). Apply Lemma 5 to the chosen shifts. At least
$Q=\Omega(n^{\theta/2})$ settings remain, each admitting the exact answer for at
least a fraction $2^{-1-\kappa KN}$ of its inputs.

Use positions $0,\ldots,N-1$. For any nonnegative integer $j$ put

$$
\iota(j)=\left(\lfloor j/h\rfloor\bmod q,\ (j\bmod h)\bmod m\right),
\qquad (Ez)_j=z_{\iota(j)}\quad (j<N).
$$

Each of the $qm$ slots appears at least $\lfloor h/m\rfloor$ times in the first
$hq$ positions. In particular for distinct $z,z'\in C$,

$$
\begin{aligned}
\operatorname{dist}(Ez,Ez')
 &\ge \lfloor h/m\rfloor\,dqm\\
 &\ge d(1-\epsilon) hq\\
 &> (\gamma+\eta)N\ \ge k+u.
\end{aligned} \tag{7}
$$

### 6.2 Two possible sources at each position

Abbreviate the rotation by $Bs_0+ht$ as $\sigma$. On the left present $Ez$. On
the right present $\sigma E\rho_t^{-1}z'$. The code tests $z,z'\in C$ operate on
the unexpanded strings.

The occurrence of the two variable permutations in the formula for the right
side might suggest that we are presupposing a cheap shift circuit. Here it is
important that we may choose different tables on the same graph. The common
final rotation by $Bs_0$ is fixed wiring. Before that rotation, the source for
right position $j$ is

$$
\begin{cases}
z'_{\iota(j)}, & j\ge ht,\\
z'_{\iota(j+N)}, & j< ht.
\end{cases} \tag{8}
$$

Indeed $\rho_t\iota(i)=\iota(i+ht)$. Apply this with $i=j-ht$ or $i=j-ht+N$. The
selector in (8) has the same two incoming wires at every setting. This also
covers an incomplete final block, with no divisibility assumption on $n$.
Copying the inputs to the selectors and checking both codewords costs $O(N)$
volume.

### 6.3 Preserving many exact pairs

We can also toggle the left string by any constant $a\in\{0,1\}^N$ and the right
one by $\sigma a$, with no change to the wiring. The two arguments of the test
from Lemma 5 are now

$$
a\oplus Ez,\qquad \sigma(a\oplus E\rho_t^{-1}z').
$$

Since $\rho_t^{-1}z'\in C$, (7) and soundness force $z'=\rho_t z$. For a uniform
$a$, each $a\oplus Ez$ is uniform, so the expected number of such exact pairs
admitted is at least $|C|2^{-1-\kappa KN}$. At each setting fix a mask attaining
at least this number. This is the only point at which we need $\kappa$ small.
Since $\dim C\ge\beta r$ and $r\ge c_1(1-\epsilon)N$, choose $\kappa>0$ with
$\kappa K<\beta c_1(1-\epsilon)/2$. For large $n$ we retain $L=2^{\Omega(r)}$
inputs.

For every code coordinate $(g,i)$ the $Q$ destinations $(g+t,i)$ are distinct.
Lemma 4 on these $r$ input and $r$ output bits gives

$$
O_K(s_*+N)\ \ge\ \Omega(r\sqrt{\log Q})
 =\Omega(N\sqrt{\log n}).
$$

The implicit constants can also depend on the fixed code parameters. Absorbing
the linear term proves Theorem 1. $\square$

## 7. What if the verifier can lie?

With no condition at all on the wrong answers the verifier could just accept
every pair. We now put a budget on how many **different** pairs it can admit.
The new condition is incomparable with soundness. A sound verifier can admit an
entire Hamming ball around every correct answer.

**Theorem 7.** Assume Weak #ETH and fix $0\le\gamma<1/2$ and $0<\theta\le1$. As
in Theorem 1, take $B$ words, $N=Bn$ and at least $n^\theta$ distinct shifts.
For some $\kappa>0$, at all sufficiently large $n$ the following two conditions
at each such shift imply size $\Omega(N\sqrt{\log n})$.

1. At least $2^{(1-\kappa)N}$ inputs have an admitted answer within distance
   $\gamma N$ of the correct one.
2. The support at that shift contains at most $2^{(1+\kappa)N}$ pairs.

For example, a deterministic circuit has at most $2^N$ pairs. Its answers on the
unsuccessful inputs can be arbitrary. A list of at most $2^{\kappa N}$ possible
answers per input also satisfies the second condition. Both conditions concern
the answers themselves. We still allow arbitrary multiplicities.

For a randomized circuit we can fix the coins separately at each setting. In
particular a circuit of size $o(N\sqrt{\log n})$ on a uniform random shift and
uniform data has probability at most

$$
n^{\theta-1}+2^{-\kappa N}
$$

of producing an answer within the radius, for each fixed $\theta>0$ below one
and the corresponding $\kappa$. Indeed fewer than $n^\theta$ shifts can have
conditional probability at least $2^{-\kappa N}$. A circuit that wires in just
one shift gets a $1/n$ chance of success. Thus we distinguish the fraction of
shifts from the fraction of data words at a shift.

### 7.1 Keeping track of both counts

Use the parameters of §6, making $\eta$ smaller if necessary so that

$$
2\eta < (1-2\gamma)d(1-\epsilon)^2.
$$

Make one change to (6). Require $0\le a\le K\gamma$. For an actual circuit one
may replace $\gamma$ throughout the proof by a slightly larger fixed rational
below $1/2$. The test still takes $O_K(N)$ gates.

For each shift choose one accurate pair on each of $P$ distinct successful
inputs, where $P\ge 2^{(1-\kappa)N}$. The mean in §4.2 is at most $K\gamma$ for
every tuple of these pairs. The proof there gives one rotation schedule for all
the shifts, retaining at least half the shifts with at least half of their $P^K$
tuples passing the new test. From now on fix such a shift.

Use the wiring of (8), with $Ez$ as the input to the trials and
$v=\sigma E\rho_t^{-1}z'$ as the proposed answer. Both $z$ and $z'$ must belong
to $C$. If two different proposals $v,\tilde v$ pass using the **same** words
$w_j$, then at every position where the proposals differ, their disagreement
counts sum to $K$. The sum of their deviations from their respective centers at
this position is at least $(1-2\gamma)K$. Consequently

$$
(1-2\gamma)\operatorname{dist}(v,\tilde v)\le 2u.
$$

This contradicts the distance estimate in (7). Hence each tuple of words allows
at most one proposal, even if all the words are wrong.

Draw the masks $b_j$ independently and uniformly. Write $G$ for the number of
admitted code pairs with $z'=\rho_t z$ and $F$ for the number of other admitted
code pairs. Then

$$
\mathbb E G \ge \tfrac12 |C|2^{-\kappa KN},
\qquad
\mathbb E F \le |C|2^{\kappa KN}. \tag{9}
$$

For the first estimate, fix $z$. Each successful tuple gives different masks by
(5). For the second, still with $z$ fixed, each tuple of $K$ original admitted
pairs specifies all the masks and all the $w_j$. By uniqueness, it specifies at
most one $z'$. Thus, across all masks, the count for $z$ is at most
$(2^{(1+\kappa)N})^K$. Divide by $2^{NK}$ and sum over $z$. The same calculation
works if almost all of the wrong pairs are concentrated on a single input.

### 7.2 Removing every wrong pair

**Lemma 8.** Let $G$ and $F$ count correct and incorrect pairs of codewords on
$r$ coordinates, with prescribed permutation $\rho$. Suppose any incorrect pair
differs from the prescription at at least $dr$ positions. For any positive
integer $L$, there are local pins leaving at least $L$ correct pairs and no
incorrect ones whenever, for some integer $\ell\ge 0$,

$$
G\ \ge\ 2^\ell L+(rL+2)(1-d)^\ell F. \tag{10}
$$

**Proof.** Choose a uniform coordinate $i$ and a fair bit. Pin the input at $i$
and the output at $\rho(i)$ to that bit. These are independent unary
restrictions once chosen. They add no wire between the two positions. Repeat
$\ell$ times independently, allowing repetitions. A correct pair survives with
probability $2^{-\ell}$. An incorrect one survives with probability at most
$2^{-\ell}(1-d)^\ell$. By (10) some restrictions leave $G'\ge L+(rL+2)F'$ in the
surviving counts.

It remains to get rid of the last exceptions. Maintain $G'\ge L$ and
$G'\ge(rL+2)F'$. If $F'>0$ then $G'\ge rL+2$. Some input bit splits the correct
pairs into two sets of at least $L$ each. Otherwise, choosing the more common
value at each bit would cover all but at most $rL$ correct inputs by a single
string, which is impossible. In at least one branch the second inequality still
holds, by addition over the branches. Pin the input bit to that value and
iterate. The number of correct pairs strictly decreases, so the procedure stops
with $F'=0$. $\square$

To finish Theorem 7, take $\ell=\lfloor\beta r/2\rfloor$ and
$L=\lfloor 2^{\lambda r}\rfloor$. By (9), some masks satisfy (10) provided

$$
\frac12 |C|2^{-\kappa KN}
 \ \ge\ 2^\ell L+(rL+2)(1-d)^\ell |C|2^{\kappa KN}.
$$

First take $\lambda>0$ smaller than both $\beta/4$ and $-(\beta/4)\log_2(1-d)$.
Since $r=\Theta(N)$ and $|C|\ge 2^{\beta r}$, both terms on the right are
exponentially smaller than the left at $\kappa=0$. They remain so for some fixed
$\kappa>0$. Apply Lemma 8, then (3) at the surviving shifts as in §6.3. This
proves Theorem 7. $\square$

## 8. Multiplication on random inputs

**Theorem 9.** Assume Weak #ETH. For each $0<\delta\le 2$ there are $\alpha,c>0$
with the following property for all sufficiently large $n$. Fix any interval of
at least $\delta n$ bits of the $2n$-bit product of two $n$-bit nonnegative
integers. If a circuit produces those bits exactly with probability at least
$2^{-\alpha n}$ on independent uniform inputs, its size is at least
$cn\sqrt{\log n}$.

The same holds for the product of binary polynomials of degree below $n$, with
the coefficient of degree $2n-1$ set to zero. It holds for randomized circuits
and for verifiers admitting at most $2^{\alpha n}$ distinct answers per input
pair. For a verifier, success means that at least one of these answers is
correct. Arbitrarily many witnesses can give the same answer.

We first treat integers. A circuit might never succeed when the second input has
a useful form. We will instead find four ordinary multipliers $a,b,c,d$ such
that

$$
b-d=2^s(a-c),\qquad a>c. \tag{11}
$$

On common successful inputs $x$, subtracting products then gives two numbers
$x(a-c)$ and $x(b-d)$ that are exact shifts of each other. The right multipliers
can depend on the shift. The four copies of the circuit, the subtraction gates
and the connections between them do not.

### 8.1 Many common inputs

Take $M=2^n$, $h=2^s$, $T=M/h$, $0\le s<n$. Let $\mathcal X$ be any nonempty
finite set of $R$ inputs for the first operand, with $A_x$ the set of successful
second operands at $x$. Suppose the overall success fraction on this rectangle
is at least $p$, so $\sum_x |A_x|\ge pRM$.

**Lemma 10.** If $1/T\le p^4/8$ and $2^{-D}\le p^4/64$ for an integer $D\ge1$,
then some quadruple in (11) works on at least $p^4R/8$ common inputs and has

$$
T/2^D\le t=a-c<T,\qquad 2^D\nmid t. \tag{12}
$$

**Proof.** At a fixed $x$ put the ordered pairs $(a,b)\in A_x^2$ in boxes by
$b-ha$. There are at most $2Mh$ boxes. Cauchy–Schwarz gives at least
$|A_x|^4/(2Mh)$ ordered collisions, including the diagonal. Each collision
satisfies $b-d=h(a-c)$ with all four multipliers successful at $x$. The total
over the rectangle is at least

$$
\frac{1}{2Mh}\sum_x |A_x|^4
 \ \ge\ \frac{p^4}{2}R M^2 T .
$$

There are at most $RM^2$ diagonal collisions. For the others, $0<|a-c|<T$. The
number of positive differences below $T/2^D$ or divisible by $2^D$ is at most
$2T/2^D$. For each difference and each sign there are at most $M^2$ choices for
$(c,d)$, which determine $(a,b)$. The excluded off-diagonal collisions therefore
number at most $4RM^2 T/2^D$.

At least $(p^4/4)RM^2T$ ordered collisions remain. Swap the two pairs when
necessary to orient the difference positively. Before swapping there are fewer
than $2M^2 T$ possible ordered quadruples. One of them works on the required
number of inputs. $\square$

The conclusion for binary polynomials uses addition in place of subtraction, $h$
as the monomial of degree $s$ in (11) and $t=a+c$. For counting, $h$ still
denotes $2^s$ and we identify a polynomial with its coefficient string read as a
binary integer. There are at most $Mh$ boxes. Any nonzero difference has degree
below $n-s$ and (12) bounds its degree from below and its number of trailing
zero coefficients from above. There is just one orientation to count. The same
estimates apply.

### 8.2 Selecting a window

Write $[z]_j^m$ for the $m$ bits beginning at position $j$, with the least
significant bit at zero. Some subinterval of the prescribed interval has
$m\ge\delta n/2$ bits and lies entirely in the lower or entirely in the upper
half of the product. Use this subinterval, so $j+m\le n$ or $j\ge n$.

We want many different values of

$$
u=[tx]_j^m
$$

among common successful inputs, with at most $2^m$ possible $x$'s overall. In
particular, taking all $2^n$ inputs and merely forgetting the unused bits could
leave too many false pairs for Theorem 7.

Partition the first operands by fixing all but one group of $m$ bits. For a
lower window leave bits $j$ through $j+m-1$ free. For an upper window leave bits
$j-n$ through $j-n+m-1$ free. In either case some part $\mathcal X$ has at least
the original success fraction $p$. For $r$ running from $0$ to $2^m-1$, the
inputs in this part have the form

$$
x=x_0+2^j r\quad\text{or}\quad x=x_0+2^{j-n} r
$$

respectively, with zeros in the varying positions of $x_0$. Now use Lemma 10 on
$\mathcal X$.

**Lower window.** The output $u$ is a fixed constant plus $tr$ modulo $2^m$.
Every value has at most $\gcd(t,2^m)\le2^D$ preimages by (12).

**Upper window.** The output $u$ is

$$
\left\lfloor tx_0/2^j + tr/2^n\right\rfloor \pmod{2^m}.
$$

As $r$ varies, the unfloored value changes by strictly less than $2^m-1$, so
distinct floors cannot become equal on reduction. Any one floor occurs at most
$\lceil 2^n/t\rceil\le 2^{s+D}$ times.

**Binary polynomials.** For the lower window use multiplication modulo $z^m$
where $z$ is the indeterminate. The kernel has dimension at most $D$ by the
trailing zero condition. For the upper window the variable part consists of
coefficients $n$ through $n+m-1$ of $tr$. If they vanish, the degree of $tr$ is
below $n$, hence $r$ has degree below $n-\deg(t)\le s+D$ unless $r=0$. This
gives the same bound on preimages.

### 8.3 A relation between two windows

Take $p=2^{-\alpha n}$ and $D=\lceil4\alpha n\rceil+6$. Use the shifts
$s=0,\ldots,\lfloor\sqrt m\rfloor$. For small enough fixed $\alpha>0$ the
hypotheses of Lemma 10 hold at all these shifts for large $n$. At each shift
choose a quadruple as in the lemma. Give the topology two exterior $m$-bit words
$u,v$. Internally it guesses $r$, hence supplies $x$, then checks four product
answers at the chosen multipliers. Restrict each answer to the chosen window,
writing the results as $y_a,y_b,y_c,y_d$.

For integers require, modulo $2^m$,

$$
u=y_a-y_c-e,\qquad v=y_b-y_d-f
$$

for two guessed bits $e,f$. In subtracting two true products there can be one
borrow into the bottom of the window. Thus on common successes the pair

$$
u=[tx]_j^m,\qquad v=[2^s tx]_j^m
$$

is admitted. For polynomials use exclusive or, with no borrows. At all positions
$s,\ldots,m-1$, $v$ agrees with the cyclic rotation of $u$ by $s$. For large $m$
this is an answer within distance $m/4$. It does not matter what happens in the
first $s$ positions.

![Multiplying by four moves four of the selected six bits into the same window. The two remaining bits come from the right.](figures/windows.svg)

For example, take $x=91$, $a=36$, $c=25$, $b=94$ and $d=50$. The differences are
$11$ and $44$. Read six bits starting at position two. The four product windows
at $a,c,b,d$ have values $51,56,26,49$. The first subtraction has a borrow into
the window, the second has none. Modulo $64$ we obtain $51-56-1=58$ and
$26-49=41$. As the figure shows, four positions of the second word are forced.
The other two need not match the wraparound. This example illustrates the wiring
only.

Averaging over the coins first gives the same rectangle argument for a
randomized circuit. The whole network uses four copies and $O(n)$ other volume.
The guessed words are internal. Only the two difference windows are exterior. By
Lemma 10 and the preimage bound, at least

$$
\frac{p^4\,2^m}{8\cdot 2^{s+D}}
  \ \ge\ 2^{m-8\alpha n-s-10}
$$

distinct $u$ have at least one close $v$. The **total** number of pairs,
including wrong answers and wrong borrows, is at most

$$
4\cdot 2^m (2^{\alpha n})^4 .
$$

Indeed there are $2^m$ possible $r$'s and at most $2^{\alpha n}$ different
answers to each multiplication query. Using an output window can only decrease
this count. The same argument applies to verification even when there are many
witnesses.

Apply Theorem 7 with one word of length $m$, $\theta=1/2$ and $\gamma=1/4$.
Choose $\alpha>0$ with $8\alpha<\kappa\delta/2$ and $4\alpha<1$. Then both
conditions hold since $m\ge\delta n/2$ and $s=O(\sqrt m)$. The required volume
is $\Omega(m\sqrt{\log m})=\Omega_\delta(n\sqrt{\log n})$. Subtracting the
linear overhead and dividing by four proves Theorem 9. $\square$

**Corollary 11.** In Theorem 9 we may even allow a small fixed fraction of the
requested bits to be wrong, after decreasing $\alpha$.

**Proof.** For $b\le 2n$ requested bits, the number of possible error masks of
weight at most $\epsilon b$ is at most $2^{2n\mathcal H(\epsilon,1-\epsilon)}$
for $0<\epsilon<1/2$. Choose $\epsilon$ making
$2\mathcal H(\epsilon,1-\epsilon)<\alpha/2$. If a $2^{-\alpha n/2}$ fraction of
input pairs have a close answer, fix one such answer per successful pair. Toggle
the single most frequent error mask on all answers. The resulting circuit has at
least a $2^{-\alpha n}$ fraction of exact hits, with only linear overhead.
$\square$

This proof of Corollary 11 gives a small positive error fraction. It does not
give the full range below one half from the shift problem.

## 9. What was checked

The
[Lean project](../knowing/lean/README.md#approximate-shifts-and-multiplication)
checks a finite version of the price comparison, using natural logarithms. Its
three main conclusions have the form

$$
|S|\big(D\log L-W\big) \le 2DrR\log 2.
$$

Here $S$ is the set of settings selected by the offset argument, $r$ the number
of exterior code bits, $D$ a distance threshold, $R$ a bound on the number of
nearby destinations per bit and $W$ the price budget for each setting. The
factor two allows discarding half the settings. $L$ is a lower bound on the
number of pairs left after restrictions.

- [`batch_bound`](../knowing/lean/Knowing/BatchSlots.lean) treats Theorem 1,
  including the concrete address calculation in (8).
- [`noisy_batch`](../knowing/lean/Knowing/NoisyBatch.lean) treats Theorem 7.
  [`count_incorrect`](../knowing/lean/Knowing/PairCount.lean) checks the
  injection behind the second inequality of (9).
  [`sample_pins`](../knowing/lean/Knowing/LocalSample.lean) sums over the
  individual possible pins. It proves (10) with integer counts.
- [`product_bound`](../knowing/lean/Knowing/ProductPrice.lean) starts with the
  number of correct window answers on all pairs of integers in a square. It
  chooses a common rectangle, applies the fourth-power estimate, counts the
  preimages of both kinds of windows, proves the borrow and bit formulas and
  applies the previous inequality. The finite statement gives numerical
  conditions for these steps without rounding any exponent.

The hypotheses specify the code's distance and symmetry. They also include
[a price budget](../knowing/lean/Knowing/SparsePrice.lean) for the given
topology. In particular, [`Price`](../knowing/lean/Knowing/PriceBits.lean)
requires the finite copying inequality for binary slices. Lean removes the
factor for the number of types and proves the lower bound from these data. The
tensor theorems, the derivation of the placement and price budget, the gate
counts, Lemma 6, the asymptotic choices of parameters and the binary polynomial
variant are paper arguments.

Two independent programs check
[rotations, masks, a small code and adversarial answers](../knowing/experiments/check_shifts.py)
and
[collisions, borrows and product windows](../knowing/experiments/check_products.py).
The latter includes success tables omitting every power of two. The
[reproduction notes](../knowing/experiments/README.md) give the commands and
counts.

All these lower bounds depend on a hypothesis about counting 3-CNF solutions, or
directly on the placement property (2). We have not derived that hypothesis from
the original geometric axioms. None of the bounds rules out polynomial-size
circuits for SAT.
