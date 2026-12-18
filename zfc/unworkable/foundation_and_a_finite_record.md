# Foundation and a Finite Record

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose a system of Similarity answers on three individuals describes a model of
ZFC by the method of
[A System of Answers for Every Pattern](a_system_of_answers_for_every_pattern.md).
Record any finite number of the comparisons. Give us also any finite list of
names of sets. We produce a second lawful system preserving the record, the
entire equality relation and the entire membership list of each named set. The
new membership satisfies every axiom of ZFC except Foundation. Exactly one
object belongs to itself, and that object is its own singleton.

If the record includes a report that Foundation holds, we preserve that report
too. This gives a test of the distinction between reading a report and proving
that it is correct. The existence of the starting model remains a hypothesis.

## 1. A question about a pattern

Two people give the same answers to every question we have asked about their
sets. For the sets on a list we specify, they even agree on the answer to "Does
$x$ belong to this set?" for **every** $x$, including those we have never
mentioned. They agree on which names denote the same object. Can they disagree
about whether some set belongs to itself?

We give an example conditional on the existence of a model of ZFC on finite
writings. There are two different finiteness requirements here.

1. The Observer can record finitely many comparisons between individuals and
   Collections. A comparison may be one step in any adaptive procedure.
2. A name for each set is a finite writing. There is no bound on the size of
   names or on how many members a set can have.

We first change membership in an arbitrary model. Then we show how to realize
the change while preserving all the recorded comparisons. The first step works
even when the sets to protect are the members of an infinite set in the model.

## 2. Exchanging the members of two sets

We use the pure first-order language of equality and membership. We allow
different names for the same object. All the following equalities, including the
exceptions in a definition by cases, use equality of objects.

**Theorem 1.** Suppose $M$ satisfies ZFC and $C$ is any set in $M$. There is
another interpretation on precisely the same names, with precisely the same
equality, satisfying the following conditions.

- The members of every $x\in C$ are unchanged.
- Extensionality, Empty Set, Pairing, Union, Power Set, Infinity, Choice and
  every instance of Separation and Replacement still hold.
- Foundation fails. Exactly one object is a member of itself. It has no other
  members.

_Proof._ Take an inductive set $I$ in $M$ and put

$$
b=I\cup C,\qquad c=\{b\}.
$$

In $M$, Foundation applied to $\{u,v\}$ rules out $u\in v$ and $v\in u$
together, even when $u=v$. Thus $b\notin b$. Also $c\notin b$ since $b\in c$. In
particular $b$ and $c$ are distinct. Let $J$ exchange $b,c$ and fix everything
else. Define

$$
x\in' y \quad\Longleftrightarrow\quad x\in J(y).
$$

The names of the elements on a membership list stay where they are. Only the
owner of the list changes.

| Object             | Old members            | New members            |
| ------------------ | ---------------------- | ---------------------- |
| $b$                | Elements of $I$ or $C$ | $b$ alone              |
| $c$                | $b$ alone              | Elements of $I$ or $C$ |
| Every other object | Its original members   | Its original members   |

Every member of $I$ or $C$ is fixed by $J$. In the new interpretation $b\in' b$
and $c\notin' c$. All other objects still fail to belong to themselves. The only
candidate for an element of $b$ disjoint from $b$ is $b$ itself. That candidate
fails. This refutes the actual sentence of Foundation.

It remains to check all the other sentences.

### 2.1. Formulas and the two schemes

$J$ has an explicit graph. The value of $J(x)$ is $y$ just when

$$
(x=b\land y=c)\ \lor\ (x=c\land y=b)\ \lor\
(x\ne b\land x\ne c\land y=x).
$$

The cases on equality are available in $M$ by
[the deduction using two sets](choosing_from_two_sets.md). The graph is
single-valued up to equality in $M$, and $J(J(x))=x$. We can therefore write any
new formula as an old formula with parameters. Replace each membership test by
the displayed definition of $\in'$, using the graph to eliminate the term
$J(y)$. Keep equality, connectives and quantifiers. Induction on the written
formula verifies the translation.

For Separation on $a$, separate in $M$ on $J(a)$ using the translated test. If
the result is $d$, return $J(d)$. For Replacement the translated relation is
total and single-valued on $J(a)$ exactly when the original new relation is
total and single-valued on $a$. Form its image $d$ by old Replacement and return
$J(d)$. Only finitely many parameter places occur in each matrix. The Lean
proofs check the binding of both the input and output and the closure of both
schemes over parameters.

### 2.2. Elementary operations

If two objects have the same new members, their images by $J$ have the same old
members. Old Extensionality and $J(J(x))=x$ imply their equality. The new empty
set is $J(\varnothing)$ and the new unordered pair of $x,y$ is $J(\{x,y\})$.

Write $J[d]$ for the old set of the images under $J$ of the old members of $d$,
obtained by old Replacement. Then

$$
\bigcup' a=J\left(\bigcup J[J(a)]\right),\qquad
\mathcal P'(a)=J\left(J[\mathcal P(J(a))]\right).
$$

Indeed, for Union the witnesses $y$ have to belong to $J(a)$, and the members
contributed by $y$ are the members of $J(y)$. For Power Set an object $x$
qualifies just when $J(x)\subseteq J(a)$. Taking images gives exactly those $x$,
because $J$ is its own inverse.

$J(I)$ is inductive in the new interpretation. Its members are exactly the old
members of $I$. Each has its old membership list, including the empty set and
every successor required by the sentence of Infinity.

### 2.3. Choice

