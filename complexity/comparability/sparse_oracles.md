# A Binomial Bound for Sparse Oracles

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Suppose a polynomial-time program can decide SAT with $q(n)$ membership
questions. It may choose each question after reading the earlier answers. For
all inputs of length $n$ combined, the oracle has at most $k(n)$ yes addresses.
We prove that

$$
                 \binom{q(n)+k(n)}{k(n)}=n^{O(1)}
                       \quad\Longrightarrow\quad \mathrm P=\mathrm{NP}.
$$

In particular, **logarithmically many adaptive questions to a set of logarithmic
density suffice for the collapse**, with arbitrary constants in both bounds. The
proof also gives a deterministic search time for larger parameters. It counts
two different families of sets. We enumerate guesses about the positions of yes
answers. We bound the number of sets of yes addresses without having to find any
of them.

When $k\le q$, the polynomial bound is sharp for relativizing proofs. For
nondecreasing budgets with superpolynomially many possible sparse transcripts,
we build an oracle relative to which $\mathrm{NP}\ne\mathrm{coNP}$ and even a
PSPACE-complete problem has such a reduction to a tally set. The reduction asks
all its questions in parallel. We also give a positive result for large tables
when the parts reached on different runs have few subsets in total.

[Lean checks the main implication on binary 3-CNF](../knowing/lean/Knowing/ProbeClass.lean).
The existence of the reduction for SAT is a hypothesis.

## 1. Two budgets

One yes answer can be hard to find. Even if we know that a table has exactly one
yes entry, the name of that entry could be a string of a thousand bits. In this
paper we have no algorithm for finding the yes entries. Instead we know a
program that would be able to use the table.

Here is the model. Write $n=|x|$ and let $A_n$ be a set of at most $k(n)$ binary
strings. The same set serves every input of length $n$. A fixed deterministic
polynomial-time program can ask whether any string it writes belongs to $A_n$.
It has a budget of $q(n)$ questions and must output the bit $D(x)$. Both budgets
are computable in unary polynomial time. The time bound applies on every answer
history and includes writing the addresses. We make no computability assumption
on the sets $A_n$.

For the usual reduction to a single set $S$, let $p(n)$ bound the length of a
question and use $A_n=S\cap\{0,1\}^{\le p(n)}$. Throughout, **density through
length $l$** counts all members of length at most $l$. In particular a density
bound $O(\log(l+2))$ gives $k(n)=O(\log(n+2))$. In the other direction one can
encode $(1^n,u)$ in a single oracle for $u\in A_n$. This may increase the
cumulative density. We keep the two conventions separate.

**Theorem 1.** Suppose $D$ is NP-hard under polynomial-time many-one reductions
and has the program above. Put

$$
 B(n)=\binom{q(n)+k(n)}{k(n)},\qquad
 B_*(l)=\max_{0\le n\le l}B(n).
$$

There is a polynomial $p$ such that on an explicitly given Boolean circuit of
description length $N$, we can find a satisfying assignment or report
unsatisfiability deterministically in time

$$
                         (N+B_*(p(N)))^{O(1)}.
$$

The algorithm has no oracle. For an NP-complete $D$ and polynomially bounded
$B$, existence of the program is equivalent to $\mathrm P=\mathrm{NP}$. Indeed a
polynomial-time decider can ignore the table.

**Corollary 2.** If SAT reduces in polynomial time to a set of logarithmic
density with $O(\log n)$ adaptive membership questions, then
$\mathrm P=\mathrm{NP}$.

**Proof.** Use $B(n)\le 2^{q(n)+k(n)}$. $\square$

In particular, if $q=k=t$, the bound is at most $4^t$. For
$t=\lceil\log_2(n+2)\rceil$ the expression $t^t$ would already be
superpolynomial. The difference comes from counting sets of positions and sets
of addresses separately. No ordering of one set against the other is needed.

### 1.1 Earlier bounds

