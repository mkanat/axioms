# How Much Can Random Errors Save on SAT and CLIQUE?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose a polynomial-time compressor can be wrong with probability $1/3$ on each
input. How much of a graph must it send to preserve the answer to CLIQUE? For
clique sizes $n^\alpha\le t=o(n)$ with fixed $\alpha>0$, the answer is **one bit
per possible edge in the worst case, and one third of a bit in expectation**, up
to lower-order terms. For 3-SAT the same two numbers apply per triple of
variables.

The lower bounds assume $\mathrm{NP}\not\subseteq\mathrm{coAM}$. They allow an
arbitrary language to interpret the message. On a large family of NO instances,
a message of nearly full length must be sent with probability at least
$1-\epsilon_0-\epsilon_1-o(1)$, where $\epsilon_0,\epsilon_1$ bound the errors
on NO and YES instances. This probability is sharp. The proof works for every
fixed clause width at least three and for uniform hypergraphs.

We use a clique to read several blocks of edge bits at once. The blocks have to
fit together inside the clique, yet a random choice of blocks must detect
changes made anywhere in the graph. We construct such a sample using a common
random center. A public-coin proof then certifies that a short message loses too
much information about at least one test, without evaluating the decoder.

## 1. What an error allowance buys

With probability $1/3$ send the graph, with probability $1/3$ say YES, and with
probability $1/3$ say NO. On every input the error is $1/3$. The expected cost
of sending the edges drops by a factor of three. The longest message still has
the entire graph.

Could we send half a graph on every run and keep the same error guarantee? We
will show that such a compressor would give a two-message public-coin proof of
unsatisfiability. A verifier could toss coins, show them to an unbounded prover,
receive one answer and check it in polynomial time.

### 1.1 Model and results

Write $M_h(m)=\binom mh$. All logarithms are binary. We consider two problems,
with $h$ fixed.

- **SAT.** A conjunction of clauses of width at most $h$ on $n$ named variables,
  $h\ge3$. We charge for $n$ and the explicit lists of signed literals. Put
  $m=n$.
- **CLIQUE.** A simple $h$-uniform hypergraph on $n$ vertices, $h\ge2$, given by
  its edge bits. We ask whether some $t$ vertices contain all their $h$-sets as
  edges. Put $m=n-t$. Fix any threshold $t=t(n)$ computable in time polynomial
  in $n$, with $\min(t,n-t)\ge n^\alpha$ eventually for some constant
  $\alpha>0$.

A compressor runs in polynomial time, including on its worst random tape, and
outputs a finite binary string. Every bit counts. A fixed language accepts or
rejects the string. The language need not be decidable. A **gap** of $c$ means
that the acceptance probability on every YES input exceeds that on every NO
input of the same size by at least $c$. Error at most $\epsilon_0$ on each NO
and at most $\epsilon_1$ on each YES gives gap $1-\epsilon_0-\epsilon_1$.

**Theorem 1 (long messages).** Assume $\mathrm{NP}\not\subseteq\mathrm{coAM}$.
There is a constant $\gamma>0$, depending only on $h$ and, for CLIQUE, on
$\alpha$, with the following property. Let a compressor have gap at least
$c=c(n)\in[0,1]$, a rational computable in polynomial time in $n$. For any fixed
$d>0$, at infinitely many sizes $n$ there is a family of $2^P$ distinct NO
inputs with

$$
       P\ge (1-O(n^{-2\gamma}))M_h(m).
$$

For all but at most an $n^{-d}$ fraction of this family, the compressor on that
**fixed input** sends at least

$$
       (1-O(n^{-2\gamma}))M_h(m)
           \quad\text{bits with probability at least}\quad c-O(n^{-\gamma}).
       \qquad (1)
$$

The family has a common part. For SAT this is a single unsatisfiable formula to
which we add clauses consisting of $h$ negative literals. For CLIQUE all members
differ only on a fixed set of available edges. The quantifier on the fraction is
within this family. We make no claim about a uniformly random graph or formula.

**Corollary 2 (sharp leading terms).** For constant error bounds
$\epsilon_0,\epsilon_1\ge0$ with $c=1-\epsilon_0-\epsilon_1>0$, the optimal
leading terms for eventual guarantees are as follows. For CLIQUE here take
$n^\alpha\le t=o(n)$.

| Problem    | Longest message | Maximum expected length |
| ---------- | --------------: | ----------------------: |
| $h$-SAT    |     $\binom nh$ |            $c\binom nh$ |
| $h$-CLIQUE |     $\binom nh$ |            $c\binom nh$ |

The lower bounds apply even if only NO inputs are charged. They use the
assumption in Theorem 1. The upper bounds hold unconditionally on all inputs for
rational error bounds.

**Proof.** In (1) the probability is positive eventually along the stated sizes.
Multiplying length by probability gives the expectation bound. For CLIQUE,
$M_h(n-t)=(1-o(1))M_h(n)$ in this range.

