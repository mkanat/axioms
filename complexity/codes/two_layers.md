# How Many Wires Does Each Layer of an Encoder Need?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Write $n$ bits into a collection of one-bit cells. Each cell can compute any
Boolean function of the inputs wired to it. A reader wants one specified bit of
an error-correcting encoding of the input. How many cells must each input feed,
and how many must the reader inspect?

We determine the feasible pairs of costs up to absolute constant factors. The
lower bound allows randomized adaptive reads, small average error and average
costs. The upper bound uses two layers of XOR gates, has zero error and bounds
the largest degree on each side. The code can change. For example, with
$O(\log n)$ reads, the optimal number of wires per input is $\Theta(\log^2 n)$.
Optimizing the total number of wires gives a different answer.

The proof counts messages of a fixed small weight, then translates them so that
the cost of a read can depend on the message. Lean checks the finite bounds and
their comparison.

## 1. The two costs

A code turns a message into a longer string so that changing even one input bit
changes many output bits. We might pay for this by copying each input to many
places, by reading many places to produce each output, or by doing some of both.

Suppose the first layer stores $a=x_1+x_2$, $b=x_2+x_3$ and $c=x_2$, where
addition is modulo two. We can read $x_1+x_3$ by adding $a$ and $b$. We can read
$x_1$ by adding $a$ and $c$. The wire carrying $x_1$ to $a$ serves both outputs.
The cost at $x_1$ is one and the cost at each of these outputs is two. The cost
at $x_2$ is three even though $x_2$ cancels from both answers.

### 1.1 Model

Let $n\ge 2$ and let $Y$ map $n$ bits to $D$ bits, $D>0$. We require relative
distance at least $1/4$. For every two distinct messages $x,y$,

$$
              |\{j:Y_j(x)\ne Y_j(y)\}|\ \ge\ D/4.
$$

We identify a message with its set of one positions. All logarithms are base
two. Two budgets $q,K\ge1$ will concern different ends of the circuit.

- Input $i$ has a fixed set $v_i$ of cells it feeds. The bit $M_a(x)$ in cell
  $a$ depends only on the bits $i$ with $a\in v_i$. The cells may have different
  truth tables and arbitrary fan-in. The input budget is $\sum_i |v_i|\le nq$.
- Given an output index $j$ and a uniform seed from a finite set, a decision
  tree reads cells of $M(x)$. Its next address and stopping point may depend on
  earlier replies. It has no other access to the message. Over independent
  uniform $x,j$ and seed, the expected number of **distinct** cells read is at
  most $K$. The probability of a wrong answer for $Y_j(x)$ is at most $1/64$
  under the same distribution.

This includes the ordinary two-layer Boolean circuit. Read all the wires of
output $j$ and apply its truth table. In this case $K$ can be the average output
fan-in. The model counts access to the representation. Computing a new stored
bit after an input change could itself be expensive for an arbitrary truth
table.

### 1.2 Result

**Theorem 1.** Given the budgets, put

$$
 t=\left\lfloor\min\{\sqrt q,K\}\right\rfloor,\qquad
 g=\max\left\{2,\left\lceil\sqrt{qK/t^3}\right\rceil\right\}.
$$

1. If an encoder as in §1.1 exists, then $n\le g^{32768t}$.
2. If $n\le g^{32768t}$, there exists a code of length $32(n+1)$ computed
   exactly by two layers of XOR gates. Every input feeds at most $2^{41}q$
   middle gates. Every output reads at most $2^{41}K$ middle gates. For any two
   different messages, the fraction of differing outputs lies in $[1/4,3/4]$.

The comparison is about the existence of a code for the same number of message
bits. The new code need not compute the original $Y$. Its wiring is chosen
nonuniformly. The large numerical constants allow a single finite statement even
for the smallest budgets.

Equivalently the scale for $\log n$ is

$$
                   t\log(2+qK/t^3).
$$

Indeed $R=qK/t^3\ge1$ and $\sqrt R\le g\le 2\sqrt R$. Thus $g\le 2+R\le
g^3$. The first part bounds $\log n$ by an absolute multiple of this scale. For
the converse, if $\log n$ is at most a fixed multiple of the scale, §4 gives the
same two constructions with a constant overhead depending only on that multiple.

### 1.3 Three consequences

Write $L=\log n$ and consider growing $n$.