[Ogiwara and Watanabe](https://epubs.siam.org/doi/10.1137/0220030) proved the
collapse for polynomial density and a constant number of nonadaptive questions.
The constant-query case of Theorem 1 recovers this result since
$B(n)\le (1+k(n))^{q(n)}$. A constant number of adaptive questions can also be
made nonadaptive by listing the entire decision tree.

[Homer and Longpré](https://www.sciencedirect.com/science/article/pii/S0022000005800066)
related the density and query bounds.
[Their Corollary 7 and Theorem 16](https://www.academia.edu/164797260/On_reductions_of_NP_sets_to_sparse_sets)
are particularly relevant here. At logarithmic density the former gives the
collapse for $O(\log n/\log\log n)$ nonadaptive questions. The latter gives an
oracle obstruction with a common budget $f$ for both parameters when
$f(n)/\log n$ is nondecreasing and unbounded. Corollary 2 reaches the
logarithmic boundary on this diagonal, including adaptive questions. Section 6
treats unequal budgets as well.

[Buhrman and Hermo](https://ir.cwi.nl/pub/1409/1409D.pdf) studied arbitrary
polynomially many adaptive questions at low density. For density $f$ their bound
on the number of nondeterministic bits for SAT is $O(f(n^c)\log n)$ for a
constant $c$. Our bound uses the number of questions. For example, it gives
polynomial time when $q=\lceil(\log n)^2\rceil$ and $k=O(\log n/\log\log n)$.
This follows already from $B\le (1+q)^k$. All logarithms are base two.

Two questions have different costs in our proof. We may ask, for a proposed
string, what the program would do with the answers it contains. We may also ask
whether the answers are true. Only the first operation will be performed.

## 2. A signed list for an adaptive program

Fix $x$ of length $n$ and suppress $n$ from the notation. We can arrange that
each history asks exactly $q$ distinct questions. Cache answers. On a repeated
question the simulation uses the cached bit and spends the slot on a new dummy
question. Fill unused slots with more dummy questions. For example, prefix real
addresses with 1 and give the dummy at step $i$ the address $0\,1^i$. Ignore the
answer to a dummy, even on a guessed history. All histories now have the
required distinctness, and the marked set still has size at most $k$.

Write $[q]=\{1,\dots,q\}$. A set $y\subseteq[q]$ records the positions of the
ones in a guessed answer history. Let $a_i(x,y)$ be the address written at step
$i$ and let $d(x,y)$ be the output. Only the bits strictly before $i$ are used
to compute $a_i$. Put

$$
 V_x(y)=\{i:a_i(x,y)\in A_n\},\qquad
 \sigma(b)=(-1)^b.
$$

There is a unique history with $y=V_x(y)$. Each bit in succession is forced by
the preceding bits. This is the real history.

Let $\mathcal B(q,k)$ consist of the subsets of $[q]$ of size at most $k$. The
elementary estimate

$$
 V(q,k)=|\mathcal B(q,k)|=\sum_{j=0}^{\min(q,k)}\binom qj
               \le \binom{q+k}k
$$

follows by adjoining $k$ extra positions. To a set of size $j$ add the first
$k-j$ extra positions. The old set can be read off from the result. The family
can be listed in time polynomial in $q+k+V(q,k)$ by enumerating combinations one
size at a time.

For each $y,z\in\mathcal B(q,k)$ with $y\cap z=\varnothing$, print a label $L$
with a coefficient $c$.

$$
 \begin{aligned}
   T_x(y,z)&=\{a_i(x,y):i\in y\cup z\},\\
   L_x(y,z)&=(n,T_x(y,z)),\\
   c_x(y,z)&=\sigma(d(x,y))\,(-1)^{|z|}.
 \end{aligned}
$$

The additional set $z$ never steers the computation. It tests some positions
where the guessed history said no. We call $(n,T)$ **active** when
$T\subseteq A_n$.

**Lemma 3.** The sum of the coefficients of the active terms is $\sigma(D(x))$.

**Proof.** For a fixed history $y$, a yes guess at a false address prevents
every term from being active. Otherwise $y\subseteq V_x(y)$. All sets
$z\subseteq V_x(y)\setminus y$ occur in the enumeration since $|V_x(y)|\le k$.
These give exactly the active terms at this history. Their sum is

$$
             \sigma(d(x,y))
                 \sum_{z\subseteq V_x(y)\setminus y}(-1)^{|z|}.
$$

If any positive answer was missed, toggle one such position in $z$. The two
resulting terms are both active and have opposite coefficients. The sum is zero.
At the real history only the empty $z$ occurs among the active terms. $\square$

![A real path and the four histories in a two-question program.](figures/adaptive.svg)

In the figure, ask A and then either B or C. All outputs are zero. The symbol
$\varnothing$ stands for the empty label, which contributes $+1$ at history
$00$. The signed sum there would be $-1$ if we omitted the label AB. Thus even
though the real history has just one yes, keeping sets $z$ only up to the number
of real yes answers would give the wrong result.

### 2.1 The visible and hidden counts

A row for $x$ contains at most $V(q,k)^2\le B(n)^2$ printed terms. Add
coefficients at equal labels to form an integer vector $u_x$ of finite support.
Negative coordinates and coincidences of labels cause no problem.

$$
                \|u_x\|_2^2\le \|u_x\|_1^2\le B(n)^4.
$$

Fix a length cutoff $l$. Use separate coordinates for different lengths. In a
vector $w$ put a one at $(n,T)$ if $n\le l$, $T\subseteq A_n$ and $|T|\le q(n)$.
Put zero elsewhere. For each $n$ there are at most $V(k(n),q(n))\le B(n)$ such
sets by the **same estimate with the arguments interchanged**. Consequently

$$
   \|w\|_2^2\le (l+1)B_*(l),\qquad
   u_x\cdot w=\sigma(D(x))\quad (|x|\le l).
$$

We never construct $w$. We can compute $K(x,x')=u_x\cdot u_{x'}$ by multiplying
coefficients at matching labels and adding. Each address is a polynomial-length
word. Treating its bits as a binary integer and allocating an array of that
length would lose the bound. We sort lists of words and compare them for
equality.

## 3. Excluding one column

We give the remainder of the argument to make the uniform time bound explicit.
It uses the search procedure of the
[companion paper on membership comparability](one_wrong_answer_sheet.md) with an
integer test for this particular oracle reduction.

Choose $m=2^r$ to be the least power of two strictly exceeding

$$
                  W L,\qquad W=(l+1)B_*(l),\quad L=B_*(l)^4 .
$$

The binomials can be computed by Pascal's recurrence in time polynomial in $l$,
since their binary lengths are at most $q+k+1$. Index rows and columns by
vectors in $\mathbb F_2^r$. Column $v$ of the Walsh matrix has entries
$\chi_v(i)=(-1)^{i\cdot v}$. Given any $m$ inputs $x_i$ of length at most $l$,
compute for each column the integer

$$
  S(v)=\sum_{i,j}\chi_v(i)\chi_v(j)K(x_i,x_j)
           =\left\|\sum_i\chi_v(i)u_{x_i}\right\|_2^2 .
$$

**Lemma 4.** A column minimizing $S$ disagrees with the true vector of signs in
at least one position.

**Proof.** If $i\ne j$, pairing columns that differ in a position where $i$ and
$j$ differ makes the average of $\chi_v(i)\chi_v(j)$ zero. The average score is
therefore the trace $\sum_i K(x_i,x_i)\le mL$.

If $\chi_v(i)=\sigma(D(x_i))$ throughout, the sum of the signed rows has dot
product $m$ with $w$. By Cauchy–Schwarz,

$$
                    m^2\le W S(v),\qquad S(v)>mL .
$$

The minimizing column cannot be correct. $\square$

It costs polynomial time in $l+m$ to print the lists and evaluate the scores by
the displayed formulas. In particular we can find one impossible column even
when the signs themselves are inaccessible. The guarantee does not require the
true answers to form a Walsh column.

### 3.1 Getting a short list

Let $C(y,w')$ be a Boolean circuit of description length $s$, with $j_0$
designated input bits $y$. We seek a list with just one obligation. If

$$
              R_C=\{y:\exists w',\ C(y,w')=1\}=\{y_*\},
$$

then $y_*$ must be on the list. There may be any number of satisfying
assignments to $w'$. In every other case the procedure still has to meet its
time bound.

For a mask $a$ of length $j_0$, the question

$$
                 \exists y,w'\quad C(y,w')=1,\quad a\cdot y=1
$$

is in NP. Reduce it to one input of $D$. Fix a polynomial bound $l=l(s)$ on its
length for every mask and now choose $m=2^r$ as above. We shall make $m$
questions at once, each of this same bounded length.

We need one elementary construction. For an explicit family of $Q$ sets of $b$
distinct binary strings of length $j$, and $M=2^h$, choose an $h$ by $j$ binary
matrix $H$ so the total number of unordered pairs in the same set with equal
image is at most

$$
                         \frac{Q}{M}\binom b2 .
$$

Charge each pair to the last position where the two strings differ. Choose
columns of $H$ from left to right. At a charged position exactly one of the $M$
values causes this pair to collide. It is the sum of the columns at the
preceding differences. A value with the fewest charges creates at most the
average number of collisions. Later choices cannot change any of them. This
procedure takes polynomial time in $Q,b,j,M$.

Start with the empty prefix. At each depth $j$ append both bits to all surviving
prefixes. Whenever their number $b$ is at least $m^2$, use the construction with
$Q=1$ and $M=m$. The matrix takes all $m$ values on the prefixes. Indeed, if the
bucket sizes are $d_z$ and $d$ are nonzero,

$$
           b^2/d \le \sum_z d_z^2 \le b+b(b-1)/m ,
           \qquad d\ge \frac{bm}{m+b-1}>m-1 .
$$

For each $i\in\mathbb F_2^r$, ask the question with mask $i^{\mathsf T}H$ padded
by zeroes after position $j$. When $R_C=\{y_*\}$ the true signs are the Walsh
column with index $H(y_*|_j)$, where $y_*|_j$ is the length-$j$ prefix. Use
Lemma 4 and delete every prefix with the returned index. At least one prefix
goes, and the required one survives.

Repeat until fewer than $m^2$ remain and continue to the next depth. There are
at most $2m^2$ candidates at a time. This gives deterministic listing time
polynomial in $s+B_*(l(s))$. Each individual NP question contains a single mask
computed outside the question. Its length is independent of the number of
candidates and of $m$.

## 4. Removing the uniqueness promise

For completeness here is the reduction from unrestricted search to listing. Pad
the initial length $N$ to at least two and charge for every named input bit. Fix
a power of two $b=2^h$ with $2N^2\le b<4N^2$. Use the same $b$ in every round.

Let $F$ be the current circuit on $d\le N$ bits. For $0\le j\le d$ write $A_j'$
for its extendible length-$j$ prefixes. For any proposed count $a>0$, a
temporary circuit requires $a$ accepting copies of $F$ with strictly increasing
$j$-bit prefixes. Mark exactly those prefixes in order. Its possible projections
are in bijection with the $a$-element subsets of $A_j'$. When $a=|A_j'|>0$, the
list must contain the entire level. Private suffixes may differ.

First try $j=d$ and each $1\le a\le b$, evaluating the listed assignments to
detect a solution. If $d=0$, evaluate directly. If the trial fails and $F$ is
satisfiable, it has more than $b$ solutions. Since prefix counts at most double,
at the first level reaching $b$ we have

$$
                    h\le j\le d,\qquad b\le |A_j'|<2b .
$$

Try all these levels and counts. Keep the first $b$ rows of each well-formed
strictly increasing proposal as one set. At least one set consists entirely of
extendible prefixes if $F$ is satisfiable. We do not need to recognize which
set. If no set remains, report unsatisfiability. If any depth provides at least
$2^d$ sets, finish by exhaustive search at a cost polynomial in the output
already received.

At each remaining depth apply the matrix construction of §3.1 to all $Q$ sets
there with $M=b$. Each collision accounts for at most one lost image value in
its set. Hence

$$
                   \sum_{S}|H(S)|\ge Q(b+1)/2 .
$$

Some value $z$ is hit by more than half the sets. Also some image has more than
$b/2$ values, so $H$ has rank $h$. Keep the affine restriction $Hu=z$, remove
the sets it meets and repeat. At most $d$ restrictions suffice at a depth. Over
all depths there are at most $d^2\le 2^{h-1}$ restrictions.

Extend each matrix with zero columns on the unused suffix. Solving for $h$ pivot
coordinates parametrizes its restriction by $d-h$ free bits. Use $h-1$ more bits
to select any one of the restrictions, mapping unused codes to the first. This
circuit $G$ takes $d-1$ bits to $d$ bits. Its image contains a solution whenever
one exists, since it meets an all-extendible set and leaves the suffix free.
Replace $F$ by $F\circ G$. Every new solution lifts through $G$ to an old one.

Each step adds $O(N^4)$ gates to **one copy** of the current circuit. There are
at most $N$ steps. All temporary circuits use fewer than $2b$ copies of a
current circuit and have size bounded by a fixed polynomial in $N$. This bound
is independent of the listing time. There are polynomially many calls, the other
work is polynomial in their input and output sizes, and the saved maps lift the
answer in reverse order. Combining this with §3.1 proves Theorem 1. $\square$

## 5. Large tables with few accessible parts

The proof needs a bound on the number of labels that matter. We can sometimes
give that bound even when $B$ is large.

Say a history $y$ is **admissible** at $x$ if $y\subseteq V_x(y)$. It may say no
at a marked address. By distinctness of the addresses, admissible histories are
precisely the runs obtained by removing some marks from the table. To realize
$y$, keep the marks it reports. Conversely a removed mark cannot create a false
yes.

For each admissible history let

$$
                  E_x(y)=\{a_i(x,y):i\in V_x(y)\}.
$$

This counts the originally marked addresses it visits, including those whose
marks were removed. Let $\mathcal F_n$ be the union of the power sets of all
$E_x(y)$ over $|x|=n$ and admissible $y$.

**Theorem 5.** Suppose the program for the NP-hard language $D$ makes $q(n)$
questions and $|E_x(y)|\le h(n)\le q(n)$ for every admissible history. If $q,h$
are computable in unary polynomial time and

$$
          \binom{q(n)+h(n)}{h(n)}=n^{O(1)},\qquad
                       |\mathcal F_n|=n^{O(1)},
$$

then $\mathrm P=\mathrm{NP}$. There is no further bound on the size of the table
and the algorithm need not be given $\mathcal F_n$.

**Proof.** Print the same terms as in §2 using $h$ in place of $k$. The real
history still occurs. Nonadmissible histories have a false yes, so no label they
produce is active. On an admissible history the number of originally marked
positions visited is at most $h$, by distinctness. Every set needed for
cancellation occurs. Moreover every active label on this history has its address
set in $\mathcal F_n$. Give weight one just to these sets at each length. The
squared norm through $l$ is at most $\sum_{n\le l}|\mathcal F_n|$. Use a
polynomial majorant when choosing $m$ in §3. All other steps are unchanged.
$\square$

Two examples indicate the scope.

1. For a table of size $k$, $|\mathcal F_n|\le V(k,h)\le \binom{k+h}{h}$. In
   particular, both $q$ and $k$ can be polynomial when $h$ is constant. This
   also applies to nonadaptive reductions when at most a constant number of
   questions hit. The output rule on the answer bits can be arbitrary.
2. Suppose $q=O(\log n)$ and the marked addresses fall into polynomially many
   groups with at most $O(\log n)$ members each. If every admissible history
   meets marks from at most a fixed number $c$ of groups, the number of possible
   unions of $c$ groups is polynomial. Each union has only polynomially many
   subsets. We can use $h=q$, even when the total number of marked addresses
   grows as a power of $n$. The groups may overlap and need never be revealed to
   the algorithm.

The example in §2 explains why the hypothesis on the histories includes runs
with marks removed. It shows a failure of this truncation argument. It does not
disprove a theorem with a weaker hypothesis.

## 6. How sharp is the binomial bound?

### 6.1 The number of messages

A binary word of length $q$ and weight at most $k$ can carry one of $V(q,k)$
messages. The following inequalities relate this number to the cost of our
algorithm.

**Lemma 6.** For all $q,k$, with $a=\lceil k/2\rceil$,

$$
 \begin{aligned}
    V(q,k)&\le\binom{q+k}{k}\le V(q,k)V(k,q),\\
    V(q,k)&\le V(q,a)^2 .
 \end{aligned}
$$

If $k\le q$, then

$$
                   \binom{q+k}k\le V(q,k)^2\le V(q,a)^4.
$$

**Proof.** We have proved the first lower bound. From a $k$-subset of two
disjoint blocks of sizes $q,k$, record what is present in the first block and
what is missing in the second. Both recorded sets have the same size. This is
injective and proves the product bound. For the second line split each ordered
list of at most $k$ positions into the first at most $a$ and the remainder.
Their union recovers the set. Finally if $k\le q$, then $V(k,q)=2^k\le V(q,k)$.
$\square$

### 6.2 A relativized lower bound

**Theorem 7.** Let $q,k$ be nondecreasing and computable in unary polynomial
time. Suppose $V(q(n),k(n))$ is not bounded by any polynomial. There are a
recursive oracle $O$ and a tally set $T$ such that

- $\mathrm{UP}^O\not\subseteq\mathrm{coNP}^O$, so $\mathrm P^O\ne\mathrm{NP}^O$,
- $T\in\mathrm{UP}^O$ and $|T\cap\{1^j:j\le n\}|\le k(n)$ for every $n$,
- a $\mathrm{PSPACE}^O$-complete language and oracle circuit satisfiability each
  have a polynomial-time reduction relative to $O$ making at most $q(n)$
  **nonadaptive** questions to $T$ on inputs of length $n$.

Only the queries to $T$ are counted. In particular, for $k\le q$ the polynomial
criterion of Theorem 1 is exact for a conclusion valid relative to every oracle,
by Lemma 6. A reduction on the particular complete language suffices for the
positive theorem. We make no assertion that an arbitrary many-one change of
encoding preserves the exact budget $q(n)$ in Theorem 7.

**Proof.** The oracle has two disjoint parts. The first answers ordinary
quantified Boolean formulas, with no oracle predicates inside the formulas. The
second contains at most one marked word per selected length parameter $u$. Its
address is an injective encoding of $(1^u,s)$ of length greater than $u$ and
polynomial in $u$. We may take $1\,1^u0s$ for this part and use leading zero for
the first part. Here $s$ is a nonzero $q(u)$-bit string of weight at most
$a(u)=\lceil k(u)/2\rceil$. Absence of a mark represents the zero word.

**Selecting the lengths.** Enumerate nondeterministic oracle machines with
polynomial clocks as $M_1,M_2,\ldots$, arranging that $M_i$ runs for at most
$n^i$ steps on length $n\ge 2$. This is possible by padding the index of each
machine and clock pair. For the first stage start at $u\ge 2$. For each stage
$i$, use the least available $u$ satisfying

$$
 V(q(u),a(u))-1>u^i,\qquad
 \lfloor k(u)/2\rfloor\ge\sum_{\text{earlier }v} a(v).
$$

If there was a preceding stage with parameter $v$, require also

$$
                    u>v+q(v)+2^{q(v)}+v^{i-1}.
$$

By Lemma 6 the first inequality holds arbitrarily far out for each fixed $i$.
Also $k$ is unbounded, since $q$ is polynomial and fixed $k$ would give a
polynomial bound. Thus every stage exists.

The schedule through any $n$ is computable in time polynomial in $n$. Scan
successive candidates up to $n$, retaining the next stage number and the
previous budgets. There are at most $n$ stages to consider. Binomial sums are
computed by integer arithmetic. Even $2^{q(v)}$ has only $q(v)+1$ bits.
Computing the schedule does not require simulating any $M_i$.

**Choosing the marks.** Put $L=\{1^u:\text{there is a mark at parameter }u\}$.
An unambiguous machine guesses one fixed-length word and tests its address, so
$L\in\mathrm{UP}^O$. At stage $i$ run $M_i$ on $1^u$ with the old marks fixed
and all later and current addresses empty. We can decide whether any branch
accepts by a finite search.

If none accepts, leave the current parameter empty. The machine fails to accept
a member of the complement of $L$. If a branch accepts, fix that branch. It asks
at most $u^i$ questions. Choose the first permitted nonzero word whose address
the branch never asks and mark it. Such a word exists by the first inequality.
Now the branch accepts although $1^u\in L$. Every future address is too long to
change these computations. This defeats every candidate for the complement of
$L$. The stage choices are effective, giving a recursive oracle.

**The tally set.** For the word at each selected $u$, put $1^{u+j}$ in $T$
exactly when its $j$-th bit is one, $1\le j\le q(u)$. The intervals are
disjoint. Through any length $n$, take the last selected $u\le n$ if there is
one. The number of members is at most

$$
          \sum_{v<u\ \mathrm{selected}}a(v)+a(u)
                   \le \lfloor k(u)/2\rfloor+a(u)=k(u)\le k(n).
$$

To check a tally input, locate its interval by the schedule, guess the marked
word and check its address and the indicated bit. This gives
$T\in\mathrm{UP}^O$.

**Using the tally answers.** Take the universal space-bounded acceptance problem
for deterministic oracle machines. Include the space bound in unary, charge the
query tape to space, and reject if the bound is exceeded or the run repeats a
configuration. This is $\mathrm{PSPACE}^O$-complete. On inputs of length $n$ it
uses only oracle addresses of length at most $n$. Oracle circuit satisfiability,
with explicit input wires to oracle gates, has the same address bound and can
also be solved in polynomial space.

Find the last selected $u\le n$. If it exists, ask for the $q(u)\le q(n)$ tally
bits of that interval, all at once. Every earlier word at $v$ can be recovered
directly by testing at most $2^{q(v)}<n$ addresses of $O$. No later parameter
can affect the simulated computation. We have now recovered all the relevant
marks, with a polynomial amount of work.

With the marks supplied explicitly, the remaining simulation uses ordinary
polynomial space. Calls to the first part of $O$ can themselves be simulated in
polynomial space, reusing the space across calls. By completeness of ordinary
quantified Boolean formulas for PSPACE, compile this last simulation with its
explicit data to one query to the first part of $O$. The polynomial-time
reduction is complete. $\square$

The positive proof relativizes. The mask question in §3 is then in
$\mathrm{NP}^O$, its reduction and the computations of the printed rows may use
$O$, and assignments of the current oracle circuit can be tested with $O$. All
the counting is unchanged.

### 6.3 The remaining gap

If $q=k=t$ the bound is polynomial exactly for $t=O(\log(n+2))$. Theorems 1 and
7 give the two sides for nondecreasing computable budgets. Unequal budgets can
be far from this diagonal. For example $q(n)=\lceil(\log(n+2))^2\rceil$ and
$k(n)=\lceil\log(n+2)\rceil$ give superpolynomially many messages, since
$\binom qk\ge (q/k)^k$.

For $q=\lceil\log(n+2)\rceil$ and $k=n$, the printed histories already fit in
polynomial time, but $V(k,q)$ is superpolynomial. The proof of Theorem 1 spends
too much on the hidden vector. The oracle construction in Theorem 7 cannot use
more than $2^q$ messages. Whether P $=$ NP follows in this case remains open
here. [Logarithmic Queries to Sparse Sets](logarithmic_queries.md) proves that
NP $=$ coNP follows for every polynomial $k$ when $q=O(\log n)$.

## 7. Verification

The [Lean project](../knowing/lean/README.md) uses binary tapes, including the
encoding of 3-CNF from Cook–Levin. The following are direct entries.

- [ProbeClass](../knowing/lean/Knowing/ProbeClass.lean) proves `collapse`,
  `sat_iff` and `sat_log_iff`. These use the normalized distinct-address
  convention. They include the polynomial cost of printing the terms, evaluating
  the integer kernel, selecting a wrong Walsh column and carrying out
  unrestricted SAT search.
- [ProbeFamilies](../knowing/lean/Knowing/ProbeFamilies.lean) proves
  `Local.collapse` and `limited_hits`. They use bounds on marked positions on
  histories with no false positives.
- [SparseCodes](../knowing/lean/Knowing/SparseCodes.lean) proves Lemma 6 and
  `sat_volume_iff` for $k\le q$.

The normalization from an arbitrary oracle machine, the time estimate for
superpolynomial $B$ and the infinite oracle construction are arguments in this
paper. The Lean result for the collapse uses the binary query and output
programs directly.

An [independent finite check](../knowing/experiments/check_probes.py) uses all
three-question binary trees with four address names and no repetition along a
path. It tests every marked table, verifies the cancellation one history at a
time, and compares the full and local families. It also checks the example in
§2, the trace test on a 128-column matrix and the capacity bounds. See the
[reproduction notes](../knowing/experiments/README.md).
