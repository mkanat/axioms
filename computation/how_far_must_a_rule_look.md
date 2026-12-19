# How Far Must a Rule Look?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Ask for entry 0. Use the answer as the position of the next entry. Return that
entry. If the replies can be any numerals, no fixed number of initial entries
suffices. If the replies are 0 or 1, the first two entries suffice. Can we do
this analysis for an arbitrary written rule?

For every program in the arithmetic paper's language, we construct a program
giving a sufficient length on each input. For binary replies we can compute the
**shortest** length sufficient on all inputs, the exact range of answers and an
input attaining the maximum. These results are uniform in a further numerical
parameter. Access to a program's answers alone does not suffice to compute such
a uniform length in this language.

We apply the construction to a fragment of second-order arithmetic. It allows
arbitrary finite alternation of predicate quantifiers, with bounds on the number
quantifiers. All binary patterns, all programmed predicates and the finite
selections of
[Which Finite Selections Can We Make?](../math/finite_membership.md) give
exactly the same answers. Every formula in the fragment supplies a program for
the predicate it defines. One unbounded number quantifier can break the
agreement.

A program in a construction sees only finitely many replies. Our proof may
consider every way the replies could continue forever. In Section 5 that
distinction lets us answer a question about all binary patterns by a finite
calculation.

## 1. What is a rule?

We use [the arithmetic paper](../math/arithmetic_proofs.md)'s programs
throughout. A numeral is B or a Collection formed by pairing A with a previous
expression. The individuals A and B must be present and distinct. The previous
expression is part of the writing. The construction uses the current
participants alone. We write $Sx$ for the next expression, and $1=S0$.

A program can use a given entry, combine replies, branch on an answer, retain a
finite body with its supplied entries, fill a blank, start at 0, form the next
numeral and repeat an instruction as directed by a numeral. It can work with a
rule as an input. To use that input it supplies an argument and takes the reply.
To analyze the _writing_ of a rule we instead have its finite instructions
available.

We use a rule in two different ways.

1. In a construction we turn written instructions into written instructions.
   [Execution](../math/lean/ReasonProblem/Logic/Execution.lean), `run` and
   `correct`, establishes that running them on supplied data finishes and gives
   exactly the stated value. A rule supplied as data is a written body with
   retained entries.
2. For comparison we prove implications about replies, even if we say only which
   reply would be given to each argument. This proves independence from
   uninspected replies. It gives the Observer no source for arbitrary answers.

The results concern the finite instruction language
[Code](../math/lean/ReasonProblem/Logic/Program.lean). In particular, repetition
has an expressed count.
[Computing with Three Individuals](reading_and_writing_collections.md) also
studies programs with an open-ended stopping condition. The transformations in
this paper do not accept that general class as input.

### 1.1 What do we mean by length?

Write $f(i)$ for the answer to an entry request. Say $f$ and $g$ agree through
length $k$ when they agree at every $i<k$. The comparison $i<k$ means that
adding a remainder to $Si$ gives $k$. It is already a
[finite test](../math/lean/ReasonProblem/Finite/Question.lean).

A reader $P$ takes a rule $f$ and returns a numeral. We will also allow a
numeral $n$ as a separate input. The length measures how much of the beginning
of the input fixes the result. Asking only for position 100 can require length
101 although it is one request.

## 2. How far did this program have to look?

**Theorem 1.** From $P$ construct another program $L_P$ such that

$$
\big(\forall i<L_P(n,f),\ f(i)=g(i)\big)
\quad\Longrightarrow\quad P(n,f)=P(n,g).
$$

No bound on the sizes of the replies is required.

_Construction._ Keep an auxiliary numeral. A call of the supplied rule at $i$
returns the answer together with $Si$. Ordinary starting instructions
contribute 0. For a sequence of instructions add the reported numerals. For a
branch add the report from deciding which branch to take and the report from the
chosen branch. For a repetition include the reports from obtaining the count,
the starting value and the steps. Keeping a body saves its transformed
instructions. The report from using it is returned at the call. The sum can
overestimate how much of the input mattered.

