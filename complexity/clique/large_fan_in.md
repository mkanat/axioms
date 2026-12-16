# Monotone Real Circuits with Large Fan-in

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Give each gate of a circuit on $N$-vertex graphs any nondecreasing function of
$N$ real numbers. Count that as one operation, regardless of how it is
specified. Deciding whether the graph contains a clique on $\lceil N/2\rceil$
vertices requires at least $2^{\Omega(N^{1/3}/\log^2 N)}$ operations. This holds
at arbitrary depth, with unlimited reuse of intermediate answers and with
worst-case error $1/3$. A polynomial-size circuit needs some gate of fan-in
$\Omega(N^{4/3}/\log^3 N)$.

For a fixed family of Harnik–Raz functions on $L$ bits, the corresponding
necessary fan-in is $\Omega(L/\log^3 L)$. We control all real thresholds of an
intermediate answer at once. The main estimate bounds the **mean** number of
cells needed to force one such answer after conditioning on an exceptional set.
This lets us pay for all the arguments of a gate together.

[Lean checks the size inequality](../knowing/lean/Knowing/LocalClique.lean). It
also checks the limit of this approach. With one additional operation
$x\mapsto 1-x$, the model can simulate unrestricted Boolean circuits with linear
overhead.

## 1. The results

Inputs are bits. Constants may be arbitrary reals. Each gate applies a function
$F:\mathbb R^k\to\mathbb R$ which is nondecreasing in the coordinatewise order.
The gate can ignore arguments. It can read any earlier answer any number of
times. A final comparison $u\ge\tau$ gives the decision. Size $s$ counts gates.
For instance, a gate can take the sum of the largest half of its inputs, or
return one if the set of its positive arguments belongs to a specified
upward-closed family and zero otherwise. The description of the family is free.

A randomized circuit is a finite distribution on these circuits, each obeying
the same size and fan-in bounds. Ask for acceptance probability at least $p$ on
**every** yes input and at most $q$ on **every** no input. An exact
deterministic solution gives $p=1$, $q=0$.

Use base-two logarithms. Set $d(z)=\lfloor\log z\rfloor+2$ for positive integers
and $d(0)=2$.

**Theorem 1.** On simple undirected graphs on $N$ vertices, let the question be
whether some $\lceil N/2\rceil$ vertices are pairwise adjacent. For
$p-q\ge 1/3$,

$$
        N^4 < 2^{252}\big(d(s)(d(s)+k)\big)^3d(N)^6.           \tag{1}
$$

In particular, for $k\ge 1$,

$$
 \log(s+2)=\Omega\left(\min\left\{
    \frac{N^{2/3}}{\log N},\frac{N^{4/3}}{k\log^2 N}
    \right\}\right).
$$

Indeed, take cube roots in (1) and use the larger of $d(s)^2$ and $k d(s)$. The
constants in (1) are chosen for a uniform statement down to $N=0$. The two terms
give the following examples for large $N$.

| Largest fan-in                                | Lower bound on $\log(s+2)$ up to a constant |
| --------------------------------------------- | ------------------------------------------- |
| $N^{1/2}$                                     | $N^{2/3}/\log N$                            |
| $N$                                           | $N^{1/3}/\log^2 N$                          |
| $N^{4/3-\varepsilon}$, $0<\varepsilon\le 2/3$ | $N^\varepsilon/\log^2 N$                    |

The underlying estimate concerns a single family $H_\ell$ of polynomial
evaluation tables, defined in §2. In particular **the function stays fixed as
the fan-in varies**.

**Theorem 2.** Let $\ell\ge 10$ and $t\ge 1$ be integers. A circuit for $H_\ell$
satisfies $2^t(p-q)\le 3s+2$ whenever

$$
                     8192t(\ell+k)\le \ell^2.                 \tag{2}
$$

In fact two fixed distributions on yes and no inputs give this bound on the
difference of the average acceptance probabilities. Consequently $p-q\ge 1/3$
implies

$$
                    \ell^2 < 2^{15}d(s)(\ell+k).               \tag{3}
$$

The number of bits is $L=\Theta(\ell^2\log^2\ell)$. Thus for $k\ge 1$ the lower
bound on $\log(s+2)$ is of order at least

