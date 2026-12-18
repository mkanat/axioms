# Keeping All the Old Answers

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose the Observer has answered every legal question about the individuals
already here. Can we make room for any number of new individuals while keeping
those answers? Would the ability to do this make it possible to prove all the
axioms of set theory?

We construct a model of the
[proof rules for writings and possible answers](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read)
with the following properties. Every stock of individuals has a lawful system of
answers. One table supplies such a system for every stock, with agreement on all
the old questions. Given any three distinct individuals we can choose the table
to allow any of the three answers to their first comparison.

Even if we grant these statements as premises, there is one finite list of ZFC
axioms for which no interpretation of the specified kind can be proved in this
calculus. This tests a precise reading of the space paper. It leaves open which
other forms of reasoning the paper licenses.

## 1. Two uses of a table

Consider $A,B,C$. Suppose the first answer is that $A$ favors $B$ over $C$.
Create $D$. The old answer has to stay. The same goes for answers about
Collections involving only $A,B,C$, no matter how deeply nested.

A way to meet that demand is to use a rule giving one answer for each question
wherever it can be asked. At a particular stock we use the rule only on legal
questions there. If $D$ has yet to be created, the rule gives the Observer no
permission to ask about $D$.

This is a useful test of the
[finite obstruction to interpreting ZFC](a_finite_obstruction_to_interpreting_zfc.md).
That result concerned the proof rules. A reader might object that the model used
to test the rules might run out of fresh individuals, or lack enough answers for
all the Collections, or have to change the answer about $A,B,C$ to make room for
$D$.

We can now exclude all three explanations.

### 1.1 Exactly what we grant

Use the [written tests](writing_the_space_axioms.md) for a label in a stock, a
formed description, a contributor, an identification of descriptions, an
iteration, a legal question $A_s(p,x,y)$, and a lawful row $L_s(R)$. A row $R$
records weak preferences. Both directions together give a tie. A stock $s$ is a
writing listing the current individual labels.

Let $G$ be the conjunction of the following sentences.

- The blank stock has no labels. For every stock there is a label absent from
  it. Putting $i$ at the head of $s$ gives exactly $i$ and the labels in $s$.
- If every label of $s$ occurs in $t$, then each legal question at $s$ is legal
  at $t$.
- For each $s$ there is an $R$ satisfying $L_s(R)$.
- There is a single table $U$ that **works**. This means that for every $s$
  there exists $R$ satisfying $L_s(R)$ and $$
  \forall p,x,y,\qquad R(p,x,y)\ \longleftrightarrow\
  A_s(p,x,y)\land U(p,x,y).
  $$
- For any ordered triple of distinct individuals at a stock there is a table
  that works in which the first strictly favors the second over the third and
  the second ties the other two.

For the example above, use the last grant with $A,B,C$ for the first preference,
$A,C,B$ for its reverse and $B,A,C$ for a tie by $A$. The tables can be
different. Once a table is selected, its restrictions agree on both weak
directions of every earlier question.

