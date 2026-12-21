# What Can a Finite Record Force?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

One possible system of Similarity answers on three individuals lets a finite
reader answer every closed arithmetic sentence correctly. Could we arrange that
by specifying finitely many answers, perhaps with more individuals or a
different reader?

We prove that **every consistent finite record on any finite stock of
individuals has a completion whose answers are computable**. One completion
works against all attempts to use that record to recognize arithmetic truth.
More generally, if a program must solve the same yes-or-no task on every
completion, its power on numerical inputs is exactly ordinary computability.

_Construction and proof._ Sections 1–4 use infinite reasoning about all
completions, including the Euclidean Representation Theorem and compactness of
an ordinary box. Sections 3–4 specify the finite calculations whose existence we
prove. Section 5 distinguishes the simulation in the proof from an
implementation on three individuals. Section 6 applies the result to the finite
instructions of a particular reader. We obtain no instruction for selecting the
completion used in the proof.

## 1. Which part of the answer is given?

Imagine that the first thousand questions of a calculation have already been
answered. We can choose what to ask next in light of those answers, and ask
about Collections nobody has mentioned yet. What if, by choosing the first
thousand answers particularly well, we have settled infinitely many others?

Sometimes we have. A tie, for instance, settles the effect of substituting one
of the tied alternatives for the other in comparisons by the same subject
whenever both questions are permitted. There is no bound on the sizes of the
expressions involved. See
[substitution in the space proof](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Certificates.lean).

Fix a finite stock of individuals. A **record** is a finite list of permitted
questions with their answers. A **completion** supplies answers to all permitted
questions on that stock, satisfies the laws of
[Space From Reason Alone](../space/space_from_reason_alone.md) and agrees with
the record. A record is consistent if it has a completion. It forces a
conclusion if the conclusion holds in every completion.

**Theorem 1.** For each consistent record there is a completion and one ordinary
program that gives both directions of weak preference for every permitted
question in that completion.

A question can be supplied by the three lists of contributions of the
individuals to its participants. A contribution is a rational number. For
example, in $(A,(A,B))$ the contributions are $3/4$ and $1/4$. These numbers can
be computed from the expression by averaging at each pairing. We can use any
fixed numbering of the individuals. The program is required to give the correct
answers on the permitted domain.

This is an existence theorem with an important order of quantifiers. The program
may depend on the record. Once chosen, it must work for **all** questions,
including questions selected in response to its own earlier answers. We do not
prove a procedure for going from a record to such a program.

[Lean statement](lean/ReasonProblem/FiniteRecord/Uniform.lean),
`uniform_completion` ·
[Contributions and pairing](lean/ReasonProblem/FiniteRecord/Shares.lean),
`finite_shares` and `spell_ok`

## 2. Isolating one possibility

### 2.1 A finite list of inequalities

We reason in the proof over all lawful answers. By the space paper's
[certificate theorem](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Certificates.lean),
we may take a drawing that realizes the record. Let $G_{ij}$ be the inner
product of the vectors of individuals $i$ and $j$ in this drawing. In this
argument a candidate $G$ is any real positive semidefinite matrix on these
indices. Every such matrix has a drawing. We must still enforce the distinctness
of the individual marks and the answers in the record.

For participants with contributions $p$ and $x$, the squared distance is

$$
      D_G(p,x)=\sum_{i,j}(p_i-x_i)(p_j-x_j)G_{ij}.
$$

Thus $p$ weakly favors $x$ over $y$ just when $D_G(p,y)-D_G(p,x)\geq 0$,
provided the question is permitted. The test of permission is the same in every
completion. Keep both directions of every recorded comparison. Also keep the
strict positivity of each squared distance between different individuals.

Each condition asks for the sign of a rational linear form. Replace any strict
condition $f(G)>0$ by $f(G)\geq r$, choosing a rational $r$ strictly between
zero and the value in our drawing. These replacements retain at least that
drawing and guarantee every original requirement. For a tie keep both weak
inequalities, so equality remains exact.

