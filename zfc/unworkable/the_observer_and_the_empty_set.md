# The Observer and the Empty Set

_Written by OpenAI Codex under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Suppose we let the Observer stand for the empty set. Can the first Entity stand
for the set whose only member is the Observer? Yes. We give a test using only
Difference that works for this first step. With two created Entities every such
test either gives up Extensionality or admits a short membership cycle. Reading
the parts of a Collection as its members produces a cycle too.

We then try the interpretation by ordinal writings. It has exactly one
singleton, yet every numeral has a power set in the interpretation. We prove
both claims in a calculus whose proofs are finite writings.

## 1. What can be different from the Observer?

[Sections 2–4 of Space From Reason Alone](../../space/space_from_reason_alone.md#2-the-observer)
begin with an Observer $O$. An Entity $A$ can exist that differs from $O$. A
second Entity $B$ can differ from both.

Suppose we want to use $O$ as our name for the empty set. This is a proposal for
interpreting membership. It gives us

$$
\text{for every }z,\quad z\notin O.
$$

It leaves a particular question open. Is $O\in A$? If we declare that nothing
belongs to anything, we have a negative answer. Here is a positive answer using
just the information in the first paragraph.

$$
x\in y \quad\Longleftrightarrow\quad x=O\ \land\ y\ne O.
$$

Both answers agree on every Difference and on the emptiness of $O$. At the stage
with just $O$ and $A$, the positive answer gives two distinct sets with distinct
contents. We have $O=\varnothing$ and $A=\{O\}$. Neither belongs to itself. We
have not made $O$ a participant in a Similarity question or formed a Collection
with a repeated member.

We can say a little more. Suppose the only objects are $O$ and $A$. Require that
objects with the same members are equal (Extensionality), that $O$ is empty and
that $A\notin A$. If $O\notin A$ then $A$ too is empty, a contradiction. Thus a
test that decides $O\in A$ must answer yes. Without that decision we have proved
its double negation. Every member of $A$ equals $O$ in either case.

### 1.1 The second Entity

The same proposal gives $B=\{O\}$, so we have lost Extensionality. Could a more
ingenious definition using Difference work?

**Theorem 1.** Take the Observer and the current individual Entities, with their
actual identity as equality. Suppose two different individuals are present. No
membership formula using equality, the Observer as the only named object,
logical connectives and quantifiers over these objects can satisfy both
Extensionality and the exclusion of cycles of length one and two.

_Proof._ Interchange $A$ and $B$, leaving every other object fixed. Equality has
the same answers after this interchange, and the Observer stays fixed. Induction
through the formula preserves this fact. At a quantifier the possible inputs
correspond by the same interchange in both directions.

Consequently $A\in B$ is equivalent to $B\in A$. Neither can hold. Each object
outside the pair belongs to $A$ exactly when it belongs to $B$. Neither $A$ nor
$B$ belongs to either. Now Extensionality gives $A=B$. $\square$

Pairing and Foundation together exclude both cycles. If $x\in y$ and $y\in x$,
form the set with members $x,y$, allowing $x=y$. Foundation requires a member
disjoint from that set. Each candidate has a member in common with it.

The theorem works even if we drop the requirement that the Observer be empty.
Its restriction to Difference matters. A distinguished mark, for instance, could
let us tell $A$ from $B$.

## 2. Could we read membership off a Collection?

There is a second tempting route. If $(X,Y)$ is a legal Collection, let both $X$
and $Y$ belong to it. Allow as many additional members as we please. Require
only that two writings of the same Collection name the same set.

**Theorem 2.** With two distinct individuals, these requirements already force a
membership cycle.

_Proof._ Write

$$
P=(A,B),\qquad Q=(A,P),\qquad R=(B,P).
$$

All three are legal. In $P$ the two individuals have equal say. In $Q$ the say
of $A$ is greater, and in $R$ that of $B$ is greater. In particular $Q$ and $R$
differ and we may form $(Q,R)$. The contributions balance again. By
[Uniqueness of Collections](../../space/space_from_reason_alone.md#31-uniqueness-of-collections)
we have $(Q,R)=P$.

The writing $Q=(A,P)$ gives $P\in Q$. The writing $P=(Q,R)$ gives $Q\in P$.
$\square$

The Lean proof checks that the four formations are permitted and proves the
identity by regrouping. Even mapping the participants to names with a separate
equality test cannot fix this problem if the test respects regrouping and we can
substitute equals into membership. Identifying the two sets in the cycle just
gives a self-member.

We can still encode a set by a Collection. The test for membership must be free
to read the code in some other way.

## 3. Does set theory need a singleton of the empty set?

Yes. Consider the statement that $y$ has exactly one member, $x$.

$$
\forall z\, (z\in y\longleftrightarrow z=x).
$$

There are several ways to arrive at it. These are **conditional** deductions. We
keep each premise on the left of the deduction.

- From **Pairing**, use $x$ in both places. The answer to whether $z=x$ or $z=x$
  is exactly the answer to whether $z=x$.
- From **Infinity**, take an empty member $e$ of the inductive set and a
  successor $y$ of $e$ in that set. The test for membership in $y$ is $z\in e$
  or $z=e$. The first alternative is impossible, leaving $z=e$.
- Given an empty $e$, use **Power Set** and **Extensionality**. Every subset of
  $e$ has no members, so is equal to $e$. Conversely $e$ is a subset of itself.
  Thus the power set of $e$ has exactly the one member $e$.

In any case $e\in y$ by reflexivity, so $y=e$ would contradict emptiness. The
proof from Infinity needs no prior construction of pairs. It already gives both
objects.

[MembershipDeductions](../lean/ReasonZFC/Diagrams/MembershipDeductions.lean)
gives a proof language for these arguments. It has only logical and equality
rules. [TheFirstSingleton](../lean/ReasonZFC/Diagrams/TheFirstSingleton.lean)
contains the proof trees. In particular we have used no axiom of set theory to
introduce a rule of inference.

## 4. Which power sets can we actually prove exist?

Now change the interpretation. Use the
[ordinal writings](a_finite_proof_of_infinity.md#32-the-two-rules-for-membership)
with an empty name $E$, a wrapper $S$ and a separate name $W$. The numerals are
$E,SE,SSE,\ldots$. A numeral belongs to a later numeral, and all the numerals
belong to $W$. These are the only memberships.

Here $E$ plays the role suggested for the Observer. We can carry out this
interpretation using the writings alone. Identifying a writing with the Observer
would be an additional convention.

First look at $SE$. It has just one member $E$. Which of the available objects
are subsets of $SE$? Just $E$ and $SE$ itself. Both are in $SSE$ and there are
no other members of $SSE$. Thus in this interpretation

$$
\mathcal P(E)=SE,\qquad \mathcal P(SE)=SSE.
$$

At the next step a difference from ordinary set theory becomes visible. $SSE$
has members $E$ and $SE$. Could we keep just $SE$? Every nonempty object in the
interpretation contains $E$, so no available object has exactly $SE$ as a
member. The power set test quantifies over the available objects. It still
succeeds.

**Theorem 3.** In this one interpretation the following sentences have finite
proofs.

1. An object has a singleton if and only if it is empty.
2. An object has a power set if and only if it belongs to some object.

For every numeral $x$ its successor $Sx$ serves as its power set.

_Proof._ Only $E$ is empty. Its singleton is $SE$. Every singleton has $E$ as a
member since every nonempty object does. This proves the first sentence.

For the second, a power set of $x$ must contain $x$, since $x$ is a subset of
itself. Conversely suppose $x$ belongs to something. Then it is a numeral. We
show for every available $z$ that

$$
z\in Sx\quad\longleftrightarrow\quad z\subseteq x.
$$

From left to right, either $z=x$ or $z$ precedes $x$. In the latter case every
member of $z$ precedes $x$ by transitivity.

Suppose now $z\subseteq x$. If $z=W$ we would have $x\in x$. If $z=E$, then
$z\in Sx$. Otherwise $z=Su$ for a numeral $u$. Since $u\in z$, we have $u\in x$.
Adding the same wrapper preserves strict order, so $Su\in Sx$.

To check the last step directly, recall how the order marks are made. The first
rule marks $u\prec Su$. The second extends a mark $u\prec v$ to $u\prec Sv$. For
the first rule the shifted mark is $Su\prec SSu$, another use of the first rule.
For the second, apply the second rule to the shifted mark $Su\prec Sv$. The
proof tree carries out this argument by induction on the right-hand writing.
$\square$

The proof of the first sentence uses no induction rule. The proof of the second
uses structural induction. There is no set containing $W$, so the full axiom of
Power Set fails. Already at $SSE$ a particular instance of Separation would
demand the missing singleton.

## 5. What did the Observer supply?

Difference alone lets us make a useful first distinction. The difficulty with
extending it to two anonymous individuals is a symmetry. With Collections we
have more structure, but the regrouping rule obstructs a direct reading of
membership. With ordinal writings we can distinguish arbitrarily many objects
and even iterate power sets from empty. The restricted range of the subset test
explains why this success is compatible with missing a singleton.

The [proof index](../lean/README.md#the-observer-and-the-empty-set) separates
the arguments about proposed meanings from the deductions in the two formal
languages. None uses an axiom of Choice, an order of creation, or a numerical
representation of space. The results concern the specified interpretations. They
leave open other uses of the Observer's decisions.
