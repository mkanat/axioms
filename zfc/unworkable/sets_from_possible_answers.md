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

We also give a restricted interpretation with a direct proof of every instance
of Replacement. It satisfies every axiom of ZFC except Power Set. We give the
argument from finite writings, classical logic and infinite reasoning over
possible answers. The distinction between the allowed reasoning and the space
axioms themselves is important to the result.

## 1. Is there a set of all the numbers?

Take two distinct existing individuals A and B. Write the following expressions.

$$
B,\qquad (A,B),\qquad (A,(A,B)),\qquad (A,(A,(A,B))),\qquad\ldots
$$

We read B as zero and pairing with A as successor. Each expression takes finite
work. The contribution of B starts at one and halves with every pairing. Thus it
stays positive, making the two members distinct, and never repeats a value.
Induction here is induction on a finished writing. A failure of a property
preserved by pairing would give a failure on the preceding writing, continuing
through the finitely many wrappers to B.

Add by replacing the final B in the first writing by the second writing.
Multiply by repeating addition once per wrapper. The equations for a base and
one more wrapper follow by substitution. Order means that adding some writing
gives the second value. The
[direct arithmetic proofs](../../math/lean/ReasonProblem/Logic/Arithmetic.lean)
verify associativity, commutativity, distribution and cancellation by this
induction. [Formation](../../math/lean/ReasonProblem/Formation/Numeral.lean)
checks legality and identity under regrouping.

There are two ways we might ask for all the numbers.

1. Give me a single numeral whose finite membership test says yes at every
   numeral. Here the test at position $i$ reads binary digit $i$, starting with
   the units digit.
2. Give me one possible system of Similarity answers from which I can read a yes
   at every numeral.

The first request fails. Every member has a smaller numerical code than its
container. A yes at position $i$ requires at least $2^i$ units and $2^i$ is at
least $i+1$ by induction. Test the proposed container's own code. Halving with
remainder uses only removing pairs of wrappers. Uniqueness of the binary answers
follows by removing the same low digit from two codes with the same answers and
continuing with their smaller halves.

