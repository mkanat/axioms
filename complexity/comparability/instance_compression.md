# OR and AND Compression Without Advice

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Suppose a deterministic polynomial-time algorithm compresses $t$ instances of an
NP-hard problem into $O(t\log n)$ bits from which one can tell whether **any**
of the instances are positive. Here $n$ is the bit length of each instance and
$t$ is polynomially bounded in $n$. Then $\mathrm{NP}=\mathrm{coNP}$. The same
conclusion holds if we replace “any” by “all.” The decoder can be an arbitrary
set. Only two adjacent answer counts have to be distinguished.

We prove a structural statement. Unless $\mathrm{NP}=\mathrm{coNP}$, at
infinitely many lengths there are polynomially large sets of negative instances
on which the compressed output determines the entire input set, given its size.
The polynomial can be prescribed. One set works simultaneously for every sublist
size and ordering. We can require all instances in it to belong to a single
class of a polynomial equivalence relation.

Two different input sets with a common output give a short proof that a
particular answer vector is impossible. We use such proofs to certify
unsatisfiability. This gives uniform consequences for OR- and
AND-cross-compositions followed by polynomial compression, including polynomial
kernels. The [Lean proof](../knowing/lean/Knowing/ExactCompression.lean)
includes the polynomial clocks and the equality of the language classes.

## 1. A collision on six questions

Let $a,b,c,d,e,f$ be six distinct instances of the same decision problem.
Suppose a compression algorithm produces the same string on the triples

$$
    (a,b,c) \qquad\text{and}\qquad (c,d,e).
$$

For an OR-compressor this rules out the answer vector

$$
    (0,1,0,0,0,0).
$$

If $b$ were the only yes, one triple would have one yes and the other none. For
an AND-compressor the very same collision rules out

$$
    (1,0,1,1,1,1).
$$

Checking the two computations requires no information about which answers are
right. It doesn't even require knowing how to interpret the output string. The
sixth question need never be used.

Why should there be a collision? The six positions give twenty triples in
increasing order. At most fifteen binary strings have length less than four,
including the empty string. So three output bits suffice to force a collision.
It can be any collision. We choose a position in the difference **after** seeing
the two triples.

For large batches finding two such triples, or two such sets of size $t$, might
be hard. We only have to **check** the pair. The main issue is how to use a
proof which rules out one very particular answer vector on a batch of our own
choosing.

### 1.1 The hypotheses

Write $D(x)\in\{0,1\}$ for membership in a binary language $D$ which is NP-hard
under deterministic polynomial-time many-one reductions. Choose one
**exceptional bit** $b$. Use $b=1$ for OR and $b=0$ for AND. An exception is an
input with $D(x)=b$.

Let $F$ be one deterministic algorithm on explicitly delimited lists, running in
time polynomial in the total encoded length. On each allowed nonempty list it
must distinguish

- no exceptions, and
- exactly one exception.

More precisely, some set $B$ contains the output in the second case and excludes
it in the first. For AND we take $B$ to be the complement of the usual target.
There is no requirement on the answer with two or more exceptions. We can even
allow the target to depend on the common input length, equivalence class and
arity, since every comparison below fixes all three.

By default the allowed lists consist of distinct $n$-bit strings for any $n$,
all in one equivalence class, in any order. The relation is decidable in
polynomial time and the strings of length at most $n$ meet polynomially many
classes. Taking just one class removes the restriction. We can also restrict to
a set of allowed lists recognizable in polynomial time, for example by testing
for a prescribed arity. Theorem 1 specifies which lists must be allowed for its
conclusion.

All logarithms have base two. Put $\lambda(n)=\lceil\log(n+2)\rceil$.

**Theorem 1 (compression).** Fix a polynomial $p$ and a constant $c$. Suppose
that for each sufficiently large $n$ there is some $1\le t\le p(n)$ for which
every list $l$ of $t$ distinct, equivalent, negative $n$-bit strings is allowed
and satisfies $|F(l)|\le c\,t\lambda(n)$. Then $\mathrm{NP}=\mathrm{coNP}$.

