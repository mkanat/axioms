# Quadratic Simulation of Sparse Quantum Queries

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A quantum algorithm makes $T$ queries to a large table. Each row is empty or
contains a single 1 in a uniformly random column. A classical algorithm must
estimate the quantum algorithm's acceptance probability on this particular
table. Nobody tells it which rows are empty.

Aaronson, Ingram and Kretschmer gave a classical simulation with a fifth power
of $T$ and asked whether the exponent could be lowered. We obtain the optimal
exponent two. We also determine the cost of accuracy and confidence up to
constant factors in the sparse, high-confidence regime. For additive error
$\epsilon$, put $B=T^2/\epsilon$ and let $N$ be the number of columns. The
worst-case number of classical queries at failure probability $\delta$ is

$$
\Theta\left(B\,\frac{\log(1/\delta)}{\log(N/B)}\right)
$$

for $N\ge256B$, $0<\epsilon\le1/128$ and $0<\delta\le B/(64N)$. For a classical
description of the final state to Euclidean error $\epsilon$, the same result
holds with $B=T^2/\epsilon^2$. The upper bounds are deterministic. The lower
bounds allow randomization and hold with every row occupied.

The simulator tracks cumulative query probabilities. To estimate one acceptance
probability, it also runs a circuit backwards and corrects earlier omissions
using entries learned later. This recovers an entire power of the accuracy
parameter.

## 1. What is being simulated?

Let $x$ be an $M$ by $N$ table of bits. For any fixed $z\in\{0,1\}^M$, write
$D_{z,N}$ for the following distribution. Row $i$ is zero if $z_i=0$. Otherwise
its only 1 occurs at a uniformly random column. All choices of columns are
independent. We call a 1 a **mark**.

Fix a quantum query algorithm $Q$. Its probability of answering yes on $x$ is
$p(x)$. A classical query asks for one bit $x_{ij}$. We count all queries on
each run. Both sides can do unlimited computation between queries.

The order of choices is important. The simulator knows $Q,M,N$ and its accuracy
and confidence targets. **One simulator must work for every mask $z$.** We
require

$$
\Pr_{x\sim D_{z,N}}\big[|\widehat p(x)-p(x)|\ge\epsilon\big]\le\delta
\quad\text{for every }z.
$$

The target is the probability on the realized table, even for a table on which
$Q$ is unusually successful. The simulator outputs a number. It can clip its
estimate to $[0,1]$. For a randomized simulator the probability also includes
its coins.

There is a second task. Given a unitary query algorithm with pure final state
$\psi(x)$ before measurement, return a classical description of a vector within
Euclidean distance strictly less than $\epsilon$ of $\psi(x)$. We use the phase
convention of the given circuit. The lower bound also holds if the estimate may
be aligned by a global phase. The description and its computation can be very
large.

### 1.1. The earlier question