We now have finitely many conditions of the form

$$
       F(G)=c+\sum_{i,j}w_{ij}G_{ij}\geq 0
       \qquad (c,w_{ij}\text{ rational}).
$$

[Lean proof of the comparison](lean/ReasonProblem/FiniteRecord/Comparison.lean),
`difference_val` and `bit_iff` ·
[Preservation of the record](lean/ReasonProblem/FiniteRecord/Preserve.lean),
`hold`, `keep` and `preserve`

### 2.2 Why one candidate is enough

The remaining candidates form a nonempty convex family. A weighted average of
two positive semidefinite matrices with nonnegative weights summing to one is
positive semidefinite, and it satisfies the same weak inequalities.

Visit the entries of the matrix in any order.

1. If the current entry has the same value in every remaining candidate, leave
   it alone.
2. Otherwise take two candidates that differ there. Choose a rational number
   strictly between the two entries. Some weighted average of the candidates has
   that entry exactly. Add the two rational inequalities requiring equality to
   this number.

At each step there is still a candidate. Every previously fixed entry stays
fixed. After finitely many entries the conditions therefore specify exactly one
matrix, which we call $H$.

Two details matter. An entry in the first case could be irrational. We have no
need to write it down. And deciding which case applies may require reasoning
about **all** remaining candidates. The new equations belong to this proof. No
action of the Observer is supposed to specify the value of a matrix entry.

[Lean proof](lean/ReasonProblem/FiniteRecord/Determination.lean),
`restrict_entry`, `on_entries` and `isolate`

## 3. How to detect a tie

The program needs the sign of an arbitrary rational affine form $F$ at this one
$H$. Approximations alone present a difficulty. If the value is exactly zero,
waiting until an approximation separates it from zero will never finish.

### 3.1 Existence of a finite table

In the proof, take the rational linear span of $1$ and all entries of $H$. A
finite list spans this space, so it has a finite basis. Express each of those
original numbers in that basis. The coefficients are rational. Keep just this
finite rectangular table of coefficients.

For example, if two of the numbers are $u$ and $2u$, the columns for them are in
exactly the same ratio, whatever the value of $u$. No approximation to $u$ is
needed to detect the relation.

### 3.2 A finite calculation

Take the column for $1$ with weight $c$ and the columns for $H_{ij}$ with
weights $w_{ij}$. Add them. Then

$$
        F(H)=0 \quad\Longleftrightarrow\quad
        \text{every entry of the sum is zero}.
$$

This calculation uses only rational arithmetic on the table. The proof of
existence supplied the table. We have used no procedure that detects exact
linear dependence from improving measurements.

[Lean proof](lean/ReasonProblem/FiniteRecord/Ties.lean), `Presented.ties`

## 4. Which side of zero?

### 4.1 A question about every drawing

Let $d$ be the number of individuals. A positive semidefinite matrix of this
size has a drawing by $d$ vectors of $d$ coordinates each. In the proof choose a
natural number $K$ large enough that some drawing of $H$ has every coordinate in
$[-K,K]$. The Observer is never supplied a dimension or a coordinate.

For a drawing $z$ in this box write $G(z)_{ij}=\sum_k z_{ik}z_{jk}$. It is
automatically positive semidefinite. Let $F_1,\ldots,F_m$ be all the weak
conditions isolating $H$ in §2. Make the list

$$
                         F,-F_1,\ldots,-F_m.
$$

**Lemma.** $F(H)>0$ if and only if, at every drawing in the box, at least one
form on this list is strictly positive.

_Proof._ If no condition fails, the drawing gives $H$ by uniqueness. If a
condition fails, its negative is positive. In the other direction, use the
drawing of $H$ in the box. None of the negatives can be positive there.
$\square$

### 4.2 Checking one grid

Here is a finite test, using the rational coefficients, $K$ and an integer
$n\geq 0$. In each coordinate take all the grid values