For an upper bound send all the edge bits or use the
[assignment-preserving code for SAT, Theorem 2](../comparability/sat_bits.md#11-statements).
Each costs $M_h(n)+o(M_h(n))$ bits, including headers. With probability
$\epsilon_0$ send an explicit YES and with probability $\epsilon_1$ send an
explicit NO. Otherwise use the full code. Two tag bits suffice. Round both guess
probabilities down to multiples of $2^{-\lceil 3\log n\rceil}$ so even the worst
coin tape is short. $\square$

In particular a saving of one percent in the **maximum** length below
$\binom n3$ for 3-SAT, even with error $0.49$, would imply
$\mathrm{NP}\subseteq\mathrm{coAM}$. The same holds below $\binom n2$ for graphs
at $t=\lceil\sqrt n\rceil$. Theorem 1 also gives a leading constant in maximum
length for gaps tending to zero more slowly than $n^{-\gamma}$.

Complementing the edge set gives Independent Set. Taking the complement of the
independent vertex set gives Vertex Cover at parameter $m$. In particular, a
compressor for $h$-uniform Vertex Cover cannot guarantee $0.99\binom mh$ bits as
a function of the cover size alone, under the same assumption and any fixed
positive gap. This follows already by taking $n=2m$ and $t=m$ on the even sizes
used below.

### 1.2 Comparison with earlier bounds

[Dell and van Melkebeek, Theorems 1–2](https://www.cs.umd.edu/~gasarch/TOPICS/ramsey/satsparse.pdf#page=4)
exclude $O(n^{h-\delta})$ bits for fixed $\delta>0$ under
$\mathrm{coNP}\not\subseteq\mathrm{NP/poly}$. Their model allows much more
interaction.
[Drucker, Theorem 7.11](https://people.csail.mit.edu/andyd/newlimits.pdf#page=45)
obtains a nonuniform consequence for the power saving with randomized
compression, even at small advantage. His
[Theorem 9.16](https://people.csail.mit.edu/andyd/newlimits.pdf#page=70) gives a
uniform $\mathrm{NP}\subseteq\mathrm{coAM}$ consequence for sufficiently strong
OR- or AND-compression of SAT.
[Fomin and Golovach](https://arxiv.org/abs/2612.25558) give uniform
$\mathrm{NP}=\mathrm{coNP}$ consequences for deterministic compression after
cross-composition.

Our earlier [SAT](../comparability/sat_bits.md) and [CLIQUE](edge_bits.md)
arguments obtain the leading term for deterministic single-message compression
under $\mathrm{NP}\ne\mathrm{coNP}$. The
[sharper graph bound](clique_savings.md#8-public-coins-and-smaller-thresholds)
also permits error smaller than every inverse polynomial under the assumption
used here. Its public proof looks for two inputs with the same message. At
constant error, a dishonest prover could search specifically for random tapes on
which the compressor erred.

We instead certify a lower bound on **how often** a message is ambiguous. This
changes both the type of evidence we need and what we ask a clique to do.

### 1.3 Why the lower-order terms have to change

There is a real difference between a small constant error and negligible error,
even for maximum length. Suppose we may miss a YES graph with probability
$\delta$, for some fixed rational $0<\delta<1$. Choose
$j=\lfloor\delta n/(2t)\rfloor$ vertices uniformly without replacement and
delete them. Send the induced graph on the remaining vertices, renumbered, and
the threshold. No clique is created. Any fixed $t$-clique is hit with
probability at most $jt/n\le\delta/2$.

For a bounded clock, map a uniform integer from a power-of-two range at least
$2\binom nj/\delta$ to a subset rank by reduction modulo $\binom nj$. This adds
at most $\delta/2$ to the error. Ranking subsets and encoding the graph take
polynomial time. When $t=o(n)$ this saves $\Omega(n^2/t)$ edge bits, apart from
$O(\log n)$ header bits. The remaining graph can also be sent
[without its vertex names](unlabeled_graphs.md).

At $t=\lceil3\sqrt n\rceil$ the deletion alone saves order $n^{3/2}$. The
[deterministic bound](clique_savings.md#1-the-price-of-an-answer) allows only
$\log(n!)+O(n)$ bits of guaranteed saving there under
$\mathrm{NP}\ne\mathrm{coNP}$. The leading term survives constant error. This
smaller additive estimate cannot survive it.

## 2. What a public proof must show

The basic request consists of a Boolean circuit $V$ of size $s$, with acceptance
and output bits, and a binary affine map $H$ on its output bits. Let $Y$ be the
set of outputs of accepting inputs. Different witnesses for one output still
give a singleton. The map produces a label with $O(\log s)$ bits, of a
prescribed length depending on $s$.

A prover can reply with one label and its certificate. We need two obligations.

1. On $Y=\varnothing$ some reply is possible for every $H$.
2. On $Y=\{y\}$ no certificate is accepted for the particular label $H(y)$.

There is no obligation when $|Y|>1$. With public randomness, each obligation
must hold with high probability over the verifier's tape, allowing the prover to
see the tape before replying.

**Lemma 3 (exclusion).** If a polynomial public-coin verifier meets the two
obligations with exponentially small failure probability, with any desired
polynomial in the exponent, for all sufficiently large requests, then
$\mathrm{NP}\subseteq\mathrm{coAM}$.

**Proof.** We use the
[deterministic list reduction](edge_bits.md#2-certifying-one-wrong-label) and
recall how the coins enter. With $K$ possible labels, maintain a list of
prefixes of the output. Extend each prefix by both possible next bits. Whenever
the list has at least $K^2$ elements we can find an affine map onto all $K$
labels, ignoring the suffix. Delete the prefixes with the certified label. This
preserves a unique output.

To see the surjectivity assertion, assign the columns of a linear map one at a
time. Charge each pair of different prefixes to the last column in which it
differs. At that column just one choice out of $K$ gives a collision. Minimizing
the collisions charged at each step makes the sum of squared occupancies at most
$a+a(a-1)/K$ for $a$ prefixes. A missing label would require at least
$a^2/(K-1)$ by Cauchy–Schwarz, impossible for $a\ge K^2$ and $K>1$. The case
$K=1$ is immediate.

We can use the public tape for
[Valiant–Vazirani isolation](https://ics.uci.edu/~vazirani/ValVaz.pdf) as well.
For a formula on $p$ variables, try independent binary affine hashes to $j$ bits
for each $j$ from 1 through $p+1$. Let $V$ accept precisely satisfying
assignments hashing to zero and output the assignment itself. If there are $r>0$
satisfying assignments, choose the first $j$ with $2^j\ge 2r$. The probability
of exactly one surviving assignment is at least

$$
       r/2^j-r(r-1)/2^{2j}\ge 1/8
$$

by pairwise independence. With 32 trials per scale the probability of no
singleton is below $1/16$. When the formula is unsatisfiable, all trials are
empty.

The prover must supply a complete list transcript at every trial, with no
surviving full assignment accepted by its $V$. The verifier checks these
conditions directly. Each list has at most $2K^2$ entries during pruning. A
missing reply aborts the transcript. All request lengths have polynomial bounds.
Use a separate portion of the public tape for the exclusion tests and amplify
enough to cover every possible request by a union bound, including choices
depending on earlier replies. Small requests can be handled by exhaustive
search. With probability at least $15/16$ every exclusion rule holds
simultaneously. All empty trials can then be completed, while any singleton
trial precludes acceptance. One response after all the coins are shown therefore
proves unsatisfiability with bounded error. $\square$

Here is our interface to these requests. From $(V,H)$ and a $P$-bit data string
$x$ we construct an instance $I_x$. Assign to every label $i$ a test bit
$g_i(x)$. We require

$$
\begin{array}{ll}
Y=\varnothing &\Longrightarrow\ \text{all }I_x\text{ are NO}, \\
Y=\{y\} &\Longrightarrow\ \text{the answer on }I_x\text{ is }g_{H(y)}(x).
\end{array}
\qquad (2)
$$

Suppose a message loses so much information about $g_i$ that **even the best
decoder** could not meet the prescribed gap if $g_i$ were the answer. Then $i$
is a legal reply. We next show how to certify this with public coins.

## 3. Certifying ambiguity

A circuit chosen by the prover turns a uniform tape into $x$. Run the compressor
on $I_x$ with **independent fresh coins**. There is a polynomial bound on the
description of the sampling circuit and on both tape lengths. Pad the tapes if
needed. Let $\Omega$ be the uniform space of the two tapes, $N=|\Omega|$, $w$
the resulting message and

$$
              u_i=2g_i(x)-1.
$$

We regard $x,w,u_i$ as functions on $\Omega$. For $S\subseteq\Omega$ write
$E_i(S)=|\sum_{\omega\in S}u_i(\omega)|$. For each possible message $z$ let
$S_z=\{\omega:w(\omega)=z\}$. Use the score

$$
               D_i=\sum_z E_i(S_z)+E_i(\Omega).
               \qquad (3)
$$

The first sum measures predictability from the message. The second term protects
against the prover biasing the test by the choice of sampler.

**Lemma 4 (arbitrary decoder).** On a singleton request, the forbidden label has
$D_i\ge cN$ for every sampler.

**Proof.** Let $p$ be a lower bound on YES acceptance and $q$ an upper bound on
NO acceptance, with $0\le q\le p\le1$ and $p-q\ge c$. Write $b(z)=1$ for
accepted strings and $-1$ for rejected strings. Conditional on any sampled $x$,
(2) and the fresh coins give

$$
       \mathbb E[\,u_i(b(w)-(p+q-1))\mid x\,]\ge p-q.
$$

Summing over all tape pairs, the term with $b$ is at most the first sum in (3),
and the constant term is at most $E_i(\Omega)$ since $|p+q-1|\le1$. $\square$

### 3.1 Counting without a decoder

For $S\subseteq\Omega$ let $A_i(S)$ be the smaller of the counts of the two
signs of $u_i$ in $S$. Then $E_i(S)=|S|-2A_i(S)$, and

$$
       D_i=2N-2L_i,\qquad
       L_i=\sum_z A_i(S_z)+A_i(\Omega).
       \qquad (4)
$$

For a set with three positive tapes and five negative tapes, the smaller count
is three. We can give that set credit for levels $1,2,3$ by showing that
**each** count is at least the claimed level. No upper bound on the number of
tapes in the set is required.

**Lemma 5 (public test).** Let $0<a<1/4$ be an inverse polynomial or larger,
given as a polynomial-bit rational. There is a polynomial public-coin test
accepting some proof with high probability if $D_i<(c-a)N$, and accepting no
proof with high probability if $D_i\ge cN$. The failure probabilities can be
made exponentially small with any prescribed polynomial in the exponent.

**Proof.** We give details of the precision because the gap can be small. Use
the
[Goldwasser–Sipser counting method](https://www.cs.toronto.edu/tss/files/papers/goldwasser-Sipser.pdf).
Given a set of strings of one length, a positive integer $j$ and $0<\tau<1/2$,
we want success for size at least $j$ and failure for size less than
$(1-\tau)j$. Let $Q$ be the first power of two at least $2j/\tau$. Take a
uniform binary affine hash to $\log Q$ bits and ask for one member hashing to
zero. Distinct strings pass pairwise independently.

For size at least $j$, using any $j$ members and the first two terms of
inclusion-exclusion gives hit probability at least

$$
         j/Q-\binom j2/Q^2\ge(1-\tau/4)j/Q.
$$

For size below $(1-\tau)j$ the union bound gives at most $(1-\tau)j/Q$. The gap
is $\Omega(\tau^2)$. Repeat independently and require witnesses in at least the
midpoint fraction of trials. The probability of a wrong conclusion is
exponentially small in the number of trials times $\tau^4$, by the bounded
independent trials inequality. These probabilities concern existence of
witnesses after seeing the hashes.

Now take $\tau=a/32$. A level is a pair $(z,j)$, $1\le j\le N$, with a separate
symbol for $z$ representing the whole domain. Pad ordinary messages injectively
using their lengths. Use the preceding test on the two sets of tapes of opposite
sign for each claimed level. Tape membership is checked by evaluation of the
sampler, construction, compressor and test bit. The same inner hash tape at a
given scale can be reused for all candidate levels. Generate enough bits for the
maximum hash length and take prefixes.

With high probability, simultaneously for all pairs, every level through the
smaller count $A$ admits a proof, and none above $A/(1-\tau)$ admits one. Indeed
all descriptions have polynomial length, so a union bound over even the
exponentially many pairs costs only a polynomial in the repetition count. Fix
such inner coins. The set of levels admitting proofs has size in
$[L_i,L_i/(1-\tau)]$.

Apply the same counting test to this set with fresh independent outer coins and
threshold

$$
                 j_*=\left\lceil(1-c/2+a/2)N\right\rceil.
$$

On the completeness side (4) gives at least $j_*$ levels. On the soundness side
there are at most $(1-c/2)N/(1-\tau)<(1-\tau)j_*$, using
$(1-\tau)^2(1-c/2+a/2)>1-c/2$. A witness to an outer hit includes both inner
proofs. The verifier sends **all** hashes first, then checks just the claimed
hits. This proves the lemma. $\square$

The prover can include the sampling circuit and label in the reply. For
soundness, amplify the test before taking a union bound over all permitted
circuits and labels. Polynomial-length descriptions are sufficient. The verifier
never has to check that the sampler spreads its mass well. That will only be
used to prove existence of a reply on the empty side.

## 4. A finite length bound

When a message is short, its inverse image may be large. To exploit that, we
need different data strings to give sufficiently different answers as we range
over the labels. It suffices to have this property away from a small
neighborhood of each string.

**Lemma 6 (message length).** Let the $K\ge1$ labels be equally weighted. For
every $\omega$ suppose at most $B$ tapes $\omega'$ are called near. For all
other pairs suppose

$$
             \frac1K\sum_i u_i(\omega)u_i(\omega')\le a^2,
             \qquad a>0.
             \qquad (5)
$$

If all $D_i\ge c' N$ and $2^\ell B\le 2a^2N$, then

$$
                    \Pr[\,|w|\ge\ell\,]\ge c'-3a .
                    \qquad (6)
$$

**Proof.** In any set $S$ of $r$ tapes, expand the squares and sum (5) over
pairs, bounding correlations on near pairs by one. This gives

$$
        \sum_i E_i(S)^2\le Kr(a^2r+B).
$$

For $r>0$, sum $(E_i(S)-ar)^2\ge0$ and divide by $r$. Thus

$$
             2a\sum_i E_i(S)\le K(2a^2r+B).
$$

This also holds for $r=0$. Apply the inequality to all short message sets and
once to $\Omega$. There are at most $2^\ell-1$ short binary strings, including
the empty string. The sum of sizes in these applications is at most $2N$. Use
$E_i(S_z)\le |S_z|$ for the long messages. We obtain

$$
     2aKc'N
        \le 2a\sum_i D_i
        \le K(4a^2N+2^\ell B+2aN\Pr[|w|\ge\ell]).
$$

Rearranging proves (6). $\square$

A single test of an individual edge would give poor correlations in (5). Even if
a constant fraction of the edges are changed, many tests can remain identical.
We will read a number of blocks and take a parity of bits in the blocks. One
changed block is enough to make the average correlation small.

There is a geometric difficulty. To require two edges in a clique we need all
the edges **between** their endpoints as well. An unintended missing edge could
veto the test. We reserve a small fraction of the available positions as
permanent edges and sample blocks whose intervening edges are all permanent.

## 5. Sampling around one center

### 5.1 A product inequality

Consider a pair $(X,Z)$ of finite random variables. Suppose its law is half the
product law and half some other joint law $\pi$ with the same marginals.
Equivalently each pair has probability at least half its product probability.
The following special case of reverse hypercontractivity is useful here. See
[Mossel, Oleszkiewicz and Sen](https://arxiv.org/abs/1108.1210) for general
results. We include the short argument for this case.

**Lemma 7.** For a product of independent pairs of this kind, writing $X,Z$ for
the two vectors, all real functions $F,G$ satisfy

$$
      (\mathbb E F(X)\,\mathbb E G(Z))^2
             \le\mathbb E[F(X)^2 G(Z)^2].
             \qquad (7)
$$

**Proof.** For one coordinate write $A=\mathbb E F$, $C=\mathbb E G$ and
$T=\mathbb E_\pi FG$. The function $2A-F$ has the same second moment as $F$.
Cauchy–Schwarz gives

$$
       (2AC-T)^2 \le\mathbb E F^2\,\mathbb E G^2,\qquad
       T^2\le\mathbb E_\pi F^2G^2.
$$

Average these inequalities and use $((2AC-T)+T)/2=AC$. This gives (7). For two
independent pairs, apply (7) for the first pair to the functions obtained by
averaging $F,G$ over their respective second coordinates. At each pair of first
coordinates apply the second pair's inequality to the two remaining slices.
Induction proves the result. $\square$

Choose $Z$ once. Given $Z=z$, take $k$ pairwise independent samples with the law
of $X$ given $Z=z$. For any set of marginal probability $\rho>0$,

$$
            \Pr[\text{all }k\text{ samples miss the set}]
                       \le \frac1{k\rho^2}.
                       \qquad (8)
$$

Indeed let $p(z)$ be the conditional hit probability and $M(z)$ the conditional
probability of missing every time. The hit count has conditional mean $kp$ and
variance at most $kp$. Hence $kpM\le1$, also for $p=0$. Apply (7) with $F$ the
set indicator and $G=M$. This gives

$$
       \rho^2(\mathbb E M)^2
          \le\mathbb E[pM^2]\le\mathbb E M/k,
$$

which implies (8). The samples can be strongly dependent when the center is
hidden.

### 5.2 The sampled tuples

We now give parameters. For request size $s\ge2$ put
$k=2^{8\lceil\log s\rceil}$. Let $D$ be a sufficiently large constant multiple
of 32 depending only on $h$, and put

$$
       d=D\log k,\qquad R=2^{d/32},\qquad
       a=k^{-1/8},\qquad \rho=k^{-1/4}.
$$

A data vertex has an outer address in $\{0,1\}^d$, an inner address in
$\{0,1\}^d$ and a copy number in $\{0,\ldots,b-1\}$. We specify $b$ in §7. Only
its bit length $O(\log s)$ will matter here.

First choose a uniform center $Z\in\{0,1\}^d$. A sample gives an ordered tuple
of $h$ data vertices. In each outer coordinate start with independent fair bits
for its $h$ entries. With probability $1/2$ leave them alone. Otherwise choose a
uniform index from $1$ through $u$, the least power of two at least $h$. If the
index is at most $h$, replace that entry by the center bit. Use independent
randomness across coordinates.

For one tuple, after averaging over the center, the outer addresses are
independent and uniform. Given the center, each entry copies it with probability
$\lambda=1/(2u)$ and is otherwise fair. For two different conditionally
independent tuples the distance between any one outer address from each has mean

$$
                      (1/2-\lambda^2/2)d .
$$

Call two outer addresses **far** when their Hamming distance is at least
$(1/2-\lambda^2/4)d$. Inside a sampled tuple each pair is far with high
probability. Between sampled tuples every pair is close with high probability.
In either comparison the wrong tail is at most $\exp(-2(\lambda^2/4)^2d)$ by the
independent binary trials bound.

Choose all inner addresses independently and uniformly within one tuple.
Generate each copy number from an independent uniform bit string by reduction
modulo $b$, using a range of size at least $bk^4$ and less than $2bk^4$. Each
copy has probability at least $(1-k^{-4})/b$. These choices are independent of
the outer coordinates. They can be included in (7) as a further coordinate with
constant center.

The $k$ samples require only $O(\log s)$ random bits beyond the center. If one
sample uses $j$ bits conditional on the center, pad to $j\ge\log k$. Evaluate a
uniform affine function over the field of $2^j$ elements at $k$ distinct points.
Two evaluations are independent uniform strings because the two values determine
the function. Thus each sample has exactly the law specified above and each pair
has the required conditional independence. The bound (8) applies to **any** set
of tuples, including one chosen using the compressor.

## 6. Encoding and reading the blocks

An $h$-set of data vertices is **available** when

1. the outer addresses are pairwise far, and
2. in increasing order of outer address, the first two inner addresses have
   distance strictly between $7d/16$ and $9d/16$.

All other $h$-sets will be permanent for the data test. We can take $D$ so large
that each outer comparison in §5.2 and the inner comparison here has failure
probability at most $k^{-8}$ in its intended direction. The inner estimate
follows from the same binary trials bound, even after sorting by the outer
addresses. The fraction of available sets among $h$-sets of all data vertices is
$1-O_h(k^{-8})$. Indeed with independent uniform vertices the probability of
passing is that high, and passing already implies distinctness.

### 6.1 Grouping available sets

Fix the sorted outer addresses, all copy numbers, and the inner addresses of
entries 3 through $h$. Write the first two inner addresses as $y,y+\delta$, with
addition modulo two in each bit. Fix $\delta$ as well. We partition these sets
into blocks of $R$ rows using a version of the
[code construction of Alon, Moitra and Sudakov, Lemma 2.19](https://people.math.ethz.ch/~sudakovb/induced-matchings.pdf#page=10).

Choose a binary linear code $C_\delta$ on the support of $\delta$ of dimension
$d/32$ with all nonzero weights at least $d/8$. Extend the words by zero
elsewhere. For existence let $j$ be the support size. A ball of radius less than
$d/8$ has at most $2^{d/8}(3/2)^j$ points, by weighting each word of weight $i$
by $2^{d/8-i}$. We may add generators greedily outside these balls about the
current span, since

$$
        2^{d/32}2^{d/8}(3/2)^j<2^{5d/32+3j/5}<2^j.
$$

Here $(3/2)^5<8$ and $j>7d/16$. Use the first eligible generator in binary order
at each step so the construction is deterministic.

A block consists of all $y$ in a coset of $C_\delta$. Its first two vertices
vary as an induced matching in the available pairs for these fixed addresses.
Indeed for two different rows with offset $z\in C_\delta$ the crossed distance
is

$$
                   |\delta+z|=|\delta|-|z|<7d/16 .
$$

A crossed choice is therefore permanent. The other $h-2$ vertices are shared by
all rows of the block.

Let

$$
          p_0=\left\lfloor\log\binom R{R/2}\right\rfloor .
$$

Use $p_0$ independent bits per block. Rank the weight-$R/2$ subsets of its rows
lexicographically and declare the subset with the indicated rank to be present.
Number the rows by their first inner address. This uses all but $O(\log R)$ of
the $R$ bits, since the largest binomial coefficient is at least $2^R/(R+1)$.
Both directions of subset ranking use just binomial counts. If there are $J$
blocks, the full data length is $P=Jp_0$.

### 6.2 Reading several blocks

Draw the $k$ tuples of §5. A sample is valid when every tuple gives an available
set and all outer comparisons across different tuples are close. The union bound
over $O_h(k^2)$ comparisons gives invalid probability at most $k^{-2}$
eventually. No two different tuples of a valid sample can share an outer
address. If they did, another address in the first tuple would be far from it
and close to it at once.

Each tuple specifies one row and hence one entire block. For each of these
blocks, guess its $p_0$ bits and select all vertices in the $R/2$ rows declared
present by the guess.

**Lemma 8 (exact reading).** For a valid sample, all available $h$-sets among
the selected vertices are present if and only if every guessed word is correct.

**Proof.** A set mixing two sampled blocks has a close pair of outer addresses.
A set using only one block can be available only by taking one vertex of each
outer address. This includes the fixed last $h-2$ vertices. Crossing two
different rows at the first two addresses gives a permanent set by §6.1. The
remaining available sets are precisely the guessed rows. Their inclusion in the
true present sets gives equality by the fixed weight. The ranking is injective.
$\square$

### 6.3 A label and its test

A label specifies the center, the seed for the affine sampler, and a parity test
on the $kp_0$ bits of the chosen blocks in sample order. Use the following
polynomial construction of a small-bias family. Regard the bits as successive
coefficients of a polynomial over a field of size $Q$, the first power of two at
least $kp_0\,k^2$. Evaluate at a uniform field element and take the binary dot
product of the answer in a fixed basis with a uniform binary mask. A label
includes the evaluation point and mask. An invalid sample always gives test bit
zero.

For different strings of $kp_0$ bits, the difference polynomial vanishes at
fewer than $kp_0$ points. At all other points the mask gives sign correlation
zero, by pairing masks that differ in one nonzero position of the difference.
Thus the average sign correlation is at most $k^{-2}$. This is the same
polynomial and parity argument used in the
[finite-field bias proof](../knowing/lean/Knowing/Bias.lean).

Call two data strings near when they differ in at most $\rho J$ blocks. For any
pair that is not near, a single marginal sample lands in a changed block with
probability at least $\rho/2$ eventually. Under uniform sampling with
replacement, passing the two availability tests has probability $1-O_h(k^{-8})$
and all blocks have equal size. The change to the copy law costs a factor at
most $(1-k^{-4})^{-h}$ in this lower bound.

By (8), the chance that the sample misses every changed block is at most
$4/(k\rho^2)=4k^{-1/2}$. On a valid hit the two sampled strings differ.
Consequently the average sign correlation over **all** labels is at most

$$
             k^{-2}+4k^{-1/2}+k^{-2}\le a^2
             \qquad (k\text{ sufficiently large}).
             \qquad (9)
$$

This proves (5) for any distribution on the data, whenever nearness on tapes is
defined by the data they produce. In particular it holds even when that
distribution depends on the compressor.

## 7. Making a single instance

We specify the size accounting before constructing the graphs and formulas.
Choose a sufficiently large integer $C$, fixed for the problem and threshold
range, and put $n=k^C$. Thus every object polynomial in $n$ is polynomial in the
request size $s$ as well. For SAT use $\alpha=1$ in the following estimates. Put

$$
       b=\left\lfloor\frac{m-\lceil n^{3/4}\rceil}{2^{2d}}\right\rfloor
            \quad\text{for SAT}.
$$

For CLIQUE replace $\lceil n^{3/4}\rceil$ by $\lceil n^{\alpha/2}\rceil$,
choosing a smaller rational $\alpha$ if needed. These integers are positive for
large $s$. There are $2^{2d}$ bins, one for each pair of outer and inner
addresses, and $b$ vertices per bin.

A Boolean check guesses an accepting input to $V$, applies $H$ to the designated
output, and reads the resulting label. It checks validity, guesses the $k$ block
words and requires their label test to give one. It lists the vertices selected
in §6.2. In the graph version it writes a flag and the selected copy number, if
any, for every bin. No bin is selected twice, after removing duplicates of the
shared vertices of a block.

The check has size polynomial in $s,2^d,\log n$. To see this, all calculations
of field elements, ranks and inner codes use numbers of polynomial bit length in
these quantities. Generators can be found by exhaustion over at most $2^d$
candidates and a span of at most $R$ words. There are only $2^{2d}$ bins to scan
for each selected vertex. For each field, the constructing algorithm can choose
an irreducible polynomial of degree $O(\log n)$ by exhaustive search and trial
division in time polynomial in $n$. Hardwire its coefficients, so field
operations in the check cost only a polynomial in $\log n$. In particular we
never include a lookup table of all copy numbers in this check.

The number of label bits is $O(\log n)=O(\log s)$, fixed by $s$ and the
threshold, independently of $V$ and $H$. Choose $C$ large enough that the check,
bin count and length of the list together cost at most $n^{\alpha/4}$
eventually, and that the fraction of $m$ lost to rounding and reserved space is
$O(k^{-3})$. This is possible because $D$ was chosen first and the check depends
on $C$ only through $\log n$. Taking $D$ large enough also gives
$\log R/R=O(k^{-3})$. Our count of available positions now gives

$$
                 (1-O(k^{-3}))M_h(m)\le P\le M_h(m).
                 \qquad (10)
$$

### 7.1 Hypergraphs

Convert the check into a circuit with fan-in at most two. Give each wire a part
with two vertices for its possible bits. Give each gate a part whose vertices
enumerate its consistent local assignments. Forbid disagreement between a gate
and any wire incident to it, and restrict the final wire to one. Constants have
their prescribed values. Use one part per data bin, including its $b$ vertices
and one extra dummy. Forbid choices inconsistent with the flag wire. When the
flag is set, require each bit of the real vertex's copy number to agree with its
output wire. Each prohibition involves just a pair.

There are fewer than $t$ parts. Add singleton parts until there are exactly $t$.
This uses at most $n$ vertices. Indeed the data parts cost $b2^{2d}$ vertices
beyond one per part, and the check costs $O(n^{\alpha/4})$ extra vertices,
fitting in the reserve. Add isolated vertices to reach exactly $n$.

Include an $h$-set as a hyperedge unless it contains an isolated vertex, two
vertices of one part, a forbidden pair, or is an available data set whose row is
absent. For $t\ge h$, every pair in a $t$-set is in some $h$-set there. Thus a
clique of size $t$ chooses one vertex per part, meets every pair constraint and
selects the true words by Lemma 8. Conversely a passing check on true words
supplies such a clique. All available positions are on different bins and no
gate constraint acts between data vertices, so distinct payloads really give
distinct instances.

### 7.2 Formulas

Give one variable to each data vertex. Use clauses of width at most three to
express the check by one variable per wire and the forbidden local assignments
at each gate. Require the output wire to be one. For each selected address the
corresponding data variable must be true. We explain how to impose this without
one long clause per possible address.

Number the data vertices and write each number in two halves of nearly equal
length. At each output slot compute two collections of indicator bits. One marks
the high half of the selected number and one the low half. Both collections are
zero at an inactive slot. This takes $O(\sqrt n\log n)$ extra variables per slot
by direct comparison circuits. For every data vertex $j$ with halves $u,v$, put
in the clause

$$
                    \neg A_u\lor\neg B_v\lor x_j
$$

at that slot. The number of slots is polynomial in $s,2^d,\log n$. Choose $C$
large enough to make their number at most $n^{1/8}$, so all these variables and
the check fit in the $n^{3/4}$ reserve. Leave any spare variables unused.

Finally, for each absent available row $e$, include $\bigvee_{j\in e}\neg x_j$.
These are the only clauses that depend on the payload. Any satisfying assignment
makes all the selected variables true, so Lemma 8 forces the guesses to be
correct. Conversely, set just the selected data variables true for any passing
check on true words. All clauses are satisfied. Use a fixed order for all
clauses.

Both constructions run in polynomial time and satisfy (2). On an empty request
the formula is already unsatisfiable before adding any data clauses. On a
singleton request every witness supplies the same label, and the required true
words make the test equal to its actual value.

## 8. Finding a hard family

Put

$$
           \Delta=\lceil \rho P\rceil,\qquad
           \ell=P-5\Delta,\qquad \gamma=1/(8C).
$$

Thus $a=n^{-\gamma}$ and $\rho=n^{-2\gamma}$. For a fixed data string, there are
at most $2^J2^{\rho P}\le2^{2\Delta}$ near strings. We can name the set of
changed blocks by $J$ bits and give all bits of those blocks. Here
$J=P/p_0\le\rho P$ eventually.

Allow any sampler for which every particular data string has probability at most
$2^{-P+2\Delta}$. Every tape then has at most $B=N2^{-P+4\Delta}$ near tapes,
including all fresh compressor randomness. In particular
$2^\ell B\le 2^{-\Delta}N\le 2a^2N$ eventually. By (9), Lemma 6 applies.

**Lemma 9 (simultaneous samplers).** Fix any polynomial bound on the size and
input length of the sampling circuit. At arbitrarily large request sizes there
is one empty request $(V,H)$ on which, for **every** sampler within that bound
meeting the point probability bound,

$$
                        \Pr[|w|\ge\ell]\ge c-4a.
                        \qquad (11)
$$

The probability is over sampling the data and independently compressing the
resulting instance.

**Proof.** Otherwise for every sufficiently large empty request some such
sampler violates (11). By Lemma 6 with $c'=c-a$ some label has $D_i<(c-a)N$.
Give the sampler, label and proof from Lemma 5 as the reply. On a singleton
request Lemma 4 applies even to samplers which violate the point probability
bound. Thus with high probability no description and proof work for the
forbidden label. The uniform verifier of Lemma 3 would follow, contrary to the
hypothesis. $\square$

A prover is free to choose a circuit using the actual request. The protocol
checks its size and format. There is no shared advice string about how to sample
from difficult instances.

### 8.1 From a random input to most fixed inputs

Fix an integer $d_0>0$. The following sampler turns any substantial fraction of
inputs that rarely produce long messages into one distribution violating (11).
For a fixed string $x$ let

$$
          r(x)=\Pr[\text{the compressor on }I_x\text{ sends at least }\ell
                    \text{ bits}].
$$

Draw $T=\lceil n^{d_0+2}\rceil$ independent uniform strings of length $P$. Use
independent trial runs to estimate $r$ on each to within $a$, simultaneously
except with probability at most $a/2$. For example,
$\lceil a^{-2}\ln(4T/a)\rceil$ runs per string suffice by the bounded
independent trials inequality. Select a string with the smallest estimate,
breaking ties by first occurrence. The final compression uses none of the trial
coins.

This is a polynomial-size circuit for a suitable bound fixed in advance. Its
output probability at each string is at most $T2^{-P}\le 2^{-P+2\Delta}$ because
it selects one of the candidates. If more than $n^{-d_0}$ of the strings have
$r(x)<c-8a$, the chance of drawing none of them is at most $\exp(-n^2)<a/2$
eventually. Except with probability at most $a$ the chosen string therefore has
$r(x)<c-6a$. Its mean $r$ is less than $c-4a$, a contradiction on the requests
in Lemma 9.

Take $d_0$ to be an integer at least the exponent requested in Theorem 1.
Equation (10), the definitions of $\ell$ and $\Delta$, and injectivity of the
instance construction give the theorem. $\square$

The argument even allows the candidates to be drawn by any circuits under a
fixed polynomial size bound with point probabilities at most $2^{-P+\Delta}$.
Selection increases the point probability by at most the factor $T$. Increasing
the bound in Lemma 9 once covers all these composed circuits on the **same**
request. For example, the conclusion holds simultaneously inside every subcube
obtained by fixing up to $\Delta$ payload bits arbitrarily.

## 9. Checks and limitations

The [Lean development](../knowing/lean/README.md#randomized-compression) checks
the score lower bound against an arbitrary decoder, the identity with the
overlap counts, the finite implication from short messages to a label with high
overlap, the product inequality and the pairwise sampling bound. The
[last finite step](../knowing/lean/Knowing/SampledTests.lean) takes explicit
hypotheses on the near neighborhoods, invalid samples, miss probability and
correlation on a hit. The construction, estimates establishing these hypotheses,
public protocol and complexity implications are paper proofs.

The [finite tests](../knowing/experiments/check_random_compression.py) check 512
proposed substitutions into two small blocks and all 256 data and mask choices
separately for a graph and a 3-CNF. A clique search and CaDiCaL check the two
decisions. A second test uses all 16,384 tapes in a two-coordinate example to
check (8) for all 65,536 subsets. A third checks all 6,561 maps from four inputs
and one coin to three messages, including 209,952 comparisons with decoder gaps.
These checks use tiny parameters and direct parity masks.

The exponent $\gamma$ from this proof is small. In particular (1) does not
locate the best lower-order saving at constant error. For graphs at the
square-root threshold, §1.3 leaves room between a saving of order $n^{3/2}$ and
our upper limit on guaranteed savings. When $t$ is a positive fraction of $n$,
Theorem 1 uses $M_h(n-t)$ and the direct upper bound uses $M_h(n)$. The optimal
leading term there is open in this work.

Finally, the prover can certify that a proposed label is impossible. We have no
efficient procedure for finding that proof. The public-coin assumption and this
search problem remain obstacles to an unconditional lower bound.
