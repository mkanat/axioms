# Reading Membership from Finite Names

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose every set in a proposed interpretation has a finite name. Is there a
formula inside that interpretation that answers the question "Does the set named
here belong to the set named there?"

We prove that no such formula exists, even with parameters. The formula need
only work on the actual finite names. The interpretation may have additional
objects it regards as finite writings. A set can have many names and the
assignment of names to sets can be completely arbitrary.

The result already holds for a fragment of ZFC. The proof uses neither Choice
nor classical case analysis.

## 1. Two ways of reading a writing

Write $o$ for the blank and $[s,t]$ for a bracket. Suppose $f$ gives a set for
every finite writing, and every set has at least one such name. For example, one
might propose $f(o)=\varnothing$ and $f([o,o])=\{\varnothing\}$. We put no such
requirement on $f$.

There is a different way to read the same writing. We can form a code for it
**inside** set theory. We might decide to code $o$ by the empty set and a
bracket by the ordered pair of the two codes. These choices tell us how to write
down a question about $f$. They leave the value of $f$ entirely open.

Write $c(s)$ for the internal code of $s$. First take the alphabet constructed
in
[Recursion in a Proposed Interpretation](recursion_in_a_proposed_interpretation.md).
We will allow other encodings in §6.

**Theorem 1.** Suppose an interpretation satisfies Extensionality, Empty Set,
Pairing, Union, Power Set, Infinity and the Separation scheme. There is no
formula $R$ of membership and equality, even with parameters from the
interpretation, for which

$$
R(c(i),c(j))\quad\longleftrightarrow\quad f(i)\in f(j)
$$

for all finite writings $i,j$.

In particular the interpretation has no set of ordered pairs recording these
answers. We make no demand on answers for internal codes with no external
spelling. We do not require that $R$ recover the sets $f(i)$ themselves.

This is a restriction on **where** a proposed membership test can be expressed.
An external relation on finite names may perfectly well have an interpretation
as a model of set theory. For a conditional example see
[One Interpretation on Finite Writings](one_interpretation_on_finite_writings.md).

### 1.1 Why a direct diagonal does not settle it

Suppose the interpretation separates the codes $c(i)$ for which
$\neg R(c(i),c(i))$. Call the resulting set $D$ and take a name $d$ for it. What
we get is

$$
c(d)\in D\quad\longleftrightarrow\quad f(d)\notin D.
$$

We have no reason to identify $c(d)$ with $f(d)$. We need a way to pass from a
code to **a name for the object used as the code**. We will actually use a
marked copy of the code. This lets us find the right name using membership
questions alone.

## 2. Searching for a name

Write $S$ for the internal set of signs, with blank $\varnothing$ and bracket
$J$. Thus

$$
c(o)=\varnothing,\qquad c([i,j])=J(c(i),c(j)).
$$

On $S$ the bracket is given by a formula, it is injective in the pair of inputs,
and it never gives the blank. We call $c(i)$ a **literal** if $i$ is an actual
finite writing. The earlier construction of $S$ has no assumption that every
element of $S$ is a literal.

For $a\in S$ make the following three sets, where $m=\{\varnothing\}$.

$$
N(a)=\{\varnothing,\{a\}\},\qquad
L(a)=\{N(a)\},\qquad
H(a)=\{m,N(a)\}.
$$

The first is the marked copy we will use. It determines $a$ uniquely. It differs
from the empty set and from $m$. In particular $N(\varnothing)$ still has two
different members.

Make one record for each pair $a,b\in S$.

$$
\{L(a),H(b),N(J(a,b))\}.
$$

The three entries have different responses to two simple tests.

| Entry       | Contains $\varnothing$ | Contains $m$ |
| ----------- | ---------------------- | ------------ |
| $L(a)$      | no                     | no           |
| $H(b)$      | no                     | yes          |
| $N(J(a,b))$ | yes                    | irrelevant   |

All records together form a set $T$. To bound them start with $S$, which
contains the empty set. Apply the operation $X\mapsto X\cup
\mathcal P(X)$ three times. The result contains all three kinds of entries. Take
its power set and separate the records just described. This bound uses no image
of the external assignment $f$.

Take names for the following four objects.

$$
N(\varnothing),\qquad\varnothing,\qquad m,\qquad T.
$$

