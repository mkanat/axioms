# Recursion in a Proposed Interpretation

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose a proposed interpretation of the sets has succeeded in proving a few of
the set axioms. Could it inspect our proofs? Perhaps the interpretation has
quite different natural numbers from ours. Perhaps we cannot choose one name for
each of its sets.

We construct an alphabet inside the interpretation and prove a recursion theorem
on its signs. We use no arithmetic, ordering of the signs or given history of
earlier values. Each use of Separation has a formula of the pure language of
membership. The argument is checked in Lean.

## 1. Which direction are we reasoning in?

[Three individuals](a_finite_proof_of_infinity.md#1-how-many-questions-are-there)
suffice for infinitely many distinct Collection questions. One interpretation
using finite writings gives a proof of Infinity. It fails at Pairing. Other
interpretations have different successes and failures. How can we test a
proposed proof of **all** the axioms without committing to a particular
interpretation?

The
[proof rules](limits_of_proofs_about_possible_answers.md#2-a-calculus-we-can-read)
under consideration operate on signs. A sign is a blank or two signs in
brackets. In [one model of the rules](a_model_for_the_proof_rules.md) every
definable reading of an alphabet has a limitation. No definable predicate closed
under the rules can omit a certain mark $g$. If the proposed set axioms allow us
to build such an alphabet and predicate there, we get a contradiction.

Here we prove the alphabet and recursion part of that argument. We reason
conditionally throughout. Grant the proposed interpretation the following
statements, expressed with its own membership and equality.

- Extensionality, Empty Set, Pairing, Union, Infinity and Power Set.
- Separation for each first-order formula of membership with parameters.

We want to see what these commitments would entail. Nothing proved from them
here is used as evidence that the space axioms imply them.

### 1.1 What can we write as a set?

A name is any description that qualifies as a set in the interpretation. Two
names designate the same value if they have the same members. Extensionality and
substitution of equals make membership independent of the particular names.

In the formal check a value is a membership test on names **with a proof that
some name already has this test**. A formula giving a unique value need not
provide a unique name. For example, if exactly one value $x$ satisfies $P$, we
can use the test

$$
u\longmapsto\exists x\,(P(x)\land u\in x).
$$

It gives the same answers as an existing name by existence and uniqueness.
Likewise a set described by listing its members needs a proof that some name in
the interpretation has exactly those members. This requirement is important even
when a membership test is very easy to write in Lean.

We will use an operation as a term in a formula if we have a formula for its
graph. For example the graph of $x\mapsto\mathcal P(x)$ is given by

$$
\forall t\,\big(t\in y\leftrightarrow\forall z\,(z\in t\to z\in x)\big).
$$

Power Set gives existence. Extensionality gives uniqueness. We can test
membership of a term in another term by asking for two values satisfying their
graph formulas and testing membership there.

At each use of Separation the checking argument supplies the syntax of a formula
and verifies its meaning for every input. This prevents the argument from taking
an arbitrary predicate of the checking language and assuming the corresponding
subset exists in the interpretation.

## 2. Signs without arithmetic

**Theorem 1.** There is a set $F$ with a distinguished blank $o$ and a definable
operation $J$ from two members of $F$ to a member of $F$. A bracket $J(x,y)$ is
different from the blank. It determines both $x$ and $y$. Every property given
by a formula with parameters that holds at the blank and is preserved by
bracketing holds throughout $F$.

### 2.1 Two marks for each label

Let $o=\varnothing$ and $Sx=x\cup\{x\}$. Take an inductive set from Infinity.
Keep just its transitive elements, those $x$ such that every member of $x$ is a
subset of $x$. Call the resulting set $I$. It contains $o$. If $x$ is
transitive, every member of $Sx$ is a subset of $x$, so $Sx$ is transitive as
well. Thus $I$ is closed under $S$. Also

$$
\bigcup Sx=x
$$

for $x\in I$, since $x$ itself is one of the sets in this union. So $S$ is
injective there. No successor is empty.

Use the members of $L=\mathcal P(I)$ as labels. For $t\in L$ put

$$
A(t)=\{u\in I\mid\exists z\in t\;(u=Sz)\},\qquad
B(t)=A(t)\cup\{o\}.
$$

For $z\in I$, the label $A(t)$ contains $Sz$ exactly when $t$ contains $z$. The
same holds for $B(t)$. Hence both maps are injective. The presence of $o$
distinguishes their ranges.

We want to leave one label unused. Use $B(A(t))$ for a left entry and $B(B(t))$
for a right entry. Both kinds of label contain $o$, so neither is the empty
label.

### 2.2 Recovering the two inputs

For $x,y\in\mathcal P(L)$ form

$$
J(x,y)=\{o\}\cup\{B(A(t))\mid t\in x\}\cup\{B(B(t))\mid t\in y\}.
$$

This is Separation within $L$. For an input label $t$, the test
$B(A(t))\in J(x,y)$ recovers $t\in x$ and the test $B(B(t))\in J(x,y)$ recovers
$t\in y$. The extra label $o$ ensures even $J(o,o)$ is nonempty.

Separate in $\mathcal P(L)$ the values belonging to every set that contains $o$
and is closed under $J$. Call this set $F$. It contains $o$ and is closed under
$J$. If a property as in Theorem 1 is given, the subset of $F$ satisfying it is
also such a closed set, by Separation. Hence that subset contains $F$. This
proves induction and Theorem 1. $\square$

For example, every sign is blank or has the form $J(a,b)$ with $a,b\in F$. This
follows by induction using that very formula. We have no reason to identify all
of $F$ with the finite expressions we can write outside the interpretation.

## 3. A table for a rule

Let $Y$ be any set of possible column labels. A table $G$ is a subset of
$F\times Y$. Write $G(x,y)$ for membership of the ordered pair. A row can record
arbitrarily many positive answers. For example, $Y$ can be a set of assignments,
and the row at a formula can give its truth at each assignment.

Use the ordered pair $\langle x,y\rangle=\{\{x\},\{x,y\}\}$. The first component
is the unique common member of the members of the pair. Its union gives
$\{x,y\}$, which together with $x$ determines $y$, including when the two
entries are equal. Separation within $\mathcal P(\mathcal P(F\cup Y))$ gives the
product.

A rule is a formula $R(x,G,y)$, possibly with parameters. We require the
following condition on the rows it can read. If two tables agree on all columns
in $Y$ at the children and grandchildren of $x$, the rule gives the same answer
at $x,y$ for both tables, for every $y\in Y$. Here the children of a bracket are
its two parts and the blank has no children. We require this agreement condition
even for arbitrary sets used in the table position, reading just their entries
on the product.

The use of grandchildren is convenient for syntax. For instance, in the writing
$J(t,J(p,q))$ the first sign $t$ can indicate conjunction. The two formula codes
$p,q$ are then the children of the second part.

**Theorem 2.** For every such rule there is exactly one table $G$ satisfying

$$
G(x,y)\;\longleftrightarrow\; R(x,G,y)
\quad(x\in F,\ y\in Y).
$$

### 3.1 Agreement

Call a domain $D$ downward closed when inclusion of a bracket of two signs
entails inclusion of both signs. Call $D,H$ good if $D$ is downward closed and
the equation of Theorem 2 holds with $H$ at every sign in $D$. Entries of $H$
outside $D$ are unrestricted. These conditions are formulas.

Fix any two good pairs $D,H$ and $E,K$. Let $P(x)$ say that if $x$ is in both
domains, the rows of $H,K$ agree there. Induct on the formula

$$
P(x)\land\text{each child of }x\text{ satisfies }P.
$$

At the blank the rule reads no other rows. At a bracket the two induction
hypotheses give $P$ at the children and grandchildren. If the bracket is in both
domains then all those signs are in both domains by downward closure. So the two
rules have identical answers at the bracket. Goodness identifies their answers
with the two rows. This proves the inductive step.

### 3.2 Combining all the good pairs

By Separation in $F$, form the domain $D_*$ of signs included in some good pair.
By Separation in $F\times Y$, form the table $G$ given by

$$
G(x,y)\;\longleftrightarrow\;
\exists D,H\;\big((D,H)\text{ is good}\land x\in D\land H(x,y)\big).
$$

The domain is downward closed. For $x\in D_*$ take one witnessing good pair. By
§3.1 its table agrees with $G$ at $x$ and at all the children and grandchildren
of $x$. Thus its equation at $x$ also holds for $G$. The pair $D_*,G$ is good.

### 3.3 Why every row is present

Suppose all children of $x$ are in $D_*$. Add $x$ to the domain. Enlarge $G$ by
the entries at $x$ for which $R(x,G,y)$ holds, using Separation on the product.
This changes no row at an old input. Indeed the only such input that could be
affected is $x$, and if $x$ was already present its equation already held.
Furthermore, any entry of $G$ at $x$ already witnesses that $x$ was in $D_*$.

The new row therefore gives exactly $R(x,G,y)$. Every row now in the domain
reads only old rows, since the old domain was downward closed and already
contained the children of $x$. Hence the enlarged pair is good. By the
definition of $D_*$ it follows that $x\in D_*$.

Apply this argument first at the blank and then at every bracket of two signs in
$D_*$. Theorem 1 gives $D_*=F$. This proves existence in Theorem 2. Uniqueness
follows from §3.1 applied to two solutions on $F$. $\square$

## 4. What has been checked?

The [Lean files](../lean/README.md#recursion-in-a-proposed-interpretation)
verify both theorems for the explicit set sentences and the Separation scheme.
All conditions needed for induction and all new sets have the required formulas
or existence proofs. Theorems 1 and 2 use neither classical cases nor Choice. No
step needs Replacement, Foundation or an order on the signs.

This supplies an alternative to the arithmetic and iteration by numerical bounds
in
[the written inspection argument](limits_of_proofs_about_possible_answers.md#4-what-would-the-proposed-set-axioms-prove).
Its application to proof rules still requires specifying the actual rows,
verifying the restriction on what each rule reads, and checking every inference
against those rows.
