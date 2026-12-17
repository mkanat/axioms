# Eliminating Sparse Parity Oracles

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Suppose a polynomial-time program decides SAT by asking $q$ membership questions
in parallel and taking the parity of the replies. It may also flip the result as
a function of the input. All inputs of length $n$ share a table with at most $k$
yes entries. The addresses can be long binary strings.

**If $\sqrt{q+1}\log(q+k+2)=O(\log(n+2))$, then $\mathrm P=\mathrm{NP}$.** For
instance, we can eliminate logarithmically many questions with up to
$2^{O(\sqrt{\log n})}$ yes entries. With polynomially many yes entries the same
query bound gives deterministic SAT search in time $2^{O((\log n)^{3/2})}$.

The key step constructs a list of equations. Each equation tests the parity of
some nonempty set of answers. Every sparse table satisfies most equations on the
list. We prove a limit to this method by constructing matrices on which **all**
sheets in a small, nearly unbiased family are possible. Lean checks the
polynomial-time implication on binary 3-CNF and both finite results. The
existence of the program for SAT is a hypothesis.

## 1. What sparsity buys us

Suppose the program asks about $a,b$ on the first input, $b,c$ on the second and
$a,c$ on the third. The parity of the three adjusted answers is even. Each
address occurs twice. If we replace $c$ in the last question by a new address
$d$, the same prediction can fail. It fails exactly when one of $c,d$ is marked.

In general we have a binary matrix $V$. Each input gives a row and each distinct
address gives a column. The vector of answers, after any known flips, is the XOR
of at most $k$ columns. There may be far more columns than rows. In the example
with $d$ we would like many predictions in which $c$ and $d$ rarely occur. The
precise goal is one **common** list of predictions on which every individual
address is rarely able to change a prediction.

### 1.1 The problem and the bound

Let $D$ be NP-hard under polynomial-time many-one reductions. A deterministic
polynomial-time program on $x$ prints a bit $z_x$ and a set $V_x$ of at most
$q(n)$ binary strings, with $n=|x|$. Assume there are sets $A_n$ with
$|A_n|\le k(n)$ for which

$$
                 D(x) + z_x = |V_x\cap A_n| \pmod 2 .
$$

We allow a different table at every length, with no computability requirement.
For a single oracle $A$ take $A_n$ to be the part of $A$ through the maximum
address length at $n$. Repeated questions to the same address cancel in pairs.
Both budgets are computable in polynomial time on unary inputs with unary
outputs. All logarithms are base two.

**Theorem 1.** Write $F(n)=\sqrt{q(n)+1}\log(q(n)+k(n)+2)$ and
$F_*(l)=\max_{0\le n\le l} F(n)$. For some polynomial $p$, there is a
deterministic algorithm for circuit SAT search on descriptions of length $N$
with running time

$$
                      N^{O(1)} 2^{O(F_*(p(N)))} .
$$

It receives no oracle. In particular $F(n)=O(\log(n+2))$ gives
$\mathrm P=\mathrm{NP}$. For an NP-complete $D$ the converse to this implication
is immediate. If $\mathrm P=\mathrm{NP}$, print the answer in $z_x$ and use the
empty set.

Here are three examples. Take $L=\lceil\log(n+2)\rceil$.

| Questions            | Yes entries      | Deterministic search time |
| -------------------- | ---------------- | ------------------------- |
| $O(L)$               | $2^{O(\sqrt L)}$ | polynomial                |
| $O((L/\log(L+1))^2)$ | $L^{O(1)}$       | polynomial                |
| $O(L)$               | $n^{O(1)}$       | $2^{O((\log N)^{3/2})}$   |

The entries describe two separate resources. For example, the first line permits
an arbitrarily large constant in each exponent or multiplier.

### 1.2 What changes when answers are combined by parity?

