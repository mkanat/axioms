# Logarithmic Membership Comparability of SAT Implies P = NP

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Given a list of SAT instances, can we write down one vector of answers
guaranteed to contain a mistake? We prove that a deterministic polynomial-time
algorithm for lists of $O(\log n)$ instances implies $\mathrm P=\mathrm{NP}$.
Here $n$ bounds the length of each instance and the constant multiplying the
logarithm can be arbitrarily large. For arity $O((\log n)^d)$ we obtain
deterministic SAT search in time $2^{O((\log n)^d)}$.

The key intermediate problem is to print a short list containing the common
value of some designated input bits whenever all satisfying assignments of a
circuit agree on those bits. We reduce unrestricted SAT search to this problem.
We look for the first depth at which sufficiently many distinct prefixes have
satisfying extensions. A correct guess of their number makes the entire sorted
list of prefixes unique. We cover the proposed lists by a few affine
restrictions. A selector for the restrictions costs one bit less than each
restriction saves. Iteration preserves satisfiability and adds only polynomially
many gates.

It follows that the first five hypotheses of Buhrman, Fortnow and Torenvliet are
equivalent. We also prove that a polynomial-time reduction of SAT to one unknown
linear threshold per input length implies $\mathrm P=\mathrm{NP}$.
[Lean checks the polynomial-time equivalences](../knowing/lean/Knowing/FormulaSAT.lean)
on binary strings.

## 1. One wrong answer

Suppose ten formulas have been handed to us. Writing ten zeroes is a valid move
if we know that at least one formula is satisfiable. We needn't know which one.
Writing nine zeroes and a one is a valid move if satisfiability of the last
formula implies satisfiability of at least one of the others. A single algorithm
can choose a different move on each input.

