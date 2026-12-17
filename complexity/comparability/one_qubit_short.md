# When Any Improvement Requires One More Qubit

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

At each input length someone chooses a subset of the bit positions and a flip
bit. Given a string, compute the parity of the bits in the subset, then apply
the flip. You may have a hint about the choice, the same hint for all strings of
that length.

There is a computable choice of these questions for which $n$ qubits suffice to
answer every $n$-bit input with success probability $(1+1/\sqrt 2)/2$. No
polynomial-time quantum algorithm with $n$ qubits of advice can improve this by
**any strictly positive amount** on all sufficiently large lengths. This holds
even for average success on uniform inputs, even with mixed advice, and even
when both the algorithm and the advice can change. One extra classical bit in
the register gives perfect accuracy.

We obtain the same sharp threshold at **two-thirds success** with $n-3$ advice
qubits. Here the decoder uses a specified fixed algebraic gate. One extra qubit
suffices for a strict improvement. With the original number of **classical**
bits, even a distribution over hints and a quantum decoder can be held to at
most $47/72$ average success at infinitely many lengths.

The lower bounds use two traces of a matrix Fourier coefficient. The two-thirds
construction uses 72 affine functions of six bits, encoded in three qubits. We
give the whole table and a Lean proof of the exact optimum.

## 1. What is being amplified?

Suppose a computation succeeds with probability $2/3$. Run it several times and
take a majority. What happens if the computation takes a quantum state as
advice? You only get one copy. Could a different encoding and a completely
different algorithm do even a little better in the same space?

