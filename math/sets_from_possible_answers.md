# Sets from Possible Answers

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Three individuals suffice to describe the set of natural numbers, the set of
even numbers and any other subset of the natural numbers available to the proof.
Could we also describe one set containing all those subsets?

We give a single interpretation of membership using possible Similarity answers.
It includes the earlier finite sets. We prove Extensionality, Empty Set,
Pairing, Union, Infinity, Foundation, the full Separation scheme and Choice. For
Replacement we give a necessary and sufficient condition on the presentations of
the outputs. Power Set holds for a set exactly when it has finitely many
distinct members.

We distinguish the direct interpretation from a second one obtained by
restricting the range of the proof to constructible codes. A result of
second-order arithmetic then gives every axiom of ZFC except Power Set,
including every instance of Replacement. Neither argument gives the Observer a
way to finish infinitely many steps.

## 1. Is there a set of all the numbers?

Take two distinct existing individuals A and B. Write the following expressions.

$$
B,\qquad (A,B),\qquad (A,(A,B)),\qquad (A,(A,(A,B))),\qquad\ldots
$$

We read B as zero and pairing with A as successor. Each expression takes finite
work. The [numeral proofs](what_the_axioms_supply.md) check legality, uniqueness
up to regrouping, induction and arithmetic.

There are two ways we might ask for all the numbers.

1. Give me a single numeral whose [finite membership test](finite_membership.md)
   says yes at every numeral.
2. Give me one possible system of Similarity answers from which I can read a yes
   at every numeral.

The first request fails. Every member has a smaller numerical code than its
container. Test the proposed container's own code.

For the second, take a third individual X and require that A strictly favor X
over B. Use the [reader on three individuals](possible_answers.md). For any
predicate $P$ on the numerals admitted in the proof, one lawful system $s$
satisfies

$$
\text{the reader says yes in }s\text{ at }i\quad\Longleftrightarrow\quad P(i)
$$

for every $i$. Use the predicate that always holds. The same argument works for
the even numbers. Reading one position $i$ takes $2i+1$ comparisons.

Does the second answer give the set required by the axiom of Infinity? We still
have to define what it means for a **set** to belong to another **set**. In
particular we want zero to be the empty set and successor to send $x$ to
$x\cup\{x\}$. A test on numeral inputs alone leaves those questions open.

### 1.1 Which reasoning are we using?