$$
              \min\left\{\frac{\sqrt L}{\log L},
                       \frac{L}{k\log^2 L}\right\}.
$$

At $k=L$, one gate can compute $H_\ell$ by thresholding each argument at one and
applying the definition. At polynomial size, (3) comes within a factor
$O(\log^3 L)$ of this fan-in.

### 1.1 Earlier bounds

[Grewal and Kumar, §1.1](https://eccc.weizmann.ac.il/report/2024/130/revision/2/download/#page=3)
describe Yao's extension of a monotone CLIQUE lower bound to arbitrary monotone
Boolean gates of fan-in $N^{1/100}$ and Jukna's extension to fan-in $N$ with a
restriction on minterms.
[Jukna's criterion for real circuits](https://web.vu.lt/mif/s.jukna/papers/ccc_abs.html)
allows unbounded fan-in under a locality condition. Here every nondecreasing
function of the allowed number of arguments is eligible. Our threshold for the
target problem is half the vertices.

We use the approximation method, following the line of
[Harnik and Raz](https://www.researchwithnj.com/en/publications/higher-lower-bounds-on-monotone-size/)
and [Cavalar, Kumar and Rossman](https://arxiv.org/abs/2012.03883). Samuel
Schlesinger's
[formal theorem in Cslib Frontier](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazLowerBound.lean#L293)
gives the stronger numerical advantage bound $s4^{-\ell}$ against independent
noise on a family depending on the fan-in. In
[its parameters](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/HarnikRazDefs.lean#L80)
the alphabet has size at least $2^{k(k-1)/2}$. We keep the alphabet and the
function for $k=2$ and prove (2) for growing $k$.

[Can Smaller CLIQUE Queries Compute CLIQUE?](smaller_cliques.md) allows a
particular Boolean gate on $n^2$ arguments, with a bound effective out to
$n=N^{1-\varepsilon}$. That result reaches more arguments by exploiting the
structure of the query. Here the values may be real and the only property of the
rule we use is its monotonicity.

## 2. Tables and the approximation

Put

$$
\begin{aligned}
 h&=14+\lfloor\log\ell\rfloor,\qquad
 v=3+\lceil\log(24\ell(h+\lfloor\log h\rfloor))\rceil,\\
 Q&=2^v,\qquad D=2\ell,\qquad M=Dv.
\end{aligned}
$$

Use the $M$ distinct evaluation points of
[the projection paper, §2](split_symbols.md#2-the-hard-table) in $\mathbb F_Q$.
There are $M<Q$ rows, with one cell for each possible field element in each row.
Call the set of $L=MQ$ cells $X$. A subset $W\subseteq X$ is the table whose
ones occur at $W$.

A coefficient vector $i$ of length $D$ determines a polynomial of degree less
than $D$, allowing the zero polynomial. Its graph $P_i$ consists of the $M$
cells recording its values. Let $I$ be the set of all $Q^D$ vectors. The
function $H_\ell$ accepts $W$ if $P_i\subseteq W$ for at least one $i$.

- For the positive law $\mu$ take $P_i$ with $i$ uniform on $I$. By polynomial
  interpolation, for every $C\subseteq X$ of size at most $D$, $$
                    \Pr_i[C\subseteq P_i]\le Q^{-|C|}.          \tag{4}
  $$ A conflict within a row has probability zero. Otherwise the requested
  evaluations are independent and uniform.
- Let $Y_z$ contain each cell independently with probability $z$. Start the
  negative law $\nu$ with $Y_{1/4}$. If this table is accepted, replace it by
  the empty table. This costs at most $Q^D4^{-M}=Q^{-D}\le4^{-\ell}$ in the
  expectation of any Boolean test.

Call a nondecreasing $f:2^X\to\mathbb R$ **of width $t$** if every $W$ contains
some $T$ of size at most $t$ with $f(T)=f(W)$. Equivalently $f(W)$ is the
maximum of $f(T)$ over these small subsets. The comparison $f\ge y$ therefore
has a positive DNF of width $t$ at every $y$. Conversely one can apply this DNF
condition at $y=f(W)$.

Suppose we have such approximations $f_1,\ldots,f_k$ to the inputs of a gate.
Write $g(W)=F(f_1(W),\ldots,f_k(W))$. We will construct $u$ of width $t$
satisfying

$$
 \Pr_i[u(P_i)<g(P_i)]\le 2\cdot2^{-t},\qquad
 \Pr[u(Y_{1/4})>g(Y_{1/4})]\le 2^{-t}.                         \tag{5}
$$

A direct union of $k$ certificates of size $t$ could use $kt$ cells. At the
upper end of (2) this can far exceed the $2\ell$ cells in (4). Instead, allow
the small set to be completed by random cells. We first prove a bound on its
expected size, then apply it **inside** the set of tables alleged to have no
short joint certificate.

## 3. How many cells must be specified?

Fix $\rho=1/8$, $z_j=1-(1-\rho)^j$ and

$$
                 \delta=2^{-16vt},\qquad R=1024vt.
$$

Call $T$ a **trigger** for level $y$ of $f$ in round $j$ with error $e$ if

$$
                       \Pr[f(T\cup Y_{z_j})<y]\le e.
$$

Round zero is a deterministic test when $e=0$. One more round adds an
independent $Y_\rho$. The first two positive densities are $1/8$ and $15/64$,
both below $1/4$.

### 3.1 Repeated sets

An indexed nonempty family of sets $W_i$, $i\in A$, is $R$-spread through size
$a$ if at most $|A|R^{-|C|}$ indices have $C\subseteq W_i$, whenever $|C|\le a$.
Repeated sets count with their multiplicities. If the members have size at most
$a$, this inequality covers every $C$.

**Lemma 3.** If the $W_i$ have size at most $a\le D$ and are $R$-spread through
size $a$, then with probability greater than $1-\delta$, $Y_\rho$ contains one
of them.

**Proof.** We use
[the formal spread lemma](https://github.com/cslib-community/cslib-frontier/blob/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Computability/Circuit/Monotone/RealWPluck/SpreadLemma.lean#L308)
for families of distinct sets, in the form used in
[the smaller query paper, §3](smaller_cliques.md#3-shortening-a-certificate-with-random-help).
For width $a+1$ it suffices that

$$
 R\ge (6/\rho)\big(\lfloor\log((a+1)/\delta)\rfloor+1\big).
$$

This follows from $a+1\le 2\ell+1\le Q=2^v$ and $t\ge 1$.

Give each index $R^{a+1}$ copies and append to each copy its own private
element. These are distinct sets of size at most $a+1$. Every request using only
old elements has the old frequency. A request using a private element is
satisfied by at most one set, a fraction at most $R^{-(a+1)}$. A request larger
than $a+1$ has frequency zero. The new family is therefore $R$-spread. Apply the
lemma, then forget the private elements. The old elements still have their
original independent law. $\square$

This step retains the full value of $R$ even for highly unequal multiplicities.
[WeightedHit](../knowing/lean/Knowing/WeightedHit.lean) checks the counting and
the projection.

### 3.2 A geometric tail for different levels

Let $B_i$, $i\in J$, be $Q_0$-spread through size $a\le D$, with no bound on
$|B_i|$. Let $K$ be an integer with $K\ge2$ and $KR\le Q_0$.

**Lemma 4.** Fix a nondecreasing $f$, levels $y_i$ which may be different for
every $i$, a round $j$, and $e\ge0$. The set $A$ of indices with both properties
below satisfies $|A|\le |J|K^{-(d+1)}$.

1. $B_i$ contains a trigger of size at most $a$ for $y_i$ in round $j$ with
   error $e$.
2. $B_i$ contains no trigger of size at most $d$ for $y_i$ in round $j+1$ with
   error $e+\delta$.

**Proof.** Suppose $A$ is nonempty. Choose the first trigger $W_i$ for each
$i\in A$. For $C\subseteq X$ write $A_C=\{i\in A:C\subseteq W_i\}$. Maximize

$$
                              R^{|C|}|A_C|.
$$

The empty set gives $|A|$, so the maximum is positive and $|C|\le a$. The sets
$W_i\setminus C$ for $i\in A_C$ are $R$-spread. Indeed for a request $S$
disjoint from $C$, compare the maximum with $C\cup S$. A request meeting $C$
never occurs in the residual sets.

Choose $i_*$ minimizing $y_i$ on $A_C$. By Lemma 3, except with probability at
most $\delta$, $C\cup Y_\rho$ contains some $W_i$ from this class. Having seen
the sample, choose such an $i$. Add an independent $Y_{z_j}$. Except with
further probability at most $e$ the value reaches $y_i\ge y_{i_*}$. So
$C\subseteq B_{i_*}$ is itself a trigger for $i_*$ with the second parameters.
Hence $|C|\ge d+1$. Now

$$
 |A|\le R^{|C|}|A_C|\le (R/Q_0)^{|C|}|J|\le K^{-(d+1)}|J|,
$$

where we used $W_i\subseteq B_i$. $\square$

**Corollary 5.** If $f$ has width $t\le a$, let $b_i$ be the size of a shortest
trigger in $B_i$ for $f(B_i)$ in round one with error $\delta$. Then

$$
                           \frac1{|J|}\sum_{i\in J}b_i\le 2/K.
$$

**Proof.** Each exact certificate supplies a round-zero trigger. Lemma 4 with
$y_i=f(B_i)$ gives $\Pr[b_i>d]\le K^{-(d+1)}$. Sum over $d\ge0$ to obtain
$1/(K-1)\le 2/K$. $\square$

Taking the minimum level on **one** class is important. No discretization of
real outputs and no factor for the number of distinct levels entered the proof.

## 4. A single gate

Assume (2), and put $K=\lfloor\ell/(1024t)\rfloor$. The inequalities needed
below are

$$
 t\le\ell,\qquad K\ge8,\qquad 2KR\le 2\ell v\le Q,\qquad 2k\le K\ell. \tag{6}
$$

For the last one use $K\ge\ell/(2048t)$ and (2). Keep the notation $g$ from §2.

**Lemma 6.** Except for at most a $2^{-\ell}$ fraction of $i$, $P_i$ contains a
trigger of size at most $2\ell$ for level $g(P_i)$ in round one with error
$k\delta$.

**Proof.** Let $A$ be the set of exceptions, assumed nonempty. This time choose
$C$ of size at most $2\ell$ maximizing

$$
         (KR)^{|C|}|A_C|,\qquad A_C=\{i\in A:C\subseteq P_i\}.
$$

If $|C|\ge\ell$, the empty competitor, (4) and (6) give
$|A|\le(KR/Q)^{|C|}|I|\le2^{-\ell}|I|$.

Otherwise, within $J=A_C$, the sets $B_i=P_i\setminus C$ are $KR$-spread through
size $\ell$. The same maximality argument as in Lemma 4 applies since
$|C|+\ell\le 2\ell$. The functions

$$
                          W\mapsto f_r(C\cup W)
$$

still have width $t$. We may discard cells of $C$ from a certificate because
they are supplied for free. Apply Corollary 5 to each of these $k$ functions on
**this same** $J$, with $a=\ell$ and $Q_0=KR$. The average sum of their trigger
lengths is at most $2k/K\le\ell$. Some $i\in J$ has total at most $\ell$.

Take the union of these triggers and $C$. It lies in $P_i$ and has size at most
$2\ell$. With a single random completion, each input reaches its value at $P_i$
except with probability at most $\delta$. The union bound and the monotonicity
of $F$ make this a trigger for $g(P_i)$ at error $k\delta$. This contradicts
$i\in A$. $\square$

The conditioning prevents a potential loss here. A bound on the mean over all of
$I$ alone would let us discard a constant fraction. We need an exponentially
small exceptional fraction at each gate.

**Lemma 7.** There is a function $u$ of width $t$ satisfying (5).

**Proof.** Apply Lemma 4 to the full family $P_i$, with $a=2\ell$, $Q_0=Q$,
ratio $2$, and $d=t$. By Lemma 6, except on a fraction at most
$2^{-\ell}+2^{-t-1}$, $P_i$ contains a trigger of size at most $t$ for $g(P_i)$
in round two with error $e=(k+1)\delta$.

For each $T$ of size at most $t$, let $v_T$ be the largest value in the finite
range of $g$ for which $T$ is a trigger in round two with error $e$. There is
always the value $g(\varnothing)$. Put

$$
             u(W)=\max\{v_T:T\subseteq W,\ |T|\le t\}.
$$

This has width $t$. It is at least $g(P_i)$ outside the preceding exceptions,
which gives the first bound in (5).

If $u(Y_{1/4})>g(Y_{1/4})$, a maximizing $T$ satisfies $g(T\cup Y_{1/4})<v_T$.
For each **fixed** $T$ this last event has probability at most $e$ since
$z_2=15/64\le 1/4$. Take a union bound over all possible $T$. Their number is at
most $\binom{L+t}{t}$ by padding with a fixed initial segment of $t$ fresh
elements. Hence the probability is at most

$$
          \binom{L+t}{t}(k+1)2^{-16vt}\le 2^{-t}.
$$

For example $L,k\le Q^2$, $t\le Q$ give $\binom{L+t}{t}\le(2Q^2)^t$ and
$k+1\le2Q^2$. $\square$

## 5. From a gate to a decision

Input bits and constants already have width at most one. In computation order
apply Lemma 7 at each gate to its approximated inputs. Outside the union of the
positive exceptions, **every** approximated value on $P_i$ is at least its true
value. This follows by induction using monotonicity of the gate in all
arguments. On $Y_{1/4}$, outside the union of the opposite exceptions, every
approximated value is at most its true value. The unions charge each gate once,
even when its output is used many times.

We still need a bound for the last comparison. Its potentially large positive
DNF cannot be charged term by term.

**Lemma 8.** For $f$ of width $t$ and any real $\tau$,

$$
          \Pr_i[f(P_i)\ge\tau]\le\Pr[f(Y_{1/4})\ge\tau]+\delta.
$$

**Proof.** Take $A=\{i:f(P_i)\ge\tau\}$. If it is nonempty, choose an exact
certificate $W_i\subseteq P_i$ of size at most $t$ for each $i\in A$. Maximize
$R^{|C|}|A_C|$ as in Lemma 4. The residual sets are $R$-spread, so the chance
that $C\cup Y_{1/4}$ fails to reach $\tau$ is at most $\delta$, by Lemma 3 and
$\rho\le1/4$. In particular

$$
 \frac{|A|}{|I|}\le(R/Q)^{|C|}\le 4^{-|C|}
     =\Pr[C\subseteq Y_{1/4}]
     \le\Pr[f(Y_{1/4})\ge\tau]+\delta.
$$

The final inequality uses the event that $C$ is already present. $\square$

**Proof of Theorem 2.** The two unions cost at most $3s2^{-t}$ in the difference
of acceptance probabilities. Lemma 8 costs at most $\delta$ and repairing the
negative law costs at most $4^{-\ell}$. Each of the latter is at most $2^{-t}$.
This proves the distributional inequality for each circuit, hence also for every
mixture. The pointwise promises imply the same bound for $p-q$. If (3) fails,
(2) holds with $t=4d(s)$, while $2^{4d(s)}>9s+6$. This contradicts $p-q\ge1/3$.
$\square$

## 6. The graph bound

We use
[the projection from the split-symbol construction](split_symbols.md#4-one-table-or-a-disjunction-of-many).
In its [finite form](../knowing/lean/Knowing/RealTable.lean), for each $\ell$
there is an integer $A$ satisfying

$$
                       A^2\le 2\cdot8194^2 Q^3.
$$

For $A\le \min(r,N-r)$ there is a graph on $N$ vertices with an $r$-clique
exactly when $H_\ell$ accepts. Each edge is a constant or an individual input
cell. The construction splits each field symbol into two smaller labels, uses
the edge between them to read the cell, and checks the polynomial constraints by
pairwise tests. Substitution preserves size, fan-in and the pointwise success
guarantee.

**Proof of Theorem 1.** Put $a=d(s)$ and take

$$
                \ell=2^{16}\big(a+\lfloor\sqrt{ka}\rfloor+1\big).
$$

Then $2^{16}a\le\ell$ and $2^{16}ka\le\ell^2$, whence
$2^{15}a(\ell+k)\le\ell^2$. Also $\ell^2\le 2^{36}a(a+k)$ by bounding the
parenthesis by $3\max(a,\sqrt{ka})$.

By (3) the projection cannot fit, so $\lfloor N/2\rfloor<A$. When $\ell\le N$,
the [alphabet estimate](../knowing/lean/Knowing/SplitHeight.lean) gives
$Q\le 8192\ell d(N)$. Using $N<3A$,

$$
                      N^2<2^{72}(\ell d(N))^3.
$$

When $\ell>N$ this last inequality is immediate. Square it and substitute the
upper bound on $\ell^2$ to get (1). $\square$

## 7. One decreasing operation

The two error directions in §5 have to survive the use of an earlier answer. A
decreasing operation reverses them. Here is an exact measure of the difficulty
this creates.

**Proposition 9.** Suppose a Boolean circuit on $m$ bits has $s$ gates,
including $b$ NOT gates. The others are binary AND and OR. There is a circuit
producing both polarities of all its wires with one application of
$x\mapsto 1-x$, $3m$ additions, and $2(s-b)$ binary minima or maxima. All its
values are integers of absolute value at most $m+1$.

**Proof.** In input order compute $a_0=0$ and $a_i=a_{i-1}+x_i$. Set $z=1-a_m$
using the one permitted decrease. For $i=m,m-1,\ldots,1$ output $z+a_{i-1}$ and
replace $z$ by $z+x_i$. At the start of step $i$ we have $z=1-a_i$, so the
output is $1-x_i$. Every prefix is available from the first pass. This costs
three additions per input, including the final unused update.

Keep the pair $(u,1-u)$ for every Boolean answer. A NOT swaps the pair. For AND
take the minimum of the first components and the maximum of the second
components. For OR interchange minimum and maximum. This proves the gate and
value bounds. $\square$

The construction uses only $m+1$ different answers to the decreasing gate. That
number is necessary for producing every complement this way. Along a chain
adding the bits one by one, equal answers at any two positions would make the
remaining outputs ordered there. The complement of a bit added between the two
positions has the opposite order.

There is a separate issue if numerical precision and gate descriptions are both
free. Compute $c(x)=\sum_i 2^i x_i$ in $m$ binary nondecreasing steps. The
points $(c(x),1-c(x))$ are pairwise incomparable. A single nondecreasing gate on
two arguments may test membership in the union of the upper orthants based at
the points for **any** chosen set of accepting inputs. This can encode an entire
truth table in the gate description. Proposition 9 uses only addition, minimum
and maximum for the nondecreasing steps.

Neither argument supplies an efficient Boolean circuit for CLIQUE. The lower
bound concerns the order restriction. To separate P from NP by this route one
would need a bound that survives general Boolean negation and still charges for
the work inside a gate.

## Verification

The proofs are in the [Lean project](../knowing/lean/README.md). The following
are entry points for the argument.

- [ValueTrigger](../knowing/lean/Knowing/ValueTrigger.lean) and
  [ShortValues](../knowing/lean/Knowing/ShortValues.lean) prove Lemma 4 and
  Corollary 5. [CoreForce](../knowing/lean/Knowing/CoreForce.lean) proves
  Lemma 6. [RealBudget](../knowing/lean/Knowing/RealBudget.lean) gives (5).
- [LocalNetwork](../knowing/lean/Knowing/LocalNetwork.lean) and
  [NarrowDomination](../knowing/lean/Knowing/NarrowDomination.lean) check the
  shared computation and Lemma 8.
  [LocalTransfer](../knowing/lean/Knowing/LocalTransfer.lean),
  [LocalSize](../knowing/lean/Knowing/LocalSize.lean) and
  [LocalClique](../knowing/lean/Knowing/LocalClique.lean) prove the finite forms
  of Theorems 2 and 1 using Cslib Frontier circuits.
- [OneDrop](../knowing/lean/Knowing/OneDrop.lean) and
  [BothSigns](../knowing/lean/Knowing/BothSigns.lean) check the simulation and
  gate count. The integer range, chain observation, truth-table example and
  asymptotic conversions are arguments in this paper.

[Finite checks](../knowing/experiments/check_real.py) exercise the treatment of
repetitions, quantiles at tied values, the two simultaneous error directions,
and the recovery of complements. The small examples use relaxed parameters so
that errors can actually occur.
