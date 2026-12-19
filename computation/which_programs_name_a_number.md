# Which Programs Name a Number?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

A program answers every request for a numerical approximation with exactly
$[0,0]$. Nevertheless, neither of our arithmetic proof systems can prove or
refute the sentence we use to say that its answers agree. We construct this
program from the proof checker.

How, then, can we use such programs without assuming in advance that all their
replies agree? We give one finite procedure which corrects any proposed rule. It
preserves every reply of every valid rule, including the one just mentioned. We
use it to list all the names in
[Analysis by Finite Requests](../math/analysis_by_finite_requests.md). A search
for finite evidence always answers requests about this list. No single program
in the language of the names can do so. We prove the distinction by writing a
missing number for any proposed program in that language.

The Observer works with one request at a time. Each correction, check or
successful search is finite. In the proof we can consider infinitely many
requests at once, including every possible disagreement and every proposed
certificate of validity.

## 1. When do two answers disagree?

Ask a program for a number to within $1$, then to within $1/2$, then to within
$1/3$. Suppose it gives

$$
             [0,1],\qquad [1/2,1],\qquad [0,1/3].
$$

Each answer, considered alone, has exactly the requested width. The first answer
agrees with each of the other two. But the lower end of the second exceeds the
upper end of the third. The three answers cannot name one number.