The arity achieving the size bound need not be computable. If correctness is
only guaranteed at one arity, legality at that arity must be recognizable. If
correctness holds at every arity, there is no need to recognize which one
achieves the size bound. The length bound concerns only all-negative lists even
in the AND case. For $t\ge2$ such a list then lies outside the two promised
answer counts.

**Theorem 2 (recovering sets).** Suppose $\mathrm{NP}\ne\mathrm{coNP}$. For
every polynomially bounded $m(n)$, at arbitrarily large lengths $n$ there is a
set $U$ of $m(n)$ distinct, equivalent, negative $n$-bit strings with the
following property. For any two allowed lists of the same length drawn without
repetitions from $U$, equality of the outputs implies equality of their
underlying sets.

In particular, if all lists at arity $t$ are allowed, they require at least
$\binom{m(n)}t$ different outputs on $U$. This is unique determination given the
family and arity. We make no claim about the time to recover the set.

**Proof of Theorem 1 from Theorem 2.** Round $c$ up to a nonnegative integer.
Apply Theorem 2 with

$$
    m(n)=\lceil p(n)\rceil\, 2^{c\lambda(n)+1}.
$$

This is polynomially bounded. For the successful $t$ take $t$ disjoint blocks of
$2^{c\lambda(n)+1}$ members each and choose one string from each block. This
gives $2^{t(c\lambda(n)+1)}$ different sets. Fewer than this many binary strings
have length at most $c\,t\lambda(n)$, since $1+2+\cdots+2^L=2^{L+1}-1$.
$\square$

### 1.2 Related results

