# Limits of Increasing Sequences

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Suppose we already know that an increasing sequence of ratios has least upper
bound 1. Given a requested error, can we produce an index from which the terms
are that close to 1?

We construct a sequence for which a direct program of our arithmetic cannot do
this. Every term has a direct program and we prove the least upper bound is 1.
Searching for finite certificates suffices to obtain a rate. A second sequence
has a limit obtainable by that search but by no direct program. A third has no
such procedure even with search.

One construction gives all three results. For any written test we turn the
question of whether a successful candidate exists into a question about a least
upper bound. We determine exactly what it takes to supply the bound, to
approximate it by a term, and to give a convergence rate. In the conventional
interpretation we obtain a computable increasing sequence with a noncomputable
limit, and an equivalence applying to every recursively enumerable predicate.

In Sections 1–5 the Observer calculates individual terms and checks finite
evidence. We reason about the entire sequence and all programs that might answer
a request. Section 6 uses completeness of the ordinary real line to show that
even the third sequence has a limit.

## 1. What is given?

Take the current individuals A and B and the numeral writings from
[Mathematics from Collections](mathematics_from_creation.md). The numeral 0 is B
and $Sx$ pairs A with the numeral $x$. A ratio uses a numeral for the numerator
and another, increased by one, for the denominator. We use the
[arithmetic programs](arithmetic_proofs.md) and the
[accuracy convention](analysis_by_finite_requests.md) $e(n)=1/Sn$.

Call a program in that arithmetic language **direct**. Repetition uses a
specified numeral. A **search** starts with a direct yes-or-no test $C(i,j)$ on
a position $i$ and a candidate $j$. We ask whether

$$
P(i)\quad\Longleftrightarrow\quad\exists j,\ C(i,j)=\text{yes}.
$$

Here $P$ abbreviates a question. The program receives $C$ as written
instructions. It has no supplied table of the answers to $P$. A finite check of
a proposed answer is different from a direct program for finding the answer.
[Finite Evidence and Computation](../computation/finite_evidence_and_computation.md)
proves the distinction and implements a search for finite evidence on three
current individuals.

All terms below are calculated anew from their index and the test. The word
_stage_ refers to that numerical argument. It gives no access to earlier states
of the universe.

## 2. How does one increasing sequence record all the questions?

At stage $k$ ask, for each $i<k$, whether some $j<k$ passes the test at $i$.
Write $b_k(i)$ for that finite answer. Begin with the interval from 0 to 1. For
each of these $k$ answers in order, keep the left third for no and the right
third for yes. The term $x_k$ is the left endpoint of the interval that remains.

![The outer thirds distinguish no from yes. The next answer selects a third of the chosen interval.](figures/thirds.svg)

These are calculations on ratios. The picture illustrates answers and creates no
new points. For instance, after the answers no and yes the interval runs from
$2/9$ to $1/3$. If the first answer later changes to yes, all further terms
starting with yes are at least $2/3$.

### 2.1 The recurrence

Put $w_0=1$ and $w_{Si}=w_i/3$. Given answers $b$ to the first $n$ questions,
put $a_0=0$ and compute

$$
a_{Si}=
\begin{cases}
a_i&\text{if }b(i)=\text{no},\\
a_i+2w_{Si}&\text{if }b(i)=\text{yes}.
\end{cases}
$$

The final interval is $[a_n,a_n+w_n]$. Use $b_k$ and $n=k$ to get $x_k$. At each
step the new interval lies within the previous one. Changing any answers from no
to yes can only increase its left endpoint. A successful bounded search remains
successful under an increase in the bound. Thus for $k\le m$,

$$
0\le x_k\le x_m\le 1.
$$

This proof does not require that the intervals computed at different stages
nest. The intervals for two successive stages can be disjoint.

Also $w_n\le e(n)$. The denominator starts at 1 and triples at each step, so it
is at least $Sn$. We use the request $p_i$ defined by

$$
e(p_i)=w_{Si}/2.
$$