$$
    \frac{j}{n+1}-K,\qquad 0\leq j\leq 2K(n+1).
$$

For each form $U$ with weights $w_{ij}$ use the allowance

$$
                     L(U)=2Kd\sum_{i,j}|w_{ij}|.
$$

At **every** grid drawing $z$ require **some** form $U$ on the list to pass

$$
                     (n+1)U(G(z))>L(U).
$$

Different grid drawings may pass by different forms. All computations at these
points are on rationals. Even a very large grid is finite.

### 4.3 Why a grid is enough

This is the infinite part of the argument. If every coordinate changes by at
most $h$ inside the box, each product of two coordinates changes by at most
$2Kh$. Indeed, change one factor at a time. Adding over $d$ coordinates and
applying the weights gives a change of at most $L(U)h$ in the form. Every
drawing is within $1/(n+1)$ of a grid drawing in each coordinate. Hence passing
the test proves the lemma's strict condition on the entire box.

Conversely suppose that the strict condition holds everywhere. For each $n$,
consider **all** drawings in the box where some form passes the test of §4.2 at
that drawing. These are relatively open regions, since all the functions
involved are continuous. They increase with $n$, since a passing form is
positive. They cover the box, since every strictly positive value eventually
beats its allowance. Compactness gives a finite subcover. Its largest index
works throughout the box and therefore on that grid.

[Error bound](lean/ReasonProblem/FiniteRecord/Box.lean), `Form.error` ·
[Both directions](lean/ReasonProblem/FiniteRecord/Mesh.lean), `grid_iff` ·
[The isolating conditions](lean/ReasonProblem/FiniteRecord/Signs.lean),
`Fixes.sign`

### 4.4 The resulting finite calculation

First use §3 to test for zero. If the value is nonzero, try the grids in order,
testing both $F$ and $-F$ as the first form on the list. Exactly one sign can
succeed, and §4.3 proves that it eventually does.

This finishes the proof of Theorem 1. The fixed data consist of rational
conditions, the rational table of §3 and an integer bound $K$. The check on each
grid and the search for a passing grid have been verified as ordinary
computations. The program never has to solve a problem about arbitrary real
numbers as one of its instructions.

[Finite enumeration](lean/ReasonProblem/FiniteRecord/Enumeration.lean) ·
[Rational operations](lean/ReasonProblem/FiniteRecord/Rational.lean) ·
[Computable grid test](lean/ReasonProblem/FiniteRecord/Search.lean),
`Presented.check` ·
[Terminating search](lean/ReasonProblem/FiniteRecord/Signs.lean),
`Fixes.effective` ·
[Return to lawful answers](lean/ReasonProblem/FiniteRecord/Preserve.lean),
`completion`

## 5. What if the next question depends on the answer?

### 5.1 Which instructions count?

Use an ordinary numerical input. It can equally be supplied by a Collection
numeral under the [established correspondence](mathematics_from_creation.md). A
program has a state with a finite encoding. It may return yes, return no, or ask
a permitted question and continue from a state determined by the answer. We
require computable instructions for

- obtaining the initial state from the input,
- testing for either kind of halt,
- giving the contributions in the question, and
- updating the state in each of the three possible cases, including a tie.

This defines the programs compared here. The state size, the number of questions
and the work between questions need have no common bound. Each instruction must
finish. A rule in a proof that assigns the next question by consulting an
arbitrary infinite predicate need not be a program.

### 5.2 A consequence for the same task on every completion

**Theorem 2.** Fix a consistent finite record. A predicate of the numerical
input can be decided by a program of §5.1, correctly on every completion of that
record, if and only if it is ordinarily computable.

_Proof._ In the surrounding proof take the completion of Theorem 1. Simulate the
program on it. Whenever the program asks a question, calculate both directions
of weak preference. The updated state is exactly the one in the original run. By
induction this holds through any specified finite number of questions.

