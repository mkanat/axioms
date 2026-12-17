# Which of Two Proof Problems Is Easy?

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Two families of unsatisfiable formulas differ by exchanging a plus and a minus
on one variable. On each formula we ask whether the shortest resolution proof
has at most $2^{N^{1/10}}$ lines or more than $2^{N^{4/5}}$, where $N$ counts
variables.

Assuming ZFC is consistent, we can choose the pair so that ZFC proves **exactly
one** problem has a polynomial-time algorithm, and the other is
EXPTIME-complete, but cannot prove which is which. The same result holds for
estimating proof width. In another family, assuming arithmetic soundness, ZFC
can refute each proposed polynomial-time algorithm individually. Even adding all
true universal statements of arithmetic does not let it prove that every such
algorithm fails.

These are constructed examples. A program description is encoded in the signs.
The program can check proofs in the very theory we ask to analyze it. We give
the exact change needed for finding a short proof instead of estimating its
length. In that setting the existence of an undecidable pair for a consistent
theory $T$ is equivalent to $T$ having no proof of $\mathrm P=\mathrm{NP}$.

## 1. The question about P and NP

Write down a program, its polynomial time limit and a particular SAT input. Does
the program get the right answer? This is a finite test. We can enforce the time
limit and find the correct answer by exhaustive search.

List all such clocked programs $M_0,M_1,\ldots$ and let $F(i,x)$ mean that $M_i$
fails on $x$. Use an explicit input convention in which an invalid encoding has
answer NO. The two alternatives are

$$
\begin{aligned}
 \mathrm P=\mathrm{NP} &\quad\Longleftrightarrow\quad
               \exists i\ \forall x\ \neg F(i,x),\\
 \mathrm P\ne\mathrm{NP} &\quad\Longleftrightarrow\quad
               \forall i\ \exists x\ F(i,x).
\end{aligned}                                                    \qquad(1)
$$