Suppose every new member $x$ of $a$ has a new member. In old membership this
says each element of $J[J(a)]$ is nonempty. Apply the starting model's sentence
of Choice to this family, obtaining an old graph $g$. We want a new graph
assigning to $x$ the old value of $g$ at $J(x)$.

Ordered pairs themselves depend on membership. With primed braces denoting the
new unordered pairs, write

$$
(x,y)'=\{\{x,x\}',\{x,y\}'\}'.
$$

We can recover both coordinates. The first belongs to both inner sets, one of
which is a singleton. Once the first coordinates agree, equality of the two
outer sets forces equality of the second coordinates. In detail, each second
coordinate must equal the other or equal the common first coordinate. If one is
the first coordinate, the other must be too.

For $x\in J(a)$, form the new pair $(x,y)'$ where $y\in J(x)$ and the old pair
$(J(x),y)$ belongs to $g$. This prescription is an old formula and has exactly
one output up to equality. Old Replacement gives a set $d$ of precisely these
new pairs. Take $J(d)$ for the new graph. Every entry has the prescribed form.
Recovery of coordinates and uniqueness in $g$ prove uniqueness at every input.
This proves the graph sentence of Choice.

Finally, all these operations used objects whose membership tests are already
represented by names in $M$. To transfer quantifiers back to names, each time we
need a name for one object we use the existential assertion that it has one.
This finishes the proof without selecting representatives simultaneously.
$\square$

## 3. What a record protects

Return to three distinct individuals $A,B,C$. Here $C$ is the third individual.
Let $r$ be a pattern indexed by finite writings, with a yes or no answer at each
writing. Denote by $S(r)$ the lawful system constructed in
[the preceding paper](a_system_of_answers_for_every_pattern.md). Its reader can
recover $r(u)$ at any writing $u$ by finitely many Similarity comparisons. Two
facts about that construction matter here.

- Each writing has a unique numeral label. Both parts of a bracket have strictly
  smaller labels than the bracket. The address for $i\in j$ is a bracket
  containing the bracket $[i,j]$.
- From a finite record $R$ of comparisons we can compute a bound $k$. If $r$ and
  $q$ agree on all labels below $k$, then $S(r)$ and $S(q)$ agree on whether
  they extend $R$. This works for strict replies and ties, including comparisons
  never used by the reader.

Decode equality and membership by asking the reader at the corresponding atomic
addresses. Evaluate a compound formula on the resulting structure by the
ordinary rules for its connectives and quantifiers.

**Theorem 2.** Suppose the decoded structure of $S(r)$ satisfies ZFC. For any
finite record $R$ from $S(r)$ and any further bound $n$, there is another
pattern $q$ with the following properties.

1. $S(q)$ is lawful, extends $R$ and gives a definite output at every address.
2. Equality agrees everywhere. For every name $j$ of label below $n$, the answer
   to $i\in j$ is unchanged for every $i$.
3. The decoded structure of $S(q)$ satisfies all the other ZFC axioms and fails
   Foundation as in Theorem 1.

_Proof._ Use the bound $d=k+n$. In the old model there is a set containing every
object with a name of label below $d$. Start with the empty set and adjoin the
object at each successive label, using Pairing and Union. This induction is on a
finite numeral outside the model. It does not require an internal list of all
the names.

Apply Theorem 1 to protect the elements of that set. Denote the resulting
structure by $N$. Each formula on $N$ has a yes or no case by its translation to
the old model. Define $q$ to agree with $r$ below $d$, and at all remaining
addresses use the pattern reporting truth in $N$ from the preceding paper.

The higher atomic addresses now give exactly $N$'s answers. The lower ones
already did. For equality this follows from unchanged equality. For membership
the label of $j$ is smaller than the label of the address for $i\in j$. So every
such $j$ was protected. Thus the structure read from $S(q)$ agrees with $N$ at
all atoms, hence on every formula. The bound on the record gives the required
agreement on comparisons. $\square$

The proof works with any number of additional individuals in the stock used for
the construction. It places no limit on which of them occur in the finite
record.

## 4. When a single lookup does suffice

There are two ways to ask about Foundation in this encoding.

- Evaluate the sentence using the decoded membership relation.
- Ask the reader for the bit stored at the address of the whole sentence.

Start with the pattern that reports the truth of every formula in a model of
ZFC. The lookup of Foundation gives a yes. Record the comparisons on the
successful branch of that lookup. Every system extending this record gives the
same yes, since the next question depends only on earlier answers. In
particular, every such system **whose reports are all true of its decoded
structure** has a membership relation satisfying Foundation.

But Theorem 2 gives a lawful extension of exactly this record whose decoded
structure violates Foundation. Its report on Foundation is false. The same
argument applies to any finite comparison tree accepting the starting system.
Follow its successful branch and preserve just that record. Therefore no such
acceptance by itself certifies Foundation, even with the guarantee that all the
other axioms hold.

This argument concerns a specified encoding and what finite observations can
establish. It leaves open proofs by other means that a particular pattern tells
the truth. In particular, we have used a model satisfying ZFC as the **input**
to a conditional theorem. We have neither derived that input from the space
axioms nor assumed its existence as a new axiom.

The [Lean proofs](../lean/README.md#foundation-and-a-finite-record) check
Theorem 1 against the written ZFC sentences, Theorem 2 against the finite reader
and all the space laws, and the two conclusions about a lookup of Foundation.
The exchange uses no arithmetic. Numeral labels and the finite ratio
calculations enter in the comparison construction.
