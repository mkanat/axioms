# Independent P versus NP Questions with Oracles

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Can we fix two computable oracles so that ZFC cannot decide either relativized P
versus NP question, even after it learns the answer to the other? Assuming
consistency, we can do this for countably many oracles. In fact we can prescribe
which oracles can simulate which others, including what two of them can do
together.

Here is the classification. We give one oracle $A_f$ for each finite Boolean
formula $f$. In the standard natural numbers, $\mathrm P^{A_f}$ equals
$\mathrm{NP}^{A_f}$ exactly when $f$ is unsatisfiable. In models of the theory
the possible answers are precisely the tests for unsatisfiability on a
**nonempty closed set of truth assignments**. Every such set occurs. Inclusion
of the polynomial-time classes corresponds to implication on the same set, even
if we give the simulating machine polynomial space.

At the hard lengths a balanced problem can require nearly the whole hidden word
as advice. Omitting any fixed multiple of the logarithm of the input length
still permits exact classical decision with the oracle. When the number of
omitted bits grows faster than the logarithm, even quantum queries and quantum
advice leave negligible advantage over guessing.

For any nondecreasing unbounded positive integer $h$ as in §2, the oracles can
be decided in space $O((n+2)^{2h(n)})$. The construction can withstand adding
every true universal sentence of arithmetic, assuming the resulting theory is
consistent. All oracles have a common part and at most one entry to move at any
given length. The ordinary P versus NP question remains open, as does its
independence from ZFC.

## 1. What the theory can and cannot decide

An oracle is a set of binary strings. A machine can write a string and ask
whether it belongs to the set. The answer costs one step. Writing the question
takes time, and the question tape counts toward space. An oracle can be
computable even when computing its answers without help is extremely expensive.

Imagine three oracles $A_x,A_y,A_z$. Here are two possibilities.

1. With $A_x$ and $A_y$ together a polynomial-time machine can simulate $A_z$.
   With either alone even a polynomial-space machine cannot.
2. Even with both oracles a polynomial-space machine cannot simulate $A_z$.

We will give **the same three programs** in both cases. Either statement can
consistently be added to the theory. In the standard natural numbers the second
statement is true. Every proposed simulator fails on a specific finite input,
and arithmetic can verify that failure.

Let $T$ be a consistent, computably axiomatized theory extending Peano
arithmetic (PA), or proving it under its usual interpretation of the natural
numbers, as ZFC does. Choose one of

$$
 S=T,\qquad S=T+\mathrm{True}\,\Pi^0_1.
$$

The second choice adds every true arithmetic assertion of the form
$\forall t\,R(t)$ with a primitive recursive test $R$. We assume consistency of
the chosen $S$. For the second choice this is equivalent to $T$ proving no false
existential assertion with a primitive recursive test. A contradiction would use
only finitely many of the new axioms, whose conjunction is again universal. We
construct the programs for the chosen $S$.

A **diagram** records the answers to all the questions in Theorem 1 for ordinary
finite formulas, each interpreted by its fixed program. A diagram is possible if
adding its answers to $S$ preserves consistency. Equivalently some model of $S$
gives those answers. When referring to a model we always index the diagram by
the **standard** formulas. The algorithm codes, input sizes and time bounds
quantified over inside a statement may be nonstandard in that model.

Write $2^{\mathbb N}$ for the infinite binary sequences, viewed as truth
assignments to $x_0,x_1,\ldots$. A set $F$ of assignments is closed if every
sequence outside $F$ has a finite prefix ruling out membership. Write
$f\Rightarrow_F g$ if every member of $F$ satisfying $f$ also satisfies $g$. Put

$$
 P_f=\mathrm P^{A_f},\qquad N_f=\mathrm{NP}^{A_f},\qquad
 S_f=\mathrm{PSPACE}^{A_f}.
$$

**Theorem 1.** There is a uniform family of primitive recursive oracles $A_f$
whose possible diagrams are in one-to-one correspondence with the nonempty
closed $F\subseteq 2^{\mathbb N}$. The rules are

$$
\begin{aligned}
 P_f\subseteq P_g
 &\ \Longleftrightarrow\ P_f\subseteq S_g
 \ \Longleftrightarrow\ S_f\subseteq S_g
 \ \Longleftrightarrow\ f\Rightarrow_F g,\\
 P_f=N_f
 &\ \Longleftrightarrow\ S_f\subseteq P_g
 \ \Longleftrightarrow\ f\Rightarrow_F \bot .
\end{aligned}                                                    \qquad(1)
$$

Here $\bot$ is the always-false formula and $g$ is arbitrary in the second line.
The joint oracle $A_f\oplus A_g$, which lets a machine query either one, is
polynomial-time equivalent to $A_{f\lor g}$. In the standard natural numbers
$F=2^{\mathbb N}$.

For a first example choose $F$ to consist of a single assignment. Set $x_i=0$
exactly for those indices where we want $\mathrm P=\mathrm{NP}$ relative to
$A_{x_i}$. **Every pattern of answers** is possible, including patterns with no
computable description. The oracles themselves are fixed before choosing the
pattern. In particular neither answer at one index follows even after specifying
the answers at all the other indices.

For the three programs above, take the allowed triples $(x,y,z)$ to be $(1,0,1)$
and $(0,1,1)$. Then $z$ implies $x\lor y$ and implies neither $x$ nor $y$.
Allowing $(0,0,1)$ as well defeats the joint simulation.

The first line also realizes every preorder on countably many variables, with
the option of prescribing a least element represented by $\bot$. Take all
assignments respecting the required implications. If $i$ does not precede $j$,
the assignment true exactly on the elements above $i$ witnesses the missing
implication. If a least element was prescribed, this assignment sets it to
false. Reflexivity and transitivity are enough.

### 1.1 What was already known?

