# When Can the Observer Find the Evidence?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

A trial succeeds after exactly four failures. Those five answers settle every
question about the number of failures. Does that give the Observer a procedure
for **answering** such a question?

For the trials of
[What Changes at Infinity?](../math/what_changes_at_infinity.md), a program can
recognize a property of the number of failures exactly when the ordinary
numerical property is computably enumerable. It can decide the property exactly
when the property is computable. This holds even if the program may ask any
other permissible Similarity questions it likes.

We give an exact criterion for search on the original input. We then ask when
the mere existence of finite evidence guarantees a program, for every property
of the input. For positive evidence alone this happens exactly on finite
families of possible systems. For evidence on both sides the criterion is the
uniform bound on terminating strategies in
[When Is Search Bounded?](../math/when_is_search_bounded.md). Some infinite
families pass this second test.

_Construction and proof._ The trials in §1, the control and question
instructions in §2 and the searches in §§3 and 6 use finite reasoning on each
completed run. The proofs of correctness and the comparison with ordinary
computability range over all possible inputs and finite descriptions. Sections
4–5 use infinite reasoning throughout. A choice made there in the proof gives
the Observer no instruction for making that choice.

## 1. Evidence for an answer

Take three existing individuals $A,B,X$ with $A$ strictly favoring $X$ over $B$.
Start with $A$. Form a Collection of the current participant and $B$. Ask
whether $A$ strictly favors $X$ over that Collection. On failure, including a
tie, make the Collection current and repeat. Stability guarantees success. Write
$N$ for the number of failures.

Suppose $N=4$. Every lawful system agreeing on the first five trials gives the
same answer to “Is $N$ even?” It also gives the same answer to “Does the program
numbered $N$ eventually halt on zero?” Fix the numbering in advance. In both
examples agreement on those trials fixes $N$. The second question can still be
much harder for a single procedure required to work for all $N$.

### 1.1 What the Observer receives

Fix any finite stock of labels. A system supplies lawful answers on those
individuals and their finite Collections. Write $C$ for the family of allowed
systems. We may know, for instance, that the input satisfies the preference
above. A program need never test membership in $C$. All its access to the
supplied system is by permissible questions. It cannot change the input.

A property $P$ has **positive evidence** on $C$ if for every $s$ in $C$ with
$P(s)$ there is a finite list of questions such that

$$
 t\in C\ \text{and}\ t\text{ agrees with }s\text{ on that list}
 \quad\Longrightarrow\quad P(t).
$$

It has **evidence on both sides** if this also holds for its denial. The proof
can choose a different list for every $s$. There is no requirement yet that it
be possible to produce the list from the answers received so far.

To **recognize** a property the program must return yes in finite time exactly
on the positive inputs. It may run forever or return no on the others. To
**decide** the property it must return the correct answer in finite time on
every allowed input. In either case each completed run supplies evidence for the
answer it certifies. Agreement on its questions reproduces the run.

[Evidence on a family](lean/ReasonProblem/Recognition/Families.lean), `Positive`
and `TwoSided` ·
[Replaying a run](lean/ReasonProblem/Recognition/Requests.lean), `positive`

### 1.2 Which table is supplied?

[What Can One System Describe?](../math/what_one_system_can_describe.md) puts
both the input replies and a fixed table of information about the property into
the system supplied to the Observer. In that representation positive evidence
suffices for recognition. The proof can choose the entire table at once.

Here we keep the original individuals and their original answers. All
information specific to the procedure must fit into its finite instructions. The
distinction will matter even for one question about the three individuals above.

## 2. Finite instructions on this input

### 2.1 Programs

