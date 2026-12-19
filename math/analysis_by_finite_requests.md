# Analysis by Finite Requests

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

What could the Observer supply as the square root of two? No ratio of two
numerals works. We construct a single written rule that answers requests for
accuracy. We prove that multiplying its answer by itself, in the sense defined
below, gives exactly two. The construction never asks for a point at the end of
an infinite process.

Starting with the arithmetic of Collections we derive comparison, arithmetic,
square roots and convergence with a specified rate for nonnegative quantities. A
bounded family has a least upper bound in this system exactly when a program can
answer certain questions about pairs of ratios. A stronger form of the question
characterizes the ability to produce a term as close to the top as requested.
For increasing sequences the latter program gives a convergence rate, and
conversely. We construct both programs for a class of families indexed by
arbitrary written binary rules. We also give a family of increasing sequences on
which reading the terms cannot uniformly solve even one request.

Throughout, a construction gives a finite rule or runs one on a particular
request. The proof may quantify over all requests, every term of a sequence or
an infinite family of rules. In particular, to say that a rule gives the limit
we must prove something about infinitely many terms. To use it once we need only
a finite calculation.

## 1. What is the Observer given?

Start with distinct present individuals A and B. Write 0 for B and $Sx$ for the
Collection of A with the numeral described by $x$. The second member is B or a
Collection. Every such pairing is legal. We use the
[proof of induction](why_induction_works.md) for these writings and the
[arithmetic programs](arithmetic_proofs.md) for operations on them. As in those
papers, a computation from written descriptions can use the supplied parts. The
[reading construction](../computation/reading_and_writing_collections.md)
explains how three individuals suffice when the marks have to be read by
Similarity.

We can now ask more of a computation than a single numerical answer. Given any
numeral $n$, supply two ratios whose difference is at most

$$
e(n)=\frac{1}{Sn}.
$$

Here $1=S0$. The request for $n=0$ permits a difference of 1. The request for
$n=3$ permits a difference of $1/4$. We choose this convention so that every
request has a positive denominator. Every positive ratio has a still smaller
tolerance, as we prove below.

### 1.1 What do the two ratios mean?

Suppose the rule returns $[2/2,4/2]$ at the first request and $[5/4,7/4]$ at the
second. If a later response puts its lower end above $7/4$, something has gone
wrong. The first requirement is that no lower end ever exceeds any upper end.

A **name** is one program with a proof of both requirements. Write its response
to $n$ as $[l_n,u_n]$. The requirements are

$$
l_i\leq u_j\quad\text{for every }i,j,\qquad
u_i\leq l_i+e(i)\quad\text{for every }i.
$$

Nested intervals would be a stronger demand. Pairwise agreement suffices.
Nothing in the definition says that a real number already lies in all these
intervals. In particular, this is a definition of what counts as a satisfactory
answer to a question. It adds no individual and no operation to the axioms.

[Names](lean/ReasonProblem/Approximation/Names.lean) gives the precise
connection with execution. For any proposed program of the required input and
output form, `checks` says that validity is equivalent to acceptance of every
pair of requests by an explicit program. Given a name, `delivered` and
`certified` prove the assertions about the outputs of actual finite runs.

Testing a thousand pairs gives a thousand successful checks. The proof
accompanying the name has to cover arbitrary pairs. In this paper these are
finite proofs in Lean. We do not assume that the Observer can recognize every
valid program or that all these proofs have been translated into the arithmetic
paper's proof calculus.

[Which Programs Name a Number?](../computation/which_programs_name_a_number.md)
shows how to remove the need to supply this proof as input. One direct
correction gives a name for every proposed program of the right form. It leaves
every reply of a valid program unchanged. It also explains why no sound search
for proofs of validity can succeed in every valid case.

### 1.2 How do we compare ratios?

A ratio is two numerals $a,t$. We display them as $a/b$ where $b=St$. The
convention prevents division by zero. To compare $a/b$ with $c/d$, compare $ad$
with $cb$. Two writings agree when both comparisons hold. Addition gives
numerator $ad+cb$ and denominator $bd$, multiplication gives $ac$ and $bd$, and
subtraction uses the positive part of $ad-cb$. Throughout this paper a
difference that would be negative is zero.