[Ogiwara and Watanabe](https://epubs.siam.org/doi/10.1137/0220030) proved the
collapse for a constant number of parallel questions to a sparse set.
[Homer and Longpré](https://www.sciencedirect.com/science/article/pii/S0022000005800066)
studied growing query bounds. Our
[binomial bound](sparse_oracles.md#1-two-budgets) allows adaptive questions and
arbitrary final computation. Its cost parameter is $\binom{q+k}{k}$. One can use
whichever bound is smaller for parity. For example, a constant $k$ and
polynomial $q$ favor the binomial bound.

For $q=L$ and $k=\lceil 2^{\sqrt L}\rceil$, the binomial is at least $(k/q)^q$,
which is superpolynomial. The first line of the table gives polynomial time. For
$q=L$ and $k=n$, the general argument gives $2^{O(\log^2 N)}$ time. In that
regime [Logarithmic Queries to Sparse Sets](logarithmic_queries.md) also gives
$\mathrm{NP}=\mathrm{coNP}$ for arbitrary adaptive reductions. Whether the
parity assumption gives $\mathrm P=\mathrm{NP}$ for these last parameters
remains open here.

There is a more decisive distinction in the second line. Take $k=L$ and
$q=\lceil (L/\lceil\log(L+1)\rceil)^2\rceil$, replacing $q$ by its running
maximum to ensure monotonicity. This preserves its order of growth. The number
of possible sparse reply words is at least $\binom qk\ge(q/k)^k$ for all
sufficiently large $n$. It is superpolynomial.
[Theorem 7 of the binomial paper](sparse_oracles.md#62-a-relativized-lower-bound)
gives an oracle relative to which even circuit satisfiability has a parallel
reduction with these budgets to a tally set, yet $\mathrm P\ne\mathrm{NP}$. The
proof of Theorem 1 relativizes. In that world no parity reduction with the same
budgets can exist, even with arbitrary binary addresses.

### 1.3 Why the number of addresses matters

If every possible address were one of just $a(n)$ known strings, then $a(n)+1$
rows would always have a nonempty dependence on all the columns. This also works
for a polynomial bound on the number of distinct addresses at one input length,
without knowing their names in advance. A tally oracle with a polynomial bound
on query length is an example. In our setting the program can print a fresh
address on every input. We use the number of **marked** addresses in the proof
without ever identifying them.

## 2. One equation of low weight

For a matrix on $m$ rows let $U$ be the union of the printed sets. For a subset
$S$ of rows define

$$
              E(S)=\{a\in U:|\{i\in S:a\in V_i\}|\text{ is odd}\}.
$$

An equation predicts that the adjusted answers on $S$ have even parity. Its only
possible errors come from marked addresses in $E(S)$.

Choose integers $h\ge1,b\ge0$ with

$$
 q\le h^2,\qquad B=2^b\ge256(k+1)(h^2+1).
$$

Set $T_j=B^{j+1}$ for $0\le j\le h$, $P=T_h$ and $M=4hP^2$. The proof works on
any designated group of at least $M$ rows of width at most $q$. Other rows may
contribute addresses to $U$.

**Lemma 2.** Give each address a positive integer weight $w_a$. Write
$W=\sum_{a\in U}w_a$. We can find a nonempty subset $S$ of the designated rows
such that

$$
                   64(k+1)\sum_{a\in E(S)} w_a \le W.
$$

The algorithm uses only comparisons between weights. Its work is polynomial in
the printed data and the parameters $M,q,k$.

**Proof.** The top set at cutoff $T$ consists of the addresses $a$ for which at
most $T$ addresses have weight at least $w_a$. Thus a tie straddling the cutoff
stays out in full. The set has size at most $T$, by considering an address of
least weight in it. Outside the set, $T w_a\le W$.

Call the top sets at the specified cutoffs $H_j$. The $h$ bands
$H_{j+1}\setminus H_j$ are disjoint. Each designated row touches at most $h$
addresses in at least one band, since it has at most $h^2$ addresses. Some band
works for at least $4P^2$ rows. Keep those rows and fix that band. Put $T=T_j$.
There are at most $BT$ addresses in the band.

**Thinning the band.** While it has $u>2T$ addresses, delete one occurring in
the fewest surviving rows. Discard every row that contains it. At most a
fraction $h/u$ of the rows goes. Consequently the number of rows divided by
$\binom uh$ can only increase at a deletion. If we had to thin at all, the
fraction that survives is at least

$$
          \frac{\binom{2T}h}{\binom{BT}h}
              = \prod_{a=0}^{h-1}\frac{2T-a}{BT-a}
              \ge B^{-h} .
$$

Here $T\ge h$. At least $4P^2/B^h\ge4T$ rows remain in either case.

**Eliminating the common addresses.** Take the union of $H_j$ with the undeleted
part of the band. It contains $d\le3T$ addresses. Take any $d+1$ of the
surviving rows. On these $d$ coordinates find a nonempty dependence by binary
Gaussian elimination. Record the row indices as we add rows. Their set $S$
cancels on the entire top set $H_{j+1}$, since none of the selected rows touched
a deleted address.

There are at most $(3T+1)q\le4Th^2$ remaining occurrences. Each has weight at
most $W/(BT)$, so their total is at most $4h^2 W/B$. This proves the inequality,
including when the sum is empty. Every step uses finite lists of addresses,
counts and row operations. $\square$

The division into bands has a precedent in
[Gál, Hansen, Koucký, Pudlák and Viola's lower bound for depth-two encoders](https://www.cs.utexas.edu/~panni/ecc-ckt.pdf#page=10).
Here an address changes bands as we run the algorithm. The ability to find a
dependence for the current weights is essential.

## 3. A list that works for every hidden table

**Lemma 3.** We can print a nonempty list of equations such that, for every
choice of at most $k$ marks, at most $1/16$ of the equations fail. The work is
polynomial in the same parameters as in Lemma 2.

**Proof.** Let $r=\lceil\log(|U|+2)\rceil$, $D_0=64(k+1)$ and $t=32(k+1)r$.
Start all weights at one. Repeat Lemma 2 for $t$ rounds. After printing $S$,
double the weight of each address in $E(S)$.

Each round increases $W$ by at most $W/D_0$. In $D_0/2$ rounds it at most
doubles. Indeed $(1-1/D_0)^{D_0/2}\ge1/2$ by Bernoulli's inequality and
$(1+1/D_0)(1-1/D_0)\le1$. The final weight is at most $2^r|U|<2^{2r}$. An
address hit $a$ times has weight $2^a$, so it is hit at most $2r$ times. The
implementation keeps just these counts.

If an equation fails on a sparse table, some marked address was hit. Thus at
most $2kr\le t/16$ fail, simultaneously for every table. $\square$

### 3.1 Finding a wrong answer sheet

An answer sheet has one bit per row. A nonempty multiset of sheets has **bias at
most $\epsilon$** if on each nonempty subset of positions, the fractions of
sheets of even and odd parity differ by at most $\epsilon$.

**Theorem 4.** On $M$ or more designated rows as in Lemma 2, we can test sheets
in polynomial time, accepting all sheets possible under the mark budget. From
**every** nonempty multiset of bias at most $1/2$, the test rejects at least one
sheet.

**Proof.** Translate each sheet by the vector of known flips. This preserves the
bias bound. Accept if at most $t/8$ of the equations from Lemma 3 fail. Every
possible sheet passes. On any one equation at least $1/4$ of the multiset fails,
since its row subset is nonempty. Averaging over the list, some sheet fails at
least $t/4$ equations. $\square$

The program is given the rows, never the hidden table. For a batch of inputs of
different lengths at most $l$, put $M_*(l)=\max_{n\le l} M(n)$. Use
$(l+1)M_*(l)$ questions and take the largest group of one length. Its size
suffices for the theorem. Every selected equation is still nonempty as a subset
of the whole batch.

### 3.2 A small example of the test

Take the four rows $\{a,b\},\{b,c\},\{a,c\},\{d\}$. There is already an exact
dependence on the first three rows. Printing it repeatedly works for any mark
budget. Now take $m$ private addresses, one per row. The matrix has full row
rank. Print all the singleton equations once each. Every table with at most
$m/16$ marks fails at most one sixteenth of the list.

These are the two useful extremes. A dependence can remove an address from every
equation. An address that survives in a few equations costs us very little.
Lemma 3 allows both effects on one matrix.

## 4. From one wrong sheet to a satisfying assignment

For polynomial $M$ the conclusion follows directly from
[Theorem 20 of The Cost of Knowing What Must Be True](../knowing/the_cost_of_knowing_what_must_be_true.md#1613-what-would-every-quick-test-have-to-let-through).
If P and NP differ, some nonempty family of bias at most $1/2$ must occasionally
pass in full. First map the individual SAT questions to $D$, allowing a
polynomial increase in the length cutoff. Theorem 4 contradicts that conclusion.

We give the quantitative argument as well. It matters that the number of
questions may be far larger than the length of an individual question.

### 4.1 A short description of each bit

For sheets of length $m$, choose $a=\lceil\log(2m+2)\rceil$. Use the field $F$
of size $2^a$ in a binary polynomial basis. For each pair $(u,v)$ consisting of
a field element and an $a$-bit vector, use the sheet

$$
                  X(u,v)_i = \langle u^i,v\rangle,\qquad 0\le i<m,
$$

where the dot product uses the $a$ coordinates of $u^i$, with $u^0=1$. This is
the field construction of
[Alon, Goldreich, Håstad and Peralta](https://www.math.tau.ac.il/~nogaa/PDFS/aghp4.pdf#page=10).
For a nonempty set $S$ of rows, $\sum_{i\in S}X^i$ is a nonzero polynomial of
degree less than $m$. Its value vanishes at fewer than $m$ choices of $u$. At
every other $u$ exactly half of $v$ give odd parity. The bias is less than
$1/2$.

All $2^{2a}$ sheets are indexed by strings of length $2a$. Different indices may
yield the same sheet. In time polynomial in $m$ we can find an irreducible
binary polynomial of degree $a$ by testing candidates for divisors of degrees
one through $\lfloor a/2\rfloor$. Given that polynomial, $i$ and the index, a
circuit of size polynomial in $a$ computes one bit by repeated squaring. No
sheet has to be written inside such a circuit.

### 4.2 Keeping a list of possible projections

Consider an explicit circuit $C(y,w)$ of description length $s$, charging for
every input. We need a list containing $y_*$ if
$\{y:\exists w,\ C(y,w)=1\}=\{y_*\}$. For empty or multiple projections the list
can be arbitrary. The cost bound applies in all cases.

For a prefix length $j$, a binary $2a$ by $j$ matrix $H$ and row index $i$, use
the NP question

$$
                 \exists y,w\quad C(y,w)=1,\qquad X(H y_{\le j})_i=1 .
$$

Interpret the $2a$ bits of $H y_{\le j}$ as the pair $(u,v)$. Include the field
polynomial with the question. Under uniqueness the answers form exactly the
sheet indexed by $H(y_*|_j)$.

To order the choices correctly, first bound the length of the reduction of one
such question to $D$ by a polynomial $l=l(s)$ under $a\le s$. Now set
$m=(l+1)M_*(l)$ and choose $a$ as in §4.1. If $a>s$, enumerate the input
assignments directly, since $2^s<2m+2$. Otherwise the bound $l$ applies.

Start with the empty prefix. At each step extend every surviving prefix by both
bits. Write $R=2^{2a}$. Whenever at least $R^2$ distinct prefixes remain, choose
$H$ so every index occurs. Here is the short proof from
[the prefix construction](one_wrong_answer_sheet.md#2-choosing-a-binary-matrix).
Assign each pair of prefixes to their last differing bit. At that bit, when
choosing columns from left to right, exactly one of the $R$ column values causes
a collision. Choose a value causing the fewest. On $b'$ prefixes there are at
most $\binom{b'}2/R$ colliding pairs. By Cauchy–Schwarz, the number of distinct
images is at least $b'R/(R+b'-1)>R-1$.

Print all $m$ reduced questions. Apply Theorem 4, scanning the indices for a
rejected sheet. Delete every prefix with that index. At least one prefix is
deleted and the required prefix survives whenever the promise holds. There are
never more than $2R^2$ candidates. This proves a listing time polynomial in
$s+M_*(l(s))$.

### 4.3 Unrestricted search

[Theorem 2 of the membership comparability paper](one_wrong_answer_sheet.md#11-the-promise-we-use)
turns this listing algorithm into deterministic SAT search. The lengths of its
listing instances are bounded by a fixed polynomial in the original circuit
length, independently of the listing time. The proof tries all small counts of
extendible prefixes, asking for the projection consisting of that many distinct
prefixes in sorted order. At the right count this projection is unique. The
resulting lists give affine restrictions which save one input bit per round
while preserving satisfiability. The full argument, including the cost of
composing those restrictions, is in
[§4 of that paper](one_wrong_answer_sheet.md#4-from-a-list-to-an-assignment).

Take $h=\lfloor\sqrt q\rfloor+1$ and the least $b$ satisfying the inequality in
§2. Then $\log M=O(\sqrt{q+1}\log(q+k+2))$. All the integers needed to choose
$m$ have bit length polynomial in $s$. This proves Theorem 1. The same proof
works with a common background oracle, using oracle circuit SAT and the
corresponding relativized many-one reduction. The field operations, the matrix
construction and all the deletions are unchanged. $\square$

## 5. How many rows are necessary?

Theorem 4 asks the test to reject from **every** multiset of low bias. What
would it take to defeat all such tests, even with unlimited time? For a fixed
matrix, consider the set of answer sheets obtained by the allowed choices of
marks. If the set supports a distribution of bias at most $1/2$ with rational
probabilities, repeat each sheet in proportion to its probability. This gives a
multiset on which no correct rejection is possible. The size of that multiset
matters, since the search algorithm must be able to scan the one it uses.

**Theorem 5.** Let $g\ge2$ and $d\ge1$ be integers. Set $m=g^d$, $q=12d(d+1)$
and $k=64g^2q$. There is a matrix on $m$ rows of width at most $q$ and a
multiset of $32(m+1)$ answer sheets of bias at most $1/2$ such that each sheet
is the XOR of at most $k$ columns of the matrix.

Each sheet can use a different hidden table. Any test accepting every possible
sheet on this matrix must let the entire multiset through. When $g\ge\max(2,d)$
we have $\log m=\Theta(\sqrt q\log(q+k+2))$. Thus there are growing budgets
where the exponent in our sufficient number of rows is right up to a constant
factor. This leaves room for tests aimed at a **particular** explicit family,
and for tests exploiting relationships between different batches.

### 5.1 The matrix

For each level $j=0,\ldots,d$, use $12d$ maps from the rows to $B_j=16g\,g^j$
bins. Addresses are triples consisting of a level, a map number and a bin. Each
row asks about its bin under each of the maps.

**Claim.** At each level we can choose the maps so that for every nonempty set
$S$ of $s\le g^j$ rows, at least one map puts an odd number of these rows in
each of at least $s/2$ bins.

**Proof.** Fix $S$ and choose one map uniformly. Suppose fewer than $s/2$ bins
have odd load. Fewer than $s/2$ bins have just one row, so at most $3s/4$ bins
are occupied. Keep a representative row in each occupied bin. At least
$r=\lceil s/4\rceil$ other rows repeat a bin.

The number of bad maps is at most

$$
                       2^s B_j^{m-r}s^r .
$$

Specify a set of $r$ repeats, the map on its complement, and for each repeat the
index of a representative in $S$ outside the set of repeats. Dividing by $B_j^m$
gives probability at most $2^s(16g)^{-s/4}=g^{-s/4}$. All $12d$ independent maps
fail with probability at most $m^{-3s}$. There are at most $m^s$ sets of this
size. Summing over at most $m$ possible positive sizes gives at most $1/m<1$.
$\square$

Choose these maps. Draw a level uniformly, a map uniformly on that level and a
bin uniformly on that map. Write $\mu$ for the resulting distribution of
addresses. For any nonempty $S$, take the least $j$ with $s\le g^j$. Then
$g^j\le gs$, so

$$
               \mu(E(S))\ge \frac{1}{q}\frac{s}{2B_j}
                            \ge \frac{1}{32g^2q}.
$$

This already obstructs the search for a single equation of arbitrarily low
weight. We next convert it into a statement about answer sheets.

### 5.2 All sheets in one balanced family are feasible

Let $K=32g^2q$. Make $K l$ independent draws from $\mu$. For each draw
independently flip a fair coin to decide whether to use its column. Add the
selected columns modulo two. Repeated columns cancel in pairs, so at most $K l$
marks are needed. If any draw lies in $E(S)$, the corresponding coin balances
the parity on $S$ exactly. The bias is therefore at most

$$
                (1-1/K)^{Kl}\le 2^{-l}.
$$

The last inequality follows from $(1+1/K)^K\ge2$. All probabilities are
rational, giving a finite multiset. For instance, within level $j$ we can give
every bin $g^{d-j}$ copies so every map has the same total weight.

Take $l=2$, giving bias at most $1/4$. To reduce the size of the multiset, draw
$t=32(m+1)$ sheets independently from it. For fixed nonempty $S$ and a fixed
bit, the probability of seeing that parity is at most $5/8$. If $Z$ counts its
occurrences, then $\mathbb E\,2^Z\le(13/8)^t$. Hence the probability of
$Z\ge3t/4$ is at most $(13/8)^t 2^{-3t/4}$. The union bound over fewer than
$2^{m+1}$ choices succeeds because

$$
                         2\cdot 13^{32}<8^{32}2^{24}.
$$

Some multiset of $t$ feasible sheets has bias at most $1/2$. This proves
Theorem 5. $\square$

Equivalently, view the sheets as columns of a generator matrix. A nonempty sum
of rows has relative weight between $1/4$ and $3/4$. The encoder first adds the
input bits incident to each address and then combines at most $k$ such sums at
each output. Each input is used at most $q$ times. The proof uses the two wire
counts differently, just as the elimination algorithm does.

### 5.3 An eight-row obstruction

Number twelve addresses from bit zero upwards and take the row masks

$$
                   2593,\ 2314,\ 2720,\ 163,\ 1098,\ 232,\ 216,\ 1542 .
$$

Each row reads four addresses. Take each table of at most two marks once,
including the empty table. There are $79$ tables and $73$ distinct reply sheets.
Over all $255$ nonempty row sets the number of even sheets minus the number of
odd sheets ranges from $-5$ to $35$, counting multiplicities. Thus the bias is
at most $35/79$. The experiment below enumerates the whole example.

## 6. Verification

In the [Lean project](../knowing/lean/README.md), the namespace is
`Knowing.SparseParity`.

- [ParityBands](../knowing/lean/Knowing/ParityBands.lean),
  [ParityPruning](../knowing/lean/Knowing/ParityPruning.lean) and
  [BandRelation](../knowing/lean/Knowing/BandRelation.lean) select the band,
  preserve a falling-factorial bound and return the original indices after
  elimination. [RareParity](../knowing/lean/Knowing/RareParity.lean) proves
  Lemma 2 for the weights used by the algorithm.
- [ParityFrequencies](../knowing/lean/Knowing/ParityFrequencies.lean) and
  [ParitySheet](../knowing/lean/Knowing/ParitySheet.lean) prove the frequency
  and rejection bounds.
  [CheckSchedule](../knowing/lean/Knowing/CheckSchedule.lean) verifies the tape
  cost of constructing the entire adaptive list.
- [XorTradeoff](../knowing/lean/Knowing/XorTradeoff.lean) proves `sat_price_iff`
  and the implication for every many-one NP-hard binary language.
  [LogParity](../knowing/lean/Knowing/LogParity.lean) proves `sat_log_iff` for
  the first line of the table. These use the recurrence implementation of the
  small-bias argument. The quantitative running time beyond polynomial budgets
  and the relativized comparison are paper proofs.
- [HashLayer](../knowing/lean/Knowing/HashLayer.lean),
  [LayeredBoard](../knowing/lean/Knowing/LayeredBoard.lean) and
  [FeasibleBias](../knowing/lean/Knowing/FeasibleBias.lean) count independent
  choices exactly. [BalancedRows](../knowing/lean/Knowing/BalancedRows.lean)
  proves `linear_obstruction` and `upper_bound` for the same bias convention.

The [finite check](../knowing/experiments/check_sparse_parity.py) compares
153,664 computed parity values with direct table evaluations. A separate run
uses 2,048 rows, with two shared addresses and a private address on each. To
keep this run small we use cutoffs $128$ and $1024$ and check the inequality of
Lemma 2 directly at every step. In $768$ rounds, $762$ checks use multiple rows.
The maximum load is three. At cutoffs $4$ and $24$ the inequality first fails at
round $22$, where $128\cdot24>2250$. Both runs use smaller parameters than the
uniform sufficient bound.

Finally the program checks all $65{,}535$ nonempty row sets of a fixed $16$-row
instance of §5.1. With $g=2,d=4$, the least number of odd hits is $1{,}488$ out
of $122{,}880$ equally weighted draws. The program saves no matrix or search
log.
