# Which Finite Selections Can We Make?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 16, 2026_

## Abstract

Give me the entries 0 and 2. Ask me to keep just the even entries. I can return
the original selection. Now ask me to keep 0 just in case some unspecified
statement is true. The input is smaller. What would give me the answer?

We derive finite membership directly on Collection numerals. A proof of halving
supplies the membership test. We construct the empty selection, pairing, union,
the selection of all subselections, relations and functions. Our compiler turns
questions with finite bounds into programs in the
[arithmetic paper's instruction language](arithmetic_proofs.md).

For any relation giving at least one possible answer at each member of a finite
domain, there exists one finite program giving good answers on that domain. This
requires no choice principle. A single program producing such tables for every
domain exists exactly when a single program solves the original relation.
Likewise, the right to select by _arbitrary_ statements, even in the sense of
existence alone, would give the law of excluded middle.

Sections 1–4 give finite constructions. The arguments justifying them cover all
Collection numerals. In Section 5 we also allow the proof to consider conditions
that can refer to infinitely many cases. Section 5.2 identifies exactly when a
single program can perform the selection.

## 1. What can a numeral tell us?

Start with distinct existing individuals A and B. Write 0 for B. Write $Sx$ for
the Collection $(\mathrm A,x)$. These instructions can be used at every step
because the second participant still contains a contribution from B. A numeral
is a finished description of this form. It can be written with A and B as roles.
They must be filled before its use.

We use the proofs of [legality and induction](why_induction_works.md) and
[arithmetic](lean/ReasonProblem/Logic/Arithmetic.lean). In particular $x\le y$
means there is a remainder $r$ such that $x+r=y$. Addition substitutes one
description at the final B of another. Write $x<y$ for $Sx\le y$. To decide
$x\le y$ we can remove one written step of $x$ for each step of $y$, leaving 0
at 0. The answer is yes exactly if we end at 0. See
[Order](lean/ReasonProblem/Finite/Order.lean) and `cut_zero` in
[Question](lean/ReasonProblem/Finite/Question.lean).

This uses the _description_. If we have only the participant, reading is another
task, dealt with in
[Computing with Three Individuals](../computation/reading_and_writing_collections.md).
We have no operation for taking a given participant apart.

### 1.1 A question we can repeat

The [proof of halving](lean/ReasonProblem/Logic/Examples.lean) gives two replies
to one request. Given $a$, it gives a numeral $r(a)$ and says which equation it
has established.

| Reply $b(a)$ | Equation         |
| ------------ | ---------------- |
| No           | $a=r(a)+r(a)$    |
| Yes          | $a=S(r(a)+r(a))$ |

Ask again on $r(a)$. Any supplied numeral $i$ tells us how many times to move to
the remaining numeral before reading an answer. Define "$i$ belongs to $a$" to
mean that answer is yes. Thus

$$
0\in a\ \Longleftrightarrow\ b(a)=\text{yes},\qquad
Si\in a\ \Longleftrightarrow\ i\in r(a).
$$

For 5 the successive numerals are 5, 2, 1, 0. The successive answers are yes,
no, yes, no. Every later answer is no. The selected entries are therefore 0
and 2. **Membership is a question we have defined.** In particular, $0\in 5$
says nothing about which pair was last formed. We still use the space paper's
single Collection operation.

### 1.2 Why is the answer unambiguous?

Write $F(e,x)$ for $x+x$ if $e$ is no and $S(x+x)$ if $e$ is yes. For $x<y$,

$$
F(e,x)\le S(x+x)< Sx+Sx\le y+y\le F(d,y).
$$

Thus an equality of two $F$ expressions requires their remaining numerals to
agree. At the same numeral the two possible results differ. This proves
uniqueness, and the halving proof gives existence. In particular $b(F(e,x))=e$
and $r(F(e,x))=x$.

If $a=Sx$, then $r(a)\le x$. This is immediate if the result is 0. Otherwise
write the result as $Sy$. Since $Sy+Sy\le Sx$, cancelling one step gives
$Sy\le x$. At 0 the remaining numeral is 0.

**Theorem 1.** Membership implies $i<a$. Two numerals with the same membership
answers are equal. Any property follows for all the names if it follows for each
name from its truth at all that name's members.

_Proof._ After $i$ repetitions starting at any $a\le i$ the remaining numeral is
0, by induction on $i$ using the bound just proved. Thus the answer at $i$ is
no. For two names $a,c$, take $a+c$ repetitions. Both remaining numerals are 0.
Reconstruct each name using $F$ in reverse order. Each reconstruction gives the
same result at every step. Finally the rule about properties follows by
induction with all smaller numerals available, since each member is smaller.
$\square$

[Digits](lean/ReasonProblem/Finite/Digits.lean) checks `rebuild`, `front_eq`,
`smaller`, `exact_answers` and `induction`. The last proof applies to any
property in the surrounding argument. It gives no instruction for deciding such
a property.

## 2. Writing the answers

Let $p(i)$ give a yes or no at each requested position. Given $n$, start at 0
and put the replies at the front using $F$, beginning with the last position
below $n$. To see why no backwards traversal is needed, start with the rule
$W_0(i)=0$ and repeat the following instruction $n$ times.

$$
W_{Sk}(i)=F\big(p(i),W_k(Si)\big).
$$

Keep the previous rule in the new instruction. Apply the resulting rule to 0.
Write $[p]_n$ for the result.

**Theorem 2.** We have

$$
i\in [p]_n\ \Longleftrightarrow\ i<n\ \text{and}\ p(i)=\text{yes}.
$$

These answers specify exactly one name. When $p$ is given by a program, so is
the construction, uniformly in $n$ and in the other inputs of $p$.

_Proof._ At position $j$ of $W_k(i)$ the answer is yes just when $j<k$ and
$p(j+i)$ says yes. At $k=0$ there are none. For $Sk$, position 0 uses $p(i)$,
and position $Sj$ uses position $j$ with starting point $Si$. This proves the
formula by induction. Apply Theorem 1 for uniqueness. The instructions to keep
and fill a rule, repeat, add, and branch on a reply are already available. The
construction uses just those instructions and the supplied program for $p$.
$\square$

See [Select](lean/ReasonProblem/Finite/Select.lean), `recorded`, `unique` and
`fromAnswers`. In particular, the program for doubling a result can run the
previous rule once and use the result twice.

### 2.1 What counts as supplying a test?

The [program construction](lean/ReasonProblem/Finite/Build.lean) records both
the written instructions and a proof of the answers they give. A function in the
surrounding proof can be used to state the intended answer. The instructions
have no way to call such a function by name.

[Search](lean/ReasonProblem/Finite/Search.lean) gives instructions for searching
below $n$. Remember the last position where the answer was yes, initially 0.
Check the result against the bound and the test. This final check handles both
an empty search and the possibility that 0 is itself a solution. To search the
members of $a$, search below $a$ and require membership as well. Test "every" by
searching for a failed test.

Now allow expressions in numeral variables using 0, $S$, addition and
multiplication. Ask equality, strict order, membership or the relation question
of Section 4. Combine questions with negation, conjunction and disjunction.
Quantify "some" and "every" below an expression or among its members. A bound
can use the earlier variables. It cannot use the variable being introduced.

**Theorem 3.** Every formula so written gives a finite program for its truth at
a supplied assignment. Every one-variable formula gives a program selecting
exactly the members of an input satisfying it.

_Proof._ Compile the expressions, apply the corresponding tests and use the
search rules at a binder. Their correctness at every assignment gives the result
by induction over the formula. Apply Theorem 2 to the combined membership and
formula test. $\square$

See [Formula](lean/ReasonProblem/Finite/Formula.lean), `answers`, `compile` and
`exact_filter`. For example, the question "is there a $j<Si$ with $j+j=i$?"
keeps exactly the even entries. The audit runs this example. There is no search
for an arbitrary bound that might eventually turn up.

## 3. How do we get the finite set operations?

For any proposed name $i$, test the indicated condition. Use Theorem 2 with the
indicated strict bound. The conditions in the table are the exact membership
laws because no yes answer can lie beyond the bound.

| Desired selection   | Condition for $i$             | Strict bound |
| ------------------- | ----------------------------- | ------------ |
| Empty               | Always no                     | $0$          |
| Adjoin $x$ to $a$   | $i=x$ or $i\in a$             | $Sx+a$       |
| Restrict $a$ by $p$ | $i\in a$ and $p(i)$           | $a$          |
| Union of $a$        | Some $j\in a$ has $i\in j$    | $a$          |
| Power set of $a$    | Every $j\in i$ belongs to $a$ | $Sa$         |

To form the pair of $x$ and $y$, adjoin each to the empty selection. Repeating
an entry has no effect on the answers. In particular, adjoining $x$ twice does
not try to form the illegal Collection $(x,x)$.

### 3.1 How do we know the last bound?

**Theorem 4.** If every member of $c$ is a member of $a$, then $c\le a$.

_Proof._ For $a=0$, both are empty. Otherwise compare the answers after the
first. Every member of $r(c)$ belongs to $r(a)$. Since $r(a)<a$, induction gives
$r(c)\le r(a)$. If the first answer of $c$ is yes, so is the first answer of
$a$. Rebuilding using $F$ preserves the inequality. $\square$

For example, the subselections of 5 have names 0, 1, 4 and 5. The power set has
exactly those four yes answers. Its name is 51. The program needs neither an
externally supplied list of subsets nor a power set operation in its
instructions.

### 3.2 What forces a stopping point?

In any nonempty selection there is a member sharing no members with the original
selection. Start with a member. If it shares a member, take one, using the
finite search above. This decreases the name, so the induction of Theorem 1
proves the claim.

Conversely, no nonempty selection $a$ is closed under adjoining each entry to
itself. The result of adjoining $x$ to $x$ has $x$ as a member and so is
strictly larger than $x$. If we could always continue _inside_ $a$, induction
would give a member at least as large as any supplied bound. Take $a$ as the
bound.

See [Laws](lean/ReasonProblem/Finite/Laws.lean), `subset_le`, `in_power`,
`allSelections`, `foundation` and `no_infinity`. The last result concerns this
membership interpretation.

## 4. Can one selection describe a relation?

Define the name $K(x,y)$ by putting a yes in front of $y$ and then putting $x$
no answers in front of that. Thus

$$
K(0,y)=F(\text{yes},y),\qquad
K(Sx,y)=F(\text{no},K(x,y)).
$$

The initial run of no answers specifies $x$. After the first yes the remainder
specifies $y$. More precisely, two equal results must take the same first
branch, by Section 1.2. Cancel matching no answers until both take the yes
branch. The remaining numerals agree. Every nonzero name has such a
decomposition. If its answer is no, its remainder is nonzero and strictly
smaller, so induction applies. Each coordinate is strictly smaller than
$K(x,y)$, by induction on $x$.

Say $g$ relates $x$ to $y$ when $K(x,y)\in g$. This is the relation test used in
Section 2.1. We can read a related value by searching below $g$. Whenever there
is a related value, this search finds one.

**Theorem 5.** Given selections $a,b$ and a program for a question $P(x,y)$, we
can produce one numeral whose members are precisely

$$
K(x,y)\quad\text{for }x\in a,\ y\in b,\ P(x,y).
$$

Conversely a selection is a table of ordered pairs exactly when it omits 0. For
such a table we can recover it using its own name as the strict bound on both
coordinates.

_Proof._ For each $x\in a$, restrict $b$ by $P(x,y)$ and adjoin the
corresponding pair names to a row. Form the selection of rows and take its
union. Every entry comes from a successful test. Conversely every successful
test contributes an entry. For the converse construction, use all positions
below $g$ for both domains and test $K(x,y)\in g$. Every nonzero entry is
recovered by the unique decomposition and the coordinate bounds. No construction
using only these pairs can include 0. $\square$

### 4.1 Functions and their values

If we have instructions for $f$, visit the members of $a$ and adjoin $f(x)$ to
form the image, or $K(x,f(x))$ to form the graph. No advance bound on the output
of $f$ is needed. Adjoining gives the exact membership law for each result.
Uniqueness of the two coordinates implies that looking up any $x\in a$ in the
graph gives $f(x)$.

For example, the halving proof on the selection 3 gives the pairs $(0,0)$ and
$(1,0)$. Their names are 1 and 2. The graph is 6. On the one-entry selection 4,
the only pair is $(2,1)$. Its name is 12 and the graph is 4096. These are
existence and execution results. The notation can be expensive.

See [Key](lean/ReasonProblem/Finite/Key.lean), `key_unique` and `nonzero_key`,
and [Graph](lean/ReasonProblem/Finite/Graph.lean), `in_image`, `read_graph`,
`rows`, `from_table`, `tabulate` and `relation`.

## 5. What if we have only an existence proof?

Suppose $R(x,y)$ is a statement in the surrounding proof. We have neither a
program for testing it nor a bound in which to look for $y$. Call a program good
on $a$ if its answer $y$ satisfies $R(x,y)$ for every $x\in a$.

**Theorem 6.** For each $a$ the following conditions are equivalent.

1. For each $x\in a$ there exists a $y$ satisfying $R(x,y)$.
2. There exists one finite program good on $a$.

Moreover there exists a graph with exactly one answer for each member, all
answers good and no other entries. If the answers are individually unique, there
is a selection containing exactly the answers specified by $R$.

_Proof._ A program supplies existence by running it. Conversely prove by
induction on $n$ that a numeral can store good answers at every $x\in a$ below
$n$. At 0 use the empty selection. To pass from $n$ to $Sn$, test whether $n$
belongs to $a$. If it does, use the given existence for that one entry in the
proof. Form a graph on $a$ which returns this answer at $n$ and the previous
lookup elsewhere. A placeholder outside the part already proved causes no
problem. If the test failed, keep the old table.

Take $n=a$. The finite program carries the resulting numeral literally and
performs lookup. Tabulating this program on $a$ gives the required exact graph.
Its image gives all the specified answers if they were unique. $\square$

In particular, take $R(x,y)$ to mean $y\in x$. For a selection of nonempty
selections this gives a choice function. We used the ordinary rule of reasoning
from a proved existence to another existence. We never extracted an arbitrary
witness from a proposition to run the construction. See
[Choice](lean/ReasonProblem/Finite/Choice.lean), `choose_values`, `finite_code`,
`choice` and `replacement`.

### 5.1 Can we keep just the entries satisfying an arbitrary statement?

We can characterize even the existence claim precisely. Let $P$ be a condition
in the proof. A separation of $a$ by $P$ is a name $b$ satisfying

$$
i\in b\quad\Longleftrightarrow\quad i\in a\ \text{and}\ P(i).
$$

**Theorem 7.** Such a $b$ exists exactly if $P(i)$ or its negation holds for
each $i\in a$. Separation for all conditions in the proof on all finite inputs
is equivalent to excluded middle in the proof.

_Proof._ Given $b$, test membership to get the disjunction at each entry. In the
other direction apply Theorem 6 with acceptable answers 1 when $P(i)$ holds and
0 when its negation holds. Keep the entries whose stored answer is 1. For the
last claim, take the singleton of 0 and the constant condition $Q$ for an
arbitrary statement $Q$. Conversely excluded middle gives each required
disjunction. $\square$

Thus the
[earlier classical separation proof](lean/ReasonProblem/FiniteSets.lean) has a
specific logical dependency even before we ask for a program. The equivalence in
[Choice](lean/ReasonProblem/Finite/Choice.lean), `separation` and
`unrestricted_separation`, uses neither direction as an axiom.

### 5.2 How can we get all the tables from one program?

Return to construction. We must now specify the same instructions before we know
which finite selection will be supplied. The instructions must terminate on each
such input.

**Theorem 8.** For programs of the arithmetic paper the following equivalences
hold.

| One program for every selection $a$                  | Equivalent requirement                            |
| ---------------------------------------------------- | ------------------------------------------------- |
| Return a separation by $P$                           | Decide $P(x)$ on every numeral $x$                |
| Return an exact graph of good answers for $R$ on $a$ | Return a good answer for $R$ on every numeral $x$ |

_Proof._ From right to left, filter or tabulate. From left to right, supply the
singleton of the requested $x$. For separation, ask if $x$ remains. For a graph,
read its answer at $x$. $\square$

There is a way to _obtain_ these programs from proofs. Supply a written proof of
the universal disjunction of an arithmetic formula with its negation, or of the
universal existence of a witness. The arithmetic compiler supplies the
right-hand program even when the formula contains unbounded quantifiers. The
graph stores the chosen answer at each entry whether or not other answers were
possible.

[Uniform](lean/ReasonProblem/Finite/Uniform.lean) checks `uniform_separation`,
`uniform_choice`, `filtered` and `solved`. The last two use actual runs. A
separate application of Theorem 6 to each $a$ has a different conclusion. It
places the program _after_ the choice of $a$.

## 6. What did we assume?

The Observer starts with a finite expression and existing individuals. The
pairings in numeral formation are legal by the space laws. The interpretation of
membership is a convention for asking questions about those expressions. The
halving proof, the bounds, the laws and the programs then follow. There is no
new Entity standing for the things selected and no inspection of a previous
universe.

For comparison, read a numeral as an ordinary natural number. Putting a no in
front doubles it. Putting a yes in front doubles it and adds one. Thus our
answers agree at every position with the binary interpretation of
[Mathematics from Collections](mathematics_from_creation.md#51-a-name-for-every-finite-selection).
This is the Ackermann interpretation discussed by
[Kaye and Wong](https://projecteuclid.org/journals/notre-dame-journal-of-formal-logic/volume-48/issue-4/On-Interpretations-of-Arithmetic-and-Set-Theory/10.1305/ndjfl/1193667707.pdf).
[Comparison](lean/ReasonProblem/Finite/Comparison.lean) proves `same_membership`
and `power_agrees`. The choice of notation for ordered pairs here differs from
the earlier example.

The proofs are relative to the rules of the verifying language, including
reasoning by cases and structural induction on finished expressions. In
particular the statements about arbitrary conditions in Section 5 are claims _in
that language_. They do not install those conditions in the Observer's
repertoire. The [dependency audit](lean/ProblemAudit.lean) rejects every axiom
dependency and every transitive reference to Lean natural numbers throughout the
direct derivation and compiler. The geometric justification and the
ordinary-number comparison are separate.

[Lean verification and dependency audit](lean/README.md)
