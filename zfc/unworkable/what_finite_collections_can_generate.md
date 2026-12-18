# What Finite Collections Can Generate

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

We can [compare two patterns](comparing_two_patterns.md) with three individuals.
Four allow disjoint pairs of endpoints. Five allow a separate subject as well.
Could enough starting points let us describe every set by forming Collections
and comparing them?

Here is a test of that proposal. Assign any sets to the individuals. At each
legal grouping, use a formula to specify the result from the values of the two
participants. Comparisons may decide which formula to use from any fixed finite
list. We exhibit a family these constructions miss, however the comparisons are
made. Even supplying an entire set of missing objects as new starting values
leaves another omission.

The argument uses only a fragment of the proposed set theory. It assumes no
Choice, classical case analysis or correctness of an external set theory.

## 1. Two roles for a comparison

Suppose that when we group $X$ with $Y$ we first compare patterns. Depending on
the answer, our rule for the **meaning** of this grouping might give one of

$$
\{x,y\},\qquad x\cup y,\qquad \mathcal P(x)
$$

where $x,y$ are the meanings of $X,Y$. These are examples of operations in the
proposed set theory. We allow any finite list of operations expressible there.
The rule choosing among them can consult any information at all.

A different proposal is to have a whole pattern of answers **be** the result,
without a rule on $x,y$ that specifies the resulting set. The distinction is
important. Our argument treats the first proposal. It will identify a particular
step where the second needs a separate investigation.

**Theorem 1.** Suppose a proposed interpretation satisfies Extensionality, Empty
Set, Pairing, Union, Power Set, Infinity and Separation for formulas of
membership and equality. Parameters are allowed.

Take any finite stock of individuals and any assignment $f$ of values in that
interpretation to legal descriptions. Fix a finite list of formulas $R(x,y,z)$.
For every permitted grouping $(X,Y)$ suppose at least one formula on the list
has the following property, for all $z$.

$$
R(f(X),f(Y),z)\quad\longleftrightarrow\quad z=f((X,Y)).
$$

Then for any set $B$ and any proposed value $O$ for the Observer, there is a set
$v$ outside $B$, different from $O$ and different from $f(X)$ for every legal
description $X$.

A formula need only work on inputs where it is used. Different occurrences with
the same two input values can use different formulas. No computational bound is
imposed on the decision. No operation has to give a value on two identical
participants. In fact, we do not even need the additional requirement that
descriptions equivalent by regrouping receive equal values.

## 2. What we allow at a single step

Work in the proposed interpretation. All equalities below are its own
equalities. Let $G$ be a set of starting objects and $H$ a set of labels. One
formula $R(t,x,y,z)$ says that label $t$ allows result $z$ at inputs $x,y$. For
a fixed $t,x,y$ we can use the step with output $z$ when

$$
t\in H,\qquad R(t,x,y,z),\qquad
\forall w\, (R(t,x,y,w)\to w=z).
$$

A **construction** is a finite tree. Its leaves come from $G$. Each fork uses a
step of the displayed kind on the results of its two subtrees. Allow
substitution of equals throughout.

We can take $G,H$ to be any sets in the interpretation, even sets it regards as
infinite. This gives a stronger test than limiting the Observer to existing
points. A construction still uses only finitely many of the available objects.

**Theorem 2.** For every $G,H,R$ there is a set $C$ of codes and a subset $D$ of
$C$ with the following property. For every construction with value $v$ we can
exhibit a code $s\in C$ for which

$$
s\in D\quad\longleftrightarrow\quad s\notin v.
$$

We prove this without assuming any set containing all the values of the
constructions.

## 3. A fixed space of descriptions

Recall the [internal signs](recursion_in_a_proposed_interpretation.md). In the
proposed interpretation there is a set $S$ with a blank $o$ and an operation $J$
on pairs of signs. The operation is expressible by a formula, its two inputs are
recoverable, and it never gives $o$.

Think of $o$ as the empty path. Prefix a left or right instruction by writing

$$
L(i)=J(o,i),\qquad R'(i)=J(J(o,o),i).
$$

These operations are injective and their ranges are disjoint. We will record a
tree by the paths to its leaves, with a label at the end of each path. Put

$$
A=G\cup H,\qquad C=\mathcal P(S\times A).
$$

A leaf labeled $a$ has code $E(a)=\{\langle o,a\rangle\}$. To join two codes
$p,q$, put

$$
F(p,q)=
\{\langle L(i),a\rangle:\langle i,a\rangle\in p\}
\ \cup\
\{\langle R'(i),a\rangle:\langle i,a\rangle\in q\}.
$$

Use Separation on $S\times A$ to form this set. The product itself can be
separated from $\mathcal P(\mathcal P(S\cup A))$ using
$\langle i,a\rangle=\{\{i\},\{i,a\}\}$. We have used no Replacement.

A joined code never has an entry at the empty path. We recover $p$ by testing
addresses with prefix $L$, and $q$ by testing addresses with prefix $R'$. For a
step we need to store its label too. Write

$$
T(t,p,q)=F(E(t),F(p,q)).
$$

Thus $T$ is injective in all three inputs and its code cannot be a leaf. For
example, joining two leaves $x,y$ using label $t$ gives exactly three entries.

| Path        | Entry |
| ----------- | ----- |
| $L(o)$      | $t$   |
| $R'(L(o))$  | $x$   |
| $R'(R'(o))$ | $y$   |