All the arithmetic in this description has already been derived on numeral
writings. For example, when $b=St$ and $d=Sv$,

$$
bd = S(v+t(Sv)).
$$

Thus we can write the second entry of the result directly. Comparing numerals
uses the remainder test from [finite membership](finite_membership.md). The
proofs in [Products](lean/ReasonProblem/Approximation/Products.lean),
[Ratio](lean/ReasonProblem/Approximation/Ratio.lean),
[Algebra](lean/ReasonProblem/Approximation/Algebra.lean) and
[Inequality](lean/ReasonProblem/Approximation/Inequality.lean) justify the
order, cancellation and arithmetic identities used below.
[Write](lean/ReasonProblem/Approximation/Write.lean) supplies instructions for
the operations. There is no primitive for division.

### 1.3 How small a tolerance will settle a strict comparison?

If $p<q$ and the displayed denominators are $b,d$, the cross products differ by
at least 1. Hence

$$
p+\frac{1}{bd+1}<q.
$$

The request $bd$ suffices, without reducing either ratio. In particular, if
$p\leq q+e(n)$ for every $n$, then $p\leq q$. Otherwise the request just
computed for the reverse gap would contradict the proposed inequalities. We will
use this argument repeatedly. It requires only a finite answer to a proposed
strict gap. See `gap` and `close` in
[Precision](lean/ReasonProblem/Approximation/Precision.lean).

## 2. When do two rules give the same value?

We first define an order in the proof. A comparison of two **values** can say
something about every pair of replies, even when no single test of that
comparison is available.

Write $x\leq y$ when every lower reply of $x$ is at most every upper reply of
$y$. Write $x\sim y$ when both directions hold. Write $x<y$ when we have two
requests with the upper reply of $x$ strictly below the lower reply of $y$.

For transitivity, suppose $x\leq y\leq z$. Fix $i,j$. For any $n$,

$$
l_i(x)\leq u_n(y)\leq l_n(y)+e(n)\leq u_j(z)+e(n).
$$

Apply §1.3. Thus $\sim$ is an equivalence relation. A constant reply $[q,q]$
embeds each ratio and preserves and reflects comparisons. The upper and lower
replies to a request bound the name in this order.

A strict comparison has a finite witness. If there can be no such witness for
$x<y$, every lower reply of $y$ is at most every upper reply of $x$. This proves
$y\leq x$. It gives no general instruction for deciding equality. For any two
ratios $a<b$ we can, however, show $x\leq b$ or $a<x$. Choose $k$ by §1.3. Test
whether $l_k(x)\leq a$. Success gives

$$
u_k(x)\leq a+e(k)<b.
$$

Failure witnesses $a<x$. Both answers can be correct. See
[Order](lean/ReasonProblem/Approximation/Order.lean), especially `Le.chain`,
`intermediate` and `split_gap`.

## 3. Computing with names

Each operation below makes a new program from the operand programs. For a
requested width $e$, asking for width $e/2$, $e/3$ or $e/t$ with $t$ a positive
numeral only requires multiplying the requested denominator.

### 3.1 Sums and differences

Ask both rules for width $e/2$. Return the sums of the lower ends and of the
upper ends. For a difference use the first lower end minus the second upper end,
and the first upper end minus the second lower end. In both cases the widths add
to at most $e$. Truncation at zero can only reduce the width. The agreement of
two replies follows by applying the corresponding ratio inequalities to the four
operands.

Addition is commutative and associative up to $\sim$. It preserves order and
admits cancellation. In particular,

$$
x-y\leq z\quad\Longleftrightarrow\quad x\leq y+z.
$$

The proof of cancellation deserves attention. Different occurrences of the same
program can be asked for different precisions. To cancel $z$ from $x+z\leq y+z$,
take finer replies throughout, allowing at most $e/3$ each for replacing an end
of $x$, an end of $y$ and the two occurrences of $z$. Cancel a common ratio. The
result bounds any lower reply of $x$ by any upper reply of $y$ plus $e$. Now use
§1.3. [Sum](lean/ReasonProblem/Approximation/Sum.lean) proves `Le.remove`,
`restore_eq` and `diff_iff`.