Let $\lambda(n)=\lceil\log_2(n+2)\rceil$. We use the threshold convention of
[Buhrman, Fortnow and Torenvliet, Definition 2.2](https://lance.fortnow.com/papers/files/six.pdf#page=2).
For a language $A$ write $A(x)$ for its membership bit.

**Definition 1.** A language $A$ is $k(n)$-membership comparable if one
deterministic algorithm, in time polynomial in the total input length, produces
on every ordered tuple $(x_1,\ldots,x_t)$ with $t\ge k(n)$ and $n=\max_i |x_i|$
a vector

$$
    v\in\{0,1\}^t,\qquad v\ne (A(x_1),\ldots,A(x_t)).
$$

Repetitions are allowed. We use explicit binary encodings, reject malformed
formulas, and charge for every named circuit input. All logarithms are base two.

**Theorem 1.** Fix integers $c,d\ge 1$. If SAT is $c\lambda(n)^d$-membership
comparable, a deterministic algorithm finds a satisfying assignment of any
Boolean circuit of description length $N$, or correctly reports
unsatisfiability, in time $2^{O(\lambda(N)^d)}$. In particular,

$$
    \mathrm{SAT}\text{ is }O(\log n)\text{-membership comparable}
       \quad\Longleftrightarrow\quad \mathrm P=\mathrm{NP}.
$$

The reverse implication is immediate. Decide the first instance, flip its answer
and fill the other positions arbitrarily. The forward implication uses the
NP-completeness of SAT. One may use 3-CNF throughout. Giving each gate a
variable and writing the clauses for its truth table preserves the original
input assignments under projection. More generally, any polynomial-time many-one
reduction increases $\lambda$ by at most a constant factor, so the same
implication holds with any NP-hard language in the hypothesis.

[Ogihara's earlier bound](https://epubs.siam.org/doi/10.1137/S0097539793258131),
as
[reviewed by Sivakumar](https://www.sciencedirect.com/science/article/pii/S0022000099916537),
gave $\mathrm P=\mathrm{NP}$ for a coefficient strictly below one on $\log n$.
Sivakumar obtained deterministic polynomial time for the promise of at most one
satisfying assignment at any logarithmic arity. Together with
[Valiant and Vazirani's randomized reduction](https://ics.uci.edu/~vazirani/ValVaz.pdf)
this gives $\mathrm{NP}=\mathrm{RP}$.
[Ben Daniel](https://arxiv.org/pdf/2609.34952#page=6) gives deterministic
reconstruction under uniqueness and randomized SAT search at the polylogarithmic
scale. Our algorithm for unrestricted search is deterministic and uses no
advice. We assume the comparator is always correct in the sense of Definition 1.
The randomized hypotheses in that work are separate questions.

### 1.1 The promise we use

Write a circuit as $C(y,w)$, marking some inputs $y$ and leaving the rest $w$
private. Put

$$
    R_C=\{y:\exists w,\ C(y,w)=1\}.
$$

A **list for a unique projection** is the output of the following task. Print a
finite list of candidate values of $y$. If $R_C=\{y_*\}$, the list must contain
$y_*$. It may contain arbitrary other entries. If $R_C$ is empty or has several
members, any list is allowed. The time bound applies on all inputs and includes
the cost of writing the list.

For example, the circuit computing $y_1\land\neg y_2$ with fifty unused private
bits has $2^{50}$ satisfying assignments. The list must include $10$. An
algorithm promised at most one full assignment has no obligation on this
circuit.

**Theorem 2.** Suppose a deterministic algorithm solves the listing task within
time $T(l)$ on every input of length at most $l$. There is a fixed polynomial
$p$, independent of $T$, for which unrestricted circuit SAT search takes
deterministic time

$$
    \operatorname{poly}\bigl(N+T(p(N))\bigr).
$$

In particular, polynomial-time listing is equivalent to $\mathrm P=\mathrm{NP}$.
For the easy direction use a SAT decision algorithm to extend a prefix one bit
at a time. For the hard direction we will have to cope with lists of unknown
polynomial degree, or even quasipolynomial length. We prove Theorem 2 in §4.
Section 3 gets the lists from a comparator. Both steps use the same elementary
calculation.

## 2. Choosing a binary matrix

All matrices in §§2–4 are over $\mathbb F_2$. Let $\mathcal S$ be an explicit
family of $Q>0$ sets, each of $K$ distinct $j$-bit strings. Sets may overlap or
repeat. Write $b=2^h$.

**Lemma 3.** In time polynomial in $Q,K,j,b$ we can choose an $h$ by $j$ matrix
$H$ with at most

$$
    \frac{Q}{b}\binom K2
$$

colliding pairs. Count each unordered pair of different strings with $Hx=Hy$
once for each set containing both strings.

**Proof.** Charge the pair to the last coordinate where its two strings differ.
Choose the columns from left to right. When we reach the charged coordinate,
exactly one of the $b$ column values causes a collision. It is the sum of the
already chosen columns at the earlier differences. No later column can affect
the pair. Count the charges against each value and choose a least charged value.
At most $1/b$ of the pairs charged at this step collide. Sum over the steps.
$\square$

Two choices of parameters give different guarantees.

**Corollary 4.** For a single set of size $K\ge b^2$ the chosen matrix takes
every value in $\{0,1\}^h$ on the set.

**Proof.** Write $u_z$ for the number of strings of value $z$ and $D$ for the
number of nonzero $u_z$. Count ordered pairs, including the diagonal, and apply
Cauchy–Schwarz to the occupied positions.

$$
    \frac{K^2}{D}\ \le\ \sum_z u_z^2
         \ \le\ K+\frac{K(K-1)}b,\qquad
   D\ \ge\ \frac{bK}{b+K-1}>b-1.
$$

The strict inequality uses $K>(b-1)^2$. Hence $D=b$. $\square$

**Corollary 5.** If $K=b$, we can find $H$ of rank $h$ and a vector $z$ such
that the single equation $Hx=z$ meets more than half the sets.

**Proof.** In one set, $u$ strings at a common value lose $u-1$ distinct values
when $u>0$, paying at least that many collisions. Thus

$$
    \sum_{S\in\mathcal S}|H(S)|
        \ \ge\ Qb-Q(b-1)/2=Q(b+1)/2.
$$

Some value occurs in more than $Q/2$ images. Find it by counting. Some image
also has size greater than $b/2$, so the range of the matrix cannot be a proper
subspace. $\square$

## 3. From a comparator to a list

Let $l$ be the length of $C(y,w)$ and $L$ the number of marked bits. For each
$L$-bit mask $q$ we can write a formula asking whether

$$
    \exists y,w\quad C(y,w)=1\ \land\ q\cdot y=1 .
$$

Use an XOR circuit and the gate encoding of §1. Fix a polynomial bound $a(l)$ on
the formula length for **every** mask. We now choose

$$
    t=c\lambda(a(l))^d,\qquad b=2^t.
$$

Start with the list containing only the empty string. Perform the following
operations at each successive prefix length $j=1,\ldots,L$.

1. Append both possible bits to each surviving string.
2. If fewer than $b^2$ strings remain, move to the next length. Otherwise use
   Corollary 4 to give the strings all $b$ possible labels $Hx$, where $H$ has
   $t$ rows.
3. Pad the rows with zeroes on the remaining $L-j$ positions. Use these $t$
   masks to write the $t$ formulas above. Call the comparator, delete all
   strings with its returned label and go back to step 2.

After the last length, print the surviving strings.

Every call deletes at least one string, even if the circuit violates the
promise. If $R_C=\{y_*\}$, the vector of correct answers in a call is exactly
$H$ applied to the prefix of $y_*$. Indeed each yes answer has to come from that
same marked string, and that string has a witness. The comparator cannot return
its label. Induction on $j$ proves that we print $y_*$ in this case.

At every length there are fewer than $2b^2$ candidates before pruning. All the
work is polynomial in $l$ and $b$. In particular the SAT formulas contain the
masks alone in addition to the original circuit and gate constraints. Describing
the candidates or the computation of $H$ inside a formula would invalidate the
choice of $t$. We have proved the listing bound $T(l)=2^{O(\lambda(l)^d)}$.

## 4. From a list to an assignment

We prove Theorem 2. Pad the original description length $N$ to at least two and
fix

$$
    r=1+\lceil\log_2 N^2\rceil,\qquad B=2^r,\qquad
      2N^2\le B<4N^2.
$$

We will replace a circuit $F$ on $k\le N$ input bits by a circuit on $k-1$ bits,
preserving satisfiability. Each replacement comes with a map lifting new
solutions to old ones. Some stages finish the search immediately.

### 4.1 Where a projected answer becomes unique

We use the
[parallel census technique of Glaßer and Hemaspaandra's survey](https://arxiv.org/pdf/cs/0007025#page=3).
Here the objects counted are prefixes with extensions. Even when there are
exponentially many full witnesses, we will locate a level on which the count is
polynomial.

Let $A_j$ be the set of $j$-bit prefixes of satisfying assignments of $F$. The
algorithm does not know these sets. It knows that $|A_0|\le 1$ and
$|A_{j+1}|\le 2|A_j|$.

For a guess $a\ge1$ about $|A_j|$, make a temporary circuit with $a$ independent
copies of $F$. Require every copy to accept and their $j$-bit prefixes to be in
strictly increasing numerical order. Mark just these prefixes, in order. The
possible projections are exactly the sorted $a$-element subsets of $A_j$. Each
listed prefix can be extended independently. In particular,

$$
    \#\{\text{possible projections}\}=\binom{|A_j|}{a}.
$$

For $a=|A_j|>0$ the only projection is a complete account of that level, even
when every prefix has many extensions.

First take $j=k$ and try all $1\le a\le B$. Evaluate $F$ on the rows of each
well-formed list entry. Return a solution if found. This succeeds if the number
of solutions is between one and $B$. We can handle $k=0$ by direct evaluation.

Suppose these tests find nothing. If $F$ is satisfiable, the first $j$ with
$|A_j|\ge B$ exists, and satisfies

$$
    r\le j\le k,\qquad B\le |A_j|<2B .
$$

The lower bound on $j$ follows from $|A_j|\le 2^j$. The upper bound on the count
follows from the preceding level.

Try every depth $r\le j\le k$ and every count $B\le a\le 2B$, skipping $a>2^j$.
Run the listing algorithm on each temporary circuit. At each depth, discard
malformed entries and those failing the strict order test. Take the first $B$
rows of each remaining entry as a set. If $F$ is satisfiable, **one of these
sets consists entirely of extendible prefixes**. Indeed the depth and count just
proved to exist give such a set. We cannot assume that any particular other
entry contains even one extendible prefix.

### 4.2 Preserving one solution without identifying it

If all families are empty, return unsatisfiable. If one depth supplies at least
$2^k$ sets, enumerate the $2^k$ assignments and finish directly. This cost is
polynomial in the total output already received.

Otherwise work separately at each depth. Apply Corollary 5 to its remaining sets
with $b=B$ and $h=r$. Record the restriction $Hx=z$ and remove every set it
meets. Repeat with a fresh matrix until no sets remain. Fewer than half the sets
survive each step, so at most $k$ restrictions suffice per depth. In total there
are at most

$$
    k^2\le N^2\le 2^{r-1}
$$

restrictions. They are alternatives. We retain their **union**.

Extend each $H$ by zero columns on the suffix. The restriction then leaves $k-r$
free bits and retains every suffix of every prefix it meets. A basis of pivot
columns gives an explicit parametrization. After reordering columns write the
matrix as $(D\ E)$ with $D$ invertible. For free input $u$, the pivot bits are
$D^{-1}(z+Eu)$. Restoring the order gives an affine map onto the restriction.

Use $r-1$ additional input bits to select a map, sending unused codes to the
first map. The result is a circuit

$$
    G:\{0,1\}^{\,k-1}\longrightarrow\{0,1\}^k,\qquad
    (k-r)+(r-1)=k-1.
$$

If $F$ has a satisfying assignment, one of the restrictions meets the set of
extendible prefixes from §4.1. A satisfying extension lies in the image of $G$.
Conversely every solution of $F(G(u))$ gives a solution $G(u)$ of $F$. Thus we
can continue with $F\circ G$ and lift solutions through the recorded maps in
reverse order.

### 4.3 The size of every future question

Each affine map uses $O(k^2)$ Boolean gates by summing the appropriate bits. The
selector and all maps together use $O(N^4)$ gates. Feed their outputs into **one
copy** of $F$. After at most $N$ stages the current circuit therefore has
$O(N^5)$ gates. Binary wire indices add only a logarithmic factor to the
description length. Each temporary question uses at most $2B$ copies of the
current circuit and a polynomial number of gates for comparisons. Only the small
affine maps and their selectors survive a stage.

Consequently a single polynomial $p(N)$ bounds the size of every listing input,
independently of how large a list the algorithm can print. The number of calls
is polynomial in $N$. Reading and filtering the lists, performing the matrix
calculations, taking the exhaustive branch if needed and lifting the answer all
take time polynomial in $N+T(p(N))$. This proves Theorem 2. $\square$

Applying §3 gives $T(p(N))=2^{O(\lambda(N)^d)}$ since
$\lambda(p(N))=O(\lambda(N))$. This proves Theorem 1, with the same logarithmic
exponent we started with. $\square$

### 4.4 A four-bit run

The [executable example](../knowing/experiments/check_shrink.py) uses the
solutions $2,4,6,8,9,10$, reading bits from the low end, and tries $B=4$. This
smaller choice suffices on this input because only two restrictions are
produced. At two bits the surviving prefixes are $0,1,2$. At three bits the
guess $a=5$ forces the unique list $0,1,2,4,6$. Prefix $2$ has two extensions,
$2$ and $10$.

![The prefixes of the six assignments, grouped by their low bits.](figures/prefixes.svg)

_Figure 1._ The first level with at least four prefixes has five. The
highlighted path through prefix zero reaches assignment 8.

The two restrictions returned by the program are $x_0=x_1=x_2$ and $x_1=x_2=0$,
respectively, where $x_0$ is the low bit. The first hits $0$ among the first
four rows at depth three. With one selector bit and two free bits the new
circuit tests the eight entries below. Bold entries satisfy $F$.

| Selector | Free bits 00 | 01 | 10    | 11    |
| -------- | ------------ | -- | ----- | ----- |
| 0        | 0            | 7  | **8** | 15    |
| 1        | 0            | 1  | **8** | **9** |

The duplication of $8$ is harmless. The simulation answers the comparison
questions with a SAT solver. The proof of Theorem 1 works with any comparator
satisfying Definition 1.

## 5. Five equivalent hypotheses

[Buhrman, Fortnow and Torenvliet, §8](https://lance.fortnow.com/papers/files/six.pdf#page=8)
asked for equivalences among six hypotheses. In 1999
[Arvind and Torán](https://www.sciencedirect.com/science/article/pii/S0020019099000083)
proved the equivalence of (4) and (5) below. Theorem 1 supplies the implication
from (5) to (1). We include direct proofs from the other hypotheses to explain
which kind of list suffices.

**Corollary 6.** The following conditions are equivalent.

1. $\mathrm P=\mathrm{NP}$.
2. SAT has a polynomial-time truth-table reduction to a P-selective set.
3. SAT has a polynomial-time truth-table reduction to a bounded-approximable
   set.
4. $\mathrm{FP}^{\mathrm{NP}}_{\parallel}=\mathrm{FP}^{\mathrm{NP}[\log]}$.
5. SAT is $O(\log n)$-membership comparable.

**Proof.** Under (1) a reduction can ignore its oracle, all the function classes
in (4) equal FP, and the comparator of §1 works. Theorem 1 gives the reverse
implication for (5).

For (2) a polynomial-time selector chooses one of two strings, choosing a member
whenever possible. If it chooses the first, it rules out $01$. Otherwise it
rules out $10$. Thus (2) implies (3), where bounded approximability means
comparability at some fixed positive arity $h$.

To use (3), concatenate all the queries made by the nonadaptive reductions of a
batch of formulas. Forbid one pattern on each $h$-subset of these $m$ positions
by applying the comparator of the target set. The correct vector survives. So do
at most

$$
    \sum_{i=0}^{h-1}\binom mi
$$

vectors in all. Indeed, no $h$ positions realize all patterns. To see the bound
by induction, split the vectors by the last bit and drop that bit. The union of
the two families still has the same avoidance property. Their intersection
cannot realize all patterns on $h-1$ positions, since the last bit could then be
chosen freely. Add the bounds for union and intersection using Pascal's
identity. For $m=0$ there is at most one vector, and a family forbidden to
realize the empty pattern is empty.

The bound applies to each prefix using just its own constraints. We can
therefore extend candidates one bit at a time and test all applicable
constraints in polynomial time. Apply the reductions' final computations to the
resulting vectors. This prints a polynomial list containing the true answer
vector to the batch, even with repeated queries.

For (4), the function returning the answer vector to a SAT batch is in
$\mathrm{FP}^{\mathrm{NP}}_{\parallel}$, the class with polynomially many
nonadaptive NP queries. Run its logarithmic adaptive simulation on every
possible sequence of replies, keeping a polynomial clock even on spurious
transcripts. One of these polynomially many outputs is correct. Just the
containment of the parallel class in the adaptive one suffices.

In either case take as the batch the questions
$\exists y,w\ (C(y,w)=1\land y_i=1)$, one for each marked bit. When the
projection is unique, its value is the true answer vector. Theorem 2 finishes
the proof. $\square$

The sixth hypothesis concerns decision on formulas promised zero or one full
satisfying assignment. It follows from (1). The construction in §4.1 uses a
different promise, and gives no reverse implication for the sixth hypothesis.
[Corollary 7.2 of the original paper](https://lance.fortnow.com/papers/files/six.pdf#page=8)
gives an oracle separating that hypothesis from (4).

## 6. One unknown linear threshold

Here is another way to eliminate a label in §3. The point is that on the
promise, we can ask for **every parity** of the label using SAT questions of the
same size bound.

**Theorem 7.** Suppose a polynomial-time algorithm maps each formula $x$ of
length $n$ to a binary vector $f(x)$ of length depending only on $n$. Suppose
there exist real weights $w_n$ and a real threshold $\theta_n$ such that

$$
    x\in\mathrm{SAT}
                   \quad\Longleftrightarrow\quad
              w_n\cdot f(x)>\theta_n .
$$

Then $\mathrm P=\mathrm{NP}$. Neither the weights nor a bound on their precision
need be given to the algorithm.

This is the $\mathrm{SAT}\le_m^p\mathrm{LT}_1$ question of
[Buhrman, Fortnow, Hitchcock and Loff, Definition 1 and §6](https://lance.fortnow.com/papers/files/NPLT1.pdf#page=10).
Their reduction of disjunctive and majority truth-table reductions to sparse
sets to this hypothesis gives the same conclusion in both cases. For the
disjunctive case one can also apply Corollary 6 to
[Arvind and Torán's parallel-query result](https://www.sciencedirect.com/science/article/pii/S0020019099000083).

**Proof.** First compile the single-mask question of §3 and fix its length bound
$a(l)$. Use a separate feature block for each possible length up to $a(l)$,
including a constant bit in the active block, and fill inactive blocks with
zeroes. Bound block sizes by the time bound of the feature algorithm. The total
dimension $D$ is polynomial in $l$. All answers are now strict signs of inner
products with one common hidden vector, with yes represented by $-1$. Indeed, at
each length we can move the threshold slightly upwards to make all no answers
strict while keeping all yes answers strict, since the domain is finite. This is
an existence argument.

Set $t=3(\lambda(D)+1)$ and $m=2^t$. At a deletion step of §3 we have a $t$-row
binary matrix $H$, padded with zeroes. For each $z\in\{0,1\}^t$ use the single
mask $H^\top z$. Print the $D$ features of the resulting formula as a row
$u_z^\top$. On the promise, if the true label is $s=Hy_*$, the required signs
form the Walsh column

$$
    h_s(z)=(-1)^{z\cdot s}.
$$

We claim we can find a column **impossible** for the rows just printed. Its
index is safe to delete. Here $m$ is polynomial in $D$, so the candidate bound
$m^2$ in §3 remains polynomial.

### 6.1 Deleting rows

Temporarily replace the first $D$ rows by the coordinate vectors and call them
auxiliary. We will use no sign constraint on these rows. For the remaining index
set $S$, initially all $m$ positions, let $U$ have rows $u_i^\top$ for $i\in S$.
Put

$$
    G=U^\top U,\qquad \Delta=\det G,\qquad
             \Delta_i=\det(G-u_i u_i^\top).
$$

Initially $\Delta>0$. Delete any row with $\Delta_i>0$ for which either the row
is auxiliary or $2D\Delta_i<(2D-1)\Delta$. Recompute until no such deletion is
possible.

The orthogonal projection $P=UG^{-1}U^\top$ has diagonal entries
$\ell_i=u_i^\top G^{-1}u_i$. Factoring out $G$ and using
$\det(I+ab^\top)=1+b^\top a$ gives $\Delta_i=\Delta(1-\ell_i)$. Thus
determinants never increase. At the end every remaining auxiliary row has
$\ell_i=1$, and every other row has $\ell_i=1$ or $\ell_i\le 1/(2D)$. We can
take $D\ge1$.

More than $D$ positions remain. If $b$ auxiliary rows remain, the positive
integer $2^b\Delta^{2D}$ decreases by at least a factor of two on each deletion.
For a genuine row this follows from
$(\Delta/\Delta_i)^{2D}>(1+1/(2D))^{2D}\ge 2$. Initially
$\Delta\le D!m^D\le 2^{(D+t)D}$ by expanding the determinant. There are at most
$D+2D^2(D+t)$ deletions. Our choice of $t$ gives

$$
    2D+2D^2(D+t)< 8(D+2)^3\le m
$$

using $t\le3(D+3)$.

### 6.2 Finding an impossible column

Restrict the columns $h_s$ to $S$. The Walsh rows are orthogonal, as pairing
indices differing in a single bit cancels every nontrivial character sum. Hence
$\sum_s h_s h_s^\top=mI$ and

$$
    \frac1m\sum_s\|P h_s\|^2=\operatorname{tr} P=D.
$$

Find $s$ with $\|P h_s\|^2\le D$. Writing $p=P h_s$, we have $p_i=h_s(i)$ if
$\ell_i=1$, since then $P e_i=e_i$. Else

$$
    |p_i|^2=|\langle P e_i,p\rangle|^2
                   \le\ell_i\|p\|^2\le1/2.
$$

Thus $h_s-p$ is zero at auxiliary positions and agrees in sign with $h_s$
wherever nonzero. It is nonzero somewhere since $\|h_s\|^2=|S|>D$. Any score
vector $Uw$ realizing the required strict signs on genuine rows would have
positive inner product with $h_s-p$. Yet this residual is orthogonal to every
column of $U$. This proves the claim.

The entire calculation uses integer determinants. For $v=U^\top h_s$ the column
test is

$$
    \det(G+vv^\top)\le(D+1)\Delta
$$

by the same determinant identity. Entries have magnitude at most $m+m^2$. Exact
elimination takes polynomial bit time. For instance after pivoting, each entry
of a Schur complement is a ratio of a bordered minor to the pivot minor, both of
polynomial bit length by determinant expansion. Reducing fractions at each step
suffices. There are only polynomially many tests. Using the excluded label in §3
and applying Theorem 2 proves Theorem 7. $\square$

## 7. What was checked

The [Lean entry point](../knowing/lean/Knowing/FormulaSAT.lean) uses the binary
3-CNF encoding of the Cook–Levin development in
[PaperLib](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Computability/Complexity/CookLevin/Reduction.lean).
Its specification equates acceptance of a string with existence of a satisfiable
formula printing exactly that string. In the namespace `Knowing.FormulaSAT` the
two statements are

```
theorem comparable_iff : LogComparable sat <-> P = NP
theorem threshold_iff : LT1 sat <-> P = NP
```

The [definition of comparability](../knowing/lean/Knowing/LogWidth.lean) uses
the longest individual string and a single polynomial-time machine. The classes
are those of
[Formal Conjectures](https://github.com/google-deepmind/formal-conjectures/blob/c2d681a89b291440271c18c74b1748f5053cab96/FormalConjecturesForMathlib/Computability/Complexity.lean).
The theorem `five` checks Corollary 6 with
[explicit oracle programs](../knowing/lean/Knowing/OracleClasses.lean). The
[entry point](../knowing/lean/Knowing/FormulaSAT.lean) also gives versions for
every many-one NP-complete binary language.

The [machine proof of the search](../knowing/lean/Knowing/SearchCost.lean)
stores the history of restrictions and evaluates it on demand. The
[determinant algorithm](../knowing/lean/Knowing/BirdCost.lean) uses an integer
recurrence. The [reproduction instructions](../knowing/lean/README.md) and
[audit](../knowing/lean/KnowingAudit.lean) are shared with the longer account in
[The Cost of Knowing What Must Be True, §§15–16](../knowing/the_cost_of_knowing_what_must_be_true.md#15-how-can-we-use-a-list-without-knowing-which-entry-is-right).
The general time bound in Theorem 2 and the estimate for $d>1$ in Theorem 1 are
proved here on paper. The Lean time bounds cover the polynomial case.

The argument gives a criterion for $\mathrm P=\mathrm{NP}$. Finding the
comparator, or ruling out every such algorithm, remains open.

What if the questions refer to an arbitrary language? The companion paper
[Linear Advice from Membership Comparability](linear_advice.md) gives a
different consequence. For each fixed arity, linear advice and linear witnesses
suffice to check either answer in polynomial time. No completeness assumption on
the language is needed.

## References

- V. Arvind and J. Torán.
  [Sparse Sets, Approximable Sets, and Parallel Queries to NP](https://www.sciencedirect.com/science/article/pii/S0020019099000083).
  _Information Processing Letters_ 69, 181–188, 1999.
- S. Ben Daniel.
  [Consequences of Polylogarithmic Membership Comparability for SAT](https://arxiv.org/abs/2609.34952).
  arXiv 2609.34952, version 1, 2026.
- H. Buhrman, L. Fortnow, J. M. Hitchcock and B. Loff.
  [Learning Reductions to Sparse Sets](https://www.eecs.uwyo.edu/~jhitchco/papers/lrss.shtml).
  _MFCS_, 243–253, 2013.
- H. Buhrman, L. Fortnow and L. Torenvliet.
  [Six Hypotheses in Search of a Theorem](https://ir.cwi.nl/pub/1902). _IEEE
  Conference on Computational Complexity_, 2–12, 1997.
- C. Glaßer and L. A. Hemaspaandra.
  [A Moment of Perfect Clarity I. The Parallel Census Technique](https://arxiv.org/abs/cs/0007025).
  arXiv cs/0007025, 2000.
- M. Ogihara.
  [Polynomial-Time Membership Comparable Sets](https://epubs.siam.org/doi/10.1137/S0097539793258131).
  _SIAM Journal on Computing_, 1995.
- D. Sivakumar.
  [On Membership Comparable Sets](https://www.sciencedirect.com/science/article/pii/S0022000099916537).
  _Journal of Computer and System Sciences_ 59, 270–280, 1999.
- L. G. Valiant and V. V. Vazirani.
  [NP Is as Easy as Detecting Unique Solutions](https://ics.uci.edu/~vazirani/ValVaz.pdf).
  _Theoretical Computer Science_ 47, 85–93, 1986.