This promises particular coherent systems. It makes no claim here about
extending **every** arbitrary lawful row by this method. The
[space formalization](../../space/formalized.md#34-proof-of-extension-while-preserving-earlier-answers-t8)
discusses that separate extension problem.

### 1.2 The claim about proofs

Write $T$ for the two-sorted calculus. A proof using $G$ means a finite proof in
$T$ of $G\to p$ for the desired conclusion $p$. This convention lets us test
even a premise whose derivability in $T$ has not been settled.

**Theorem.** There exists one finite list of axioms from Extensionality, Empty
Set, Pairing, Union, Infinity, Power Set and instances of Separation for which
the following project fails. Give a [translation](translating_set_axioms.md)
representing each set by a finite tuple of writings and predicates, with
formulas for validity, equality and membership. Require substitution in both
arguments of membership. Prove the translated list and substitution from $G$ in
$T$.

The same list defeats separate proofs without parameters, separate proofs with a
common condition on a finite tuple of parameters whose availability is proved,
and a joint proof of the existence of suitable parameters. We allow the
translation to be designed specifically for the list. We do not name the list.
The existence argument uses classical case analysis.

The earlier theorem supplied a
[model $M$ of the proof rules](a_model_for_the_proof_rules.md) and a finite list
that **fails under every one of these readings in $M$**, even allowing arbitrary
parameter values in $M$. It will suffice to prove that $G$ holds in this very
model.

## 2. Which writings do we have to cover?

A name in $M$ is a term. Two names are equal in $M$ when its theory accepts
their equation. Variables of the other sort name predicates called rows. Write
$H(i,x)$ for the statement that the row named by $i$ contains the term $x$. We
have the following tools.

1. The blank differs from every bracket. Equality of brackets gives equality of
   the corresponding parts.
2. Each formula, with parameters, testing a term has a row for its answers. We
   may use this for formulas that themselves quantify over rows. Brackets let
   one row record several inputs.
3. A row containing the blank and closed under bracketing contains every term.

The third tool is induction **inside** $M$. We cannot assume that the external
list of all ordinary finished writings includes a representative of every
element of $M$. We also cannot assume that every external test on its elements
has a row in $M$.

For example, a construction by induction needs a formula for the property at the
induction step. When we need a function on all the terms, we will construct a
row for its graph, prove existence of outputs and prove uniqueness up to
equality in $M$. No operation chooses one representative from each equality
class.

### 2.1 Grammar in the model

A grammatical mark holds when every row closed under the grammar contains the
mark. For instance, the rules for contribution say that $i$ contributes to the
point named by $i$ and that a contributor to either part contributes to the
bracket.

We can prove converses by adding a condition to marks of one kind. For example,
attach to each contribution mark about $w,i$ the condition $$
w=J(x,y)\ \longrightarrow\
(i\text{ contributes to }x\ \lor\ i\text{ contributes to }y).
$$ Here $x,y$ are fixed parameters, and $J$ is the bracket in the description
language. This extra condition is expressible. It holds at a point because point
and bracket have different tags. At a bracket it follows by recovering the two
parts. Leave the other kinds of mark unchanged. The resulting row is closed
under the grammar, so every contribution mark satisfies the extra condition. The
check for a point works the same way.

Similarly a label at the head of a stock is present, all tail entries are
present, and these are the only possibilities. In an identification of
descriptions both sides are formed and they have the same contributors. Indeed,
the contributors to $J(x,y)$ are exactly the contributors to either part.
Interchanging parts preserves this condition, exchanging the two middle parts of
four does also, and repeating a part leaves it unchanged.

A formed description is available at any stock containing all its contributors.
An identification transfers to such a stock as well. In the transitivity step,
the intermediate description has the same contributors as the first, so both
identifications transfer. This also transfers an identification **back** if its
two endpoints are old. Merely adding labels cannot make two old, different
participants identical. Therefore all the tests for a legal old question
continue to hold, with the same three witnesses to Participation.

## 3. Numbers inside a model of writings

Take blank $o$ as zero and $[o,x]$ as one more than $x$. A number is a term in
every row containing $o$ and closed under this step. Comprehension gives
induction for every expressible property of these numbers.

To iterate an expressible operation from $a$, put $(o,a)$ in a table and close
it under the rule taking $(n,v)$ to $([o,n],w)$ whenever $w$ is an output at
$v$. As with grammar, test membership in every closed table. To verify that an
entry has a last step, use the row saying that it is the starting entry or comes
by one step from an entry passing the test. That row is closed. It follows by
induction that a total operation with unique outputs on numbers gives a total
iteration with unique outputs. Iterating the step gives addition. Iterating
addition from zero gives multiplication.

The internal weak order $a\le b$ says $a+d=b$ for some number $d$. The strict
order says $a+1\le b$. The familiar calculations of order, cancellation and
distributivity follow by induction. We keep all names of a value together. When
quantifying over values we can quantify over their names, since every value has
a name and changing names preserves every formula used.

Take ratios of numbers with positive denominator. Compare by cross
multiplication, add by using a common denominator and halve by doubling the
denominator. All the tests on ratios used below are formulas. We use no
operation of completing the line.

### 3.1 A single numbering that works everywhere

At one stock, a numbering could give the head label zero and increase every
other number from the tail by one, including a check for any repeated label.
Induction on stocks proves this possible. For a common answer table we want the
same numbers to be available across stocks.

Give $o$ code zero. If $x,y$ have codes $a,b$, give $[x,y]$ code $$
1+(a+b)^2+a.
$$ The code exceeds both inputs. Different sums $s=a+b$ give disjoint blocks,
since $s^2+s<(s+1)^2$. Within a block equality of codes forces equality of $a$,
hence of $b$.

Use the least internal table closed under these two coding rules. For each $x$
prove by induction that it has a code $a$ and that, for every entry $(y,b)$, we
have $x=y$ if and only if $a=b$. At the blank this follows from positivity of
compound codes. At a bracket use the two induction hypotheses and the block
calculation. In each case the extra test about $(y,b)$ is expressible and
preserved by the rules, so the conclusion holds on the least table.

An induction on the stock entry rules now shows that a label in $s$ has smaller
code than $s$. Thus $s$ is always a fresh label for its own stock. This proves
the first grant, using the blank and head rules from §2.1.

## 4. How to get the preferences

Use any of the numberings just obtained. Regard the number of each individual as
its position. Give $J(x,y)$ the mean of the positions of $x$ and $y$. These are
rules for entries of a table, and once again we use the least internal table. To
check uniqueness at a particular description, add the condition that any
position there must equal the proposed result. For a point this follows from
uniqueness in the numbering. For a bracket it follows from uniqueness for the
two parts. This proves by induction on formation that each description has a
unique position up to equality of ratios.

Taking means respects interchange and repetition. It also respects the exchange
of the middle two parts of four, since the resulting position in either case is
a quarter of the sum. Consequently, identified descriptions have equal
positions. The converse is unnecessary. Different Collections can have the same
position.

At a legal question write $p,x,y$ also for the three positions. Give $x$ a weak
preference over $y$ by the test $$
(x<y\to p+p\le x+y)\ \land\ (y<x\to x+y\le p+p).
$$ Thus the subject favors the side on which it lies relative to the midpoint.
It ties at that midpoint and also ties when the two alternatives have the same
position. The test is expressible, so comprehension gives one row for its
answers on legal questions.

### 4.1 Checking the laws

Domain holds by the legality test. Totality follows from the order on ratios.
Congruence follows by preserving the positions and the contributors. For
transitivity suppose $x$ is favored over $y$ and $y$ over $z$, both weakly. If
$x<z$, we need $p+p\le x+z$.

- For $y\le x$ the second preference gives $p+p\le y+z\le x+z$.
- For $x<y\le z$ the first gives $p+p\le x+y\le x+z$.
- For $z<y$ the two preferences would give $y+z\le p+p\le x+y$, contradicting
  $x<z$.

The reversed order gives the other inequality. Equal endpoints give a tie.

For Agreement, the two subjects lie on the same weak side of the midpoint of the
alternatives. Their mean lies on that side, strictly so when one of them is
strictly on that side. For Balance, the mean of $x,y$ ties $x$ and $y$. For
Affinity, if a question legal for both subjects tells them apart, their
positions differ. In that case $x$ strictly favors its midpoint with $y$ over
$y$ whenever that comparison is legal.

### 4.2 Stability, even for an internal tolerance

Suppose $p$ strictly favors $x$ over $y$. This means that the alternatives are
strictly ordered and the subject lies strictly on the appropriate side of their
midpoint. Pick a positive ratio $e$ smaller than both gaps in the tests
comparing $x$ with $y$ and $p+p$ with $x+y$. We can do so by taking half the
smaller gap. Replacing $y$ by any position within $e$ of it preserves the two
strict inequalities.

Can we get that close by the prescribed iteration? Here a proof about the
ordinary sequence of halves would be insufficient. The tolerance itself can be
an arbitrary positive ratio in $M$.

Consider all positions of formed descriptions obtained by first bracketing $p$
with $y$ and repeatedly bracketing the result with $y$. Require each to retain
every contributor to $p$ and $y$. This is an expressible test using the
iteration marks. It holds at the first midpoint and is closed under one more
step.

If no such position is within $e$, then starting below the target each step
gains at least $e/2$ and stays below the target. By internal induction, for
every internal number $n$ some position in the family is at least $ne/2$ and at
most $y$. This is impossible. For any positive ratio $a/b$ and bound $c/d$ we
have $(bc+1)a/b>c/d$. Starting above, the same induction says some position plus
$ne/2$ is at most the initial position, which is also impossible.

Take the resulting description close to $y$. It retains the witness from $y$
needed for Participation. Its position differs from both $p$ and $x$ by the
strict preference. It gives the legal question and strict answer required for
Stability.

### 4.3 Separating two individuals

Let $i,j,k$ be distinct individuals. Write $m=J(i,j)$. At the level of positions
$i$ strictly favors itself over $m$, while $j$ strictly favors $m$ over $i$.
These are calculations. No question asking an individual to compare itself with
another is used.

Choose a positive tolerance small enough to preserve **both** preferences when
the alternative at $i$ moves. Start with $J(k,i)$ and iterate toward $i$ until
the position is within this tolerance. Call the result $t$. Now $i$ strictly
favors $t$ over $m$ and $j$ strictly favors $m$ over $t$.

Both questions are legal. The contributor $k$ keeps $t$ distinct from either
subject, and the other member of $m$ keeps $m$ distinct from it. The two
alternatives differ in position. For the subjects $i,j$ use the respective
triples of representatives $(i,k,j)$ for $(i,t,m)$ and $(j,i,k)$ for $(j,m,t)$.
Reversing the second question exhibits the difference of weak answers required
by Separation.

## 5. One table that works

With the numbering of §3.1, put a triple in $U$ when at some stock it is legal
and its positions meet the weak preference test. This condition is a formula.
Both the positions and their comparison are independent of the stock. At each
$s$ the restriction of $U$ to the legal questions gives precisely the lawful row
of §4. Since all old questions stay legal, both weak answers for each old pair
of alternatives persist.

To prescribe the first comparison, reserve the first three numbers for any
ordered triple of distinct individuals. To reserve zero for one label, assign it
zero and increase the number of every other label by one. Do this for the third,
then the second, then the first. These are three new definable numberings with
the same uniqueness and coverage, each applicable at every stock. Now the triple
has positions $0,1,2$. The first strictly favors the second and the second ties
the other two. Using this numbering throughout gives the promised table.

We have proved $G$ in $M$. Hence every finite proof of $G\to p$ in $T$ gives
truth of $p$ in $M$. If the proof project of §1.2 succeeded, substitution and
the translated list would hold in $M$ under one reading. With a common condition
we obtain the parameters from the proof of its availability, then apply each
implication at those parameters. With a joint existence proof we take its
witnesses directly. Each possibility contradicts the earlier result about $M$.
This proves the theorem. $\square$

## 6. What this settles

A single lawful table of preferences is quite a strong form of uniformity.
Nevertheless, even granting this uniformity along with freedom of the initial
answer leaves a finite obstruction. The list can be drawn from a fragment that
omits Choice, Replacement and Foundation.

The distinction matters for the
[comparison whose eventual answer expresses consistency of a ZFC proof checker](answers_that_eventually_settle.md).
The fact that answers about a fixed stock persist as that stock grows does not
tell us the eventual answer along a sequence of **different proposed
placements** of the same three individuals. The latter calculation revises its
guesses as longer proofs are tried.

The result concerns the precise inference rules of $T$ with the sentences $G$
and the stated translations. In particular, quantification over rows in $M$ is
internal to that model. A requirement that quantification range over every
externally possible predicate on ordinary finite writings would raise a separate
question about semantics and how to justify proofs in that semantics.

### 6.1 Scope of the Lean check

The [Lean proofs](../lean/README.md#keeping-all-the-old-answers) check the
actual sentences of the grammar and all eight comparison clauses, one of which
combines Balance and Affinity. They use the earlier soundness and finite
obstruction theorems. Classical case analysis in the argument **about** the
proof language is an explicit hypothesis. The proofs have no Lean axiom
dependencies.

The earlier construction of $M$ uses a count of steps in arranging its theory.
The separate calculations in §§3–5 use the internal coding by ticks and ratios.
Neither kind of number is given to the Observer as a primitive. We use no
set-theoretic model construction from an outside library and no operation
selecting arbitrary witnesses simultaneously.