### 3.2 Products

The first upper reply of $x$ gives a bound. Its numerator plus 1, written $B_x$,
bounds even the upper ends of all subsequent replies, since every lower end is
at most that first upper end and all widths are at most 1.

Ask both operands for width $e/(1+B_x+B_y)$. Return the products of the lower
ends and of the upper ends. If the input intervals are $[b,a]$ and $[d,c]$, the
extra amount in $ac$ beyond $bd$ is covered by

$$
b(c-d)+c(a-b).
$$

Our choice of widths bounds this by $e$. Again all pairs of requests agree.
[Product](lean/ReasonProblem/Approximation/Product.lean) proves the error bound,
associativity, distributivity and independence of the representatives used for
both operands.

### 3.3 Reciprocals

A strictly positive lower reply $p$ tells us how accurately to ask for $x$. If
$p$ has denominator $d$, then $1/d\leq p$. Ask for width $e/(1+d^2)$. Raise the
lower end to at least $p$ and leave the upper end alone. Agreement survives
since $p$ is itself a lower reply. Interchange the ends and take their
reciprocals by exchanging numerators and denominators.

For $p\leq a\leq b$, multiplication by $1/(ab)$ takes the difference $b-a$ to
$1/a-1/b$. The factor is at most $d^2$. Hence the new width is at most $e$.
Multiplication by $x$ gives 1 and every choice of the positive reply gives the
same value. See [Inverse](lean/ReasonProblem/Approximation/Inverse.lean) and
[Reciprocal](lean/ReasonProblem/Approximation/Reciprocal.lean). The positive
reply is explicit input to this operation.

For example, a lower reply of $1/3$ lets us request one tenth of the desired
width from the original program. The Observer can choose that precision from the
single reply, before seeing any of the finer intervals.

## 4. Can we solve an equation exactly?

### 4.1 Finding a crossing

Suppose a written operation $f$ on ratios preserves and reflects order. Suppose
we have $f(0)\leq x\leq f(m)$ for a numeral $m$. These conditions specify which
problems the next procedure solves. We prove them for squaring below.

For width $e$ mark off ratios $q_i=i(e/2)$ beginning at zero and running through
$m$. These marks are numeral calculations. No placement on a line is required.
For each $i$ test §2 with $f(q_i)$ and $f(q_{i+1})$. Count the answer
$x\leq f(q_{i+1})$ as success and use the first success $j$. At the last index
the alternative $f(m)<x$ is impossible. Return

$$
[q_{j-1},q_{j+1}],
$$

using 0 at the left when $j=0$. If $j>0$ the previous test failed, so
$f(q_{j-1})\leq x$. The same lower inequality follows from the initial condition
at zero. Success gives the upper inequality. The width is at most $e$. For any
two requests, applying $f$ to the lower end of the first and the upper end of
the second puts $x$ between them. Reflection of order proves agreement. These
arguments use the first success and the immediately preceding failure. They
require no consistency of the test's choices when both answers would be correct.

We have constructed a unique value $y$ with

$$
f(l_i(y))\leq x\leq f(u_i(y))\qquad\text{for every }i.
$$

Indeed, comparing the lower ends of one solution with the upper ends of another
proves both directions of $\sim$. For a function with a jump the conclusion is a
crossing. To conclude an equation we still have to prove what the operation does
on names.

### 4.2 The square root

Take $f(q)=q^2$. Order reflection follows by cancellation. If $a>b$, then $a$ is
positive and $b^2\leq ba<a^2$. The starting inequalities hold with $m=B_x$,
since $1\leq B_x$. For the multiplication program of §3.2, each lower and upper
end of $y\cdot y$ is the square of the corresponding end of $y$ at a finer
request. Thus the crossing inequalities imply $y\cdot y\sim x$. Conversely the
bounds in §2 and monotonicity of multiplication give the crossing inequalities
from this equation.