It is calculated by tripling the denominator $Si$ times from 1 and then doubling
it.

See [Thirds](lean/ReasonProblem/Series/Thirds.lean) for `contain`, `compare` and
`fits`. [Program](lean/ReasonProblem/Series/Program.lean) and
[Search](lean/ReasonProblem/Series/Search.lean) construct the single program
`Search.program` and prove `grows` and `cap`.

## 3. When does the sequence have a direct least upper bound?

Use the names of [Analysis by Finite Requests](analysis_by_finite_requests.md).
A name answers each $n$ with a pair of ratios at most $e(n)$ apart, and no lower
reply may exceed any upper reply. A least upper bound is a name bounding every
term and lying below every name bounding them. Both occurrences of “every” here
belong to the proof. An instruction answering one request has to give just two
ratios.

For the direct proof, call a reply at $i$ **correct** if a successful candidate
implies yes and the impossibility of a successful candidate implies no. We
deliberately require no candidate along with a yes. We will need the difference.

**Theorem 1.** A least upper bound has a name exactly when one direct program
gives a correct reply at every position.

### 3.1 From replies to a name

At request $n$ keep the interval for the first $n$ replies of the program. These
intervals nest and have width at most $e(n)$. Every actual success forces a yes,
so the upper endpoints bound every term. We need to prove leastness.

For a proposed first $n$ replies write $O$ for the statement that, at all
sufficiently large stages, the finite searches give the specified left endpoint
for those $n$ positions. Under the correctness condition we can prove that
denying $O$ leads to a contradiction. We do not need a program that gives a
stage.

The empty prefix works at once. Suppose the old endpoint occurs from some stage
onward. If the next search has a success, then at a sufficiently large stage the
new endpoint is the right choice, as required by the reply. If we deny that the
new endpoint ever settles as proposed, this argument excludes every success. The
required reply must then be no. The next search is always negative, so the left
choice settles as well, a contradiction. This shows how denial of settlement for
the longer prefix would imply denial for the shorter one. Induction finishes the
argument.

Suppose a lower endpoint of the proposed name exceeded some upper reply of a
competing bound. If this endpoint settled, a sufficiently late term would reach
or exceed it. This is impossible for a bound. We have just ruled out such a
denial of settlement. Thus every lower reply is at most every upper reply of the
competing bound.

### 3.2 From a name to replies

A name for the least bound gives a locator. Given ratios $l<m$ it can certify
that $m$ is an upper bound or that $l$ is not an upper bound. In a prefix with
left endpoint $a$ at position $i$, set

$$
l=a+w_{Si},\qquad m=l+w_{Si}/2,\qquad u=a+2w_{Si}.
$$

Then $l<m<u$. If this prefix has settled and the next position has no success,
$l$ bounds the entire sequence, by monotonicity. If it has a success, a later
term reaches $u$. In that case $m$ fails as a bound. So the locator on $l,m$
gives the next reply. Return no if $m$ is certified and yes otherwise.

Begin with the empty prefix and repeat. At each step the preceding argument of
§3.1 rules out denial of settlement for the prefix so far. Either kind of wrong
reply would imply just such a denial. This yields the direct program and its
proof of correctness.

See [Prefix](lean/ReasonProblem/Series/Prefix.lean), especially
`Occurs.next_bit`, `local_prefix`, `Decision.least`, `recover` and `name_iff`.
Allowing signed names gives the same criterion by
[Omission](lean/ReasonProblem/Series/Omission.lean), `sign_iff`.

## 4. When can a program find a term near the top?

A rate $r$ guarantees that for every $n$, any two terms from $r(n)$ onward are
within $e(n)$ of each other. For an increasing sequence this is equivalent to
saying that no term exceeds $x_{r(n)}+e(n)$.

**Theorem 2.** A direct program gives such a rate if and only if a direct
program $B$ bounds the successful searches. The exact requirement on $B$ is

$$
P(i)\quad\Longrightarrow\quad
\exists j<B(i),\ C(i,j)=\text{yes}.
$$

