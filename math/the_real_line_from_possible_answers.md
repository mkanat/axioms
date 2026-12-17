# The Real Line from Possible Answers

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

How can a sequence have a limit if we have no rule telling us when to stop? The
two questions become quite different when we ask what a proof can establish and
what the Observer can do.

On three existing individuals, read each rational question by a finite sequence
of Similarity comparisons. We show that the possible systems of answers,
identified when they give the same readings and subject to four conditions, give
a complete ordered field. Every Cauchy sequence has a limit given by one such
system. Every continuous function that changes sign on an interval has a zero
there. Neither proof requires a program for the sequence or the function.

Even when a system giving $x$ is supplied, there need be no finite way to answer
the question $0<-x$. We determine exactly which nonconstant affine functions of
$x$ allow all rational questions about the result to be answered by finite
comparisons.

_Construction and proof._ §§1.1, 3.1 and 6.3 give finite instructions. The
arguments justifying those instructions and the other sections use the space
paper's permission to reason over all possible answers, including infinite
families. §7 compares the resulting field with the ordinary real line. We keep
that comparison separate from the proofs of completeness and arithmetic.

## 1. What is the input?

### 1.1 Asking one question

Use three distinct individuals $A,B,X$ already present. Require that $A$
strictly favor $X$ over $B$. The finite instruction we need is the reader from
[What Can Three Individuals Say About Infinity?](possible_answers.md#1-the-same-question-at-every-step).
It takes a Collection numeral and returns a yes or a no by forming Collections
and asking Similarity questions. At numeral $n$ it asks exactly $2n+1$ such
questions, with positions starting at zero.

For this paper a request is three Collection numerals $p=(c,d,t)$. Read the
answer at numeral

$$
                        K(c,K(d,t)),
$$

where $K$ is the [pairing of numerals](lean/ReasonProblem/Finite/Key.lean) from
[Which Finite Selections Can We Make?](finite_membership.md). A different triple
gives a different address. No reduction of fractions is required.

We will interpret the request as asking whether

$$
                v(p)=\frac{c-d}{t+1}
$$

is strictly less than the value being read. To compare two requests, multiply
across their positive denominators and move the terms with minus signs to the
other side. Thus the instructions for comparing the requests themselves use just
addition, multiplication and order on the numerals. No coordinate, unit of
distance or prior universe is supplied.

[Address and comparison](lean/ReasonProblem/Continuum/Request.lean), `unique`,
`issue` and `test_iff` ·
[Rational interpretation](lean/ReasonProblem/Continuum/Rational.lean), `cross`
and `read_back`

### 1.2 Which systems give numbers?

We now reason over **all** requests. A system is a complete lawful specification
of the possible Similarity answers on the three individuals, in the sense of
[the space formalization, §5](../space/formalized.md#5-records-and-consistency).
We use its answers to §1.1 only when the following conditions hold.

1. Some request gets a yes.
2. Some request gets a no.
3. If a request gets a yes, every strictly smaller request gets a yes.
4. If a request gets a yes, some strictly larger request gets a yes.

These are conditions for reading a system as a number. Many lawful systems fail
them. There is no instruction here that tests an arbitrary system for all four
conditions.

Suppose $p$ gets a yes and $v(p')=v(p)$. By 4 some larger request gets a yes, so
by 3, $p'$ gets a yes. The same argument applies with the two requests reversed.
We can therefore write $Y_x(q)$ for the answer yes at rational $q$, using any
spelling. Every rational has a spelling by the
[integer and ratio interpretation](lean/ReasonProblem/Ratios.lean).

Call two systems the same **number** if their answers at all these requests
agree. Other Similarity answers can differ. Define

$$
                 x\le y \quad\Longleftrightarrow\quad
                 \forall q,\ Y_x(q)\ \Longrightarrow\ Y_y(q).
$$

For a rational $a$, take the answers $q<a$. They meet all four conditions. For
any number $x$, the rational $a$ is strictly below $x$ exactly when $Y_x(a)$
holds. Indeed a yes at $a$ puts all smaller rationals in $x$, and the number $a$
itself answers no at $a$. A no at $a$ puts every yes of $x$ strictly below $a$.

[Four conditions](lean/ReasonProblem/Continuum/Order.lean), `Valid` ·
[Agreement on spellings](lean/ReasonProblem/Continuum/Rational.lean),
`spellings` · [Strict order](lean/ReasonProblem/Continuum/Suprema.lean),
`reads_lt`

### 1.3 Is there a system giving those answers?

The four conditions describe a cut in the rationals. We need a further fact
before we can reason about a cut as the answers of a possible system.

**Theorem 1.** For every condition $D$ on requests in the surrounding proof, one
lawful system gives a yes in §1.1 exactly at the requests satisfying $D$. In
particular this holds for every cut.

**Proof.** Apply the [three-individual theorem](possible_answers.md) to the
condition on numerals

$$
               \exists p,\quad \operatorname{address}(p)=n
                                      \quad\text{and}\quad D(p).
$$

At the address of $p$, uniqueness of the triple makes this equivalent to $D(p)$.
The theorem supplies one system for all the numerals at once. It also gives the
initial preference of §1.1. $\square$

Call this particular choice the **canonical system** for $D$. Its replies at
unused addresses are no. We will need the way the three-individual proof chooses
the other Similarity answers in §6.

This is an existence proof over the space paper's possibilities. In particular
we have used the predicate $D$ in the proof. No assumption that the Observer can
arrange a system for an arbitrary $D$, or decide $D$ when constructing a
universe, occurs here.

[Realization on the three individuals](lean/ReasonProblem/Continuum/Line.lean),
`supplied`, `give` and `recovers`

## 2. Least upper bounds

Continue in the surrounding proof. Let a nonempty family of numbers have an
upper bound $u$. The index can range over an arbitrary domain of the proof. Ask
what answers its least upper bound would have to give.

**Theorem 2.** One lawful system gives the least upper bound $l$. Its answers
are exactly

$$
                Y_l(q)\quad\Longleftrightarrow\quad
                \exists i,\ Y_{x_i}(q).
$$

**Proof.** Any member supplies a yes. A no from $u$ must be a no for every
member. A witness to a yes at $q$ gives all the smaller yes answers and a larger
one. This proves all four conditions, so Theorem 1 applies. Every member's yes
answers occur in $l$. Every other upper bound must include each of those
answers. $\square$

For example, if $q$ is the least upper bound and is itself rational, every
member answers no at $q$. So does the bound, whether or not it is attained.

The quantifier “there exists a member” did all the work at a single request. In
[Analysis by Finite Requests](analysis_by_finite_requests.md) the desired output
is a written program producing approximations. There the proof must supply a way
to settle the required tests by finite work. Here the conclusion says which
answers are possible.

[Proof on requests](lean/ReasonProblem/Continuum/Order.lean), `least` ·
[Proof on systems](lean/ReasonProblem/Continuum/Line.lean), `complete` ·
[Complete order](lean/ReasonProblem/Continuum/Suprema.lean), `union`

## 3. Getting an approximation

### 3.1 Instructions with finite work

Suppose we already have a system satisfying §1.2. For input numeral $n$ we want
two rationals one step of size $1/(n+1)$ apart, the first strictly below the
value and the second at least as large.

Ask at zero with denominator $n+1$. Keep the denominator fixed.

- On yes, start at zero and add one mark to the credit at each step. Stop at the
  first no. Return the preceding request and this one.
- On no, start at zero and add one mark to the debit at each step. Stop at the
  first yes. Return this request and the preceding one.

For example at zero itself, with $n=3$, the first answer is no, the answer at
$-1/4$ is yes, and the output is $(-1/4,0]$. The different treatment of the two
endpoints will matter in §6.

[Scan step](lean/ReasonProblem/Continuum/Scan.lean), `start`, `stop` and
`crossed`

### 3.2 Proof for all inputs

With the denominator fixed the positive requests eventually exceed any specified
rational, and the negative requests eventually fall below it. Conditions 1 and 2
of §1.2 therefore guarantee a change in the chosen direction. Neither of their
witnesses need be given to the Observer.

Let $u_n$ be the lower endpoint and $w_n=1/(n+1)$. Then

$$
             Y_x(u_n),\qquad \neg Y_x(u_n+w_n).
$$

A yes is strictly below every no. Consequently for any $i,j$ we have

$$
                    -w_j < u_j-u_i < w_i .
$$

These rational approximations form a Cauchy sequence. Here we are arguing about
the replies at **all** precisions. Each invocation of the instructions still
makes just one bracket.

[Termination and first change](lean/ReasonProblem/Continuum/Grid.lean), `enough`
and `found` ·
[Bounds for actual readings](lean/ReasonProblem/Continuum/Approach.lean),
`on_line` and `draws_together`

## 4. Arithmetic without a prior real limit

This section uses infinite reasoning. We will define operations on the readings
and justify their laws using only rational sequences. This will not yet give
instructions for reading a result from the inputs.

For each rational Cauchy sequence $u$ give a yes at $q$ exactly when there is a
**positive rational margin** $e$ such that

$$
               \exists i,\quad \forall j\ge i,\quad q+e\le u_j.
$$

For instance $u_j=1/(j+1)$ gives a no at zero even though every term is
positive. Requiring a margin keeps the answers from depending on which side of a
boundary the sequence approaches from.

**Theorem 3.** The numbers of §1.2 form an Archimedean ordered field. Two
rational Cauchy sequences give the same number precisely when their difference
tends to zero.

**Proof.** A Cauchy sequence of rationals is bounded. A sufficiently small
rational has a positive margin, a sufficiently large one does not. Decreasing a
yes preserves it. Increasing it by half the margin also preserves it. These are
the four conditions, so the answers are realized by Theorem 1.

Conversely take the lower endpoints of §3 for any $x$. If $q$ is below these
endpoints with a positive margin, $Y_x(q)$ follows from any one sufficiently
late endpoint. If $Y_x(q)$ holds, choose a larger yes $r$. For $w_j<(r-q)/2$,
the no at $u_j+w_j$ gives

$$
                         u_j > q+(r-q)/2.
$$

Thus the endpoints recover exactly $x$.

For two rational Cauchy sequences $u,v$, either their difference tends to zero
or one eventually exceeds the other by a fixed positive margin. To see this, if
the difference does not tend to zero there are arbitrarily late terms whose
absolute difference exceeds some fixed positive tolerance. Once the differences
vary by less than half that tolerance, any such term fixes the sign and leaves
half the tolerance.

A difference tending to zero preserves all yes answers in both directions, by
halving margins. If $v$ eventually exceeds $u$ by at least $e>0$, take $m$ so
late that all later $u_j$ differ from $u_m$ by less than $e/4$. The rational
$u_m+e/2$ gets a yes from $v$ and a no from $u$. Every yes from $u$ is a yes
from $v$. This proves the assertions about equality and order.

Add, negate and multiply term by term. For a nonzero number use reciprocals on a
tail bounded away from zero. The finitely many earlier terms are irrelevant.
These operations preserve the Cauchy condition and equivalence. For
multiplication use boundedness and expand the difference of two products. For
reciprocals divide the difference of the inputs in reverse order by their
product, which stays bounded away from zero on the tail. The field identities
now follow from the rational identities. Positive margins add and multiply, so
the order respects the field operations. Finally every number has a rational
upper bound by condition 2. $\square$

The [sequence proof](lean/ReasonProblem/Continuum/Sequence.lean) establishes
separation and equality. [Recovery](lean/ReasonProblem/Continuum/Approach.lean)
proves surjectivity. [Arithmetic](lean/ReasonProblem/Continuum/Arithmetic.lean)
uses Mathlib's algebra of rational Cauchy sequences modulo differences tending
to zero. Theorems `add`, `neg`, `mul` and `inv` specify the operations on
representatives. The order is still inclusion of yes answers.

## 5. Two consequences of unrestricted proof

### 5.1 A sequence without a given rate

**Theorem 4.** Every Cauchy sequence $x_0,x_1,\ldots$ of these numbers has a
limit given by a single lawful system.

**Proof.** Take all numbers $y$ which are eventually lower bounds, meaning that
for some $i$, every $j\ge i$ satisfies $y\le x_j$.

Given $e>0$, choose $i$ such that terms from $i$ onward differ by less than
$e/2$. Then $x_i-e/2$ belongs to the family. Also $x_i+e/2$ bounds the family
above. For each $y$ in it, choose an index late enough both for $y$ to be a
lower bound and for the term to be close to $x_i$.

This family is nonempty and bounded, so it has a least upper bound $l$ by
Theorem 2. For every $e>0$ the bounds just proved give $|x_j-l|<e$ whenever
$j\ge i$. $\square$

Similarly a nondecreasing sequence bounded above converges to the least upper
bound of its terms. Some term exceeds that bound minus $e$, and all later terms
do as well.

The quantified condition on $i$ is used in the proof. It need not come with a
program computing $i$ from $e$. This is exactly where a demand for
[finite replies with a rate](signed_quantities.md) would change the problem.
Even knowing a limit is 1 need not give a rate in the
[specified program language](limits_of_increasing_sequences.md).

[Convergence](lean/ReasonProblem/Continuum/Convergence.lean), `converges`,
`increasing` and `on_systems`

### 5.2 An intermediate value

**Theorem 5.** Let $f$ be continuous on $[a,b]$ and $f(a)\le v\le f(b)$. There
is a lawful system giving a number $c$ in this interval with $f(c)=v$.

**Proof.** Take the least upper bound $c$ of the $x$ in the interval satisfying
$f(x)\le v$. The family contains $a$ and is bounded by $b$.

If $f(c)>v$, continuity gives a positive distance within which every value of
$f$ on the interval exceeds $v$. But members of the family come arbitrarily
close to $c$, a contradiction.

If $f(c)<v$, then $c<b$. Continuity gives a positive distance within which $f$
remains below $v$. Take a point to the right of $c$ by less than that distance,
still inside the interval. It belongs to the family, again a contradiction.
$\square$

Here even the domain of $f$ can involve uncountably many possibilities.
Continuity has its usual quantified meaning. The proof requires no finite
instruction for $f$ or for the choice of distance. The point chosen in the proof
denotes a system of answers. No new Entity is positioned.

[Intermediate value proof](lean/ReasonProblem/Continuum/Crossing.lean),
`ContinuousBetween`, `crossing` and `root_system`

## 6. What can finite comparisons recover exactly?

### 6.1 The shape of finite evidence

We return to **finite access** to a supplied system. A deterministic strategy
can ask any permissible Similarity question on the three individuals and their
Collections, using earlier answers to choose later questions. Allow even the
full reply distinguishing a tie from either strict preference. We require each
run to finish. We place no common bound on all runs.

Here is a difficulty with negation. Look at two possible values, reading
questions of the form $q<x$.

| Input $x$ | $-1/4<x$ | $0<x$ | $1/4<x$ | Desired reply to $0<-x$ |
| --------- | -------- | ----- | ------- | ----------------------- |
| $-1/8$    | Yes      | No    | No      | Yes                     |
| $0$       | Yes      | No    | No      | No                      |

One more question distinguishes these two inputs. Can we keep asking until we
are sure which answer to give for every input?

**Theorem 6.** A property $P$ of the **value** has finite evidence for each
answer at every system exactly when for each $x$ there are rationals $a,b$ with

$$
              a<x\le b,\qquad
              \forall y,\quad a<y\le b\ \Longrightarrow\
                                    (P(x)\ \Longleftrightarrow\ P(y)).
$$

Finite evidence at a system means a finite list of actual comparisons whose
answers there force the result among all systems satisfying §1.2.

**Proof.** First suppose such an interval is given. The two readings at its
endpoints give yes and no respectively. Replay the finite comparisons for these
two readings. Any system agreeing on them has its value in $(a,b]$.

For the converse we reason over the whole family of canonical systems of §1.3.
Take a finite list giving evidence at the canonical system for $x$. By the
[finite dependence proof](lean/ReasonProblem/Possibility/Dependence.lean), some
initial segment of its address replies suffices to preserve the full answers on
the list. This step handles comparisons that have nothing to do with our reader.

There are only finitely many addresses in that segment. An unused one always
gets a no. Each used one specifies a rational question. Add a yes and a no if
needed, and take the greatest rational getting a yes and the least rational
getting a no. Call them $a,b$. Every $y$ in $(a,b]$ gives the same segment and
its canonical system gives the same evidence. Thus the property is constant on
this interval. $\square$

The existence of such intervals does not by itself give a program for finding
them. In the other direction every terminating comparison strategy supplies
finite evidence, since its actual run can be replayed.

[Intervals from arbitrary comparisons](lean/ReasonProblem/Continuum/Neighborhood.lean),
`one_window` and `neighborhood` ·
[Evidence in both directions](lean/ReasonProblem/Continuum/Exact.lean),
`exactly` and `necessary`

### 6.2 Two different ways a threshold can fail

The proof now ranges over all possible inputs. Apply Theorem 6 at $x=c$.

- For $x<c$, every interval of the required kind contains a value strictly below
  $c$ as well as $c$. The answer changes. In particular at $c=0$ this rules out
  deciding $0<-x$.
- For $c<x$, the right endpoint must be exactly $c$. Otherwise the endpoint
  itself changes the answer. Thus $c$ must be rational. Conversely for rational
  $c$ one reading at $c$ suffices.

These conclusions depend on asking for **strict lower** rational answers. The
approximations in §3 can always be negated as bounds by switching their order
and endpoint conventions. That operation alone does not settle an exact question
at a boundary.

[The two threshold theorems](lean/ReasonProblem/Continuum/Exact.lean),
`reversed` and `threshold`

### 6.3 Which changes of scale can we make?

**Theorem 7.** Fix numbers $a,b$ with $a\ne 0$. A terminating deterministic
comparison strategy can answer every rational request about $ax+b$, given a
system for $x$, exactly when $a$ is positive and both $a,b$ are rational.

**Finite instructions.** For the positive rational case, keep fixed spellings of
$1/a$ and $b$. On request $q$, form the request

$$
                              (q-b)(1/a).
$$

Ask it of the supplied system. Its answer says exactly whether $q<ax+b$.
Subtraction uses the two sides of the comparison in §1.1 as credit and debit.
Multiplication expands the product of two differences, keeping the positive and
negative terms separately. Both denominators are multiplied. The number of marks
for a product denominator minus one is computed as $t+u(t+1)$ for denominator
tails $t,u$. One input reading may itself require many Similarity comparisons.

**Necessity in the proof.** If $a<0$, the output question at zero asks $x<-b/a$,
impossible by §6.2. If $a>0$, each output question at $q$ asks whether
$(q-b)/a<x$. Just the output questions at zero and one therefore force

$$
                       u=-b/a,\qquad v=(1-b)/a
$$

to be rational. Hence $a=1/(v-u)$ and $b=-ua$ are rational. $\square$

The necessary condition holds even if an arbitrary amount of reasoning is
allowed in specifying the strategy in advance. For sufficiency we have an actual
finite program for forming the request, followed by the reader. Constant
functions were excluded because the input then plays no role.

[Finite request program](lean/ReasonProblem/Continuum/Transform.lean), `compile`
· [Two thresholds suffice](lean/ReasonProblem/Continuum/Affine.lean), `two` and
`reply` ·
[The same strategy model in both directions](lean/ReasonProblem/Continuum/Strategy.lean),
`carries_out` and `possible_iff`

## 7. Comparison with the ordinary real line

Only now do we identify the field of readings with the usual real numbers. The
rational Cauchy sequences modulo differences tending to zero are already a
presentation of that field. Theorem 3 gives a bijection preserving addition,
multiplication and order. Under it a request $p$ gets a yes exactly when $v(p)$
is strictly below the ordinary real number. Every ordinary real number occurs.

[Ordered field identification](lean/ReasonProblem/Continuum/Comparison.lean),
`ordinary`, `answers_real` and `whole_line`

### 7.1 What was used?

The [dependency audit](lean/ProblemAudit.lean) checks that the proofs of the
order and field laws, least upper bounds on the answers, convergence and the
intermediate value result do not depend on Lean's real numbers. The proof of
Theorem 2 on requests even passes the stricter check that excludes Lean's
natural numbers, rationals, sets and additional logical axioms. This strict
check is about dependencies. Theorem 2 still quantifies over an arbitrary
family.

The link to **lawful systems** is a separate proof. The space formalization uses
real weights to describe finite Collections and its converse theorem to check
drawings. The [three-individual proof](possible_answers.md#32-checking-the-laws)
uses that machinery on individual rational samples. It obtains complete answers
by stabilization, without taking a real limit of the samples. The present
analysis does not derive the whole space formalization inside a calculus of
arithmetic.

In all these results we reason in a surrounding logic. A predicate in that logic
can specify infinitely many replies at once. The proof that such a specification
is possible gives no instruction for positioning $X$ to realize it. The
instruction to obtain an approximation in §3 begins with a system already
supplied.

[Lean verification and dependency audit](lean/README.md#the-real-line-from-possible-answers)