Here the equivalence uses
[NP-completeness of SAT](https://github.com/google-deepmind/formal-papers/blob/6fbdced1be1cb1154052f19f5ca64052e32dc819/PaperLib/Computability/Complexity/CookLevin/Reduction.lean).
The quantifiers range over natural numbers, with binary strings coded by
numbers. Taking clocks $(|x|+2)^k$ with $k$ included in the program description
covers all polynomial-time algorithms.

Suppose we could disprove the first thousand programs. Then we did it again for
the first million. What would it take to pass from separate proofs for
individual programs to **one proof** with the quantifiers in the second line of
(1)?

We use a fixed theory $T$ with effectively enumerable axioms that includes Peano
arithmetic (PA) or proves it under the standard interpretation of natural
numbers, as ZFC does. _Independent_ means that $T$ proves neither a sentence nor
its negation. Ordinary consistency suffices for our first pair. Later we specify
a stronger assumption. Throughout, the statements about algorithms concern
ordinary finite machines with no oracle.

Proving independence of (1) for ZFC would require excluding proofs of both
lines. The
[incompleteness theorems](https://plato.stanford.edu/entries/goedel-incompleteness/)
guarantee independent sentences under appropriate hypotheses. They do not
identify either line of (1) as one. We do **not** prove that P versus NP is
independent.

### 1.1 A way to see what independence would mean

Take a problem for which we can choose the sequence of sizes at which an
algorithm must do something difficult. Can the resulting problem exhibit the gap
between individual and general proofs? Can we do this without changing how the
inputs look, or making one answer rare?

We use a single template of 3-CNF formulas. A clause is a disjunction of
literals. Each clause here has exactly three different variables. Each variable
occurs twice positively and twice negatively. Every formula is unsatisfiable.
Resolution infers $A\lor B$ from $x\lor A$ and $\neg x\lor B$. A refutation ends
in the empty clause and may reuse any line. Length counts all lines used,
including input clauses. Width is the largest number of literals on a line.

An input has one of the following two properties.

| Answer | Width              | Length                 |
| ------ | ------------------ | ---------------------- |
| 1      | At most $N^{1/10}$ | At most $2^{N^{1/10}}$ |
| 0      | Above $N^{4/5}$    | Above $2^{N^{4/5}}$    |

In the first row a single proof meets both bounds. In the second row every proof
exceeds both. The same bit answers either question.

**Theorem 1.** For each consistent $T$ as above there are two families with the
following properties.

1. At each stage $m$ both families have the same number $N=\Theta(m^{10})$ of
   variables and the same variable in every clause slot. Corresponding formulas
   differ in precisely two signs, exchanged on one variable. In each family
   exactly half of the formulas have answer 1.
2. $T$ proves that one family has a polynomial-time decision algorithm and the
   other is EXPTIME-complete. It proves that exactly one is in P. For either
   specified family, membership in P is independent of $T$.
3. For every fixed deterministic predictor running in time $2^{o(N^{1/10})}$
   with $o(N^{1/10})$ advice bits, at every sufficiently large stage of the hard
   family its success probability is at most $1/2+2^{-\Omega(N^{1/10})}$ on the
   uniform distribution.

In part 3 the starting stage can depend on the predictor. The probability is
over the input. The predictor gets the entire formula. All algorithms and
reductions use deterministic multitape machines with binary variable numbers.

The construction will have a common integer parameter $e$ besides the choice of
family. Once we fix $e$, the decision problem takes **only a formula** as input.
The same template works for every theory and all values of $e$. A single choice
of $e$ for a given theory gives the two families of Theorem 1.

### 1.2 Previous work

[Hájek's work on descriptions of polynomial time, discussed by Regan](https://www.sciencedirect.com/science/article/pii/0304397595001468),
already illustrates how the choice of a machine description affects provability.
A language can have an easy algorithm even if it is hard to prove that a
particular presentation gives that language.

[Ben-David and Halevi](https://paperzz.com/doc/8704044/on-the-independence-of-p-versus-np)
characterized provability of separations such as (1) after adjoining all true
universal statements. They also constructed languages with widely spaced hard
inputs. Section 5 gives the counterexample bound we use from this line of work.
Our finite programs deliberately encode logical questions, so no inference about
the independence of a naturally given problem follows just from their existence.

[Berkholz](https://arxiv.org/pdf/1204.0775#page=2) proved EXPTIME-completeness
of the exact width problem.
[Atserias and Müller](https://arxiv.org/pdf/1904.02991#page=2) proved
NP-hardness of automating resolution. We use our earlier
[gap construction for estimates](estimating_resolution_width.md) and
[fixed incidence construction for proof search](short_or_long_resolution.md).
The features we want together are a pair separated by a single sign exchange, a
common balanced distribution at every stage for the estimates, and a choice of
active sizes that works even for very sparse sequences in the proof search
problem.

## 2. A balanced problem for every active length

At a fixed stage $m$ the data consist of a string $y$ of $m$ bits and a bit $z$.
At an inactive stage the answer is $z$. At an active stage the answer will be

$$
                       z\mathbin{\oplus}D_m(y).
$$

Either way, each pair with the same $y$ has one answer of each kind.

### 2.1 Choosing a bit against many guesses

Consider $u$ data rows $y$ and $v$ predictors. Predictor $i$ supplies two
guesses, one for each $z$. Let

$$
 c_{yi}=\#\{\text{correct guesses in row }y\text{ if }D_m(y)=0\}-1 .
$$

This belongs to $\{-1,0,1\}$. Choosing $D_m(y)=1$ reverses its sign.

**Lemma 2.** We can choose the $u$ bits in polynomial time in the table size so
that for every predictor the number of correct guesses among the $2u$ inputs
differs from $u$ by at most $\sqrt{uv}$.

Begin with $s_i=0$ for each predictor. On the next row, choose between adding
$c_{yi}$ to every $s_i$ and subtracting it from every $s_i$. Take the choice
giving smaller $\sum_i s_i^2$, breaking ties in favor of addition. The average
of the two possible sums is

$$
                   \sum_i s_i^2+\sum_i c_{yi}^2 .
$$

So the sum increases by at most $v$ per row. At the end $s_i$ is exactly the
number correct minus $u$. This proves the bound. We can use integer arithmetic
throughout. $\square$

### 2.2 Which predictors?

Reserve the $m$-bit strings beginning with $\lceil m/2\rceil$ zeros. On every
other row use Lemma 2, with rows in lexicographic order. Use all binary programs
of length at most $\lfloor m/4\rfloor$ on input $(y,z)$, running each for $2^m$
steps. Use a program format with a self-delimited machine followed by arbitrary
initial tape data. Count an invalid program, timeout or invalid answer as a
guess of 0. Thus $u\le 2^m$ and $v<2^{m/4+1}$. Even if the predictor guesses
every reserved answer correctly, its overall success is at most

$$
       \frac12+\frac{\sqrt{uv}+2^{\lfloor m/2\rfloor}}{2^{m+1}}
                          =\frac12+O(2^{-3m/8}).                \qquad(2)
$$

There is a fixed $2^{O(m)}$ time algorithm computing $D_m(y)$. It can generate
the entire table for every request. A universal machine with polynomial overhead
suffices. In particular, the time bound for generating the table may be much
larger than $2^m$.

On the reserved rows use the remaining bits for a self-delimiting machine
description, a word $w$, a unary bound $1^t$ and padding. Return 1 just when the
machine accepts $w$ within $2^t$ steps. Use 0 on ill-formed rows. This again
costs $2^{O(m)}$ time.

If all sufficiently large stages are active, the problem is EXPTIME-hard. For
any language decided by a machine in time $2^{p(|w|)}$ for a polynomial $p$, put
$t=p(|w|)$, set $z=0$ and choose $m$ polynomially large enough to fit the
description and pass the fixed starting stage. This is why we reserved the rows.
We get hardness under polynomial-time many-one reductions and a prediction bound
on the whole distribution.

## 3. Ordinary formulas with a fixed incidence graph

An **event program** $e$ runs on an empty tape. A step may emit one mark. After
halting it emits nothing. The predicate $E(e,m)$ asks whether step $m$ emits a
mark. We can compute it by simulating just $m$ steps, in time polynomial in $m$
and the description length.

The input to one fixed machine is

- a field of $m$ bits holding a self-delimited program $e$ and padding,
- one branch bit $j$,
- the $m$ data bits $y$ and the final bit $z$.

Use stages large enough to fit the fixed program. For branch 0, stage $m$ is
active if $E(e,m)$ holds. For branch 1 reverse this rule. The machine outputs
the bit from §2 for the chosen stage. It runs in $2^{O(m)}$ time, uniformly in
all fields. Repeating the same calculation on the two values of $j$ does not
require changing the machine.

### 3.1 From a machine to a pair of signs

Use
[Lemma 3 of the width paper](estimating_resolution_width.md#2-a-game-small-enough-to-describe)
with this one machine. Its deterministic computation becomes a reachability game
on $p=\Theta(m)$ bits. The initial claim is that the machine accepts. A player
justifies a claimed cell of the computation by giving the predecessor cells. The
opponent can challenge any one of them. At time zero the input decides which
claims are true. Consequently the initial position wins exactly for answer 1.
Only the start word varies, with each input bit occurring once in that word.

The
[formula of §§3–6](estimating_resolution_width.md#3-turning-play-into-clauses)
requires all plays from the start to fit on a board with too few positions. It
is contradictory on either answer. On a win, excluding winning positions in
order gives one refutation of width $O(p)$ and length $2^{O(p)}$. On a loss the
construction forces large width and length simultaneously. Here are the
parameters to make the bounds in §1 explicit.

Use dimension $r=19$, indicator block length 1 and side
$q=\lceil Kp^{9/20}\rceil$. The estimates there are

$$
\begin{aligned}
             N &= \Theta(pq^{20})=\Theta(m^{10}),\\
  W,\ \log_2 L &\ge \Omega(q^{18})=\Omega(p^{81/10})
                       \quad\text{on a loss}.
\end{aligned}
$$

Here $W$ and $L$ are the minimum width and length. The lower bounds eventually
exceed $N^{4/5}=O(p^8)$. Choose the fixed $K$ large enough that on a win the two
upper bounds, for width and logarithm of length, are at most $N^{1/10}$. As in
the [size calculation there](estimating_resolution_width.md#length), the
logarithm of the polynomial overhead per position is $o(p)$ for each fixed $K$.
The coefficient of $p$ in the winning bound can be chosen before $K$.

All variable counts include the
[conversion to exact occurrences](estimating_resolution_width.md#33-exact-occurrences-and-fixed-slots).
The start unit uses its own copy of a variable in a cycle of implications. Its
only spare occurrence takes the opposite sign. Changing $j$ exchanges these two
signs and leaves every other slot alone. Different input bits use disjoint
pairs.

Use an ordered list of clauses with the prescribed slots. Rename variables by a
fixed permutation at each stage so that the first variable in the first clause
is named $m$. This lets the reader recover the stage. The designated sign pairs
give all the fields. One can regenerate and compare the entire formula in
polynomial time. Reject apparent stage numbers outside the possible range before
regenerating. In particular $m\le N$, and the list has $4N/3$ clauses. We start
beyond a single fixed cutoff for the estimates above. This convention avoids all
small exceptions. Invalid strings may be rejected and are excluded from the
distribution on formulas.

### 3.2 The exact criterion

**Theorem 3.** The estimation problem on a fixed branch is in P if and only if
only finitely many stages are active on that branch. At every sufficiently large
active stage the prediction bound of Theorem 1 holds. If the branch is
eventually active the problem is EXPTIME-complete.

**Proof.** With finitely many active stages we can store their answers in a
finite program and otherwise return $z$. On the other hand, compose any proposed
predictor with the polynomial-time formula generator. Fix $e$ and $j$ in the
program. On input $(y,z)$ this computation runs in $2^{o(m)}$ time if the
predictor runs in $2^{o(N^{1/10})}$ time. It is therefore among the computations
tested in §2 at all sufficiently large $m$.

The same argument works if we write $o(m)$ bits of advice into the program for
each $m$. A fixed interpreter and the data use $O(1)$ plus a constant times the
advice length in program bits. All instances at the stage have the same encoded
length, using fixed-size sign slots and fixed-width variable names. Bound (2)
now proves the assertion for predictions and rules out polynomial time at
infinitely many active stages. There is no circular time estimate. A tested
program that tries to generate the whole table must still meet the simulation
cutoff.

The reserved rows give EXPTIME-hardness when the branch is eventually active. To
decide the problem on either branch, read the fields and run the $2^{O(m)}$
machine. $\square$

The set of programs whose branch 0 is in P is therefore $\Sigma^0_2$-complete.
Here $\Sigma^0_2$ means statements of the form $\exists k\,\forall t\,R(k,t)$
with a computable test $R$. Finitely many marks is such a statement. In the
other direction, start with $k=0$ and search successively for a $t$ falsifying
$R(k,t)$. On success emit a mark and increment $k$. There are finitely many
marks exactly when the given statement holds. This proves the completeness
assertion by an effective map on programs.

## 4. The two branches

We recall the
[Rosser argument](https://plato.stanford.edu/entries/goedel-incompleteness/) to
specify exactly which logical assumption is needed. Proof codes include evidence
of the enumeration of any nonlogical axioms they use, so checking a code is
primitive recursive. Write $p(a)$ for the test that $a$ proves the sentence $R$
below in $T$, and $q(b)$ for the test that $b$ proves its negation. The diagonal
lemma gives a sentence $R$ for which PA proves

$$
          R\quad\longleftrightarrow\quad
          \forall a\left(p(a)\ \Longrightarrow\
                            \exists b\le a\ q(b)\right).       \qquad(3)
$$

The bounded test inside the universal quantifier is the one we will actually
program.

If $a$ proves $R$, consistency rules out every proof of $\neg R$. In particular
$T$ can check each code through $a$ and prove there is none in that range. It
can also verify $p(a)$. This proves $\neg R$ in $T$, a contradiction. If $b$
proves $\neg R$, consistency rules out every proof of $R$. Now $T$ can exclude
$p(a)$ for each $a<b$. For every $a\ge b$ it can use $b$ itself in (3). This
proves $R$ in $T$, again a contradiction.

**Proof of Theorem 1.** Choose $e$ to emit a mark on every transition while
checking the cases $a=0,1,\ldots$ of (3), in order. It permanently stops marking
if it finds a failure. The checking may take many transitions. Each finite check
terminates provably in PA. If $R$ holds, every stage is active for branch 0.
Otherwise, after the first failure, every stage is active for branch 1. By
Theorem 3 we obtain

$$
\begin{aligned}
   \text{Branch 0 is in P}&\quad\longleftrightarrow\quad \neg R,\\
   \text{Branch 1 is in P}&\quad\longleftrightarrow\quad R.
\end{aligned}                                                   \qquad(4)
$$

In both cases the opposite branch is EXPTIME-complete.

It matters that the implications in (4) are provable **inside** the theory. To
see the arithmetic needed here, use the assertion that a clocked program is
correct for every encoded stage and choice of bits. The reductions are bounded
loops on strings and finite tables. The game computation is iterated for at most
the number of positions. In the grid proof the averages can be cleared of
denominators and counted over the finite choices of a restriction. The
inductions over derivations and positions are ordinary integer inductions. All
asymptotic comparisons used to separate the two rows reduce to fixed powers,
logarithms and exponentials. In particular PA proves that the clock of each
fixed polynomial program, including the generator, eventually fits in $2^m$.
Lemma 2 then excludes it on any sufficiently large active stage. On an
eventually inactive branch, a bound on the last such exception gives a finite
table by bounded computation. These arguments use no reflection principle about
the truth of theorems of $T$.

Thus $T$ can argue by cases on (3) and prove the disjunction. If it could decide
P membership for either branch it would decide $R$. The individual predictions
and formula conditions follow from §§2–3. $\square$

From outside, given consistency, we can also say which branch is hard. There is
no proof of $R$, so the antecedent in (3) is always false. Branch 0 is hard. It
is the theory's ability to justify that conclusion which (4) limits.

## 5. Even after adding all true universal statements

Let $T^+$ be $T$ with every true $\Pi^0_1$ sentence adjoined. These include all
true assertions that a particular primitive recursive test passes on every
natural number. This is a much stronger assumption about the available axioms.
The full list of such truths cannot be effectively enumerated.

If a particular polynomial-time algorithm works on every input in a decidable
problem with a primitive recursive reference test, that fact is one of the
available truths. This is why Theorem 1 cannot simply be repeated in $T^+$. Its
easy branch will be provably easy there. We can still obtain independence for a
**hard** problem.

### 5.1 How far must we look for a counterexample?

Here is the version of the
[Ben-David–Halevi criterion](https://simons.berkeley.edu/sites/default/files/docs/17458/shaibendavidtfcsjointslides.pdf#page=30)
we need. Assume from here through §5 that $T$ is arithmetically sound. For a
concrete primitive recursive relation $A(k,s)$, write

$$
                  S_A=\forall k\ \exists s\ A(k,s).
$$

Use the standard program for testing $A$ and its representation in arithmetic.
Call a program _provably total_ if $T$ proves that it halts on every input. The
choice of the program matters.

**Lemma 4.** $T^+$ proves $S_A$ if and only if there is a program $g$ provably
total in $T$ such that in the ordinary natural numbers

$$
                       \forall k\ \exists s\le g(k)\ A(k,s).
                                                               \qquad(5)
$$

**Proof.** A proof in $T^+$ uses only finitely many additional axioms. Combine
them into one true sentence $\forall t\,B(t)$ with a primitive recursive test.
Then $T$ proves

$$
       \forall k\ \exists u\ \big(A(k,u)\ \lor\ \neg B(u)\big).
$$

So $T$ proves total the program searching in order for such a $u$. In fact $B$
never fails, so the output works in (5).

Conversely, adjoin the true universal statement that whenever a finite
computation of this program on $k$ returns $v$, some $s\le v$ satisfies
$A(k,s)$. The computation and the bounded search are both finite checks. Use the
proof of totality to obtain $S_A$. $\square$

For (1), one can take $A(k,s)$ to say that **each of the first $k$ clocked
programs** fails on some SAT input of length at most $s$. PA proves that $S_A$
is the second line of (1). Thus, if $\mathrm P\ne\mathrm{NP}$ is true,
independence in $T^+$ is equivalent to the absence of any bound (5) provably
total in $T$. For each proposed bound there must be violations at arbitrarily
large indices, since finitely many exceptions can be patched. No eventual
domination in the other direction is required. A proof of
$\mathrm P=\mathrm{NP}$ in $T^+$ is already excluded by soundness. Conversely,
if P equals NP, the correctness of a fixed solver is itself a true universal
sentence, so $T^+$ proves the equality.

The direction of a time consequence is worth spelling out. Use one universal
search procedure dovetailing candidate assignment finders with a fixed
polynomial simulation overhead. Verify every returned assignment. A fixed
polynomial-time finder gets at least a fixed inverse-polynomial share of the
computation, for instance by giving the first $r$ machines one step each in
round $r$. Stop after $(n+2)^k$ steps on an input of length $n$, returning NO on
timeout. A large enough fixed $k$ works on every input if and only if
$\mathrm P=\mathrm{NP}$. For the forward implication the procedure itself
decides SAT. For the reverse implication recover an assignment by deciding SAT
with one more variable fixed at each step.

Now let $A(k,s)$ ask whether this particular cutoff fails anywhere through
length $s$. If $T^+$ cannot prove the separation, for each $T$-provably total
increasing function $g$ there are arbitrarily large $k$ for which the cutoff
works on **every** length through $g(k)$. Indeed, if only finitely many cutoffs
work through their given lengths, every cutoff must fail somewhere, since a
correct cutoff makes every larger one correct. Hardwire failure lengths for the
exceptional cutoffs and use $g$ elsewhere. This gives (5), a contradiction.
Taking $g$ very large makes the exponent small relative to the lengths on a long
interval. The exponent can change between intervals. This does not give a single
fixed polynomial that works at all lengths. See
[Ben-David's discussion of the intervals](https://simons.berkeley.edu/sites/default/files/docs/17458/shaibendavidtfcsjointslides.pdf#page=25)
and
[Schlesinger's Lean treatment of the algorithmic part](https://www.cslib.io/cslib-frontier/CslibFrontier/Computability/Complexity/ProofSystem/BenDavidHaleviBridge.html).

None of these consequences follows here from merely supposing that $T$ cannot
prove the separation. The step adjoining the true universal statement about $g$
uses the extra axioms.

### 5.2 A program which waits long enough

**Theorem 5.** There is a fixed branch of the formula template of §3 whose
estimation problem is outside P and independent of $T^+$ as to membership in P.
For each individual clocked polynomial-time program, $T$ proves it wrong on that
branch.

**Proof.** Number finite proofs. At index $i$ take the program whose totality is
proved by proof $i$ in $T$, substituting the constant zero program for a
malformed proof or a different conclusion. Call the result $g_i$. Use a fixed
syntactic form for totality. Every program with a proof in this form occurs, and
every listed program is total by soundness.

At task $k$, wait for all $g_i(k)$ with $i\le k$ to halt. Wait also until the
elapsed time strictly exceeds every one of their outputs. Emit one mark, then
begin task $k+1$. This is a single finite event program. Each task eventually
ends. Branch 0 therefore lies outside P by Theorem 3.

Let $A(k,s)$ say that by step $s$ the program has emitted at least $k+1$ marks.
For any fixed $i$ and every $k\ge i$, $A(k,g_i(k))$ fails. So no program
provably total in $T$ gives (5). By Lemma 4, $T^+$ cannot prove infinitely many
marks. By the equivalence of Theorem 3 it cannot prove nonmembership in P.
Soundness excludes a proof of membership.

Finally every given clocked estimator fails somewhere. A specific failure can be
verified in $T$ by a finite computation. This gives a separate refutation for
every standard program. $\square$

For this example we know exactly why the counterexamples are so far apart. We
put the waiting rule there ourselves. We have no such rule for the failures of
SAT solvers.

## 6. What changes when an algorithm must produce a proof?

An **automatizer** is a deterministic algorithm which, on every unsatisfiable
input in the family, writes a resolution refutation in time polynomial in the
input length plus the shortest refutation length. The algorithm gets the formula
alone. It need not print a shortest proof.

For this section use a second template in which the two possible lengths are
$O(N)$ and greater than $2^{N^{9/10}}$. Keep the exact three-literal clauses and
two occurrences of each sign. The following three properties of a family will
coincide.

1. A polynomial-time algorithm distinguishes the two lengths.
2. A polynomial-time algorithm produces a valid refutation on every short input,
   with no correctness requirement on long inputs.
3. There is an automatizer on the family.

Property 3 implies 2 by imposing the polynomial cutoff for linear proofs.
Property 2 implies 1 by checking the printed proof. On the long side eventually
the cutoff is too small even to print a valid proof. All statements allow
hardwiring finite exceptions. The reverse direction is specific to the
constructions below.

If $\mathrm P=\mathrm{NP}$, every family has property 3. Ask if a given proof
prefix can be completed within a unary bit budget. This is an NP question.
Double the budget until a completion exists, then recover one bit at a time. A
proof of $l$ lines can be written in $O(l(N\log(N+2)+\log(l+2)))$ bits using
signed variable names and parent indices. It suffices to use the variables of
the input. This is the
[usual proof search argument](short_or_long_resolution.md#8-consequences-for-proof-search).

### 6.1 A polynomial test on the input bits

Let $a(e,j,m)$ be a Boolean test computable in polynomial time on padded program
and branch fields and $1^m$. For a string $y$ of length $m$, use an NP verifier
accepting under the following conditions.

- When $a=0$, accept without using the witness.
- When $a=1$, accept precisely a satisfying assignment of the SAT input $y$.

A fixed polynomial-size circuit at each $m$ implements this verifier with the
program, branch, input and witness bits as inputs. For example, write out a
bounded machine computation in successive rows of gates for the cell updates.
Use the truth table of each gate of fan-in at most two to require the right
output. Require acceptance. Fix each visible input bit by a unit. Keep the
witness bits free.

Use fresh private padding variables and all sign combinations on them to expand
short clauses to triples on distinct variables. In particular, for each visible
input bit use two private variables and reserve all eight triples on the bit and
those variables. With input bit 1 take the four triples containing the positive
literal. With input bit 0 take the four containing the negative literal. The
circuit constraints are fixed. The resulting source has polynomially many
variables. When $a=0$ an assignment is computable directly by taking zero
witness bits and evaluating the circuit.

Apply
[Theorem 1 of the fixed incidence paper](short_or_long_resolution.md#results)
with $\epsilon=1/10$. It gives the two stated bounds and a polynomial algorithm
turning a satisfying assignment of the source into a linear ordered refutation.
We make one modification to ensure that a branch bit still exchanges only
**one** pair of signs.

For a source triple, the construction has a control variable $Q$ and a unit
fixing whether that triple is present. For the eight triples of a visible bit,
drop those eight units. Introduce a master $B$ fixed by **one** unit. For each
affected $Q$, let $D$ be $B$ or $\neg B$ according as the triple is used for bit
1 or bit 0. Add

$$
                        (\neg D\lor Q),\qquad(D\lor\neg Q).
$$

On the short side resolve on $B$ to recover every needed control unit. Put these
masters before the old controls in the elimination order. On the long side
setting the masters to their true values recovers exactly the old control units.
A refutation restricts to one of no greater length. To see this, retain
subclauses of unsatisfied lines, carrying a parent when a pivot has been
assigned or has disappeared, and resolving the retained subclauses otherwise.

Perform the exact occurrence conversion **after** this modification. Order the
copies of $B$ on its implication cycle as the fixed negative copies, then its
unit copy, then the fixed positive copies, between the two visits to the master.
Process the fixed negative copies in forward order, the fixed positive copies in
reverse order, then the unit copy. For either sign this gives the order needed
for
[recovering all master clauses](short_or_long_resolution.md#51-splitting-a-variable).
The extra cost is linear. The projection identifying copies and setting the
private padding variables still works in the lower bound. There is just one
spare occurrence of the unit copy, of sign opposite to the unit. The change to
the size is at most a constant factor, and we take the grid dimension with
strict slack as in the original proof. The input fields can be read back as in
§3.

If the test is eventually 0, this family has property 3, by the explicit short
proofs and a finite table. If the test is eventually 1, property 1 decides SAT
except for finitely many lengths and therefore implies $\mathrm P=\mathrm{NP}$.
These observations already give the precise logical condition for a pair.

### 6.2 A pair for actual proof search

**Theorem 6.** Let $T$ be consistent and effectively axiomatized as in §1. There
is a pair of families in the template of §6.1 for which automatizability of each
individual family is independent of $T$ if and only if

$$
                        T\nvdash\mathrm P=\mathrm{NP}.
$$

When this condition holds, $T$ proves that at least one family is automatizable,
and that both are automatizable exactly when $\mathrm P=\mathrm{NP}$. The
stronger theory $T+(\mathrm P\ne\mathrm{NP})$ proves exactly one is
automatizable and cannot decide which. The claims hold as well for properties 1
and 2.

**Proof.** A proof in $T$ of equality would prove automatizability in general.
Conversely, if $T$ lacks such a proof then $U=T+(\mathrm P\ne\mathrm{NP})$ is
consistent. Use the Rosser sentence $R_U$ for $U$ in the program of §4. The test
for branch 0 reads its mark at step $m$. Branch 1 takes the opposite value. Let
$C_j$ denote any of the three properties. The arguments just given prove in $T$
that

$$
\begin{aligned}
 C_0 &\ \longleftrightarrow\
           (\mathrm P=\mathrm{NP})\ \lor\ \neg R_U,\\
 C_1 &\ \longleftrightarrow\
           (\mathrm P=\mathrm{NP})\ \lor\ R_U.
\end{aligned}                                                    \qquad(6)
$$

The consequences about one or both follow by propositional logic. Each
individual property is independent in $U$ by (3) for $U$, and therefore
independent in $T$. $\square$

The hypothesis concerns what $T$ can prove. We have no proof here that ZFC
satisfies it.

### 6.3 Very sparse hard sizes

There is a subtlety if the event program marks infinitely many steps with no
bound on the gaps. An algorithm might get SAT right just at the marked lengths.
We give a test $a$ that deals with that possibility.

**Theorem 7.** From any event program $e$ we can effectively construct a family
as in §6.1 on which each of properties 1–3 is equivalent to

$$
       (\mathrm P=\mathrm{NP})\quad\lor\quad
                     (e\text{ emits finitely many marks}).     \qquad(7)
$$

Under $\mathrm P\ne\mathrm{NP}$ the index set of programs giving automatizable
families in this construction is $\Sigma^0_2$-complete.

**Proof.** Mark number $i+1$ opens a test of SAT program $M_i$, numbering
programs from zero. Size $n$ is eligible for that program if $n\ge i$ and the
mark has appeared by step $n$.

For each $(i,r)$ fix a machine that checks all SAT inputs of length $r$ for an
error by $M_i$. It emits a signal only upon finding one. This exhaustive
computation can take a very long time. At size $n$ use the following
polynomial-time rule.

1. Simulate $e$ for $n$ steps. Determine eligibility at every size through $n$.
2. For each eligible $i$ at size $n$, try the error checks on all earlier
   eligible sizes $r<n$, for $n$ steps **each**.
3. Make $n$ active if some eligible $i$ has no observed error in these checks.

There are at most $(n+1)^2$ simulations with a common step cutoff. Use a fixed
interpreter for the error checks so even the preparation of a very large
polynomial clock counts against the cutoff.

Suppose $\mathrm P\ne\mathrm{NP}$. Every $M_i$ fails at arbitrarily large
lengths, since a last error could be patched by a finite table. If its test
opens, take the **first** eligible length at which it fails. That length is
active. At every earlier eligible size the solver is correct. The requirement
$r<n$ is essential even if a mistake is discovered immediately.

If infinitely many tests open, every program therefore fails at some active
length. Property 1 would supply a solver correct at every such length, by
generating the formula and distinguishing its two proof budgets. We can patch
any initial lengths outside the template. This is a contradiction.

If only finitely many tests open, eventually all have been closed by discovered
errors. The family is then eventually inactive, and property 3 holds. The case
$\mathrm P=\mathrm{NP}$ follows from general proof search. This proves (7). The
classification follows from the last paragraph of §3. $\square$

**Corollary 8.** Assume $T$ is arithmetically sound. If
$\mathrm P\ne\mathrm{NP}$ is true, there is a family in §6.1 for which
automatizability is independent even of $T^+$.

Use the program of Theorem 5 in Theorem 7. The property is false, so soundness
rules out a proof of it. A proof of its negation would prove infinitely many
marks by (7), contradicting Theorem 5. The reasoning establishing (7) is
available in PA. The assumption about P versus NP enters only when we assert the
actual falsity of the property.

## 7. Checks and scope

The
[Lean project](../knowing/lean/README.md#which-of-two-proof-problems-is-easy)
checks the following parts.

- [SignChoice](../knowing/lean/Knowing/SignChoice.lean) and
  [BalancedChallenge](../knowing/lean/Knowing/BalancedChallenge.lean) prove the
  squared discrepancy bound for one table against all predictors, with a choice
  of opposite answers for each row.
- [VisibleEvents](../knowing/lean/Knowing/VisibleEvents.lean) and
  [MachineEvents](../knowing/lean/Knowing/MachineEvents.lean) relate infinitely
  many successful stages to totality of the partial recursive programs of
  mathlib. [FiniteClock](../knowing/lean/Knowing/FiniteClock.lean) proves
  primitive recursiveness of the stage test given a primitive recursive list of
  total codes. It proves the failure of each listed bound above every cutoff.
- [SelectedTables](../knowing/lean/Knowing/SelectedTables.lean) proves the
  equivalence between eventual prediction and finitely many marks for an
  explicit table model. The model assumes that the number of tested predictors
  eventually covers every index, that there are more rows than predictors and
  that one predictor copies the last bit.
  [TwoBranches](../knowing/lean/Knowing/TwoBranches.lean) checks both settings
  of a universal test.
- [ActiveSizes](../knowing/lean/Knowing/ActiveSizes.lean) checks the delayed
  test of §6.3 given sound and eventually complete evidence of errors. The
  selection theorem assumes arbitrarily late errors and the ability to handle
  any finite initial segment. The theorem `delayed` in
  [TwoBranches](../knowing/lean/Knowing/TwoBranches.lean) applies it to the
  totality test.

A bounded approximation to mathlib's program evaluator need not run in
polynomial time in its stage parameter. In the paper the event program does the
work over as many transitions as necessary. The polynomial-time observer
simulates only the specified number of transitions. Stretching the computation
this way preserves whether the number of marks is finite.

The [executable tests](../knowing/experiments/check_proof_intervals.py) cover
4,096 pairs of predictors on three rows and 65,536 schedules of openings and
discoveries. On six small pairs of formulas they check the sign exchange and
unsatisfiability. They replay four game proofs and twelve ordered proofs of the
second construction. These examples test the transformations. The asymptotic
lower bounds use large boards.

The arithmetization, Rosser argument, time bounds, reductions to formulas and
conclusions about PA and ZFC are paper proofs. No formalization of the
consistency or soundness of those theories is assumed to be available. The open
question from §1 concerns the specific predicate $F$ about ordinary SAT. Our
examples show why proving each individual failure can leave that question
unsettled.
