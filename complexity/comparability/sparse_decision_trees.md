# The VC Dimension of Decision Trees on Sparse Inputs

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

A table has at most $k$ marked addresses. We can ask $q$ questions of the form
"Is this address marked?" How many tables can we choose in advance so that
**every** division of them into two classes can be recognized in this way?

Let $V$ count the binary words of length $q$ with at most $k$ ones. For each
nonzero word with $t$ ones, add the bit length of $k+1-t$ to a sum $E$. The
answer is $\Theta(1+E)$, and more precisely $E+O(V)$. If all questions have to
be chosen before the first reply, the answer is $V+q\log_2(k+1)+O(q^2)$. The
bounds hold independently of the address space.

For example, with $k=2^q$ the two answers are asymptotic to $q2^q$ and $2^q$. We
give explicit constructions and prove the finite bounds in Lean. The motivation
comes from reductions of SAT to sparse sets. We also exhibit a limitation of
using parity questions to analyze those reductions.

## 1. Choosing the tables

Think of a game with ten questions. I give you a catalog of tables. You get to
study the entire catalog. Then someone colors each entry red or blue, shows you
all the colors and hands you one of the tables with its identity hidden. Can you
tell its color by reading ten bits?

If the catalog has 1,024 entries we can use the first ten bits as serial
numbers. With more storage we have another option. We can put the answers to
many possible questions directly in the tables. And if the first bit tells us
which half of the catalog to consider, we can use entirely different sets of
addresses in the two halves. How far does this go?

For a finite set $I$ of indices, choose subsets $M_i$ of an arbitrary address
space $A$, with $|M_i|\le k$. An address $a$ applied to the hidden table $i$
returns one if $a\in M_i$. A binary decision tree has addresses at internal
nodes and output bits at leaves. The class of trees **shatters** the sample if
it can realize every coloring by choosing a tree for that coloring.

$$
\forall f:I\to\{0,1\}\quad
\exists T_f\text{ of depth at most }q\quad
\forall i\in I\quad T_f(M_i)=f(i).
$$

Write $D(q,k)$ for the largest possible $|I|$. This is the VC dimension of the
class of depth at most $q$ on inputs of Hamming weight at most $k$, maximized
over the number of coordinates. Only the union of the $M_i$ and one blank
address could matter. We charge for the ones in each input. We put no bound on
the description of the tree.

Write $D_{\parallel}(q,k)$ for the analogous number if $f$ determines a list of
at most $q$ addresses and an arbitrary Boolean function of their replies. The
list is fixed before we see any replies. In either model repeated queries can be
answered from memory. If $q=0$ or $k=0$, both dimensions are one.

**Example.** With a single mark, both dimensions are $2q+1$. Give each table its
own address. Query the addresses of the smaller color class. Conversely,
shattering requires distinct tables, so each address can identify at most one of
them. Follow the all-zero path in a tree. All but at most $q$ tables have the
color at its end. This fails for a balanced coloring of $2q+2$ tables.

### 1.1 The bounds

Let $b(c)=\lceil\log_2(c+1)\rceil$. We take $\binom qt=0$ for $t>q$. Set

$$
V=V(q,k)=\sum_{t=0}^k\binom qt,\qquad
E=E(q,k)=\sum_{t=1}^k\binom qt b(k+1-t).
$$

**Theorem 1.** For all nonnegative integers $q,k$,

$$
\begin{aligned}
(1+E)/2 &\le D(q,k)\le 2+28E,\\
E-11V &\le D(q,k)\le E+62V,\\
V &\le D_{\parallel}(q,k),\\
-q(q+3) &\le D_{\parallel}(q,k)-V-qb(k)\le q(2q+13).
\end{aligned}
$$

The first line is useful even when the error in the second is larger than $E$.
The last two give $D_{\parallel}=\Theta(V+qb(k))$. Indeed, for $k\ge2$ and
$q\ge2$ we have $V\ge\binom q2$, so the error is $O(V)$. The one-mark example
and the displayed bounds cover the remaining cases.

