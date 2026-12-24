# Exact Inference of Similarity Between Collections from Ordinal Comparisons

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 23, 2026_

## Abstract

Suppose every decision we have concerns individuals. Can we tell which of two
Collections is more similar to a third, even if nobody has ever compared
Collections?

We give a polynomial-time test for every question that would tie if all the
individuals were equally far apart. We call these questions **balanced**. They
include every comparison of three disjoint pairs. The test uses two maximum
flows on the graph of the given comparisons. When neither flow succeeds, **all
three answers are possible**. We show how the failed flows give drawings that
prove it.

The record must be finite and consistent. We allow ties, nesting, repeated
individuals and arbitrary Euclidean dimension. A question on three individuals
shows what can go wrong without the balance condition.

## 1. What can one more decision tell us?

A is more similar to B than to D. We'll say **A favors B over D**. We also know
that A favors C over E and D favors E over B.

Take B and C together as a Collection $X=(B,C)$. Take D and E together as
$Y=(D,E)$.

**Does A favor X or Y?**

A favors B over D and C over E. Shouldn't A favor the pair $(B,C)$ over the pair
$(D,E)$? But look at what we can do by moving E alone.

![In three drawings D is at −9, A at 0, C at 1 and B at 5. As E moves from 2 to 3 to 4, the midpoint Y moves from −3.5 to −3 to −2.5. X stays at 3.](figures/three_answers.svg)

_Figure 1. The segments show the two distances we compare. All three decisions
hold in every row. In the middle row E and X have the same position._