[Hung and Lin, §1.2](https://arxiv.org/pdf/2610.03377#page=3) ask whether
arbitrarily small improvements can require additional quantum advice. Their
separation allows a vanishing gap, of order at most $\sqrt{(\log m)/m}$ at
constant error, for general growing polynomially bounded advice lengths $m$. It
even allows randomized classical advice on the easier side. We answer the
arbitrarily-small-improvement question at two fixed error rates. Our decoders
use quantum advice. At the second rate we prove a gap against classical advice
of the same length.

We use [their Definition 2.6(b)](https://arxiv.org/pdf/2610.03377#page=6). A
classical generator on $1^n$ and the binary representation of $m=m(n)$ prints a
quantum circuit. It receives the $n$ input bits, an $m$-qubit register in a
state $\rho_n$ and clean workspace. The register has fixed size. Its contents
may depend on the length, with no bound on the cost of preparing them. A
designated bit is measured. Both the generation time and the circuit size are
polynomial in $n$. Write $\mathrm{BQP}_e/qm$ for the languages decided with
error at most $e(n)$ on every input in this model.

Use a fixed finite gate set containing Hadamard, $T$, NOT and Toffoli. For the
two-thirds decoder include also the real one-qubit gate $$
 R = \frac1{\sqrt3}
 \begin{pmatrix}\sqrt2&1\\1&-\sqrt2\end{pmatrix}.
$$ This is the only extra gate we use. The lower bounds work for arbitrary
binary measurements on the advice. We specify the gate set on the upper side
because an arbitrarily accurate approximation can still miss an exact threshold.

**Theorem 1.** In each row suppose the length condition holds eventually. There
is a single language $L$ of affine functions, one per length, with the following
properties. Here $p$ denotes success probability.

| Advice length   | $p$ with $m$ qubits | Guaranteed success with $m+1$ qubits | Bits for exact classical decoding |
| --------------- | ------------------- | ------------------------------------ | --------------------------------- |
| $1\le m\le n$   | $(1+1/\sqrt2)/2$    | $1$                                  | $m+1$                             |
| $3\le m\le n-3$ | $2/3$               | $(1+1/\sqrt8)/2$                     | $m+4$                             |

The decoder with $m$ qubits attains $p$ on **every input** at every sufficiently
large length. For each competing uniform polynomial-time decoder there are
infinitely many lengths where **every** $m$-qubit advice state gives average
success at most $p$. Consequently for every function $0<\delta(n)\le 1-p$,
however small, $$
 \mathrm{BQP}_{1-p-\delta}/qm \ \subsetneq\ \mathrm{BQP}_{1-p}/qm .
$$ The same $L$ witnesses all these strict inclusions. No computability
assumption on $\delta$ is needed. If $m$ is computable, $L$ can be computable.
The second row can simultaneously satisfy the classical lower bound in the
abstract.

The finitely many exceptional lengths may use the constant-zero function. The
two rows give different languages. With $m=n$ or $m=n-3$ respectively, the
resulting language is outside ordinary $\mathrm{BQP}$. An advice-free algorithm
could be amplified by repetition and then ignore its advice. On the other hand
both languages are in $\mathrm P/\mathrm{poly}$, since writing down the
coefficients answers the question exactly. There is no oracle, promise or
assumption about P versus NP.

## 2. How to defeat a decoder

Write $\chi_a(x)=(-1)^{a\cdot x}$, with the dot product over $\mathbb F_2$. Bit
zero has sign $+1$. A slope $a$ and an offset bit $s$ specify the answer
$s\oplus a\cdot x$, with sign $(-1)^s\chi_a(x)$. All input averages here are
uniform.

Take any set $S$ of slopes and include both offsets for each slope. There are
$M=2|S|$ targets. Let $D$ be the dimension of the advice space. For $m$ qubits,
$D=2^m$.

**Lemma 2.** Every decoder has a target for which every advice state gives
average success at most $$
 \frac{1+\sqrt{D/M}}2 .
$$ Given the decoder, finding such a target requires only comparisons of second
and third moments.

**Proof.** With $x$ fixed, the circuit is an isometry $U_x$ from the advice
space into the workspace, followed by measurement of a bit. Let $Z$ place the
corresponding output signs on the diagonal. Then $A_x=U_x^\dagger Z U_x$ is
Hermitian and $A_x^2\preceq I$. Indeed $I-A_x^2$ is the Gram matrix of
$ZU_x-U_x A_x$. For a positive semidefinite matrix $\rho$ of trace one the
expected sign is $\operatorname{tr}(A_x\rho)$. The argument works for any
Hermitian contractions $A_x$.

Put $\Gamma_a=\mathbb E_x\,\chi_a(x) A_x$. For target $(a,s)$ the average
success is $$
 \frac{1+(-1)^s\operatorname{tr}(\Gamma_a\rho)}2.
$$ Summing over **all** slopes gives $$
 \sum_a \Gamma_a^2 = \mathbb E_x A_x^2 .
$$ Expand in ordered pairs $(x,y)$. The sum of the characters vanishes unless
$x=y$. This is ordinary Parseval applied to matrices. No commutativity
assumption on different inputs is needed. Taking traces and discarding the
nonnegative terms outside $S$ gives $$
 \sum_{a\in S}\operatorname{tr}(\Gamma_a^2)\le D.
$$

Set $b=\sqrt{D/M}$. Choose any $a\in S$ with
$\operatorname{tr}(\Gamma_a^2)\le 2b^2$. One eigenvalue above $b$ and another
below $-b$ would exceed this budget. Thus one of the two signs already has the
desired bound.

Here is a way to choose it without computing eigenvalues. Set $s=1$ if
$\operatorname{tr}(\Gamma_a^3)>0$ and $s=0$ otherwise. If an eigenvalue
$\lambda$ exceeds $b$, the sum of the squares of the others is strictly less
than $\lambda^2$. The sum of the absolute values of their cubes is then strictly
less than $\lambda^3$. This forces positive third moment. An eigenvalue below
$-b$ forces negative third moment by the same argument applied to $-\Gamma_a$.
Hence $(-1)^s\Gamma_a\preceq b I$, including when the third moment is zero. This
proves the bound for all $\rho$ at once. $\square$

For targets depending on only the first few coordinates, extend their slopes by
zeroes. A competitor may use all the input bits. The proof still bounds its
average over **all** of them. Likewise the advice can be entangled across the
full register, regardless of how the successful decoder chooses to organize its
qubits.

## 3. One qubit for two answers

Use all slopes on the first $m$ inputs, so $M=2^{m+1}=2D$. Write the question as
$$
 s\oplus a_0 x_0\oplus a'\cdot x'.
$$ The last $m-1$ qubits hold the ordinary string $a'$. The first qubit must
supply $s$ when $x_0=0$ and $s\oplus a_0$ when $x_0=1$. Use the familiar
[two-bit quantum random access code](https://arxiv.org/pdf/0810.2937#page=14).
With $X,Z$ the Pauli matrices, the advice state for this qubit is $$
 \frac12\left(I+\frac{(-1)^s Z+(-1)^{s\oplus a_0}X}{\sqrt 2}\right).
$$ It is a pure state because $X$ and $Z$ anticommute and square to $I$.
Measuring $Z$ or $X$, respectively, gives the requested bit with bias
$1/\sqrt 2$, where bias means twice the probability of success minus one. XOR
the ordinary parity $a'\cdot x'$ into the result. This attains Lemma 2 on every
input.

An unconditional Hadamard suffices for the choice of basis. Route the qubit
through one of two wires with a controlled swap, apply Hadamard on the
designated wire and select the desired output reversibly. All routing depends on
the input, which is classical. With one extra bit the advice can simply list
$s,a_0,a'$.

What requires proof here is that using **all** $m$ qubits in some other way
cannot improve the guarantee. Optimality of the one-qubit code alone would leave
that question open.

## 4. Three qubits and two-thirds success

To make the critical bias $1/3$, Lemma 2 suggests using $9D$ targets. With three
qubits this means 72 targets. We want the success to be exactly the same on
**each** input, so it will not suffice to optimize an average.

### 4.1 The questions

Number bits starting at zero, from least significant to most significant. Small
integers stand for bit vectors. Use $\oplus$ for vector addition. From six input
bits form $x\in\{1,3,5,7\}$ and $y\in\{0,\ldots,15\}$. The low bit of $x$ is
fixed to one. Its other two bits and all four bits of $y$ are free. Choose a
label $$
 0\le l\le 8,\qquad 0\le u\le 7 .
$$ The requested sign is $$
 \chi_l(y)\chi_u(x).
$$ The low bit of $u$ is the offset. The other two bits and $l$ give 36 distinct
slopes, each with both offsets. Let $\tau$ exchange bits one and two of a
three-bit word. We have $x\cdot\tau x=1$.

### 4.2 The advice

For $l=8$ store the computational basis state $|\tau u\rangle$. For $0\le l<8$
use the normalized state $$
 |\psi_{lu}\rangle = \frac1{\sqrt 8}
       \sum_{b=0}^7 i^{V_{lb}}\chi_u(b)|b\rangle,
$$ where $i^2=-1$ and the exponents are given by this table.

| $l$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | - | - | - | - | - | - | - | - |
| 0   | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1   | 0 | 1 | 0 | 3 | 0 | 1 | 2 | 1 |
| 2   | 0 | 0 | 1 | 1 | 0 | 2 | 3 | 1 |
| 3   | 0 | 3 | 3 | 0 | 2 | 3 | 1 | 0 |
| 4   | 0 | 2 | 2 | 2 | 1 | 1 | 3 | 1 |
| 5   | 0 | 1 | 0 | 1 | 1 | 0 | 3 | 2 |
| 6   | 0 | 0 | 3 | 1 | 1 | 1 | 2 | 0 |
| 7   | 0 | 1 | 3 | 0 | 3 | 0 | 2 | 3 |

For each fixed $l$ these are an orthonormal basis. The property we use to read
all nine bases is more specific. For each odd $x$ put $$
 d_{lx}(b)=i^{V_{l,b\oplus x}-V_{lb}},
 \qquad g_{xy}(b)=\sum_{l=0}^7\chi_l(y)d_{lx}(b).
$$ The eight vectors $d_{lx}$ for this $x$ are orthogonal, each of squared norm
eight. Also $g_{xy}(b)$ always has real and imaginary parts in $\{-2,2\}$.

Here is a short check of both facts. For the four possible $x$ define $z=L_x(l)$
by the following table.

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | - | - | - | - | - | - | - | - |
| 1   | 0 | 3 | 4 | 7 | 6 | 5 | 2 | 1 |
| 3   | 0 | 6 | 2 | 4 | 7 | 1 | 5 | 3 |
| 5   | 0 | 1 | 7 | 6 | 3 | 2 | 4 | 5 |
| 7   | 0 | 4 | 1 | 5 | 2 | 6 | 3 | 7 |

Each row is an invertible binary linear map. Subtracting the entries in the
phase table modulo four gives $$
 d_{lx}(b)=(-1)^{z_1z_2} i^{x\cdot z}\chi_z(b).
$$ Here $x\cdot z$ in the exponent of $i$ is the bit 0 or 1. Orthogonality
follows from the distinct characters. In the sum for $g$, after changing
variables to $z$, the factor $\chi_l(y)\chi_z(b)$ is another character of $z$.
Split by $x\cdot z=0,1$. In each half $z_0$ is affine in $z_1,z_2$. Thus each of
the real and imaginary parts is, up to a sign, $$
 \sum_{a,c\in\{0,1\}}(-1)^{ac+pa+qc}=2(-1)^{pq}
$$ for some bits $p,q$. The small quadratic term $z_1z_2$ is what gives the two
parts constant magnitude.

### 4.3 The measurement

Define a matrix by its action on each of the eight basis states, $$
 H_{xy}|b\rangle =
    \chi_8(y)\chi_{\tau x}(b)|b\rangle + g_{xy}(b)|b\oplus x\rangle .
$$ Each pair $b,b\oplus x$ has opposite diagonal signs, because
$x\cdot\tau x=1$. Its two off-diagonal entries are conjugates since
$d_{lx}(b\oplus x)=\overline{d_{lx}(b)}$. They have squared modulus eight. Each
two-dimensional block is Hermitian and squares to $9I$. Measure the sign
observable $H_{xy}/3$.

For $l=8$ only the diagonal contributes. It gives
$\chi_8(y)\chi_{\tau x}(\tau u)=\chi_8(y)\chi_u(x)$ before division by three.
For $l<8$ the diagonal averages to zero. The other contribution is $$
 \begin{aligned}
 \langle\psi_{lu}|H_{xy}|\psi_{lu}\rangle
 &= \frac{\chi_u(x)}8\sum_b \overline{d_{lx}(b)}\,g_{xy}(b)\\
 &= \chi_u(x)\chi_l(y).
 \end{aligned}
$$ Thus the expected sign after division by three is the requested sign times
$1/3$. This gives success $(1+1/3)/2=2/3$ in all 4,608 cases.

**Implementing it.** Permute each pair so its positive diagonal comes first. An
eighth-root phase on one basis vector of the pair removes the phase of the
off-diagonal entry. What remains on the two-dimensional block is $$
 \frac13\begin{pmatrix}1&\sqrt 8\\ \sqrt 8&-1\end{pmatrix}
 = R^\dagger ZR .
$$ The permutation and phases are tables of fixed size controlled by the six
input bits. Reversible Boolean logic with clean ancillas computes the
permutation, its inverse and the bits of the phase exponent. Applying powers of
$T$ to those bits and uncomputing them implements the phases. After routing the
pairs to a common final bit, apply $R$ and read that bit. All gate counts for
this six-bit part are constant.

### 4.4 More advice and longer inputs

With one extra bit supply the flag $[l=8]$. In that case read the stored basis
vector and answer exactly. Otherwise omit the diagonal from $H_{xy}$ and divide
by $\sqrt 8$. The resulting matrix again squares to $I$. The same inner product
now gives bias $1/\sqrt 8>1/3$. After removing the phase, the two-dimensional
measurement is just $X$, implemented with Hadamard. The two branches can use
reversible selection with the classical flag.

For $m=r+3$ include $r$ further input bits $z$ and $r$ advice bits $w$, and
multiply the requested sign by $\chi_w(z)$. Store $w$ as an ordinary basis
state. There are $72\cdot 2^r=9D$ labels, with both signs of each slope. The
bias is unchanged, so Lemma 2 proves optimality for every $r\ge0$. Extra input
coordinates can be ignored. The decoder computes one ordinary parity and one
fixed three-qubit measurement. The classical description $w,l,u$ uses
$r+4+3=m+4$ bits.

## 5. How far can classical advice get?

Give the decoder any distribution on $m$-bit strings. It receives one sample
before the input, independently of that input. The decoder can be quantum and
have its own private randomness. We place no time limit on it. There is no other
randomness shared with the advice preparer.

**Lemma 3.** For the second family in Theorem 1, every such decoder has a target
whose average success is at most $47/72$, for every choice of the advice
distribution.

**Proof.** Each fixed message specifies a response $h(x)\in[-1,1]$, the expected
output sign at $x$. Call a target sign $f$ covered if $\mathbb E fh>11/36$. A
message cannot cover both signs of the same slope. If it covers nine targets
$f_i$ of distinct slopes then $$
 \frac{11}4 < \mathbb E h\sum_{i=1}^9 f_i
 \le \mathbb E\left|\sum_{i=1}^9 f_i\right|.
$$ The right side is at most $11/4$, by the finite calculation below.
Consequently $D=2^m$ messages cover at most $8D$ of the $9D$ targets. Choose an
uncovered one. Every mixture also has correlation at most $11/36$, hence success
at most $(1+11/36)/2=47/72$. $\square$

**The finite calculation.** Multiply all nine signs by the first one. This
preserves the absolute sum and makes the first sign constant $+1$. Select a
basis of the remaining slopes and use its $j$ parities as uniform input
coordinates. Then $4\le j\le8$. Translating the input makes the $j$ basis signs
positive. It remains to choose $8-j$ distinct nonzero nonbasis vectors and their
signs. This gives $\binom{2^j-1-j}{8-j}2^{8-j}$ cases at rank $j$. The following
are the maxima over all 32,705 cases.

| Rank $j$                  | 4      | 5      | 6       | 7     | 8         |
| ------------------------- | ------ | ------ | ------- | ----- | --------- |
| Maximum mean absolute sum | $11/4$ | $21/8$ | $41/16$ | $5/2$ | $315/128$ |

Here is the full enumeration rule. The
[executable calculation](../knowing/experiments/check_affine_advice.py) uses
only integers and rational numbers.

```
for j from 4 to 8
    best = 0
    for each (8-j)-subset T of j-bit vectors with at least two ones
        for each assignment of signs e to T
            total = 0
            for each j-bit vector a
                v = 1 + j - 2 * number_of_ones(a)
                for t in T
                    v = v + e[t] * (-1)^(binary_dot(t,a))
                total = total + abs(v)
            best = max(best,total)
    report best / 2^j
```

The strict separation at $2/3$ also has a short proof independent of the
enumeration. Write $F=\sum_i f_i$ for nine distinct slopes. Orthogonality gives
$\mathbb E F^2=9$, hence $\mathbb E|F|\le3$. Equality requires $|F|=3$
everywhere. But then $\mathbb E[f_1\operatorname{sign}(F)]=1/3$, which is
impossible for an average of signs over a binary cube of size a power of two.
Thus even correlation $1/3$ cannot be attained simultaneously on nine targets by
a single message. The enumeration quantifies the gap.

## 6. One language, every proposed improvement

At each sufficiently large length we will choose a single label, fixing the
language on every string of that length. The cost of finding the label is
separate from the cost of decoding the advice.

List the polynomial-time generators with explicit polynomial clocks. Repeat each
infinitely often, for example by using the first coordinate of the inverse
Cantor pairing function on the length. Replace invalid or timed-out circuits
with a constant-output circuit. At length $n$ run the designated generator for
advice length $m(n)$. Use the first slope passing the second-moment test in
Lemma 2 and use its third moment to choose the offset. This fixes a target
before the competitor picks any advice state.

For the second row of Theorem 1, interleave tests of classical messages on a
separate subsequence, again repeating each generator infinitely often. Compute
the average correlations for all basis messages and use the first uncovered
label in Lemma 3. When the advice is classical the quantum circuit is fed a
basis message. Private randomness is already included in the expected output
sign.

On every designated length the competitor fails to exceed the stated average. No
advice sequence can avoid those lengths. On every length the decoder of §3 or §4
works for the chosen label. In particular the diagonalization never needs to
know the requested improvement $\delta$. This proves Theorem 1. $\square$

### 6.1 Effectivity

With our gates all entries lie in $\mathbb Q(i,\sqrt 2,\sqrt 3)$. If $m$ is
computable then the circuit, its matrix entries, the signed averages and the two
traces can be computed exactly. Order tests on the real subfield reduce to sign
tests and squaring after checking signs. Ties cause no problem. This is a finite
algorithm for the language, even though the competitor can use advice with
arbitrary real amplitudes.

One can use much less space than storing the matrices. For example, fix $m=n$ or
$m=n-3$ and let $h(n)\ge1$ be any nondecreasing unbounded integer function
computable in polynomial time on unary input. Cap the scheduled simulation at
$(n+2)^{h(n)}$ elementary steps. Each fixed clock eventually fits. Expand each
trace into sums over matrix indices, inputs and circuit paths, enumerating the
terms with counters. A circuit of size $T$ involves only $O(T+n)$ relevant
wires. Relabel used ancillas consecutively. Each path takes polynomial space in
$T+n$ to describe. Its amplitude is a product of $O(T)$ fixed gate entries. A
common denominator of bit length $O(T+n)$ suffices, since the trace powers are
at most three. There are at most $2^{O(T+n)}$ terms for fixed bounded-arity
gates, by branching only on the wires touched at each step. The fixed field
basis therefore also permits polynomial-space accumulation. This gives a
language in deterministic space $(n+2)^{O(h(n))}$.

For the bare existence assertion we can take **any countable list** of decoder
families, even with unbounded running times and different workspace dimensions.
Choose a bad label for the scheduled family at each length. Such a list need not
be effective and the resulting language need not be computable. The computable
example uses the clocked list above.

## 7. Relation to earlier work and verification

Quantum random access codes go back to
[Ambainis, Nayak, Ta-Shma and Vazirani](https://arxiv.org/abs/quant-ph/9804043).
[Nishimura and Yamakami, Theorem 5.1](https://arxiv.org/pdf/quant-ph/0305100#page=6)
already use a random access bound and diagonalization to compare advice lengths.
For matrix Fourier methods in quantum coding see
[Ben-Aroya, Regev and de Wolf](https://arxiv.org/abs/0705.3806). The one-qubit
encoding, Parseval's identity and countable diagonalization are standard
ingredients. The point here is the exact match between the number of affine
targets and achievable bias, including a three-qubit code attaining the bound at
the conventional error of one third. The third-moment rule makes the choice of a
hard offset effective at equality.

[Hung and Lin](https://arxiv.org/abs/2610.03377) treat a wider range of error
rates and advice lengths. Theorem 1 leaves open the corresponding sharp
thresholds for general parameters. In particular, the affine construction needs
enough input bits for its distinct slopes. Nothing here distinguishes
$\mathrm{BQP}/\mathrm{qpoly}$ from $\mathrm{BQP}/\mathrm{poly}$. The extra bits
in the last column of Theorem 1 are absorbed by either polynomial budget.

The [Lean project](../knowing/lean/README.md#exact-quantum-advice-thresholds)
checks both directions of the finite minimax theorems, the circuit-to-observable
reduction, the two trace tests and diagonalization over countable lists of
finite experiments. In particular it checks the three-qubit table with integer
arithmetic in the kernel, then interprets the results as probabilities over
complex density matrices. The
[separate tests](../knowing/experiments/check_affine_advice.py) repeat the
finite computations and perform the classical enumeration. The uniform circuit
implementations, the classical comparison, the enumeration of clocked generators
and the space bound are paper proofs.
