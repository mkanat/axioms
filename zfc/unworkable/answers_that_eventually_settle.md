# Answers That Eventually Settle

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Take three existing individuals $A,B,C$. Can we reason about an infinite pattern
by comparing just these individuals and their Collections?

We give a single finite procedure. On input a numeral $n$ it calculates one
lawful placement of the individuals. A weak preference counts in the proposed
answer system if it holds in every placement from some step onward. We construct
one Collection $D$ from $A,B$ alone for which the following are equivalent.

1. $A$ eventually keeps favoring $C$ over $D$.
2. No finite proof of contradiction passes our ZFC checker.

For this procedure, if every legal comparison has at least one eventual weak
direction, and $A$ eventually favors $C$ over $D$, the eventual answers give a
model of **all of ZFC**. Both conditions are necessary. We prove these
equivalences in Lean. We have no unconditional proof of the two conditions from
the space axioms.

## 1. The question

Let $M=(A,B)$. Start with the endpoints $(A,M)$ and $(B,M)$. Use the following
operation three times.

1. Keep the right half of the interval.
2. Keep the middle half of what remains.
3. Keep the leftmost quarter of that.

Let $D$ be the midpoint of the result. Each midpoint means just one Collection
of two distinct participants. For example, the middle half of an interval $X,Y$
has endpoints $(X,(X,Y))$ and $((X,Y),Y)$.

**Is $A$ more similar to $C$ or to $D$?**

This is a legal question. For Participation take $A,C,B$, respectively. Every
mark uses $B$ and differs from $A$ and $C$. To check the brackets, put $A,B$ at
$0,1$ for the calculation and take means. At each division the two marked
endpoints differ, so the Collections cannot be identical under regrouping.

![The first reduction of the interval and the position of D after the third reduction.](figures/one_fixed_comparison.svg)

In these coordinates each operation retains the piece from $10/16$ to $11/16$ of
the current interval. The initial interval has endpoints $1/4,3/4$. After three
operations its endpoints are $4778/8192$ and $4779/8192$, so $D$ is at
$9557/16384$. This calculation is optional. The question can be written in full
without any numbers.