_Proof._ Take $B(i)=r(p_i)$. If the search at $i$ would eventually succeed but
had not succeeded below $B(i)$, the term at that stage is at most the right end
of the left third for position $i$. This comparison holds even when the stage
uses fewer than $Si$ positions, by continuing its finite answers for the
comparison. At a later stage a success puts the term at least at the start of
the right third. Earlier answers can only have increased the left endpoint. The
increase is at least $w_{Si}$, larger than $e(p_i)$. This contradicts the rate.

Conversely use

$$
r(n)=n+\sum_{i<n}B(i).
$$

At any stage at least this large, the first $n$ searches agree with those at any
later stage. Indeed, any new success there would already have had a witness
below the corresponding bound. All later terms therefore lie in the same
interval of width $w_n\le e(n)$. $\square$

[Rate](lean/ReasonProblem/Series/Rate.lean) proves `missed`, `bounds_search`,
`Bound.cauchy` and `rate_iff`. Its `witness_iff` also characterizes a locator
that must produce an actual term above the smaller proposed bound on a negative
reply.

### 4.1 A least upper bound of exactly 1

Use the total evaluation with certificates from
[Finite Evidence and Computation, §4.1](../computation/finite_evidence_and_computation.md#41-every-input-can-have-an-answer).
Here $i$ describes a program index and an argument. Let $C(i,j)$ test whether
the evaluation has reported **any** answer at depth $j$.

Every position has a successful candidate. The constant yes program meets
Theorem 1. Keeping the right third each time leaves the right endpoint at 1 and
brings the left endpoint within $e(n)$ of 1 after $n$ steps. Thus 1 itself is
the least upper bound.

If a direct rate existed, Theorem 2 would bound the search at every position.
Find a successful depth by a bounded scan and read its result. This would give a
direct evaluator for every direct program, which the diagonal argument rules
out.

[Delay](lean/ReasonProblem/Derivation/Delay.lean) proves `known`, `no_rate`,
`no_witness` and `no_near`. Even complete knowledge of the least upper bound
need not give a direct way of finding a term within a requested error of it.

## 5. What if we can search for checked answers?

We now allow a search with no prescribed bound. Each successful search must
still end after finitely many trials. To give a construction on every input we
will need a proof that each search succeeds.

For each position, allow a direct test of a candidate certificate and a direct
rule for reading its yes-or-no answer. Require that at least one certificate
pass and that every passing one give a correct reply in the sense of §3.

For a requested accuracy $n$, we can likewise ask for a certificate of an
**upper estimate** $v$. Require that $v$ bound every term and satisfy

$$
v\le q+e(n)
$$

for every ratio $q$ bounding all terms. Again, a direct test and reader are
required, every accepted result must meet the specification and at least one
candidate must pass. The test does not itself quantify over all upper bounds.
Its correctness is proved.

**Theorem 3.** Such checked estimates are available exactly when checked replies
are available for the individual positions.

_Proof._ Given checked replies, ask for a finite table containing a certificate
for each of the first $n$ positions. Existence follows by
[finite selection](finite_membership.md). Check every entry and take the right
endpoint of the resulting interval. As in §3.1 it bounds all terms. The left
endpoint cannot exceed a competing upper bound, by the same denial-of-settlement
argument. The interval width is at most $e(n)$.

Conversely, for position $i$ use **one** accepted estimate at request $p_i$.
Recover the successive replies from position 0 through $i$. At each position
$j\le i$ form $l,m,u$ as in §3.2. If the prefix has settled and a success
exists, the estimate must reach at least $u$. If no success exists, $l$ is an
upper bound and the estimate is at most $l+e(p_i)\le m$. Return yes precisely
when the estimate exceeds $m$. The same induction as in §3.2 proves correctness.
$\square$

The programs are in [Certificates](lean/ReasonProblem/Series/Certificates.lean),
[Candidates](lean/ReasonProblem/Series/Candidates.lean) and
[Equivalent](lean/ReasonProblem/Series/Equivalent.lean), `certificates`. No
selection across infinitely many positions enters this construction.

### 5.1 A limit that requires search

Change the test of §4.1. Let $i$ denote the program at index $i$, run on $i$
itself. A success now means that depth $j$ reports **zero**. At every index some
depth reports an answer. Use a completed run as the certificate and read whether
the answer was zero. Hence checked replies exist and Theorem 3 supplies checked
estimates.

A direct reply program would contradict
[the diagonal argument on well-formed programs](../computation/lean/ReasonProblem/Derivation/Separate.lean).
By Theorem 1 no direct name for this least upper bound exists.

### 5.2 A limit that even search cannot give

Use the trial program $T$ of
[Finite Evidence and Computation](../computation/finite_evidence_and_computation.md).
At $i$, ask whether some $k$ and some depth $j$ give a report of zero from
$T(j,i,K(i,k))$. Pack $j,k$ into one candidate. This is a direct test. Call its
occurrence question $F(i)$. For every direct numerical program $p$ the
interpreter proves

$$
F([p])\quad\Longleftrightarrow\quad
\exists k,\ p(K([p],k))=0.
$$

Suppose checked replies to $F$ existed. A passing certificate with a no answer
would witness failure of $F(i)$. Conversely, if $F(i)$ fails, some certificate
passes and it must say no. We would have a direct test $N(i,k)$ for which a
success exists exactly when $F(i)$ fails.

Form the direct program $p$ that unpacks its argument into $i,k$ and returns 0
if $N(i,k)$ succeeds and 1 otherwise. At $i=[p]$ the displayed equivalence gives
$F(i)$ exactly when $F(i)$ fails. This is contradictory. No assumption about the
behavior of the interpreter on incorrectly written programs is needed.

By Theorem 3 even searching for a checked upper estimate fails for this one
sequence. The proofs are `full_at`, `no_negative` and `no_replies` in
[Certificates](lean/ReasonProblem/Series/Certificates.lean) and `no_estimates`
in [Candidates](lean/ReasonProblem/Series/Candidates.lean).

## 6. What does this prove about ordinary real numbers?

In this section only, interpret the numerals by the usual natural numbers and
ratios by division. Each $x_k$ is a rational number with a computable code.
Monotonicity and the upper bound 1 give an ordinary real limit $L$, the supremum
of the terms. Existence here uses the completeness of the conventional real
line.

Call a real computable if a total computable function supplies a rational within
$1/(n+1)$ of it on every input $n$. We encode rationals as differences of two
fractions, with each positive denominator stored less one. Every code gives a
rational and every rational has a code. We use the same error convention for a
computable rate of pairwise agreement.

**Theorem 4.** For every test of §1 the following are equivalent in the
conventional interpretation.

1. The predicate $P$ is computable.
2. The real number $L$ is computable.
3. The sequence has a computable rate of pairwise agreement.

Moreover every recursively enumerable predicate on the natural numbers occurs as
$P$ for some such test.

### 6.1 Occurrence and decidability

By the
[computation comparison](../computation/finite_evidence_and_computation.md), the
existence of a successful candidate is a recursively enumerable question.
Conversely, present the partial function that returns 0 precisely on a given
recursively enumerable predicate and is otherwise undefined. The resulting
certificate check is a test of §1.

If checked replies exist, both $P$ and its negation are recursively enumerable,
by §5.2's argument about a checked no answer. If both are recursively
enumerable, use a certificate from either test, returning the answer the
successful test supports. In this conventional direction we use that either the
predicate or its negation holds at each position. The direct proof in
[BothWays](lean/ReasonProblem/Series/BothWays.lean) makes this condition
explicit. The ordinary equivalence between computability and enumerability on
both sides now applies. See
[Occurrence](lean/ReasonProblem/Translation/Occurrence.lean), `enumerable`,
`occurrence` and `decides`.

### 6.2 Upper estimates and computable reals

A checked upper estimate for request $n$ lies between $L$ and $L+1/(n+1)$.
Otherwise a rational strictly between $L$ and the estimate less the tolerance
would be a competing upper bound violating §5. Search until a certificate
passes. The existence guarantee and the comparison theorem give a total
computable selector, even if different certificates would give different
estimates.

Conversely, take a program approximating $L$. Use its certificate check at half
the desired error. Replace a negative approximation by zero, which cannot worsen
the error since $L\ge0$. Add the half tolerance. The answer is an upper estimate
at the requested precision. All these manipulations of the rational code have
direct programs. Theorem 3 and §6.1 now give the equivalence of 1 and 2.

See [Rational](lean/ReasonProblem/Translation/Rational.lean) and
[Supremum](lean/ReasonProblem/Translation/Supremum.lean), `estimates_iff` and
`answers_iff`.

### 6.3 Finding a term

Given a computable rate, use the term at the specified index. Letting the later
term tend to $L$ in the ordinary closed inequality shows that the selected term
approximates $L$ with the stated error.

Conversely, obtain a checked upper estimate at half the desired error. Search
for a term which, increased by the full error, reaches this estimate. Such a
term exists. Otherwise the estimate less the full error would be an upper bound
strictly below $L$. The selected term and every later one lie within the full
error of each other. This gives the equivalence of 2 and 3.

[Rate](lean/ReasonProblem/Translation/Rate.lean) implements the search and
proves `rate_iff`. [Occurrence](lean/ReasonProblem/Translation/Occurrence.lean)
proves `classification`, `rate_decides` and `all_searches`. The
[proof for the first example](lean/ReasonProblem/Translation/Delay.lean) also
verifies that a direct rate means exactly the same thing under the ordinary
interpretation of its program.

The search just described compares ratios at each step. The limit $L$ enters the
argument that the search ends. It never has to be read or compared with a term
during the search.

### 6.4 Three separations

| Sequence                                | Direct name for the least upper bound | Direct rate | Ordinary computable limit and rate |
| --------------------------------------- | ------------------------------------- | ----------- | ---------------------------------- |
| Every evaluation completes (§4.1)       | Yes, exactly 1                        | No          | Yes                                |
| Self-evaluation returns zero (§5.1)     | No                                    | No          | Yes                                |
| Some further argument gives zero (§5.2) | No                                    | No          | No                                 |

Every [signed name](signed_quantities.md) has a direct rational approximator and
hence a computable one. The second example proves that the inclusion is strict.
The third exhibits a computable increasing sequence of rationals bounded by 1
with a noncomputable limit. In particular, this is an actual real number omitted
from the computable ones. See
[Strict](../computation/lean/ReasonProblem/Translation/Strict.lean), `strict`
and `two_sequences`, and [Limit](lean/ReasonProblem/Translation/Limit.lean),
`specker`.

## 7. What is the boundary?

All the sequences arise from one finite construction on a written test. Its
individual calculations use the current numeral descriptions, bounded searches
and ratio arithmetic. The proofs in §§1–5 use structural reasoning on these
writings. No rule of the Observer creates a final member, a completed family of
answers or an individual at a limiting position.

The conventional obstruction is the phenomenon established by Ernst Specker in
[Nicht konstruktiv beweisbare Sätze der Analysis](https://doi.org/10.2307/2267043)
(1949). The same issue appears in modern accounts of
[computable analysis](https://shonan.nii.ac.jp/archives/seminar/033/wp-content/uploads/sites/15/2013/12/ziegler_survey.pdf).
Our purpose here is to identify the precise requirement at each step for this
language, including the difference between a direct answer and finding the
evidence for it. The sequence with least upper bound 1 illustrates why those
questions have to be stated separately.

The [Lean guide](lean/README.md#limits-of-increasing-sequences) lists the direct
theorems and the separate comparisons. A failure of direct naming or even of
computable approximation leaves intact the ordinary proof that the sequence has
a limit. That proof alone supplies none of the missing programs.