[Baker, Gill and Solovay](https://cse.ucdenver.edu/~cscialtman/complexity/Relativizations%20of%20the%20P%3DNP%20Question%20%28Original%29.pdf)
gave different oracles with opposite answers to P versus NP.
[Hartmanis and Hopcroft](https://ecommons.cornell.edu/entities/publication/cab7f06c-9032-4a87-8f72-855a921de05a)
already established independence for a **fixed** relativized question.
[Aaronson, §3.1](https://scottaaronson.com/papers/indep.pdf#page=8) discusses
the distinction and the issue of how the oracle is presented. There is a
substantial literature on
[representation-independent results](https://www.sciencedirect.com/science/article/pii/0020019087901918).

The individual ingredients also have precedents. In particular,

- [Fortnow and Rogers, Theorem 4.2](https://arxiv.org/pdf/cs/9811023#page=9)
  used a PSPACE-complete set and a generic oracle with one entry per designated
  length to separate $\mathrm{UP}\cap\mathrm{coUP}$ from
  $\mathrm P=\mathrm{BPP}=\mathrm{BQP}$.
- [Lattice embeddings in polynomial-time Turing degrees](https://www.sciencedirect.com/science/article/pii/030439759290078T)
  include arbitrary recursive lattices.
  [Ianovski, Miller, Ng and Nies, Theorem 4.9](https://arxiv.org/pdf/1302.0580#page=12)
  proved completeness of almost inclusion among quadratic-time languages for
  $\Sigma^0_2$ preorders.
- Independent families of sentences go back to Mostowski. See
  [Definition 4.24 and Theorem 4.25 here](https://www.cambridge.org/core/journals/review-of-symbolic-logic/article/hierarchical-incompleteness-results-for-arithmetically-definable-extensions-of-fragments-of-arithmetic/CA58D32AAC05DA9CE5285ED318CDC596)
  for the higher levels of the arithmetic hierarchy. Closed sets obtained from
  recurring prefixes are an instance of the
  [cluster point construction](https://arxiv.org/pdf/1101.0792#page=24).

The result we establish is the exact diagram (1) in a **single fixed family**,
including the cross-comparisons with polynomial space, finite joint access and
the stronger choice of $S$. We give the construction because these features have
to survive the same choice of programs.

## 2. Hiding a string even from a machine that sees the other strings

Choose a nondecreasing unbounded positive integer function $h(n)\le n$
computable in polynomial time on unary inputs, with these properties provable in
PA. It can grow as slowly as the iterated logarithm, for example. For $n\ge1$
put

$$
 M=2^n,\qquad D(n)=(n+2)^{h(n)}.
$$

We want a word $W_n$ of length $n$ at each $n$. A list machine gets $n$ and
every $W_j$ through $j=D(n)$ **except** $W_n$. Give it the words in order on a
read-only tape, with the omitted position blank. Allow $D(n)$ binary work cells
and $2^{D(n)^2}$ steps. Read the first $\lfloor M/n^4\rfloor$ complete $n$-bit
words on its write-only output stream or all of them if fewer, stopping on
either resource limit.

**Lemma 2.** There is a primitive recursive sequence $W$ such that every fixed
list machine misses $W_n$ at every sufficiently large $n$. PA proves this
assertion for the specified sequence.

**Proof.** Number the machines starting at 1. Tentatively choose all words
independently and uniformly. At $n\ge 8$ call it a failure if one of the first
$n$ lists contains $W_n$. After fixing every other word on which the lists
depend, the probability of failure is at most

$$
 b_n=n/n^4=1/n^3\le 1/(n-1)-1/n.
$$

In particular the bound holds after **any** prefix ending before $n$. Picking a
computable infinite sequence needs another step. An early test may read many of
the words we will choose later.

For a prefix through $s$ let $R_s$ be the sum, over $8\le n\le s$, of the
conditional failure probabilities given that prefix. Compute these rational
numbers by enumerating completions through $D(s)$. Start with seven arbitrary
words. For each next word choose the first minimizer of $R_{s+1}$ in
lexicographic order. Averaging over that word recovers each old conditional
probability and adds at most $1/s-1/(s+1)$. Consequently

$$
 R_s\le 1/7-1/s<1.
$$

Once $s\ge D(n)$ the $n$th summand is either zero or one, so it must be zero.
The enumeration, rational comparisons and choice of a word use bounded loops and
primitive recursion. The averages are identities of finite sums. Induction on
$s$ proves the bound in PA. In particular we have a single program for all masks
below. $\square$

**Space used to compute the oracle.** We can compute $W_n$ in $O(D(n)^2)$ space.
Keep the chosen prefix and enumerate one completion at a time. Every table
through $D(s)$ takes $O(D(s)^2)$ bits. At a fixed stage all the averages can use
the same denominator, the number of completions. The counters for completions,
summed failures and simulation time fit this space too. Simulate one machine at
a time, checking the output stream for a match. Number machines by their binary
descriptions so the first $s$ descriptions also fit.

For any fixed polynomial in $n$, $D(n)$ eventually exceeds it. A fixed
polynomial-space machine on inputs of length polynomial in $n$ can therefore be
simulated, using configuration counting to enforce halting. We may do this even
for each of the $2^n$ possible words. All queried word indices are polynomial in
$n$. Scanning the table still fits the clock. In particular this choice of $D$
handles all the simulations below.

## 3. From sets of lengths to classes of problems

Fix a PSPACE-complete set $K$. For example, use acceptance of a deterministic
machine with a specified input and a unary space bound, rejecting on a repeated
configuration. Counting to the configuration bound suffices. The mask $H$ is a
set of positive integers decidable in polynomial time on unary inputs. Define
$A_H$ by the following table. The entries shown are the strings it accepts, and
all other strings are rejected.

| Prefix | Accepted suffixes     |
| ------ | --------------------- |
| 00     | All strings in $K$    |
| 01     | All strings           |
| 10     | $0^n$ for $n\notin H$ |
| 11     | $W_n$ for $n\in H$    |

Thus the last two rows together have exactly one accepted string of each length
$n+2$. Changing a mask moves at most one entry at any one length. The prefix 01
will be useful in §7. Given $n$, a machine can tell from $H$ **where** the word
is used. It still has to find the word.

The variable part has the space bound from §2. For each fixed mask the entire
oracle is decidable in $O(D(n)^2)$ space on length $n+2$, since $D(n)$
eventually absorbs every fixed polynomial. The exponent can grow arbitrarily
slowly subject to the conditions on $h$. The polynomial-space endpoint cannot
separate the classes in this construction. Any oracle in PSPACE containing the
designated copy of $K$ has both its P and NP equal to ordinary PSPACE.

Write $H\subseteq^* J$ when $H\setminus J$ is finite, and abbreviate
$\mathrm P^{A_H},\mathrm{NP}^{A_H},\mathrm{PSPACE}^{A_H}$ by $P_H,N_H,S_H$.

**Theorem 3.** For every two such masks,

$$
\begin{aligned}
 P_H\subseteq P_J
 &\ \Longleftrightarrow\ P_H\subseteq S_J
 \ \Longleftrightarrow\ S_H\subseteq S_J
 \ \Longleftrightarrow\ H\subseteq^*J,\\
 P_H=N_H
 &\ \Longleftrightarrow\ S_H\subseteq P_J
 \ \Longleftrightarrow\ H\text{ is finite}.
\end{aligned}                                                     \qquad(2)
$$

These equivalences are provable in PA, using polynomial clocks on the mask
programs. The joint oracle $A_H\oplus A_J$ is polynomial-time equivalent to
$A_{H\cup J}$.

**Proof.** If $H\subseteq^*J$, hardwire the finitely many missing words. To
answer a question for $A_H$ compute the mask bit, handle dummy entries directly
and use $A_J$ on remaining active rows. This takes polynomial time and works
inside a polynomial-space computation as well. The joint assertion follows by
using either active supplier for a union row. If $H$ is finite, $A_H$ is in
ordinary PSPACE. In this case $S_H=\mathrm{PSPACE}\subseteq P_J$ since every
oracle contains the copy of $K$.

Suppose now that $H\setminus J$ is infinite and $A_H$ itself is in $S_J$. At
each $n$ in the difference, a list machine can simulate the purported decider on
every string $11w$ with $|w|=n$. The simulation knows the common part of the
oracle, knows $J$, has every other word it needs, and knows the dummy entry at
$n$. It outputs the single accepted suffix. This contradicts Lemma 2. Since
$A_H$ is in $P_H$, we get all three converses in the first line.

For the second line, use the language of pairs

$$
 L_H=\{(1^n,u):n\in H,\ u\text{ is a prefix of }W_n\}.
$$

It belongs to $N_H$ by guessing the rest of the marked word, and to $S_H$ by
enumeration. If $H$ is infinite, suppose a $P_J$ algorithm decides it. At every
$n\in H$, recover $W_n$ bit by bit, asking whether the current prefix followed
by a zero is a prefix of the word.

A list machine simulates this deterministic reconstruction with the $11$ entry
of row $n$ erased. It knows how to answer the $10$ questions from $J$. It lists
every length-$n$ candidate tried at the erased position and also the final
reconstructed word. If the real computation ever sees the missing yes answer,
the simulations agree up to that first query, so its candidate is listed.
Otherwise the reconstructed word is correct. The list has polynomial size and
misses no active $n$ large enough for the clock. This again contradicts Lemma 2.
Take $J=H$ to exclude $P_H=N_H$. $\square$

### 3.1 What other resources change

In fact all our oracles satisfy

$$
\begin{aligned}
 \mathrm P^{A_H}&=\mathrm{BPP}^{A_H}=\mathrm{BQP}^{A_H},\\
 \mathrm{SOUP}^{A_H}&=\mathrm{UP}^{A_H}=\mathrm{NP}^{A_H}
 =\mathrm{coNP}^{A_H}=\mathrm{PH}^{A_H}=\mathrm{PSPACE}^{A_H}.
\end{aligned}                                                       \qquad(3)
$$

For the second line consider a polynomial-space oracle algorithm and a common
upper bound on query length for inputs of length $t$. Supply all marked entries
through that bound. In a fixed format there is exactly one such list passing the
oracle checks, and it is the same for every input of length $t$. With that list
the computation is an ordinary polynomial-space problem, hence can be answered
by one query to $K$. This gives the same unique witness for verifying the
correct answer on either side, as in
[the definition of SOUP](https://eccc.weizmann.ac.il/report/2026/250/revision/2/download/#page=13).
The usual inclusions into polynomial space finish the proof. With polynomial
advice even the deterministic class becomes ordinary
$\mathrm{PSPACE}/\mathrm{poly}$, since the advice can itself give the list.

For the first line use a uniform bounded-error quantum circuit with $Q\ge1$
oracle calls and at most $R\ge1$ possible marked lengths. Simulate it with just
the marked entries learned so far. Always use the true common part. For each
address in the variable part sum its query probabilities over the $Q$ calls.
Query the real oracle on every address with total mass at least

$$
 \delta=\frac{1}{10^4 RQ}.
$$

There are at most $Q/\delta$ such addresses. With the learned list, a
polynomial-space computation can find them by enumerating addresses and summing
paths. For example use Hadamard and reversible classical gates with bit queries.
The path sums use dyadic probabilities with polynomially many bits. Computations
of $K$ in a path also take polynomial space. Ask the copy of $K$ for each bit of
the resulting polynomial-size list. Repeat until learning no new entry, in at
most $R+1$ rounds.

In the final simulation the missing entries have total query mass at most
$R\delta$. If $p_i$ is their mass at call $i$, replacing one call changes the
state by at most $2\sqrt{p_i}$. Use the simulated prefix and the real suffix in
the telescoping comparison. The total change in Euclidean norm is at most
$2\sqrt{QR\delta}=1/50$. This preserves enough of the usual $1/3$ versus $2/3$
acceptance gap to decide by another polynomial-space calculation. Classical
random coins are a special case. The argument uses the
[quantum hybrid method](https://arxiv.org/abs/quant-ph/9701001). Here the bound
is worst case over placements, unlike the random-column model in
[our query paper](simulating_sparse_quantum_queries.md).

### 3.2 How much advice buys a prediction?

Polynomial advice hides a sharp distinction. Fix any polynomial-time computable
integer length $n=r(t)$ with $t\le r(t)\le t^d$ for a constant $d$. Call input
length $t$ **active** when $n\in H$. Advice is supplied once per input, chosen
with full knowledge of the oracle and the input length but before seeing the
input.

**Advice threshold.** There is a language in $\mathrm{SOUP}^{A_H}$ balanced at
every positive length, with the following properties.

1. On length $t$, $n$ classical advice bits suffice for exact polynomial-time
   decision even without an oracle. With $A_H$ we can omit any fixed multiple of
   $\log_2 t$ bits, up to rounding and truncation at zero.
2. Fix **any** unary polynomial-time mask $J$ and any uniform polynomial-time
   quantum predictor with $A_J$. For every $c>0$ there is a constant $C$ such
   that at every sufficiently large active length, with at most $n-C\log_2 t$
   qubits of advice, its success on uniform inputs is at most $1/2+t^{-c}$.

Thus with its own oracle the exact criterion for bounded-error polynomial-time
decision, even with quantum advice, is a shortfall of at most $O(\log t)$ on the
active lengths. This is for advice budgets specified as a function of length,
with advice of up to the budget allowed. An unbounded ratio of shortfall to
$\log t$ gives a subsequence violating bounded error. For the all-active mask
the prediction bound applies at **every** sufficiently large length.

For example, take $r(t)=t^k+\lceil\log_2(t+2)\rceil^2$ for any fixed positive
integer $k$, adjusting the polynomial upper bound for the first few lengths.
Then $t^k$ qubits leave negligible advantage, while just
$\lceil\log_2(t+2)\rceil^2$ more classical bits give certainty. The construction
in §5 ensures infinitely many active lengths for each infinite mask in
Theorem 1.

Two other questions about advice have different quantifiers.
[Separating Quantum and Classical Advice with Good Codes](https://arxiv.org/abs/2602.09385)
compares polynomial amounts of classical and quantum advice relative to an
oracle.
[No Size-Preserving Amplification with Quantum Advice](https://arxiv.org/abs/2610.03377)
varies the allowed error at fixed advice length. Here the same oracle family
gives a cutoff in the **number of missing bits** for predicting a balanced
answer, with a matching upper bound using the hidden entry.

**The language.** On an inactive length return the last input bit. Do this also
for $t<3$, with any convention for the empty string. Otherwise let $\ell$ be the
largest power of two with $2\ell+1\le t$. Use a binary field $K_\ell$ with
$2^\ell$ elements. Parse the first $2\ell+1$ input bits as
$(u,v,z)\in K_\ell^2\times\{0,1\}$. Read an $n$-bit word $w$ in chunks of $\ell$
bits as the coefficients of a polynomial $p_w$, padding the last chunk with
zeros. Use the sign

$$
 f_w(u,v,z)=(-1)^{z+L(vp_w(u))},
$$

where $L$ is any fixed nonzero binary linear functional. A sign of $-1$ means
yes. The target word is $w=W_n$. Flipping $z$ flips the answer, so the language
is balanced. For distinct $w,w'$ averaging over $v$ cancels the product unless
the two polynomial values at $u$ agree. The correlation is at most
$\rho=(\lceil n/\ell\rceil-1)/2^\ell$ by the root bound.

For uniform field arithmetic start with $\mathbb F_2$ and a trace-one element
$\beta=1$. Double the degree by adjoining a root $y$ of $Y^2+Y+\beta$, and use
$\beta y$ as the next trace-one element. The old field contains no root since
$a^2+a$ has absolute trace zero. The two conjugates of $y$ sum to one, so
transitivity of trace gives the new invariant. Multiplication uses a constant
number of half-size multiplications at each level, hence takes polynomial time.

One verified mark suffices for all inputs of the length. Advice can instead
supply the word directly. Given all but $O(\log t)$ of its bits, try every
missing suffix against $A_H$.

**Why even quantum advice can fail.** Fix the other words as in Lemma 2. At a
given length and advice size $a$, make a list of all $w$ for which **some**
$a$-qubit state gives the predictor success above $1/2+e$, with $e=t^{-c}$ and
$c$ a positive integer. In this test the target is $f_w$ and the oracle uses $w$
at row $n$ if $J$ activates it. Section 8 proves the list has size at most

$$
 \frac{B}{e^2-\rho}+\frac{8Bq^2}{e},
 \qquad B=2^{a+1},\quad \rho<e^2,
                                                                    \qquad(4)
$$

where $q$ is the number of oracle calls and $B$ allows real and imaginary
coordinates. Since $\ell=\Theta(t)$, this is at most $2^a$ times a fixed
polynomial in $t$ at large lengths.

We need a list procedure using only polynomial work space. It suffices to
include every word beating $1/2+e$ and no word with optimum at most $1/2+e/2$.
Apply (4) with $e/2$ to bound the enlarged list.

For each trial word let $E$ be the success measurement pulled back to the advice
register, averaged over inputs. Its eigenvalues lie in $[0,1]$ and the largest
is the optimum over **all** advice states. For $b=2(a+1)t^c$ include the word
when

$$
 \operatorname{tr}(E^b)>2^a(1/2+e/2)^b .
$$

If every eigenvalue is at most $1/2+e/2$, the test fails. One eigenvalue above
$1/2+e$ suffices to pass, since the ratio of the thresholds is at least $1+e/2$
and $(1+e/2)^{2t^c}\ge2$.

Compute the trace by enumerating cycles of $b$ matrix indices, never storing the
whole matrix. Each entry is computed by summing over inputs and pairs of
computation paths. With Hadamard and reversible classical gates the denominators
are powers of two with polynomial bit length, even after the $b$ factors are
multiplied. A phase gate multiplying by $i$ also permits exact arithmetic. The
indices, counters, products, running sums and simulations of $K$ take polynomial
space. The time is $2^{n^{O(1)}}$ apart from scanning the supplied table.

For a given $n$ try every $3\le t\le n$ with $r(t)=n$ and every $a\le n$. Count
each individual list, streaming it in a second pass if its size is at most
$\lfloor 2^n/n^7\rfloor$. The combined stream fits Lemma 2 for all large $n$. If
$a\le n-C\log_2 t$ for a sufficiently large constant $C$, (4) at $e/2$ ensures
that individual list was retained. The true word eventually avoids the stream.
This uses one list machine per uniform predictor, mask $J$, length function and
requested exponent. No advice state needs to be computable.

## 4. Independent switches

We need a computable supply of arithmetic sentences, all true in the standard
natural numbers, for which the theory can consistently take either side in any
combination. We include the details for the stronger choice of $S$, since it
need not have a computable list of axioms.

**Lemma 4.** There is a uniformly primitive recursive test $C(i,q,t)$ such that
the sentences

$$
 R_i:\quad \forall q\,\exists t\, C(i,q,t)
$$

are all true and every assignment of signs to them is consistent with $S$.

**Proof.** Suppose we have constructed the first $i$ sentences and each of the
$2^i$ extensions of $S$ by their signed versions is consistent. Call these
extensions branches. A proof code specifies its branch. Include computation
histories for uses of the enumeration of the axioms of $T$. For a use of a true
universal axiom check its syntax and demand that no counterexample computation
appears. This last condition, for all the uses together, is $\Pi^0_1$. One can
use bounded simulations of the tests encoded in the proposed axioms. For $S=T$
the checks are entirely finite.

Thus for a proposed sentence $R$ the predicates that $p$ proves $R$ and $p$
proves $\neg R$ on its indicated branch have the form

$$
 P(p)=\forall t\,A(p,t),\qquad N(p)=\forall t\,B(p,t).
$$

The tests are primitive recursive and the conclusions are exclusive for any one
code. For every **standard** code, $S$ verifies the correct truth value of both
checks. A failed universal check has a finite counterexample. A successful
universal check in the stronger case is among the extra truths in $S$.

Use the
[diagonal lemma](https://plato.stanford.edu/entries/goedel-incompleteness/) to
take $R_i$ saying of itself

$$
 \forall p\,\big(P(p)\ \longrightarrow\ \exists q<p\,N(q)\big).
                                                                    \qquad(5)
$$

A proof and its answer may be on **different** branches. For clarity, the
following form of (5) is equivalent in PA.

$$
 \forall p,u\ \exists t\,
 \left(\neg A(p,t)\ \lor\
       \exists q<p\ \forall v\le u\,B(q,v)\right).
$$

Indeed, if $P(p)$ holds and every smaller negative check fails, take $u$ large
enough to display a failure for each of the finitely many $q<p$. Conversely a
genuine answering proof works at every $u$. Pairing $p,u$ gives the required
test. The fixed point is taken with this normal form. Substitution of a sentence
code, generation of the finite list of earlier signed hypotheses and formation
of the next fixed point are primitive recursive operations on syntax.
Equivalently use one proof checker with the earlier sentence codes as a
parameter, iterating the syntactic construction to produce that parameter. This
requires no decision procedure for truth.

If any branch had any proof on either side, take the least such standard code
$p$ over **all** branches. Work in a model of its consistent branch.

- If it proves $R_i$, (5) requires a smaller negative code. Every element below
  the standard numeral $p$ is standard, and every such negative check fails.
- If it proves $\neg R_i$, (5) fails at some positive code $a$ in the model. The
  negative code $p$ would answer every $a>p$, so $a\le p$. It is standard and
  cannot equal $p$ by exclusivity. This too contradicts minimality.

No branch decides $R_i$. Both extensions of each branch are consistent, and (5)
is true in the standard numbers because there are no positive codes. Induction
finishes all finite stages. Every proof uses only finitely many hypotheses, so
arbitrary infinite assignments are consistent as well. $\square$

## 5. Which truth assignments recur?

We now program a sequence of binary rows $a(n)\in 2^{\mathbb N}$. Each row has a
finite description. The $i$th variable at time $n$ is its $i$th bit. For a
formula $f$ define

$$
 H_f=\{n\ge1:f(a(\lambda(n)))=1\},\qquad A_f=A_{H_f}.
$$

The function $\lambda$ repeats each row a finite number of times, so that the
advice statement in §3.2 holds on every infinite $H_f$. Set $b_1=1$ and
$b_{k+1}=2^{b_k}$. Take $\lambda(n)=k$ for $b_k\le n<b_{k+1}$. Compute this by
capping each exponentiation at $n+1$. Finite and infinite occurrences are
preserved, provably in PA. For any function $t\le r(t)\le t^d$, at $t=b_k$ we
have $\lambda(r(t))=k$ for all sufficiently large $k$. Thus if $H_f$ is
infinite, infinitely many input lengths $t$ are active for §3.2.

Negating a formula selects complementary **lengths**. It does not complement the
set of strings accepted by the oracle.

Use distinct switches from Lemma 4 for $X_\sigma$, one for every finite binary
word $\sigma$, and $G_j$, one for every $j\ge0$. These are sentences, not
oracles. For a switch $R_i$ say it passes level $r$ if every challenge $q\le r$
has a response $t$ with $C(i,q,t)$. A true switch passes every level. A false
one fails all sufficiently high levels. Passing a fixed level can be detected by
a finite search whenever it occurs.

For every $r\ge0$ and every binary word $w$ of length $r$ start one search. For
each prefix $\sigma$ of $w$, including the empty and full prefixes, require at
least one of the following.

- $X_\sigma$ passes level $r$.
- Some $G_j$ with $j<|\sigma|$ passes level $r$.

When all these conditions have been witnessed, emit $w$ **once**. The new row is
$w$ extended with zeros. Between emissions retain the previous row, using the
all-zero row before the first emission.

**The clock.** The searches need no upper bound on the time to find a witness.
For example, run a deterministic search for each word, trying successively
larger common bounds on the responses. Give a successful search the time $n$
encoding its length, the word and the exact number of steps before its first
halt. Use a fixed injective encoding by positive integers with every field at
most $n$, retaining the word length to distinguish leading zeros. A nested
Cantor pairing plus one suffices. Thus at time $n$ decode one candidate,
simulate at most $n$ steps and emit precisely on an exact match. Running these
checks through time $n$ is polynomial in unary $n$. This gives a primitive
recursive sequence and a polynomial-time unary mask for each $f$.

**Lemma 5.** Let $B$ be any nonempty set of $m$-bit words. Finitely many
settings of the switches suffice to prove in arithmetic that exactly the members
of $B$ occur as the first $m$ bits of $a(n)$ at arbitrarily large $n$.

**Proof.** Set the switches as follows.

| Switch                                | Value               |
| ------------------------------------- | ------------------- |
| $G_j$ for $j<m$                       | False               |
| $G_m$                                 | True                |
| $X_\sigma$ for $\lvert\sigma\rvert<m$ | True                |
| $X_\sigma$ for $\lvert\sigma\rvert=m$ | True exactly on $B$ |

No condition on a longer word is needed. For $u\in B$, every extension $w$ of
$u$ passes the search. Prefixes through length $m$ use their own switches, and
every longer prefix can use $G_m$. Taking arbitrarily long extensions forces
arbitrarily late emissions.

If $u\notin B$, its own switch and all $m$ earlier gates have counterexamples.
Beyond the largest of their finitely many failing challenges no extension of $u$
can pass. There are only finitely many shorter levels and at most one emission
per word. After their last emission **and the next successful one**, every
visible prefix belongs to $B$, including during gaps. This also covers $m=0$.
$\square$

In the standard numbers all switches are true. Every finite word then occurs as
a prefix arbitrarily late. The classification in Theorem 1 uses the range of
possibilities when we reason in $S$.

### 5.1 Proof of Theorem 1

In any model of $S$, call a standard finite word **live** if it occurs as a
prefix at arbitrarily large times in the model. The empty word is live. A word
is live precisely when at least one of its two children is live. This uses only
a finite union of bounded sets and remains true with nonstandard times.

Let $F$ be the set of infinite binary sequences all of whose prefixes are live.
It is closed. By successively choosing a live child, every live word extends to
a member of $F$. In particular $F$ is nonempty. For any fixed formula only
finitely many bits matter. By splitting into the corresponding prefix cells, we
have

$$
 \begin{aligned}
 H_f\text{ is infinite in the model}
    &\ \Longleftrightarrow\ \exists x\in F\ f(x)=1,\\
 H_f\subseteq^* H_g\text{ in the model}
    &\ \Longleftrightarrow\ f\Rightarrow_F g.
 \end{aligned}
$$

Theorem 3 applies inside the model, giving (1). Each prefix cell is described by
a conjunction of literals. Its collapse question tells us whether the cell is
absent. Thus the diagram recovers all the live words and uniquely determines
$F$.

Conversely fix a nonempty closed $F$. A finite fragment of its desired diagram
involves only finitely many formulas. Choose $m$ covering all their bits. Apply
Lemma 5 with $B$ the length-$m$ prefixes of members of $F$. The required switch
settings are consistent with $S$ by Lemma 4. They ensure every answer in the
fragment by Theorem 3. No inconsistent infinite diagram could have every finite
fragment consistent. This proves sufficiency, including for closed sets which
cannot themselves be computed. $\square$

## 6. Arithmetic questions as comparisons of oracles

There is also a direct construction for computably specified comparisons. It
does not need an independent family. We give it to distinguish representing a
question from answering it.

### 6.1 One switch driven by SAT

Take a primitive recursive $C$. The statement $\exists i\,\forall x\, C(i,x)$
can be expressed as finiteness of a unary polynomial-time mask. Start at $i=0$,
search for a counterexample $x$, emit one event when it is found, then advance
to $i+1$. Let $H$ consist of the times at which events occur. Simulate $n$ steps
to test whether $n\in H$. PA proves that the events stop exactly when there is a
successful $i$.

Now take $C(i,x)$ to assert that the $i$th clocked deterministic polynomial-time
machine answers SAT correctly on input $x$. Use exhaustive search to check its
answer. Include both the machine and its polynomial clock in the code $i$. With
the usual
[NP-completeness of SAT](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Computability/Complexity/CookLevin/Reduction.lean),
this gives a particular oracle $A_H$ for which PA proves

$$
 \mathrm P=\mathrm{NP}
 \quad\Longleftrightarrow\quad H\text{ is finite}
 \quad\Longleftrightarrow\quad \mathrm P^{A_H}=\mathrm{NP}^{A_H}.
                                                                    \qquad(6)
$$

This $H$ is built from SAT, separately from the independent masks in §5. If the
events continue forever, each next event can be verified individually. To prove
that they continue forever requires one argument covering **every** candidate
algorithm. In §5 we could arrange the events by choosing sentences about proofs
in $S$. Here their timing is fixed by the actual failures of proposed SAT
algorithms. No such freedom is available. The equivalence transfers the original
difficulty intact.

In particular, for the stronger $S$, if ordinary $\mathrm P=\mathrm{NP}$ is
true, a correct clocked algorithm supplies a true universal assertion and $S$
proves equality. Independence from that $S$ would require actual inequality. See
[Ben-David and Halevi's analysis](https://simons.berkeley.edu/sites/default/files/docs/17458/shaibendavidtfcsjointslides.pdf#page=25)
and
[our discussion of how late a counterexample can appear](independent_proof_search.md#5-even-after-adding-all-true-universal-statements).

### 6.2 A whole graph of comparisons

Consider arrows on the natural numbers given by

$$
 i\to j\quad\Longleftrightarrow\quad
 i=0\ \lor\ \exists p\,\forall t\,C(i,j,p,t),
$$

where $C$ is primitive recursive. Let $i\leadsto j$ mean there is a finite path,
allowing paths of length zero. There is a uniform family of unary
polynomial-time masks $H_i$ for which PA proves

$$
 H_i\subseteq^*H_j\quad\Longleftrightarrow\quad i\leadsto j,
 \qquad H_0=\varnothing .
$$

Here is a direct proof. For every $r$ use vertices $0,\ldots,r$ and allow
witnesses $p\le r$. At stage $s$ test each such witness through $t=s$. The graph
shrinks as $s$ increases. For each ordered pair $a,b\le r$ wait for the first
stage with no path from $a$ to $b$. At that time record the set of vertices
still reachable from $a$. Give this event its own positive time $n\ge r$ using
the clock in §5, including the pair in the search description. Put $n$ in
exactly those $H_i$ for which $i$ is in the recorded set. At unused times put it
in none. The set cannot contain zero, since zero reaches $b$.

A true path from $i$ to $j$ uses finitely many vertices and witnesses. At every
sufficiently high level it persists through every stage, so every recorded set
at that level containing $i$ contains $j$. Only finitely many earlier events are
possible. Conversely, at a fixed level every false candidate has a finite
refutation. If no true path exists, the pair $a=i,b=j$ therefore emits a
separating set at every level containing both vertices. This proves the
equivalence. Theorem 3 gives all the corresponding comparisons with polynomial
space.

For a direct way to prescribe a finite preorder through vertex $m$, give each
optional arrow $i\to j$ its own $\Sigma^0_2$ switch and also require all gates
$s<\max(i,j)$ to be on. Use negations of distinct sentences of Lemma 4. Finite
conjunctions of these tests are again $\Sigma^0_2$, uniformly by coding a list
of witnesses. Turn on the gates below $m$, turn off gate $m$, and set the
internal arrows to the desired preorder with zero least. A path ending in the
prefix can never have left it. The only arrows reaching outside from inside are
the permanent arrows from zero, and no arrow returns. This argument excludes
detours even through nonstandard vertices.

## 7. Which description of the oracle?

Theorem 1 specifies programs whose totality PA proves. For
$S=T+\mathrm{True}\,\Pi^0_1$ there is an additional guarantee. Replace any or
all of these programs by others computing the same oracles in the standard
natural numbers, with totality provable in $S$. Every answer in the diagram is
preserved in every model of $S$.

Indeed, agreement of two **halting** computations on the same input is a true
universal statement about finite computation histories. It is available in $S$,
and the two totality proofs give agreement on all inputs. Each occurrence of one
oracle can therefore be replaced by the other. In particular no program for the
same oracle can have both an $S$-proof of totality and an $S$-proof of a
separation that is independent for the displayed presentation.

The totality qualification matters. Take an independent variable $x_i$ with mask
$H$, which in the standard numbers is infinite. There is a computable set $B$
contained in the always-yes region 01 for which PA proves
$\mathrm P^B\ne\mathrm{NP}^B$. Simply put a prefixed copy of the oracle for the
all-active mask there. Its separation follows from Theorem 3. Consider this
program on $y$.

1. Accept if $y\in B$.
2. Reject if $y\notin A_H$.
3. Otherwise wait until $|y|$ different members of $H$ have been found, then
   accept.

In the standard numbers it is total and computes $A_H$. Yet PA proves that the
**set of accepted inputs** separates P from NP relative to that set. If $H$ is
infinite, it is $A_H$. If $H$ is finite, it differs only finitely from $B$, and
finite changes can be hardwired. The program cannot have an $S$-proof of
totality. Treating a possibly partial program as a definition by acceptance
changes what a proof of separation says.

There is also a limit to strengthening $S$. With all true $\Pi^0_2$ sentences
available, each of our mask finiteness questions is decided. Infinitude is
$\Pi^0_2$, and in the finite case a standard cutoff gives a true universal
bound. The same applies to differences of masks.

## 8. Counting predictions with quantum advice

Here we prove (4). The estimate holds for any finite collection of sign
functions $f_w(x)$ with pairwise correlation at most $\rho\ge0$ under a uniform
input $x$. A query is allowed to depend on $w$ only through an entry marked at
address $w$. Fixed oracle answers and operations are free. The target row may
also be inactive.

For each word on the proposed list choose a pure advice state achieving the
required success. A mixed state could not improve on all its pure components.
Regard complex vectors as real vectors of twice the dimension, splitting each
coordinate into real and imaginary parts. A unitary becomes orthogonal and a
Hermitian observable becomes symmetric. Use $B$ for the real dimension of the
advice. Fix the states once, before averaging over $x$.

### 8.1 With the target row erased

Take any sublist of $s>0$ words. Write $\psi_w$ for their unit vectors. With the
row erased the expected output sign on $x$ is $\psi_w^\mathsf{T} A_x\psi_w$ for
a symmetric contraction $A_x$ independent of $w$. Indeed the computation embeds
the input advice isometrically and measures the difference of two orthogonal
projections.

Diagonalize $\sum_w\psi_w\psi_w^\mathsf{T}$ and denote its diagonal by $u_i^4$
with $u_i\ge0$. Then $\psi_{wi}=u_i^2 v_{wi}$ with the nonzero columns of $v$
orthonormal. Set unused columns to zero and put $b_{wi}=u_i v_{wi}$. The weights

$$
 p_{wz}=\langle b_w,b_z\rangle^2
$$

are nonnegative with $\sum_z p_{wz}=1$ and $\sum_w p_{ww}\le B$. In fact
$\langle b_w,b_z\rangle=\langle\psi_w,v_z\rangle$. Column orthonormality gives
the first identity. Cauchy–Schwarz bounds $p_{ww}$ by $\|v_w\|^2$, giving the
second. These are the weights of the pretty good measurement. Compare
[König and Terhal, Lemma 2 and Theorem III.1](https://arxiv.org/pdf/quant-ph/0608101#page=5)
on extracting a single bit in the presence of quantum side information.

Let $U$ be the diagonal matrix with entries $u_i$ and let
$Y_x=\sum_w f_w(x)b_w b_w^\mathsf{T}$. Using the Frobenius norm,

$$
 \begin{aligned}
 \mathbb E_x\|Y_x\|_F^2
 &=\sum_{w,z}p_{wz}\mathbb E_x f_w(x)f_z(x)\le B+\rho s,\\
 \|U A_x U\|_F^2
 &\le\frac12\sum_{i,j}(u_i^4+u_j^4)(A_x)_{ij}^2
 \le\sum_i u_i^4=s .
 \end{aligned}
$$

The last inequality uses the row and column norms of a contraction. The
Frobenius inner product of $Y_x$ with $U A_x U$ is the sum of the sign
correlations at $x$. If every word in the sublist has average correlation at
least $e>0$, Cauchy–Schwarz gives $(es)^2\le s(B+\rho s)$. Thus at most
$B/(e^2-\rho)$ words get advantage at least $e/2$ on the erased row.

### 8.2 Restoring one mark

For fixed $x$, let $p_w$ and $p^0_w$ be the probabilities of output one on the
true and erased rows using the chosen advice for $w$. We claim

$$
 \sum_w |p_w-p^0_w|\le 4Bq^2.                                       \qquad(7)
$$

Write the circuit as $Q$ and its accepting projection as $\Pi$. Use the
reflected circuit $Q^\dagger(I-2\Pi)Q$ with $L=2q$ queries. Its amplitude from
the initial vector back to itself is $1-2p_w$. In the answer qubit's sign basis
each oracle call is a phase operation. Fixed gates absorb the fixed part of the
oracle and the change of basis.

Index the queries from $0$ through $L-1$. Let $v_{tw}$ be the incoming
erased-row state, $u_{tw}$ the corresponding true state, and $h_{tw}$ the state
arriving from the other end when propagating backwards through the erased
suffix, immediately after query $t$. Let $P_{tw}$ project onto the coordinates
whose phase changes for word $w$ at that query. These projections have pairwise
disjoint supports for fixed $t$. The difference $\Delta_{tw}$ between the true
and erased query gates is supported there and has norm at most two.

For either erased state, its map from the advice register is a fixed isometry
independent of $w$. For any such isometry $V$ and advice basis $e_i$,
Cauchy–Schwarz gives

$$
 \sum_w\|P_{tw}V\psi_w\|^2
 \le\sum_{w,i}\|P_{tw}V e_i\|^2\le B .
$$

This is where the dimension replaces a count of possible advice strings. The
usual telescoping bound on the first $t$ calls gives

$$
 \sum_w\|u_{tw}-v_{tw}\|^2
 \le 4t \sum_{j<t,w}\|P_{jw}v_{jw}\|^2\le4t^2 B.
$$

In the amplitude difference use the true prefix and the erased suffix. The term
at query $t$ splits into

$$
 \langle h_{tw},\Delta_{tw}v_{tw}\rangle+
 \langle h_{tw},\Delta_{tw}(u_{tw}-v_{tw})\rangle.
$$

Summed in absolute value over $w$, the first terms cost at most $2B$ and the
second at most $4tB$ by Cauchy–Schwarz. The total over $t$ is $2L^2B$. Halve
this to convert amplitudes to probabilities, giving (7).

Average (7) over $x$. Every remaining word needs a change in average success of
at least $e/2$, so there are at most $8Bq^2/e$ of them. Together with §8.1 this
proves (4). $\square$

## 9. Checks and scope

The [Lean project](../knowing/lean/README.md#independent-oracle-questions)
verifies the following parts of the argument.

- [Conditional averaging](../knowing/lean/Knowing/RandomCompletion.lean) and
  [agreement before a changed answer](../knowing/lean/Knowing/OracleVisits.lean)
  give the finite identities in §§2–3. The
  [hybrid estimate](../knowing/lean/Knowing/HybridProbes.lean) and
  [learning procedure](../knowing/lean/Knowing/SparseSimulation.lean) concern
  finite query profiles.
- [RosserComparison](../knowing/lean/Knowing/RosserComparison.lean) proves the
  descent given models agreeing on the standard proof checks, and verifies the
  quantifier conversion.
- [RecurringPatterns](../knowing/lean/Knowing/RecurringPatterns.lean) proves
  Lemma 5 given the specified switch values and a clock.
  [OracleDiagrams](../knowing/lean/Knowing/OracleDiagrams.lean) proves the
  closed-set description for arbitrary nonempty linearly ordered times.
  [UniversalMasks](../knowing/lean/Knowing/UniversalMasks.lean) covers the
  separate path construction and its gates.

- [AdvicePolynomial](../knowing/lean/Knowing/AdvicePolynomial.lean) gives the
  finite-field correlation estimate.
  [AdviceList](../knowing/lean/Knowing/AdviceList.lean) proves the dimension
  bound for arbitrary real unit vectors and symmetric contractions.
  [AdvisedRun](../knowing/lean/Knowing/AdvisedRun.lean) proves (4) given the
  reflected paths, their common linear dependence on the advice with the row
  blank, and the stated form of the erased measurement.

The [finite tests](../knowing/experiments/check_recurring_cells.py) reconstruct
every nonempty support on up to three bits with interleaved delays and check
16,715,572 implications. A
[second test](../knowing/experiments/check_oracle_masks.py) recovers 555
preorders on up to four positive indices and a least element.
[The quantum checks](../knowing/experiments/check_quantum_advice.py) use exact
arithmetic for advice weights, the trace test and the response to a mark. These
are small checks. The machine simulations, arithmetization, fixed points, model
existence, consistency conclusions and complexity class theorems are
mathematical proofs in this paper. They have not been formalized end to end.
