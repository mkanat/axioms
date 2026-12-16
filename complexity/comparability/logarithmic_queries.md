# Logarithmic Queries to Sparse Sets

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Suppose a polynomial-time program decides SAT by asking $O(\log n)$ membership
questions of a sparse set. Each question can depend on the previous replies.
**Then $\mathrm{NP}=\mathrm{coNP}$.** This holds for every polynomial bound on
the number of yes entries, with no effectiveness assumption on the set.

The proof gives a polynomial certificate for unsatisfiability. The verifier runs
the program on selected inputs with hypothetical replies. It compares the
addresses written on different runs. It never has to check a reply against the
sparse set. The certificate is a tree with one input per leaf. The proof that it
exists uses exponentially many inputs.

The result relativizes, and a superlogarithmic query allowance admits oracle
counterexamples even for nonadaptive questions. The
[Lean theorem](../knowing/lean/Knowing/SparseEquality.lean) includes the
polynomial clock and the passage to the two complexity classes. The existence of
the SAT program is an assumption. Whether the assumption gives
$\mathrm P=\mathrm{NP}$ remains open here.

## 1. What the program knows

Imagine a table in which exactly one address is marked. A program reads one bit
from the table and returns it. If we show two runs on which it reads two
different addresses, it cannot return one on both. We can check that fact
without knowing the marked address.

With more questions there are two difficulties. The program chooses the next
address in light of previous answers. It can also compute an arbitrary function
of the input and the answers at the end. We will give it a collection of inputs
for which the outputs would be prescribed if a particular string were the unique
solution to a problem. A short record of runs will rule out that possibility.

Write $\lambda(n)=\lceil\log_2(n+2)\rceil$. At length $n$ the program can ask
about membership in a set $A_n$ of at most $p(n)$ binary strings, for a fixed
polynomial $p$. All inputs of that length use the same set. We require total
polynomial time on every reply history, including the cost of writing the
addresses. Queries may repeat. The sets $A_n$ need not be computable.

**Theorem 1.** If a language $D$ that is NP-hard under polynomial-time many-one
reductions has such a program using at most $c\lambda(n)$ questions, for a
constant $c$, then $\mathrm{NP}=\mathrm{coNP}$.

In particular, this applies to a reduction of SAT to a single sparse set $S$. A
polynomial $b(n)$ bounds the lengths of the addresses. Take
$A_n=S\cap\{0,1\}^{\le b(n)}$. Conversely we can combine the tables by prefixing
an address in $A_n$ with $1^n0$. The resulting set is sparse. A program that
reads logarithmically many individually addressed bits of polynomial advice is
another special case.

### 1.1 The two bounds