Even if many trees have the same value, we can reason about the particular
construction that gave it. The paths and labels belong to its description. They
need not be members of its value.

## 4. Which values can a code have?

Use a table $g$ of ordered pairs of codes and values. Require that whenever
$\langle s,z\rangle\in g$, one of the following holds.

- $z\in G$ and $s=E(z)$.
- $s=T(t,p,q)$ for $t\in H$ and $p,q\in C$. There are entries
  $\langle p,x\rangle,\langle q,y\rangle\in g$ with $R(t,x,y,z)$.

Write $V(s,z)$ if some such table contains $\langle s,z\rangle$. This is a
formula in the proposed interpretation. It quantifies over a table, its entries
and the witnesses in the second clause. The test uses the given formula $R$. It
never asks whether there exists an external finite construction.

We impose no condition of uniqueness on a table. It might have entries which
justify each other in a circle. This is why we need the following lemma.

**Lemma 3.** Every actual construction with code $s$ and value $z$ has $V(s,z)$.
For every $w$ with $V(s,w)$, we have $w=z$.

_Proof._ Induct on the construction. At a leaf use a table with just the one
entry. In any other table an entry at that leaf must have the same value, since
a step code cannot be a leaf and the leaf label is recoverable.

At a step, take the union of the two tables for the subtrees and adjoin the pair
for the step. All earlier entries retain their justifications. The new entry
uses the two specified inputs.

Conversely, an entry for this step in any table must use the prescribed label
and both prescribed input codes, by injectivity of $T$. The same table witnesses
$V$ at those inputs. By induction the two values are the intended ones.
Uniqueness at this application of the rule forces the output. $\square$

This is the only induction needed for the lemma. In particular we never assumed
that all internal signs have external finite spellings, or that every table is
built up from the bottom.

## 5. The missing family

Separate this subset of $C$.

$$
D=\{s\in C:\forall w\, (V(s,w)\to s\notin w)\}.
$$

Take the code $s$ of a construction giving $v$. If $s\in D$, apply the test to
$V(s,v)$. If $s\notin v$, every result at $s$ equals $v$ by Lemma 3, so
$s\in D$. This proves Theorem 2. $\square$

No construction gives $D$. Otherwise we would have a proposition $P$, namely
$s\in D$, with $P\leftrightarrow\neg P$. The forward implication gives $\neg P$
and the reverse then gives $P$.

Adding a set $B$ of new starting objects means replacing $G$ by $G\cup B$. Every
old construction still works. The new missing family cannot belong to $B$, since
each member of $B$ now has a one-leaf construction. In particular no set
contains all the omissions of the original rules.

## 6. Back to the individuals

_Proof of Theorem 1._ Store the values of the individuals by adjoining one
singleton at a time. Include $O$ and every member of $B$ among the starting
objects. Repetition of a value causes no problem.

A finite list of formulas can be expressed using one formula with a label. To
add a formula $Q$ to a previous list, give it label
$\langle\{\varnothing\},\varnothing\rangle$ and replace each previous label $t$
by $\langle\varnothing,t\rangle$. The two kinds are disjoint. Apply $Q$ in the
first case and the old formula at $t$ in the second. The new labels form a set
by Pairing, product and union. Begin with a rule having no results.

Induction on the [legal descriptions](writing_the_space_axioms.md) now shows
that each $f(X)$ has a construction. An individual is an initial value. When the
two participants are distinct under the paper's rules and a grouping is made,
use the label of a formula which gives the required value. The proof only needs
a label for the present step. It requires no simultaneous choice of labels for
all possible groupings.

Theorem 2 gives a missing family. It is outside $B$ and differs from $O$ as well
as from the value of every legal description. $\square$

## 7. What would evade this proof?

Suppose two patterns are compared to decide which of three formulas applies. The
table only needs to check the formula indicated by the label. It need never
reconstruct the comparison that led to the decision.

If a proposed value is determined by an entire system of comparisons, one must
ask how it enters the table in §4. An external assignment of values without any
such formula is outside this proof. In particular, a new proof about a family
might get its meaning through a rule which is unavailable in the proposed set
language. We would still have to justify the use of that family as a set and the
further operations on it.

The [Lean proofs](../lean/README.md#what-finite-collections-can-generate) treat
the set axioms in the hypotheses as a test of a proposed interpretation. They
are not added to the space axioms. The result complements
[Reading Membership from Finite Names](reading_membership_from_finite_names.md),
which restricts a formula for membership even when the assignment of values to
names is arbitrary.