This proves existence, uniqueness and order preservation of the nonnegative
square root. See [Grid](lean/ReasonProblem/Approximation/Grid.lean) and
[Crossing](lean/ReasonProblem/Approximation/Crossing.lean), especially
`crossing`, `root_iff`, `root_square` and `unique_root`.

Here are the first three runs for $x=2$.

| Requested width | Lower reply | Upper reply |
| --------------- | ----------- | ----------- |
| $1$             | $2/2$       | $4/2$       |
| $1/2$           | $5/4$       | $7/4$       |
| $1/3$           | $8/6$       | $10/6$      |

### 4.3 Could a single ratio have answered every request?

For two, a ratio $a/b$ would require $a^2=2b^2$ with positive $b$. The halving
proof of the arithmetic paper supplies the alternatives for $a$. An odd square
is odd, by expanding $(2c+1)^2$. Hence $a=2c$. Cancellation gives

$$
b^2=2c^2.
$$

Here $c$ is positive and $b<a$, since $b^2<2b^2=a^2$. Induct on the numerator,
allowing every smaller numerator in the induction hypothesis. The new equation
contradicts that hypothesis. This is a proof on finished numerals. It never
calls for completion of an infinite descent.

For any proposed ratio the cross products therefore give a strict comparison of
its square with two. The corresponding direction of strict comparison with our
answer has a finite witness. See
[Irrational](lean/ReasonProblem/Approximation/Irrational.lean), `descent_two`
and `separate_ratio`.

## 5. What do we need to take a limit?

A sequence here has one program accepting an index $i$ and a request $n$. Its
responses at each index must satisfy §1. We write $x_i$ for that name. A
**Cauchy rate** is a written rule $r$ such that

$$
i,j\geq r(n)\quad\Longrightarrow\quad x_i\leq x_j+e(n).
$$

The two indices can be given in either order. A convergence rate for $x$
requires both inequalities with $x$ in place of one term whenever the other
index is sufficiently large.

**Theorem.** A sequence has a written Cauchy rate exactly when it has a name for
a limit and a written convergence rate. The limit is unique up to $\sim$.

_Proof._ Let $e(k)=e(n)/3$. Take term $r(k)$ and ask for width $e(k)$. Expand
its reply at both ends by $e(k)$, truncating at zero. The width is at most
$e(n)$. For two requests with finer indices $k,t$, use the term with index
$r(k)+r(t)$ in the Cauchy condition twice. The chosen terms differ by at most
$e(k)+e(t)$. Their expanded replies therefore agree.

The same argument, with a term of index at least $r(n)$ on one side, gives both
convergence inequalities at width $e(n)$. Thus the original Cauchy rate works
for the constructed limit. Conversely, ask a convergence rate for half the width
to obtain a Cauchy rate. Two proposed limits with rates can be compared at an
index past both bounds, again at half the width. Apply §1.3 to their replies.
See [Closeness](lean/ReasonProblem/Approximation/Closeness.lean) and
[Limit](lean/ReasonProblem/Approximation/Limit.lean), `reaches`, `unique` and
`exact_requirement`. $\square$

The program uses $r$ directly. A claim that each accuracy has some sufficient
index would leave the construction of $r$ to be justified.

## 6. When can we take a least upper bound?

### 6.1 A question about two ratios

Let $P(q)$ be a question asked about a ratio. We want exactly the questions that
mean “the value is at most $q$” for some name in this paper.

**Theorem.** The following four conditions together are necessary and
sufficient.

1. If $P(a)$ and $a\leq b$, then $P(b)$.
2. If $P(a+e(n))$ for every $n$, then $P(a)$.
3. We have a ratio $b$ with $P(b)$.
4. There is a written test for any $a<b$. A yes establishes $P(b)$. A no rules
   out $P(a)$.

Call the test a _locator_. It has to return an answer on every input pair. The
guarantees on the answers apply when $a<b$. A proof about the question $P$ does
not give a program an instruction for evaluating $P$.

_Proof._ A name supplies all four conditions by §§1–2. For the converse, use the
grid in §4.1 through the numerator of the bound. Test adjacent grid entries by
the locator. The first successful pair gives $P$ at its right end. The left end
of the preceding pair, or 0 if there is no preceding pair, is at most every $q$
satisfying $P$. Otherwise condition 1 would contradict the preceding failure.
This proves pairwise agreement.