[Ogiwara and Watanabe](https://epubs.siam.org/doi/10.1137/0220030) obtained
$\mathrm P=\mathrm{NP}$ for a constant number of nonadaptive queries. A constant
number of adaptive queries can be expanded into a constant number of parallel
queries.
[Homer and Longpré](https://www.sciencedirect.com/science/article/pii/S0022000005800066)
gave a deterministic $2^{O(\log^2 n)}$ time bound at logarithmically many
parallel questions or doubly logarithmically many adaptive questions in
[Corollaries 8 and 9](https://www.academia.edu/164797260/On_reductions_of_NP_sets_to_sparse_sets).

Our companion paper
[A Binomial Bound for Sparse Oracles](sparse_oracles.md#1-two-budgets) gives
deterministic polynomial time if $\binom{q+k}k$ is polynomial, where $q$ counts
the questions and $k$ bounds the number of marked addresses. For $q=O(\log n)$
and $k=n^{O(1)}$ it gives deterministic time $2^{O(\log^2 n)}$. Take
$q=\lambda(n)$ and $k=n$, for instance. There are only polynomially many
possible reply words for a single input. But already the choices of $q$ marks
out of $k$ are too numerous for that proof to give polynomial time.

Here we prove a different consequence for the entire logarithmic range. We allow
the verifier of unsatisfiability to receive a proof. It must be possible to
check the proof in polynomial time, including all comparisons across runs. The
new use of the logarithmic bound is that we can divide the queries into a
**constant number of rounds**, with a polynomial number of possible replies per
round.

## 2. One reply for many inputs

Call the inputs we test **rows**. A group is a nonempty set of rows. At one
position in a computation, write $f(x)$ for the address asked on row $x$. Call
an address $v$ _varying in a group_ if some row there asks $v$ and some other
row there asks a different address. Thus a constant position contributes no
varying addresses.

A list of groups is _separated_ for $f$ if each address varies in at most one
group. The groups may overlap. In particular a constant address in one group can
vary in another.

**Lemma 2.** For positive integers $m,a$, given $m$ pools of rows, each of size
at least $2ma$, we can retain at least $a$ rows in each pool so the resulting
groups are separated for $f$.

**Proof.** Among sets of addresses that supply at least $a$ rows in some
remaining pool choose a set $U$ of smallest cardinality. Assign the rows with
addresses in $U$ from one such pool to its group and retire the pool.

If $|U|=1$ the group is constant. Leave the other pools alone. Otherwise
partition $U$ into two nonempty pieces. By minimality each piece supplies fewer
than $a$ rows in **every** remaining pool. Delete the rows with addresses in $U$
from those pools. We lose fewer than $2a$ rows per pool, and no later group uses
these addresses. In either case there are at least $2(m-1)a$ rows left in every
remaining pool after the first step. Repeat. $\square$

For example, the three address sets $\{u\}$, $\{u,v\}$ and $\{w,z\}$ are
separated for distinct $u,v,w,z$. Marking $u$ changes the membership bit within
the second group alone. Every row in the first group gets a yes.

Consider $s$ positions, called slots, with one address function $f_i$ per slot.
We require separation for each slot separately.

**Corollary 3.** From a pool of at least $(2m)^s a$ rows we can take $m$ groups
of at least $a$ rows each, separated at all $s$ slots. If there are at most $K$
marked addresses and $m>sK$, at least one group has the same vector of
membership bits on every row.

**Proof.** Start with $m$ copies of the pool. Apply Lemma 2 one slot at a time,
reducing the required size by a factor of $2m$ at each step. Taking a subset
preserves previous separations. If a membership bit differs within a group, a
marked address varies there at the corresponding slot. Each pair consisting of a
slot and a marked address can account for just one group. $\square$

## 3. A tree that can be checked without the table

Fix a program with $d$ rounds. At a given history the program specifies $s$
slots. On any row, the next reply word is determined by the membership bits at
those slots, by the same rule for every row at this history. There are $z$
possible reply words. After the last round the program outputs a bit $g_h(x)$
depending on the row and the full history $h$.

For example, take $w$ consecutive adaptive questions. List the address of
question $i$ under each hypothetical history of $i-1$ bits within the round.
These $2^w-1$ slots determine the actual $w$-bit reply word by walking down the
binary decision tree. We can repeat positions to use $s=w2^w$ slots, as in Lean.
The branching on replies costs only $z=2^w$.

Let $F(x)$ be a proposed output for each row. We want evidence that the program
cannot give those outputs on **all** rows with any table of at most $K$ marks.
Fix $m>sK$. Use a tree of depth $d$. Each internal node has one child for each
pair

$$
             (\text{group number},\ \text{reply word}).
$$

There are $L=(mz)^d$ leaves. Write down just one row at each leaf. On a path the
reply words specify the history, including hypothetical histories that might
never occur. The group numbers have no effect on the program.

The verifier makes two checks.

1. At each internal node, form the $m$ groups from the rows below it, using the
   group number of the outgoing edge and taking the union over **all** its reply
   words. At this node's history check separation at every slot.
2. At each leaf with row $x$ and history $h$, check $g_h(x)\ne F(x)$.

**Lemma 4 (soundness).** If both checks pass then, for every allowed table, the
program disagrees with $F$ on at least one of the recorded rows.

**Proof.** Fix the table. At the root, Corollary 3 gives a group with a common
vector of membership bits. All its rows get one common reply word. Follow that
group's edge for that word. Every row below the new node reached it with the
stated replies. Repeat until the leaf check gives the disagreement. $\square$

The strict inequality $m>sK$ matters. For one slot, one mark and one group, ask
the row itself as the address and return the reply. Take $F(0)=0$ and $F(1)=1$.
Put row 1 under reply 0 and row 0 under reply 1. Both leaf checks pass and there
is no other group to compare with. Marking just address 1 nevertheless computes
$F$ correctly.

### 3.1 Existence of the tree

Suppose we have one proposed column $F_y(x)$ for each label $y$ in a set $Y$.
Fix a row universe $X$. Assume that for every subset of at least $a$ rows, at
most $t$ columns can coincide there with any one function of the row.

**Lemma 5 (supply).** If $$
               |X|\ge (2m)^{sd} a ,
$$ then all but at most $Lt$ labels have a passing tree, where $L=(mz)^d$.

**Proof.** Begin with $X$ at the root. Use Corollary 3 to get separated groups
of size at least $(2m)^{s(d-1)} a$. Give each child its corresponding group as a
pool, copying the same pool to all the reply words for that group. Proceed at
the child's own history. At every leaf we have at least $a$ rows. At most $t$
columns can agree with $g_h$ throughout that leaf's pool. Take the union of
these exceptions over the $L$ leaves.

For any label outside the union, select one disagreeing row from each leaf's
pool. At every node we have only taken subsets of the separated groups, so the
first check still passes. The selections ensure the second. $\square$

Only the selected rows enter the certificate. The large pools prove its
existence and do not enter the verifier's clock.

## 4. Many labels using short questions

We want more than $Lt$ labels. There is a circularity to avoid. The size of a
question to $D$ controls the number of questions, the number of relevant marks
and hence $L$. If we include a separate bit for each label in the input to $D$,
the polynomial bound on $L$ might always exceed the number of labels.

Take $Y=\{0,1\}^r$ and $t\ge1$. All vector operations are over the binary field.
Let $b$ be the least power of two at least $2t^2$. We identify the $b$ possible
buckets with binary vectors of length $\log_2 b$.

**Lemma 6.** There exist $rt+1$ linear maps $C_j$ from the label space to the
buckets such that on every set of $t$ labels at least one map is injective.

**Proof.** A uniformly random matrix sends a fixed pair of different labels to
the same bucket with probability $1/b$. A union bound over the pairs shows that
fewer than half the maps fail for any fixed set of $t$ labels. There are at most
$2^{rt}$ such sets. Take $rt+1$ independent matrices and use the union bound
again. $\square$

A row $x$ is a binary table indexed by the map number and the bucket. Write
$P=(rt+1)b$ for the number of cells, so $|X|=2^P$. Define

$$
                   F_y(x)=\bigoplus_{j=1}^{rt+1} x(j,C_j y).
$$

The row and the matrices take space polynomial in $r,t$. The number of labels
can be exponential in $r$.

**Lemma 7.** With the matrices of Lemma 6, on any set of more than $2^{P-t+1}$
rows, fewer than $t$ columns can agree everywhere with a given function.

**Proof.** Take $t$ labels. Choose a matrix $C_j$ separating them. Each column
uses one cell of row $j$ of the table that none of the other chosen columns
uses. Fix the $P-t$ remaining bits. For the $t$ columns all to equal zero there
is exactly one choice of the private bits. For all to equal one there is also
exactly one choice. Even if the common value can depend on the whole table, this
leaves at most $2\cdot 2^{P-t}$ rows. $\square$

In particular, a passing certificate exists for at least one label if

$$
            3(2m)^{sd}\le 2^t,
                 \qquad (mz)^d t < 2^r .                     \qquad (1)
$$

Indeed take $a=2^{P-t+1}+1\le 3\cdot 2^{P-t}$ and use Lemmas 5–7. The first
inequality pays for thinning the row pools. The second pays for the number of
leaves. The verifier can receive the matrices as part of the certificate. It
need only check their format. **Soundness holds for every choice of the
matrices**, since Lemma 4 uses no independence.

## 5. Certifying a wrong label

Let $V(y,w)$ be a Boolean circuit. We call $y$ the projection and $w$ the rest
of the witness. There can be many witnesses with the same projection. For any
binary matrix $H$ with $r$ rows acting on $y$, we seek a label $\ell$ subject to
just one requirement.

> If exactly one projection $y_*$ has a witness, then $\ell\ne H y_*$.

We require a short certificate that passes for some label even when there are no
witnesses or many projections. On those inputs any label is permitted.

For any proposed matrices $C=(C_j)_j$ and row $x$, use the NP question

$$
                \exists y,w\quad V(y,w)=1\ \land\ F_{Hy}(x)=1 .       \qquad (2)
$$

Use the reduction to $D$ and then the hypothesized program. If the projection is
unique, the correct answer is $F_{Hy_*}(x)$ for **every** $C,x$. Given a label
$\ell$, check the tree of §3 with $F_\ell$ as target. A passing tree therefore
certifies the requirement, by Lemma 4 applied to the actual table. We now
arrange that a tree exists.

### 5.1 Choosing the sizes in order

Let $N$ be the circuit description length, including the positions of its
projection. Include an arbitrary proposed $r$ in unary and write $n$ for the
combined length. We may use $n=N+r+O(1)$ with a delimiter. Set

$$
                 w_0=\lambda(n),\qquad t=(n+2)^6 .
$$

The sizes of $H,C,x$ and the time to check a witness of (2) are bounded by fixed
polynomials in $n$, uniformly in the as yet unspecified $r$. Hence the reduction
always produces a word of length at most some polynomial $B(n)$. For questions
of different lengths use the single table of tagged addresses

$$
             A=\{(i,u):0\le i\le B(n),\ u\in A_i\}.
$$

There is a polynomial bound $K$ on its size, by summing $p(i)$ over this
interval. Tag each address with the actual length of its input to $D$. The
number of questions is bounded by $d w_0$ for some **fixed** positive integer
$d$ because $\lambda(B(n))=O(\lambda(n))$. Extend the program after termination
with ignored replies. Divide the questions into $d$ rounds of $w_0$ questions
each. Use

$$
              s=w_0 2^{w_0},\qquad z=2^{w_0},
                  \qquad m=sK+1 .
$$

We may increase $m$ to an integer polynomial upper bound. Each of $s,z,m$ is
polynomial in $n$. Since $sd\log_2(2m)=O(n\log^2(n+2))$, the first inequality in
(1) holds for all sufficiently large $n$. And $(mz)^dt$ is polynomial in $n$,
with fixed degree. **Now** take $r=C_0\lambda(N)+C_1$. Choose $C_0$ larger than
that degree and then increase $C_1$ for the finitely many small lengths. This
works uniformly since $2^{C_1}$ dominates every fixed power of $1+C_1$ and
$n=O((1+C_1)(N+2))$. Both inequalities hold, while $2^r$ is polynomial in $N$.

### 5.2 What the verifier reads

The certificate consists of the label, one list of matrices $C$ shared across
the tree and one row $x$ per leaf. To evaluate a slot at a node, use that leaf's
row in (2), reduce to $D$ and simulate with the history leading to the node
followed by the prescribed partial replies within the round. Do this for all
descendant leaves. Test the varying ranges within that slot for overlap between
groups. At each leaf use the entire reply history for the output test.

All these computations are polynomial in $N$. In particular the verifier can
compare all pairs of descendant leaves, and no question (2) contains the tree.
Lemma 4 gives soundness even when the certificate was chosen maliciously. For
existence, first fix matrices from Lemma 6, then apply Lemma 5 to the resulting
program on rows. The order matters because the program may inspect the matrices
in its input.

We have proved the following statement.

**Proposition 8.** Under the hypothesis of Theorem 1, every circuit $V$ has a
computable length $r$ as above. For every $H$ of that height, some label has a
polynomially checkable certificate, and every certified label satisfies the
requirement of §5.

## 6. Removing the uniqueness condition

For completeness we give the transfer from
[Logarithmic Membership Comparability of SAT Implies P = NP](one_wrong_answer_sheet.md#4-from-a-list-to-an-assignment)
in the form needed here. To verify unsatisfiability we will guess certificates
whenever we need to delete candidates. Reject the proof if any check fails.

### 6.1 Two matrix facts

Given a family of $Q$ sets each containing $M$ different strings of length $j$,
we can find a linear map $H$ to $b=2^h$ values with at most $Q\binom M2/b$ total
colliding pairs, counted separately in each set. Charge a pair to the last
coordinate where the strings differ. Choose columns of $H$ from left to right.
At the charged coordinate exactly one of the $b$ column values causes the
collision. Take a least charged value. Everything takes time polynomial in
$Q,M,j,b$.

- For a single set with $M\ge b^2$, the image is full. If $D$ values occur,
  Cauchy–Schwarz on their multiplicities gives $M^2/D\le M+M(M-1)/b$, so
  $D>b-1$.
- For $M=b$, some equation $Hx=v$ meets more than half the sets and $H$ has rank
  $h$. Indeed the number of distinct values on a set is at least $b$ minus its
  collision count. The average image size is at least $(b+1)/2$. Count how many
  sets each value hits. Since some image contains more than $b/2$ values, the
  range is the full vector space.

### 6.2 A list containing the projection if unique

For circuit $V$ from §5 use $b=2^r$ from Proposition 8. Start with the empty
prefix. At each position append both bits to every surviving prefix. Whenever
there are at least $b^2$ prefixes, choose $H$ giving all $b$ values on them.
Extend the matrix by zeros on the suffix. Read and verify a certified label for
this $H$ and delete the prefixes with that label. Repeat until fewer than $b^2$
remain.

Every deletion makes progress. If there is just one possible projection, its
current prefix always survives. Every input allows a complete sequence of
successful certificates. The list of prefixes never enters (2), and the cost is
polynomial in the size of $V$.

### 6.3 The first large level

Let $N_0\ge2$ bound the original encoding length and number of variables. Fix
$h=1+\lceil\log_2 N_0^2\rceil$ and $b_0=2^h$. At a stage let $G$ be the current
circuit with $k\le N_0$ free bits. Write $S_j$ for the unknown set of $j$-bit
prefixes that extend to a solution of $G$.

For a positive guess $a$ about $|S_j|$, form a temporary circuit with $a$
independent solutions of $G$, requiring their $j$-bit prefixes to be strictly
increasing. Project onto the ordered prefixes. At the true positive count there
is exactly one projection, namely the whole level in order. Run §6.2 on that
circuit. We try enough guesses that we never have to certify that a count is
correct.

First try $j=k$ and all positive counts through $b_0$, testing the well-formed
output rows directly on $G$. Reject the proof if a solution appears. This
catches every case with between one and $b_0$ solutions. For $k=0$ simply
evaluate the circuit.

If more solutions exist, the first level with at least $b_0$ extendible prefixes
has $b_0\le |S_j|<2b_0$ because a level can at most double in size. Also
$j\ge h$. Try every $h\le j\le k$ and $b_0\le a\le 2b_0$, skipping $a>2^j$. From
each well-formed increasing tuple on the lists retain its first $b_0$ prefixes
as a set at that depth. Thus if $G$ is satisfiable and we have not already
rejected, **at least one of the recorded sets consists entirely of extendible
prefixes**. The other sets need carry no information.

### 6.4 One fewer free bit

If no sets remain, accept the proof. If a depth supplies at least $2^k$ sets,
test all assignments and accept just when none works. This costs at most a
polynomial in the amount of data already produced.

Otherwise, at each depth repeatedly use the second matrix fact, recording the
equation and removing all sets it meets. Fewer than half the sets remain each
time. At most $k$ equations per depth suffice, hence at most
$k^2\le N_0^2\le 2^{h-1}$ in total.

Keep the **union** of the restrictions. Extend each equation by zero columns on
the suffix. Gaussian elimination parametrizes its solutions with $k-h$ bits. Use
$h-1$ bits to select an equation, assigning any spare codes to the first. The
resulting map $J$ from $k-1$ bits to $k$ bits hits a solution of $G$ whenever
one exists, by the all-extendible set in §6.3. A solution of $G\circ J$ also
gives a solution of $G$. Continue with $G\circ J$.

Feed the selector's outputs into one copy of $G$. Each stage adds $O(N_0^4)$
gates for the affine maps and selector. There are at most $N_0$ stages. The
temporary circuits use only $O(N_0^2)$ copies of the current circuit, and the
lists, trees and temporary circuits are discarded after each stage. Thus one
polynomial in the original length bounds all the questions and the **total**
proof length. The verifier can reject excess data.

An unsatisfiable circuit stays unsatisfiable, and certificates for each deletion
exist, giving an accepting proof. A satisfiable one must eventually cause
rejection along every sequence of checked deletions. We have put circuit
unsatisfiability in NP, proving Theorem 1. $\square$

## 7. Where the proof stops

The argument works relative to any auxiliary oracle $O$. Use oracle circuits,
allow the verifier access to $O$, and compile (2) as a question in
$\mathrm{NP}^O$. For a fixed $O$, a slot still specifies an address once we fix
the row and history. Only questions to the sparse set count against the stated
budget.

There is a sharp boundary for this relativizing implication. Suppose $q$ is
nondecreasing, computable in unary polynomial time and **not** $O(\log n)$. Take
$k=q$ in
[Theorem 7 of the companion paper](sparse_oracles.md#62-a-relativized-lower-bound).
There are $2^{q(n)}$ possible reply words, a quantity not bounded by any
polynomial. That construction supplies an oracle $O$ and a tally set such that
oracle circuit satisfiability reduces to the tally set with at most $q(n)$
parallel queries relative to $O$, yet
$\mathrm{UP}^O\not\subseteq\mathrm{coNP}^O$. In particular
$\mathrm{NP}^O\ne\mathrm{coNP}^O$. This includes budgets with an unbounded ratio
to $\log n$ even if the ratio does not tend to infinity.

The superlogarithmic obstruction has a history. See
[Homer and Longpré, Theorem 16](https://www.academia.edu/164797260/On_reductions_of_NP_sets_to_sparse_sets)
on separating P from NP and
[Arvind et al., §3, Theorem 3.10](https://www.academia.edu/82625887/Reductions_to_sets_of_low_information_content)
on preventing even a collapse of the Boolean hierarchy. The precise budget
statement above uses the companion construction.

At logarithmic cost, can we **find** a label as in Proposition 8
deterministically in polynomial time? That would give $\mathrm P=\mathrm{NP}$
under the same hypothesis. The procedure of §6 would run as a decision
algorithm. Lemma 2 by itself gives no such algorithm on the implicit pools of
§4. Even inspecting one pool in full can cost exponential time.

## 8. Checks

The [Lean project](../knowing/lean/README.md) checks the implication with the
Formal Conjectures complexity classes on binary tapes.

- [SeparatePools](../knowing/lean/Knowing/SeparatePools.lean) and
  [SeparateSlots](../knowing/lean/Knowing/SeparateSlots.lean) prove Lemma 2 and
  Corollary 3. [RoundCertificate](../knowing/lean/Knowing/RoundCertificate.lean)
  and [RoundSupply](../knowing/lean/Knowing/RoundSupply.lean) check the two tree
  arguments.
- [CoverHashes](../knowing/lean/Knowing/CoverHashes.lean) proves Lemma 6 by
  repeatedly halving the family of unseparated sets.
  [LabelColumns](../knowing/lean/Knowing/LabelColumns.lean) counts the rows.
  [ProbeRounds](../knowing/lean/Knowing/ProbeRounds.lean) relates the replies to
  the actual adaptive computation.
- [RoundSizes](../knowing/lean/Knowing/RoundSizes.lean) chooses the parameters
  after [SeedCompiler](../knowing/lean/Knowing/SeedCompiler.lean) bounds (2).
  [CertifiedLabel](../knowing/lean/Knowing/CertifiedLabel.lean) checks the
  polynomial cost of verifying an exclusion.
  [SparseEquality](../knowing/lean/Knowing/SparseEquality.lean) applies
  [the certified list transfer](../knowing/lean/Knowing/CertifiedClasses.lean)
  and states the consequence for binary 3-CNF directly as `RoundProof.sat`. The
  conversion of an ordinary oracle machine to next-address and output programs,
  and the discussion of relativization, are on paper.

The [finite checks](../knowing/experiments/check_rounds.py) compare accepted
certificates with direct simulation on every permitted marked set in three
examples. They also test the failed one-group variant from §3, overlapping
varying ranges and incorrect leaves.