In
[_The Acrobatics of BQP_, Theorem 54](https://arxiv.org/pdf/2111.10409#page=46),
Aaronson, Ingram and Kretschmer obtained a deterministic bound of

$$
O\left(\frac{T^5}{\epsilon^4}\log\frac{T}{\delta}\right)
\qquad\text{for }\epsilon\ge\frac{16T}{\sqrt N}.
$$

[After Theorem 12](https://arxiv.org/pdf/2111.10409#page=13) they explicitly
asked about the fifth power, observing that Grover search forces at least a
square. Theorem 1 below gives a quadratic bound throughout their range for
$0<\epsilon\le1$, and extends it to smaller $N$ for probability estimation.
Theorem 2 proves sharpness. For example, at fixed small $\epsilon$, fixed
$N/B\ge256$ and a sufficiently small **constant** $\delta$, the cost is
$\Theta(T^2)$.

The related [Aaronson–Ambainis conjecture](https://arxiv.org/abs/0911.0996)
concerns influential variables of bounded low-degree polynomials.
[Turturean's proof](https://arxiv.org/abs/2611.09773) gives a polynomial
simulation on most inputs under the uniform distribution. See also
[Blanc, Docter, Strassle and Tan](https://arxiv.org/abs/2611.11626) and the
[distributional variants studied by Girish, Mittal, Nehoran and Raz](https://arxiv.org/abs/2609.35327).
Here the entries in a row can be mutually exclusive, the mask is adversarial,
and we seek sharp query counts even on a small exceptional fraction of the
inputs. The proof below uses the sparsity directly.

The question arose in studying [sparse oracles](sparse_oracles.md) as a test of
proof techniques for complexity separations. The result concerns black-box
queries. It gives no polynomial running time for the simulation and no class
separation or independence theorem.

## 2. Results

Take integers $T,N\ge1$ and $0<\epsilon\le1$. It is useful to use one set of
parameters for the two tasks.

| Output                 | $b$          | $B=T^2/b$        |
| ---------------------- | ------------ | ---------------- |
| Acceptance probability | $\epsilon$   | $T^2/\epsilon$   |
| Final state            | $\epsilon^2$ | $T^2/\epsilon^2$ |

Write $R=N/B$. In particular, $R$ is a ratio of the row length to a query
budget. It is independent of the number of rows.

**Theorem 1 (upper bound).** For every integer $k\ge1$, every $M$ and every
$T$-query algorithm, there is a deterministic simulator using at most $24kB$
probes with failure probability at most

$$
\left(\frac{66}{R}\right)^k
$$

for every $z$. For the final state, $16kB$ probes suffice. With zero probes
there is a simulator with failure probability at most $24/R$.

**Theorem 2 (lower bound).** Suppose $0<\epsilon\le1/128$ and $R\ge256$. For
each task and integer $k\ge1$ there is a table height $M$ and a $T$-query
algorithm for which every classical simulator making at most $kB/16$ probes
fails with probability at least

$$
\left(\frac{1}{32R}\right)^k.
$$

This holds for randomized simulators, even if they know that every row has one
mark. One can take $M=2k\lfloor B/8\rfloor$.

**Corollary 3 (optimal cost).** Under the hypotheses of Theorem 2 and
$0<\delta\le1/(64R)$, the worst cost over heights and algorithms is

$$
\Theta\left(B\,\frac{\log(1/\delta)}{\log R}\right)
$$

for either deterministic or randomized simulation. The constants are absolute.

_Proof._ Use $k=\lceil\log(1/\delta)/\log(R/66)\rceil$ for the upper bound. For
the lower bound, choose the largest integer $k$ strictly below
$\log(1/\delta)/\log(32R)$. This ratio exceeds one, so $k$ is positive and at
least half the ratio. The strict choice makes the lower bound on failure exceed
$\delta$. Both denominators are within constant factors of $\log R$ for
$R\ge256$. $\square$

There are two qualifications worth emphasizing. The matching lower bound
concerns _high confidence_. At fixed $T,\epsilon,\delta$ and sufficiently large
$N$, zero probes are enough. Also, the lower bound uses a growing number of
rows. Every fixed table can be read in $MN$ probes.

For the partial Boolean functions in
[Corollary 55 of _The Acrobatics of BQP_](https://arxiv.org/pdf/2111.10409#page=47),
one may take $\epsilon=1/6$ and round the estimate at $1/2$. On every promised
input the correct answer has quantum probability at least $2/3$, so a successful
estimate gives the answer. In particular the deterministic depth is
$O(T^2\lceil\log(1/\delta)/\log(R/66)\rceil)$ for $R=N/(6T^2)\ge256$.

## 3. Choosing which bits to read

Use a controlled phase oracle $O_x$. On a basis vector addressing cell $j$ it
multiplies the amplitude by $(-1)^{x_j}$. It acts as the identity on a possible
inactive sector. Here $j$ stands for a row-column pair. Conjugating the answer
bit of a bit query by Hadamard gates gives this form in one query. We can keep
workspace, purify randomness, and defer measurements, with inactive queries for
branches that stop early.

At each oracle call the classical simulator has a vector, computed from the
transcript so far. Let $p_s(j)$ be its squared norm on the subspace addressing
$j$ at call $s$. Multiple coordinates addressing the same cell contribute to
this one number. We have $\sum_j p_s(j)\le1$. The simulator can compute the
entire list without further queries. The details of the vectors will be given in
§4.

Fix a cap $\tau>0$. Start with an empty transcript and all totals zero. At each
call do the following in order.

1. Add $p_s(j)$ to the cumulative total at every cell $j$.
2. Mark for reading every cell with total strictly greater than $\tau$. If at
   least half of a row is marked for reading by this rule, include the entire
   row. Read all included cells whose answers are still unknown.
3. Use the true phases on the cells read so far, and the identity on every
   remaining cell.

All totals are monotone. A cached bit is paid for just once. The simulator need
never consult $z$.

For the analysis, **charge** $p_s(j)$ to cell $j$ if it is still unread after
step 2. Write $y_j$ for the sum of charges to $j$. It is at most $\tau$ even if
a large increment just caused the cell to be read. A discovery freezes the
charges already made to that cell. Define the hidden mass by

$$
\lambda=\sum_{j:\,x_j=1} y_j.
$$

The sum ranges over all true marks, including those discovered later. A phase
used incorrectly in an early vector may still affect the answer after its
address has become known.

If the simulator uses $D$ vector calls, the total of all weights is at most $D$.
Each cell selected by its own total accounts for more than $\tau$ of that sum.
Finishing rows at most doubles the count. Thus the number of **classical
probes** is at most $2D/\tau$ on every input, and the sum of all charges is at
most $D$.

## 4. How much hidden mass can we afford?

The two tasks differ here. To estimate a state, we control a norm. To estimate a
probability, we can recover the terms that are linear in a state error.

### 4.1. A forward pass

Consider a circuit of $L$ calls. Absorb its free gates into a known initial
vector and gates $V_t$ following each call. Write $U_t=V_t O_x$, and let
$\psi_t=U_t\psi_{t-1}$ be the true state. For $t=1,\ldots,L$, apply §3 to
$v_{t-1}$, with $v_0=\psi_0$. If the phase operator available at that moment is
$O_t^f$, put

$$
v_t=V_t O_t^f v_{t-1},\qquad
d_t=U_t v_{t-1}-v_t,\qquad r_t=\psi_t-v_t.
$$

The error satisfies $r_0=0$ and $r_t=U_t r_{t-1}+d_t$. Only missing marks
contribute to $d_t$, and each flips a sign. If $\lambda_f$ denotes the charges
to true marks during these calls, then

$$
\sum_{t=1}^L\|d_t\|^2=4\lambda_f,\qquad
\max_{0\le t\le L}\|r_t\|
\le\sum_t\|d_t\|\le 2\sqrt{L\lambda_f}.
$$

This is the usual
[hybrid argument of Bennett, Bernstein, Brassard and Vazirani](https://arxiv.org/abs/quant-ph/9701001)
with the query weights taken on the simulated path.

For the state task, use $L=T$ and stop. With $\lambda=\lambda_f$,
$\lambda\le\epsilon^2/(8T)$ implies error at most $\epsilon/\sqrt2<\epsilon$.

### 4.2. Estimating a single amplitude

Let $w_L$ be a specified unit vector. The target is the real part of
$\langle w_L,\psi_L\rangle$. We take real inner products throughout, identifying
a complex vector with its list of real and imaginary parts. Unitary gates then
act by real orthogonal maps.

Walk backwards from $w_L$, keeping all the totals and the transcript from the
forward pass. For $t=L,\ldots,1$, set $\zeta_t=V_t^\dagger w_t$, apply the rule
of §3 to $\zeta_t$, and put

$$
w_{t-1}=O_t^b\zeta_t,\qquad
e_t=U_t^\dagger w_t-w_{t-1}.
$$

Here $O_t^b$ uses the current transcript. In general it differs from $O_t^f$.
Writing $\lambda_b$ for the charges to marks in the backward pass, we have
$\sum_t\|e_t\|\le2\sqrt{L\lambda_b}$. Now $\lambda=\lambda_f+\lambda_b$.

Let $O_*$ be the phase operator using everything read by the **end** of both
passes, with zero bits elsewhere. Return the following amplitude estimate.

$$
\widehat A=\langle w_L,v_L\rangle
+\sum_{t=1}^L
  \langle\zeta_t,(O_*-O_t^f)v_{t-1}\rangle.
$$

Every vector and every phase in this expression is available to the simulator.
The sum corrects for the marks that became known too late for the corresponding
forward call.

**Lemma 4.** $|\langle w_L,\psi_L\rangle-\widehat A|\le (2L+1)\lambda$.

_Proof._ Substituting the two error recurrences gives the exact identity

$$
\langle w_t,r_t\rangle-\langle w_{t-1},r_{t-1}\rangle
=\langle w_t,d_t\rangle+\langle e_t,r_{t-1}\rangle.
$$

Sum in $t$. The second terms contribute in absolute value at most

$$
4L\sqrt{\lambda_f\lambda_b}\le 2L\lambda.
$$

For the first terms, subtract the correction in $\widehat A$. What remains at
time $t$ is $\langle\zeta_t,(O_x-O_*)v_{t-1}\rangle$. Each contributing cell is
a true mark still unread at the end. In particular it was unread during **both**
corresponding calls. Its contribution in absolute value is at most

$$
2\sqrt{p_t^f(j)p_t^b(j)}\le p_t^f(j)+p_t^b(j),
$$

where the two weights come from $v_{t-1}$ and $\zeta_t$. Both were charged.
Summing over times and cells costs at most $\lambda$. This proves the lemma.
$\square$

### 4.3. From an amplitude to an acceptance probability

Let $\Pi$ project onto the accepting outcomes. Start with a unit vector $a$ and
run the circuit

$$
Q_x^\dagger(I-2\Pi)Q_x.
$$

The amplitude in direction $a$ is $1-2p(x)$. This circuit has $L=2T$ calls. Use
both passes of §4.2, taking $w_L=a$. Return $(1-\widehat A)/2$. The error is at
most $(2T+1/2)\lambda$. Thus $\lambda\le\epsilon/(3T)$ suffices. Counting both
passes, we used $D=4T$ vector calls.

The reversal inside the displayed circuit and the backward pass of §4.2 serve
different purposes. The circuit expresses the probability as one amplitude. The
backward pass estimates the effect of earlier omissions on that amplitude.

### 4.4. A case where the correction matters

Take $T=k=1$, $\epsilon=1/128$, $N=32768$ and $\tau=1/384$. Use two real
coordinates with initial vector

$$
(s,u)=(16383,256)/16385.
$$

One query flips the sign of the second coordinate if a particular cell contains
a mark. Accept on projection onto $(1,-1)/\sqrt2$. The intervening reflection in
§4.3 swaps the two coordinates.

Suppose the mark is present. Since $u^2<\tau$, the first simulated call misses
it. The swap gives $(u,s)$. Now $s^2>\tau$, so the second call discovers the
mark and returns $(u,-s)$. The inner product with the initial vector is zero.
Using just that inner product would give $1/2$, whereas the true probability is
$1/2+su$. The error is almost twice the tolerance.

The backward vector at the first phase is $(-u,s)$. The correction to the
amplitude is $-2su$, giving the exact probability with no additional probes.

## 5. The adaptive probability estimate

We give the argument for the entire sequence of $D$ calls at once. The choice of
the next weights can be any deterministic function of the transcript.

**Lemma 5.** If each cell is charged at most $\tau$, and the total charge on
every path is at most $D$, the rule of §3 gives, for $a>0$ and integers $k\ge1$,

$$
\Pr[\lambda\ge k\tau]\le
\frac{\exp(2aD/(N\tau))}{(1+a)^k}.
$$

_Proof._ Fix an arbitrary mask. At any particular transcript the possible tables
form a Cartesian product of sets of possible row marks. This remains true under
adaptive queries. If all the answers along a path are fixed, determinism forces
the same queries along it. Conditioning therefore leaves each row uniform on its
remaining possibilities and the rows independent.

A cell about to receive a positive charge has conditional probability at most
$2/N$ of containing a mark. Indeed, an empty row or a row in which the mark has
already been found gives probability zero. Otherwise fewer than half the cells
have been examined in the row.

Consider the product over true marks, with $y_j$ evaluated so far,

$$
F=\prod_{j:\,x_j=1}(1+a y_j/\tau).
$$

Initially $F=1$. Regard a batch of charges as single-cell increments. Increasing
$y_j$ by $\Delta$ increases the conditional expected factor for that row by at
most $2a\Delta/(N\tau)$. Its previous conditional expectation was at least one.
By conditional independence, the ratio of the two conditional expectations of
$F$ is at most $\exp(2a\Delta/(N\tau))$.

At a probe the actual product is unchanged. The average of its conditional
expectations in the children equals its conditional expectation at the parent.
Thus, if $d$ is the cumulative charge so far, the conditional expectation of $F$
multiplied by $\exp(-2ad/(N\tau))$ has nonincreasing expectation. The tree is
finite and $d\le D$ on each path. Consequently
$\mathbb E F_{\mathrm{end}}\le\exp(2aD/(N\tau))$. A bound on the _expected_
charge alone would not justify this step.

For $0\le u\le1$, concavity of the logarithm gives $1+au\ge(1+a)^u$. Hence
$F_{\mathrm{end}}\ge(1+a)^{\lambda/\tau}$. Apply Markov's inequality. $\square$

### 5.1. Choosing the cap

Use these settings.

| Task        | Calls $D$ | Cap $\tau$         | $D/\tau$ |
| ----------- | --------- | ------------------ | -------- |
| Probability | $4T$      | $\epsilon/(3Tk)$   | $12kB$   |
| State       | $T$       | $\epsilon^2/(8Tk)$ | $8kB$    |

Section 3 bounds the probe count by twice the last column. By §4 failure
requires $\lambda>k\tau$. Set $a=R/24$ in Lemma 5. The exponent in the numerator
is at most $k$, giving

$$
\Pr[\text{failure}]\le
\left(\frac{24e}{R}\right)^k\le\left(\frac{66}{R}\right)^k.
$$

To see the zero-probe claim, run the same vector calculations using only zero
bits. All weights are then fixed independently of the table. The expected hidden
mass is at most $D/N$. Applying Markov's inequality at the sufficient mass
thresholds of §4 gives bounds $12/R$ and $8/R$, respectively. This proves
Theorem 1. $\square$

## 6. Matching lower bounds

We use the same example for both tasks. Let $m=\lfloor B/8\rfloor$ and $M=2km$.
Thus $m\ge16$ and $B/16\le m\le B/8$. Every row contains a mark. The quantum
algorithm uses only the first column. The classical simulator may query
anything, including the rest of a row to learn where its mark lies.

### 6.1. Two separated outputs

Start in a uniform superposition over the $M$ rows. Make $T-1$
[Grover iterations](https://arxiv.org/abs/quant-ph/9605043), each consisting of
a phase flip on first-column hits followed by reflection about the uniform
vector. Use the last query to write the first-column bit of the chosen row into
an answer register. Accept on 1.

With zero hits the probability is zero. With exactly $k$ hits we claim that it
is at least $4b$. Here are details including the case $T=1$.

The hit fraction $\rho=k/M=1/(2m)$ satisfies

$$
\frac{4b}{T^2}\le\rho\le\frac{8b}{T^2}\le\frac1{16T^2}.
$$

Multiply amplitudes by $\sqrt M$ and write $A_j,C_j$ for the values on hit and
ordinary rows after $j$ iterations. Initially both are one. After flipping the
sign, the mean value is $v_j=C_j-\rho(A_j+C_j)$. Reflection therefore gives

$$
A_{j+1}=A_j+2v_j,\qquad
C_{j+1}=C_j-2\rho(A_j+C_j).
$$

For $0\le j\le T-1$, induction gives

$$
j+1\le A_j\le2j+1,\qquad
1-2\rho j(j+1)\le C_j\le1.
$$

Indeed the estimates imply $0\le A_j+C_j\le2(j+1)$ and
$1/2\le1-2\rho(j+1)^2\le v_j\le1$ at each required step. Substitute in the two
updates. Thus the probability after the last query is $\rho A_{T-1}^2\ge4b$.

For the probability task the two answers differ by at least $4\epsilon$. For the
state task the answer-1 projection has norm zero in the first case and at least
$2\epsilon$ in the second. Projection is a contraction. No single output can
succeed in both cases, even with the freedom to choose a phase for a state
estimate.

### 6.2. Counting indistinguishable tables

Fix the coins of a classical simulator using at most $km=M/2$ probes. There are
$(N-1)^M$ tables with no first-column hit. Call these the old tables. Take any
old table on which the simulator succeeds. At least $km$ rows were never probed.
Choose $k$ disjoint groups of $m$ such rows, using a fixed rule on the
transcript.

From each group choose one row and move its mark to the first column. This
produces $m^k$ different tables from the chosen old table. On each new table the
entire transcript is unchanged, by induction over the probes. Yet the correct
outputs are separated by §6.1, so all these new tables are failures.

Each new table identifies exactly which $k$ rows were changed. In reconstructing
a possible old table there are at most $(N-1)^k$ choices for their original
marks. This bound allows the group selection to depend arbitrarily on the old
table. Old failures and new failures are disjoint. Since $m\le N-1$, the total
number of failures is at least

$$
(N-1)^M\left(\frac{m}{N-1}\right)^k.
$$

Divide by $N^M$. Bernoulli's inequality gives $(1-1/N)^{2m}\ge1-2m/N\ge1/2$, and
$m/(N-1)\ge1/(16R)$. The resulting failure probability is at least
$(1/(32R))^k$. This holds with the same bound for every fixing of the coins and
hence after averaging. Since $km\ge kB/16$, Theorem 2 follows. $\square$

### 6.3. Why a sparsity condition appears

There is also a boundary on the _existence_ of a deterministic bound independent
of $M$. Keep $0<\epsilon\le1/128$. If $N\le B/16$, for arbitrarily large even
$M$ a deterministic simulator can require more than $M/2$ probes for any
$\delta<1$.

In fact $m\ge N$. Search the $MN$ table positions, padded to $mM$ positions with
known zeros, using the circuit of §6.1. Compare the empty mask with a mask
having exactly $M/2$ occupied rows. The latter has hit fraction $1/(2m)$
regardless of the locations of its marks.

On the empty table the deterministic simulator must succeed. If it makes at most
$M/2$ probes there, choose the occupied rows to avoid every row it touches.
Every table under the new mask gives the same transcript, and §6.1 forces
failure on all of them. This argument uses the requirement of a common simulator
for all masks. The constant gap between this obstruction and the sufficient
sparsity in Theorem 1 remains.

## 7. Verification and scope

### 7.1. Machine-checked statements

The [Lean development](../knowing/lean/README.md#sparse-quantum-queries) uses
finite real coordinate spaces. The free gates are equipped with their adjoints
and the inner-product and norm laws used in the proofs. Several coordinates can
have the same address, and a coordinate can have no address. The two main upper
bounds are
[`simulate_probability`](../knowing/lean/Knowing/SimulateProbability.lean) and
[`simulate_state`](../knowing/lean/Knowing/SimulateState.lean).

The definition `Simulates` quantifies over a schedule and an output map before
it quantifies over masks. [`Online`](../knowing/lean/Knowing/OnlineWeights.lean)
requires agreement of the next weights whenever the observations so far agree.
The output must agree whenever all the observations agree. These conditions
specify a deterministic query strategy on finite inputs. At any history one can
use any compatible completion to determine the next weights and, eventually, the
output. The development also constructs the schedule from the circuit, proves
the [amplitude estimate](../knowing/lean/Knowing/CorrectedSweep.lean) and
verifies the
[reflection identity](../knowing/lean/Knowing/SparseProbability.lean).

The [two lower bounds](../knowing/lean/Knowing/SparseLower.lean) use $j=T-1$ and
a column type with one distinguished element in addition to the ordinary
columns. [`Reads`](../knowing/lean/Knowing/SparsePrediction.lean) requires that
each input have a set of at most the allowed number of bits fixing the output on
that input. Every deterministic query algorithm has this property, by taking its
transcript. Thus the lower bound actually allows a separate certificate of the
output for each table, without requiring an efficient way to find it. The
[search circuit](../knowing/lean/Knowing/RowSearchCircuit.lean) includes the
last verification query.

The finite formalization covers the main positive-probe bounds and averaging
over finitely many coin choices. The translations of standard quantum models
into the real phase convention, arbitrary mixtures, the zero-probe observation,
the logarithmic corollary and §6.3 are paper arguments. As usual in query
complexity we may specify arbitrary leaf labels on a finite tree. We make no
cost claim for exact real arithmetic or for producing the description of this
tree.

### 7.2. Small instances

The [reference implementation](../knowing/experiments/sparse_quantum.py) uses
rational reflections and a single-bit interface. The
[tests](../knowing/experiments/check_sparse_quantum.py) reproduce §4.4, then try
every mask and placement on a two-by-five table for 16 circuits and four caps.
These small cases exercise the inequalities at intermediate steps, even where
the final probability bound would be vacuous.

Of 2,304 cases, the correction changes the numerical estimate in 902. In 510 the
backward pass discovers at least one new mark. The tests also check 96 search
probabilities and 1,024 adaptive changes of a table in the lower-bound argument,
all with exact arithmetic. Run from the repository root with

```
python3 -m complexity.knowing.experiments.check_sparse_quantum
```