We follow
[the space formalization, §5](../space/formalized.md#5-records-and-consistency).
A construction, including the Observer's reasoning, must finish. A proof can
consider all finite Collection expressions and all lawful completions of the
record together. A completion gives answers even to questions the Observer never
asks.

Throughout §§2–7 we use the **full reading** of
[the reader theorem](possible_answers.md#5-quantifying-over-the-possibilities).
Numerals and predicates on numerals are the two kinds of variable. A predicate
variable can range over possible systems with the given preference. To ask
whether a predicate holds at a numeral, use the reader. The representation
theorem applies to predicates in the surrounding proof. In particular, under
this reading we can form the predicate defined by any formula of the two kinds
of variable, including formulas quantifying over predicates.

This is a statement about the scope of proof. It uses classical reasoning. In
fact, testing the constant predicate given by a statement $Q$ at zero gives $Q$
or its negation.
[The logical analysis](possible_answers.md#71-does-theorem-1-imply-excluded-middle)
explains the cost of unrestricted representation. We do not derive that
permission from a finite sequence of decisions.

## 2. A membership question takes two inputs

Let $e(i,j)$ mean that there is an arrow from label $i$ to label $j$. Both
labels are numerals. The arrow points from a member to its parent. We can ask
about a pair of numerals with one reader. Use the
[pair code](lean/ReasonProblem/Finite/Key.lean) $k(i,j)$ whose binary answers,
starting at the low end, are $i$ no answers, a yes, then the answers of $j$. We
can read both inputs back. Zero is unused.

A **name** consists of the arrow predicate and a distinguished label called the
root. For a fixed predicate write $a_i$ for the name rooted at $i$. The names
with an arrow to the root are its children. We require the following induction
test on the whole predicate. For every predicate $P$ on labels,

$$
\Big(\forall i\,\big((\forall j\,(e(j,i)\Rightarrow P(j)))\Rightarrow P(i)\big)\Big)
  \quad\Longrightarrow\quad \forall i\,P(i).
$$

This is well-foundedness. It allows arbitrarily long finite descents from the
root. To see how it excludes a cycle, take $P$ to mean “off that cycle.” At
every label on the cycle there is a child on the cycle, so the induction premise
holds everywhere. The conclusion would be false.

An arrow is a **reading** of an answer at a numeral. The actual Similarity
question is the one used by the reader. There is no operation on the three
individuals that physically makes all the arrows.

### 2.1 Which names represent the same set?

![Two diagrams with different labels and different numbers of leaves. Each root has a leaf and a parent of a leaf as its distinct kinds of child.](figures/two_diagrams.svg)

_Figure 1._ Arrows point from member to parent. The numerals in the circles are
labels. The colors show which labels have the same value.

All leaves have the same value. On the left, 1 contains a leaf. On the right, 4
contains a leaf. These have the same value too. The left root has two children
and the right root has three. Both right-hand leaves attached to 8 can match the
same child of 2.

A **match** between diagrams is a relation on their labels. At every related
pair of labels, each child on either side has a related child on the other side.
Write $a\simeq b$ if some match relates the roots. This definition uses a
predicate on pairs of numerals, so the question about a match can itself be
asked by quantifying over systems. Put

$$
x\in a\quad\Longleftrightarrow\quad
\text{some child of }a\text{ matches }x.
$$

**Theorem 1.** Matching is an equivalence relation. Membership respects it in
both arguments, and

$$
a\simeq b\quad\Longleftrightarrow\quad
\forall x\, (x\in a\Longleftrightarrow x\in b).
$$

_Proof._ The identity relation is a match. Reversing a match gives a match.
Composing two matches works because one can follow any one child first through
the middle diagram and then to the far side. This works in either direction.
Changing the name of a member uses composition. Changing the name of a parent
uses the match at its root and then composition.

For the reverse implication, relate every pair of labels at which some match
exists. This is a match since the match that included any particular pair
supplies all the necessary child pairs there. Add the root pair. Each child
represents a member, so the hypothesis gives it a matching child on the other
side. We have verified the condition at the added pair. There was no need to
select a family of matches. $\square$

### 2.2 How do we use induction?

Suppose a property follows for a set whenever it holds for all of its members.
On a given diagram apply the induction test to the labels $i$ such that
**every** name matching $a_i$ has the property. Every member of a matching name
matches some child of $i$, so the induction step holds. Take the original root.
This gives set induction.

In particular, if a set $a$ is nonempty, it has a member sharing no member with
$a$. Otherwise, apply induction to the property “does not belong to $a$.” If all
the members of $x$ have that property and $x$ belongs to $a$, then $x$ is just
the member we supposed missing. Induction would make $a$ empty. This proves
Foundation.

### 2.3 Does the old interpretation still work?

Use the [old membership test](finite_membership.md) itself for $e(i,j)$. Every
arrow goes from a smaller numeral to a larger one, so strong induction on
numerals proves the test of §2. Two labels with exactly the same incoming arrows
are equal, by uniqueness of the old code.

In any diagram with this last property, matching labels in that diagram are
equal. Induct on the first label. Any child on either side matches a child on
the other. Apply the induction hypothesis to the child on the first side. Thus
the two labels have identical incoming arrows. This proves the assertion.

Consequently the name rooted at $j$ has precisely the old members when we use
the old labels as inputs. Every member, however described, matches one of those
children. No additional distinct member has appeared.

## 3. When can we put many names together?

Take a supplied sequence of names $a_i$ and a predicate $P$ on the indices. Here
“supplied” means the roots and the arrows are given together, for example by one
predicate on coded tuples. Knowing separately that some diagram exists at each
position will be the subject of §6.

**Theorem 2.** There is a name $b$ satisfying

$$
x\in b\quad\Longleftrightarrow\quad
\exists i\, (P(i)\land x\simeq a_i).
$$

_Proof._ Give node $j$ of diagram $i$ the label $k(i,j)$. Retain all its arrows
within this copy. Draw an arrow from the copied root to zero exactly when $P(i)$
holds. Use zero as the new root. Any property passing the induction step holds
within a copy by the original induction test. It then holds at zero and at any
unused labels. The original-to-copy correspondence is a match. The only arrows
to zero are those just specified. $\square$

This proves Empty Set and Pairing. We may take a root with no children or attach
copies of any two given names. Repetitions do no harm by Theorem 1. In
particular, $\{a,a\}=\{a\}$ is allowed here. We have made no Collection of two
identical participants.

For Union, take the labels of a single diagram at which there is a path of
exactly two arrows to its root. Collect the names at those labels. A member of a
member matches such a grandchild, and each grandchild is a member of a member.
The result has exactly the required membership answers.

### 3.1 Can one system give a whole name?

Take all the children of any name and apply Theorem 2 to them. The new name
matches the old one and has root zero. Encode its arrows by asking at $k(i,j)$.
A whole name can therefore be represented by **one** lawful system on A, B and
X.

For a system $s$, read $e_s(i,j)$ at that position. Admit $s$ as a set name if
it satisfies the fixed initial preference and $e_s$ passes the induction test.
Use the full range of possible systems for predicates in the test, including
those that would fail as set names. The same convention applies when asking
whether a match exists. Restrict only the variables standing for **sets** to
admitted names.

**Theorem 3.** Every first-order formula in equality and membership has the same
truth value on names and on the corresponding admitted systems.

_Proof._ The range of unary tests includes every predicate on numerals by §1.
Coding pairs also gives every binary test. So the tests of induction and
matching over systems are exactly the ones on diagrams. This proves the atomic
cases. Logical connectives preserve agreement. At a quantifier each admitted
system supplies a diagram, and the root-zero construction represents any diagram
by an admitted system. Use the induction hypothesis with one more assigned
variable. The same argument with names on both sides shows invariance under
changing any of them to matching names. $\square$

There is no instruction here for getting a final answer to a quantified question
by finitely many observations.

### 3.2 Which questions may we use to keep members?

Let $\varphi(x)$ be any first-order set formula with any fixed parameters. For a
name $a$, keep child $i$ exactly when $\varphi(a_i)$ holds. This is a predicate
on numerals, by the reading in §3.1. Theorem 2 and invariance under matching
give a set $b$ with

$$
x\in b\quad\Longleftrightarrow\quad x\in a\land\varphi(x).
$$

This proves every instance of Separation. It also explains why we test for a
match throughout the diagram. A question such as “is the root label odd?” could
give opposite answers on two names for one set.

## 4. Where is the first infinite set?

Use $i<j$ for the arrow $e(i,j)$. Write $v_j$ for the value at $j$. Strong
induction proves the induction test. No two labels have the same predecessors,
so §2.3 gives $v_i\in v_j$ exactly when $i<j$. In particular

$$
v_0=\varnothing,\qquad v_{j+1}=v_j\cup\{v_j\}.
$$

Apply Theorem 2 to the whole sequence, selecting every index. Call the result
$\omega$. It contains the empty set and is closed under this successor. This
proves **Infinity**. Induction on the numeral expressions shows that any set
with these two properties contains all of $\omega$.

The same construction gives $s_P$ for each predicate $P$ on numerals, by
selecting just the indices satisfying $P$. Thus

$$
v_i\in s_P\quad\Longleftrightarrow\quad P(i).
$$

Conversely every subset $x$ of $\omega$ is $s_P$ for the predicate $P(i)$ saying
$v_i\in x$. We can account for all the subsets individually. We will try to put
them together in §7.

## 5. What can we choose?

A function has to be a set in this interpretation. Use the ordered pair

$$
\langle x,y\rangle=\{\{x\},\{x,y\}\}.
$$

Equality of two such pairs forces the first entries to agree because the first
entry belongs to every member of its pair and is the only such value. The union
supplies both entries. If there is only one distinct entry, the second equals
the first. Otherwise the other entry is the second.

Given $a,b$, their product can be formed using Theorem 2 on indices $k(i,j)$
where $i$ and $j$ are respectively child labels of $a$ and $b$. The names for
the ordered pairs are supplied by the very same operations of §3 at every index.
We may keep any pairs satisfying a set formula.

**Theorem 4.** Every relation from $a$ to $b$ with at least one possible value
per input has a choice function, when the relation is given by a set formula
with parameters.

_Proof._ Fix one diagram for $b$. For $x\in a$, take the least child label $j$
of $b$ for which the value at $j$ is permitted for $x$. Every inhabited
predicate on numerals has a least witness in classical logic. Given a witness,
either there is a smaller one, to which we apply strong induction, or the given
one is least.

Keep just the pairs in the product whose second entry matches the value at this
first suitable label. We use §3 with the predicate on pair indices defined by
this test. It respects matching of both entries. In particular, two occurrences
of the same input yield the same output since we use the same numbered diagram
for $b$ throughout. Each input has an output and its value is unique. $\square$

For the axiom of **Choice**, take any set $a$ of nonempty sets and put
$b=\bigcup a$. Permit $y$ at $x$ exactly if $y\in x$. This is the required
choice function.

We can also associate each member of $a$ with the first child label representing
it in a fixed diagram for $a$. Use $v_i$ for label $i$ and form the graph in
$a\times\omega$. Distinct members have different first labels. This proves
**inside the interpretation** that every set injects into $\omega$.

## 6. When do we get Replacement?

Suppose a formula $R(x,y)$ specifies a unique output set $y$ for each $x\in a$.
Fix a diagram for $a$. To **present the outputs together** means to give a
single table of arrows and roots, indexed by the numerals, giving a diagram
$f_i$ at each child label $i$ with $R(a_i,f_i)$. The table may use the same
value at different positions. We can use an empty diagram at unused positions.
All this data can be read by one predicate on numerals using the pair code
repeatedly.

**Theorem 5.** The following requirements are equivalent.

1. The set of output values exists.
2. There is a set containing at least one good output for each input.
3. The outputs can be presented together.

_Proof._ The image itself is a bound, giving (2) from (1).

Given a bound $b$, for each $i$ use the subset of $\bigcup b$ given by the test

$$
\exists y\,(y\in b\land R(a_i,y)\land z\in y).
$$

Here $z$ is the candidate for membership in the subset. For an input label $i$,
every permitted $y$ has the same members. At least one is in $b$. Thus the
subset has exactly the members of the required output. Use the construction in
§3.2 with this fixed formula, leaving $i$ as an additional variable. It defines
all the diagrams by one predicate. This gives (3) without choosing individual
representatives from $b$.

Finally apply Theorem 2 to the supplied diagrams, retaining the child labels of
$a$. Every retained value is an output. A representative of any input occurs
among the children, so uniqueness and invariance give every output. This proves
(1). $\square$

For example, the function sending $x$ to $\{x\}$ has a uniform diagram
construction even before we know any bound for the outputs. We get its image on
$\omega$ in particular. For the unrestricted scheme we cannot treat a proof that
each output exists as a table of diagrams. We give a way to settle the scheme in
a restricted range in §8.

## 7. Is there a power set?

Consider any proposed name $b$ for a set containing every subset of $\omega$.
Look at the label $i$ in its diagram, whether or not it has an arrow to the
root. Use §4 to form the set

$$
d=\{v_i\mid v_i\notin b_i\}.
$$

This is a subset of $\omega$. If it belonged to $b$, it would match a child at
some label $j$. Then

$$
v_j\in d\quad\Longleftrightarrow\quad v_j\notin b_j
\quad\Longleftrightarrow\quad v_j\notin d.
$$

The missing subset is given by the very diagram offered as a bound. It is also
represented by a possible system on the original three individuals.

### 7.1 Does the failure depend on using the ordinary numbers?

Call a name **bounded** if there is a numeral $n$ such that every member matches
a child at a label less than $n$. This concerns just the immediate members. A
singleton containing $\omega$ is bounded. We do not put a bound on the number of
labels in the whole diagram.

**Theorem 6.** A set has a power set in this interpretation if and only if it is
bounded.

_Proof._ Suppose first that $n$ is a bound for $a$. For a finite membership code
$u$ collect the children whose labels answer yes in $u$. These subsets have a
uniform description in $u$, so Theorem 2 gives a set of them all. Every subset
$x$ of $a$ occurs. In the first $n$ positions put yes just at the child labels
whose values belong to $x$. Use no from $n$ onwards. A finite code with these
answers exists by induction on $n$, choosing each answer by excluded middle.
Every member of $x$ occurs at a retained position and each retained value
belongs to $x$.

Now suppose there is no bound. Mark the first occurrence of each distinct child
value. The marks are unbounded since a bound on them would cover all the
members. Take the least mark, then the least mark above it, and so on. Every
position has a mark and different positions have different values. More
explicitly, the relation “$j$ is the mark at position $i$” can be defined by
asking for a finite list of these least steps ending at $j$. Induction proves
existence and uniqueness at each position. The definition needs no simultaneous
choice.

Write $x_i$ for the value at position $i$. Given any proposed bound $b$ for the
subsets of $a$, keep $x\in a$ if for some $i$ it equals $x_i$ and $x\notin b_i$.
This is again a predicate on the child labels. Distinct positions give distinct
values, so $x_i$ belongs to the result exactly when $x_i\notin b_i$. The same
contradiction at a proposed child $j$ finishes the proof. $\square$

The property of having finitely many distinct members is independent of the
name. A finite list of distinct members gives a bound by taking the largest of
their first labels and adding one, using zero for the empty list. The reverse
direction follows by keeping just first occurrences below a bound.

## 8. Can we get every other axiom at once?

There are two precise comparisons. In each we use the **same** membership
definition throughout. What varies is the range of predicates.

### 8.1 The cost of collecting witnesses

The following rule in second-order arithmetic is called the **choice scheme**.
For each formula $\theta$ with parameters, if for every numeral $i$ some
predicate $Y$ satisfies $\theta(i,Y)$, there is one predicate $W$ whose rows
$W_i(j)=W(k(i,j))$ satisfy $\theta(i,W_i)$ for every $i$.

This rule suffices to supply the presentations of §6. Use as $\theta$ the
requirement that $Y$ describes a diagram for an allowed value at child $i$. Use
the root-zero presentation, and specify an empty diagram for an unused label.
The induction test and the translation of the formula are expressible with
number and predicate quantifiers. Apply the scheme once. The selected rows now
supply Theorem 2. Even if the output is not unique, we obtain a set containing a
witness for every input. This is the set-theoretic **Collection scheme**, which
implies Replacement here. The word Collection has a different meaning in the
space paper.

This choice scheme reaches outside a given set of candidates. The internal
Choice proof of §5 supplies no such scheme. If we use classical choice in the
surrounding mathematics, the full range satisfies the rule. That is a comparison
with a stronger proof environment. We have isolated it in
[Systems](lean/ReasonProblem/Diagrams/Systems.lean), in `ambient_replacement`.

### 8.2 Getting the scheme by restricting the range

We can instead use a theorem **within** classical second-order arithmetic $Z_2$.
Here $Z_2$ means ordinary arithmetic, induction and comprehension for all
formulas of numbers and sets of numbers, with parameters. This is a formal
theory. Its axioms hold under the full proof reading of §1.1. For comprehension,
given a formula with one free number slot and assigned parameters, apply the
reader theorem to the predicate that the formula holds at that number. The other
slots, including quantified predicate slots inside the formula, already have
their specified interpretation. Arithmetic and induction follow from the numeral
results.

We use the constructible universe theorem for $Z_2$ in Stephen Simpson's
_Subsystems of Second Order Arithmetic_, second edition, §VII.6. See the
statement in
[Victoria Gitman, _Parameter-free schemes in second-order arithmetic_, p. 2](https://victoriagitman.github.io/files/parameterfreeSchemes.pdf#page=2).
Keep the numbers of a model of $Z_2$ and restrict the set variables to its
constructible sets of numbers. The resulting interpretation satisfies $Z_2$ and
the choice scheme of §8.1.

This restriction can be expressed with number and predicate variables. One uses
predicates coding well-orders of numerals and the constructions along them. At a
successor stage one takes the subsets definable over the preceding structure by
formulas with parameters there. At a limit stage one takes the union of earlier
stages. A set of numbers qualifies if it occurs in such a coded initial segment
of the constructible universe. The theorem just cited does the work of proving
closure under comprehension and simultaneous witness selection for this
restricted reading. Merely deciding to call some sets constructible would
establish neither conclusion.

**Theorem 7.** Under the full proof reading of §1.1 there is an interpretation
satisfying every axiom of ZFC except Power Set. It satisfies the negation of
Power Set.

_Proof._ Interpret $Z_2$ as above. Apply the constructible universe theorem
**before** interpreting diagrams. Perform every step of §§2–7 using the
resulting range of predicates. In particular, induction on a diagram and the
existence of a match are tested in that range. A set variable is still
represented by one possible system through the predicate giving the arrows.

To check that the proofs work in this theory, encode any finite tuple by
iterating $k$. The tests in §2 use only number and predicate quantifiers.
Composition of matches and the relation of having some match are predicates
defined by formulas, including the existential predicate quantifier in the
latter. Induction on labels with a property of all matching names uses
comprehension for the formula giving that property. The copy operation in §3
uses a given table, so the arrows of the result are defined by one formula with
a table parameter. Quantification over names translates one formula at a time by
§3.1. There is no truth predicate for the whole language among the required
sets. The least-label tests, finite lists and diagonal of §§4–7 likewise use
induction and comprehension. Finally apply §8.1 to the translation of each
formula of Replacement. The diagonal of §7 applied inside this domain disproves
Power Set even for its own subsets of $\omega$. $\square$

This is an interpretation of the theory. It does not show that every predicate
preserved by the original full reader belongs to the restricted domain. No axiom
asserting that all sets are constructible has been imposed on the original
proof.

The connection between these theories is classical. See
[Friedman, Gitman and Kanovei, §1](https://arxiv.org/pdf/1808.04732#page=2) for
the correspondence using the choice scheme, and
[Gitman, Hamkins and Johnstone](https://arxiv.org/abs/1110.2430) on the
distinction between Replacement and Collection when Power Set is absent. The
construction here identifies the membership questions on possible Similarity
systems, traces the need for presentations and gives the exact test for which
individual power sets exist.

## 9. What was checked?

The [Lean guide](lean/README.md#sets-from-possible-answers) gives the
declarations for §§2–7. The proofs there use the space paper's numeral
expressions. The diagram proofs have no Lean axiom dependencies. They reason
about predicates in the proof and take classical case distinction as a
hypothesis where used. They also isolate the hypothesis that the reader
represents all predicates. The link to actual lawful systems invokes the
existing classical representation theorem. Only the comparison at the end of
that file uses a direct choice of diagrams to settle unrestricted Replacement.

The transfer for first-order formulas and the exact criterion for each instance
of Replacement are checked. The reduction via constructibility in §8.2 is a
written argument using the cited theorem. An axiom audit of a Lean proof cannot
turn the range of its quantifiers into an operation available to the Observer.

The failure in §7 applies to a particular interpretation. Any argument ruling
out a different interpretation needs to explain why it cannot get around this
choice of names.