Here we have used the [Euclidean Representation Theorem](#ref-space). More
similar means closer. Each Collection lies halfway between its members.
Conversely, every such drawing with distinct individuals gives a possible system
of answers. In the figure $AB=5<9=AD$, $AC=1<AE$ and even the largest value of
$DE$ is less than $DB=14$.

Now someone tells us **B favors D over C**. This fourth decision rules out all
three drawings. Could we draw new ones?

Yes. Put A, B, C, D and E at $0,4,-1,6,7$ respectively. A favors X. To find out
whether A must do so, write the four decisions together.

$$
AB<AD,\qquad AC<AE,\qquad DE<DB<BC.
$$

The midpoint identity gives $4AX^2=2AB^2+2AC^2-BC^2$, and similarly for Y. Thus
$AX<AY$ exactly when

$$
2AB^2+2AC^2+DE^2 < 2AD^2+2AE^2+BC^2.
$$

Read the terms across in order. Every term on the left is smaller than its
partner on the right. The last comparison uses two decisions made at different
subjects. **A must favor X.**

We found a proof by pairing up terms. If we had tried every pairing and failed,
could we have missed a proof? To answer that, we need to know what put the same
number of terms on both sides, counting each coefficient of two twice.

## 2. Which questions balance?

We use the [definitions in the mathematical formalization](#ref-formalization),
§§3–4. The Observer has created $n$ distinct individual Entities. Two distinct
participants can form a Collection. Either member can itself be a Collection.

Write $P_i$ for individual $i$'s contribution to participant $P$. An individual
contributes one to itself and zero to the others. At each branch we average the
two lists of contributions. For example, in $(A,(A,B))$ the shares are $3/4$ and
$1/4$. Two descriptions with the same list name the same participant.

A permissible question asks which of $X,Y$ is more similar to $P$, allowing a
tie. The three participants must be distinct and we must be able to pick a
different individual from each of their lists of contributors. We assume this
throughout.

A **record** is a finite list of answers. Here every entry concerns three
individuals. A **completion** supplies answers to all permissible questions in
accordance with the space axioms and the record. We assume at least one
completion exists. An answer is **forced** if it holds in every completion.

By the representation theorem we can consider all drawings of the individuals at
distinct points $p_i$. The mark for $P$ is $\sum_i P_i p_i$. Distinct
participants can share a mark, as E and X did in Figure 1. We use distances in
the proof. The Observer needs only the recorded answers and the descriptions.

### 2.1 Counting the terms

Put $d_{ij}=\lVert p_i-p_j\rVert^2$. For any list $u$ with $\sum_i u_i=0$,

$$
\left\lVert\sum_i u_i p_i\right\rVert^2
=-\sum_{i<j}u_i u_j d_{ij}.
$$

To see this, expand each $d_{ij}$. The coefficient of $\lVert p_i\rVert^2$ on
the right is $-u_i\sum_{j\ne i}u_j=u_i^2$. The cross terms agree as well.

Apply the identity twice with $u=P-X$ and $v=P-Y$. The sign we need is the sign
of

$$
PX^2-PY^2=\sum_{i<j} c_{ij}d_{ij},
\qquad c_{ij}=v_i v_j-u_i u_j.
$$

A negative sign favors X. A positive sign favors Y. Set every $d_{ij}$ to one.
This is possible at the vertices of a regular simplex. The question ties there
exactly when

$$
\sum_{i<j}c_{ij}=0
\quad\Longleftrightarrow\quad
\sum_i(P_i-X_i)^2=\sum_i(P_i-Y_i)^2.
$$

Indeed, $2\sum_{i<j}u_i u_j=-\sum_i u_i^2$, and likewise for $v$. This is our
**balance test**. The regular simplex need not satisfy the record. We use it
only to classify the question. The Balance axiom in
[§9 of the formalization](#ref-formalization) concerns a different tie, the one
between the two members at their own midpoint whenever that question is
permissible.

For example, if the subject shares no individual with either alternative, we
only have to compare $\sum_i X_i^2$ with $\sum_i Y_i^2$. Any two pairs of
individuals give $1/2$ each. Any two groups with shares $1/2,1/4,1/4$ give $3/8$
each. The subject can be as complicated as we like.

## 3. What does the graph have to carry?

Make one vertex for each unordered pair of distinct individuals. An arrow goes
from the shorter pair to the longer pair for each strict decision. A tie gives
arrows both ways. Unmentioned pairs start as isolated vertices.

Merge vertices connected by paths in both directions. A strict arrow on a cycle
would contradict consistency. Discard the arrows inside each class. Each class
now stands for equal distances, and each remaining arrow represents strict
increase.

Clear the denominators of the $c_{ij}$ by a common positive factor. At each
vertex $r$ of the merged graph add up the resulting coefficients to get an
integer $b_r$. Let $d_r$ denote the common squared distance in that class. We
must find the sign of

$$
F(d)=\sum_r b_r d_r.
$$

For a balanced question $\sum_r b_r=0$. Start with $b_r$ units at each vertex
where $b_r>0$. Deliver $-b_r$ units to each vertex where $b_r<0$. A unit can
travel along arrows. We may send several units along the same arrow.

In §1, send two units from AB to AD and two from AC to AE. Send one from DE
through DB to BC. The vertex DB has coefficient zero. **We still need it to
carry the last unit.**

Call this the forward test. For the reverse test keep the arrows and negate
every $b_r$.

**Theorem 1.** For a balanced question and a consistent record of individual
comparisons, the following table gives exactly the possible answers.

| Forward delivery | Reverse delivery | Possible answers |
| ---------------- | ---------------- | ---------------- |
| Yes              | No               | X alone          |
| No               | Yes              | Y alone          |
| Yes              | Yes              | Tie alone        |
| No               | No               | X, Y and tie     |

In particular, to test for a forced tie we can skip both flows. Just check
whether every class has coefficient zero.

### 3.1 A successful delivery

**Proof.** Write $f_{rs}$ for the amount sent on the arrow $r\to s$. At $r$,
outgoing flow minus incoming flow equals $b_r$. Therefore

$$
F(d)=\sum_{r\to s} f_{rs}(d_r-d_s).
$$

Every used arrow contributes a strictly negative quantity. A forward delivery
forces X if any supply is positive. Reversing the test gives the corresponding
assertion for Y. When all $b_r$ vanish, both empty deliveries succeed and every
drawing gives a tie.

### 3.2 A failed delivery

Let $M=\sum_{b_r>0}b_r$. Add a source with capacity $b_r$ to each supply vertex
and an edge of capacity $-b_r$ from each demand vertex to a sink. Give every
original arrow capacity $M$. A full delivery is a flow of value $M$.

Suppose the forward test fails. By [maximum flow and minimum cut](#ref-flow)
there is a cut of capacity less than $M$. Let $U$ consist of the original
vertices on the source side. No original arrow can leave $U$, since one such
arrow alone would cost $M$. The capacity is the supply outside $U$ plus the
demand inside it, namely

$$
M-\sum_{r\in U} b_r.
$$

So $\sum_{r\in U} b_r>0$. Give the vertices scores $s_r$ in any strictly
increasing topological order. Add the same large number to every score in $U$.
All arrows still point uphill, and we can make $F(s)>0$. For instance, starting
with integer ranks, adding $1+|F(s)|$ suffices.

We have found scores favoring Y. Can we draw them?

### 3.3 From a cut to a drawing

Give every pair $ij$ its class score $s_{ij}$. Form a symmetric matrix $G$ with
off-diagonal entries $-s_{ij}/2$ and every diagonal entry equal to

$$
L=1+\tfrac12\max_i\sum_{j\ne i}|s_{ij}|.
$$

For every real vector $z$, the inequality $2|z_i z_j|\le z_i^2+z_j^2$ gives
$z^{\mathsf T}Gz\ge\sum_i z_i^2$. Thus $G$ is positive definite. Take vectors
with Gram matrix $G$. Their squared distances are $2L+s_{ij}$, all positive.
They satisfy every decision. Since $\sum_r b_r=0$, the added constant cancels
from $F$.

Hence a failed forward test gives a drawing favoring Y. A failed reverse test
gives one favoring X. If both fail, take a convex combination of the two score
lists at which $F$ vanishes. Every strict increase stays strict and all recorded
ties survive. Apply the same construction once more to draw the tie. This proves
the last row and completes the proof. $\square$

### 3.4 How much work does this take?

A delivery can also be described by matching each unit of supply to a unit of
demand reachable from it. Decompose the flow into paths to obtain the matching.
Conversely send each matched unit along a path. Integer capacities permit an
integer maximum flow.

A description of depth $h$ has shares with denominator dividing $2^h$.
Multiplying the coefficients by $2^{2h}$ suffices when $h$ is the greatest of
the three depths. The number of units can be exponential in $h$. Writing a
capacity takes only $O(h+\log n)$ bits.

For $m$ decisions the direct network has $O(n^2)$ vertices and $O(n^2+m)$ edges.
Two [polynomial-time maximum flow computations](#ref-edmonds) suffice. One may
omit isolated pairs of coefficient zero. To certify success, list the amounts
carried by the arrows. To certify failure, list the vertices in $U$. The checker
need only verify that no arrow leaves $U$ and its coefficient sum is positive
for the direction tested.

## 4. Can exactly two answers remain?

Let C tie A and B. Ask A about $(A,B)$ and C. The comparison is between $AB^2$
and $4AC^2$, so it fails the balance test.

By the triangle inequality $AB\le AC+CB=2AC$. Place C halfway between A and B
and we have a tie. Move C off the line along the perpendicular bisector and A
favors the Collection. **A can never favor C.** The question is open, yet only
two answers are possible. This is precisely where adding a constant to every
squared distance can change the answer.

The restriction on the record matters too. If we record that $(A,D)$ ties B and
C and A favors B over C, then D must favor C. The two members' squared distance
differences average to zero. Keeping only the individual entry would lose this
conclusion. [Proof From Reason Alone](#ref-proof), §5.1, works through this
example.

## 5. How often does this settle a question?

We used the [Space implementation](#ref-code). It follows paths between the
pairs in the expansion and matches their coefficients in batches, as in §3.4.
The implementation returns a forced answer or reports that the question is open.
The cut construction in §3 shows how to explain an open answer.

**Five individuals.** We tried all three answers to each of the four questions
in §1 in every combination. All $3^4=81$ records are consistent. Before we
orient the comparisons their graph is a forest, so even after contracting ties
no cycle can arise. Section 3.3 draws any topological ordering of the result.

Choose one of the five individuals as subject and divide the remaining four into
two unordered pairs in each of the three ways. This gives
$81\cdot5\cdot3=1{,}215$ cases. We checked each against [Z3](#ref-z3) by
separately testing the three signs with linear real arithmetic. Section 3.3
justifies using arbitrary positive squared distances for this check.

The two procedures gave the same set of possible answers in all 1,215 cases.
There were 30 forced strict answers, one forced tie and 1,184 open questions. In
every open case the linear solver admitted all three answers. Median elapsed
time for the entire batch was 24 ms for the graph and 927 ms for the solver.
Both procedures started afresh for each case and shared the expansion code.
These timings include setup and measure just this small workload.

**Twelve words.** We repeated the question construction on every five-word
subset of the twelve words from an existing
[test of individual comparisons](#ref-code). The full vocabulary record settles
every individual comparison within this group. It contains no Collection
decisions. Among the $\binom{12}{5}\cdot15=11{,}880$ questions there were 8,412
forced strict answers, 168 forced ties and 3,300 open questions.

For instance, cat favors dog over man and woman. It also favors puppy over man
and woman. Yet ask cat about (dog, puppy) and (man, woman), and all three
answers remain possible. This is the situation in Figure 1 with a much larger
record.

Even knowing **every individual's ranking of all the others** in this group
leaves more than a quarter of these Collection questions open. The group was
chosen for its complete rankings. These counts describe what follows from that
record. They give no estimate of human agreement. The
[reproduction instructions](checks.md) specify the record, questions, software
and timing procedure.

## 6. Relationship to Earlier Works

### 6.1 What is being compared?

[Sheremet, Tishkovsky, Wolter and Zakharyaschev](#ref-sheremet) give a logic for
assertions about which of two concepts is closer to an object. They take the
infimum of the distances to instances of a concept.
[Alenda, Olivetti and Pozzato](#ref-alenda) implemented a tableau prover for
comparative concept similarity. The distinction from a Collection appears
already on a line. At zero, the set of points $-2,2$ has nearest member at
distance two. The Collection of those points has its mark at zero. Against an
alternative at one, the two interpretations give opposite answers.

[Diallo and Fürnkranz](#ref-diallo), §3.2, equation (13), use centroids for sets
in ordinal embedding. For two individuals their centroid is exactly our
midpoint. They learn positions from comparisons involving sets. Here the input
contains only individual decisions. Nesting specifies the shares, and the
question concerns all positions consistent with those decisions.

### 6.2 What follows from an ordering?

[McFee and Lanckriet](#ref-mcfee), §2, place comparisons on pairs, exploit
transitivity and use a constant shift to obtain a Euclidean embedding.
[Heim, Valizadegan and Hauskrecht](#ref-heim), §3, explicitly distinguish
triplets implied by transitivity from those inferred by imposing a rank bound.
[Jamieson and Nowak](#ref-jamieson) use ambiguity under the previous answers to
decide which questions to ask in a given dimension. We allow the dimension to
vary and ask about marks constructed from the original individuals.

[Almendra-Hernández and Martínez-Sandoval](#ref-almendra), Proposition 8,
realize arbitrary total preorders of pair distances in dimension $n-1$. For
individual questions one can therefore extend the order on tied classes in
either direction whenever two classes are incomparable. For a Collection
question the gaps between scores can matter. The common shift in §3.3 preserves
a particular weighted difference of sums as well as the ordering.

### 6.3 Why does a flow suffice?

The [coupling theorem of Strassen](#ref-strassen) underlies the finite order
result of [Gabrielli and Minelli](#ref-gabrielli), Theorem 2.1. For $M>0$,
divide the supplies and demands by $M$ to get two probability distributions on
the partially ordered distance classes. Their theorem equates stochastic
dominance, a flow with the prescribed divergence, and a coupling supported on
ordered pairs. These are the upper set test, delivery and matching of §3. In
particular the flow criterion itself is classical.

The [space paper](#ref-space) supplies the midpoint interpretation.
[Proof From Reason Alone](#ref-proof), Theorem 4, already shows when linear
arithmetic suffices for a whole list of questions. A regular simplex supplies
its simultaneous tie for any list of balanced questions. More generally,
[Solovay, Arthan and Harrison](#ref-solovay), §6, give decision procedures for
real inner product spaces. One can express the whole question in their language
by substituting vector averages for Collections.

The contribution here is the reduction from a question about nested Collections
to two flows on the original comparison graph. The balance test identifies the
questions to which it applies before reading the answers. A failed flow supplies
an explicit change of scores, and the same construction turns that change into a
Euclidean counterexample. This gives both the algorithm and an explanation of
the fourth row of Theorem 1.

## Referenced Works

- <a id="ref-alenda"></a>Alenda, Régis, Nicola Olivetti, and Gian Luca Pozzato.
  [CSL-lean: A Theorem-prover for the Logic of Comparative Concept Similarity](https://doi.org/10.1016/j.entcs.2010.04.002).
  _Electronic Notes in Theoretical Computer Science_ 262 (2010), 3–16.
- <a id="ref-almendra"></a>Almendra-Hernández, Víctor Hugo, and Leonardo
  Martínez-Sandoval.
  [On Prescribing Total Preorders and Linear Orders to Pairwise Distances of Points in Euclidean Space](https://arxiv.org/abs/2111.08895v2).
  arXiv:2111.08895v2, 2026, Proposition 8. The
  [published version](https://doi.org/10.1016/j.comgeo.2022.101898) appeared in
  _Computational Geometry_ 107 (2022), 101898.
- <a id="ref-code"></a>Space AI contributors.
  [Space AI](https://github.com/mkanat/space-ai/tree/ab9829b6d7572313090315448db5c202912fdd04/space),
  revision ab9829b, 2026.
  [Matching algorithm](https://github.com/mkanat/space-ai/blob/ab9829b6d7572313090315448db5c202912fdd04/space/core/graph/matching.py),
  [word judgments](https://github.com/mkanat/space-ai/blob/ab9829b6d7572313090315448db5c202912fdd04/space/words.csv)
  and
  [word tests](https://github.com/mkanat/space-ai/blob/ab9829b6d7572313090315448db5c202912fdd04/space/words_test.py).
- <a id="ref-z3"></a>de Moura, Leonardo, and Nikolaj Bjørner.
  [Z3: An Efficient SMT Solver](https://doi.org/10.1007/978-3-540-78800-3_24).
  _Tools and Algorithms for the Construction and Analysis of Systems_, 2008,
  337–340.
- <a id="ref-diallo"></a>Diallo, Aïssatou, and Johannes Fürnkranz.
  [Learning Ordinal Embedding from Sets](https://doi.org/10.3390/e23080964).
  _Entropy_ 23 (2021), no. 8, 964, §§3.2–3.3.
- <a id="ref-edmonds"></a>Edmonds, Jack, and Richard M. Karp.
  [Theoretical Improvements in Algorithmic Efficiency for Network Flow Problems](https://doi.org/10.1145/321694.321699).
  _Journal of the ACM_ 19 (1972), no. 2, 248–264.
- <a id="ref-flow"></a>Ford, L. R., Jr., and D. R. Fulkerson.
  [Maximal Flow Through a Network](https://doi.org/10.4153/CJM-1956-045-5).
  _Canadian Journal of Mathematics_ 8 (1956), 399–404.
- <a id="ref-gabrielli"></a>Gabrielli, Davide, and Ida Germana Minelli.
  [Stochastic Monotonicity from an Eulerian Viewpoint](https://doi.org/10.1214/18-BJPS403).
  _Brazilian Journal of Probability and Statistics_ 33 (2019), no. 3, 558–585.
  [Theorem 2.1 in the preprint](https://arxiv.org/pdf/1403.3855v3#page=6).
- <a id="ref-proof"></a>GPT-6.3 Astra, under the direction of Max
  Kanat-Alexander.
  [Proof From Reason Alone](../../proof/proof_from_reason_alone.md). December
  17, 2026, §§3–5.
- <a id="ref-formalization"></a>GPT-6.3 Astra, under the direction of Max
  Kanat-Alexander.
  [Space From Reason Alone — Mathematical Formalization](../../space/formalized.md).
  §§3–4, 10, 26–30.
- <a id="ref-heim"></a>Heim, Eric, Hamed Valizadegan, and Milos Hauskrecht.
  [Relative Comparison Kernel Learning with Auxiliary Kernels](https://doi.org/10.1007/978-3-662-44848-9_36).
  _Machine Learning and Knowledge Discovery in Databases_, 2014, 563–578.
  [Preprint](https://arxiv.org/abs/1309.0489v3), §3.
- <a id="ref-jamieson"></a>Jamieson, Kevin G., and Robert D. Nowak.
  [Low-Dimensional Embedding Using Adaptively Selected Ordinal Data](https://nowak.ece.wisc.edu/activeMDS.pdf).
  _49th Annual Allerton Conference on Communication, Control, and Computing_,
  2011, 1077–1084. [DOI](https://doi.org/10.1109/Allerton.2011.6120287).
- <a id="ref-space"></a>Kanat-Alexander, Max.
  [Space From Reason Alone](../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem).
  December 14, 2026, §37.1.
- <a id="ref-mcfee"></a>McFee, Brian, and Gert Lanckriet.
  [Partial Order Embedding with Multiple Kernels](https://brianmcfee.net/papers/mkpoe.pdf).
  _Proceedings of the 26th International Conference on Machine Learning_, 2009,
  721–728, §2. [DOI](https://doi.org/10.1145/1553374.1553467).
- <a id="ref-sheremet"></a>Sheremet, M., D. Tishkovsky, F. Wolter, and M.
  Zakharyaschev.
  [‘Closer’ Representation and Reasoning](https://ceur-ws.org/Vol-147/05-SherTishWolZak.pdf).
  _2005 International Workshop on Description Logics_, CEUR Workshop Proceedings
  147, 2005, §2.
- <a id="ref-solovay"></a>Solovay, Robert M., R. D. Arthan, and John Harrison.
  [Some New Results on Decidability for Elementary Algebra and Geometry](https://doi.org/10.1016/j.apal.2012.04.003).
  _Annals of Pure and Applied Logic_ 163 (2012), no. 12, 1765–1802.
  [Preprint](https://arxiv.org/abs/0904.3482), §6, Theorems 29, 31 and 33.
- <a id="ref-strassen"></a>Strassen, Volker.
  [The Existence of Probability Measures with Given Marginals](https://doi.org/10.1214/aoms/1177700153).
  _Annals of Mathematical Statistics_ 36 (1965), no. 2, 423–439.
