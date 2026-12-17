# Finding Short Resolution Proofs One Row at a Time

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

We give a family of parity problems with two ways to prove that a proposed
answer is wrong. With linear algebra, $k-q+2$ row inspections always suffice and
this is optimal in the deterministic case. With resolution, two rows already
suffice for a short proof, but **finding** a short proof requires
$2^{(1/2-o(1))q^2}$ inspections, even with randomization.

Here $q$ is the number of cells a row reads and $k=q2^q$ is the total number of
cells. There are $R=2^{q^2}$ possible address tuples. A randomized algorithm
finds a proof with $2^{q+1}-1$ lines in $O(\sqrt R)$ inspections. The lower
bound allows adaptive inspections, a free choice of target, reuse of lines and
every sound inference of a clause from two earlier clauses. A bound on proof
length is essential.

The formulas are given by a row oracle. This is a separation between methods of
finding evidence in that model. The result leaves open the complexity of finding
a short refutation when the whole CNF is given explicitly. Lean checks the
finite bounds behind the separation.

## 1. How to rule out an answer

An unknown board has $q$ blocks with $r=2^q$ bits in each block. Put $k=qr$,
where $q\ge1$. Each row is named by a string $x$ of $k+1$ bits. Inspecting it
gives us an address tuple and one extra bit,

$$
          A(x)=(a_1(x),\ldots,a_q(x))\in [r]^q,\qquad g(x)\in\{0,1\}.
$$

For a board $s$, the row computes

$$
                    g(x)+\sum_{i=1}^q s_{i,a_i(x)}
$$

over the field of two elements. We have $k+2$ candidate functions,

$$
                    F_0(x)=0,\qquad F_j(x)=x_j\quad(1\le j\le k+1).
$$

Our task is to choose **any** index $y$ and give evidence that no board computes
$F_y$ on all rows. Equivalently we are to refute the system

$$
         \sum_{i=1}^q s_{i,a_i(x)}=b_y(x),\qquad b_y(x)=F_y(x)+g(x).
         \tag{1}
$$

The evidence must use only rows that we have inspected. We count distinct
inspections. A searcher may cache the rows, choose new ones in light of all
previous replies, and do unlimited computation between inspections. If a proof
names a row the searcher has never read, count the inspection needed to verify
the reference. Randomized success means success with probability at least $2/3$
on every oracle for a specified bound on inspections.