Use the comparison programs of
[What Can a Finite Record Force?, §5](../math/finite_records.md#5-what-if-the-next-question-depends-on-the-answer).
We allow a numerical request $n$ as well as the system $s$. A program can ignore
$n$. The initial state is calculated from $n$. From a state, return yes, return
no, or give a permissible question and the next state for each of its three
answers. States have finite numerical encodings. Each of these calculations is
required to be total and computable.

A question names the subject and both alternatives by their contributions from
the individuals. Each contribution is an exact rational. The numerator and
denominator must be computable from the state. The legality conditions are those
of the space paper, including Participation. The three answers are the two
possible strict preferences and a tie. Recording both weak directions records
the result of **one** Similarity question.

This definition permits ordinary computation in specifying a program. We next
verify what it takes to carry out those instructions with Collections.

[Program](../math/lean/ReasonProblem/FiniteRecord/Programs.lean), `Program` ·
[Recognition and decision](lean/ReasonProblem/Recognition/Lists.lean),
`Recognized` and `Decided`

### 2.2 From contributions to actual Collections

Number the existing labels once. Use a finite list of instructions of two kinds.
A label puts that individual on a stack. A grouping instruction takes the top
two entries. If their contributions agree, keep one. Otherwise put their
Collection on the stack. At the end take the top entry. Use one fixed existing
label for any missing entry so that even a malformed candidate has a meaning.

For instance, the list $B,A,\text{group},A,\text{group}$ gives $(A,(A,B))$. Its
contributions are three quarters from $A$ and one quarter from $B$.

We can try a list using only rational arithmetic. Give each label its unit
contribution and average on grouping. Equality of the two lists of contributions
is decidable by finite arithmetic. It is exactly agreement by
[Regrouping](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Regrouping.lean).
Averaging equal lists preserves their value. Thus the calculation agrees at
every step with the instruction that reuses one participant in that case.

Every valid participant has a legal description by the space result
`valid_iff_legal`. For an individual write its label. For a Collection write the
description of the second participant, then the first, then a grouping
instruction. Induction gives the original participant above any initial stack.
Consequently the following search always terminates for the contributions of a
participant in a permissible question.

1. Enumerate finite instruction lists and compute the contributions of each.
2. Stop on exact agreement with the required contributions.
3. Carry out that list, reusing an entry whenever grouping would repeat a
   participant.

The numerical search needs no answers about the arrangement. Its implementation
can still use comparisons to read its working memory. Apply the search to all
three participants. Their contributions have been preserved, so the resulting
question is permissible. Conversely, from computably given lists we can
calculate the contributions. Thus specifying a permissible question either way
gives the same programs for our purposes.

[Legality and coverage](lean/ReasonProblem/Recognition/Descriptions.lean),
`written` and `complete` ·
[Finite arithmetic](lean/ReasonProblem/Recognition/Arithmetic.lean), `shares_ok`
and `represents` ·
[Both directions](lean/ReasonProblem/Recognition/Recover.lean), `can_compare`,
`recover`, `questions` and `askable`

### 2.3 Executing the control

**Theorem 1.** One fixed finite control table suffices for all these programs on
stocks with three distinct individuals. It calculates the instructions. The
Observer performs each indicated comparison on the original system. The
resulting procedure returns an answer exactly when the program returns that
answer.

_Proof._ Use the [verified device](lean/ReasonProblem/Translation/Single.lean)
of [Finite Evidence and Computation](finite_evidence_and_computation.md). Fix
three distinct individuals on this stock to use for its work. Two finite
descriptions suffice as parameters. The first calculates the encoded initial
state. The second calculates, from an encoded state, a halt indication with an
answer or three finite lists from §2.2 with three continuation addresses. Each
address is the encoding of the corresponding next state.

The description for each calculation exists by the earlier certificate theorem
for computable functions. Decode the input, compute the value and encode the
output. A spare input code may return zero. The device theorem guarantees
termination and the specified output on every actual state, independently of the
arrangement of the three individuals.

For a comparison form the indicated participants. The answer determines which
address to supply to the device next. Induction on a finished program run gives
an execution with that result. Conversely, each device output on a reached state
specifies the calculated instruction uniquely. The three lists determine the
same question, and its actual answer selects the same next state. Induction on a
finished execution gives the program run. $\square$

The control table has fixed finite instructions. It contains no prepared answers
about the property. The theorem includes the work of producing each instruction
as a terminating calculation. It gives no bound on the cost of that calculation
or of the search through descriptions.

[Computing an instruction](lean/ReasonProblem/Recognition/Control.lean), `makes`
· [Device invocation](lean/ReasonProblem/Recognition/Calculate.lean),
`calculate` · [Execution](lean/ReasonProblem/Recognition/Replay.lean), `Runs`,
`forward` and `backward` ·
[One table for all programs](lean/ReasonProblem/Recognition/Device.lean),
`table`

## 3. An exact criterion for search

### 3.1 A list of tests

Assume there is a permissible question on the stock. This is equivalent to
having at least three distinct labels. Keep one such question available for
unused entries.

For a request $n$, consider rows numbered $0,1,2,\ldots$. A row may be disabled.
Otherwise it consists of finitely many questions. Each position specifies which
answers are acceptable. A row **passes** if it is enabled and the actual answer
at every position is acceptable. An enabled empty row passes.

Call the list **computably specified** if finite calculations give, uniformly
from the indices,

- whether the row is enabled and how wide it is,
- the permissible question for each position, and
- whether a proposed answer is acceptable there.

These calculations are total, using arbitrary legal fillers outside the width.
They receive the indices and, for the last test, the proposed answer. They do
not receive the system. In particular no step requires deciding whether some
lawful system would pass the row.

**Theorem 2.** A property $P(n,s)$ is recognizable on $C$ if and only if there
is a computably specified list with

$$
 \text{for every }n\text{ and every }s\in C,\qquad
 P(n,s)\quad\Longleftrightarrow\quad
 \text{some row for }n\text{ passes on }s.
$$

It is decidable if and only if there are such lists for the property and for its
denial.

[Definitions](lean/ReasonProblem/Recognition/Lists.lean), `Written` and `Listed`
· [Equivalences](lean/ReasonProblem/Recognition/Exact.lean), `recognition`,
`decision` and `either_side`

### 3.2 From the list to instructions

Try rows in order. On the first unacceptable answer start the next row. On
reaching the end of an enabled row, return yes. In the convention of §2.1 each
transition to another state asks a question. To pass over a disabled row, ask
its filler question and ignore the answer.

Only the request, row and current position are needed between questions. All
earlier positions of the current row have passed. This holds initially and is
preserved by every transition. So a yes certifies a passing row. Conversely, if
row $k$ passes, each earlier row takes only finitely many steps. We return yes
at or before row $k$.

For decision, interleave the two lists so that every row of each occurs at a
finite position. Return the answer belonging to the first passing row. Exactly
one list has a passing row on each allowed input. All these instructions can use
the device of §2.3.

[Instructions](lean/ReasonProblem/Recognition/Scan.lean), `Written.program` ·
[Termination and correctness](lean/ReasonProblem/Recognition/Visits.lean),
`terminates` and `correct` ·
[Combining lists](lean/ReasonProblem/Recognition/Together.lean), `merged` and
`one_row` · [Realization](lean/ReasonProblem/Recognition/Device.lean), `search`

### 3.3 From a program to the list

Fix the desired output. For each request enumerate all lengths and all proposed
strings of replies of that length. Simulate the program with those replies. Each
step calculates a question before using its proposed answer. After a halt, keep
the state and use the filler question. Enable the row exactly when the state at
the end indicates the desired output.

Put the calculated questions in the row and accept just the proposed reply at
each position. If the row passes, induction on positions shows agreement with
the actual run up to the halt. Conversely, for any finished run the exact
sequence of answers it received occurs in the enumeration and passes. An
inconsistent proposal, for instance one that answers a repeated question in two
different ways, can never pass. This proves both necessities. $\square$

The enumeration is used to prove equivalence. Running it in place of the
original adaptive program can make the search much more expensive.

[Covering all finite proposals](lean/ReasonProblem/Recognition/Guess.lean),
`proposals` · [Actual replies](lean/ReasonProblem/Recognition/Play.lean),
`real_step` ·
[Both directions](lean/ReasonProblem/Recognition/Transcripts.lean), `specified`
and `transcript`

## 4. When does finite evidence alone suffice?

For the rest of this section use infinite reasoning in the proof. Fix $C$ again
and consider **one property of the system at a time**, with no varying numerical
request. We ask for the existence of a program for each property. The property
itself can be any predicate in the surrounding proof.

**Theorem 3.** On every family $C$ of systems on fixed finite labels,

1. Every property with positive evidence is recognizable if and only if $C$ is
   finite.
2. Every property with evidence on both sides is decidable if and only if each
   comparison strategy terminating throughout $C$ has a uniform bound on its
   number of questions there.

The bound in part 2 may depend on the strategy. The criterion considers even
strategies specified using infinite reasoning in the proof. When either
criterion fails, some property of the stated kind has **neither** side
recognizable.

[Full statements](lean/ReasonProblem/Recognition/Boundary.lean),
`recognition_boundary`, `decision_boundary` and `by_cover`

### 4.1 Why a finite selection suffices

In a finite family every system can be isolated by asking one distinguishing
question for each of the other systems. There are finitely many resulting
records. Give the program the records and the required answers. This works even
for a property with no description supplied in advance.

For part 2 use the finite cover theorem of
[When Is Search Bounded?](../math/when_is_search_bounded.md). Under the stated
bound, any cover of $C$ by conditions having positive evidence on the full
domain admits a finite subcover.

At each allowed system choose a finite record settling the answer there.
Agreement with that record has positive evidence on the full domain, regardless
of which systems are in $C$. These conditions cover $C$. Take a finite subcover.
Each chosen record is just one row of §3, with its prescribed replies as finite
constants. Put the records for yes in one list and those for no in the other.
Theorem 2 gives a decision.

If there is no permissible question, there can be at most one system, since the
answer relation has no entries outside the permitted domain. For any single
property a constant answer suffices. This also deals with an empty family.

[Finite records as rows](lean/ReasonProblem/Recognition/Cylinders.lean),
`test_ok` and `test_correct` ·
[Finite unions](lean/ReasonProblem/Recognition/Unions.lean), `finite_or` ·
[Selecting the records](lean/ReasonProblem/Recognition/Families.lean),
`bounded_decides` and `finite_decides`

### 4.2 How to defeat every program

Suppose we have a sequence of mutually disjoint regions, each containing an
allowed system. Choose one such system $s_i$ in each region $D_i$.

There are only countably many computably specified lists. Each calculation has a
finite code. A question has three participants with finitely many contributions
each, and numerator and denominator calculations suffice to specify them.
Countability allows an enumeration of the lists **in the proof**. We need no
procedure for determining which codes give total calculations.

List each specification with each of two instructions, to agree or to disagree.
At position $i$ consider whether any row of the indicated list passes on $s_i$,
at request zero. Include the entire region $D_i$ in our property according to
the instruction. For agreement include it exactly on success. For disagreement
include it exactly on failure. Exclude everything outside all the regions.

Every proposed list disagrees with the property at its disagreement position and
with the denial at its agreement position. By Theorem 2 neither side is
recognizable. If each region has positive evidence, the property also has
positive evidence. A record confirming membership in any included region
suffices.

[Counting the specifications](lean/ReasonProblem/Recognition/Countable.lean),
`books` · [Choosing the property](lean/ReasonProblem/Recognition/Diagonal.lean),
`diagonal` and `marks_open`

### 4.3 The two sources of regions

Suppose first that $C$ is infinite. Separate two of its systems by a question.
Split according to whether the reply agrees with the first system. Both pieces
meet $C$ and at least one meets it infinitely often. Retain such a piece and set
the other aside as $D_0$. Repeat within the retained piece. The pieces set aside
are disjoint, and each is specified by finitely many answer tests. Section 4.2
gives the obstruction in part 1.

For part 2 suppose a strategy terminates throughout $C$ but has unbounded
lengths. Choose a strictly increasing sequence of attained lengths. Take as
$D_i$ the systems on which the strategy finishes at the $i$th chosen length.
Every finished run gives a finite record fixing its exact length. On $C$ such a
record exists even at a system whose length was never chosen. Thus the property
obtained in §4.2 has evidence on **both** sides. This proves the remaining
necessity. $\square$

[Splitting](lean/ReasonProblem/Recognition/Splitting.lean), `infinite_gap` ·
[Run lengths](lean/ReasonProblem/Recognition/Lengths.lean), `both_lengths` and
`unbounded_gap`

## 5. Consequences for possible systems

### 5.1 A criterion in terms of the space laws

By
[the uniform bound criterion](../math/when_is_search_bounded.md#52-a-bound-for-every-terminating-strategy)
the second condition of Theorem 3 amounts to two requirements.

- Every lawful system excluded from $C$ has a finite record excluding it.
- For each fixed starting question, the Stability search has a bound valid
  throughout $C$. Different questions can have different bounds.

Suppose $C$ consists of all completions of prescribed individual answers. Even
infinitely many answers may be prescribed in the proof. If at least two
different completions remain,
[When Two Completions Are Possible](../math/when_two_completions_are_possible.md)
gives a starting question with no such bound. Some property has finite evidence
on both sides yet admits no recognition on either side. If at most one
completion remains, a constant answer suffices for each property.

Contrast the particular family of systems $s_p$ in
[What Can Three Individuals Say About Infinity?](../math/possible_answers.md).
There is a different system for every binary sequence $p$. On that infinite
family every terminating strategy has a bound. So every property with evidence
on both sides has a decision program, even though positive evidence alone still
fails to guarantee a search. Requiring membership of this family is a stronger
restriction than prescribing just the answers its members share.

[Stability and prescriptions](lean/ReasonProblem/Recognition/Boundary.lean),
`by_stability`, `prescribed` and `gap` ·
[The infinite example](lean/ReasonProblem/Recognition/Examples.lean), `contrast`

### 5.2 A different program for every request

Theorem 3 concerns each property separately. On any nonempty family admitting a
question we can even choose properties $P_n$ that are each constant on the
family, with no program recognizing $P_n$ uniformly from $n$ and the system.

Take one allowed system. Use the argument of §4.2, this time testing list number
$i$ at request $i$ on that same system. Use the resulting answer for $P_i$ on
**every** allowed system. Each request separately takes just a constant program.
Any program for all requests would already fail on the chosen system, for at
least one request. The same construction defeats recognition of the denials.

[Lean proof](lean/ReasonProblem/Recognition/Requests.lean), `separately`

## 6. What can we ask about the number of failures?

Return to the trials of §1. For a fixed predicate $P$ of natural numbers the
required answer is $P(N)$. There is no varying numerical request. We give the
finite procedures and prove their limits by considering all possible inputs.

**Theorem 4.** The following criteria are exact.

| Requirement on the same task                          | Condition on $P$      |
| ----------------------------------------------------- | --------------------- |
| Evidence on both sides                                | Always                |
| Recognition by a program                              | Computably enumerable |
| Decision by a program                                 | Computable            |
| Decision with a uniform bound on Similarity questions | Eventually constant   |

### 6.1 The finite procedures

The trials up to and including success settle $N$. This proves the first row.

If $P$ is computably enumerable, there is a total finite check of two numbers
$i,k$ such that $P(i)$ holds exactly when some $k$ passes the check. For
example, use a bound on the steps of an accepting calculation as the certificate
$k$.

Use one row for each pair $i,k$. Enable it when the certificate checks. In that
row ask the first $i+1$ trial questions and require that just the last succeed.
The row passes exactly when the certificate checks and $N=i$. Theorem 2 supplies
the search. For a computable predicate do this for both sides.

[Evidence](lean/ReasonProblem/Recognition/Examples.lean), `all_counts` ·
[Checking certificates](lean/ReasonProblem/Recognition/Certificates.lean),
`certify` · [The rows](lean/ReasonProblem/Recognition/Sufficient.lean),
`trials_ok` and `right_count`

### 6.2 Why extra comparisons cannot help

For a lower bound use the lawful inputs of
[What Changes at Infinity?, §1.1](../math/what_changes_at_infinity.md#11-why-every-run-ends).
In the proof, for each $i$ draw

$$
 A=0,\qquad B=1,\qquad X=-\left(1-\frac34\,2^{-i}\right).
$$

This gives exactly $i$ failures. The Observer receives no drawing. In an
ordinary numerical simulation we can calculate **every** proposed answer on this
input from $i$ and the question. The contributions and the three marks are
rational, so exact distance comparison also detects a tie.

Take the rows given by Theorem 2 for any proposed recognition program. Testing
whether a particular row passes in this simulation is computable uniformly in
$i$ and the row number. Thus an ordinary numerical search recognizes $P(i)$. If
the proposed program decides the property, the two numerical searches decide
$P$. The final row of the table is
[the bounded comparison theorem](../math/what_changes_at_infinity.md#12-could-a-better-choice-of-questions-give-a-bound).
Its upper bound uses just finitely many fixed output labels and its lower bound
allows arbitrary adaptive comparisons. $\square$

[Exact simulation](lean/ReasonProblem/Recognition/Uniform.lean), `readings` ·
[Necessity](lean/ReasonProblem/Recognition/Necessary.lean), `simulate` and
`necessary` ·
[The two equivalences](lean/ReasonProblem/Recognition/Sufficient.lean),
`count_recognized` and `count_decided`

### 6.3 Four examples

Asking whether $N=0$ takes one trial. Parity has a deciding program with no
uniform bound. Asking whether program $N$ halts on zero has a recognition
program and no decision program, by the ordinary halting theorem. Asking for
arithmetic truth at code $N$ fails even recognition. For the last example use
the [written truth question](../math/a_question_about_truth.md) to fix a
predicate at all codes, including the unused ones. A recognition program would
give a computably enumerable predicate agreeing with arithmetic truth on every
genuine sentence, contrary to
[the earlier impossibility proof](../math/finite_records.md#61-no-finite-record-suffices).

In all four examples the same finite trial record settles the number of
failures. What changes is the existence of one finite procedure for producing
the required answer on every allowed input.

[Halting and truth](lean/ReasonProblem/Recognition/Examples.lean), `one_side`
and `no_search` ·
[Verification and scope](lean/README.md#when-can-the-observer-find-the-evidence)