For the resulting name $x$, we have shown that $P(q)$ implies $x\leq q$. If
$x\leq q$, then the upper reply at $n$ is at most $q+e(n)$, so $P(q+e(n))$.
Apply condition 2. See [Locate](lean/ReasonProblem/Approximation/Locate.lean),
`exact_conditions` and `recovered`. $\square$

### 6.2 A family of names

A family $F$ can occur in the proof even when the Observer has no way to list
its members. Let $P(q)$ mean that every member is at most $q$. The first two
conditions follow for each member separately. A known upper bound gives the
third. Thus **a bounded family has a least upper bound among names exactly when
its upper-bound question has a locator**.

To verify leastness, suppose $y$ is any upper bound. Every upper reply of $y$
satisfies $P$. Therefore the constructed name is at most $y$. The converse
follows by asking the locator of the least upper bound. The proof works even for
the empty family, whose least upper bound among nonnegative names is zero. See
[Supremum](lean/ReasonProblem/Approximation/Supremum.lean), `characterize`,
`constructed` and `bounded_iff`.

Here “family” specifies the scope of a proof. The grid program receives a bound
and a test. It never receives all members of a family as a Collection. We will
construct the test for a general class in §7.

### 6.3 What if we want a term near the top?

Take a sequence as in §5. Strengthen the locator by requiring that a no also
return an index $i$ with $a<x_i$. Call this a test with a witness. In §6.1 a no
needed only a refutation of $P(a)$.

**Theorem.** For a sequence the following are equivalent.

1. We have a bound and a test with a witness.
2. We have a program $r$ which, for every $n$, returns an index such that
   $x_i\leq x_{r(n)}+e(n)$ for every $i$.

_Proof._ Use the locator on the same grid. Take the index supplied by the
failure immediately before the first success. If the first pair succeeds, use
index zero. Either way the selected term is at least the lower endpoint, and
every term is at most the upper endpoint.

Conversely, an upper reply of term $r(0)$ plus 1 is a bound. For $a<b$ choose
$k$ so $a+e(k)<b$, then $n$ so $2e(n)=e(k)$. Ask term $r(n)$ for width $e(n)$.
If its lower reply exceeds $a$, return that index. Otherwise the term is at most
$a+e(n)$ and all terms are at most $a+2e(n)<b$. $\square$

For an increasing sequence, condition 2 is exactly the assertion that $r$ is a
Cauchy rate. Later terms are at least the selected term, so any two of them
satisfy the Cauchy inequality. Conversely, earlier terms are at most the
selected term, and later terms satisfy the Cauchy inequality with it. The same
$r$ is a convergence rate to the least upper bound.
[Witness](lean/ReasonProblem/Approximation/Witness.lean) proves `witness_iff`,
`near_iff`, `rate_to_sup` and `rising_iff`.

## 7. A family for which we can make both programs

Suppose one program takes a request and a written binary rule $f$. It can ask
$f$ for individual replies, each 0 or 1. For every such $f$ suppose its outputs
satisfy the two requirements in §1. This makes a family $x_f$.

**Theorem.** From this program we can make a name for the least upper bound of
all the $x_f$ and a program which on request $n$ returns a finite row whose
value is within $e(n)$ of that bound.

_Proof._ For a fixed request look at the two numeral outputs giving the lower
ratio. Apply the
[uniform dependence theorem](../computation/how_far_must_a_rule_look.md)
separately to its numerator and its denominator entry. The sum of the two
sufficient lengths is sufficient for both. Each rule has exactly the same lower
ratio at this request as one of the finitely many rows of that length, continued
with zero replies. Every row has a written program.

Compare the ratios by cross products. Keep a row attaining the greatest lower
reply $L_n$. Return

$$
[L_n,L_n+e(n)].
$$

Every member has every lower reply at most this upper endpoint, by agreement and
width at $n$. Since $L_i$ is itself a lower reply of an actual member, this
proves pairwise agreement for the new program. Every upper bound dominates $L_i$
for every $i$, proving leastness. The selected row has value at least $L_n$,
which proves the error estimate. $\square$

