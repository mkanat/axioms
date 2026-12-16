# Evaluating Integer Polynomials on Random Inputs

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Consider a fixed polynomial with integer coefficients, such as $x^2$, $xy$ or
$x^3-7xy+y$. Assume the variable-count form of Weak #ETH. If the degree is at
least two, a Boolean circuit with $o(n\sqrt{\log n})$ gates gets the value right
on at most an exponentially small fraction of independent uniform $n$-bit
inputs. The same bound holds for a multitape Turing machine with
$o(n\sqrt{\log n})$ steps. It holds even for a fixed interval of a linear number
of bits of the answer.

The proof allows lists of answers. It turns sparse success in evaluating a
polynomial into multiplication by any prescribed constant on a shorter word. A
random translation makes the probability estimate hold separately at every input
to this multiplication. That permits a second multiplication on data produced by
the first. For the tape bound we use two prescribed multipliers to transpose an
array, and give a lower bound for networks that have the right transpose among
many possible answers.

## 1. Statements

Suppose we want the middle $n$ bits of the cube of a random $n$-bit integer. A
proposed algorithm is especially good at some inputs. It might fail at every
power of two and at every input with an unusually long run of zero bits. We want
to know whether it can get even one in a million inputs right, at large lengths,
using only linear work.

A lower bound for an algorithm required to be correct everywhere leaves this
question open. A reduction that supplies the algorithm with highly structured
inputs might only reach the failures. Our reductions choose the inputs to the
algorithm by counting its successes.

### 1.1 Conventions

Let $f\in\mathbb Z[X_1,\ldots,X_k]$ be fixed, of total degree $e\ge2$. Take the
$k$ inputs independently and uniformly in $[0,2^n)$, with integer endpoints and
integer values understood throughout. An interval of $b$ output bits starting at
position $j$ means

$$
[z]_j^b=\left\lfloor z/2^j\right\rfloor\bmod 2^b ,
$$

where the residue lies in $[0,2^b)$. This is the usual binary convention with
sign extension, so negative values cause no exception. Positions start at zero
at the least significant end.

Use arbitrary two-input Boolean gates with unrestricted fan-out. A multitape
machine has a fixed finite alphabet, state set and number of one-dimensional
tapes. Each head can move one cell per step. Inputs and answers use prescribed
contiguous intervals in ordinary binary order. Auxiliary data independent of the
input may be provided on other tapes. A time bound means a deadline for
producing the answer.