[Fomin and Golovach](https://arxiv.org/abs/2612.25558), in a preprint submitted
December 15, 2026, prove the same uniform class consequence for deterministic
OR- and AND-distillation and for polynomial compression after either
cross-composition. Their [Theorems 1–4](https://arxiv.org/pdf/2612.25558#page=4)
overlap with Corollaries 4–5 here, including the application to bounds on the
degree of a compression. Their proof also uses collisions to justify deletions.
They additionally treat lossy kernels under hypotheses on the solution lifting
procedure.

For comparison, their quantitative bound allows
$t^{1-\delta}\operatorname{poly}(n)$ output bits on lists of all lengths, for
fixed $\delta>0$. Theorem 1 here uses $O(t\log n)$ bits on all-negative lists at
just one polynomially bounded arity per length. Taking $t$ to be a sufficiently
large power of $n$ converts their length hypothesis into this one. Under
$\mathrm{NP}\ne\mathrm{coNP}$, Theorem 2 gives a single negative family at each
of infinitely many lengths on which distinct subsets of equal size must have
different outputs whenever their lists are allowed.

[Fortnow and Santhanam, Theorem 3.1](https://www.sciencedirect.com/science/article/pii/S0022000010000917)
showed that deterministic OR-SAT compression implies
$\mathrm{coNP}\subseteq\mathrm{NP/poly}$. A string of advice may then help a
verifier check unsatisfiability on every input of a given length. The
[OR-compression theorem in Cslib Frontier](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Complexity/Parameterized/Distillation.html)
gives this conclusion with a polynomial equivalence relation and fewer than $t$
output bits on $t$ equivalent instances.

[Drucker, Theorem 7.3](https://people.csail.mit.edu/andyd/newlimits.pdf#page=38)
obtained nonuniform reductions to perfect zero knowledge for error-free OR
compression in the $O(t\log t)$ range. His
[Theorem 9.16](https://people.csail.mit.edu/andyd/newlimits.pdf#page=70) gives a
uniform $\mathrm{NP}\subseteq\mathrm{coAM}$ consequence for sufficiently strong
OR or AND compression of SAT, even allowing error.
[Dell, Theorem 1](https://arxiv.org/pdf/1405.4472#page=3) gives an explicit
formulation with sets of equal-length inputs and the promise of at most one
exceptional input. His theorem permits randomized compression and gives
nonuniform conclusions.

We obtain a verifier with **no advice and no random coins** for the
deterministic hypothesis above. The proof here uses exact equality of outputs of
reproducible computations. An accidental equality on two chosen random tapes of
a bounded-error compressor would not have this force. We will return to this
distinction in §6.

## 2. What an unsatisfiability proof can ask for

For a list $q_1,\ldots,q_M$ a **singleton exclusion** at $i$ asserts that it is
impossible to have

$$
    D(q_i)=b,\qquad D(q_j)=1-b\quad(j\ne i).
$$

The word “singleton” refers to positions in the list. Equal questions at two
different positions already exclude either position.

**Lemma 3 (certified exclusion).** Fix $b\in\{0,1\}$. Let $M(N)\ge1$ be a
polynomially bounded function computable in polynomial time on unary $N$.
Suppose there is a polynomial-time verifier which, on $M(N)$ questions of length
at most $N$, checks a proposed position and certificate. Assume

1. every verified exclusion is true on every batch, and
2. whenever all the questions are negative, some position has an accepted
   certificate of length polynomial in $N$.

Then $\mathrm{NP}=\mathrm{coNP}$.

Even in the second condition the verifier needn't know that all the questions
are negative. We prove the lemma in §§3–4. First we show exactly where it
applies.

### 2.1 Proof of Theorem 2

Fix a polynomial bound for $m$. Refine the equivalence relation by also
requiring equality of lengths. The test is still polynomial time. If $K(N)$
bounds the old number of classes up to length $N$, the new count is at most
$(N+1)K(N)$.

Suppose Theorem 2 fails. For some $N_0$, at every length $n\ge N_0$ no set of
size $m(n)$ has the stated property. Choose a nondecreasing integer polynomial
$s(N)$ at least $m(n)$ for all $n\le N$ and greater than $2^{N_0}$. Choose a
polynomial $k(N)$ bounding the refined class count. Take

$$
    M(N)=k(N)s(N)+1.
$$

The verifier in Lemma 3 first allows an exclusion by two equal questions at
different positions. Its other certificate consists of two lists of the same
positive number of positions, each with no repetition, and a position in the
first list absent from the second. Check that

1. the selected questions are all in the same refined class and distinct at
   distinct positions,
2. both lists are allowed, and
3. the outputs of $F$ on the two lists are equal.

The verifier checks all indices and runs $F$ twice. Even if the promised size
bound on the output were never satisfied, this would be polynomial time. If the
proposed position were the only exception, the two lists would have different
outputs. This proves soundness.

Now suppose that all $M(N)$ questions are negative. If there are duplicates we
are done. Otherwise one refined class has more than $s(N)$ members. Their common
length $n$ is at least $N_0$, since there are fewer than $2^{N_0}$ shorter
strings in total. Choose $m(n)$ members. By the assumed failure there are two
allowed lists of the same size on them, with different underlying sets and
identical outputs. Each set has a member missing from the other. This gives the
second kind of certificate. All its indices fit in $O(M(N)\log(M(N)+1))$ bits.

Lemma 3 contradicts $\mathrm{NP}\ne\mathrm{coNP}$. $\square$

The verifier has no table of representative negative inputs. The inputs whose
status would give meaning to a collision are supplied to the verifier by the
reduction itself.

### 2.2 A short direct proof for OR

For $b=1$ we can already prove Lemma 3. Given a Boolean circuit, keep a list of
candidate prefixes of its input, initially the empty prefix. Extend each
candidate by both bits. While at least $M(N)$ candidates remain, take that many
and for each ask whether it extends to an accepting input. Reduce each question
to $D$. One polynomial cutoff $N$ suffices because a question uses just the
circuit and one prefix. Guess a certified exclusion and delete the indicated
candidate. Reject the claimed unsatisfiability if the check fails.

No successful deletion can remove the last extendible prefix. If the circuit is
unsatisfiable, every batch is negative so there is always a successful deletion.
The list stays below $2M(N)+1$ entries. At full length check the remaining
assignments directly. This proves that circuit unsatisfiability has polynomial
certificates, as required.

For $b=0$ we would like to ask whether **another** candidate has an extension.
That question could require describing the whole current list. If the list has
size $M(N)$, we have no reason to expect the question to fit the cutoff $N$. We
need a different way of specifying an exclusion.

## 3. A list containing a common output

Here is the proof of Lemma 3 for both bits. We give the details to make the
uniformity of the conclusion explicit. The construction uses the
[common-output search argument](one_wrong_answer_sheet.md#4-from-a-list-to-an-assignment)
and the
[certified version of the pattern argument](../knowing/the_cost_of_knowing_what_must_be_true.md#173-can-a-short-proof-rule-out-a-whole-sheet)
from our previous papers.

Take a circuit $V$ with an acceptance bit and $L$ marked output bits. Let

$$
    Y=\{y\in\{0,1\}^L:\text{some accepting input has output }y\}.
$$

Different inputs giving the same output are counted just once. We want a
procedure which, with a polynomial certificate, prints a list satisfying these
rules.

- If $Y=\{y\}$, **every** successful run includes $y$ in its list.
- If $Y$ is empty, **some** successful run exists.
- On other inputs a run may fail or give an arbitrary list.

We bound both the time and the length of every list by a fixed polynomial in the
circuit description size. The verifier treats a failed run as a reason to reject
the entire certificate.

### 3.1 Why one label is enough

Take a width $r$ with $K=2^r\ge M(N)$, where $N$ will be fixed shortly.
Partition output strings by an affine map $H$ to $r$ bits. For each of $M(N)$
distinct labels $z$ ask the following NP question.

| Exceptional bit | Question about an accepting input with output $y$ |
| --------------- | ------------------------------------------------- |
| $1$             | Does one exist with $H(y)=z$?                     |
| $0$             | Does one exist with $H(y)\ne z$?                  |

Compile each question into an input to $D$. If $Y=\{y\}$ and $H(y)$ is a queried
label, exactly one answer equals $b$, at that label. So any accepted exclusion
names a label different from $H(y)$. If $H(y)$ was never queried, the conclusion
holds automatically.

If $Y$ is empty, **both** rows give only negative questions, even the inequality
row. This is why a promise of successful exclusion on negative batches suffices
for AND.

### 3.2 Keeping the list short

Grow a list of prefixes, beginning with the empty prefix. At each of the $L$
stages append both bits to each survivor. While there are at least $K^2$
prefixes, guess an affine map taking every label on the surviving prefixes.
Check this property directly, extend the map by ignoring the remaining suffix
bits, and carry out §3.1. Delete all prefixes with the excluded label.

Such a map exists. For any $K^2$ of the distinct strings choose a random binary
matrix and an independent uniform translation. The images of distinct strings
are pairwise independent and uniform. For a particular label the number of hits
has mean $K$ and variance $K(1-1/K)$. The probability of no hits is at most
$(1-1/K)/K$ by Chebyshev's inequality. Summing over labels gives a probability
strictly below one that any label is missed.

Each successful exclusion deletes at least one prefix. The list contains fewer
than $K^2$ strings after pruning and at most $2K^2$ before pruning. When the
output is unique, induction proves that its prefix survives. When there are no
outputs, a map and an accepted exclusion exist at every step. This proves all
three rules.

### 3.3 The length cutoff

Let $s\ge2$ be the description size of $V$, charging for its inputs and outputs.
Each question mentions one circuit, one matrix and translation, one label and
the chosen comparison. It omits the list of current prefixes. The reduction to
$D$ has a fixed polynomial size bound in $s+r$. For **every** $r\le s$ let $N$
be a common polynomial upper bound, for example a monotone polynomial bound
evaluated at $2s$. Now take the smallest $r\ge1$ with $2^r\ge M(N)$. This is
$O(\log s)$, so $r\le s$ for sufficiently large $s$. Smaller sizes can be
decided by a fixed finite amount of exhaustive search.

All lists, matrices and certificates have polynomial length and there are
polynomially many calls. Random matrices were used only to prove existence. The
deterministic verifier reads the matrices from the certificate and checks
coverage. This finishes the construction of the list procedure.

## 4. Proving unsatisfiability when the number of solutions is unknown

We now turn the list procedure into a certificate for circuit unsatisfiability.
The problem is that a circuit might have many accepting inputs, with no
specified common output. We manufacture such an output by guessing **how many
different prefixes** can be extended. This is a use of the
[parallel census technique](https://arxiv.org/pdf/cs/0007025#page=3).

Fix the original input count $d_0$. Put $d=\max(2,d_0)$ and keep the same
parameters throughout the proof,

$$
    h=1+\lceil\log d^2\rceil,\qquad B=2^h.
$$

At a stage the current circuit $C$ has $k\le d$ input bits. If $2^k\le B$,
evaluate it exhaustively. Otherwise let $A_j$ be the set of $j$-bit prefixes
with some accepting extension. The verifier doesn't know $A_j$.

### 4.1 Guessing the count at one level

For $1\le a\le 2B$, build a temporary circuit with $a$ independent copies of
$C$. Require all of them to accept. Require their $j$-bit prefixes to be in
strictly increasing order and output just those prefixes. Its possible outputs
are exactly the sorted $a$-element subsets of $A_j$. In particular if
$a=|A_j|>0$, there is a unique output. There can still be many witnesses for it.

First use §3 with $j=k$ and all $1\le a\le B$. Check each complete assignment in
each well-formed list entry and reject the claim of unsatisfiability if any
accepts. If the circuit has between one and $B$ accepting inputs, every
successful collection of lists detects this.

Suppose the circuit is satisfiable and has passed these checks. The first depth
$j$ with $|A_j|\ge B$ satisfies

$$
    h\le j\le k,\qquad B\le |A_j|<2B,
$$

since $|A_0|\le1$ and $|A_{j+1}|\le2|A_j|$. Try every depth and count in these
ranges, skipping counts above $2^j$. For each well-formed sorted entry returned
by §3, take its first $B$ rows as a set of prefixes at that depth.

At the correct depth and count one of the sets consists **entirely** of
extendible prefixes. There is no guarantee about any other set. This gives the
verifier a family of small sets with a useful property but no reliable choice of
which set to use.

### 4.2 A union of restrictions

If the family is empty, certify unsatisfiability. If the number of sets at any
depth is at least $2^k$, evaluate all assignments directly. The list size bound
makes this a polynomial amount of work.

At each remaining depth, cover the sets by at most $k$ affine restrictions, each
of codimension $h$. We require each set to meet at least one restriction. To
prove existence, choose a uniform surjective linear map
$H:\mathbb F_2^j\to\mathbb F_2^h$ and an independent uniform $z$. For a fixed
$B$-element set the number $Z$ of its members satisfying $Hx=z$ has mean one.
For two distinct members the chance of both surviving is

$$
    \frac{1}{B}\frac{2^{j-h}-1}{2^j-1}\le\frac1{B^2}.
$$

Indeed the kernel contains $2^{j-h}-1$ nonzero vectors, all nonzero differences
having the same chance of inclusion. Thus $\mathbb E Z^2\le 2-1/B$ and by
Cauchy–Schwarz $\Pr[Z>0]\ge1/\mathbb E Z^2>1/2$. Some restriction hits more than
half the remaining sets. Repetition proves the claim. The verifier checks the
ranks and all the incidences on the proposed cover.

Extend each restriction by ignoring the suffix. Solving its equations by
Gaussian elimination gives an affine parametrization on $k-h$ free bits. There
are at most $k^2\le d^2\le 2^{h-1}$ restrictions across all depths. Use $h-1$
selector bits to choose one, mapping unused codes to the first. Together these
maps give a circuit

$$
    G:\{0,1\}^{k-1}\longrightarrow\{0,1\}^k.
$$

If $C$ is satisfiable, at least one selected restriction hits an extendible
prefix from the true set. Every suffix of that prefix remains available.
Consequently $C\circ G$ is satisfiable. In the reverse direction every accepting
input of $C\circ G$ maps to one for $C$.

### 4.3 The clock and the quantifiers

Replace $C$ by $C\circ G$ and repeat. Each stage adds $O(d^4)$ gates for the
maps and selector, feeding **one copy** of the current circuit. There are at
most $d$ stages. Binary gate names contribute at most a logarithmic factor to
the description length. The circuits with up to $2B$ copies are temporary. Their
sizes are polynomial in the original size, independently of the length of the
lists returned. Thus the entire transcript has a fixed polynomial bound. The
verifier rejects failed checks and oversized packets.

For a satisfiable circuit every successful stage retains a solution or exhibits
one. No certificate can convince the verifier of unsatisfiability. For an
unsatisfiable circuit every temporary circuit has empty output set. The lists
are available by §3 and covers always exist, so a successful certificate exists.
We have put circuit unsatisfiability in NP. By NP-completeness and taking
complements, $\mathrm{NP}=\mathrm{coNP}$. This proves Lemma 3. $\square$

## 5. Consequences for compression and kernels

### 5.1 Distillation

An OR-distillation produces from a list of instances of $D$ a string in an
arbitrary target language exactly when some input is positive. Its output length
is polynomially bounded in the maximum input length independently of the number
of instances. An AND-distillation uses “every” in place of “some.”

**Corollary 4.** Either kind of deterministic polynomial-time distillation of an
NP-hard language implies $\mathrm{NP}=\mathrm{coNP}$.

Indeed choose $t$ one greater than a polynomial upper bound on the output length
and apply Theorem 1. We only use nonempty lists.

### 5.2 Cross-composition

An OR-cross-composition takes a list of equivalent instances of an NP-hard
problem and in deterministic polynomial time produces an instance of a
parameterized problem $Q$. Its answer is their OR. Its parameter $k$ is
polynomially bounded in $n+\lceil\log t\rceil$ for $t$ inputs of length at most
$n$. Define AND-cross-composition analogously.

A polynomial compression for $Q$ takes one instance to a string of length
polynomial in $k$, preserving its answer in some target language. A polynomial
kernel is the special case of an appropriately bounded instance of $Q$ itself.
We charge for the complete output encoding.

**Corollary 5.** If $Q$ admits either cross-composition and a deterministic
polynomial-time polynomial compression, then $\mathrm{NP}=\mathrm{coNP}$.

More generally, the conclusion holds if the composition of the two algorithms
has output length bounded by

$$
    t^{1-\delta} p(n+\lceil\log t\rceil)
$$

for a polynomial $p$ and a constant $0<\delta\le1$.

**Proof.** Choose a constant integer $a$ with $a\delta>\deg p$ and set
$t=(n+2)^a$. Then the displayed expression is $o(t)$. Apply Theorem 1. The
ordinary parameter and compression bounds give the case $\delta=1$. $\square$

For example, if the parameter is at most $t^{1/d+o(1)}\operatorname{poly}(n)$
and the compression has size $O(k^{d-\epsilon})$ for $0<\epsilon<d$, the
combined exponent of $t$ is at most $1-\epsilon/d+o(1)$. This gives the uniform
class equality in the setting of
[Bodlaender, Jansen and Kratsch, Theorem 6](https://arxiv.org/pdf/1206.5941#page=10).
Their conclusion for an NP-hard source is
$\mathrm{NP}\subseteq\mathrm{coNP/poly}$.

### 5.3 Directed Feedback Vertex Set

Given a directed graph and an integer $k$, can we delete at most $k$ vertices so
that no directed cycle remains?

[Koana and Kumabe, Lemmas 1–2](https://arxiv.org/pdf/2612.13108#page=2) give an
OR-cross-composition from 3-SAT. For $2^h$ formulas on $v$ variables with $s$
clauses each their parameter is

$$
    k=4h+s(2v-1).
$$

Use dense variable numbering. The two counts are bounded by a polynomial in the
length of a formula. We can group formulas by the counts, handling malformed
inputs as a separate negative class, and repeat an input to reach a power of
two. Repetition is safe here because their construction computes the full OR.
This supplies the hypotheses of Corollary 5.

**Corollary 6.** A polynomial compression of Directed Feedback Vertex Set
parameterized by solution size implies $\mathrm{NP}=\mathrm{coNP}$. In
particular this applies to polynomial kernels.

This corollary uses the graph construction from the cited paper. We change the
inference from the composition to the complexity classes.

## 6. What is needed from the compressor?

The proof only uses the following separation property within each permitted
class and arity. Two lists, one with exactly one exception and the other with
none, must have different outputs. This has several consequences.

**No requirement to decode.** The target can be undecidable. The output needn't
even be a bit string of a given length. If the number of possible outputs on the
relevant lists is less than the number of subsets in Theorem 2, the same proof
applies. We still need to compare two outputs in polynomial time.

**No search for a collision.** The number of pairs a prover might try can be
exponential. A deterministic polynomial-time method to obtain a verified
exclusion on every negative batch of the size in Lemma 3 would instead give
$\mathrm P=\mathrm{NP}$. For OR this follows immediately from §2.2. For both
bits one can use the deterministic matrix constructions of
[Corollaries 4 and 5 in the common-output search paper](one_wrong_answer_sheet.md#2-choosing-a-binary-matrix)
in §§3–4. A failed exclusion would certify that the original circuit is
satisfiable, since failure is impossible on the unsatisfiable inputs. The
deterministic method is an extra hypothesis.

**Randomness.** The proof works for a compressor correct on every random tape
with the stated size guarantee on every tape. Fix the all-zero tape. With
bounded error the two computations in a proof could both be exceptional runs. We
cannot accept their collision on the same grounds.

**Uniformity.** If the encoder itself used unverified advice, the checker would
need to know which computations to compare. Here every computation in a
certificate can be repeated by one fixed machine. The argument gives no
unconditional separation of P and NP, and it doesn't derive a deterministic SAT
algorithm from the mere existence of the compressor.

## 7. Verification

The [Lean development](../knowing/lean/README.md) uses the binary classes of
[Formal Conjectures](https://github.com/google-deepmind/formal-conjectures/blob/c2d681a89b291440271c18c74b1748f5053cab96/FormalConjecturesForMathlib/Computability/Complexity.lean)
and the many-one reductions of
[PaperLib](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Computability/Complexity/KarpReduction/Basic.lean).
The namespace is `Knowing.Compression`.

- [CollisionCheck](../knowing/lean/Knowing/CollisionCheck.lean) and
  [CollisionTime](../knowing/lean/Knowing/CollisionTime.lean) define and
  implement the verifier. It permits repetitions away from the distinguished
  position. [CompressionDomain](../knowing/lean/Knowing/CompressionDomain.lean)
  treats a restricted domain by giving every illegal list its own distinct,
  tagged output.
- [CollisionCollapse](../knowing/lean/Knowing/CollisionCollapse.lean) and
  [CollisionPull](../knowing/lean/Knowing/CollisionPull.lean) connect the
  verifier to [RefutePattern](../knowing/lean/Knowing/RefutePattern.lean). That
  proof uses a general pattern including both rows of §3.1 and calls the
  [certified search](../knowing/lean/Knowing/CertifiedSearch.lean).
- [NegativeFamily](../knowing/lean/Knowing/NegativeFamily.lean) and
  [LengthClasses](../knowing/lean/Knowing/LengthClasses.lean) give the large
  families. [RecoveredImages](../knowing/lean/Knowing/RecoveredImages.lean)
  proves the binomial and product counts.
  [LogCompression](../knowing/lean/Knowing/LogCompression.lean) and
  [ExactCompression](../knowing/lean/Knowing/ExactCompression.lean) give the
  logarithmic bound. The latter has a fixed target set and a polynomial-time
  test for legal lists.
- [Distillation](../knowing/lean/Knowing/Distillation.lean) proves the direct OR
  and AND statements and a specialization to binary 3-CNF.
  [BatchSaving](../knowing/lean/Knowing/BatchSaving.lean) uses the integer
  inequality $|F(l)|^{d+1}\le t^d p(n+\lceil\log t\rceil)$.
  [KernelCompression](../knowing/lean/Knowing/KernelCompression.lean) proves the
  cross-composition implication for arbitrary encoded problems. Corollary 6 is a
  paper application. We have not formalized the graph gadgets.

The class statement for distillation is a binary counterpart of the
[Cslib Frontier statement](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Complexity/Parameterized/Distillation.html).
We use its library to count short binary words. The two developments use
different machine models. We do not use the advice theorem or assume an
identification of the two formal definitions of polynomial time.

The [executable checks](../knowing/experiments/check_compression.py) tried
410,112 packets over four labels for arities one through three, including all
answer vectors, both polarities and repeated slots. All 60,672 accepted packets
excluded a false vector. A second test identified each pair of different
equal-size subsets in turn on ground sets of size up to eight. Every one of the
8,533 identifications gave a certificate.

A final test runs the projection and search algorithms with four labels. It
simulates a one-bit encoder on pairs by computing the parity of their SAT
answers with CaDiCaL. This separates zero exceptions from one in either
polarity. The test checked a projection with sixteen witnesses for the same
output and completed 50 SAT searches. The solver implements the hypothesis for
this test only.