These four applications of the hypothesis that every object has a name need no
simultaneous selection for an arbitrary family.

Suppose we have names for $N(a)$ and $N(b)$. Ask for a record in $T$ and entries
in it meeting the three descriptions in the table. Require that the first given
object belong to the left entry and the second to the right entry. The first
object identifies the left input. The second cannot be $m$, so it identifies the
right input too. The output entry must be $N(J(a,b))$. Conversely the displayed
record works.

Every check in this search asks only about membership. For example, if $k$ is a
name for a proposed record and $t$ is the chosen name for $T$, check
$R(c(k),c(t))$. The reader has no need of a test for equality between the
**values** of two names.

## 3. Extra internal writings

A search within the interpretation might find names on which $R$ need not give
the expected answers. Restrict its variable names to a batch $B$ made as
follows.

Begin with the empty batch. The next batch $B^+$ retains all entries of $B$ and
adds the blank and $J(a,b)$ for every $a,b\in B$. To describe a batch internally
require $B\subseteq S$ and membership in **every** family containing the empty
batch and closed under this step on subsets of $S$. This is a first-order
formula. We quantify over sets in the interpretation.

Each batch is empty or is the next batch of some batch. Indeed, separate those
two possibilities from $\mathcal P(S)$. The resulting family contains the empty
batch and is closed under the step. Every batch therefore belongs to it.

Say a batch is **spelled** if every one of its entries is a literal. This last
condition belongs to the outside argument. It is never used in an application of
Separation.

**Lemma 2.** For any fixed external writing $i$ and any batch $B$, either
$c(i)\in B$ or $B$ is spelled.

_Proof._ Induct on $i$. An empty batch is spelled, and any next batch contains
the blank. For a bracket, take a predecessor of the nonempty batch. Apply the
induction hypotheses there to both inputs. If both are present then the bracket
is in the next batch. If the predecessor is spelled so is its next batch, since
a bracket of two literals is a literal. $\square$

Also, given a spelled batch and a particular external writing, we can extend the
batch to a spelled one containing that writing. For the blank take one step. For
a bracket first extend for one input, then for the other, then take one step.
This proves the assertion by induction, and lets us meet any finite list of such
requirements.

## 4. Which results are obtainable?

Fix a batch $B$. Write $\operatorname{Run}(B,s,x)$ for the statement that
internal sign $x$ is obtainable as a name at internal sign $s$.

Here is its full meaning. Require $\langle s,x\rangle$ to lie in every table
satisfying two closure rules.

1. At the blank put the code of the fixed name for $N(\varnothing)$.
2. Given names at $a$ and $b$, put at $J(a,b)$ every output of a successful
   search from those two names as in §2. Use $R$ for the membership tests. The
   proposed record and its three entries must have names from $B$. All input
   signs and the names used for them are in $S$.

The four fixed names of §2 are available throughout. All variables in this
definition range over objects of the interpretation. A table is read by
membership of ordered pairs. The
[closure conditions](../lean/ReasonZFC/Diagrams/ClosedNameTables.lean) are
formulas, including when $R$ is given by a formula with parameters.

**Lemma 3.** A result at the blank comes from the first rule. A result at a
bracket comes from the second rule with obtainable results at its two inputs.

_Proof._ Say a pair has a last step if it is the initial pair or arises by the
second rule from two obtainable results. Every pair with a last step is
obtainable. Separate the pairs having a last step from $S\times S$. This table
is closed, by the observation just made, and contains the initial pair. Every
obtainable pair is in it. The blank differs from every bracket and the two
inputs to a bracket are unique. $\square$

**Lemma 4.** Fix an external writing $i$.

1. In a spelled batch, every result at $c(i)$ is a literal $c(j)$ with
   $f(j)=N(c(i))$.
2. There is a particular such result obtainable whenever the batch contains a
   certain finite group of literals.
3. In any batch whatsoever, if there is a result at $c(i)$ then there is at
   least one such correct result there.

_Proof._ For item 1 induct on $i$. At the blank use the chosen name. At a
bracket apply Lemma 3. The two results used as inputs are correct by induction.
The remaining names have external spellings since the batch is spelled, so
correctness of $R$ applies to all tests. The table in §2 gives the claim.