**Either strict answer is lawful.** Put $C$ at the lower endpoint for one answer
or at the upper endpoint for the other. Both placements satisfy the comparison
laws by the
[finite line construction](a_system_of_answers_for_every_pattern.md#3-settling-an-additional-comparison).
The force of the question comes from asking it about a particular rule for
making placements.

## 2. A placement for each finite search

We use the [finite proof checker](checking_a_set_theory_proof.md). For a closed
sentence $q$, write $P(q)$ for the claim that some finite writing passes the
checker as a proof of $q$. The checker reads the axioms and schemes of ZFC as
permitted premises. A successful check establishes a deduction from those
premises. We do not assume they are true. In particular, the checker can read a
citation of Choice without using Choice to perform the check.

Write $K$ for $\neg P(\bot)$, where $\bot$ means contradiction. Write $E$ for
the following cases about finite proofs.

$$
\text{For every closed }q,\qquad P(q)\ \text{or}\ \neg P(q).
$$

$E$ is a logical statement. It supplies no time limit on the search.

A finite writing is the blank $o$ or a bracket $[i,j]$ of writings. These are
codes, so repetitions and order matter in a writing. Round parentheses still
stand for actual Collections. We use the
[Collection numerals](../../math/mathematics_from_creation.md) as labels. The
blank has label zero. For a bracket with labels $i,j$ the label is obtained by
putting a yes in front of the binary answers of $j$, then putting $i$ no answers
in front of that. Equivalently it is $2^i(2j+1)$, with the low bit first. Every
label designates exactly one writing.

Each writing serves as a possible address. We reserve disjoint addresses for two
kinds of question.

- Does a checked proof of $q$ exist?
- Is $p$ true in the proposed interpretation, with the specified names for its
  free letters?

The
[address conventions](a_system_of_answers_for_every_pattern.md#7-reading-truth-and-reading-proof-existence)
use the name of a closed statement in the first case and a formula with finite
writings as letters in the second. A malformed reserved address gets no. At
other addresses use the formula reader, whose default value is $\bot$.

Compute the placement at step $n$ as follows.

1. Make a file of all writings with labels below $n$.
2. For a proof question, answer yes if some entry in the file checks. For a
   truth question, use the finite procedure in §3, answering each of its proof
   questions by looking in this same file.
3. Use the first $n$ resulting bits to narrow the initial interval for $C$ by
   the
   [two comparisons per bit](a_system_of_answers_for_every_pattern.md#2-the-two-questions).
   At each step take the indicated half, its middle half, and an outer quarter
   selected by the finite order test in that construction. Put $C$ at the left
   endpoint of the final interval.

Every operation on a given input finishes. The sizes grow very quickly. We make
no feasibility claim for large labels. $A,B$ stay at $0,1$. The construction
also works on a larger finite stock by assigning the other individuals distinct
fixed positions strictly between $0$ and $1/4$.

Write $L_n$ for the resulting comparison system. Each $L_n$ is lawful, even if
the file contains a proof of contradiction. We can compare $L_i$ and $L_j$ by
their definitions. No point has to move, and the Observer need never have made a
previous placement.

## 3. How the truth guesses work

Start with the denial of $\bot$. At any stage our **condition** is one formula
$c$ conjoining the commitments so far. For a request $p$, ask whether the file
contains a checked proof of the universal closure of

$$
\neg(c\land p).
$$

If it does, record a negative answer and add $\neg p$ to $c$. Otherwise record a
positive answer and add $p$. In the positive case of an existential request, add
an instance with a fresh name as witness. In the negative case of a universal
request, add a counterinstance with a fresh name. We use the deterministic names
from
[One Interpretation on Finite Writings](one_interpretation_on_finite_writings.md).
There is no selection from a family of sets.

The closing operation is executable. List the free names, give them bound
positions and universally quantify them. The proof of correctness uses
generalization to go from a refutation with free names to a closed proof and
specialization to recover the original names. Thus the unbounded proof question
is exactly the refutation test in the earlier interpretation.

To schedule requests start with the one-entry list $[o]$. Keep the old list,
then append the brackets of its entries in all ordered pairs. Process each batch
in order. Skip entries which fail the round trip through the formula reader.
Every formula code is reached in a finite batch, by induction on its two parts.
To answer the requested formula, take its first occurrence in the first batch
containing its code.

This constructs a finite tree for each address. The two branches at a node give
the continuations for a positive and a negative answer to one proof question.
The file determines which branch to take. A later, larger file can lead to
different commitments and therefore to different proof questions.

**Revision bound.** List every proof question on either branch of the tree,
recursively. For any finite succession of enlargements changing the output each
time, the changes can be matched to distinct questions on this list.

_Proof._ At the first node where two runs take different branches, the larger
file has a proof missing from the smaller one. A checked proof remains present
on all further enlargements. So this question can never again account for a
change. Induction on the given succession gives a list without repetitions, one
entry for each change. $\square$

A bound on the number of changes gives us no bound on the step of the last
change.

## 4. Any proposed further search

Can a longer search always expose a change? Suppose someone is allowed to name a
length of further search **after seeing the proposed starting step**. We take a
rule $f$ giving that length at any step. It can depend on everything calculated
so far.

For each possible comparison of finite descriptions there is a
[computable bound](a_system_of_answers_for_every_pattern.md#5-what-a-finite-realization-can-tell-us)
on how many bits are needed to fix both weak preferences. The same argument
gives a common bound for a finite record, including ties.

**Theorem 1.** Given a bound $k$ and a rule $f$, we can compute $n\ge k$ and one
lawful placement that agrees with all the trials

$$
L_n,\ L_{n+1},\ \ldots,\ L_{n+f(n)}
$$

on every comparison and every record of bound at most $k$. This uses neither $E$
nor $K$.

_Proof._ First work with files. Let $H$ be any rule that enlarges a file. Given
a finite list of proof questions, we want a file $b$ extending our starting
file, such that no new proof **of any listed question** is found in $H(b)$ if it
was missing from $b$.

For an empty list return the starting file. For a list with first question $q$,
solve the problem for the tail. Call the resulting file $d$. If $d$ already
gives yes to $q$, return $d$. If $H(d)$ still gives no, also return $d$. In the
remaining case start again on the tail using $H(d)$ as the starting file. The
affirmative answer to $q$ will now persist. This is recursion on a shorter list
in both calls. The argument works even if $H$ makes very different proposals on
different inputs.

Apply this construction to all the proof questions on all the branches for the
first $k$ bits. Every intermediate file between $b$ and $H(b)$ gives the same
answers on that list, hence the same $k$ bits.

For any file $d$, take $i(d)$ to be $k$ plus the sum of the successors of the
labels of its entries. The trial file at $i(d)$ contains $d$. Use for $H(d)$ the
trial file at $i(d)+f(i(d))$. For the resulting $b$, take $n=i(b)$. The trial
files for the entire displayed range are intermediate files. Use the first $k$
bits calculated on $b$ for one placement by the finite bound theorem. $\square$

This answers every such finite challenge. It leaves open whether the answers
have already stopped changing forever. The starting step we compute depends on
the challenge.

## 5. When do we have all the answers?

Define a weak preference in $L$ by

$$
W_L(p,x,y)\quad\Longleftrightarrow\quad
\exists j\ \forall n\ge j\quad W_{L_n}(p,x,y).
$$

Here $W(p,x,y)$ says that $p$ is at least as similar to $x$ as to $y$. A strict
preference means the first weak direction holds and the reverse fails. A tie
means both hold. Say $L$ is **total** if at least one of the two weak directions
holds for every legal question.

**Theorem 2.** The following are equivalent.

1. $E$ holds.
2. Every address has a bit that stays fixed from some step onward.
3. $L$ satisfies all
   [eight clauses for a lawful comparison system](writing_the_space_axioms.md#4-complete-systems).
4. $L$ is total.

_Proof._ Given $E$, follow the finite tree at each address using the actual
proof-existence answers. For every positive test retain a witness. Every file
containing those finitely many witnesses gives the same result. All sufficiently
late trial files contain them. We can do this for any specified finite list of
addresses by joining the finite files. No infinite sequence of chosen witnesses
is needed.

With just item 2, consider the proof address of an arbitrary $q$. Permanent yes
supplies a checked proof at any sufficiently late step. Permanent no rules out
each possible witness, since the file eventually contains it. This gives $E$.

Under $E$, the settled bits form a pattern with a yes or no at each address. Its
[lawful system](a_system_of_answers_for_every_pattern.md#4-one-system-for-all-questions)
agrees with $L$ on every weak direction. Indeed, for any given question wait
until the necessary initial bits have settled and the placement uses at least
that many bits. Both weak tests agree from then onward. This transfers all eight
clauses, including Stability and Separation, to $L$. Lawfulness includes
totality.

It remains to derive item 2 from totality alone. Fix one address and use its
finite comparison tree. On the whole provisional pattern of any given file, this
tree succeeds using strictly answered questions and gives the guessed bit. For
each question it can ask, the equality between the full pattern's answer and the
finite placement's answer holds for all sufficiently large steps, by the
comparison bound.

At the root, totality gives one weak direction that holds eventually. This rules
out following the opposite strict branch from some step onward. Apply the same
argument to the surviving subtree. At a leaf the returned bit is fixed.
Induction on the tree combines the finitely many bounds and leaves exactly one
possible output for all sufficiently late successful runs. The runs on the
provisional patterns always succeed. $\square$

There is no use of a history of infinitely many acts in this proof. The indices
$n$ describe inputs to one finite calculation. The assertion about all later
inputs has greater scope than any one run.

## 6. Why exactly that Collection?

The first four addresses matter. They are listed here in label order.

| Writing     | Question       | Answer after the first three rejections are present |
| ----------- | -------------- | --------------------------------------------------- |
| $o$         | $\bot$         | No                                                  |
| $[o,o]$     | Default $\bot$ | No                                                  |
| $[[o,o],o]$ | Default $\bot$ | No                                                  |
| $[o,[o,o]]$ | $o=o$          | Yes if the fourth test finds no proof               |

These are **addresses**. The first three proof rejections arise in the batch
calculation of §3. In particular the reader for $\bot$ returns a provisional yes
on an empty file. It has yet to find a refutation even of the conjunction of its
starting condition with $\bot$.

**Lemma 3.** There is one file after which the first three bits always give no.
After that file the fourth bit gives yes exactly when the file contains no proof
passing one specific test. An unrestricted success of that test is equivalent to
$P(\bot)$.

_Proof._ In the first batch the only entry is $o$. In the second we have $o$ and
$[o,o]$. In the third we have those two old entries and the brackets of the two
entries in pairs. The first new occurrence of the code for $o=o$ follows the
repeated $[o,o]$. Thus before the equality we process $\bot$ three times, once
in each batch. The other entries before the equality fail the formula round trip
and are skipped.

Each of the three requests for $\bot$ has a positive refutation test. From
$c\land\bot$ deduce $\bot$ by projection. Place the resulting three proofs for
the successive conditions in a file. Any enlargement now reaches the equality
with precisely the initial $\neg\bot$ and three further denials of $\bot$ as
commitments.

The fourth test asks for a proof refuting those commitments together with $o=o$.
A proof of contradiction proves this rejection by the rule for falsity.
Conversely, a rejection gives a refutation of the conjunction. Deduce the extra
denials of $\bot$ by logic and $o=o$ by equality, leaving a refutation of the
initial condition. The
[initial condition lemma](one_interpretation_on_finite_writings.md#2-a-finite-request)
gives a checked proof of $\bot$. $\square$

For the first three no bits, step 3 of §2 takes the right half and its middle
half. The extra test always selects the leftmost quarter here. At the first two
addresses the two expressions being compared for order are identical. At the
third address the test compares the value of the individual with blank label
with the default position zero. If it is $C$, its position is positive
throughout the interval. Otherwise the value is constant. Either way the order
is uniform over the leftmost quarter. This accounts for every bracket in §1.

**Theorem 4.** Both of the following equivalences hold without $E$.

$$
\begin{aligned}
W_L(A,C,D)&\quad\Longleftrightarrow\quad K,\\
W_L(A,D,C)&\quad\Longleftrightarrow\quad P(\bot).
\end{aligned}
$$

Each equivalence also holds with strict preference in place of weak preference,
and with an eventual strict preference of the trials.

_Proof._ By Lemma 3, from some step on, the question about $C,D$ is the primary
comparison for the fourth bit. Take a step large enough also for the finite
bounds on this comparison in both directions. Every subsequent trial strictly
favors $C$ just when the fourth test finds no proof, and strictly favors $D$
when it finds one.

If $K$ holds, this test always fails. If $P(\bot)$ holds, a witness to success
occurs in all sufficiently large files. Conversely, an eventual weak preference
for $C$ rules out every proof of contradiction by the latter implication. An
eventual weak preference for $D$ gives an actual fourth-test witness at a
sufficiently late step and hence a checked contradiction. The two directions
exclude each other. $\square$

We have not inferred which preference holds just from their incompatibility.
This is why no general rule for splitting into cases was needed.

## 7. What would suffice for ZFC?

Use all finite writings as names. Read equality, membership and formula truth
from $L$ with the same finite reader used for every other address. Write $Z(L)$
for the following requirements taken together.

- $L$ is lawful and the reader succeeds at every address.
- The decoded equality is an equivalence and permits substitution in membership.
  Using this one equality and membership, every axiom of ZFC and every instance
  of both schemes holds.
- The bit for every formula with parameters agrees with its truth under those
  same relations, including quantified formulas.

**Theorem 5.** For the particular $L$ defined here,

$$
\begin{aligned}
Z(L)
&\ \Longleftrightarrow\ E\land K\\
&\ \Longleftrightarrow\ L\text{ is total and }W_L(A,C,D)\\
&\ \Longleftrightarrow\ L\text{ is total and the reader says yes to }o=o.
\end{aligned}
$$

When $L$ is total, the questions at the proof addresses also report proof
existence correctly.

_Proof._ From $Z(L)$ we have totality, hence $E$ by Theorem 2. Soundness of the
checker for a model with this equality gives $K$.

Given $E$ and $K$, each finite tree follows the same eventual branch as the
unbounded proof questions. The closure calculation of §3 identifies those
questions with the refutation tests for the
[fixed interpretation](one_interpretation_on_finite_writings.md). Every accepted
positive extension preserves the safety of the condition, and a refuted
extension permits the negative one. At an existential or universal request the
chosen fresh name supplies the witness or counterinstance. The earlier proof
gives the ordinary truth lemma for all formulas and verifies every axiom and
scheme in that one interpretation. By Theorem 2 the comparison reader on $L$
reports exactly these bits. On proof addresses it reports the corresponding
existence claims by the direct file test, even without $K$.

Use Theorems 2 and 4 for the next equivalence. For the last one, under totality
the reported equality at the first name is the permanent fourth bit. Apply
Lemma 3. $\square$

### 7.1 Without the proof cases

There is a second way to read the limit, with weaker logical requirements. For
each formula tree say it **settles** at yes if there is a finite file such that
all enlargements give yes. Use the double negation of this assertion for the
atomic equality and membership tests. In the
[double-negation reading](one_interpretation_on_finite_writings.md) the clauses
for atoms, disjunction and existence have double negations.

**Theorem 6.** In this reading, sound equality and the validity of all ZFC
axioms and schemes are together equivalent to $K$, and hence to $W_L(A,C,D)$.
There is no $E$ hypothesis.

_Proof._ For a particular finite tree one cannot refute the existence of a
settled output correct for the unbounded questions. Induct on the tree using
$\neg\neg(P(q)\lor\neg P(q))$ at each node. In the positive branch add the
witness to the file. In the negative branch all files give no. This argument
retains the two negations.

Under $K$ the fixed interpretation cannot accept both a formula and its denial.
Thus its acceptance of the formula rules out a correct negative outcome. It
implies double negation of settling at yes. Conversely, settling at yes entails
acceptance by the same finite-tree argument and uniqueness of a settled answer.
Acceptance itself is stable under double negation in the earlier construction.
The two atomic tests therefore agree with that construction. Induction on
formulas transfers its truth lemma and all the axioms. Conversely, soundness for
this reading rules out every checked proof of $\bot$. $\square$

## 8. What the reduction leaves open

Theorem 1 allows an arbitrary finite comparison of patterns, even against a
further search chosen in response to what we have seen. Theorem 4 concerns
**all** later steps for one particular question. Each step is a finite
realization. The quantifier over later steps is essential.

There is a further distinction between the two kinds of consistency in this
paper.
[Section 37 of the space paper](../../space/space_from_reason_alone.md#37-what-have-we-just-built)
asks for a way to answer all comparison questions compatibly with the decisions
made. We have given lawful placements on either side of $D$. We have no argument
forcing the procedure of §2 to stay on the side that excludes a ZFC
contradiction. Even a proof that $L$ itself is lawful would give $E$ and still
leave this question.

The [Lean proofs](../lean/README.md#answers-that-eventually-settle) use explicit
syntax for statements, proof citations and deductions. The arguments about
files, comparison systems and interpretations are proofs about those objects in
Lean. They do not turn truth in Lean into a deduction in the
[calculus of possible answers](a_finite_obstruction_to_interpreting_zfc.md). No
appeal to a model of ZFC, Choice, or a set-theoretic compactness theorem is used
to obtain the equivalences.