For $k\ge q$ we will obtain

$$
\begin{aligned}
D(q,k)&=(2^q-1)\log_2(k+1)+O(2^q),\\
D_{\parallel}(q,k)&=2^q+q\log_2(k+1)+O(q^2).
\end{aligned}
$$

Here are two finite comparisons. The adaptive lower bounds use the actual
numbers of tables in the construction of §4.

| Questions | Marks per table | Adaptive, at least | Parallel, at most |
| --------: | --------------: | -----------------: | ----------------: |
|         8 |             256 |              1,310 |               560 |
|        10 |          10,240 |             10,902 |             1,494 |

### 1.2 What to count

One way to bound VC dimension is to count the partitions of the sample that a
tree can make. See
[Leboeuf, LeBlanc and Marchand](https://arxiv.org/abs/2210.10781) for this
approach with a fixed number of features. Here the number of features can be
arbitrarily large. For a sample of size $N$ there are at most $kN$ features that
occur at all. Allowing $kN$ choices at every node can cost us a factor of
$\log N$ even for one mark.

We give two arguments. In §2 we describe a coloring by recording the **numbers**
of tables on which each positive answer occurred. There is a reason these counts
suffice even though we do not record the names of the tables in each group. In
§§4–5 we return to counting possible splits at individual nodes. There we need
to distinguish the nodes with many marks left from the ones with few. The factor
in front of $E$ will be one.

Use the full binary tree that stops upon reaching depth $q$ or seeing $k$ ones.
Padding with zeros gives a bijection between its leaves and the words counted by
$V$. At an internal node $v$ put

$$
h_v=q-\operatorname{depth}(v),\qquad
c_v=k-\#\{\text{ones before }v\}.
$$

Both numbers are positive. Nodes with $t-1$ previous ones correspond to choices
of $t$ positions among $q$. Use the last position for the question at the node.
Thus, summing over internal nodes,

$$
\sum_v 1=V-1,\qquad \sum_v b(c_v)=E. \tag{1}
$$

## 2. Recovering the answers from counts

Fix the sample of $N$ tables. On any path in a tree we suppress repeated
questions. In one run list just the addresses at which the answer was yes, in
order. For the $(j+1)$st yes, record the pair

$$
                    (p,a)
$$

where $p$ is the list of the first $j$ positive addresses and $a$ is the next
one. Call this pair an event at level $j$. A run may have no event at that
level. The event determines the path through this yes in the given tree. Take
zero branches until the first address in the list appears, take its one branch
and continue in this way through $a$. At level $j$ there are at most
$B_j=\binom q{j+1}$ different events, by the position count in (1).

**Lemma 2.** The counts of all events, by level and with multiplicity over the
sample, determine each table's list of positive addresses.

**Proof.** Compare two trees with the same counts. Suppose the lists truncated
to $j$ entries agree on every table. This holds initially for $j=0$. A shorter
list is already complete in both trees.

Fix a list $p$ of length $j$ which occurs. In the first tree follow $p$ and then
take only zero branches. All addresses $a$ with positive count for $(p,a)$ lie
on this last path. Order them by distance along it. For each table with prefix
$p$ the first tree takes the earliest such address that is marked on that table.
If there is none it takes a special last option, "finished."

The second tree assigns each table either a marked address from this same list
of options or "finished." It cannot move any table earlier. But the number of
tables at each position is unchanged, including at the last position by
subtraction. Summing the positions shows that no table moved. This proves
agreement through $j+1$ entries and hence the lemma. $\square$

### 2.1 How to name an address

Fix an order of the marks on each table. At level $j$ write $c=k-j$, where
$0\le j<k$. Give each table a field, initially blank. For each event choose one
of the tables on which it occurred. Different events at this level use different
tables. In the chosen field put

1. the slot of $a$ among the table's marks after removing the addresses in $p$,
   with at most $c$ possibilities,
2. the positive number $m$ of tables on which the event occurred, and
3. the output bit if all replies after this event are zero.

Also keep one overall bit for the output on the all-zero path.

To compare two trees with identical records, proceed as in Lemma 2. Once the
truncated lists agree, the table holding an occupied field gives the same $p$
and the same remaining marks in both trees. The slot gives $a$. We can now read
the counts for this level, and the lemma advances the induction. At the end, the
bit for the last event of each run, or the overall bit in its absence, gives the
color. We never had to store the order of the tests along any path.

### 2.2 Counting records

At a level with $c$ marks left set

$$
 d=(c+5)(c+7),\qquad \beta=\frac d{d+1},\qquad
 \alpha=\frac{1}{2cd^2}.
$$

Give the blank field weight one and an occupied field weight $\alpha\beta^m$.
The sum of weights for one field is bounded by

$$
            1+2c\alpha\sum_{m\ge1}\beta^m=1+1/d.
$$

Multiply over the $N$ fields. Each valid level record has weight at least
$\alpha^{B_j}\beta^N$, since at most $B_j$ fields are occupied and the counts
sum to at most $N$. There are at most

$$
                    (2cd^2)^{B_j}(1+1/d)^{2N}
$$

such records. Now $2cd^2\le(c+1)^{14}\le 2^{14 b(c)}$, since $c+7\le(c+1)^3$ for
$c\ge1$. Also

$$
 \prod_{c=1}^k\left(1+\frac{1}{(c+5)(c+7)}\right)
 =\prod_{c=1}^k\frac{(c+6)^2}{(c+5)(c+7)}
 =\frac76\frac{k+6}{k+7}.
$$

If the sample is shattered then, including the overall bit,

$$
                 2^N\le 2^{1+14E}(7/6)^{2N}.
$$

Square this inequality and use $(7/6)^4<2$. We get $N\le 2+28E$.

## 3. Joining two samples

With one question we can shatter $1+b(k)$ tables. Leave one table blank. Make an
address for each subset of the others, marked precisely by the members of the
subset. For $k\ge1$, each of those tables has $2^{b(k)-1}\le k$ marks. Ask for
the subset that differs in color from the blank table. The reply tells us which
color to give. For $k=0$ use the blank table alone.

For $q,k\ge1$ we can join samples on disjoint address spaces, marking one new
address throughout the second sample and using it at the root. Thus

$$
           D(q,k)\ge D(q-1,k)+D(q-1,k-1).
$$

The expression $E(q,k)+b(k+1)$ satisfies the corresponding equality by Pascal's
identity. At $q=1$ it is $b(k)+b(k+1)\le 2(1+b(k))$, and at $k=0$ it is one.
Hence for $q\ge1$ it is at most $2D(q,k)$. This proves the first lower bound,
which is immediate at $q=0$.

## 4. Putting tables at internal nodes

We will recover almost all $b(c_v)$ bits at each node, allowing a loss that
depends only on its height. The sum of these losses is small when $k$ is large
enough for the additive estimate to matter.

**Lemma 3.** Let $H=\sum_v h_v$ and put

$$
 T=\sum_{t=0}^k(k+1-t)\binom qt=\sum_{i=0}^k V(q,i).
$$

If $q\le4k$, then $H\le5V$. If $4k\le q$, then $E\le T\le2V$.

**Proof.** Each node contributes once to the internal node count for each
truncation at which it is internal. Therefore

$$
                   H=\sum_{i=1}^q(V(i,k)-1).
$$

For $1\le i\le q\le4k$, we have

$$
 \binom{i-1}{k-1}+\binom{i-1}k
 =\frac ik\binom{i-1}{k-1}\le4\binom{i-1}{k-1}.
$$

Consequently $V(i-1,k)\le4V(i-1,k-1)$. By Pascal's identity
$V(i,k)\ge(5/4)V(i-1,k)$. Sum the geometric series backwards.

If $4k\le q$, then $3\binom qi\le\binom q{i+1}$ for $0\le i<k$. Hence
$3V(q,i)\le V(q,i+1)$ for $i<k$. Sum again and use $b(c)\le c$. $\square$

### 4.1 The construction

For height $h$ and at most $c$ remaining marks, restrict each table below this
node to spending at most

$$
                     R(h,c)=c-\lfloor c/(h+1)\rfloor
$$

marks in this subtree. A leaf spends nothing. At an internal node we can afford

$$
\begin{aligned}
 A(h,c)&=R(h,c)-R(h-1,c-1)\\
       &=\lceil c/h\rceil-\lfloor c/(h+1)\rfloor
         \ \ge\ \frac{c}{h(h+1)}
\end{aligned}
$$

new addresses. Set $r_v=\lfloor\log_2 A(h_v,c_v)\rfloor$. Place $r_v$ new tables
at $v$ and create a distinct address for each subset of those tables. Thus there
are $2^{r_v}$ addresses at $v$. Use disjoint address spaces for different nodes.

For the addresses at $v$, the marks are as follows.

- A table placed at $v$ marks the addresses of the subsets containing it.
- A table placed anywhere in the right subtree marks **all** the addresses.
- All other tables mark none of them.

The right subtree can afford the marks by the definition of $A$. The left
subtree has $R(h-1,c)\le R(h,c)$. The tables at $v$ itself use at most
$2^{r_v}\le A(h,c)\le R(h,c)$ marks here and none below. This verifies the
budget by induction, including nodes where $r_v=0$ and we need one address to
route the tables.

To realize a coloring, at $v$ ask for the subset of the $r_v$ tables whose color
differs from the parity of the number of ones on the path so far. Output the
final parity. Every table follows the path to its own node. There the answer
changes the parity precisely when needed. All later answers for this table are
zero.

The sample size is $L(q,k)=\sum_v r_v$. Since $h(h+1)\le 2^{2h}$, we have
$c_v<2^{2h_v+r_v+1}$, so that

$$
                  E\le L(q,k)+2H+V-1.
$$

For $q\le4k$, Lemma 3 gives $E\le L+11V$. For $4k\le q$ this follows from
$E\le2V$. This proves the second lower bound.

## 5. Counting the choices at a node

We now bound the number of colorings obtained on a fixed sample by all the
trees. At a node write $n$ for the number of tables present and $c$ for the
bound on their remaining marks. The **support** of an address is the subset of
these tables on which it is marked. Count distinct supports, including the empty
one even if necessary to pad a short tree.

**Lemma 4.** Suppose $c>0$. Put $b=b(c)$. If $a$ is a positive integer and
$n\le ab$, there are at most $8a^2 2^b$ supports.

**Proof.** The sum of the sizes of the supports is at most $cn$. Thus at most
$4acn/b\le4a^2c$ have size greater than $b/(4a)$.

Put $p=1/(4a)$ and give every subset $S$ weight $p^{|S|}$. The total weight is
$(1+p)^n\le(4/3)^b$, since $(1-p)^a\ge1-ap=3/4$ and $1+p\le1/(1-p)$. For
$|S|\le b/(4a)$ the weight is at least $2^{-b/2}$, using $4a\le2^{2a}$. Thus
there are at most $2^b$ such subsets since $4\sqrt{2}/3<2$. Adding the estimates
proves the lemma. $\square$

### 5.1 A bound for a whole tree

Choose an integer $X\ge1$ to be specified later. At height $h$ put

$$
 g_X(c)=\max(0,X-4b(c)),\qquad
 u=\left\lfloor\frac{n}{4X2^h}\right\rfloor .
$$

Use $a=\lfloor n/b(c)\rfloor+1$ in Lemma 4. Since $n<4X2^h(1+u)$ and
$X\le(4+g_X(c))b(c)$,

$$
 a\le4\cdot2^h(4+g_X(c))(1+u)\le 2^{4+h+g_X(c)+u}.
$$

It follows that the logarithm to base two of the number of choices is at most

$$
                  b(c)+11+2h+2g_X(c)+2u. \tag{2}
$$

The number $n$ can vary greatly with earlier choices. Only the last term of (2)
depends on $n$, and we have $2u\le n/(2X2^h)$.

**Lemma 5.** On $N$ tables, the logarithm to base two of the number of colorings
obtained is at most

$$
           E+12V-11+2H+2G+(1-2^{-q})\frac{N}{2X},
           \qquad G=\sum_v g_X(c_v).
           \tag{3}
$$

**Proof.** For each possible support, multiply the bounds on the numbers of
colorings of the two parts. The left part keeps its marks. For the right part
pick one address giving this support and delete that mark from every table in
the part. This preserves every possible continuation, because that address has a
known answer throughout the part. It does not matter which address gave the
split. On the right we can now use $c-1$ as the bound. A constant tree is
covered by the empty support and constant continuations.

The logarithm of the resulting sum is at most (2) plus the largest sum of two
child bounds. Charge one output bit per leaf. The terms independent of the part
sizes sum by (1) to $V+E+11(V-1)+2H+2G$. For the remaining terms, the child
sizes add up to the parent size. Thus the total at height $h$ is at most
$N/(2X2^h)$, even when each choice of a split uses its own maximizing
continuations. Summing over $h=1,\ldots,q$ proves (3). $\square$

### 5.2 Choosing one scale for all the nodes

We want $X$ large enough to control $N/(2X)$ but small enough to control $G$. We
use the mean of the numbers $k+1-t$ over the $V$ words. Put

$$
 p_a=\binom q{k-a}\quad(0\le a\le k),\qquad
 V=\sum_a p_a,\qquad T=\sum_a(a+1)p_a.
$$

**Lemma 6.** For every $0\le a\le k$,

$$
                         p_a T\le(a+1)V^2.
$$

**Proof.** In term $j$ of the product on the left, count the first $\min(a,j+1)$
copies of $p_a p_j$ against $aV^2$ in total. For $j\ge a$ we still need to count
$j-a+1$ copies. For $0\le d\le j-a$,

$$
                         p_a p_j\le p_{a+d}p_{j-d}.
$$

Indeed, the nonzero binomial coefficients form a log-concave sequence, as seen
from the ratios of consecutive terms. Moving the two indices one step toward
each other cannot decrease their product. Interchange the two indices when
necessary. Zero endpoints cause no difficulty. For fixed $a$ the pairs
$(a+d,j-d)$ are distinct as $(j,d)$ varies. This accounts for the remaining
terms within $V^2$. $\square$

Take $x=\lfloor\log_2(T/V)\rfloor$ and $X=x+1$. Thus $2^xV\le T<2^{x+1}V$. We
claim that

$$
                        E\le(X+1)V,\qquad G\le4V. \tag{4}
$$

First, $2^x b(a+1)\le2^x x+(a+1)$. In fact, if $b(a+1)=x+r$ with $r>0$, then
$a+1\ge 2^{x+r-1}\ge r2^x$. Multiply the inequality by $p_a$ and sum. The sum of
the bit lengths with these multiplicities is $E+b(k+1)$, so the upper bound on
$T$ gives the first claim.

Next, by the count of internal nodes in (1),

$$
                   G=\sum_{a=0}^{k-1}p_a g_X(a+1).
$$

A positive summand requires $4b(a+1)\le x$ and hence
$a+1\le t=2^{\lfloor x/4\rfloor}$. By Lemma 6, each such $p_a$ is at most
$tV^2/T$. There are at most $t$ terms and $g_X\le X$. We have
$Xt^2\le4\cdot2^x$, as is seen by writing $x=4m+s$ with $0\le s<4$ and using
$m+1\le 2^{2m}$. Consequently $G\le Xt^2V^2/T\le4V$, proving (4).

For $q\le4k$, a shattered sample now satisfies, by (3), Lemma 3 and (4),

$$
                N\le E+30V+\frac{N}{2X}.
$$

Use $E\le(X+1)V$ to obtain $N/(2X)\le (X+31)V/(2X-1)\le32V$. Substituting back
gives $N\le E+62V$. For $4k\le q$, use $N\le2+28E$ from §2 and $E\le2V$ from
Lemma 3. This finishes the adaptive upper bounds.

## 6. Parallel questions

We always have $D_{\parallel}\ge V$. Store one table for each word of weight at
most $k$ on $q$ addresses. Read them all and apply the desired coloring.

For the upper bound suppose $k\ge1$ and put $b=b(k)$. Any shattered sample of
size $N$ also works with adaptive questions. Thus

$$
                 N\le 2+28E\le32\cdot 2^q b.
$$

With $a=32\cdot2^q$, Lemma 4 gives at most $2^{b+2q+13}$ possible supports. Take
an ordered list of $q$ supports, removing repeated addresses and padding with
empty supports. Each table gives a word of weight at most $k$, so the output
function has at most $V$ relevant bits. The resulting count gives
$N\le V+qb+q(2q+13)$. At $k=0$ the assertion is immediate.

For the lower bound assume $k\ge q\ge1$ and put $d=\lfloor\log_2(k/q)\rfloor$.
Use $q$ groups of $d$ tables each, and make an address for each subset of each
group. A group member marks exactly the subsets containing it in its own group.
Add one table per word of length $q$ of weight at least two. This table marks
every address in each group where the word has a one, and none of the others.
The entire address space has size $q2^d\le k$.

Given a coloring, ask for the subset of color one in each group. A group member
gives the zero word or a word of weight one according to its color. Every
additional table gives its own word. These words are distinct and have weight at
least two, so we can set the output on them independently. This gives

$$
                   D_{\parallel}\ge 2^q-q-1+qd.
$$

Since $k<q2^{d+1}$, we have $b(k)\le q+d+1$. The claimed lower bound follows.
For $k<q$ use $b(k)\le q$ and $D_{\parallel}\ge V$. For $q=0$ use one table.
This completes the proof of Theorem 1. $\square$

### 6.1 A formula using the average remaining budget

There is a useful way to read the sum $E$. Choose a word uniformly from the $V$
words of weight at most $k$. Let $J$ be one plus the number of unused marks.
Write $\mu=\mathbb E J=T/V$.

**Corollary 7.** Uniformly in $q,k$,

$$
                D(q,k)=(V-1)\log_2\mu+O(V).
$$

**Proof.** We show that $\Pr[J\le s]\le s/\mu$ for every positive integer $s$.
Put $w_j=\Pr[J=j]$ and $u_j=\Pr[J>j]$. As in Lemma 6, for $j\ge1$ and $i\ge0$,
log-concavity gives $w_j w_{j+1+i}\le w_{j+1}w_{j+i}$. Summing over $i$ gives
$w_j u_j\le w_{j+1}u_{j-1}$, so $u_j^2\ge u_{j-1}u_{j+1}$. The successive ratios
of the positive tails are nonincreasing, and $u_0=1$. Therefore
$u_{s+j}\le u_s u_j$, also when the left side vanishes. Sum over $j\ge0$ to
obtain $\mu\le s+u_s\mu$, proving the claim.

The expected positive part of $\log_2(\mu/J)$ is at most

$$
             \sum_{i\ge0}\Pr[J<\mu/2^i]\le\sum_{i\ge0}2^{-i}=2.
$$

By concavity of the logarithm and $\log_2 J\le b(J)\le1+\log_2 J$, it follows
that

$$
           \log_2\mu-2\le\frac{E+b(k+1)}V\le\log_2\mu+1.
$$

Finally $\mu\le k+1\le V\mu$, so removing the all-zero word costs
$\log_2\mu+O(1+\log V)$. Apply Theorem 1. $\square$

For $k\ge q$ we have $\mu=1+k-q/2$, giving the estimates in §1.1. The corollary
also describes what happens at **half the depth**. Take positive even $q$ and
$k=q/2$. Then

$$
 T-V=\sum_{t=0}^{q/2}(q/2-t)\binom qt
     =\frac q2\binom{q-1}{q/2}.
$$

The last equality follows by subtracting consecutive binomial coefficients in
row $q-1$ and telescoping. Since $2^{q-1}\le V\le2^q$, Stirling's formula gives
$\mu=\Theta(\sqrt q)$. Here $D=\tfrac12 V\log_2 q+O(V)$, while
$D_{\parallel}=V+O(q^2)$. In contrast, for $k\le q/4$ both dimensions are
$\Theta(V)$ by Lemma 3 and Theorem 1.

## 7. What this says about SAT

One step in
[A Binomial Bound for Sparse Oracles](sparse_oracles.md#3-excluding-one-column)
imagines that a circuit has a unique output $y$ among its satisfying
assignments, possibly with many witnesses for that output. To rule out one
candidate for $y$, we ask about parities of its bits. A proposed reduction to a
sparse set gives a query tree for each parity. The task is to show that for some
candidate no sparse table could give the prescribed replies to all these tests.

If we could ask about **every** predicate on $N$ candidates, and every candidate
had a table giving the required answers on all predicates, these $N$ tables
would be shattered. Theorem 1 would then apply. For parity alone there is an
obstruction.

**Proposition 8.** On the $2^{qd}$ strings of length $qd$, every parity can be
computed by $q$ parallel queries on a common encoding using at most $q2^d$ marks
per string.

**Proof.** Split the string into $q$ blocks of $d$ bits. An address specifies a
block and a $d$-bit mask. Mark the address if the inner product of this block
with this mask is one modulo two. To answer a parity question, split its mask
the same way, read one bit per block and add the replies modulo two. $\square$

Take $q=d=10$. With 10,240 marks **every** one of the $2^{100}$ candidates can
give all the right parity answers. Yet with the same budgets even adaptive trees
cannot shatter more than $14{,}322+62\cdot1{,}024=77{,}810$ tables. Thus a proof
using just the impossibility of representing all parity columns cannot give the
full strength of a bound for all predicates.

There is a second issue. A truth table for an arbitrary predicate on $N$
candidates has length $N$. Including it in the SAT question can increase the
query and storage budgets of the proposed reduction. And an existence proof for
a missing candidate does not tell us how to find one efficiently.
[Logarithmic Queries to Sparse Sets](logarithmic_queries.md#4-many-labels-using-short-questions)
uses a family of predicates with short descriptions and gives certificates for
exclusions. We leave open whether such exclusions can always be found in
deterministic polynomial time under that paper's hypothesis.

## 8. Verification

The [Lean project](../knowing/lean/README.md) expresses each pair of bounds by
exhibiting an attainable size and bounding all attainable sizes.

- [SparseDimension](../knowing/lean/Knowing/SparseDimension.lean) proves the
  first line of Theorem 1.
  [FirstRecovery](../knowing/lean/Knowing/FirstRecovery.lean) and
  [RecordHits](../knowing/lean/Knowing/RecordHits.lean) prove recovery.
  [SparseMass](../knowing/lean/Knowing/SparseMass.lean) does the weighted count.
- [QueryDimension](../knowing/lean/Knowing/QueryDimension.lean) proves the
  second line. The construction is in
  [LabelsAtNodes](../knowing/lean/Knowing/LabelsAtNodes.lean) and
  [InternalCapacity](../knowing/lean/Knowing/InternalCapacity.lean).
  [AdaptiveOutcomes](../knowing/lean/Knowing/AdaptiveOutcomes.lean) counts the
  colorings. [MassTrade](../knowing/lean/Knowing/MassTrade.lean) proves Lemma 6.
- [ParallelTable](../knowing/lean/Knowing/ParallelTable.lean) proves the
  parallel bounds. [ParityTable](../knowing/lean/Knowing/ParityTable.lean)
  proves Proposition 8. [TenQueries](../knowing/lean/Knowing/TenQueries.lean)
  checks the ten-question separation and the failure to shatter $2^{100}$
  tables. The asymptotic interpretations, Corollary 7 and the discussion of SAT
  are on paper.

The [finite tests](../knowing/experiments/check_capacity.py) compare all 192,192
pairs of a six-table sample on four addresses and a priority order. They also
enumerate the two classes of colorings on 246 small samples, run the
constructions on all colorings of several small catalogs, and evaluate the two
binomial sums and the size of the construction separately.