For item 2 use the same induction, this time in the forward direction. For the
fixed pair of inputs take a name for the actual record and for each of its three
entries. Add those four literals to the requirements for the two inputs. The
record passes the tests in every batch meeting the requirements.

For item 3 apply Lemma 2 to each requirement of item 2. Either all are present,
so we have the particular result, or the batch is spelled, in which case item 1
applies to the given result. $\square$

## 5. The diagonal question

Use this formula $Q(s)$.

> There is a batch $B$ with at least one result at $s$, and for every $x$ with
> $\operatorname{Run}(B,s,x)$ we have $\neg R(x,s)$.

For a literal it has the exact meaning

$$
Q(c(i))\quad\longleftrightarrow\quad N(c(i))\notin f(i).
$$

For the forward implication, Lemma 4 gives a correct result in that very batch.
Apply the universal test to it. For the converse, take a spelled batch large
enough to have a result. Every result in it is correct, so all give the required
negative answer.

Now form $D$ by Separation. Include $N(s)$ for exactly those $s\in S$ for which
$Q(s)$ holds. We can bound these marked copies as in §2. Injectivity of $N$
gives

$$
N(s)\in D\quad\longleftrightarrow\quad Q(s)
\qquad(s\in S).
$$

Take an external name $d$ for $D$. We obtain

$$
N(c(d))\in D\quad\longleftrightarrow\quad N(c(d))\notin D.
$$

That is a contradiction, proving Theorem 1. $\square$

The existential and universal requirements in $Q$ refer to the **same** batch.
We would not have established the forward implication by using just one negative
answer from an arbitrary batch.

## 6. A different encoding

Suppose instead that $b(i)$ is any code assigned to each finite writing. We
require one formula $J'$ for assembling the codes, with

$$
J'(b(i),b(j),z)\quad\longleftrightarrow\quad z=b([i,j])
$$

for all finite $i,j$ and all objects $z$ in the interpretation. The blank code
is a parameter. There need be no set containing all the codes, and we need no
specification of $J'$ on inputs outside them.

**Theorem 5.** No formula $R'$ can give the answers of Theorem 1 on these
alternate codes either.

_Proof._ Describe a conversion table in which each pair $(s,z)$ has one of the
following justifications.

- $s$ is the blank and $z=b(o)$.
- $s=J(u,v)$ for $u,v\in S$. There are entries $(u,x),(v,y)$ in the same table,
  and $J'(x,y,z)$.

Use a formula saying there exists such a table containing a particular pair. For
each actual $i$, there is one with $(c(i),b(i))$. The blank needs one pair. For
a bracket, join the two earlier tables and adjoin one pair. Every earlier
justification remains valid.

Conversely, in any such table the output at $c(i)$ must equal $b(i)$. Induct on
the external writing. At a bracket use the uniqueness of its two inputs, then
the induction hypotheses, then the specification of $J'$. No assumption about
the table at other inputs is needed.

Thus we could convert both inputs and apply $R'$ by one formula, contradicting
Theorem 1. $\square$

**Corollary.** No binary operation expressed in the interpretation can generate
every set from one starting object by finite applications if its output is
unique up to the interpreted equality.

_Proof._ Take a proposed assignment of values to expressions by that operation.
Use the values themselves as the alternate codes $b(i)=f(i)$. The operator's
graph is $J'$ and ordinary membership would be $R'$. $\square$

## 7. Scope of the result

In
[One Interpretation on Finite Writings](one_interpretation_on_finite_writings.md),
we gave a specific external relation on writings. If the indicated consistency
and case conditions hold, the resulting structure satisfies ZFC. Theorem 5 then
applies to this very relation. No internal formula reads all its answers on the
specified codes. The existence of the external definition and this limitation
are compatible.

For reasoning about the space paper we have to keep track of the language of a
proposed rule. We can [compare two finite names](comparing_two_patterns.md). A
general membership rule between the named objects would have to do something
more. If we can translate that rule into a formula inside the proposed
interpretation, the theorems here exclude it. A rule consulting additional
answers whose relation cannot be expressed there is outside that argument.

The [Lean proofs](../lean/README.md#reading-membership-from-finite-names) work
under the fragment hypotheses in Theorem 1. All uses of Separation within the
proposed interpretation have formulas in the pure language. No assertion of
existence of such an interpretation, no set of all external names, and no
standardness of the internal signs are used as foundational premises.
