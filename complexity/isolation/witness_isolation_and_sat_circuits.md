# Faster SAT Circuits from Witness Isolation

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Can a randomized procedure read a Boolean circuit and discard all but one of its
satisfying assignments?
[Valiant and Vazirani](https://ics.uci.edu/~vazirani/ValVaz.pdf) achieve success
probability $\Omega(1/n)$ on every satisfiable circuit with $n$ input bits. We
prove that improving this to $\omega(1/n)$ by any polynomial-size procedure
gives SAT circuits of size $s^{O(1)}2^{o(q)}$ on descriptions of length $s$ with
$q$ input bits. The procedure may be nonuniform and may output arbitrary Boolean
circuits. Its success guarantee must hold across description lengths, including
long descriptions.

Even if success is required only on inputs whose satisfying sets are nonempty
affine subspaces, success $c/\log L$ for any $c>0$, where $L$ is the description
length, implies $\mathrm{NP}\subseteq\mathrm{P/poly}$. So does success
$c/(\log n)^a$ for any fixed $a>0$ measured in input bits. No cryptographic
assumption is needed. The description-length bound is sharp for relativizing
arguments. For a broad class of witness-length bounds $1/g(n)$ the
polynomial-size implication holds relative to every oracle exactly when some
fixed iterate of $g$ is at most polylogarithmic.

We index assignments by binary tags. To force a prefix we replace several source
circuits by unsatisfiable circuits, one at a time. The test for the effect of
one replacement uses only witnesses from other positions. It asks a smaller SAT
question about the **output** of the procedure. The number of bits in this
question can be much smaller than the number of bits needed to evaluate the
output on a full assignment.

## 1. The question and the bounds

A circuit $C$ has $n$ named Boolean inputs and a description of $L$ bits. Write
$\mathrm{Sol}(C)$ for its satisfying assignments. A pruning procedure reads the
description and random bits and writes a circuit $D$ on the same ordered inputs.
It must have $\mathrm{Sol}(D)\subseteq\mathrm{Sol}(C)$ for every random tape. It
succeeds when $|\mathrm{Sol}(D)|=1$. Equivalently, the procedure can print an
arbitrary filter $F$ and we use $D=C\land F$.

We use bounded fan-in, explicit gate lists with binary wire indices, $n\le L$,
and ignored padding bits that don't change $n$. Computation, advice, random bits
and output length are bounded by a fixed polynomial in $L$. Advice can depend on
$L$. A success bound holds on every promised input for all sufficiently large
values of the indicated parameter. All logarithms are binary.

An **affine input** has a nonempty satisfying set that is a translate of a
linear subspace over $\mathbb F_2$. No basis is supplied. An affine input can be
given by arbitrary gates. The output in every theorem below can also use
arbitrary gates.

**Theorem 1.** Each of the following guarantees on affine inputs implies
$\mathrm{NP}\subseteq\mathrm{P/poly}$.

1. Success at least $c/\log L$ for any fixed $c>0$.
2. Success at least $c/(\log n)^a$ for any fixed $a,c>0$.

Conversely, $\mathrm{NP}\subseteq\mathrm{P/poly}$ gives a deterministic
nonuniform procedure succeeding on every satisfiable input. Use SAT circuits to
extend a satisfying prefix one bit at a time, then conjoin $C$ with a test for
equality to the assignment found.

**Theorem 2.** Suppose a procedure succeeds with probability at least $p(n)$ on
all satisfiable inputs, with $np(n)\to\infty$. Then SAT on $s$-bit descriptions
with $q$ input bits has nonuniform circuits of size

$$
(s+2)^{O(1)}2^{o(q)}.
$$

The point here is the dependence on the **original number of inputs** of an
arbitrary circuit, even one with many more gates than inputs. The 3-SAT
consequence alone is already known unconditionally.
[OpenAI, Theorem 1.1](https://github.com/openai/math/blob/main/preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/paper.pdf#page=2)
and
[Anthropic, Theorem 1](https://github.com/anthropics/formal-math/blob/main/eth/paper.pdf#page=1)
give deterministic subexponential algorithms even for counting at every fixed
clause width. Converting a circuit to 3-CNF by naming gates can increase the
number of variables by the number of gates, so those bounds do not directly give
this one.

Theorem 2 allows arbitrarily slow divergence of $np(n)$. The procedure can
examine every bit of the input. It must work even when the description is much
longer than any fixed power of the number of input bits.

There are intermediate bounds. For example, on affine inputs alone a guarantee
$c n^{-\delta}$ for any fixed $0<\delta<1/2$ gives quasipolynomial-size SAT
circuits. For unrestricted inputs and $1/2<\delta<1$, a guarantee of the same
form gives size $2^{s^{2-1/\delta}(\log s)^{O(1)}}$. See §6 for the tradeoff.

### 1.1 Prior work

[Dell, Kabanets, van Melkebeek and Watanabe](https://pages.cs.wisc.edu/~dieter/Papers/isolation-full.pdf)
prove the nonuniform collapse for success above $2/3$ by an inverse polynomial
and ask about the intermediate range. They also prove limitations for procedures
with black-box access to the input.

[Ben Daniel](https://eccc.weizmann.ac.il/report/2026/246/) proves the collapse
for constant success and for $10/\log L$ on affine inputs with at most $L^{1/3}$
solutions. His
[obfuscation argument, Theorem 1.1](https://eccc.weizmann.ac.il/report/2026/201/download/)
obtains every positive constant in front of $1/\log L$ assuming
indistinguishability obfuscation. Theorem 1 removes that assumption. Our bound
on the number of solutions for small $c$ is weaker than $L^{1/3}$.

For procedures required to output explicit affine equations,
[Ben Daniel's Theorems 1.1–1.3](https://arxiv.org/pdf/2610.11432#page=2) imply
the nonuniform collapse at every fixed exponent $\delta<1$ and a subexponential
bound at success $\omega((\log n)/n)$ on affine inputs. Our Theorem 2 reaches
$\omega(1/n)$ for arbitrary output circuits with a stronger success requirement.
The procedure must succeed on certain nonaffine inputs too.

The method here uses the idea of tagging solutions from
[Ben Daniel's regional construction](https://arxiv.org/pdf/2609.29302#page=6).
In that argument one unsatisfiable source forces its region. Here a logarithmic
number of sources can force any of polynomially many different prefixes, since
we allow several sources to be empty. We compare the two ends of this change by
summing over **single** replacements. A second change lets many sources share
the same witness bits.

## 2. Forcing a prefix

Call a source a yes source if it has exactly one satisfying assignment, and a no
source if it has none. We will distinguish these two cases for circuits with $q$
inputs. No answer is required on other sources.

Fix integers $1\le b\le d$ and $r=\lceil d/b\rceil$. A tag $t$ consists of $d$
bits. Pad on the right with zeroes to form $b$ consecutive digits
$t_1,\ldots,t_b$ of $r$ bits each. Put a source $E_{i,z}$ in every position
$(i,z)$, for $1\le i\le b$ and $z\in\{0,1\}^r$. Our circuit is

$$
H_E(t,w_1,\ldots,w_b)=\bigwedge_{i=1}^b E_{i,t_i}(w_i).
$$

Here $m=b2^r$ source descriptions use just $b$ witness blocks. Thus $n=d+bq$.
The compiler receives only the descriptions, with a fixed format and order. It
can run every source on its block and select the required answers. No auxiliary
gate values count as inputs.

First fill all the positions with yes sources. Each tag has one completion
$w(t)$, given by the witnesses at the positions it uses.

Fix a nonempty prefix $u$ of length $k\le d$. A position is live if some tag
beginning with $u$ uses it. Replace every other source by a no source. The tags
admitting a solution are now **exactly** the tags beginning with $u$. Indeed, at
the first disagreement, the digit containing that bit selects a position outside
the live set. Every surviving tag has the same completion as before. This
remains true of those tags at every intermediate step of the replacement.

![Two ways to impose the prefix 10. With three blocks two positions are made empty. With one shared block six are made empty.](figures/slots.svg)

_Figure 1._ Both circuits have two solutions. In the first circuit each tag bit
selects the witness in one block. In the second the whole tag selects the
witness.

Two choices of parameters will be useful.

- With $b=d$ each bit of $w(t)$ is a function of a single bit of $t$. Every such
  function is affine over $\mathbb F_2$. The full solution set after replacement
  is the graph of an affine map on a prefix subcube. This uses $2d$ sources.
- With $b=1$ there are $2^d$ sources but only $q+d$ input bits. The function
  $w(t)$ can be arbitrary. We use this choice when the guarantee is measured in
  input bits and the description can be long.

## 3. What one replacement reveals

### 3.1 Counting prefixes

For a set $T\subseteq\{0,1\}^d$ let $a_k$ be the fraction of $k$-bit prefixes
with at least one extension in $T$, and $e_k$ the fraction with exactly one.

**Lemma 3.** For every $T$,

$$
\sum_{k=1}^d e_k\le 2.
$$

**Proof.** A prefix with one extension loses a child at the next level. At level
$k<d$ this gives $2a_{k+1}+e_k\le 2a_k$. Sum from $1$ through $d-1$, then use
$e_d\le a_d$ and $a_1\le 1$. $\square$

For example, take $d=3$ and $T=\{000,010,111\}$. Only the prefix $1$ works at
depth one. At depth two the prefixes $00,01,11$ work. At depth three the three
members of $T$ work. The sum is $1/2+3/4+3/8=13/8$.

### 3.2 An experiment with one unknown source

Fix the entire table except for one position, and fix the random tape of the
pruning procedure. Put the source under test at the open position. Compile the
circuit and run the procedure.

Our experiment also specifies a prefix $u$ for which the open position is **not
live**. The witnesses of the live positions are supplied as constants. Cast a
vote of one if exactly one tag extending $u$ passes the output filter at its
supplied completion. Cast zero otherwise.

The test can use the syntax of the open source however it pleases through the
compiler and the procedure. Evaluating the filter on the specified completions
needs no witness from that source. All the supplied data are fixed before the
input to the test is given.

**Lemma 4.** Suppose the procedure succeeds with probability strictly greater
than $3/d$ on every table after the replacements of §2. Write $K=dm$. For every
probability distribution with rational weights on pairs $(Y,N)$ of a yes and a
no source, there is a single experiment $f$ with

$$
\Pr[f(N)=1]-\Pr[f(Y)=1]>1/K.
$$

**Proof.** Sample one pair independently for each position from the given
distribution. Start with the yes member of each pair. Sample a random tape. The
subset $T$ of tags whose completed assignments pass the filter is fixed before
we choose a prefix.

Choose $k$ uniformly in $1,\ldots,d$, then a uniform $k$-bit prefix. By Lemma 3
the probability that exactly one completed tag in the chosen region passes is at
most $2/d$.

Replace the nonlive positions by their no members, in a fixed order, retaining
the same random tape. Count all $m$ positions, making no change at a live
position. At the end, the test of the chosen region is precisely the isolation
event. Its probability is greater than $3/d$, since the tape is independent of
the table and prefix. Thus the sum of the $m$ expected changes is greater than
$1/d$.

One change has expectation greater than $1/K$. Fix the prefix, tape and pairs at
all positions except the one changed, preserving this strict inequality in
expectation over the remaining pair. A live position would give zero change. At
a nonlive position the supplied completions are independent of the remaining
pair. We have precisely the same function $f$ evaluated on its two members.
$\square$

There is no requirement that the procedure do well on the original table or on
any intermediate table.

## 4. One threshold for all inputs

Write $\ell$ for the common padded source length. There are at most $2^{2\ell}$
ordered pairs of yes and no sources. We need a vote that works on **all** of
them, although the experiment in Lemma 4 can depend on the distribution.

**Lemma 5.** Under Lemma 4's hypothesis, there is a list of at most

$$
(2K)(2K+1)(2\ell+1)
$$

experiments and one integer threshold such that every yes source scores below
the threshold and every no source scores at least the threshold. The score
counts votes of one, with repetitions.

**Proof.** If one side is empty, use a constant decision. Otherwise give each
pair integer weight one. Put $U=2K$ and $M=U(U+1)$. Choose the experiment of
Lemma 4 for the distribution proportional to the current weights. Append it and
multiply each weight by the indicated factor.

| Vote on $N$ | Vote on $Y$ | Factor    |
| ----------- | ----------- | --------- |
| 1           | 0           | $U^2$     |
| 0           | 1           | $(U+1)^2$ |
| Equal votes |             | $M$       |

If the probabilities of the first two rows are $p_+$ and $p_-$, the weighted
mean factor is

$$
M-U(p_+-p_-)+p_- < M-1.
$$

This follows from $p_+-p_->1/K$ and $p_-\le1$.

After $j=M(2\ell+1)$ experiments the total weight is less than
$2^{2\ell}(M-1)^j<M^j$. For the last inequality use $(1-1/M)^M\le 1/2$. A pair
on which the no source did no better than the yes source would have weight at
least $M^j$, since the first two factors multiply to $M^2$. Thus every no score
is greater than every yes score. Use the minimum no score as threshold.
$\square$

This construction chooses experiments using weights over all pairs. We charge
for the list in the circuit size. We have no polynomial-time algorithm for
finding the list.

### 4.1 Cost of an experiment

Write $D(s,q)$ for the minimum size of a Boolean circuit deciding whether an
$s$-bit description of a circuit on $q$ bits is satisfiable. Reject malformed
inputs. Let $H=s+d+m+2$. We will use sources with $q\le s$ and
$\ell\le H^{O(1)}$.

The table, witnesses and random tape in one experiment have total length
polynomial in $H$. The circuit that assembles the description, runs the
procedure and evaluates the resulting filter on the prescribed completion of a
given tag also has size polynomial in $H$. In particular an output circuit can
be interpreted by a universal circuit with polynomial overhead. The remaining
question is whether exactly one tag passes a Boolean circuit of description
length at most $H^A$ on **$d$ bits**, for a fixed $A$.

There are two options.

1. Test all $2^d$ tags. Keep a counter capped at two.
2. Use a SAT circuit for the $d$ tag bits. If no tag passes, return zero.
   Otherwise recover one by querying whether its prefix extends, successively
   fixing the bits. Use one last query excluding that tag. Keep the same $d$
   inputs in every query by adding the constraints as gates. A positive initial
   answer and a negative last answer give one vote.

Every query is formed from the original tag circuit, a prefix or one forbidden
word. Include their descriptions in the choice of $A$ and pad to a common
length. In the second option the circuit for a later query reads the earlier
reply wires. This costs at most $d+2$ copies of the smaller SAT circuit, even
when a reply is reused many times.

### 4.2 From a unique witness to any witness

We give the
[Valiant–Vazirani argument](https://ics.uci.edu/~vazirani/ValVaz.pdf) with the
input length kept explicit. For a nonempty set $S$ of $q$-bit solutions take
$j=\lfloor\log |S|\rfloor+2$. Then $j\le q+2$ and $1/4\le |S|/2^j\le 1/2$.

Take a random $j$ by $q$ binary Toeplitz matrix $T$ and an independent uniform
$j$-bit vector $v$. The hash $x\mapsto Tx+v$ is pairwise independent. Indeed for
nonzero $z$ take the first nonzero position of $z$. Its contribution in the
successive rows of $Tz$ uses a fresh diagonal each time, with all other
contributing diagonals earlier in the same order. Thus $Tz$ is uniform. Adding
$v$ makes each individual image uniform independently of the difference.

Let $Z$ count solutions sent to zero. Put $\mu=|S|/2^j$. Then

$$
\Pr[Z=1]\ \ge\ \mathbb E[Z-Z(Z-1)]
\ \ge\ \mu-\mu^2\ \ge\ 3/16.
$$

For each $j=0,\ldots,q+2$ take $6(s+1)$ independent hashes. At the right $j$ the
chance of missing a particular satisfiable input is at most
$(13/16)^{6(s+1)}<2^{-s}$. A union bound gives **one fixed list** working on all
descriptions at this length. Conjoin each hash test with the original circuit.
This changes no input count. An unsatisfiable input stays unsatisfiable in every
case. A satisfiable input has at least one uniquely satisfiable restriction.
Take the OR of the promised decisions, allowing arbitrary answers on the
remaining satisfiable restrictions.

Ordinary XOR gates give polynomial description length. When the procedure's
guarantee uses description length, we use a tighter estimate. For every fixed
$\eta>0$ a padded source length $\ell=O_\eta((s+2)^{1+\eta})$ suffices.
Multiplication by a Toeplitz matrix takes consecutive coefficients of a
polynomial product over $\mathbb F_2$ with one input fixed. To see the size
bound, choose a large fixed integer $h$, extend the field to have at least
$2h-1$ elements and split each polynomial into $h$ equal blocks. View these
blocks as coefficients in a second variable. Evaluation at $2h-1$ points,
recursive products, interpolation, and adding the shifted coefficients back give
a gate count satisfying

$$
T(N)\le (2h-1)T(N/h)+O_h(N)
$$

on lengths padded to powers of $h$. Each field operation has constant cost for
fixed $h$. Choose $h$ with $\log_h(2h-1)<1+\eta/2$. The logarithmic wire-index
overhead fits in the remaining exponent.

### 4.3 The recurrence

**Theorem 6.** Use $q\le s$, $1\le b\le d$, $r=\lceil d/b\rceil$, $m=b2^r$,
$H=s+d+m+2$. Suppose that on the final tables of §2 using the source lengths of
§4.2 the pruning procedure succeeds with probability greater than $3/d$. Then
for one fixed integer $A\ge2$,

$$
 D(s,q)\le H^A\bigl(1+\min\{2^d,D(H^A,d)\}\bigr).
 \tag{1}
$$

The exponent is independent of $s,q,d,b$. It can depend on the procedure and the
fixed choice of source encoder.

**Proof.** Combine Lemma 5, the two implementations of each vote, and the fixed
hash list. Include the polynomially many copies of each vote, all hardwired
data, comparisons and thresholding in the outside factor. Choose $A$ large
enough for both that factor and every padded query length. The input count seen
by the procedure is $n=d+bq$. The description length is polynomial in $H$. For
$b=d$ and $d\le s^{O(1)}$, the explicit compiler with the shorter source encoder
gives, for any fixed $\eta>0$,

$$
 L=O_\eta\bigl(d(s+2)^{1+\eta}\bigr).
 \tag{2}
$$

Use exponent $\eta/2$ in §4.2 and absorb the extra wire-index bits in the other
half. The source slots have one common size independent of their contents.
$\square$

## 5. Two choices of the number of blocks

### 5.1 A block for each bit

Take $b=d$. There are $2d$ slots. All the inputs on which Lemma 4 needs success
are affine by §2.

For success $c/\log L$, set $d=\lceil C\log(s+2)\rceil$. We may take
$L\le (s+2)^3$ for sufficiently large $s$ for each fixed $C$, by (2). Choose
$C>9/c$. Then $c/\log L>3/d$ and $2^d$ is polynomial in $s$. Use the first
option in (1).

For success $c/(\log n)^a$, put $d=\lceil C(\log(q+2))^a\rceil$. For
sufficiently large $q$,

$$
 n=d(q+1),\qquad \log n\le 2\log(q+2).
$$

Choose $C>3\cdot 2^a/c$. Use (1) with the second option. The new input count is
$q'=d$. Apply the same construction once more with
$d'=\lceil C(\log(q'+2))^a\rceil$. Now $d'=O((\log\log(q+4))^a)=O(\log(s+2))$.
Use the first option at that step. Just two polynomial increases of the
description length have occurred. Bounded input counts can always be handled by
direct enumeration. This proves Theorem 1 since Boolean circuit satisfiability
is NP-complete and one may combine the circuits for all $q\le s$ at polynomial
cost. $\square$

### 5.2 One block for the entire tag

Take $b=1$. We have $m=2^d$ slots and $n=q+d$. We can afford all these slots
when $d=o(q)$, since the goal is now a subexponential bound.

For a guarantee $p(n)$ with $np(n)\to\infty$, let

$$
 B_q=\min_{q\le j\le 2q} j p(j),\qquad
 d=\max\{1,\lceil 7q/B_q\rceil\}.
$$

Since $B_q\to\infty$, for sufficiently large $q$ we have $1\le d\le q$ and
$d=o(q)$. Thus

$$
 p(q+d)\ge B_q/(2q)>3/d .
$$

Use the first option in (1). The entire cost, including compiling the $2^d$
sources and taking all votes, is bounded by $(s+2)^{O(1)}2^{O(d)}$. The choice
of $d$ is nonuniform. No computation of the lower bound $p$ is required. This
proves Theorem 2. $\square$

In particular, for $p(n)\ge c n^{-\delta}$ with $0<\delta<1$, the same proof
gives $(s+2)^{O(1)}2^{O(q^\delta)}$. The input promise needed here includes
graphs of arbitrary lists of unique witnesses. Affineness of the projection onto
the tags need not imply affineness of the graph.

## 6. Intermediate success probabilities

For fixed $c>0$ and $0<\delta<1$ we obtain the following upper bounds on SAT
circuit size. The variable $s$ is the original description length.

| Required success              | Inputs needing the guarantee | Size bound                                           |
| ----------------------------- | ---------------------------- | ---------------------------------------------------- |
| $c n^{-\delta}$, $\delta<1/2$ | Affine                       | $2^{(\log s)^{O(1)}}$                                |
| $c L^{-\delta}$, $\delta<1/2$ | Affine                       | $2^{O(s^\beta)}$ for any $\delta/(1-\delta)<\beta<1$ |
| $c n^{-1/2}$                  | General                      | $2^{2^{O(\sqrt{\log s})}}$                           |
| $c n^{-\delta}$, $\delta>1/2$ | General                      | $2^{s^{2-1/\delta}(\log s)^{O(1)}}$                  |

### 6.1 The affine cases

For the first row choose $\delta/(1-\delta)<\beta<1$, $d=\lceil q^\beta\rceil$,
$b=d$. Since $n=d(q+1)$ and $\beta>\delta(1+\beta)$, we have $d c n^{-\delta}>3$
for all large $q$. Apply (1) recursively. The next input count is at most
$q^{(1+\beta)/2}$ for sufficiently large $q$. Thus $O(\log\log(s+4))$ iterations
reach a bounded input count.

If $s_i$ denotes the description length at the current step, $s_{i+1}=H_i^A$ is
at most $(s_i+2)^{O(1)}$. Each step adds at most $\log(2s_{i+1})$ to the
logarithm of one plus the eventual circuit size, in addition to the cost of the
recursive call. The sum of these logarithms over $O(\log\log(s+4))$ steps is
$(\log(s+2))^{O(1)}$.

For the second row use $d=\lceil s^\beta\rceil$ and again $b=d$. Choose $\eta>0$
small enough that $\beta>\delta(1+\eta+\beta)$. By (2), $d c L^{-\delta}>3$ for
large $s$. Enumerate the tags directly.

### 6.2 Sharing a block across a digit

For the remaining rows set $\alpha=\delta/(1-\delta)\ge1$. Fix a digit length
limit $R$, to be chosen from the **original** length $s$. At a recursive call
with $q>2R$ choose

$$
 d=\max\{R,\lceil D(q/R)^\alpha\rceil\},
 \qquad b=\lceil d/R\rceil .
$$

Here $D\ge1$ is a constant large enough that $c3^{-\delta}D^{1-\delta}>3$. Our
actual digits have length at most $R$. Since $b\le2d/R$ and $q\ge R$,

$$
 n\le 3dq/R,\qquad
 d c n^{-\delta}\ge c3^{-\delta} d^{1-\delta}(R/q)^\delta>3.
$$

Use the recursive option in (1) and stop by exhaustive search once $q\le 2R$.
With the choices below, $d\le q$ for sufficiently large original length. Since
$m\le d2^R$, there is a fixed constant $C$ such that

$$
 \log(s_{i+1}+2)\le C\bigl(\log(s_i+2)+R\bigr).
$$

After $j$ recursive calls, including the final enumeration, the logarithm of one
plus the total size is at most $C_1^{j+1}(\log(s+2)+R)$ for a fixed $C_1$. This
counts the growth in all previous descriptions on each call.

If $\alpha=1$ choose $R=\lceil 2^{\sqrt{\log(s+2)}}\rceil$. At a step that
continues past the next input count, that count is at most $2Dq/R$. We therefore
take $O(\sqrt{\log(s+2)})$ steps, giving the third row.

For $\alpha>1$ put $\lambda=1-1/\alpha=2-1/\delta$. Choose
$R=\lceil C_2s^\lambda\rceil$ with $C_2^\alpha\ge 4D$. If the new input count
$q'$ exceeds $2R$, then

$$
 \frac{q'}s\le \frac12\left(\frac qs\right)^\alpha .
$$

While the calls continue the ratio is at most $2^{-(\alpha^j-1)/(\alpha-1)}$
after $j$ steps. Thus $O(\log\log(s+4))$ calls suffice. The resulting factor
$C_1^{j+1}$ gives the polylogarithm in the last row. $\square$

## 7. What prevents a uniform conclusion?

Even a deterministic procedure with success one would only **print a circuit**
accepting the selected witness. Finding that witness could take longer. Our use
of advice occurs in two places. Lemma 5 chooses the experiments and their
threshold. Section 4.2 fixes a common hash list. The following example tests how
much we can hope to prove by a relativizing argument.

**Proposition 7.** There is an oracle $A$ relative to which a uniform
deterministic polynomial-time procedure prunes every satisfiable oracle circuit
to exactly one assignment, yet $\mathrm P^A\ne\mathrm{NP}^A$.

**Proof.** Use two disjoint parts of $A$. The first decides a fixed ordinary
PSPACE-complete problem. The second has at most one marked string at each of the
lengths $a_1=2$, $a_{i+1}=2^{a_i}$. Other lengths are empty. A query specifies
which part to use. Charge for every query bit. This is a variant of the
[one-mark construction](../knowing/the_cost_of_knowing_what_must_be_true.md#184-how-much-better-than-a-random-guess).

First consider pruning, for **any** choice of marks. Given a circuit of length
$L$, all its oracle queries have length at most $L$. All eligible lengths except
the largest within reach can be learned by enumeration, since each of those
lengths is at most $\log L$. If no length is within reach there is no unknown
part.

For any hypothesis about the last length, including that it is empty, find the
lexicographically first satisfying assignment or determine that there is none
under that hypothesis. This is polynomial time with the first oracle. The
hypothetical calculation can enumerate assignments in polynomial space,
simulating the fixed PSPACE problem and using the given data about marks. It
needs no query to the actual unknown part. The bits of the first assignment can
be obtained by separate decision queries.

Start with the empty hypothesis.

1. If a first assignment exists, run the circuit on it with the real oracle. If
   it still works, retain just that assignment. If it fails, the two evaluations
   first differ on a query to the mark. We now know the full relevant oracle.
   Retain just the actual first solution, or none if there is none.
2. If the empty hypothesis has no solution, print a circuit that checks its
   proposed assignment with the real oracle. Every accepting evaluation must
   encounter the mark, since otherwise the empty hypothesis would give the same
   answers. Use the mark found in the evaluation to compute the actual first
   solution, and keep the proposed assignment exactly when it is that solution.

The second step can be unrolled as a polynomial-size oracle circuit on the
original inputs. Its construction needs no prior knowledge of the mark.

Finally choose the marks by diagonalizing against the clocked deterministic
polynomial-time oracle machines, as in the
[Baker–Gill–Solovay method](https://cse.ucdenver.edu/~cscialtman/complexity/Relativizations%20of%20the%20P%3DNP%20Question%20%28Original%29.pdf).
The unary language asking if there is a mark at the input length belongs to
$\mathrm{NP}^A$. For each machine take a fresh eligible length $a$ so large that
its clock on $1^a$ is less than $2^a$. Leave all intervening undecided lengths
empty. Run it with no mark at $a$. If it accepts, leave the length empty. If it
rejects, mark one unqueried string. Later eligible lengths are out of reach. The
machine errs in either case. $\square$

This oracle also explains why a witness found **inside** the evaluation of a
proposed answer can be more useful than a hint available before the search. The
problem of
[logarithmic membership comparability](../comparability/one_wrong_answer_sheet.md)
asks for a wrong answer vector before the witnesses are known. Its deterministic
polynomial-time version implies $\mathrm P=\mathrm{NP}$.

## 8. When does the polynomial-size implication relativize?

We now allow all the circuits, including the pruner, its output and the SAT
decider, to query the same oracle $A$. A query costs at least its length in the
explicit description, and at most polynomial overhead to simulate on a machine.
The oracle may be chosen adversarially. The test is whether the implication
holds for **every** oracle. A negative answer leaves the ordinary implication
open.

Let $g$ be a nondecreasing integer function with $g(0)=0$, $1\le g(v)\le v$ for
$v\ge1$, computable in polynomial time on unary inputs. Write $g^{[j]}$ for
$j$-fold composition, starting with $g^{[0]}(v)=v$.

**Theorem 8.** Consider the implication that a randomized nonuniform
polynomial-size procedure with success $\Omega(1/g(v))$ on affine inputs gives
$\mathrm{NP}^A\subseteq\mathrm P^A/\mathrm{poly}$. The parameter $v$ has two
possible meanings.

1. For $v=L$ (description length), the implication holds for every oracle
   exactly when $g(L)=O(\log(L+2))$.
2. For $v=n$ (witness length), suppose in addition $g((v+2)^2)+2\le(g(v)+2)^C$
   for some constant $C$. The implication holds for every oracle exactly when
   there are fixed integers $j,a$ with

$$
 g^{[j]}(v)+2\le(\lfloor\log v\rfloor+2)^a
 \quad\text{for all sufficiently large }v.
 \tag{3}
$$

In each negative case there is an oracle with **uniform** randomized pruning at
the stated rate on **all** satisfiable inputs. In that world
$\mathrm{PSPACE}^A=\mathrm{UP}^A$, yet a language in this class escapes
polynomial-size oracle circuits even on average at infinitely many lengths. Here
UP requires at most one accepting computation per input.

For instance, any fixed rational $0<\delta<1$ gives a negative case with
$g(n)=\lceil n^\delta\rceil$. The positive cases go beyond inverse powers of the
logarithm. Even a denominator of $2^{\lfloor\log\log n\rfloor^2}$ for large $n$
satisfies (3) after two iterations. At small lengths use any nondecreasing
extension between one and $n$. The condition about squaring allows polynomial
changes of the argument at a polynomial cost in the value.

### 8.1 The positive direction

All of (1) holds relative to $A$. The compiler copies oracle gates, and the test
circuit may also query $A$. To evaluate a printed oracle gate of variable query
length, one may query at every possible length and select the indicated answer.
The arithmetic and counting proofs hold for the actual truth tables in this
world. Part 1 now follows from Theorem 1.

For part 2, observe first that for every $k$ there is an $e$ such that

$$
 x+2\le (y+2)^k\quad\Longrightarrow\quad g(x)+2\le(g(y)+2)^e.
 \tag{4}
$$

Use monotonicity and repeat the squaring condition until the exponent covers
$k$. If (3) holds, then $g(x)=x^{o(1)}$ for unbounded $g$, with bounded $g$
harmless. Indeed, suppose $x+2\le (g(x)+2)^k$ infinitely often for some $k$. By
(4), on those inputs each fixed iterate still satisfies
$x+2\le (g^{[j]}(x)+2)^{k_j}$ for some fixed $k_j$. This contradicts (3).

Use $b=d$ and $d=(g(q)+2)^e$ in (1). For each fixed $e$ we eventually have
$d\le q+1$. Choose $e$ large enough that $d> (3/c)\,g((q+1)d)$ by (4), where the
success guarantee is $c/g(n)$. In fact, $(q+1)d+2\le(q+2)^2$, and increasing the
exponent absorbs $3/c$.

Each iteration replaces the current witness length $q$ by $(g(q)+2)^e$. By (4) a
fixed number $j$ of such jumps gives a value at most a fixed power of
$g^{[j]}(q)+2$. Thus (3) brings the length down to a power of $\log q$. One more
jump brings it down to $O(\log q)$ by the subpower bound. At any bounded length
we may finish directly. Only constantly many polynomial increases in the
original description length have occurred.

### 8.2 A pruning service for the negative direction

Here is what the oracle stores. We use disjoint prefixes for three types of
entries. A probe asks whether an entire proposed value is correct. The value of
an entry may depend on entries with strictly shorter addresses.

- For every binary $x$ of length $l\ge1$ store a bit $h(x)$ at a hidden location
  of $l$ bits. A proposal gives both the location and the bit. The address has
  length greater than $l$.
- Use the same format for the value of a fixed universal $\mathrm{PSPACE}^A$
  problem on $x$. Use a unary space bound, count the oracle tape against it and
  reject computations exceeding their space or configuration bounds. On an
  $l$-bit input the problem only sees queries of length at most $l$. Thus its
  value can be defined before its storage location is used. Every
  polynomial-space machine reduces to this problem by supplying a large enough
  bound.
- A circuit description $C$ of length $L$ with $n\ge1$ input bits has a
  **selector**. Put $u=g(L)$ in part 1 or $u=g(n)$ in part 2. Omit the entry if
  $u>n$. Otherwise let $K=2^u$. If the circuit has at least $K$ solutions, list
  its first $K$ solutions in lexicographic order. If it has fewer, list the
  first $K$ strings of length $n$. Store one member, specified by an index in
  the list. A proposal gives the entire string. The address contains $C$, is
  padded to length at least $(L+1)^2$, and has length polynomial in $L$.

Unused queries return zero. The truth of a circuit depends only on answers at
lengths at most $L$. Every selector list therefore exists when its index is
used. Each list has distinct entries. Given all shorter data, its chosen value
determines its index.

Both the language $h$ and the universal problem are in $\mathrm{UP}^A$ by
guessing just the location of a one. The complement works the same way.
Deterministic polynomial space can enumerate nondeterministic polynomial-time
paths, so $\mathrm{PSPACE}^A=\mathrm{UP}^A$.

The pruning algorithm tosses a fair coin. On one outcome it conjoins $C$ with
the selector query, using a false predicate if the entry is absent. On the other
it uses §4.2, choosing a row count in $2,\ldots,u+1$, each with probability at
least $1/(2u)$. This is possible using $\lceil\log u\rceil$ random bits and
mapping surplus codes to the first count. For at least $2^u$ solutions the first
branch always succeeds. With fewer but at least one, the right row count is
available on the second branch. The success probability is at least $3/(64u)$,
**for every way of filling the oracle**. At zero input bits return the original
circuit.

### 8.3 What a probe costs

We choose the data in stages. At stage $k\ge1$ take a fresh length $l$, larger
than every address fixed so far. We will defeat each predictor of description
length at most $M=l^k$ making at most $M$ oracle queries of length at most $M$
per input. We can use a fixed interpreter for clocked machines with advice, or
encodings of circuits. There are at most $2^{M+1}$ descriptions including
advice. Evaluate a given predictor on **all** $N=2^l$ inputs of length $l$.

Use a finite book of addresses through length $M$, enlarging the cutoff if
necessary to include the locations at length $l$. The $N$ bits $h(x)$ at length
$l$ are independent and uniform. Other base bits are fixed. An entry with a free
index has an independent uniform choice from $D$ possibilities. At a bit entry
this index specifies the location. At a selector it specifies the position on
the list. We will fix **indices** at some selectors and simulate their values.
This distinction matters since the lists can change when the base bits change.

A probe of a free entry costs $1/D$. Suppose that on every path of a
deterministic computation the sum of these costs is at most $p$. If a predicted
table can be successful on at most $B$ possible truth tables, then

$$
 \Pr[\text{success}]\le \frac{B}{2^N}\exp(p).
 \tag{5}
$$

To prove (5), at a transcript keep the product of the index counts for entries
whose values have yet to be learned. At a leaf, for a given truth table the
remaining indices determine the entire world. Reconstruct in increasing address
length, using the recorded hits to infer the other indices. An entry whose index
was fixed in advance needs no reconstruction choice.

A miss leaves the product as an upper bound. A hit on a new entry divides it by
$D$, since the proposed value now gives the whole entry. At an already learned
entry there is just one possible branch. Thus the total factor for a probe is at
most $1+1/D\le\exp(1/D)$. Induct on the tree with the remaining cost budget,
then multiply by $B$ and divide by the initial number of worlds. This also
proves the bound when entries are read in reverse order of their dependencies.

At the first two kinds of entries with index strings of length at least $l$,
leave the locations free and pay at most $2^{-l}$. At shorter lengths fix the
locations. The bits there are independent of the fresh data, since they need
only queries shorter than $l$. Similarly a selector with $L<l$ has a fixed
answer after completing the shorter lengths. The choice of free selector indices
with $L\ge l$ is the remaining issue.

### 8.4 Measuring success in description length

If $g(l)/\log(l+2)$ is unbounded, take $l$ arbitrarily large with
$g(l)>8k\log l$. Leave every remaining selector index free. A probe there costs
$2^{-g(L)}\le l^{-8k}$. The cost of the entire computation on all inputs is at
most $p=NMl^{-8k}$, since $2^{-l}\le l^{-8k}$ for large $l$.

### 8.5 Measuring success in witness length

Now the circuit described by a long query might have very few witness bits. Its
selector could be easy to guess. For those entries we fix the **index** and
simulate the answer by trying all assignments. To control recursion we put the
circuits into size ranges.

Choose a fixed $H$ with $2^H>k$. Define

$$
 t_0=\lfloor l/4\rfloor,\qquad
 t_{i+1}=\lfloor g(t_i)/4\rfloor .
$$

When (3) fails we can take arbitrarily large $l$ with $t_H>(\log l)^2$. Indeed
$l+2\le(t_0+2)^3$ and $g(t_i)+2\le(t_{i+1}+2)^3$. Applying (4) inductively gives
a fixed $e_H$ with

$$
 g^{[H]}(l)+2\le(t_H+2)^{e_H}.
$$

An eventual bound $t_H\le(\log l)^2$ would therefore give (3).

For $0\le i<H$, range $i$ consists of selectors for circuits with

$$
 l^{2^i}\le L<l^{2^{i+1}} .
$$

These cover all remaining selectors a predictor can address. In range $i$, leave
the index free when $n>t_i$ and fix it otherwise. We prove by induction that
each question up through range $i$ can be answered at total probe cost at most
$2^{-2t_{i+1}}$. The initial bound before range zero is $2^{-2t_0}$.

A free selector in the current range costs at most
$2^{-g(t_i)}\le 2^{-4t_{i+1}}$. For a fixed index, evaluate $C$ on all at most
$2^{t_i}$ assignments and use the index on the resulting list. Each evaluation
makes at most $M$ queries. Every selector queried inside $C$ has circuit length
strictly less than $\sqrt L$, by the padding of addresses. It belongs to an
earlier range or has a fixed answer.

Consequently the simulation costs at most

$$
 M 2^{t_i}2^{-2t_i}=M2^{-t_i}\le 2^{-2t_{i+1}}.
$$

The last inequality uses $\log M=k\log l\le t_i/2$ for sufficiently large chosen
$l$, and $4t_{i+1}\le t_i$. This proves the induction. The simulation can use
arbitrary time between probes. Its cost over all $N$ inputs is at most
$NM2^{-2t_H}\le NMl^{-8k}$.

### 8.6 Defeating the advice

In either construction take $\epsilon=l^{-k}$. For a fixed predicted table the
number $B$ of truth tables agreeing on at least a $1/2+\epsilon$ fraction of
inputs is at most $2^N\exp(-\epsilon^2 N/2)$. For example, under uniform
independent bits give each agreement weight $1+\epsilon/2$ and each disagreement
weight $1-\epsilon/2$. The product has expectation one. On the specified event
its logarithm is at least $\epsilon^2N/2$ by $\ln(1+x)\ge x-2x^2$ for
$|x|\le1/2$.

Using (5) and summing over descriptions, the chance of **any** successful
predictor at this stage is at most

$$
 2^{M+1}\exp\!\left(NMl^{-8k}-\epsilon^2 N/2\right)<1
$$

for large chosen $l$. Thus some assignment of all the choices defeats every
predictor in the stage. Fix the answers through the cutoff and increase $k$. A
later stage leaves those answers unchanged. Since descriptions and query bounds
of any polynomial-size circuit family fit at every sufficiently late stage, $h$
is outside $\mathrm P^A/\mathrm{poly}$. This proves Theorem 8. $\square$

The two parts give separate oracles. In the witness-length case the negative
result applies to any fixed positive inverse power of $n$, since a smaller
positive rational exponent already gives that case. This precludes a
relativizing proof of the corresponding polynomial-size conclusion. The
quasipolynomial and subexponential upper bounds in §§5–6 are consistent with it.

## 9. Verification and scope

The [Lean project](../knowing/lean/README.md) checks the finite reduction. Its
main theorem [`Isolation.decide_all`](../knowing/lean/Knowing/Toeplitz.lean)
takes a source encoding for conjoining a Toeplitz test, a finite set of
descriptions and the assumed success inequality. It concludes that a common hash
list and a common threshold on a short list of experiments decide existence for
**every** input, including inputs with many solutions.

- [TagPrefixes](../knowing/lean/Knowing/TagPrefixes.lean) proves Lemma 3.
- [TagCircuit](../knowing/lean/Knowing/TagCircuit.lean) and
  [TagSwitch](../knowing/lean/Knowing/TagSwitch.lean) prove that the votes can
  be evaluated with the changed witness omitted.
- [HybridVotes](../knowing/lean/Knowing/HybridVotes.lean) and
  [Isolation](../knowing/lean/Knowing/Isolation.lean) prove Lemmas 4–5 using
  integer weights.
- [TagBlocks](../knowing/lean/Knowing/TagBlocks.lean) verifies the digit
  construction and the affine identity for binary digits.
  [Toeplitz](../knowing/lean/Knowing/Toeplitz.lean) uses the pairwise
  independence and isolation bounds in
  [Cslib Frontier](https://github.com/cslib-community/cslib-frontier/tree/7c25159ebb6c524deab1ccb0128ec99b9b4c1baf/CslibFrontier/Probability).

The [executable checks](../knowing/experiments/check_isolation.py) enumerate all
65,812 sets of tags on one through four bits. They also check 44,584 source
replacements with one-bit witnesses and exact Toeplitz counts on all 273
nonempty sets of strings of one through three bits.

For Theorem 8, [SuccessScale](../knowing/lean/Knowing/SuccessScale.lean) checks
(4), the subpower argument, the fixed number of calls and the existence of
arbitrarily large cutoffs for §8.5.
[ProbeCost](../knowing/lean/Knowing/ProbeCost.lean) checks (5).
[QueryBands](../knowing/lean/Knowing/QueryBands.lean) and
[HiddenSelectors](../knowing/lean/Knowing/HiddenSelectors.lean) check the
recursive probe cost and the simultaneous finite bound against advice.

The circuit implementation costs, remaining asymptotic estimates and oracle
construction are mathematical arguments in this paper. The finite Lean theorem
leaves the success inequality as a hypothesis. We have no procedure attaining
those improved success guarantees and no unconditional separation of P from NP.