[Optimize](lean/ReasonProblem/Approximation/Optimize.lean) gives the programs
`Trial.maximize` and `Family.sup`. See `Family.least` and
`Family.attained_at_precision` for the guarantees, the latter on the row
returned by execution. No bound on the values or on the inspected positions has
to be supplied. A different row can win at each request. We have proved no
assertion that a single written rule attains the exact supremum.

## 8. Why can't we always do this by asking for terms?

We now use the finiteness of each run to prove a limitation on construction. The
argument may choose a different sequence for each proposed program.

Consider the constant zero sequence and, for every numeral $m$, the sequence
with value 0 before $m$ and 1 from $m$ on. Each is written, increasing, bounded
by 1 and eventually constant. Each has an attained maximum and a locator. We
even know how to write them given the case and the numeral $m$.

Give a program access to the sequence by answers to its index questions. Require
just one ratio which bounds the maximum from above and exceeds it by at most
$1/2$.

Run the program with all answers zero. The
[finite dependence proof](../computation/how_far_must_a_rule_look.md) computes a
length sufficient for the numerator and one for the denominator entry on this
run. Let $m$ be their sum. The sequence changing at $m$ gives the same output.
For the first sequence the output must be at most $1/2$. For the second it must
be at least 1. This is impossible. A proposed program returning a settling index
fails by placing the change beyond both its inspected entries and its reported
index.

[Obstruction](lean/ReasonProblem/Approximation/Obstruction.lean) constructs
these particular written counterexamples in `no_estimate` and
`no_settling_bound`. The obstruction concerns a uniform reader of terms. It does
not establish that a particular bounded increasing sequence lacks a name for its
supremum.

## 9. What did we assume?

- The Observer starts with the existing participants and the Collection
  operations of the [space paper](../space/space_from_reason_alone.md). Numeral
  formation, arithmetic, iteration, tests and the dependence bounds are results
  of the preceding papers. Pairing data in the program notation uses the
  arithmetic paper's conventions for several entries.
- We chose a question about accuracy, the admissibility conditions and the
  meaning of comparison. The order laws, executable operations, error estimates,
  equivalences and obstructions follow from those choices.
- A bound, a rate or a test appears explicitly wherever a theorem needs it. The
  square root and the binary family construction derive their own required
  bounds. No step creates an individual at an unoccupied position or uses a
  record of earlier universes.
- The proofs use structural reasoning about finite writings. A quantified
  assertion in the proof is separate from the data supplied to a program. The
  [Lean audit](lean/README.md#analysis-by-finite-requests) checks that the
  direct proofs depend on no Lean axiom or Lean natural number arithmetic. The
  verification is relative to Lean's logic and its rules for inductive
  definitions.

### 9.1 Comparison

The distinction between a bound and a procedure for locating the bound belongs
to constructive analysis. Bishop and Bridges' upper-order locatedness uses a
witness on the lower side. See the
[account of the constructive least-upper-bound principle](https://plato.stanford.edu/entries/mathematics-constructive/).
Our §6.2 uses a weaker specification for a negative answer. Section 6.3 adds the
witness and identifies exactly the program that supplies it for sequences. Our
leastness assertion compares with all upper bounds among names. It does not
include a witness of approximation by a member.

For the distinction between a property of a cut and a locator supplied as data,
see Auke B. Booij,
[Extensional constructive real analysis via locators](https://arxiv.org/abs/1805.06781).
For constructive global optimization by search, see Dan R. Ghica and Todd Waugh
Ambridge,
[Global Optimisation with Constructive Reals](https://www.cs.bham.ac.uk/~txw467/lics21.pdf).
Here the language is fixed. Each procedure is a program in the same language as
the requests, and its derivation exposes the use of bounds on written rules.

The [infinity paper](what_changes_at_infinity.md) compares unrestricted families
in the proof language with conventional mathematics. The present construction
gives a different question to pursue. Which of those values admit written names,
and what can we prove about the ones that do?