The source of this question is
[Logarithmic Queries to Sparse Sets](logarithmic_queries.md#5-certifying-a-wrong-label).
There one would like to exclude a candidate for the unique output of a circuit.
Each row is a test of the output. If the candidate is correct, one unknown
sparse table must explain all answers. In (1) the address space has just $k$
locations, so the budget of $k$ marks allows every board. We have also
specialized the output rule to parity. These choices make exclusion easy by one
method and allow us to study the cost of other methods on the same examples.

### 1.1 What a resolution proof is given

An equation on $q$ different variables gives $2^{q-1}$ clauses. For each
assignment to its variables that violates the equation, include the clause false
exactly at that assignment. No extra variables are introduced. The input to
proof search is access to the rows, with $q$ given. The searcher can compute a
requested clause of an inspected row directly.

A proof lists input clauses and binary resolutions, giving both parent indices
and the pivot for each resolution. The last clause is empty. We count every
line, including input lines, and allow unrestricted reuse. An input reference
consists of the row name and the forbidden assignment. All short proofs we
construct have polynomial bit length in $k$.

**Theorem 1.** Put $R=r^q$. For this family the following statements hold.

1. With arbitrary sound evidence on the inspected rows, the optimal
   deterministic number of inspections is $k-q+2$. A linear combination of
   equations suffices. For randomized algorithms the optimal number is
   $(1+o(1))k$.
2. Two rows give an ordinary resolution proof of $2^{q+1}-1$ lines for some
   target. A randomized algorithm finds such a proof using $O(\sqrt R)$
   inspections.
3. For any fixed polynomial bound in $k$ on resolution proof length, and any
   fixed $\delta>0$, a budget of $R^{1/2-\delta}$ inspections does not suffice
   for all large $q$. In fact the probability of finding such a proof on a
   random address map tends to zero. This part allows **any** right-hand side on
   the inspected rows.

Thus the leading exponent $1/2$ for finding polynomial-length proofs is optimal.
The lower bound in part 3 applies to algorithms with no restriction on how they
try to construct the proofs. If we only ask them to rule out a label, part 1
applies instead.

### 1.2 A small example

Take two blocks and write the entries in the first as $s_1,\ldots,s_4$, and in
the second as $t_1,\ldots,t_4$. Four different tuples can give the equations

$$
        s_1+t_1=0,\quad s_1+t_2=1,\quad
        s_2+t_1=0,\quad s_2+t_2=0.
$$

Every variable occurs twice, so addition gives $0=1$. We found a contradiction
without any repeated tuple. There is a resolution refutation of this example
too. The work in part 3 is to show that on a large random sample, looking for
more elaborate refutations with shared lines cannot substantially improve the
exponent over looking for a repeated tuple.

## 2. An exact deterministic cutoff

Designate one base address in each block. Write $c$ for the sum of the $q$ base
bits, and $d_{i,j}$ for the difference between a non-base bit and the base bit
in the same block. An answer before adding $g$ is $c$ plus the sum of the
corresponding differences. Thus every left side in (1) is linear in

$$
                        D=1+q(r-1)=k-q+1
$$

unknowns.

Inspect the $D+1$ unit strings in the first $D+1$ coordinates. Find a nonzero
linear dependence $h$ among the left sides by Gaussian elimination. If the sum
of $g$ on the selected rows is one, take label zero. Otherwise choose a
coordinate whose unit string was selected and take that label. Either way,
adding the chosen equations gives $0=1$. A verifier need only add the rows.

Conversely consider the base tuple and the $q(r-1)$ tuples obtained by changing
exactly one address. Any right-hand sides on these $D$ tuples are possible
simultaneously. Set $c$ to the value at the base tuple and each $d_{i,j}$ to the
change at the corresponding tuple. Choose base bits with that sum and fill in
the other bits accordingly.

For each fresh row a deterministic procedure inspects, give the next of these
$D$ tuples and offset zero. Through $D$ inspections, every proposed label is
consistent on all the rows seen. Even if the procedure guesses a label without
evidence, we can take a board fitting that label and set the offsets on all
remaining rows to make the label correct. This proves the deterministic
assertion of Theorem 1.

### 2.1 Randomization with unrestricted evidence

This section will also explain why we can analyze a fixed number of independent
random tuples when the procedure chooses its own rows.

Choose every $A(x)$ independently and uniformly, and set $g=0$. Fix the random
coins of a searcher. Every fresh inspection gives an independent uniform tuple.
Indeed, the sequence of replies reconstructs the sequence of addresses the
procedure asked for. Any specified sequence of $m$ replies therefore fixes the
values at $m$ different inputs and has probability $R^{-m}$. We can cache
repeated questions and pad early termination by inspecting fresh rows. The
argument also works when $g(x)$ is a fixed function of $x$ and its own tuple. It
need not work if $g$ reveals information about tuples at other rows.

**Lemma 2.** Fix $0<\epsilon<1$. With $m\le(1-\epsilon)k$, independent uniform
tuples give linearly independent left sides in (1) with probability tending to
one as $q\to\infty$.

**Proof.** A nonempty subset of $s$ rows sums to zero if the $s$ addresses in
each block use every value an even number of times. Let $p_s$ be the probability
of this event in one block. It vanishes for odd $s$. For even $s$ we can pair
the occurrences of every value, so

$$
               p_s\le (s/r)^{s/2}.
$$

There are at most $s^{s/2}$ pairings and each prescribed pairing costs
$r^{-s/2}$. Also, using independent uniform signs on the $r$ addresses,

$$
              p_s=2^{-r}\sum_{j=0}^r\binom rj(1-2j/r)^s.
              \tag{2}
$$

In fact the product of the signs read has expectation one for even counts and
zero otherwise. Conditioning first on the number of negative signs gives (2).

It suffices to bound $\sum_{s=1}^m\binom ms p_s^q$. For $s\le r/2$, using
$\binom ms\le(em/s)^s$, the summand is at most

$$
              \left[ eq (s/r)^{q/2-1}\right]^s.
$$

Its sum tends to zero by a geometric series. For $r/2<s<Br$, with $B$ a fixed
positive integer, use $p_s\le p_{r/2}\le2^{-r/4}$ for $q\ge2$, by monotonicity
of the even moments in (2). There are at most $Br(2eq)^{Br}=2^{o(k)}$ subsets in
this range, and each costs at most $2^{-k/4}$.

Finally for $s\ge Br$, pair opposite signs in (2) and use $1-2j/r\le\exp(-2j/r)$
on the first half. This gives

$$
                    p_s\le 2^{1-r}(1+e^{-2B})^r .
$$

Choose $B$ so $\log_2(1+e^{-2B})<\epsilon/2$. Multiplying the $q$th power of
this bound by $2^m$ gives at most $2^{q-\epsilon k/2}$, which tends to zero.
$\square$

Independent left sides fit every right-hand side. Thus with high probability
there is no sound exclusion on the inspected rows. This holds after averaging
over the coins as well. A procedure succeeding on every oracle with probability
at least $2/3$ would also succeed with at least that probability on the random
one. This proves the randomized assertion in part 1.

## 3. Two rows suffice for resolution

Two distinct rows $x,z$ with $A(x)=A(z)$ give an exclusion. If $g(x)\ne
g(z)$, take label zero. Otherwise take a coordinate on which $x$ and $z$ differ.
The two equations have the same left side and opposite right sides.

Such rows exist since $2^{k+1}>R$. In fact all but at most $2+\log_2 R$ labels
have such a pair. If $u$ nonzero labels have none, the corresponding $u$ bits of
$x$ are determined by $(A(x),g(x))$. Each required right-hand side is constant
on each fiber of $A$. Since all $2^u$ patterns occur, $2^u\le2R$. There is just
one other label.

The two equations of a conflicting pair supply every one of the $2^q$ clauses
forbidding an assignment on their $q$ variables. Resolve clauses in pairs on the
last variable, then on the next to last, and continue to the empty clause. This
uses $2^q$ input lines and $2^q-1$ inferences.

### 3.1 A search that works on every oracle

Take $u$ to be the least power of two with $u^2\ge8R$. Use $u^2$ different rows
in a square array. This is possible for $q\ge2$ since
$2\log_2 u\le q^2+4\le k+1$. For $q=1$ inspect all rows.

Call a row heavy if at least three entries of the square have its tuple. At most
$2R\le u^2/4$ entries are light. In at least half the columns, at least $u/2$
entries are heavy.

Inspect one uniformly chosen column. If it contains a repeated tuple, we are
done. Otherwise, if at least half its entries are heavy, they account for at
least $u$ **other** entries with tuples we have just seen. Now sample $u$
entries independently and uniformly from the square. The probability of missing
all these other entries is at most

$$
                     (1-1/u)^u\le1/2,
$$

using $(1+1/u)^u\ge2$. Thus one attempt succeeds with probability at least
$1/4$. Four independent attempts suffice for probability greater than $2/3$. We
need only compute row names when inspecting them. This proves part 2.

### 3.2 The separated groups of the sparse oracle argument

One might try to search directly for the proofs in
[§3 of the sparse oracle paper](logarithmic_queries.md#3-a-tree-that-can-be-checked-without-the-table).
In this example those proofs are equivalent to collisions with opposite
right-hand sides.

To see this, split the $q$ questions into consecutive nonempty rounds. At a node
of the proof tree there is a group for each of more than $wk$ choices, where $w$
is the number of address slots in the round. Each group has one child for every
possible reply word. The leaves contain row names. Group membership at the node
includes the rows under **all** its replies. For each slot, the sets of
addresses taken in groups where that slot varies must be disjoint. At each leaf
the parity along the path must disagree with the required right-hand side of the
named row.

At most $wk$ groups can have any varying slot. Choose an entirely constant group
and follow an arbitrary reply. Repeat until the last round. Choose a constant
group again and now use two replies of opposite parity. The two leaves must have
different right-hand sides. Their address tuples agree throughout, since the
queries of a row are independent of the replies. Conversely, given a conflicting
pair, use at every leaf whichever row makes the leaf check pass. All groups are
constant in all slots.

This argument works with repeated slots as well, provided the group count uses
the actual number of slots. Deterministically, $R+1$ inspections suffice and are
necessary to find such a proof. We can answer the first $R$ distinct inspections
by different tuples. For random tuples, the chance of any repeat in $m$
inspections is at most $\binom m2/R$, even for adaptive choices by §2.1. Thus
the randomized cost is $\Theta(\sqrt R)$.

The same reasoning does not apply to resolution. The four rows of §1.2 already
show why. We now bound the probability of a short proof using **any** collection
of rows that the searcher has obtained.

## 4. A finite bound for shared proofs

Write $S_x=\{(i,a_i(x)):1\le i\le q\}$ for the cells of a row. Allow a proof to
list any clause implied by one row equation, or any clause implied by two
earlier clauses. The only variables are the original cells. We may use
nontautological clauses throughout, represented by a set of variables and one
forbidden assignment. A clause has width equal to the size of that set.

**Theorem 3.** Let $n,\ell$ be integers satisfying

$$
  n\ge2,\qquad q+2n+2\le n^2,\qquad 2\ell+4n\le q,\qquad \ell\ge2n.
$$

For independent uniform tuples and offsets zero, after at most

$$
                 m=2^{q(\ell-2n)}
$$

adaptive inspections, the probability that there is **any** right-hand side on
these rows with a refutation of at most $2^{n^2}$ lines is at most $2^{-n^2}$.
This includes randomized searchers.

For part 3 of Theorem 1 take $n=\lceil q^{2/3}\rceil$ and
$\ell=\lfloor q/2\rfloor-2n$. The conditions hold for all sufficiently large
$q$. The line allowance exceeds every fixed polynomial in $k$, and the
inspection allowance is $2^{q^2/2-o(q^2)}$.

### 4.1 Expansion and a minimal implication

For a set of rows $E$, write $N(E)=\bigcup_{x\in E}S_x$. Its boundary
$\partial E$ consists of those cells that occur in exactly one of its rows. Set

$$
                t=2^{2n},\qquad a=q-\ell.
$$

Call the exposed rows expanding if

$$
              |N(E)|\ge a|E|\quad\text{whenever }|E|\le2t. \tag{3}
$$

Counting incidences gives $q|E|\ge2|N(E)|-|\partial E|$, so (3) implies
$|\partial E|\ge4n|E|$ on the same range.

We use the minimal-implication argument of
[Ben-Sasson and Wigderson, §§5–6](https://people.inf.ethz.ch/emo/SatSem05/Papers/BensassonWidgerson01.pdf#page=11).
We will restrict variables while controlling the effect only on the input rows
used by a particular proof.

Fix some cells to arbitrary bits. Say that a set of equations forces a clause
if, among assignments respecting the fixed bits, every solution to those
equations satisfies the clause.

**Lemma 4.** If $E$ is inclusion-minimal among sets of rows forcing a clause
$C$, then every unfixed cell in $\partial E$ occurs in $C$.

**Proof.** Let such a cell occur in row $x$. Removing $x$ leaves a solution to
all remaining rows that violates $C$, by minimality. If the cell were absent
from $C$, we could set it to make $x$ true, changing no other equation and
leaving $C$ false. $\square$

**Lemma 5.** Suppose (3) holds. A refutation is impossible if some restriction
has both of the following properties.

1. It fixes at most $2n$ cells of each row cited in the proof.
2. It satisfies every proof clause of width at least $2nt$.

**Proof.** For any set $E$ of at most $2t$ cited rows, at least $2n|E|$ cells of
its boundary are still free. We prove by induction on the lines that every
clause is forced by at most $t$ cited rows.

A satisfied clause needs no rows. An input line needs at most one. For an
inference, take the union of the sets forcing the two parents. The union forces
the conclusion by soundness and has size at most $2t$. Reduce it to a minimal
such set $E$. If the clause was not already satisfied it has width less than
$2nt$, hence $2n|E|<2nt$ by Lemma 4. This proves the induction, regardless of
how often either parent is used.

Apply Lemma 4 once more to a minimal set forcing the empty clause. It must have
size zero since the clause contains no cells. But the restriction alone has a
completion, a contradiction. $\square$

### 4.2 Restricting just the proof

**Lemma 6.** If (3) holds then no choice of right-hand sides gives a refutation
of at most $2^{n^2}$ lines in the system of Theorem 3.

**Proof.** Suppose such a proof is given. Independently at each cell take one of
$d+2$ equiprobable choices, where $d=2^n$. One choice fixes zero, one fixes one,
and the other $d$ choices leave the cell free.

For a particular input row the chance that at least $2n$ of its cells are fixed
is at most $2^q(2/(d+2))^{2n}$ by a union bound over possible subsets. There are
at most $2^{n^2}$ cited input rows, even when we inspected many more. Thus the
total probability of losing a cited row is at most

$$
          2^{n^2+q}(2/2^n)^{2n}=2^{q+2n-n^2}\le1/4.
$$

A clause of width at least $2nt$ escapes satisfaction with probability at most
$((d+1)/(d+2))^{2nt}$. Since $(1+1/(d+1))^{d+1}\ge2$ and $(d+1)(n^2+2)\le 2nt$,
the probability of any such escape is at most $2^{n^2}2^{-(n^2+2)}=1/4$. For the
last numerical inequality use $d\ge n+1$, so $(d+1)(n^2+2)\le 2d\cdot nd=2nt$.

Some restriction therefore satisfies Lemma 5. This contradicts the existence of
the proof. The restriction can depend on the entire proof. We never need a union
bound over proofs or over target functions. $\square$

## 5. Counting repeated cells

For an expanding family, Lemma 6 rules out the existence of a short proof. We
finish by estimating the chance that expansion fails. Here we use the $mq$
independent uniform choices of addresses supplied by §2.1.

**Lemma 7.** For a specified set of $s$ rows, the probability that
$sq-|N(E)|\ge j$ is at most

$$
                \binom{sq}j(s/r)^j,\qquad 0\le j\le sq.
$$

**Proof.** Mark one representative occurrence of each cell. At least $j$
positions are left. Choose $j$ of them to omit. Each omitted position can be
reconstructed from its block number and the number of one of the $s$ rows
containing the representative in that block. Hence for each choice of omissions
at most $r^{sq-j}s^j$ arrays are possible. Divide by $r^{sq}$ and sum over the
choices. $\square$

If (3) fails on a set of $s$ rows, we may take $j=s\ell$. There are at most
$m^s$ choices of the rows. With

$$
                         B=m2^q(2t/r)^\ell,
$$

the probability of any failure is at most $\sum_{s=1}^{2t}B^s$. In fact

$$
\begin{aligned}
 \log_2(2t B)
 &\le 2n+1+q(\ell-2n)+q+(2n+1-q)\ell\\
 &= 2n+1+q-2nq+(2n+1)\ell\\
 &\le 1+3q/2-nq-4n^2\\
 &\le -n^2 .
\end{aligned}
$$

For the penultimate line use $\ell\le q/2-2n$. The last line uses $n\ge2$. In
particular $B\le1$, so the sum is at most $2tB\le2^{-n^2}$. Lemma 6 proves
Theorem 3 and finishes Theorem 1. $\square$

### 5.1 How large can the proof allowance be?

For a concrete tradeoff, set $q=4cn$ for an integer $c\ge3$, $\ell=(2c-2)n$ and
$n\ge4c+4$. Then the bounds of Theorem 3 are

$$
\begin{aligned}
 \text{inspections} &\le R^{1/2-1/c},\\
 \text{proof lines} &\le R^{1/(16c^2)},\\
 \text{success probability} &\le R^{-1/(16c^2)}.
\end{aligned}
$$

Here the probability is over the random oracle and any coins of the searcher.
Even a substantial increase over polynomial proof length leaves an obstruction
for this many inspections. The short proof on the full row universe still has
just $2r-1$ lines.

### 5.2 When exactly one candidate is correct

Fix any board $s_*$ and any label $y_*$. After choosing $A$ let

$$
                g(x)= F_{y_*}(x)+\sum_i (s_*)_{i,a_i(x)}.
$$

The label $y_*$ is now correct on every row. Fresh tuples still have their
original distribution, by §2.1. For any other $y$, the function $F_y+F_{y_*}$ is
balanced. Each of its two values has $2^k$ rows. The probability that one fixed
tuple is absent on at least one side is at most $2(1-1/R)^{2^k}$, by testing for
absence separately on either side. A pair on opposite sides with this tuple has
opposite right-hand sides for $y$.

Taking the union over the $k+1$ alternatives, with probability at least

$$
                         1-2(k+1)\exp(-2^k/R)
$$

all of them have two-row refutations. This tends to one. Thus the lower bound on
finding short refutations persists under the promise that one candidate is
correct and every other candidate has a short refutation. The promise may even
specify the correct candidate if the task still requires a refutation for a
different one.

## 6. Scope and verification

The explicit CNF for one target would have $2^{k+1}2^{q-1}$ indexed clauses. The
complexity of reading that input dwarfs the inspection bounds here. For the
problem of finding refutations in time polynomial in explicit input length and
shortest proof length, see
[Atserias and Müller](https://arxiv.org/abs/1904.02991). Our argument does not
separate P from NP or give a lower bound against all algorithms for that
problem.

In the application to sparse sets there is a further distinction. We are given a
program for querying the addresses on a row. An algorithm may inspect its code,
exploit properties of the reduction or use other SAT instances. Theorem 3 rules
out a general search for these short proofs using only the exposed rows. The
linear calculation in §2 is an example of what can be gained by changing the
form of evidence. It relies on a parity rule, which a general sparse reduction
need not have.

### 6.1 Lean

The [Lean project](../knowing/lean/README.md) uses the namespace
`Knowing.RowSearch`. The following are entries to the proof.

- [BlockRank](../knowing/lean/Knowing/BlockRank.lean) proves the independent
  tuple construction and the compressed upper bound.
  [ForbiddenColumn](../knowing/lean/Knowing/ForbiddenColumn.lean) gives the
  linear witness, its soundness and the two-row test.
- [CommonTuple](../knowing/lean/Knowing/CommonTuple.lean) proves both directions
  of §3.2 for the separated trees, using
  [the original verifier predicate](../knowing/lean/Knowing/RoundCertificate.lean).
- [HiddenRows](../knowing/lean/Knowing/HiddenRows.lean) proves Theorem 3 for any
  transcript with distinct inspections whose row names can be recovered from the
  replies. This includes each fixed choice of random coins.
  [AdaptivelyRead](../knowing/lean/Knowing/AdaptivelyRead.lean) counts
  transcripts. [SharedProof](../knowing/lean/Knowing/SharedProof.lean) defines
  the proof format and proves Lemma 5.
  [ShortRefutation](../knowing/lean/Knowing/ShortRefutation.lean) proves the
  restriction bound. [RepeatedCells](../knowing/lean/Knowing/RepeatedCells.lean)
  and [RareOverlap](../knowing/lean/Knowing/RareOverlap.lean) count the possible
  arrays.
- [OppositeRows](../knowing/lean/Knowing/OppositeRows.lean) checks the short
  derivation in the same format.
  [FindShort](../knowing/lean/Knowing/FindShort.lean) and
  [BirthdaySearch](../knowing/lean/Knowing/BirthdaySearch.lean) prove that the
  sampling procedure finds a pair giving such a proof with probability at least
  $1/4$.

The asymptotic estimates, Lemma 2, §5.2 and the interpretation of the derivation
as ordinary resolution are on paper. The linear witness proof in Lean is
existential. Gaussian elimination computes it.

### 6.2 Finite checks

The [experiment](../knowing/experiments/check_hidden_rows.py) enumerates
1,052,736 exclusions and checks each against all possible boards at its
parameters. It constructs ordinary resolutions and feeds the bytes to the
[existing proof checker](../knowing/experiments/resolution.py). These counts
include the proof lines copying the input clauses. The experiment uses local
indices for the two rows, so the byte counts omit the two row names.

| Questions | Lines |   Bytes |
| --------: | ----: | ------: |
|         4 |    31 |     601 |
|         8 |   511 |  22,835 |
|        12 | 8,191 | 653,149 |

The checker rejects all 24 changes of input in the test. Further checks cover
the separated trees, minimal implications after fixing cells, the even moments
in (2), the distribution of adaptive transcripts and the counts in Lemma 7.