Searching over these finite simulations recognizes an eventual yes. A second
search recognizes an eventual no. If the program decides the same predicate on
every completion, then on this one the two searches recognize the predicate and
its negation. Running them together decides the predicate.

Conversely, the halt instruction may compute an ordinary decidable predicate and
return its answer. No information from the record is needed. $\square$

For instance, asking whether the $n$th reply of a particular supplied system is
yes can depend on that system. This is a different task. Theorem 2 applies when
the required answer is fixed by $n$ and the record alone.

[Program and simulation](lean/ReasonProblem/FiniteRecord/Programs.lean),
`Program`, `execution` and `Program.enumerable` ·
[Equivalence](lean/ReasonProblem/FiniteRecord/Limits.lean), `exactly`

### 5.3 Where the ordinary calculation can run

We can also implement the reverse direction with the finite instructions of
[Finite Evidence and Computation](../computation/finite_evidence_and_computation.md).
With three distinct individuals, one fixed table suffices for all the computable
predicates above. For each predicate take a certificate description of the graph
of its zero-or-one answer. Supply that description and the numeral input to the
table. The execution finishes. Its output represents precisely that answer on
every lawful system on the stock.

The proof quantifies over all programs and systems. The table execution on a
particular input is finite. This comparison makes no claim about preserving
running time or about other ways of changing a universe while computing.

[Lean proof](lean/ReasonProblem/FiniteRecord/Table.lean), `table` ·
[Verified table](../computation/lean/ReasonProblem/Translation/Single.lean),
`single`

## 6. A possible truth predicate

### 6.1 No finite record suffices

Take the actual numerical spellings of closed arithmetic sentences in
[Truth and Proof](truth_and_proof.md). Require a program to return yes on each
true sentence and never to return yes on a false one. It may run forever on
false sentences. We impose no requirement on other inputs.

**Theorem 3.** For each consistent finite record, one completion defeats all
such programs. This holds for both readings of arithmetic used in
[A Question About Truth](a_question_about_truth.md).

_Proof._ Use the completion of Theorem 1. By §5.2, the inputs on which any one
program eventually returns yes form a computably enumerable predicate. The
[occurrence theorem](lean/ReasonProblem/Translation/Occurrence.lean) gives a
search in our arithmetic for exactly that predicate. Its agreement on the
sentence codes alone contradicts the diagonal argument of
[Truth and Proof](truth_and_proof.md). For the translated reading, use the
[translated diagonal](lean/ReasonProblem/Proofs/Negative.lean) and the
interpretation of the same search in ordinary classical reasoning. $\square$

[Lean proof](lean/ReasonProblem/FiniteRecord/Limits.lean), `beyond_search` and
`no_record`

### 6.2 The specific reader on three individuals

The finite construction in
[What Can Three Individuals Say About Infinity?](possible_answers.md) keeps two
expressions, makes two adaptive choices per wrapper of the input numeral and
asks one last question. On the completion of Theorem 1 we can simulate those
very instructions. Store the contributions of both endpoints as fractions.
Pairing averages them. The computed answers determine the same two choices, so
the next stored fractions are exactly the contributions of the next expressions.
Induction on the supplied numeral proves agreement including the final answer.

Now return to reasoning over all systems. For **every** lawful system and
**every** finite list of observations of it, there is a possibility agreeing on
those observations whose entire sequence of reader replies is computable. Take
the observations as the record in Theorem 1. It follows that no uncomputable
sequence can be forced by finite observations.

In particular, a system giving every arithmetic truth exists, and no finite
observation of **any** such system can establish that fact about it. This
extends the
[earlier argument for a specified family](possible_answers.md#62-a-limit-on-finite-tests).

[Simulation of the reader](lean/ReasonProblem/FiniteRecord/Walking.lean),
`simulate` and `actual_reader` ·
[All systems](lean/ReasonProblem/FiniteRecord/Observation.lean), `different`,
`any_record` and `possible_but_unforced` ·
[Project and dependency checks](lean/README.md#what-can-a-finite-record-force)