We use two present individuals A and B. The numeral $0$ is B and $Sn$ is the
Collection of A with the numeral $n$. Every such pairing is legal. A ratio
consists of two numeral descriptions $a,b$ and means $a/(Sb)$. All the
comparisons below are calculations on numerals, using
[the arithmetic of these writings](../math/analysis_by_finite_requests.md#12-how-do-we-compare-ratios).

A **proposal** is a [direct program](../math/arithmetic_proofs.md) that takes
one numeral $i$ and returns four numerals giving two ratios $[l_i,u_i]$. A
direct program can repeat an instruction a supplied number of times and can pass
a rule as an argument. Every well-formed application terminates. A **search**
can also try successive candidates until one passes a direct check. Its
termination requires a further argument.

Write $e_i=1/(Si)$. The test for a pair of requests $i,j$ is

$$
                       l_i\leq u_j,\qquad u_i\leq l_i+e_i.
$$

We say a proposal is **valid** when every pair passes. Including $i=j$ rules out
reversed endpoints. A **name** in the analysis paper is a proposal accompanied
by a proof of validity. The
[test on actual executions](../math/lean/ReasonProblem/Approximation/Names.lean),
`checks`, proves exactly this equivalence.

The proof obligation raises two questions. Can we obtain a name from any
proposal? Can we recognize all proposals which are already valid?

## 2. How can we always obtain a name?

Here is a rule for answering request $n$. Calculate the proposed replies for $0$
through $n$ in order. Keep two ratios giving the intersection of the replies
accepted so far.

1. Keep the first reply if it passes its own test. Otherwise use $[0,0]$. This
   becomes the initial intersection.
2. Suppose the intersection is $[a,b]$ and the next reply is $[l,u]$. Keep that
   reply if it passes its own test and satisfies $a\leq u$ and $l\leq b$.
   Otherwise use $[a,a]$.
3. For the reply $[v,w]$ actually used, replace the intersection by
   $[\max(a,v),\min(b,w)]$.

Return the reply used at $n$. Returning the intersection instead could change a
perfectly good reply. For example, $[0,0]$ followed by $[0,1/2]$ passes all
checks so far. The second answer should keep its upper end.

In the example in §1, the intersection after two replies is $[1/2,1]$. The third
proposed reply misses it, so we return $[1/2,1/2]$. For a fresh request we can
repeat the calculation from the beginning. No part of a previous universe has to
be available.

### 2.1 Why does the correction work?

**Theorem 1.** There is a direct transformation $C$ such that $C(p)$ is valid
for every proposal $p$. If every pair through $n$ passes for $p$, every reply
through $n$ is unchanged. In particular,

$$
   p\text{ is valid}\quad\longleftrightarrow\quad
   C(p)(i)=p(i)\text{ for every }i.
$$

Applying $C$ twice gives the same replies as applying it once.

_Proof._ By induction on the numeral, each accepted reply passes its own test
and the updated intersection has ordered ends. Indeed, the two additional
comparisons in step 2 are precisely what is needed to compare each of the two
lower ends with each of the two upper ends. The replacement $[a,a]$ passes all
four comparisons.

The intersection through any $k$ is contained in every reply used through $k$.
To compare the lower end at $i$ with the upper end at $j$, use the intersection
at $k=i+j$. This one finite calculation suffices for the pair.

For preservation, suppose all the original checks through $n$ pass. Maintain the
further assertion that each original interval through $n$ meets the intersection
so far. It holds at the first step by the pairwise comparisons. The next reply
therefore passes both additional comparisons. Every original lower end is below
or equal to both upper ends used in step 3, and similarly for the lower ends.
This preserves the assertion. Induction proves the claim. The equivalence and
the assertion about two corrections follow by applying the result to $p$ and to
$C(p)$. $\square$

This proof never takes the intersection of infinitely many intervals.
[Correction](lean/ReasonProblem/Approximation/Repair.lean) proves `valid`,
`keep`, `fixed_iff` and `idempotent`. The
[written instructions](lean/ReasonProblem/Approximation/Correct.lean),
`transform`, `correct` and `agrees`, supply a single program and prove literal
equality of its run's reply with every original reply of a name. In particular,
the four numerals agree even when some ratios admit shorter descriptions.

### 2.2 What if the proposal has parameters?

We can keep an argument fixed during the finite calculation. A single program
then corrects each row of a proposed sequence. A row already passing all checks
keeps its replies, independently of every other row. The argument can even be a
program. [Parameters](lean/ReasonProblem/Approximation/Parameters.lean) proves
`given`, `every_sequence` and `every_family`.

For example, consider the optimization problem in
[Analysis by Finite Requests](../math/analysis_by_finite_requests.md). We ask
how large a quantity can be made by supplying a program whose replies are zero
or one. The earlier theorem needed the input program to be binary and the result
to be valid for every such input. Both restrictions on what we may supply can
now be removed.

- For any direct numerical program, use one when its reply is one and zero
  otherwise. This preserves every reply of every binary program.
- For any direct program taking such an argument and a request, apply $C$ to the
  proposed answers with that argument fixed.

Over all numerical programs this new problem has a named least upper bound. For
every request $n$ a direct calculation supplies a finite row, read as a binary
program, whose result is within $e_n$ of the top. In the original problem every
binary argument still gives its original replies. Conversely, every new argument
acts through a binary program. So when the original problem satisfies its
conditions, both problems have the same bounds.

The [binary correction](lean/ReasonProblem/Rules/Repair.lean) proves `same_run`
using the finite dependence of the reader. We apply it to each of the four
returned numerals. The
[optimization proof](lean/ReasonProblem/Approximation/Arguments.lean) gives
`unchanged_at`, `maximum_bound` and `within_requested`. There is no test of an
unrestricted assertion about an input program.

### 2.3 Is the answer the limit?

Try the [limit construction](../math/analysis_by_finite_requests.md) with any
proposed rate $r$. Correct the resulting proposal. Call the name $L(s,r)$ for a
sequence $s$. We always get a name. If $r$ is a Cauchy rate, the original
construction already gave a name. The correction leaves it intact, so the
sequence converges to $L(s,r)$ with that very rate.

This also works for [signed quantities](../math/signed_quantities.md). Apply the
construction separately to the positive and negative parts. In either case

$$
\begin{aligned}
 &\text{some direct program is a Cauchy rate for }s\\
 &\quad\longleftrightarrow
   \text{some direct }r\text{ is a convergence rate to }L(s,r).
\end{aligned}
$$

For the reverse implication, use a convergence request at half the desired
tolerance and compare both terms with the proposed limit. The two rates in this
implication can differ. In particular, correction alone gives no conclusion
about convergence of a sequence.

There is a useful special case. A proposal can instead use its two ratios to
give a single signed estimate by subtraction. Regard the estimates as a sequence
and try the rate that requests half the tolerance. If each estimate lies within
the requested tolerance of some fixed signed quantity, that rate works by the
triangle inequality. We therefore obtain one signed quantity from every
proposal, preserving the value wherever the original estimates met the
requirement. This time the conclusion is equality of value.

[Signed correction](lean/ReasonProblem/Signed/Correction.lean) proves
`sufficient`, `signed_sufficient`, `recovers_value` and `can_name`.

## 3. Which proposals already work?

Now ask about the original rule on **all** requests. Can a finite certificate
tell us whether it will ever need a correction?

Write $A_s(i)$ when some candidate passes a direct check $s$ on input $i$. The
check may do arbitrarily much finite work as a function of the two inputs. Use
$V(p)$ for validity of a proposal $p$.

**Theorem 2.** A condition $P(i)$ can be expressed as validity of a uniformly
written family of proposals $p_i$ exactly when there is a check $s$ such that

$$
                       P(i)\longleftrightarrow\neg A_s(i).
$$

Here uniform means one direct program taking $i$ and the accuracy request.

_Proof._ For a fixed family one can check a proposed failing pair of requests.
In fact there is one check for all proposals given their numerical writings.
Form the writing of a program that tries the pair and returns zero on failure.
Supply the pair and a proposed depth for the
[finite interpreter](finite_evidence_and_computation.md#2-what-can-an-interpreter-promise).
A reported zero corresponds to a real failure, and for any failing pair a
sufficient depth exists. Absence of a certificate means every pair passes, since
either result of any particular test is decidable.

Conversely, on request $k$, try the candidates below $k$ for $s$ on $i$. Give
$[0,0]$ if none passes and $[1,1]$ otherwise. Request zero always gets $[0,0]$.
A successful candidate $j$ produces an explicit disagreement at $Sj$ and zero.
If none passes, every answer is $[0,0]$. $\square$

The second construction passes every check of an individual interval. Even among
such proposals, the full question about pairs has the stated scope. The first
direction proves that validity is the absence of a failed test. We have used no
principle which turns a refutation of validity into a supplied pair of requests.

[Writing a program with one input fixed](lean/ReasonProblem/Foundations/Label.lean),
`special` · [The failure check](lean/ReasonProblem/Approximation/Failure.lean),
`failed` and `no_failure` ·
[Both directions](lean/ReasonProblem/Approximation/Validity.lean), `pointwise`,
`fails`, `good` and `characterizes`.

### 3.1 Can we certify all the positive cases?

**Theorem 3.** From any sound check of certificates of validity we can construct
a valid proposal for which that check accepts no certificate.

_Proof._ Use the
[arithmetic question](../math/what_arithmetic_can_ask.md#51-producing-a-missed-case)
$H(i)$ asking whether program $i$ can return zero on a pair of its own writing
and some additional input. The question has a check for affirmative evidence.
Use this check as $s$ in the second half of Theorem 2. Thus

$$
                      V(p_i)\longleftrightarrow\neg H(i).
$$

Given the proposed validity checker, write a direct program $q$ that on the pair
$(i,k)$ tests certificate $k$ for the proposal $p_i$, returning zero when it
passes and one otherwise. The program constructs the numerical writing of $p_i$
by fixing the first input of the family.

Let $d$ be the writing of $q$. Then $H(d)$ holds exactly when the validity
checker accepts some certificate for $p_d$. Soundness would give $V(p_d)$ and
hence $\neg H(d)$. Thus $\neg H(d)$, so $p_d$ is valid and has no accepted
certificate. $\square$

We have specified the missing program from the check. Since $H(d)$ has no
witness, every one of its replies is exactly $[0,0]$. See
[the construction](lean/ReasonProblem/Approximation/Validity.lean), `candidate`,
`omitted` and `misses`, and the
[diagonal calculation](../math/lean/ReasonProblem/Coding/Diagonal.lean),
`diagonal`.

### 3.2 One specific sentence about a program

A certificate could be a proof. We must specify the sentence a proof is to
establish. Let $B(p)$ be the arithmetic formula reporting success of the failure
check in §3 on the numerical writing of $p$. Use

$$
                            D(p)=\neg B(p).
$$

[The formalization](lean/ReasonProblem/Approximation/Independent.lean),
`meaning_valid`, proves that $D(p)$ means exactly $V(p)$ on Collection numerals.
Take the check for proofs of $D(p)$ in the classical arithmetic calculus of
[Truth and Proof on Collection Numerals](../math/truth_and_proof.md). The
checker is a direct program. Its correctness follows from the proof checker
theorem and the translation of classical proofs. For a claim denying the success
of a finite search, the translation gives that denial itself. This proves the
soundness required in Theorem 3.

**Theorem 4.** For the resulting program $p_d$, the sentence $D(p_d)$ is true.
Neither $D(p_d)$ nor its negation has a proof in either the direct or the
classical arithmetic calculus.

_Proof._ Theorem 3 excludes the classical proof of $D(p_d)$. A classical proof
of its negation would give a classical proof of $B(p_d)$ by double negation
elimination. The translation of that proof would refute the absence of a failed
pair, contradicting validity. A direct proof of either sentence would also be a
classical proof. $\square$

See `exampleProgram`, `exact_zero`, `all_checks`, `independent` and `no_direct`
in [the same file](lean/ReasonProblem/Approximation/Independent.lean). This
result concerns the specified sentence in the two specified calculi. The
reasoning here can discuss all their proofs. It gives a proof of validity and,
separately, the actual program $C(p_d)$ that returns all the original answers.
There is certainly no difficulty naming the value zero in arithmetic.

## 4. Can we list all the names?

Return to construction. We want one reply at a given place and precision. The
proof of coverage ranges over the whole list.

**Theorem 5.** One search answers a pair of numerals $j,i$ with four numerals.
Each $j$ gives the replies of a name at every request $i$. Every name occurs
with all its replies unchanged. For each $j,i$, the search terminates and its
answer is unique.

_Proof._ Interpret $j$ as a proposed program writing and a bound on a finite
typing table. Test for the entry saying that the program takes a numeral and
returns two pairs of numerals. Use the program if present and a constant
proposal for zero otherwise. Each resulting entry gives a typed program.
Conversely every typed program occurs, since its typing proof needs only a
finite table.

Add the instructions of §2 to this writing. Add instructions packing the four
numerals of the resulting answer into one numeral, using our pairing operation
three times. The search asks for a successful execution of this new direct
program on request $i$. A successful execution always exists. All accepted
results agree. Unpacking gives the four numerals back.

Theorem 1 gives validity at every entry. Given a name, choose the entry obtained
from its own program and typing derivation. Correction preserves every reply at
that entry. $\square$

[Typed entries](lean/ReasonProblem/Derivation/Catalogue.lean), `typed` and
`covers` · [Search and coverage](lean/ReasonProblem/Approximation/List.lean),
`wraps`, `total`, `every_name`, `unique` and `actual`.

Repetitions are allowed. No stage selects one representative of each quantity,
and the enumeration never asks for a proof of validity of the original proposal.
For each request it checks finite evidence about a corrected program.

### 4.1 Why do we need search?

**Theorem 6.** For any one direct program giving a sequence of names, there is a
direct name between zero and one that differs from every term of the sequence.
The difference at each index has a finite witness.

_Proof._ Start with $[0,1]$. At step $i$ write the current interval as
$[a,a+3w]$. Ask term $i$ for an interval of width at most $w/2$. The
[calculation with thirds](../math/limits_of_increasing_sequences.md#21-the-recurrence)
gives the required numeral.

- If the returned lower end is at most $a+w$, its upper end is at most
  $a+w+w/2$, strictly below $a+2w$. Keep the right third.
- Otherwise the lower end is strictly above $a+w$. Keep the left third.

Return the interval after $n$ steps on request $n$. Its width is $1/3^n$, which
is at most $e_n$. Each step keeps a subinterval, so all pairs pass. The supplied
direct program for the sequence makes this a direct program as well. At index
$i$ the reply just used and the new name's reply at $Si$ are strictly separated.
$\square$

Thus Theorem 5 cannot be carried out by a single direct program, even if we
allow it to change the replies while preserving the quantities. If we apply the
method of Theorem 6 to a list given by search, the resulting procedure also uses
search. There is no contradiction.

[The omitted name](lean/ReasonProblem/Approximation/Omit.lean), `missing`,
`different` and `no_list` ·
[Application to the actual list](lean/ReasonProblem/Approximation/Gap.lean),
`no_direct`.

## 5. What had to be assumed?

We chose a meaning for an accuracy request and a finite language of
instructions. The assertions above are about exactly that language. An arbitrary
function in the proof language occurs in the proof of the interval calculation.
Only a written program is used in the executable construction. The uniform
correction removes the need to supply a proof of validity when entering the
domain. Correctness of an intended calculation, such as computing a particular
limit, is a further statement.

The [dependency check](lean/README.md#which-programs-name-a-number) verifies the
argument through Theorem 6 without Lean axioms, natural numbers or real numbers.
Proofs about finite writings use structural induction in Lean. Neither a proof
search guaranteed to find every truth nor a completed list is an Observer
operation.

There is a separate result about actual participants. With a third individual
the writing can be read by Similarity. From any starting system the space paper
supplies three successive permitted Creations. One fixed controller then
suffices for every pair $j,i$ in Theorem 5. Every stopping run gives the
required writing. On these same individuals no proof inscription can pass either
proof check for either sentence in Theorem 4.
[Theorem `all_inputs`](lean/ReasonProblem/Translation/Analysis.lean) gives the
controller and the extensions. This last comparison uses the space laws and the
[earlier implementation theorem](finite_evidence_and_computation.md#61-can-the-table-read-our-programs-directly)
with its ordinary mathematical proof dependencies.

### 5.1 Related constructions

Ulrich Kohlenbach gives a transformation of arbitrary rational sequences into
Cauchy sequences with a prescribed rate, leaving compliant sequences unchanged
in
[Arithmetizing proofs in analysis, §3](https://www2.mathematik.tu-darmstadt.de/~kohlenbach/paper10.pdf#page=10).
Here the data are pairs of ratios with a condition on all pairs of requests. The
proof gives preservation even for a finite initial part of a proposal that fails
later. For a constructive proof of Cantor's argument for sequences of real
numbers, see Wim Veldman,
[Intuitionism: An Inspiration?, §6.3, Theorem 5](https://link.springer.com/article/10.1365/s13291-021-00230-8).
Here we use the distinction between two classes of instructions to obtain both a
list and a proof of precisely which programs cannot supply it.