_Proof._ Compare the transformed computation with an ordinary one. Fix a
proposed length $k$. Require equal numerical data, matching sides of
alternatives and corresponding parts of pairs. For a retained rule the
requirement is an implication. On corresponding arguments, if the transformed
call reports at most $k$, its answer must correspond to the ordinary answer.
This defines correspondence by the form of the reply. The reply to a retained
rule may itself be another rule.

Induct over the instructions. If a sum of reports is at most $k$, each part is
at most $k$. This gives the intermediate correspondence in a sequence, the same
branch in an alternative and the same count in a repetition. In the last case
induction on the count gives correspondence of the successive results. At a call
use the requirement for the retained rule. At the instruction for keeping a
body, the induction hypothesis for the body gives just that requirement.

Take $k$ equal to the final report. The original input $f$ corresponds to its
reporting version, since each reply agrees with itself. So does $g$, since
$Si\le k$ implies agreement at $i$. Both ordinary results therefore equal the
same numeral. $\square$

See the [transformation](lean/ReasonProblem/Rules/Observe.lean), `trace`, the
[proof](lean/ReasonProblem/Rules/Local.lean), `tracks` and `fixed_run`, and the
[parameter version](lean/ReasonProblem/Rules/Uniform.lean), `depends`. The
theorem does not add a logging operation to the axioms. The transformed
instructions themselves calculate the extra numeral.

### 2.1 What if we want one length before seeing the input?

For $P(f)=f(f(0))$ and any proposed $k$, take both inputs to give $Sk$ through
position $k$. From position $Sk$ onwards let one give 0 and the other 1. They
agree through length $k$. Their outputs differ. Both are written programs. See
[Limit](lean/ReasonProblem/Rules/Limit.lean), `unbounded`.

## 3. What changes if every reply is 0 or 1?

**Theorem 2.** From $P$ construct a program $K_P$ taking just $n$. For every
binary $f$ and every $g$, agreement through length $K_P(n)$ implies
$P(n,f)=P(n,g)$.

### 3.1 A second transformation

We first bound the _output_ of an arbitrary program. With each kind of input
associate a kind of bound.

| Input                   | Bound                                                         |
| ----------------------- | ------------------------------------------------------------- |
| No information          | No information                                                |
| Numeral                 | An upper bound                                                |
| Two parts               | One bound for each part                                       |
| One of two alternatives | Bounds ready for both alternatives                            |
| A rule                  | A rule taking a bound on the argument to a bound on the reply |

The requirement at a rule applies for every argument satisfying the given bound.
Combine bounds by taking the larger numeral, doing this on both parts for a
pair, and combining the two replies at the same argument for a rule. Either
original bound suffices to meet the combined one. All of this is by repetition
of instructions over the finite description of the kinds involved.

Translate each instruction to one acting on bounds. At an alternative allow both
branches. At a repetition with count bounded by $m$, start with a bound on the
initial value. At step $i$ calculate a bound on the next value from $i$ and the
bound so far. Combine the new bound with the old. By induction this covers every
stopping point up to $Si$. Thus $m$ steps suffice altogether. This proof
requires no monotonicity of the supplied rule.

The remaining instructions preserve bounds immediately. In particular keeping a
body gives the required bound on its reply by the property already proved for
that body. This proves the general bounding theorem
[Bounds](lean/ReasonProblem/Rules/Bounds.lean), `works`.

### 3.2 Applying the transformation to the first proof

Every binary rule has the same bound, the rule returning 1 whatever bound is
given for its argument. Apply Section 3.1 to $L_P$ with this bound and $n$
itself as bound on the separate numeral. Its result $K_P(n)$ bounds $L_P(n,f)$
for every binary $f$. Theorem 1 proves Theorem 2. See
[Uniform](lean/ReasonProblem/Rules/Uniform.lean), `modulus` and `uniform`.