For the second, take a third individual X and require that A strictly favor X
over B. Use the
[reader proved in the appendix](#appendix-how-do-we-supply-the-answers). For any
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

We use the distinction in
[Space From Reason Alone, §§36–37](../../space/space_from_reason_alone.md#36-proof-vs-construction).
A construction and all reasoning used to choose its steps must finish. In proof
we may consider every finite expression and every way of answering all
permissible questions consistently. Answering all of them simultaneously means
having one rule satisfying all their requirements.

Here is our **proof convention**. Use ordinary classical inference. Given a
formula on a numeral, allow a rule about possible answers to be specified by
that formula, even when it quantifies over possible systems. The rule must be
proved to give exactly one answer to each permissible question and to satisfy
all the comparison laws. We use this as substitution of a formula in a proof of
existence. It gives the Observer no new operation or actual decisions.

Under this convention we can use numerals and predicates on numerals as the two
kinds of variable. A predicate variable ranges over possible systems with the
fixed preference. Apply it at a numeral by reading the answer there. For any
fixed formula on a numeral in this language, the appendix gives a rule
representing it. It suffices to give the rule even when there is no method of
computing its answers. We will refer to this range as the **full reading**. It
suffices that it covers every formula under discussion with its assigned
parameters. There is no need to presume a set of all subsets of the numbers.

These permissions should be visible. Classical inference allows cases $Q$ and
$\neg Q$ in a proof. If arbitrary formulas can be represented by definite
replies, reading the reply for the constant condition $Q$ already gives
$Q\lor\neg Q$. Thus the representation argument cannot justify its own
underlying logic. Likewise, admitting formulas which quantify over the range
being defined is a substantive reading of what one may do in proof. The
comparison axioms alone give no formal calculus specifying which substitutions
for predicate variables are permitted. Under a more restrictive reading the
results requiring those substitutions are conditional.

## 2. A membership question takes two inputs

Let $e(i,j)$ mean that there is an arrow from label $i$ to label $j$. Both
labels are numerals. The arrow points from a member to its parent. We can ask
about a pair of numerals with one reader. Use the
[pair code](../../math/lean/ReasonProblem/Finite/Key.lean) $k(i,j)$ whose binary
answers, starting at the low end, are $i$ no answers, a yes, then the answers of
$j$. We can read both inputs back. Zero is unused.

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

Use the binary digit test of §1 itself for $e(i,j)$. Every arrow goes from a
smaller numeral to a larger one, so strong induction on numerals proves the test
of §2. Two labels with exactly the same incoming arrows are equal, by uniqueness
of the old code.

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

The internal Choice proof of §5 already has a single set of candidates. It does
not supply the scheme just used. For this reason we do not assume the scheme in
the full reading.

### 8.2 Obtaining simultaneous witnesses

The companion paper
[Can We Choose All the Presentations?](../support/choosing_presentations.md)
defines a range $C$ of answer predicates by conditions on numerical tables. It
proves the following two facts by the formula substitution of §1.1.

1. A formula of numerals and predicates with parameters in $C$, its predicate
   quantifiers restricted to $C$, gives a predicate in $C$.
2. With the same restriction, every family of requests described in §8.1 admits
   one predicate $W$ in $C$ giving all its witnesses.

The crucial step is to retain enough rows from earlier tables to preserve the
chosen formula at all numerical arguments. The proof verifies directly that the
retained rows again form a table of the required kind.

**Theorem 7.** Under the proof convention of §1.1 there is an interpretation
satisfying every axiom of ZFC except Power Set. It satisfies the negation of
Power Set.

_Proof._ Perform every step of §§2–7 in $C$. In particular, induction on a
diagram and the existence of a match are tested in that range. A set variable is
still represented by one possible system through the predicate giving the
arrows.

The tests in §2 use only number and predicate quantifiers. Composition of
matches and the relation of having some match are predicates defined by
formulas, including the existential predicate quantifier in the latter.
Induction on labels with a property of all matching names uses (1) for the
formula giving that property. The copy operation in §3 uses a given table, so
the arrows of the result are defined by one formula with a table parameter.
Quantification over names translates one formula at a time by §3.1. There is no
truth predicate for the whole language among the required sets. The least-label
tests, finite lists and diagonal of §§4–7 likewise use induction and (1).
Finally apply (2) to the translation of each formula of Replacement as in §8.1.
The diagonal of §7 inside this domain disproves Power Set even for its own
subsets of $\omega$. $\square$

Nothing requires every possible predicate in the full reading to belong to $C$.
No requirement on the Observer has been added.

## 9. What was checked?

The [Lean guide](../lean/README.md#sets-from-possible-answers) gives the
declarations for §§2–7. The proofs use the space paper's numeral expressions.
They have no Lean axiom dependencies. They reason about predicates in the proof
and take classical case distinction as a hypothesis where used. The connection
to a reader is conditional on the scope of its answers. The transfer for
first-order formulas and the exact criterion for each instance of Replacement
are checked.

The order of logical dependence is as follows.

1. The numeral arithmetic of §1 uses finite expressions and their induction. The
   appendix uses that arithmetic, the pair code of §2, the permission in §1.1
   and the comparison laws of the space paper.
2. With this reader, §§2–7 and §8.1 prove the diagram results and reduce the
   full scheme of Replacement to a question about tables.
3. Only the arithmetic, coding and reader are needed to start §§1–4 of
   [the companion paper](../support/choosing_presentations.md). Its two
   conclusions about predicates are then used in §8.2 here. The application to
   sets at the end of that paper is a consequence.

The construction in the appendix and the proof about the restricted range in
§8.2 are written arguments. The starting arithmetic, the diagram theorems, the
appendix and the proof of simultaneous witnesses require no result about a
universe of sets. An axiom audit cannot turn the range of proof quantifiers into
an operation available to the Observer.

## Appendix. How do we supply the answers?

We give a direct proof of the reading used here. We need no representation of a
universe in a pre-existing space. We use the shares given by Equal Contribution
and Uniqueness of Collections in §§30–31 of the space paper. For a finite
expression $E$, its share for an individual is computed by averaging at each
pair. This uses only finite calculations. A nonnegative fraction is two numerals
with positive denominator. Multiply across to compare. Addition uses a common
denominator, multiplication multiplies the entries and halving doubles the
denominator. Signed differences can always be moved to opposite sides of a
comparison. These rules respect equality by multiplying through by the positive
denominators, using the arithmetic of §1.

### A.1 Asking for a position

Take three distinct labels A, B and X. Maintain endpoints $L,R$ beginning at
$T=(A,B)$ and $U=(B,T)$. Write $M=(L,R)$. Ask whether A strictly favors $M$ over
X. A yes selects the right half, with $M$ as the new left endpoint. Otherwise
take the left half. After two such questions trim to the middle half of the
remaining pair of endpoints. To trim, replace $L,R$ simultaneously by
$(L,(L,R))$ and $((L,R),R)$.

The first question of each round is the answer for that position, starting at
zero. To read position $i$, complete $i$ rounds and ask the first question of
the next round. The shares of B of the endpoints start at $1/2,3/4$. They stay
distinct and strictly ordered by averaging. Every alternative $M$ has a positive
share of B, no share of X and is distinct from A and X. The three participants
can supply A, B and X. This verifies Participation and legality along every
branch.

### A.2 Giving a comparison rule

Fix the desired condition $P(i)$. For calculations only, use a fractional
parameter $r$ and the mark

$$
m_r(E)=\text{share of B in }E + r\cdot\text{share of X in }E.
$$

In a calculation at $r$ compare the absolute differences of the marks from the
subject. A favors the middle over X just when the share of B of that middle is
less than $r$.

List every nonnegative fraction using the pair code for its numerator and
denominator minus one, with zero at the unused code. Write $q_i$ for the
fraction at $i$. Begin with the closed interval $[1/2,3/4]$. For round $i$ use
the following prescription.

1. Choose its right half if $P(i)$ and its left half otherwise.
2. If $q_i$ is at or below the middle of the chosen half, take the right half of
   that half. Otherwise take its left half.
3. Keep just the middle half of this last interval.

Every new closed interval lies strictly inside both chosen halves and misses
$q_i$. Every later interval is contained in it. To specify any finite number of
rounds we use induction, considering $P(i)$ and its negation at each step. This
gives a unique finite history for each length. The shorter history is the
initial part of any longer one. We have no need for a function selecting a
history at each length or a point in an infinite intersection.

For a permissible question the differences from the subject to the alternatives
have the form $f(r)=a+br$ and $g(r)=c+dr$ with signed fractional coefficients.
To compare $|f|$ and $|g|$ use the signs of $g-f$ and $g+f$, whose product is
$g^2-f^2$. A constant has fixed sign. Each nonconstant has just one fractional
root. A negative root is already outside our interval. Use a history past the
listed positions of the remaining roots. Each nonconstant factor has a fixed
strict sign throughout the resulting closed interval, and the smaller absolute
endpoint value is a positive lower bound for its magnitude. Evaluate at the
middle of that interval. Every longer history gives the same answer.

This defines the answer by **one formula on the written question**. It asks for
a finite history passing the stated checks and the indicated comparison there.
Every question has an answer, the answer is unique, and it respects equality of
total shares. Give no answer on a forbidden triple. On each of the reader's
first finitely many questions one can extend the history past the corresponding
round as well as past its root tests. It then gives exactly the prescribed
choices. Hence the first reply at round $i$ gives $P(i)$. A also strictly favors
X over B.

### A.3 Verifying the comparison laws

For any finite group of comparisons take a history long enough for them all.
Each is then answered by the same calculation at a fraction $r$ strictly between
$1/2$ and $3/4$.

- Reversing the alternatives reverses the comparison. Ordering absolute
  differences from a fixed subject gives Transitivity, including ties.
- For fixed alternatives the difference of the squared differences is linear in
  the subject's mark, since the two squared subject terms cancel. The value at a
  Collection of subjects is their average. This gives Agreement, including the
  strict case.
- A pair's mark is the average of its members' marks. This gives the tie in
  Balance.
- For Affinity, if two participants are distinguishable, include a
  distinguishing pair of questions in the finite group. Their marks must differ
  since equal marks give identical answers on common questions. Each member
  therefore strictly favors the pair over the other member whenever asked.
- To separate A from either B or X use alternatives $(A,X)$ and $T$. Their marks
  are $r/2$ and $1/2$. A prefers the first and B and X prefer the second. To
  separate B from X use $U$ and $(B,X)$. Their marks are $3/4$ and $(1+r)/2$. B
  prefers the second and X the first. Each question has distinct participants
  with three distinct representatives. For example with B as subject in the last
  comparison, $U$ supplies A and $(B,X)$ supplies X.

Stability requires an additional check. Suppose $|f|<|g|$. On the closed
interval for this question, both factors $g-f$ and $g+f$ have the same strict
sign. Take the smaller of their positive lower bounds, including the absolute
value of any nonzero constant factor. Call it $\delta$. Throughout that interval

$$
|g|-|f|=\min(|g-f|,|g+f|)\geq\delta.
$$

All marks are between zero and one by induction on expressions. After $k$
pairings starting at the subject and repeatedly pairing with the farther
alternative, the new difference is $(1-2^{-k})|g|$. Choose a positive $k$ with
$2^{-k}<\delta$. Taking $k$ greater than the denominator of a positive fraction
for $\delta$ suffices. The new difference is still strictly larger than $|f|$.
Thus the new alternative differs from the subject and the nearer alternative. It
retains a representative of the original farther one. Each intermediate pairing
is legal since the remaining share of the subject keeps its mark distinct from
the farther mark. A later history deciding the new question preserves the strict
comparison, as required.

This completes the check of a possible system. The proof uses only finitely many
applications of the predicate in any specified history. When $P$ itself
quantifies over possible systems, deciding those applications can be beyond the
Observer's powers. The logical permission at issue is exactly the one stated in
§1.1.