As in [Dong and Fan, §1](https://arxiv.org/pdf/2612.20597#page=2), **Weak #ETH**
means that no deterministic algorithm counts all satisfying assignments of every
3-CNF on $v$ variables in $2^{O(v^{1-\epsilon})}\operatorname{poly}(l)$ time for
any fixed $0<\epsilon<1$, with $l$ the input length. We use just the resulting
spectral placement estimate stated in §2.

### 1.2 The lower bounds

**Theorem 1.** Assume Weak #ETH. For every such polynomial and every
$0<\delta\le e$ there is an $\alpha>0$ such that the following holds at every
sufficiently large $n$. Fix any interval of at least $\delta n$ bits among the
lowest $en$ positions. If the probability of getting the specified bits of $f$
right is at least $2^{-\alpha n}$, then

- a Boolean circuit needs $\Omega(n\sqrt{\log n})$ gates,
- a multitape machine needs a deadline of $\Omega(n\sqrt{\log n})$ steps.

The constants can depend on $f,\delta$ and, for tapes, the machine. The
assertion allows random coins. It also allows nondeterministic lists with at
most $2^{\alpha n}$ different answers per input. Success means that at least one
is correct. The number of ways to give the same answer can be arbitrary.

A circuit can give a list implicitly by taking a proposed answer and guess bits
and outputting an acceptance bit. For a machine, count all distinct answers on
accepting paths by the deadline. Random bits, if present, are fixed before
counting the list. Averaging fixes a single random tape that retains at least
the original success fraction. In particular the bounds hold when a program just
outputs a single word.

**Corollary 2.** One can allow a small fixed fraction of the requested bits to
be wrong, with a smaller $\alpha$. For a fixed error fraction $\epsilon<1/2$
there are at most $2^{en H_2(\epsilon)}$ possible error masks, where $H_2$
denotes binary entropy. Choose $\epsilon$ so that $e H_2(\epsilon)<\alpha/2$.
Choose one close answer for each successful input and fix its most common error
mask across the inputs. Toggling that mask everywhere meets Theorem 1's exact
requirement from success fraction $2^{-\alpha n/2}$, at an extra linear cost.

**Corollary 3.** Under the hypothesis, the logarithmic exponent of the work
required for this task is $1/2$ in both models, even for the small success
probability of Theorem 1. Here an upper exponent $1/2$ means an upper bound
$O_\eta(n(1+\log n)^{1/2+\eta})$ for each $\eta>0$. For the upper bounds
evaluate the polynomial everywhere, exactly. All intermediates in a fixed
expression have $O_f(n)$ bits. Apply
[Tomar, Theorem 5.34](https://arxiv.org/pdf/2612.00720#page=62) for Boolean
circuits and
[the multitape multiplication algorithm, Theorem 1.1](https://github.com/openai/math/blob/main/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/paper.pdf).
The few additions and selections of intervals cost linear work. The tape upper
bound takes the endpoints as auxiliary data.

Polynomials of degree at most one take linear work, by addition and
multiplication by fixed small constants. This explains the degree cutoff. The
interval condition also matters. A single bit always has a constant guess with
success at least half.

### 1.3 Prior bounds and the proof strategy

[The tape lower bound, Theorem 1.2](https://github.com/openai/math/blob/main/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/paper.pdf),
and [Tomar, Corollary 5.33](https://arxiv.org/pdf/2612.00720#page=62), give the
order of the lower bound for exact multiplication on every input under a
no-ports hypothesis that follows from variable-count Weak ETH. That is the
decision version of our counting assumption. An exact counter also decides
satisfiability. Thus the decision hypothesis implies the counting one.

For circuits the
[companion paper on shifts](../shifts/approximating_a_cyclic_shift.md) already
proves Theorem 1 for $xy$. The four-multiplier argument there makes one
difference a power of two times another. It recovers a rotation up to errors at
the ends of a window. Here we need to multiply by much more general numbers and
to combine two such multiplications.

For tapes we use the idea of
[Harvey and van der Hoeven, §§3–4](https://arxiv.org/pdf/2503.22848#page=8) of
transposing via Fourier transforms and packed convolution. Our use is nonuniform
and takes place inside a network whose vertices can do arbitrary local work.
This lets us use an exact finite field transform and just two large products
with prescribed constants. The tape paper's
[Theorems 8.1 and 8.4](https://github.com/openai/math/blob/main/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/paper.pdf)
already cover transposition on a small fraction of inputs. In the network
statement each successful input has to yield a scalar multiple of the correct
basis vector. We have to contend with lists containing other answers on the very
same inputs.

We first state the two lower bounds for networks. Sections 3–5 recover
multiplication by a prescribed number from success on a polynomial. Section 6
uses it for circuits. Sections 7–8 give the transposition and the reduction from
a tape machine.

## 2. Two tasks that require long wires

In a network a wire of width $w$ carries one of $2^w$ values. Each vertex has a
table indexed by its incident wires. External indices are called terminals.
After fixing them, multiply the table entries and sum over all internal indices.
We will use nonnegative integer tables. A terminal assignment is admitted if the
resulting number is nonzero. This implements existential guesses, even with
repeated witnesses. Copying one word to many places uses a tree of equality
tables.

Size counts vertices and wires. All degrees, including terminal slots, are
bounded by a constant. We use width one for circuits. For the tape argument,
widths of up to a constant times an entire array row are allowed. A table at one
vertex costs one unit regardless of the length of its description. This is a
relaxation used only in the lower bound.

### 2.1 Shifts and transposes

We use two facts. The first is the exact-answer case of
[Theorem 7 of the shift paper](../shifts/approximating_a_cyclic_shift.md#7-what-if-the-verifier-can-lie).
We prove the second below. All logarithms are to base two.

**Proposition 4.** Assume Weak #ETH. There is a $\kappa>0$ for which the
following hold.

1. A width-one topology has two $l$-bit exterior words. For each of the $l$
   cyclic displacements, choose its local tables to admit at most
   $2^{(1+\kappa)l}$ pairs including at least $2^{(1-\kappa)l}$ correct
   rotations. The size is $\Omega(l\sqrt{\log l})$.
2. An array has $q$ rows and $q$ columns of $b$-bit entries, $l=q^2 b$. A
   network has $q$ input row terminals and $q$ output row terminals, with wire
   widths $O(qb)$. If it admits at most $2^{(1+\kappa)l}$ pairs including at
   least $2^{(1-\kappa)l}$ correct transposes, it has size
   $\Omega(q\sqrt{\log q})$.

The thresholds and size constants can depend on the degree and width constants.
We can take $\kappa$ independent of them. In both statements all the other pairs
in the support may be wrong, even on the inputs with a correct answer.

Here are the two price facts from
[§§2–3 of the shift paper](../shifts/approximating_a_cyclic_shift.md#2-the-price-of-a-partial-matching).
A network of size $V$ and widths $O(w)$ has a placement of its vertices and
terminal leaves for which

$$
\text{supply price}\le O(Vw),\qquad
\#\{\text{leaves within distance }D\text{ of a given leaf}\}
 \le 2^{C(1+D^2)}.
$$

The constant $C$ depends only on the degree bound. The placement follows from
[Dong and Fan, Lemma 2.3](https://arxiv.org/pdf/2612.20597#page=7). A wire costs
its width times its length and every network output costs at most the total
supply. If the entire support of the output is a nonempty set of $L$ correct
permutations of the input words under one fixed bit permutation, then its price
is at least

$$
D(\log L-a_D),
$$

where $a_D$ counts bit pairs at distance less than $D$. This is the conditional
entropy estimate for a weighted partial matching. Multiple bit pairs may have
the same two terminal leaves.

For the transpose, if we can leave $2^{\Omega(l)}$ correct pairs and no others
with $O(q)$ extra vertices and wires of the allowed widths, we are done. Indeed
from each input row at most $2^{C(1+D^2)}$ output rows are close and each
receives $b$ bits, so

$$
a_D\le qb\,2^{C(1+D^2)}=o(l)
\qquad\text{at}\qquad D=\sqrt{\log q/(2C)}.
$$

Hence $(V+q)qb=\Omega(l\sqrt{\log q})$.

### 2.2 A code that can be tested in both orders

Take a binary linear code of length $q$ with dimension at least $c q$, minimum
distance at least $c q$ and $O(q)$ parity checks of bounded weight, each
coordinate occurring in a bounded number of checks. We only need a fixed $c>0$.
For instance take the edge code in
[§5.1 of the shift paper](../shifts/approximating_a_cyclic_shift.md#51-a-code-of-positive-distance)
with trivial symmetry. Use a sufficiently small constant multiple of $q$ as the
size parameter. This gives length between $c' q$ and $q$. Pad with zeros to
length $q$. Each edge is in two local tests of constant size. Each test can be
written as a constant number of parity checks. Use the same construction at
length $b$, taking the repetition code at bounded lengths and decreasing $c$ if
necessary.

Require the bits of an array in $[q]\times[q]\times[b]$ to satisfy the
corresponding code on every axis-parallel line. The product code $\mathcal C$
has dimension at least $c^3 l$. Indeed take all products of basis vectors of the
three codes. They are independent, as is seen by applying the dual coordinate
functionals in each direction. The relative distance is at least $c^3$. In a
nonzero array one nonzero line forces at least $cq$ nonzero entries along the
first direction, then $c^2q^2$ along the first two, then $c^3l$ in total.
Transposition preserves $\mathcal C$.

When the array is given by rows, line tests within rows are local tables. For
the checks across rows, use one vertex per parity check on the $q$ row indices.
It receives a constant number of whole rows and checks the parity simultaneously
at each of their $qb$ positions. Each row goes to a bounded number of such
vertices. Thus membership costs $O(q)$ vertices and wires of width $O(qb)$, in
either order. The code on the bit index inside each entry is important.
Otherwise two distinct words could differ in a fraction of only $1/b$ of the
array.

### 2.3 Removing false answers

Write $\pi$ for transposition. For one uniform $l$-bit mask $a$ present
$z\oplus a$ at the input and $z'\oplus\pi a$ at the output, requiring
$z,z'\in\mathcal C$. Both masks are local constants. If $G,F$ count the
surviving correct and incorrect pairs respectively,

$$
\mathbb E G\ge|\mathcal C|2^{-\kappa l},
\qquad
\mathbb E F\le|\mathcal C|2^{\kappa l}.
$$

For each fixed $z$ every original input occurs exactly once as $a$ varies. At
that mask every original answer determines at most one $z'$. Every incorrect
pair left has at least $c^3 l$ errors.

By
[Lemma 8 of the shift paper](../shifts/approximating_a_cyclic_shift.md#72-removing-every-wrong-pair),
pins on individual bits suffice to leave $L$ correct pairs and no others if for
some integer $p\ge0$ we have

$$
G\ge 2^p L+(lL+2)(1-c^3)^p F .
$$

These pins are local tests on whole rows. To recall the argument, pin $p$ random
matched positions to common random bits. This favors a correct pair over every
incorrect one by a factor at least $(1-c^3)^{-p}$. Then split the remaining
correct inputs on a bit with at least $L$ inputs on each side. As long as there
are wrong pairs the ratio ensures such a split. Keep a side preserving the ratio
until none remain.

Take $p=\lfloor c^3 l/2\rfloor$ and $L=\lfloor2^{\lambda l}\rfloor$. With
$\lambda,\kappa>0$ sufficiently small, the required inequality holds in
expectation by the displayed estimates. At some mask it therefore holds for the
counts. This proves Proposition 4. $\square$

## 3. Choosing inputs where a list is useful

We will use the polynomial success hypothesis for a possibly small number of
inputs having specific additive relations. In all the estimates below $f,\delta$
are fixed. Write $p=2^{-\beta n}$ for a success threshold, with $\beta>0$ to be
chosen sufficiently small. The constants implicit in $O(\beta n+1)$ are
independent of $\beta$. Any restriction to sufficiently large $n$ may depend on
$\beta$.

### 3.1 A dense line of full degree

Put $M=2^n$. The top homogeneous part $f_e$ is a nonzero polynomial. Choose a
fixed nonnegative integral vector $v$ with $f_e(v)\ne0$. Such a vector exists by
the univariate root bound applied in succession to the variables.

Let $\mathcal G\subset[0,M)^k$ be the good inputs, of density at least $p$.
Consider any finite nonempty collection of trials, each specifying an integer
$z\in[0,M)$. The same $z$ can occur many times. Some common integral intercept
$u$ satisfies

$$
\Pr_{\mathrm{trial}}[u+zv\in\mathcal G]\ge c_f p . \tag{1}
$$

Indeed for every trial and every point of $\mathcal G$ there is one such
intercept $u$. All intercepts lie in a box of at most $C_f M^k$ points. Average
over the box. The probability is uniform on trials.

Let $g(z)=f(u+zv)$. Its degree is $e$ and its leading coefficient $B=f_e(v)$ is
independent of $u,n$. Using a list for $f$ at $u+zv$ gives a list for $g$.
Reject if $z$ or any input is out of bounds. These checks, additions and
multiplications by the fixed $v_i$ require linear-size circuits. On a sequence
of $w$-bit blocks they use $O(1+n/w)$ vertices and wires of width $O(w)$,
passing carries along the sequence. The intercept can have $O(n)$ bits.

### 3.2 Keeping differences of a specified size

For the next two lemmas, take a nonempty finite index set $\mathcal I$ and
subsets $A_r$ of a common integer interval. Density refers to the fraction of
all pairs $(r,z)$ with $z\in A_r$.

**Lemma 5.** Suppose the density is at least $\rho$ and $T$ divides the interval
length, with $\rho^2 T\ge8$. There is an integer $\rho^2 T/8\le h<T$ such that
replacing $A_r$ by

$$
\{z:z,z+h\in A_r\}
$$

leaves density at least $\rho^2/4$.

**Proof.** Partition each row into blocks of $T$ positions. Let $N_0$ be the
total number of positions across all rows. Counting ordered pairs in a common
row and block gives at least $\rho^2 N_0 T$ by Cauchy–Schwarz. There are at most
$N_0$ equal pairs. At most $2(\rho^2 T/8)N_0$ have a positive absolute
difference below $\rho^2 T/8$. At least $\rho^2 N_0 T/2$ remain. Take the
positive orientation and average over fewer than $T$ differences. $\square$

**Lemma 6.** Suppose the common interval has length $RT$, the density is at
least $\rho$ and $R\le H<2R$ are positive integers. Assume $\rho^4 T\ge32$.
There are integers $c,d,t$ with

$$
\rho^4 T/64\le t<T
$$

such that at least a $\rho^4/16$ fraction of the rows contain all four

$$
c,\quad c+t,\quad d,\quad d+Ht. \tag{2}
$$

**Proof.** Set $L=RT$ and put ordered pairs $(a,b)$ of a row in boxes by $b-Ha$.
There are at most $(H+1)L\le 2RL$ boxes. For each $r$ Cauchy–Schwarz counts at
least $|A_r|^4/(2RL)$ ordered collisions. Averaging fourth powers gives at least

$$
\frac{\rho^4}{2}|\mathcal I| L^2 T
$$

in total. Each collision has $a-c=t$ and $b-d=Ht$, so $|t|<T$. The zero
difference costs at most $|\mathcal I|L^2$ collisions. Excluding
$0<|t|<\rho^4 T/64$ costs at most $(\rho^4/32)|\mathcal I| L^2 T$, since
specifying $c,d,t$ specifies the quadruple. At least
$(\rho^4/4)|\mathcal I|L^2 T$ remain. Half have positive difference and there
are at most $L^2T$ positive choices. This gives even the fraction $\rho^4/8$.
$\square$

## 4. Two differences of a polynomial

Fix a desired multiplier $0\le B_0<2^m$. Its bit length $m$ will be a small
fixed fraction of $n$. We will keep the wiring independent of $B_0$.

### 4.1 The two scales

Suppose the requested interval starts at $i$ and has $b\ge\delta n$ bits, with
$i+b\le en$. Put

$$
\begin{aligned}
m&=\lfloor\delta n/(16e)\rfloor, & R&=2^m, & H&=R+B_0,\\
j&=i+\lfloor b/2\rfloor, &
C&=e!|B|, & l&=\lceil\log C\rceil,\\
a&=\lfloor(j-l)/e\rfloor, & T&=2^a .
\end{aligned}
$$

For sufficiently large $n$, the window of $2m$ bits at $j$ fits in the requested
interval, and $4m\le a\le n-4m$. Indeed both $j$ and $en-j$ are at least
$\delta n/2-1$ while $l$ is constant. We will vary $r$ over $[0,R^2)$, using
$x=Tr<M$.

The scales serve different purposes. The output has to retain $2m$ bits of
information about $r$. The quantity $T$ sets the spacing of the inputs so that
after taking differences the information is at position $j$, even if that
position is high in the answer.

### 4.2 Common steps

Use (1) with one trial for each pair $(r,z)$ in $[0,R^2)\times[0,RT)$, at the
argument $Tr+z$. All arguments are less than $M$ since $T(R^2+R)\le M$. Fix the
resulting $u$ and form the rows

$$
A_r=\{z\in[0,RT):u+(Tr+z)v\in\mathcal G\}.
$$

Apply Lemma 5 successively $e-2$ times, keeping one common step $h_i$ at each
application. There are no such steps for a quadratic. The block size in every
application is $T$. Now apply Lemma 6 for $H=R+B_0$, obtaining $c,d,t$ as in
(2). Take the common rows given by the lemma.

There is a constant $K_f$ such that with $D=\lceil K_f(\beta n+1)\rceil$ the
following statements all hold for small enough $\beta$ and large enough $n$.

- At least $2^{-D}R^2$ rows remain.
- Every one of $h_1,\ldots,h_{e-2},t$ is between $2^{-D}T$ and $T$, with the
  latter endpoint excluded.
- In each remaining row, adding any subset sum of the $h_i$ to any of the four
  offsets in (2) gives an element of the **original** $A_r$.

For the quantitative statements, the initial negative log density is at most
$\beta n+\log(1/c_f)$. A step of Lemma 5 replaces that upper bound $u$ by
$2u+2$. Its step size is at least $T2^{-2u-3}$. The last lemma only requires the
larger bound $4u+6$ for the two losses. Thus a common $D$ as above suffices.
Take $\beta$ small enough that $D<a$ for large $n$. This also verifies the lower
limits on $T$ in both lemmas. The subset-sum statement follows inductively from
the definition in Lemma 5.

### 4.3 What the calls compute

Write $\Delta_s g(z)=g(z+s)-g(z)$. Define two functions

$$
\begin{aligned}
P(x)&=\operatorname{sgn}(B)
  \Delta_t\Delta_{h_1}\cdots\Delta_{h_{e-2}}g(x+c),\\
Q(x)&=\operatorname{sgn}(B)
  \Delta_{Ht}\Delta_{h_1}\cdots\Delta_{h_{e-2}}g(x+d).
\end{aligned}
$$

For a polynomial of degree $k$ with leading coefficient $A$, a difference of
step $s>0$ has degree $k-1$ and leading coefficient $ksA$, by the binomial
theorem. After $e-1$ steps the result is affine. Consequently, writing
$W=C Tt\prod_i h_i$, we have the exact identities

$$
P(Tr)-P(0)=Wr,\qquad Q(Tr)-Q(0)=HWr. \tag{3}
$$

The constants $P(0),Q(0)$ are determined by the polynomial and all the chosen
offsets. They can be calculated directly as constants, including when their
arguments lie outside the interval supplied to the algorithm. There is no
requirement of success at $r=0$.

For example, if $g(z)=z^3$, then $\Delta_t\Delta_h g(z)=6htz+3ht(h+t)$.
Replacing $t$ by $Ht$ multiplies the slope by $H$. The different constant terms
drop out in (3). Each expression uses four calls to the cube evaluator.

Most importantly,

$$
2^{-e-(e-1)D}\le W/2^j\le1. \tag{4}
$$

Indeed $C T^e/2^j$ lies between $2^{-e}$ and one by the definition of $a,l$.
Each of the $e-1$ step ratios costs at most another factor $2^D$.

### 4.4 Seeing only part of each answer

The network guesses $r$ and makes $2^e$ calls, one for each term in the two
expanded differences, treating repetitions as separate calls. Use the $2m$ bits
beginning at $j$ for $P$ and the $m$ bits beginning at $j+m$ for $Q$.

For any signed sum of $k$ integers, its window at $j$ is the signed sum of their
windows, plus a carry, reduced modulo the window size in values. The carry is
the floor of the signed sum of the individual residues modulo $2^j$ divided by
$2^j$. It lies in $[-k,k]$. This calculation also covers negative summands and
subtraction of the constants in (3). Guess the two carries from these fixed
finite ranges.

Equivalently perform the subtractions one at a time, guessing a borrow of zero
or one at each node. Each difference is a subtraction of two shorter
expressions. At the root also subtract the origin, in the reverse order when
$B<0$. Being correct along the particular true path only requires that its
actual borrows be among the guesses.

This defines a relation $\mathcal R_H$ on a $2m$-bit word $u$ and an $m$-bit
word $v$. For each of the common successful rows it contains

$$
u=[Wr]_j^{2m},\qquad v=[HWr]_{j+m}^{m}. \tag{5}
$$

No claim about the remaining pairs is needed except a count. With $2^{\beta n}$
answers allowed per call, there are at most

$$
R^2\, 2^{2^e\beta n}\, O_e(1) \tag{6}
$$

pairs in all. Once $r$, the answers and the carries have been specified, $u,v$
are determined. In particular the bound does not count witnesses that give the
same answer.

By (4), $0\le Wr/2^j<R^2$ and any given floor occurs at most $2^{e+(e-1)D}$
times. Thus the pairs in (5) have at least $R^2 2^{-e-eD}$ distinct $u$'s.

To relate the two windows put $Wr/2^j=u+\xi$ with $0\le\xi<1$. Then

$$
v=\left(\left\lfloor Hu/R\right\rfloor+s\right)\bmod R,
\qquad s\in\{0,1,2\}. \tag{7}
$$

Indeed $H\xi/R<2$. A single carry bit would not suffice for (7).

## 5. Turning a good set into a guarantee at every input

An external input to multiplication could have any distribution. In particular
it might have been computed from the answers to earlier queries. A bound only on
the number of good $u$'s in (5) does not yet handle this use.

**Lemma 7.** For each fixed $B_0<R$ we can choose a network with a parameter
$b\in[0,R^2)$ such that for every fixed $z\in[0,R)$, with $b$ uniform, its set
of admitted answers $\mathcal L_b(z)$ satisfies

$$
\Pr_b[B_0z\bmod R\in\mathcal L_b(z)]\ge 2^{-E},\qquad
\mathbb E_b|\mathcal L_b(z)|\le 2^E, \tag{8}
$$

where $E=O_{f,\delta}(\beta n+1)$. The network uses $2^e$ copies of the original
list procedure. The remaining cost is $O_f(n)$ for width-one circuits, or
$O_f(1+n/w)$ at widths $O_f(w)$ on consecutive blocks. For the circuit version
only local tables depend on the prescribed multiplier and parameter. The wiring
is fixed.

**Proof.** In the relation of §4 impose

$$
u=(b+Rz)\bmod R^2.
$$

For every available $v$, allow all three answers

$$
\left(v-\lfloor Hb/R\rfloor-s\right)\bmod R,\qquad s=0,1,2.
$$

The subtracted product is a constant of the tables. Since $u$ differs from
$b+Rz$ by a multiple of $R^2$,

$$
\lfloor Hu/R\rfloor\equiv\lfloor Hb/R\rfloor+B_0z\pmod R.
$$

For any fixed $z$ the map $b\mapsto u$ is a bijection. At least $R^2 2^{-e-eD}$
parameters therefore admit the right answer by (7). Across all parameters there
are at most three times (6) answers, counting each answer once per parameter.
Division by $R^2$ proves (8).

![For $R=4$ the sixteen masks give every input the same chance of reaching one of four useful addresses.](figures/addresses.svg)

Outside the copies, forming all the arguments requires only fixed offsets,
multiplication by the fixed small components of $v$ from §3.1, and shifts by
fixed lengths. In particular $H$ never multiplies a variable in the extra
circuitry. The last step in (2) uses the constant $Ht$. All linear combinations
of answers have constantly many terms with signs. Comparisons and arithmetic
take linear size with ordinary carries. With wide wires, split consecutive
strings into blocks, joining at most two neighboring blocks for any one fixed
offset. Each block of an addition receives and forwards a carry of bounded size.
This proves the cost claims. $\square$

**Lemma 8.** Suppose a deterministic computation has $k$ successive calls to
multiplication by fixed constants, using intermediate words of length $m$.
Between calls it may apply arbitrary fixed functions. Use the construction of
Lemma 7 at independent parameters, keeping all possible paths of answers. At
each fixed input the probability of admitting the true final output is at least
$2^{-kE}$ and the expected number of distinct final outputs is at most $2^{kE}$.

**Proof.** Follow the true intermediate answers. Given success along this path
so far, the next true answer is available with conditional probability at least
$2^{-E}$. For the upper bound, after fixing all earlier parameters, each partial
transcript has at most $2^E$ extensions in expectation. Count transcripts of
answers, omitting witnesses. Linearity of expectation applies even though
different transcripts share the same next parameter. Induct on the number of
calls. $\square$

The two bounds can be made simultaneous, with one choice of all the parameters.
Suppose the computation has $2^l$ inputs. Let $G$ be the number on which the
true output is available and $F$ the total number of pairs admitted. Then

$$
\mathbb E\big[G-2^{-2kE-1}F\big]\ge 2^{l-kE-1}.
$$

At a choice attaining this value or more we have $G\ge 2^{l-kE-1}$ and
$F\le 2^{l+2kE+1}$, since $G\le 2^l$. Whenever $k$ is constant and
$l=\Omega_{f,\delta}(n)$, choose $\beta$ small enough to meet both thresholds of
Proposition 4. This does not require knowing the parameters algorithmically.

## 6. The circuit bound

Take $l=\lfloor m/2\rfloor$. For a cyclic shift $s<l$ let $B_0=2^s$ and supply
$z=(1+2^l)y$ for an $l$-bit input $y$. The $l$ bits starting at position $l$ of
$B_0z\bmod R$ are the cyclic shift of $y$ by $s$. This duplicates the input once
and reads a fixed interval of the result.

Apply Lemmas 7–8 with one call. The fixed topology for a circuit of size $g$ has
size $O_f(g+n)$, including copying trees for arbitrary fan-out and the exterior
answer checks. At each shift some choice of local tables attains the thresholds.
Proposition 4 gives $g+n=\Omega_{f,\delta}(n\sqrt{\log n})$, proving the circuit
assertion.

## 7. Two products transpose an array

A tape machine can shift a contiguous word by copying it in order. For the time
lower bound we need a different use of Lemma 7. We describe one in which each of
$q$ consecutive blocks must send information to every output block.

### 7.1 The field and the array

By [Linnik's theorem on primes in progressions](https://arxiv.org/abs/0906.2749)
there is a prime $p\equiv1\pmod {2q^2}$ with $\log p=O(\log q)$. The use of $p$
here as a prime is separate from the probability threshold in §3. Fix an element
$\tau\in\mathbb F_p$ of order $2q^2$. Set $\omega=\tau^2$ and $\zeta=\omega^q$.
They have orders $q^2$ and $q$ respectively.

Take $b=\lfloor\log p\rfloor$ and encode each $b$-bit entry as an element of the
field. Use $w=qb$ as the basic width. A whole row of $q$ arbitrary field
elements fits on a wire of width $O(w)$. Represent each coefficient by its least
nonnegative residue.

**Lemma 9.** In this network model transposition of the $q$ by $q$ array costs
two multiplications by prescribed integers modulo $2^m$ and $O(q)$ other
vertices and wires of width $O(w)$, where $m=O(q^2\log q)$. The two operands and
products are supplied and read in consecutive blocks.

**Proof.** Denote the input by $A_{k,l}$, with all indices between zero and
$q-1$. At each row compute the $q$ values

$$
C_{k,j}=q^{-2}\omega^{-jk}\sum_l\zeta^{-jl}A_{k,l}.
$$

These are local row tables. Compute the following two transforms, both in row
order.

$$
X_{i,j}=\sum_k\zeta^{-ik} C_{k,j},\qquad
Y_{l,k}=\sum_{i,j}\omega^{(qi+j)(ql+k)}X_{i,j}. \tag{9}
$$

The first transforms every column in parallel. The second transforms the full
sequence of $q^2$ entries. Since $\omega^{q^2}=1$,

$$
\begin{aligned}
Y_{l,k}
 &=\sum_j\zeta^{jl}\omega^{jk}\sum_i\zeta^{ik}X_{i,j}\\
 &=q\sum_j\zeta^{jl}\omega^{jk}C_{k,j}
 =A_{k,l}.
\end{aligned}
$$

Both equalities use $\sum_i\zeta^{iu}=q$ if $q$ divides $u$ and zero otherwise.
To have a function on every intermediate value, read all unused field encodings
as zero and take the low $b$ bits of the final representatives.

### 7.2 Packing without a permutation

For either transform let $L$ be the transform length and $s$ its stride. Take
$(L,s,\lambda)=(q,q,\tau^{-q})$ for the first and $(q^2,1,\tau)$ for the second.
In both, $Ls=q^2$ and the kernel at indices $i,j$ in a single sequence is

$$
\lambda^{2ij}=\lambda^{i^2}\lambda^{j^2}\lambda^{-(i-j)^2}.
$$

There are $s$ sequences, one in each residue class of the physical position
modulo $s$. For the sequence starting at $a<s$ multiply entry $j$ by
$\lambda^{j^2}$ locally and pack the resulting representative as digit $a+sj$ of
an integer. Use radix $2^h$ with $h=\lceil\log(2q^4p^2+1)\rceil$. The other
integer is fixed. For $-(L-1)\le d\le L-1$ put the representative of
$\lambda^{-d^2}$ at digit $s(L-1+d)$ and put zero elsewhere.

In the integer product read digit

$$
s(L-1)+a+si .
$$

Only digits in residue class $a$ of the data can contribute there. The
contributing fixed digits have $d=i-j$. Even the sum of the products of all
pairs of digits is below $2q^4p^2$, so there are no carries. Reduce modulo $p$
and multiply by $\lambda^{i^2}$. This gives exactly the indicated transform
entry. In particular the stride-$q$ computation never has to gather a column
before doing the multiplication.

![For $L=s=3$ let $x$ denote the data after local scaling and $k_d$ the fixed digits. Reversing the second index in this display shows all contributions to one digit.](figures/stride.svg)

Both operands are below $2^{2q^2h}$, and the variable operand is below
$2^{q^2h}$. Thus the product is below $2^{3q^2h}$. Taking $m\ge 3q^2h$ suffices.
The $h$-bit digits before and after the product are in row order with a fixed
offset. Each row fits into $O(w)$ bits, so regrouping the consecutive blocks,
applying the diagonal factors and extracting all the desired digits uses $O(q)$
vertices of bounded degree. $\square$

For use with a given $m$ in Lemma 7 take $q=\lfloor c\sqrt{m/\log m}\rfloor$ for
a sufficiently small positive constant $c$. Then $3q^2h\le m$,
$l=q^2b=\Theta(m)$, $w=qb=\Theta(m/q)$ and $\log q=\Theta(\log n)$. Padding to
the prescribed length still takes $O(q)$ wires.

## 8. The tape bound

For completeness, we give the transfer to a network. As in
[the proof of Theorem 8.4 for partial transposition](https://github.com/openai/math/blob/main/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/paper.pdf),
record the head movements only at the scale of a block. For lists we must
preserve enough good paths without adding spurious outputs.

Set $w=qb$ as in §7. Suppose a machine succeeds with probability at least
$2^{-\alpha n}$ by time $T_*$ and gives at most $2^{\alpha n}$ different answers
on every input. We can assume $T_*\le n\sqrt{\log n}$ and pad halted paths by
leaving them unchanged. For each successful input choose one accepting path
giving the correct answer. Partition time into phases of $w$ steps, the last
possibly shorter. Partition each tape into blocks of $w$ cells. Record the
starting block of each head at each phase.

There are at most

$$
2^{O_{\mathcal M}(1+T_*/w)}=2^{o(n)}
$$

records. Indeed the initial positions are fixed and a head's block index can
change by at most one in a phase. The tape count is fixed. Choose one record
covering the largest number of the selected paths. Its successful inputs have
density at least $2^{-\alpha n-o(n)}$.

For this one record make a vertex per phase. On each tape give it the three
blocks consisting of the prescribed starting block and its two neighbors. A wire
between phases carries the state and all head offsets within their prescribed
blocks. The vertex accepts a transition when some legal run of that phase
produces exactly the indicated state, head positions and block contents. It
enforces the prescribed starting block at the next boundary. The last vertex
requires acceptance. Connect each block, with its updated contents, to the next
phase that uses it. Initialize first uses from input or fixed tape data and send
the final contents of output blocks to exterior terminals. Untouched output
cells retain their initial contents.

Every admitted assignment glues to a genuine accepting path by concatenating the
phase runs. The state and offsets agree at each boundary. The block wires carry
the last contents of every block that is visited again, and no head can reach
beyond the three available blocks inside a phase. Conversely all selected runs
with this record are still present. The list size cannot increase.

This gives a bounded-degree network with wires of width $O_{\mathcal M}(w)$ and

$$
O_{\mathcal M,f}(1+n/w+T_*/w)
$$

vertices and wires. The extra $O(1+n/w)$ accounts for the input and output
blocks and any constant shifts in their boundaries. The $O(\log w)$ bits for
offsets fit in the width bound. No assumption on the contents of the fixed
auxiliary tapes entered the estimate.

Use this network in Lemma 7 with $\beta=2\alpha$, which absorbs the record loss
for all sufficiently large $n$. Compose two of the resulting multiplications as
in Lemma 9 and fix the masks by Lemma 8. Choose $\alpha$ small enough that
Proposition 4 applies. Its second part gives

$$
q+T_*/w=\Omega_{\mathcal M,f,\delta}(q\sqrt{\log q}).
$$

Multiplying by $w$ and using $qw=\Theta_{f,\delta}(n)$ gives
$T_*=\Omega_{\mathcal M,f,\delta}(n\sqrt{\log n})$. This completes the proof of
Theorem 1. $\square$

This also bounds average running time on uniform inputs for a machine that is
correct everywhere, or that succeeds with any fixed positive probability. If the
success probability is $p_0>0$ and the mean time is $t$, a deadline of $2t/p_0$
retains success probability at least $p_0/2$ by Markov's inequality.

## 9. What has been checked?

The
[Lean development](../knowing/lean/README.md#integer-polynomials-on-random-inputs)
gives two finite inequalities in
[PolynomialPrice](../knowing/lean/Knowing/PolynomialPrice.lean). Both start with
a polynomial in one variable, two projections of a list procedure, and explicit
numerical conditions. The conclusion bounds the price of supplying the
constructed relation. Lean uses natural logarithms, so the units here differ by
a constant factor.

- The [sample conditions](../knowing/lean/Knowing/WindowTables.lean) give the
  required count of successful trials. The proof selects the common differences,
  keeps track of the unknown borrows and builds the list for **any** given
  multiplier. The integer inequalities in
  [CommonStep](../knowing/lean/Knowing/CommonStep.lean) and
  [ProductSlope](../knowing/lean/Knowing/ProductSlope.lean) use counts instead
  of densities. The second uses at most $2HRT$ boxes and also excludes steps
  divisible by a specified integer, a restriction inherited from the shift
  paper.
- The [circuit proof](../knowing/lean/Knowing/WordShift.lean) verifies the
  resulting bit permutation. For the tape proof,
  [WaveGrid](../knowing/lean/Knowing/WaveGrid.lean) specifies the multipliers
  and proves the transpose identity, including the
  [packed products](../knowing/lean/Knowing/PackedDigits.lean). Finally
  [WavePrice](../knowing/lean/Knowing/WavePrice.lean) composes two calls with
  their actual intermediate packing.
- The proofs use (8) directly on codewords. In §2.3, for example, one can
  average over the two parameters of Lemma 8 in place of the extra mask $a$. A
  correct answer appears at least $2^{-2E}$ of the time for each codeword. All
  answers together have mean count at most $2^{2E}$ for that word. The proof by
  pins is unchanged.

The passage from multivariate polynomials to a line of full degree, the
existence of the fields and codes, the placement and supply estimate under Weak
#ETH, the circuit and tape costs and the asymptotic choice of parameters are
paper arguments. Lean does not assume the conclusion of either complexity lower
bound.

The [executable checks](../knowing/experiments/check_evaluation.py) include 32
examples starting with partially wrong polynomial evaluators, 1,440 calculations
of signed differences through degree seven and 200 compositions enumerating
every pair of masks. All three residuals in (7) occur. A further 865
transpositions in 13 prime fields use exactly two packed integer products each.
These include every binary array of sides two and three.