| Budget or objective | Consequence                                                                      |
| ------------------- | -------------------------------------------------------------------------------- |
| $K=O(L)$            | $q=\Omega(L^2)$, attained with $K=O(L)$                                          |
| $q=O((L/\log L)^2)$ | $K\ge L^{1+\epsilon}$ for some fixed $\epsilon>0$ for all sufficiently large $n$ |
| Minimize $q+K$      | $\Theta((L/\log L)^2)$                                                           |

The exponent in the second line depends on the constant in the input budget.
Conversely, for **every** fixed $\eta>0$ one can attain $q=O_\eta((L/\log L)^2)$
with $K=O_\eta(L^{1+\eta})$. The first line therefore distinguishes logarithmic
output degree from every fixed larger power of the logarithm. We derive the
table in §5.

### 1.4 Relation to earlier work

[Gál, Hansen, Koucký, Pudlák and Viola](https://www.cs.utexas.edu/~panni/ecc-ckt.pdf)
proved the tight total wire bound for depth two with constant rate and distance.
Their §3.1 uses degree ranges and an asymmetric deletion of wires. Their Theorem
20 gives a two-layer XOR construction at the optimal total size with output
fan-in $O_\eta(L^{1+\eta})$ and relative distance $1/8$. Their §4.1 compares the
two degrees with the tradeoff for depth-two superconcentrators.
[Drucker and Li](https://arxiv.org/abs/2402.00378) study the depth needed when
the number of wires is linear.

Here we keep both costs as parameters and allow a reader to choose its next wire
after seeing the value at the previous one. We use a weighted decomposition by
read frequency, a counting argument on sparse messages and a common translation
for those messages. The two constructions use range detectors as in the earlier
coding work.

[Brody and Larsen, Lemma 3.3](https://theoryofcomputing.org/articles/v011a019/v011a019.pdf)
give a correspondence between depth-two linear circuits and linear data
structures. In our XOR constructions, flipping input $i$ updates the stored word
by toggling precisely $v_i$. The lower bound assumes a fixed incidence set for
each input. More general dynamic data structures can change which cells depend
on an input as the history changes.

The question arose in
[Eliminating Sparse Parity Oracles](../comparability/sparse_parity.md). A
balanced collection of parity answer sheets is a generator matrix read in the
other direction. Section 6 explains the implication for that test.

## 2. A restriction on both layers

The obstruction is easier to prove with an integer scale parameter than with a
logarithm.

**Theorem 2.** Suppose the hypotheses of §1.1 hold. Let $b,r$ be positive
integers. Set $B=2^b$ and $\ell=br$. The two bounds follow simultaneously.

$$
  n\ge 2^{8\ell},\quad 2^{20}qK\le B r^2\ell
   \quad\Longrightarrow\quad r^2<64q,\quad r<512K.
$$

For ordinary exact Boolean circuits, the second bound improves to $r<64K$.

The proof looks for a set of inputs on which the frequently read cells cannot
distinguish all the sparse changes. If the output budget is low, we can afford
to ignore a whole band of cells of intermediate frequency. If the input budget
is low, we can discard most of that band while preserving many inputs. In either
case the remaining cells are read too rarely to account for the distance.

### 2.1 Which reads can explain a difference?

For message $x$, let $p_x(a)$ be the probability over the output index and seed
that the reader probes $a$. Count a repeated read once. Put

$$
 p(a)=\mathbb E_x p_x(a),\qquad
 p_x(A)=\sum_{a\in A}p_x(a),\qquad
 p(A)=\sum_{a\in A}p(a).
$$

Let $V=\bigcup_i v_i$. We have $p(V)\le K$. Bits outside $V$ are constant. Write
$e(x)$ for the probability of error on $x$, so $\mathbb E_x e(x)\le1/64$.

Take $x\ne y$. Let $A,D'$ be two sets of cells whose union contains every cell
where $M(x)$ and $M(y)$ differ. Then

$$
             1/4\le e(x)+p_x(A)+e(y)+p_y(D').                 \tag{1}
$$

Use the same index and seed on the two runs. When the target bits differ, either
some run errs or the two runs return different answers. In the second case
consider the first probe with different replies. The two trees are at the same
node until then. **Both runs read that cell.** Charge it to the run on $x$ if it
belongs to $A$, and to the run on $y$ otherwise. The union bound proves (1).

This reasoning applies equally to lists of certificates, provided opposite
answers for the same index and seed always name a common cell with different
values. A certificate that works only under a promise about the stored word may
lack this property. For the valid words $00$ and $11$, certify the answer zero
by the first position and the answer one by the second. Each certificate
suffices under the promise. They have no common position.

### 2.2 Five sums

Set $\alpha=64K/(r\ell)$ and for $0\le j\le r$ put

$$
       s_j=B^j,\qquad H_j=\{a\in V:p(a)\ge\alpha/s_j\}.
$$

For $j<r$ write $G_j=H_{j+1}\setminus H_j$. We call $G_j$ a band. We will use
one scale where the first two sets are small, the tail has little weight, and
the band has low cost measured from either side.

**Lemma 3.** For some $0\le j<r$, writing $s=s_j$, $H=H_j$, $U=H_{j+1}$ and
$G=U\setminus H$, all five estimates hold.

$$
\begin{aligned}
 |H|&\le s\ell,& |U|&\le Bs\ell,\\
 s\sum_i p(v_i\setminus U)&\le n/128,\\
 \sum_i |v_i\cap G|&\le 8qn/r,& p(G)&\le 8K/r.
\end{aligned}                                                  \tag{2}
$$

_Proof._ A cell can influence many different scales, and it may have many input
wires. Charging its read frequency once per wire at every scale would lose both
the input degree and the number of scales. Instead we charge a wire only while
its cell is below the frequency cutoff, and charge the cell itself above the
cutoff. The following table bounds the sums over $0\le j<r$.

| Quantity                                | Bound on sum |
| --------------------------------------- | ------------ |
| $\alpha\lvert H_j\rvert/s_j$            | $2K$         |
| $\alpha\lvert H_{j+1}\rvert/s_{j+1}$    | $2K$         |
| $s_{j+1}\sum_i p(v_i\setminus H_{j+1})$ | $2\alpha nq$ |
| $\sum_i \lvert v_i\cap G_j\rvert$       | $nq$         |
| $p(G_j)$                                | $K$          |

For each cell, the terms it pays in the first sum start at a value at most
$p(a)$ and fall by a factor of $B\ge2$. The second sum works with the indices
shifted by one. In the third sum, consider each input wire $(i,a)$ separately.
It pays $s_{j+1}p(a)$ only while this number is less than $\alpha$. These terms
increase geometrically, so their sum is at most $2\alpha$. The bands are
disjoint, giving the last two bounds.

For each row of the table, at most $r/8$ scales exceed eight times its displayed
bound divided by $r$. The union of the five exceptional sets leaves a scale. At
that scale the first two estimates even have an extra factor of $1/4$. For the
third we get

$$
       s\sum_i p(v_i\setminus U)
       \le \frac{16\alpha nq}{Br}
       = \frac{1024qKn}{B r^2\ell}\le n/1024.
$$

This proves (2). $\square$

### 2.3 Deleting cells

Fix the scale of Lemma 3 and write $h=s\ell$. Discard inputs with
$s\,p(v_i\setminus U)>1/32$. By (2) we lose at most $n/4$ inputs.

**Lemma 4.** If either conclusion of Theorem 2 fails, there are a set $R$ of
inputs, a set $C$ of cells and an exceptional set $E$ satisfying

$$
\begin{aligned}
 |R|&\ge 2^{6\ell}, & |C|&\le 3h, & p(E)&\le1/64,\\
 v_i\cap U&\subseteq C\cup E, &
 s\,p(v_i\setminus U)&\le1/32 &&(i\in R).
\end{aligned}                                                   \tag{3}
$$

_Proof._ If $512K\le r$, take $C=H$, $E=G$ and keep all remaining inputs. The
bound on $p(G)$ gives (3).

Suppose instead that $64q\le r^2$. Discard any input with more than $r$
neighbors in $G$. By (2), the additional loss is at most $8qn/r^2\le n/8$. There
are at least $n/2$ inputs left.

While more than $2h$ cells remain in the band, delete one with the fewest
neighbors among the surviving inputs. Discard those neighbors. If the band has
$u$ cells and there are $m$ surviving inputs, at most $rm/u$ inputs are
discarded. Thus the ratio

$$
              \frac{m}{u(u-1)\cdots(u-r+1)}
$$

cannot decrease in a step. This follows by cancellation, since the denominator
changes by a factor of $(u-r)/u$. We have $r\le h$ throughout. The starting
denominator is at most $(Bh)^r$ and, if we delete any cells, the final
denominator is at least $h^r$. The surviving set $R$ has size at least

$$
                   \frac{n}{2B^r}=\frac{n}{2^{1+\ell}}\ge2^{6\ell}.
$$

Let $C$ consist of $H$ and the surviving band cells, and let $E$ be empty. This
proves (3). $\square$

### 2.4 A collision at a common translation

There are many messages of weight $s$ supported in $R$. In fact

$$
              \binom{|R|}{s}>2^{4s\ell}\ge 2\cdot 2^{|C|}.       \tag{4}
$$

Here $s\le B^r=2^\ell$, so $|R|+1-s>s2^{4\ell}$. Bound every factor in the
falling factorial below by $|R|+1-s$ and $s!$ above by $s^s$.

For an $s$-element subset $S$ of $R$ let

$$
                    A_S=E\cup\bigcup_{i\in S}(v_i\setminus U).
$$

Translate all these messages by the same string $z$, writing
$x_S=z\mathbin{\triangle} S$ for symmetric difference. Give $S$ the cost

$$
                    c(z,S)=e(x_S)+p_{x_S}(A_S).
$$

For each fixed $S$, a uniform $z$ gives a uniform $x_S$. Hence

$$
     \mathbb E_z c(z,S)\le 1/64+1/64+s/(32s)=1/16.
$$

Some $z$ gives average cost over $S$ at most $1/16$. At least half the sets then
have cost strictly less than $1/8$. By (4), two different such sets $S,T$ give
identical values on all cells in $C$.

The two messages $x_S,x_T$ differ only on inputs from $S\cup T$. A cell whose
value changes must meet one of these inputs. It lies outside $C$, so (3) places
it in $A_S\cup A_T$. Apply (1) with this cover. It gives

$$
                  1/4\le c(z,S)+c(z,T)<1/4.
$$

This contradiction proves the adaptive bound. For an ordinary exact circuit the
read sets are fixed. We can take $z=0$ and count $E$ only once. When $64K\le r$,
its mass is at most $1/8$, and the two tails cost at most $1/16$ together. This
proves the final assertion of Theorem 2. $\square$

**Why translate?** Imagine a gate that reports whether the input weight is two.
The reader probes every individual input precisely when this gate says yes. All
weight-two messages about zero are expensive. On thirteen bits there are $78$
such messages out of $8192$. Translating by a single one turns every one of them
into a message of weight one or three. A low average price for the individual
reads gave no guarantee at the original center.

**Other distances.** At distance $\delta>0$, multiply the read prices and errors
by $\rho=1/(4\delta)$. Equation (1) then has the same left side. The proof uses
$\rho K$ for $K$ and permits average error at most $\delta/16$. For fixed
positive distance these changes cost constant factors.

## 3. Reading the lower bound in terms of the budgets

With $t,g$ as in Theorem 1 we have

$$
\begin{gathered}
 t^2\le q,\quad t\le K,\qquad
 q<4t^2\ \text{or}\ K<2t,\\
                  qK\le g^2t^3\le4qK.                         \tag{5}
\end{gathered}
$$

For the first line use $\min\{\sqrt q,K\}<t+1\le 2t$. For the second use
$qK/t^3\ge1$.

Choose $a=\lceil\log g\rceil$, $b=2a$ and $r=1024t$. Then

$$
             2^{20}qK\le 2^{20}g^2t^3\le 2^b r^2(br).
$$

At least one conclusion of Theorem 2 fails by (5). It follows that

$$
         n<2^{8br}=(2^a)^{16384t}\le g^{32768t},
$$

where the last step uses $2^a\le2g\le g^2$. This proves the first half of
Theorem 1.

There is a useful product bound without any choice of $g$. For $r\ge1$ and
$n\ge2^{32r}$,

$$
                       32768qK>r^3.                             \tag{6}
$$

Apply Theorem 2 with $b=4$. If the product hypothesis holds, multiply its two
conclusions. If the hypothesis fails, $2^{20}qK>64r^3$ already.

## 4. Two constructions

Both constructions encode $n$ bits by a linear map over the field with two
elements. A middle gate is the XOR of a specified subset of the inputs. Call it
a column, with a one at every input it reads. On input $S$ the column gives one
exactly when the intersection with $S$ has odd size.

**Theorem 5.** Let $g\ge2$ and $d\ge1$ be integers with $2\le n\le g^d$. There
are exact XOR encoders of length $32(n+1)$ with the two pairs of maximum degrees
below. Every nonzero message gives a word of relative weight in $[1/4,3/4]$.

| Construction        | Wires from any input | Wires into any output |
| ------------------- | -------------------- | --------------------- |
| A, hashing          | $32d(d+1)$           | $32768(d+1)g^2$       |
| B, independent bits | $128d(d+1)g^2$       | $16(d+1)$             |

The factor $g^2$ can go on either side. We use that freedom to meet both budgets
simultaneously.

### 4.1 Combining scales

For $j=0,\ldots,d$ take $u=g^j$. At this scale, a detector is a list of columns
such that every $S$ with $u\le |S|\le gu$ gives a one on at least a fraction
$1/k$ of the columns. The same $k$ works at all scales within each construction.
Suppose each input is used in at most $a$ columns per scale.

One draw chooses a uniform scale, then a uniform column at that scale. For any
nonempty $S$ the chance of a one is at least $1/W$ where $W=(d+1)k$. Indeed
$j=\lfloor\log_g |S|\rfloor$ is available. To build one output, make $2W$
independent draws. Keep each with an independent fair coin and XOR the kept
columns. Repeated wires cancel in pairs.

If any drawn column gives one, the output is a fair bit on $S$. The chance that
none does is at most $(1-1/W)^{2W}\le1/4$, by applying the binomial inequality
in each group of $W$ draws. Each specified value of this output has probability
at most $5/8$.

Sample $32(n+1)$ outputs independently. For a fixed $S$ and specified bit, write
$X$ for the number equal to that bit. Independence gives
$\mathbb E 2^X\le(13/8)^{32(n+1)}$. The chance that $X\ge24(n+1)$ is less than
$2^{-(n+1)}$, since

$$
                         2\cdot 13^{32}<8^{32}2^{24}.
$$

A union bound over nonempty $S$ and both bits gives the required weights.
Linearity gives the same distance bound for every pair. Each input has degree at
most $(d+1)a$ and each output at most $2(d+1)k$.

### 4.2 A common counting rule

A detector has to work simultaneously for all relevant $S$. If each nonempty set
of size $s$ fails with probability at most $n^{-4s}$, the probability of any
such failure is at most

$$
               \sum_{s=1}^n n^s n^{-4s}\le n\cdot n^{-3}=n^{-2}.
$$

In construction B we also allow failure probability at most $n^{-3}$ per input
for its degree bound. Since $2/n^2<1$, a detector exists at each scale. We
choose these detectors separately.

### 4.3 Construction A

At scale $u$ choose $32d$ independent random maps from the inputs to
$m=4096g^2 u$ bins. A map supplies one column per bin, recording its preimage.
Every input uses exactly one wire per map.

Fix $S$ with $s=|S|\in[u,gu]$. Call a map bad if fewer than $s/2$ bins receive
an odd number of elements of $S$. If it occupies $v$ bins and $o$ are odd, then
$s\ge 2v-o$. A bad map therefore occupies fewer than $3s/4$ bins.

Keep one representative of each occupied bin. There are at least
$c=\lceil s/4\rceil$ other elements of $S$. We can designate $c$ of them in at
most $2^s$ ways. After the map has been specified elsewhere, each designated
element can go to at most $s$ bins. Thus the probability $p$ of a bad map
satisfies

$$
     p\le 2^s(s/m)^c,\qquad
     p^4\le (16s/m)^s\le (256g)^{-s}.
$$

The chance of at least $16d$ bad maps is bounded by

$$
      2^{32d}p^{16d}\le2^{32d}(256g)^{-4ds}
           \le g^{-4ds}\le n^{-4s}.
$$

By §4.2 we can choose the maps so that at least half are good for every relevant
$S$. The fraction of odd columns is at least $s/(4m)\ge1/(16384g^2)$. Use §4.1
with $a=32d$ and $k=16384g^2$.

### 4.4 Construction B

Here $m=64dg^2u$. Make each entry in the $n$ by $m$ array independently one with
probability $1/(2u)$.

Fix $S$ as before. Write $Z$ for the parity of a column on $S$. Multiplying the
expectations of the independent signs gives

$$
      \mathbb E(-1)^Z=(1-1/u)^s\le1/2 .
$$

For $u=1$ the expectation is zero. Otherwise $(1+1/(u-1))^u\ge 1+u/(u-1)\ge2$.
Thus the chance of an even column is at most $3/4$.

Set $h=dg^2u$. If $X$ is the number of even columns, then
$\mathbb E 2^X\le (7/4)^{64h}$. Hence

$$
  \Pr[X\ge56h]\le (7/4)^{64h}2^{-56h}
        \le 2^{-4h}\le n^{-4s}.
$$

The middle inequality uses $2^4 7^{64}\le4^{64}2^{56}$, and
$s\log n\le gu\,d\log g\le h$ proves the last one.

For a fixed input let $Y'$ count its wires at this scale. Write $c=64dg^2$. The
same calculation at a different threshold gives

$$
 \mathbb E 2^{Y'}=(1+1/(2u))^{cu}\le2^c,\qquad
 \Pr[Y'\ge 2c]\le2^{-c}\le n^{-3}.
$$

For the expectation, $(1-1/(2u))^u\ge 1/2$ and the product of the two
opposite-sign powers is at most one. By §4.2 we get a detector with at least one
eighth of the columns odd on every relevant support and at most $128dg^2$ wires
per input. Use §4.1 with $a=128dg^2$ and $k=8$. This proves Theorem 5. $\square$

### 4.5 Matching the two budgets

Suppose $n\le g^{32768t}$ with $t,g$ from Theorem 1. Set $d=32768t$.

- If $q<4t^2$, equation (5) gives $g^2t\le16K$. Construction A costs $32d(d+1)$
  at an input and $32768(d+1)g^2$ at an output.
- Otherwise $K<2t$, so (5) gives $g^2t^2\le8q$. Construction B costs
  $128d(d+1)g^2$ at an input and $16(d+1)$ at an output.

In both cases substitute $d+1\le32769t$, $t^2\le q$ and $t\le K$. The costs are
at most $2^{41}q$ and $2^{41}K$ respectively. This proves Theorem 1. $\square$

For the scale claim of §1.2, if $\log n\le A t\log(2+qK/t^3)$, one may use
$d=\max(1,\lceil3A\rceil)t$ in the same calculation.

## 5. Optimizing one or both layers

For $K=O(L)$, take $r=\lfloor L/32\rfloor$ in (6). It gives $qK=\Omega(L^3)$ and
hence $q=\Omega(L^2)$. For the matching pair take $g=2$ and $d=\lceil L\rceil$
in Theorem 5.

For the other two claims we can suppose $q,K\le L^2$. A larger budget already
gives the required sum bound, and a larger $K$ gives the claimed power lower
bound. Then $g\le 2L^2$ and Theorem 1 yields

$$
            t\ge\frac{L}{32768\log g}
              =\Omega(L/\log L).
$$

Since $t^2\le q$, this gives the lower bound on the sum.

Now suppose $q\le A(L/\log L)^2$ for a fixed $A>0$. Since $t\le\sqrt q$, Theorem
1 forces

$$
              \log g\ge\frac{\log L}{32768\sqrt A}.
$$

By (5) this gives

$$
         K\ge \frac{g^2t^3}{4q}
           =\Omega_A\left(\frac{L^{1+2/(32768\sqrt A)}}{\log L}\right).
$$

This proves the second line of the table, for example with
$\epsilon=\min\{1/2,1/(32768\sqrt A)\}$.

Conversely, for fixed $\eta>0$, use $g=\max(2,\lceil L^{\eta/2}\rceil)$ and
$d=\lceil L/\log g\rceil$ in construction A. It gives the asserted upper bounds.
Taking $\eta=1/2$ finishes the matching sum bound. When $D=\Theta(n)$,
multiplying the sum by $n$ recovers the known order of the total number of
wires.

## 6. What this says about sparse parity answers

Suppose a list of $n$ questions has address sets $v_i$ of size at most $q$. Each
possible table marks at most $K$ addresses. Write the answers from one such
table $A_j$ as a column

$$
                       X_{ij}=|v_i\cap A_j|\pmod 2.
$$

An input-dependent known flip can be subtracted first. Call a nonempty multiset
of columns balanced if, on every nonempty set of rows, the fraction of columns
of odd parity lies between $1/4$ and $3/4$.

The multiset gives a code. First compute the XOR of all message bits incident to
each address. Then output the XOR of these cells over each $A_j$. On message
$S$, this gives the parity of column $j$ on rows $S$. Balance gives relative
distance at least $1/4$. Conversely every XOR code of Theorem 5 gives these
tables, taking $A_j$ to be the wires of output $j$.

Consequently, if $n>g^{32768t}$ using the budgets of Theorem 1, every balanced
multiset contains a sheet impossible on the given address sets. On the other
side of this threshold, there are address sets and a balanced multiset of
$32(n+1)$ feasible sheets after increasing the two budgets by the absolute
factors of Theorem 1.

The quantifiers matter. The obstruction permits us to choose the multiset along
with the address sets. It need not defeat a particular specified multiset. Also,
forcing an impossible sheet leaves an algorithmic problem. The counting argument
finds a collision among many sparse messages by pigeonhole. It gives no
polynomial-time procedure to locate such a collision. The
[sparse parity algorithm](../comparability/sparse_parity.md) finds inexpensive
equations constructively in its stated range. An unrestricted SAT algorithm has
no obligation to work through these tables. The two-layer lower bound leaves P
versus NP open.

## 7. Checks

The [Lean project](../knowing/lean/README.md) uses the namespace
`Knowing.Encoder`. The main statements are finite. The logarithmic
reformulation, comparisons with the literature and asymptotic consequences in §5
are paper arguments.

- [BooleanEncoder](../knowing/lean/Knowing/BooleanEncoder.lean) proves
  `boolean_lower`.
  [AdaptiveEncoder](../knowing/lean/Knowing/AdaptiveEncoder.lean) proves
  `adaptive_lower`, including a separate finite seed type.
  [ReadCertificates](../knowing/lean/Knowing/ReadCertificates.lean) proves (1)
  under the common-conflict hypothesis.
- [WireWindow](../knowing/lean/Knowing/WireWindow.lean) and
  [DepthTwoBound](../knowing/lean/Knowing/DepthTwoBound.lean) prove (2) and (3).
  [SparseMessage](../knowing/lean/Knowing/SparseMessage.lean),
  [CheapCollision](../knowing/lean/Knowing/CheapCollision.lean) and
  [VariableReads](../knowing/lean/Knowing/VariableReads.lean) give the sparse
  count and the translated collision.
- [ShortInputs](../knowing/lean/Knowing/ShortInputs.lean) and
  [ShortOutputs](../knowing/lean/Knowing/ShortOutputs.lean) prove Theorem 5.
  [RangeDetectors](../knowing/lean/Knowing/RangeDetectors.lean) samples the
  different list sizes exactly, using extra copies of each column at the smaller
  scales. [XorEncoder](../knowing/lean/Knowing/XorEncoder.lean) verifies both
  the computed parities and the distance.
- [LayerProfile](../knowing/lean/Knowing/LayerProfile.lean) selects integer
  parameters satisfying (5).
  [XorReplacement](../knowing/lean/Knowing/XorReplacement.lean) proves
  `threshold` under (5), `Necessary.product` for (6), and the full
  `replace_adaptive` and `replace_boolean` implications.
  [KnowingAudit](../knowing/lean/KnowingAudit.lean) states the replacement with
  both degree bounds and the quantifiers on the new circuit expanded.

The [finite program](../knowing/experiments/check_two_layers.py) independently
checks 24,025 pairs of budgets, including values on either side of powers of
two. In a randomized three-bit example it verifies the common read on 7,136
pairs of runs with different replies, and the charge for all 704 allocations of
changed cells between the two sides. It enumerates the 8,192 translations in
§2.4. Of those, 7,398 avoid the expensive branch for every weight-two offset.

Finally, using smaller parameters than the general existence proof, the program
builds two examples and checks all $4096$ messages of each. It compares the two
successive XOR layers to the expanded matrix. The weight range omits the zero
message.

| Example          | Maximum input degree | Maximum output degree | Weight out of 416 |
| ---------------- | -------------------- | --------------------- | ----------------- |
| Hashing          | 60                   | 167                   | 170 to 244        |
| Independent bits | 166                  | 50                    | 171 to 248        |