This order of argument matters. Finishing on every supplied input by itself
supplies no uniform bound on the run. The two transformations use the particular
instructions allowed here.

## 4. Which results are possible?

Write $R_a$ for the rule giving 1 at members of the finite selection $a$ and 0
elsewhere. Write $I(k)$ for the selection of every position below $k$. Both
constructions are [finite](../math/finite_membership.md). For $k=K_P(n)$, run
$P$ on each $R_a$ with $a\le I(k)$.

**Theorem 3.** The answers on this finite list are exactly the answers on all
binary rules. We can give a name for the selection of all answers, a written
rule attaining the largest answer and the least length sufficient to determine
the answer. All three are obtained by programs constructed from $P$, with $n$ as
their input.

_Proof._ Given any binary replies, record the yes answers below $k$. The
resulting $a$ is a subselection of $I(k)$ and so $a\le I(k)$ by
[the subselection bound](../math/finite_membership.md#31-how-do-we-know-the-last-bound).
By Theorem 2, $R_a$ gives the same answer as the given replies. Conversely every
row tested is itself a binary program.

Take the image of the list under $P$ for the selection of answers. To maximize,
start with row 0. At each step retain whichever of the previous winner and the
new candidate gives the larger answer. This works even at $k=0$.

For each $j$ from 0 through $k$, compare all pairs of listed rows that agree
through length $j$. Require equal results on each pair. If the test fails the
two rows witness failure. If it succeeds, replace any two agreeing inputs by
their rows of length $k$. The rows still agree through length $j$, and neither
answer changes. The test succeeds at $k$, so take the earliest success.
$\square$

Thus the least length is independent of whether we allow all binary patterns in
the proof or just written programs. [Range](lean/ReasonProblem/Rules/Range.lean)
checks `range_iff`, `written_range` and `achieved`.
[Least](lean/ReasonProblem/Rules/Least.lean) checks the criterion `exact_bound`,
the program `leastProgram` and the execution theorem `exact_run`.

For the opening example the bound from addition is $1+2=3$. On binary input the
only relevant entries are 0 and 1.

| Entry 0 | Entry 1 | Result |
| ------- | ------- | ------ |
| 0       | 0       | 0      |
| 0       | 1       | 0      |
| 1       | 0       | 0      |
| 1       | 1       | 1      |

The last two rows prove length 1 insufficient. The
[execution tests](../math/lean/ProblemAudit.lean) check the bound 3, exact
length 2, both possible answers and the maximizing input. Exhaustive comparison
need not be efficient.

### 4.1 Could a program simply ask the reader for answers?

**Theorem 4.** No program in this language, given a reader solely as a rule to
call, returns a sufficient uniform length for every reader, even if we promise
that the reader returns 0 or 1 on every argument.

_Proof._ Suppose such a program exists. Give its bound transformation the rule
always bounding the reader's result by 1. This gives a fixed bound $k$ on the
proposed length. Now take the reader which asks for entry $k$ and returns 0 if
the reply is 0 and 1 otherwise. Compare the all-zero input with the rule that
changes from 0 to 1 at $k$. They agree through length $k$. Both are programs.
Any sufficient length for this reader must exceed $k$. $\square$

See [Limit](lean/ReasonProblem/Rules/Limit.lean), `from_writing` and
`no_modulus_reader`. The positive construction inspects the reader's
instructions. The negative result uses the bounding theorem for this specific
language. It is no prohibition on other possible languages.

## 5. Can we ask about every predicate?

Say a predicate gives a numerical reply of 1 for yes and 0 for no. Allow two
kinds of variable, numerals and predicates. We first describe a conventional
language precisely.

- Numeral expressions have variables, 0, successor, addition and multiplication.
- Ask equality of numeral expressions and whether a predicate holds at an
  expression.
- Use negation, conjunction, disjunction and implication.
- Quantify some or every numeral below an expression in the earlier variables.
- Quantify some or every predicate, with no bound on the positions where its
  answers might be yes.

The last two kinds of quantifier can occur in either order and can be nested to
any finite depth. There is no primitive test for equality of two entire
predicates. We can ask whether they agree below a supplied bound.

**Theorem 5.** For every formula in this language we can construct a program for
its answer. When the free inputs agree, all the following interpretations of the
predicate quantifiers give that same answer.

1. Quantify just over the rules $R_a$.
2. Quantify over all binary rules given by programs.
3. Quantify over every possible binary pattern in the surrounding proof.

In fact any range containing the finite rows works. In the conventional
interpretation, the third case gives unrestricted quantification over sets of
natural numbers.

### 5.1 Storing the arguments

A numerical parameter can carry multiple entries. Use the
[ordered pair](../math/finite_membership.md#4-can-one-selection-describe-a-relation)
for the old entries and the new one. Searching below the name for each
coordinate recovers both. For predicate entries we need only the rules for
finding earlier answers. Write $f$ for the rule answering the previous requests
and $g$ for the new one.

$$
H(f,g)(i+i)=f(i),\qquad H(f,g)(S(i+i))=g(i).
$$

The halving program gives the two cases and the argument. Older positions are
doubled. The new positions are the doubles followed by one step. Every old
answer is recoverable. When a program asks for one of the new answers at a
position below $k$, the argument sent to $g$ is itself below $k$.

[Arguments](lean/ReasonProblem/Rules/Arguments.lean) proves the lookup and
extension laws. [TwoSorts](lean/ReasonProblem/Rules/TwoSorts.lean),
`same_meaning`, translates formulas under arbitrary assignments represented by
the given slots. The single numeral and single predicate parameters suffice for
closed questions and for definitions in one numeral with one predicate
parameter. Further parameters can be passed by the same extension rules.

### 5.2 Removing a predicate quantifier

Here is the finite calculation promised by Theorem 5. The proof that it suffices
may consider an arbitrary sequence of replies, even one that no program
supplies.

We prove the result for a slightly larger language. At a basic question allow
_any_ written program on the numerical parameter and the binary reply rule.
Count result 1 as yes. Likewise allow a program to give the bound for a number
quantifier.

_Proof of Theorem 5._ Work from the innermost question outwards. Directly
combine the programs at logical connectives. A numerical bound already has a
program, so use the
[finite search for selections](../math/finite_membership.md).

Suppose the program for the inner question is $P$ and the next quantifier asks
about $g$. Hold $n$ and $f$ fixed. Compute $k=K_P(n)$. For each $a\le I(k)$ ask
$P$ with $H(f,R_a)$ as the binary input. Given any $g$, replace its first $k$
replies by their finite row, continued by zeros. Section 5.1 ensures agreement
through length $k$ on the combined input. By Theorem 2 the answer is unchanged.
Conversely, every trial uses an allowed $g$ in each interpretation. Existence
and universality on the proposed range are therefore exactly existence and
universality on our list. This gives another program of the same kind as $P$, so
we can repeat the argument at the next quantifier. $\square$

When existence holds, the search also returns a successful row. See
[Weave](lean/ReasonProblem/Rules/Weave.lean), `finite_witness`, and
[Quantify](lean/ReasonProblem/Rules/Quantify.lean), `solve_ok`, `same_truth`,
`decides` and `gives_row`.

For example, for every $X$ there is a $Y$ disagreeing with $X$ at every position
below $n$. Complement the answers at those positions, then say no. We check this
example for every $n$ in [Evidence](lean/ReasonProblem/Rules/Evidence.lean),
`contrary_finite`.

### 5.3 How do we check the answer?

A record of a run consists of instructions with their supplied entries, chosen
branches, repeated steps and replies. For a given formula and supplied inputs,
the existence of a run answering 1 is equivalent to the formula. The existence
of a run answering 0 is equivalent to its negation. This follows from the
correctness of every run, existence of a run and the fact that the decision
program returns 0 or 1. [Evidence](lean/ReasonProblem/Rules/Evidence.lean)
checks `positive` and `negative`. This is a proof criterion for instances. A
universal claim about all numeral inputs still needs a general argument.

For the ordinary comparison send a numeral to its conventional number and a
binary rule to the set of positions where it says yes. Every ordinary set has
such a pattern when we allow classical logic in that comparison. Induction over
the two sorts of binder proves the agreement for every formula.
[Comparison](lean/ReasonProblem/Rules/Comparison.lean), `comparison` and
`full_answer`, carries out that separate argument. We do not need an arbitrary
set, a decision for membership in one, or classical choice in the compiler.

### 5.4 Do we get comprehension?

Let $\varphi(n,X)$ be any formula of Section 5. Given a program for $X$, use
Theorem 5 with $n$ left open. This is one program for a predicate $Y$ such that,
for every $n$,

$$
Y(n)=1\quad\Longleftrightarrow\quad\varphi(n,X).
$$

This is comprehension for the specified fragment in the interpretation by
programmed predicates. It includes formulas with predicate quantifiers. The
answers are unique at every argument. We have no need for unique _writing_ of
the program. See [TwoSorts](lean/ReasonProblem/Rules/TwoSorts.lean),
`comprehension`, `uniqueness` and `closed_under_definitions`.

The interpretation by finite rows alone need not contain this $Y$. Even the
formula $n=n$ requires a yes everywhere. To state that one predicate answers
correctly at _every_ numeral requires the very unbounded number quantifier
missing from Section 5. Thus the agreement theorem and the closure result say
different things.

## 6. What breaks at an unbounded number quantifier?

Consider these questions.

1. Is there an $X$ such that for every $i$, $X(i)=1$?
2. Given $X$, is there an $i$ with $X(i)=1$?

For the first question the constant program works, while every finite row fails.
The second question has no deciding program in this language, even for the very
limited choice of the all-zero program and the programs that switch to 1 at a
chosen position and stay there.

_Proof._ Run the program of Theorem 1 on the all-zero input to get its reported
length $k$. Switch to 1 at position $k$. The result cannot change. The correct
answer must change. $\square$

See [Quantify](lean/ReasonProblem/Rules/Quantify.lean), `missing` and
`unbounded_exists`. [Uniform](lean/ReasonProblem/Rules/Uniform.lean), `missed`
and `agrees_on_run`, actually produce the second input from the proposed reader.
The argument concerns access by asking for entries. It says nothing about what
one could read from a supplied declaration of a switch position.

## 7. Scope and comparison

The two program transformations use only the finite instructions of the
arithmetic paper. The proofs use the underlying verification language, including
induction over those instructions. The
[dependency check](../math/lean/ProblemAudit.lean) rejects axioms and transitive
references to Lean natural numbers in the transformations, their proofs, the
two-sorted language and the decision procedure. The comparison with ordinary
sets is separate. The results do not derive the verifying language from the
space axioms.

There is prior work on continuity for Gödel's system T, a language with
numerical recursion at finite types. [Xu](https://lmcs.episciences.org/6130/pdf)
derives moduli by translating terms and proving properties of the translation.
His [formal development](https://cj-xu.github.io/agda/ModTrans/index.html) also
treats majorization and uniform continuity.
[Xu and Escardó](https://cj-xu.github.io/papers/xu-escardo-model-uc.pdf) give a
constructive model in which one can compute uniform moduli on binary inputs. A
model containing a functional that computes moduli and a language in which such
a functional can be written are separate questions. We prove the results for the
specific instruction grammar and runs used here. We make no priority claim for
the continuity methods.

[What Changes at Infinity?](../math/what_changes_at_infinity.md) considered the
effect of allowing all coherent patterns, and the possibility that a restricted
range might satisfy the very same sentences. Here the finite rows work for an
explicit fragment. There is an algorithm for finding the rows needed, and a
particular missing quantifier already changes the result. Theorem 5 is an
interpretation and decision theorem for this fragment. It makes no claim of
eliminating the quantifiers of full second-order arithmetic.

[Lean verification and dependency audit](lean/README.md#how-far-must-a-rule-look)
