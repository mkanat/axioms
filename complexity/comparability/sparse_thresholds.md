# How Many Numbers Can a Sparse Table Compare?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Store a number by marking at most $k$ addresses. Given an ordinary number $i$,
we want to tell whether the stored number is at least $i$. How many different
numbers can we store if the reader asks $p_1,\ldots,p_d$ membership questions in
successive batches?

For any fixed schedule the answer is $\Theta(k^L)$, where

$$
                  L=(p_1+1)\cdots(p_d+1)-1 .
$$

Thus $q$ questions give exponent $q$ in parallel and $2^q-1$ one at a time. The
reader can compute any function of the replies. The lower construction uses
alternating digit comparisons. The upper bound follows by looking at the two
extreme numbers each time we restrict the catalog.

We can also list the possible numbers **without reading the table**. Given the
programs for comparing an unknown $h$-bit number to specified thresholds, the
first algorithm uses $O(h k^L)$ row visits for a fixed schedule and positive
$k$. The second uses $O_k(h(q+1)^k)$ simulations for positive $h$. We apply the
lists to SAT search and exhibit a limitation of getting corrections in a single
fixed order. The
[Lean proofs](../knowing/lean/README.md#comparing-numbers-with-a-sparse-table)
include both algorithms.

## 1. Four questions

Pick a secret number. Mark at most 1,920 places on a blank sheet with an
unlimited supply of named places. We can agree in advance on how you will do
this. Later I will get a number of my own. I must say whose number is larger,
counting a tie as a win for you. I can ask you four questions, each of the form
"Is this place marked?"

How many choices of secret number can we provide for?

| When I choose my questions |  Possible | Impossible |
| -------------------------- | --------: | ---------: |
| All four together          |  $2^{28}$ |   $2^{52}$ |
| Two, then two              |  $2^{56}$ |  $2^{104}$ |
| One at a time              | $2^{105}$ |            |

In each of the last two rows the middle entry exceeds the previous row's
impossibility bound. In the last row the secret number can have 105 bits. How
can I get the comparison right by reading only four bits? We'll arrange that
those four bits let me find one change in a string of fifteen bits. **Where** it
changes tells me who wins.

### 1.1 The model

For each $x$ in $\{0,\ldots,N-1\}$ choose a set $M_x$ of at most $k$ addresses.
These choices form the **catalog**. The set $M_x$ is the table for $x$. A
membership question, or probe, at address $a$ returns $[a\in M_x]$.

A **row** is a program with a specified threshold $i$. Its required output on
table $M_x$ is $[i\le x]$. With schedule $p=(p_1,\ldots,p_d)$ the program
chooses up to $p_j$ addresses at the start of batch $j$, sees the replies
together, and continues. Both the choice of addresses and the final output may
depend on the row and all previous replies. Repetitions are allowed. There are
no restrictions on the amount of computation or on the address space. Define

$$
            q=\sum_j p_j,\qquad L=L(p)=\prod_j(1+p_j)-1 .
$$

Let $C(p,k)$ be the largest $N$ for which **every** threshold can be answered on
the same catalog. We can choose a different program for each threshold. Changing
the order of the numbers in advance just renames them. Equivalently we are
asking for the largest triangular matrix obtainable by evaluating batch programs
on sparse tables.

**Theorem 1.** For every schedule and mark budget,

$$
 \binom{q+k}{k}\le C(p,k)\le
           \min\big\{(4k+1)^L,(2q+1)^k\big\}.
$$

For every positive integer $b$ with $Lb\le k$ we also have $C(p,k)\ge b^L$.

For fixed $p$, take $b=\lfloor k/L\rfloor$ when $k\ge L>0$. This proves
$C(p,k)=\Theta_p(k^L)$ as $k$ grows. For fixed $k$ the binomial and the second
upper bound give $\Theta_k(q^k)$ as $q$ grows, uniformly over schedules. When
either budget is zero only one number is possible. We use the convention
$0^0=1$.

For the table of examples take $b=128$. The three exponents are $4,8,15$. Even
$15\cdot128$ fits, and $4\cdot1920+1<2^{13}$. These inequalities give all five
entries.

### 1.2 Related questions

In learning terminology $C(p,k)$ is the **threshold dimension** of the class of
these programs on sparse inputs, with an unlimited supply of addresses.
Reversing both orders gives the convention in
[Ghazi et al., Definition 8](https://proceedings.mlr.press/v132/ghazi21a/ghazi21a.pdf#page=6).
Their Proposition 9 treats a fixed Boolean aggregation rule for general classes
of bounded threshold dimension. Here the restriction on the input is essential,
and even the aggregation rule can change between rows.

The [VC dimension question](sparse_decision_trees.md) requires programs for
every coloring of a catalog. Here we ask only for the cuts of one order. At
fixed positive depth $q$ the VC dimension for adaptive questions grows
logarithmically in $k$. The number of positions that can be compared grows as a
power of $k$.

If each row must take the OR of its questions, the answer is the binomial in
Theorem 1. Indeed an address covers a rectangle of pairs, with its rows asking
about it and its columns marking it. Delete the constant comparison, reverse the
column order and we have a staircase with $N-1$ steps. Each row belongs to at
most $q$ rectangles and each column to at most $k$. The exact bound and a
partition achieving it are in
[Damásdi et al., Theorem 3](https://arxiv.org/pdf/2001.06367#page=6). We allow
the constant row for free. Section 4 recalls the construction.

The main questions here are how much arbitrary output functions and adaptivity
can add to this count, and whether the upper bounds can be used by someone who
has only the row programs.

## 2. A comparison in fifteen digits

Write $x$ and $i$ in base $b$ with $L$ digits, numbered from $0$ at the
**right**. For each place $s$ define a test with two requirements.

1. Everything above place $s$ agrees.
2. At place $s$ the digit of $x$ is at least the digit of $i$ if $s$ is even,
   and at most the digit of $i$ if $s$ is odd.

These are **single** membership questions. The address is
$(s,\lfloor i/b^s\rfloor)$. For table $x$ the second component must have the
correct higher prefix and one of at most $b$ last digits. Mark just the allowed
addresses. This uses at most $Lb$ marks. We can use binary addresses by coding
the two integers. For $b=1$ there is just one choice and no work is needed.

### 2.1 What the change means

Write the tests from low place to high place. When $x=i$ every test passes.
Otherwise let $s$ be the most significant place of disagreement. Below $s$
everything fails because of the prefix test. Above $s$ everything passes. At $s$
itself the direction of the digit comparison matters.

| Place $s$ | Order | Test at $s$ | Number $r$ of failures |
| --------- | ----- | ----------- | ---------------------- |
| even      | $x>i$ | passes      | $s$                    |
| even      | $x<i$ | fails       | $s+1$                  |
| odd       | $x>i$ | fails       | $s+1$                  |
| odd       | $x<i$ | passes      | $s$                    |

The reply string is always $0^r1^{L-r}$. In all cases, including equality,

$$
                           i\le x\quad\Longleftrightarrow\quad r\text{ is even}.
$$

For example take $b=10$, $L=3$ and $i=574$. If $x=513$ then place 1 passes
because $1\le7$. The units test fails because $51\ne57$. Reading the tests from
low to high gives $011$, hence $r=1$. For $x=583$ the replies are $001$, hence
$r=2$. There is no need to distinguish equality from a win.

### 2.2 What one batch can do

There are $L+1$ possibilities for $r$. A test at place $s$ answers $[r\le s]$.
Divide the consecutive possibilities into $p_1+1$ equal intervals. In batch one
ask about the right ends of all but the last. This picks an interval containing
exactly $\prod_{j>1}(1+p_j)$ possibilities. Repeat inside that interval. At the
end just one possibility remains.

With four successive questions the initial possibilities are $0,\ldots,15$. Ask
about place 7. On yes ask about 3, on no about 11, and continue halving. With
two batches of two questions the initial possibilities are $0,\ldots,8$. Ask
about places 2 and 5, then separate the three remaining possibilities. This
proves the digit lower bound for any schedule. For a single batch the same
comparison is a parity of the replies with a known possible flip.

## 3. Why this many digits?

Simulate one row, answering **no** at every address so far unspecified. Take any
of the unspecified addresses touched in this simulation and fix it permanently,
to either answer. Repeat the simulation with the retained answers. How often can
we do this?

**Lemma 2.** For schedule $p$ at most $L(p)$ addresses can be fixed this way,
even starting with some arbitrary addresses fixed. The choices can be made in
any order on each current simulated path.

**Proof.** There are no addresses to fix when there are no batches. Suppose the
first batch has size at most $u$ and write $R$ for the bound for the remaining
batches. The addresses of the first batch are fixed by the row program. At most
$u$ times we fix one of them. Between those occasions the simulation takes the
same first branch. Within each of at most $u+1$ portions, including the initial
and final portions, we have at most $R$ other fixings by induction. Addresses
already fixed at the start of that portion cost nothing to retain. The total is
at most

$$
                    u+(u+1)R=(u+1)(R+1)-1=L(p).
$$

The argument counts fixing a first-batch address even if its reply turns out to
be no and the branch stays the same. $\square$

### 3.1 Use both ends of the catalog

Suppose all rows have at most $m$ fixings left, with independent partial
simulations. In each row, the fixed values are correct on the whole current
catalog. Initially there are no fixed values. We claim there are at most
$(4k+1)^m$ positions in that catalog.

If $m=0$, each output is already determined. Two distinct positions have a row
that separates them, so there can be at most one position. Assume $m>0$ and
write $B=(4k+1)^{m-1}$.

Take the least and greatest positions $l,h$. For every position $i$ except $l$,
the row for $i$ gives different answers on $M_l,M_h$. Its simulated path must
ask about some unspecified address in $M_l\cup M_h$. Otherwise the simulated
replies on that path would be correct on both tables. Assign the position $i$ to
one such address.

There are at most $2k$ addresses to receive positions. At a single address split
its assigned positions by the bit **on the table of the position**. Within
either part this bit is constant. We can therefore fix the address to that bit
on every assigned row of the part. All its positions and their rows still give a
comparison problem, now with at most $m-1$ fixings per row. There are at most
$B$ of them by induction. Consequently

$$
                N\le 1+2k\cdot2B\le(4k+1)^m .
$$

Take $m=L(p)$ by Lemma 2. The proof uses the programs on only the tables of the
chosen catalog. No assumptions on their outputs on other tables enter.

## 4. An alternative construction

We give the rectangle construction of §1.2 to see the dependence on the
**other** budget. Use rows indexed by $i$ for the strict comparisons $i<x$.
These supply all the original thresholds except the trivial true threshold.

With either budget zero, use one position. For positive $q,k$ take a left
interval using budgets $(q-1,k)$ and a right interval using $(q,k-1)$. Keep the
addresses disjoint and add one new address. Mark it on every table of the right
interval and ask about it on every row of the left interval. This covers exactly
the pairs with $i$ in the left interval and $x$ in the right. Pairs within one
interval are handled recursively. No pair in the reverse direction is covered.

Pascal's identity gives $\binom{q+k}{k}$ positions. The covering rectangles are
disjoint, so OR and parity give the same answer on the catalog. Any schedule
with total $q$ can read the addresses in batches, ignoring earlier replies when
choosing the next addresses. $\square$

## 5. Listing without the table

Now someone gives us row programs for $0\le i<2^h$. We can supply any proposed
answers to their probes. We want a list containing every $x$ for which there
exists a table of at most $k$ marks making all the rows correct for $x$. The
programs can behave arbitrarily on any other table. There may be no such $x$.
**Extra entries on the list are allowed.**

A **row visit** lets us simulate one row on a proposed table, keeping the
addresses and the output. We count again if we simulate the row with new
replies. We assume the program always respects the schedule. Address comparison,
sorting and arithmetic are additional work.

**Theorem 3.** Put $D_m=(4k+1)^m$. The following deterministic bounds hold.

| Algorithm           | Maximum list size |       Row visits |
| ------------------- | ----------------: | ---------------: |
| Restrict addresses  |             $D_L$ | $2h D_L(2q+1)^L$ |
| Guess further marks |        $(2q+1)^k$ |  $(h+2)(2q+1)^k$ |

For $h=0$ return $\{0\}$. The programs can be given by a single routine taking a
row index and previous replies. There is no need to write down the sequence of
programs. In particular, for a fixed schedule the first algorithm uses a number
of visits linear in $h$ times the right power of $k$.

### 5.1 Reducing one explicit list

Consider a finite ordered set $S$ of positions, with a row for each member. A
position $x\in S$ qualifies if some table makes every row $i\in S$ answer
$[i\le x]$. In a recursive call we have fixed values at some addresses. The
table must agree with them. We want to keep all qualifying positions. The
programs for the current rows have at most $m$ further fixings as in Lemma 2.

Simulate each row with the fixed values and zero elsewhere. Let $u_i$ be the
output and $U_i$ the set of unspecified addresses visited. Each $U_i$ has at
most $q$ members.

If $m=0$ then every $U_i$ is empty. Keep the positions for which the whole
output sequence is correct. There is at most one.

For $m>0$ use two passes.

1. **Group the rows.** For every address $a$ used in some $U_i$, form
   $G_a=\{i:a\in U_i\}$. Call this same procedure on $G_a$ twice with budget
   $m-1$, once with $a$ fixed to zero and once to one. Make just one pair of
   calls for the group. Keep $i$ in a set $W$ if for every $a\in U_i$ at least
   one of the two calls kept $i$.
2. **Check the simulated outputs.** On $W$ keep only $x\in W$ with at most
   $2k D_{m-1}$ disagreements between $(u_i)_{i\in W}$ and
   $([i\le x])_{i\in W}$.

**Why the first pass is safe.** If $x\in G_a$ qualifies with table $T$, it
qualifies within that group in the call fixing $a$ according to $T$. For each
row in the group, this is a fixing of an address on its own simulated path. Thus
the recursive budget applies even if all the programs change their later
questions. By induction $x$ survives. This holds for every group containing $x$.

**Why the second pass is safe.** At most $2D_{m-1}$ members of $W$ can use any
one address in their $U_i$, by the two recursive list bounds. If $T$ gives a
different answer from $u_i$, some member of $U_i$ is marked in $T$. Otherwise
the simulation on $T$ would follow the whole same path. There are at most $k$
marks to account for these differences. Every qualifying $x$ therefore passes
the second test.

**Why few positions survive.** For the least and greatest survivors the two
required vectors differ at every surviving position except the least. The number
of differences is at most $4kD_{m-1}$, by their distances to the same simulated
vector. The two passes therefore keep at most $1+4kD_{m-1}\le D_m$ positions.
This also covers an empty output.

One call and its descendants use at most $|S|(2q+1)^m$ visits. The call itself
uses $|S|$, and the two calls for each $G_a$ have combined input size, summed
over $a$, at most $2q|S|$. Induction gives the stated bound. Membership in all
groups can be recorded by sorting the pairs $(a,i)$. In the second pass start
with the error count for a vector of zeroes. Sweep the positions of $W$ in
increasing order, updating the count by one in either direction at each
position.

### 5.2 A long interval

Start with the single empty prefix. At each bit expand every retained prefix to
both its children. A prefix of length $j$ names an interval by appending $h-j$
zeroes to get its start. Run §5.1 on these starts with $m=L$ and no fixed
answers. If $x$ qualifies in the original problem, each tested start is at most
$x$ exactly when it is at most the start of $x$'s own interval. That start
survives by induction.

There are $h$ applications with at most $2D_L$ rows each. This proves the first
line of Theorem 3.

### 5.3 When there are few marks

Start with an empty set $Y$ of guessed marks. Simulate rows with exactly $Y$
marked. Use a true value at $0$ and a false value at $2^h$, overriding the
programs at the endpoints. Bisect to find consecutive positions $j,j+1$ with
predictions one and zero. A middle value of one retains the right interval and a
zero retains the left. The endpoints always differ in the required direction,
even if the simulated answers oscillate.

Print $j$. If $|Y|=k$, stop this branch. Otherwise inspect the simulated paths
at the two positions, using only real rows. For each distinct address $a$ on
these paths outside $Y$, recurse with $Y\cup\{a\}$.

Suppose a real table $T$ supplies the threshold at $x$ and $Y\subseteq T$. If
$x<j$, the prediction at $j$ is wrong. If $x>j$, the prediction at $j+1$ is
wrong. In either case the erroneous prediction is on a real row, and some
address on its simulated path belongs to $T\setminus Y$. Thus one branch stays
within $T$ until it prints $x$.

There are at most $2q$ children per call and $k$ levels of descent. The number
of nodes is at most $(2q+1)^k$, by induction, and each costs at most $h+2$
visits including any repeated endpoint simulations. This proves the second line
of Theorem 3. $\square$

To finish Theorem 1, pad any catalog to the next binary interval by appending
constant false **rows** beyond its last position. The second list must contain
all the original positions.

### 5.4 More than the visits

A simulation can compare each question with the current list of fixed addresses
directly. There are at most $L$ fixed entries in §5.1 and at most $k$ marks in
§5.3. Store the programs or their generating routine once. Group the addresses
by sorting, preserve row indices, and merge the returned lists with the groups
in order. For row generation and simulation cost $t$ bits of work per visit
excluding table lookup, including writing the addresses, this gives total bit
cost polynomial in $h+q+k+L+t$ and the visit bound for the first procedure. The
second uses a polynomial in $h+q+k+t$ and its own visit bound. For fixed
schedule, the first procedure can use sorting and scans at each level on a
multitape machine. The exponent $L$ in the visit count is independent of the
length of the secret number.

For example with fixed $p$ and $h\ge 1$ the first algorithm takes

$$
     O_p\left(h(k+1)^L\right)\operatorname{poly}(t+h+\log(k+2))
$$

bit operations including output, when each row program is supplied by the same
routine with the stated cost. To see this, process all calls of one depth
together. Copy the list of fixed answers into each row record and attach the
call identifier. Both have bit length $O_p(t+h+\log(k+2))$. Sorting first by
call and address and then by call and position implements the two groupings.
Carry the parent's row identifier with each child record for the return sort.
The membership checks use scans of sorted lists, including a count of the groups
passed by each position. There are a bounded number of records per visit, and
merge sorting uses a logarithmic number of passes. This logarithm is also
$O_p(t+h+\log(k+2))$.

## 6. Feedback and SAT search

### 6.1 When the threshold is a witness

Let $V(x)$ test a proposed $h$-bit assignment of a Boolean circuit. Instead of
asking whether it has any satisfying assignment, make the queries

$$
             B_i=[\exists x<2^h\ \ V(x)=1\ \land\ i\le x].
$$

If there is a satisfying assignment, the answers are exactly the comparisons
with the **greatest** one. Thus if the row programs with one unknown sparse
table answer these questions, use either algorithm of Theorem 3 and test all
listed positions directly. Reject if none passes. This also works in the
unsatisfiable case, when there is no transition of the required form.

These are NP questions. For a fixed number of probes and polynomially many
marks, a polynomial-time reduction of SAT to such tables therefore gives
$\mathrm P=\mathrm{NP}$. To handle reductions producing strings of different
lengths, tag every address with that length and combine the tables through the
polynomial output length bound. This still gives polynomially many marks. There
is no requirement to find the combined table. The fixed-probe collapse is known
from [Ogiwara and Watanabe](https://epubs.siam.org/doi/10.1137/0220030).
[A Binomial Bound for Sparse Oracles](sparse_oracles.md) handles a wider range
of growing budgets using different questions.

### 6.2 What feedback can we get for free?

Under the hypothesis that a witness exists, take the endpoints $B_0=1$ and
$B_{2^h}=0$ for granted. Suppose someone proposes guesses for the internal
questions. Bisection finds a guessed step from one to zero, at $j,j+1$. Test
$V(j)$ directly. Either we have found a witness, or we have proved

$$
                              B_j=B_{j+1}.
$$

Indeed the only assignment removed when we increase the bound by one is $j$.
This is a valid correction without knowing **which** of the two predictions is
wrong. Can we bound the number of such corrections before we find a witness?

Consider the following precise restriction. The programs for all thresholds are
public, the table is hidden and we are promised a true position $x$. The only
further information supplied about $x$ is equality feedback. We can propose any
binary answers with the endpoints pinned. The respondent can point to any two
consecutive opposite predictions whose true values are equal. We win if there is
no such pair. The public programs may be inspected in full and we can change all
the predictions after each reply.

**Proposition 4.** If exactly $s>0$ positions are feasible with the public
programs, the minimum worst-case number of corrections is $s-1$, with unlimited
computation. The two lists of Theorem 3 give efficient strategies using at most
their respective list sizes minus one corrections.

**Proof.** Propose one transition at a candidate $j$. The only possible
correction rules out $j$. Try the candidates successively. With unlimited
computation the exact set can be found by enumerating all tables on the finite
union of addresses on the finite program trees. Either computed list also
suffices because it contains the true position.

Conversely every proposal has at least one downward step. As long as two
possible positions remain, point to any such step $j$. This equality is true for
all positions except $j$. After $s-1$ replies at least one fixed table still
justifies every reply. For a deterministic strategy this transcript can
therefore occur with that table chosen in advance. $\square$

This proof also permits nonconsecutive corrections if the respondent can choose
a consecutive pair. The upper strategy still makes a proposal with one step. Any
correction crosses that step and excludes the proposed position.

### 6.3 What this rules out

With $q=\lceil\log_2 n\rceil$ and $k=n$, the staircase already gives at least
$(n/q)^q$ feasible positions, more than any polynomial in $n$. We can pad up to
a power of two with false rows. The index length is $O(\log^2 n)$. The public
row programs in §4 have succinct implementations. Given a threshold, follow its
subinterval down the recursion, computing the two lengths by binomial
coefficients and recording the crossing addresses for that row. An address can
name the interval by its endpoints. There are at most $q+k$ levels and all
integers have polynomial bit length.

Even unlimited computation on these programs cannot guarantee few corrections.
In particular an argument for the
[logarithmic sparse-query hypothesis](logarithmic_queries.md) that uses only
this information cannot guarantee a polynomial number of corrections for all
such programs.

In SAT search the circuit itself is available. One can inspect it, permute the
assignments, or ask about an entirely different family of subsets. Nothing above
guarantees that the adversary can answer **all** these questions with one sparse
table. The obstruction applies to one order. Whether logarithmic adaptive
queries to a set of polynomial density suffice for a deterministic collapse
remains open here.

## 7. Checks

The [Lean project](../knowing/lean/README.md) uses the namespace
`Knowing.Comparison`.

- [ProbeRank](../knowing/lean/Knowing/ProbeRank.lean) charges the unmarked
  branch separately. [CutBound](../knowing/lean/Knowing/CutBound.lean) uses the
  two extreme tables to count the positions.
  [CutCharge](../knowing/lean/Knowing/CutCharge.lean) proves Lemma 2 directly
  for programs that can be simulated.
- [DigitSearch](../knowing/lean/Knowing/DigitSearch.lean) proves the parity
  rule. [BatchSearch](../knowing/lean/Knowing/BatchSearch.lean) locates the
  transition and [DigitCatalog](../knowing/lean/Knowing/DigitCatalog.lean)
  checks the common table. [OrStairs](../knowing/lean/Knowing/OrStairs.lean)
  proves the binomial construction.
  [ComparisonBounds](../knowing/lean/Knowing/ComparisonBounds.lean) includes the
  combined upper bound and the use of any batching for the OR construction.
- [CutSurvival](../knowing/lean/Knowing/CutSurvival.lean) checks that each
  qualifying position survives.
  [CutLocate](../knowing/lean/Knowing/CutLocate.lean) proves the list and visit
  bounds for the first algorithm.
  [DownStep](../knowing/lean/Knowing/DownStep.lean) and
  [FewMarks](../knowing/lean/Knowing/FewMarks.lean) prove bisection,
  completeness and the list bound for the second algorithm.
- [ThresholdFeedback](../knowing/lean/Knowing/ThresholdFeedback.lean) proves the
  general witness search implication, the existence of programs resisting every
  shorter list of corrections in both constructions, and the four-question
  inequalities. The second algorithm's visit count, bit costs, game
  interpretation, and SAT reduction are paper arguments.

The [finite checks](../knowing/experiments/check_thresholds.py) make 231,391
comparisons on complete small digit catalogs, sample carry boundaries in both
larger four-question examples and check 111,033 cells in the staircase
partitions. They also try all sequences of three binary truth tables on two
addresses with a constant true initial row, for each mark budget from zero
through two. On all 12,288 cases both lists contain every feasible position. In
2,968 cases even their intersection includes extra positions.

On one interval of length $2^{80}$ the simulation starts from a known step.
There is one private address per position which can flip that answer. With two
marks the true step can move by at most two places in either direction. The
first algorithm lists nine candidates in 4,194 row visits. The second gives the
exact five.
