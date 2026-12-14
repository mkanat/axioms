# Space From Reason Alone — Mathematical foundations and constructions

This document formalizes the planned revision of
[Space From Reason Alone](space_from_reason_alone.md). Numbered sections below
belong to this document. The [ReasonSpace guide](lean/ReasonSpace/README.md)
lists the results checked in Lean and the arguments still given only here. The
[earlier Lean development](lean/ASSUMPTIONS.md) uses different assumptions.

<!--
Proof obligations for the revised Similarity and Collection axioms

The current §§2–7 and ReasonSpace use the earlier assumptions. A written
argument and individual Lean checks exist for the revision. The following
steps still need an end-to-end Lean proof.

1. At a finite stage use only existing Entities and finite unordered pairs.
   Identify descriptions with equal total participation by each Entity.
   Require three distinct participants and a selection of three distinct
   underlying Entities, one per role. Give exactly one answer to each
   permissible question. An unavailable question supplies no answer.
   Handle fewer than three Entities separately.
2. Define distinguishability by a change of answer when one role is
   replaced, with both questions permissible. Require Separation for
   distinct created Entities once there are three. Keep the two Balance
   clauses separate. A Collection is equally Similar to its two members.
   If the members are distinguishable, each favors the Collection over the
   other member. Test C, (A,B) and (C,(A,B)) explicitly.
   Unconditional strict preference would exclude an exact bisection.
3. Use Preservation and Grouping to compare changes of participation at
   a common starting list. Encode each finite diagram using positive
   contributions from every existing Entity. Prove that changes invisible
   under every permitted one-role substitution form a subgroup closed
   under halving. Prove the quotient is torsion-free and that the answers
   descend to it, including when distinct participants have the same effect.
4. Derive the two-tie case of Agreement, strict transitivity from Most
   Similar for three alternatives and Stability, interchangeability of
   ties, Symmetry and the Ordering. Justify every application of Stability
   with permissible finite groupings. Construct ReasonSpace.System and
   ReasonSpace.Stage from these results, including the common-context law.
5. Apply Stage.representation and Realization.proportional. Prove that a
   complete system on all finite groupings admits a Euclidean realization
   unique in its distances up to a common scale. Prove the converse
   for every finite configuration of distinct Euclidean points, allowing
   coincident Collection effects. Check exact thirds and continuation
   preserving old decisions. Derive the geometric meaning of pairing.
6. Verify the deletion counterexamples for Agreement, Preservation, each
   Balance clause, Separation, three-alternative Most Similar and Stability.
   Each model must satisfy all remaining rules at every finite nesting.
   This tests independence with the language and Grouping fixed. Minimality
   of the language, Grouping and the Observer's capabilities remains open.
-->

## 1. Statement of the problem

What geometry follows if an Observer can compare Entities and consider them
together? The target is a construction at every **finite** stage. The Observer
has no given ruler, background points, dimension, directions, coordinates,
numerical distances, or operation of adding lengths.

| Part of the argument | What is established                                                                                               |
| -------------------- | ----------------------------------------------------------------------------------------------------------------- |
| §§1–3                | Decisions and Ordering, joint comparisons, and the derivation of Balance, including the first two points          |
| §§4–7                | Euclidean representation of the entire system of answers, its converse, and uniqueness of the distance ratios     |
| §8                   | Tests for finite records, counterexamples to weaker claims, and the dimension determined by a system              |
| §9                   | Straightness, betweenness, the ruler, all starting triangles and exact thirds                                     |
| §10                  | Perpendicular axes, the first square, Flatness, Roundness, orientation and grids in any finite dimension          |
| §11                  | What fixes a position and how many comparisons can be necessary                                                   |
| §12                  | Existence of continuing constructions, what can be decided from earlier answers and the limits of the conclusions |

**Status of the claims.** An axiom specifies a choice of rules. A definition
fixes the meaning of a term. A construction specifies further decisions about
particular Entities. For each construction we need both a witness that the
decisions can hold together and a proof of what they force in every completion.
We establish consistency by models and derive consequences without assuming the
target geometry. We do not claim logical necessity or independence of every
axiom.

### 1.1 The Observer and a history of decisions

**Existence, Entities and Creation (assumptions).** There is a designated
Observer O. It has no location or point attributes in the formal language.
Initially $S_0=\varnothing$. At a creation step the Observer can introduce a
fresh Entity X different from O, replacing the set S by $S\cup\{X\}$. A point
means an Entity introduced this way. Between creation steps the Observer can
record decisions about existing Entities. The potential to take another step has
no prescribed finite bound. Section 12 proves that the geometric rules permit
such histories.

**Difference and Point Difference.** Freshness means X differs from each member
of S. Induction on creation proves pairwise distinctness at every stage. Two
creation steps witness the possibility of different Entities. This is the
distinction the proof uses. Existence of one Entity alone would not imply the
ability to introduce a second.

**Anonymity and No Imaginary Points.** Labels are variables for the existing
Entities. The grammar in §2 has no other point constants. By induction a joint
expression built at one stage has leaves only in S, even after overlapping
expressions are grouped. Every comparison mentions only such expressions. A
bijective relabeling carries a history to an equivalent history by applying it
at the leaves and transporting each decision. It preserves the rules because
none tests a label's name. In the proofs we may use arithmetic, limits and
representing vectors. A vector used to prove consistency does not thereby become
a point the Observer can refer to.

**Extension.** Continuing a construction preserves the decisions already made.
An extension of a complete stage restricts to the earlier system on the old
terms, including which effects agree. For a partial record only settled facts
are fixed. Discovering that a recorded comparison has a further consequence
changes no decision. This is a condition on a history, separate from Common
Context, which compares different pairs within a stage.

### 1.2 Logic, knowledge and freedom

The following definitions specify the mathematical use of these words. An
admissible record has at least one completion obeying the rules below. For such
a record, an answer is **forced** when it is defined and the same in every
completion. It is **undecided** when two completions give different answers. A
request is **blocked** if no extension can satisfy it. An inconsistent record
has no completion. We do not attribute knowledge to it by vacuous universal
quantification.

For instance, $e<f$ and $f<e$ leave no completion. In contrast, two admissible
but different answers to a new question represent a choice. Adding a decision
restricts the set of completions by intersection. Thus a forced fact persists in
every admissible continuation, and a previously impossible request concerning
the same fixed facts cannot be made possible by adding further constraints. A
failed request need not prevent some other request from succeeding.

**Knowledge, Freedom and a Logical Universe (values and intention).** The
Observer values the ability to settle questions and retain possible
continuations, and chooses to seek an admissible history. These premises
motivate the choice of rules. They provide no mathematical inference to a unique
geometry. The proofs below identify the particular rules that suffice. No claim
about all human thought or physical measurement is a premise.

## 2. Similarity and collections

### 2.1 From comparisons to an Ordering

**Similarity.** For three different points P, X, Y the available answers are
that P favors X, favors Y, or is indifferent. The degree of difference expresses
the reverse ranking of Similarity for this question. Initially this is a way of
recording an answer. For example P favoring X is written $PX<PY$.

**Symmetry (axiom).** Reversing the endpoints of a difference preserves its
degree in every comparison. Implement this by indexing differences by unordered
pairs of distinct inputs. Symmetry concerns the endpoints of one pair. It does
not require X and P to give the same ranking of other alternatives.

**Comparability of Difference (axiom).** For two distinct pairs e and f the
Observer can decide exactly one of $e<f$, $e\sim f$, $f<e$. Here $\sim$ denotes
a tie. Interchanging the order in which the question is read gives the same
decision. Disjoint pairs are allowed. Neither a self-pair nor comparison of a
pair to itself is an Observer question.

**Universal Similarity (derived).** For distinct P, X and Y the pairs $PX,PY$
are separate, so Comparability supplies the required question. The same argument
applies in every role. A finite record can leave its answer to be decided. A
complete system contains it.

**Transitivity (axiom).** For pairwise distinct differences e, f, g assume
$e<f<g$ implies $e<g$ and $e\sim f\sim g$ implies $e\sim g$.

**Ordering (theorem).** Extend the tie relation by syntactic identity for
bookkeeping. The resulting relation is an equivalence by tie transitivity. If
$e\sim f$ and $f<g$, the alternative $g<e$ would give $f<e$ and $e\sim g$ would
give $f\sim g$. Both contradict the given answers. Thus $e<g$. Reversing the
reasoning gives the other mixed rule. Consequently strict comparison is
well-defined on equivalence classes. It is transitive and total there. Write
$d(P,Q)$ for the class of $PQ$. This proves existence and uniqueness of the
Ordering for a complete table of decisions. Conversely any total order on the
classes gives all these laws. A strict cycle is impossible. For example,
consider a cyclic list of at least three distinct marks in which each mark
weakly favors its next neighbor over its previous neighbor. Symmetry and
Transitivity order the successive edge degrees weakly downward all the way
around, so every comparison must be a tie. There is no degree $d(P,P)$ and as
yet no arithmetic on degrees.

Counting only original points, one point gives no pair. Two give one pair and no
pair comparison. Three points give three pairs. There are $6+6+1=13$ labeled
weak orders, from permutations of three strict ranks, a single tied pair at
either end, or one triple tie. Up to relabeling there are four forms. Section 8
proves that all are possible. By contrast a triple of local answers giving
$AB<AC<BC<AB$ fails despite each answer in isolation being an available
Similarity decision.

### 2.2 Joint considerations

A **term** is an existing point or a finite joint consideration $J(P,Q)$. An
**effect** is what a term contributes to the comparisons in this system. The set
$E$ consists of the effects generated by the terms. Distinct points have
distinct effects. Equality of effects is a congruence for grouping and
substitution in all roles. Agreement on one question alone does not identify
effects.

An effect can participate in several terms, including two branches of one term.
The Observer groups distinct effects. If two subexpressions already give one
effect, keep it. In equations $J(P,P)=P$ abbreviates that convention. It creates
neither a duplicate nor a self-comparison. Variables below denote effects unless
explicitly restricted to points.

By Collection the rules of §2.1 apply to all effects. The old point comparisons
are their restriction to singleton terms. A group can give the same answer as
another group while differing in membership or internal relationships. Equality
of effects is stronger than sharing one answer. For example the two opposite
pairs in the first square will give the same joint effect. Neither pair creates
a point at the intersection of the diagonals.

A **complete system** gives compatible answers for every legal finite term at
this stage. A **record** lists some decisions. A record is admissible if it has
a completion. The Observer need never finish an infinite list. Requiring one
compatible completion for all finite questions is a substantive condition.
Section 8 gives a test for finite records.

### 2.3 The five collection axioms

1. **Collection.** Two distinct effects can be considered together. Their joint
   effect can enter any further question in the same way as an Entity. Any
   finite nesting is allowed. With two distinct points, at least three effects
   must be available. Section 3 proves precisely where the final clause matters.
2. **Grouping.** The two inputs contribute equally. Regrouping that preserves
   each contribution preserves the effect. Precisely, assign a point its unit
   vector of participations and assign a fork the half-sum of the lists below
   it. Two terms with identical lists give the same effect. This includes
   overlaps and the convention for a redundant fork. Different lists can still
   give the same effect. The lists are bookkeeping for equality of contributions
   in the proof. They are neither coordinates of points nor weights chosen by
   the Observer.
3. **Common Context.** For three distinct effects $P,Q,T$, $J(P,T)$ and $J(Q,T)$
   remain distinguishable and are more similar to one another than P and Q were.
   The resulting degree depends only on the original degree and preserves the
   full Ordering. In symbols, one strictly increasing function $F$ on degrees
   admitting a third context satisfies

   $$
   d(J(P,T),J(Q,T))=F(d(P,Q)),\qquad F(r)<r.
   $$

   This notation records order and equality only. The same $F$ works for
   different choices of T, even when the two differences being compared have no
   participant in common.
4. **Agreement.** For the same alternatives X and Y, if P and Q both favor X or
   are indifferent, $J(P,Q)$ favors X if either does and is indifferent
   otherwise. Exchange X and Y for the opposite direction. Apply this rule when
   the two input questions and the resulting question have distinct roles.
5. **Stability.** If P favors X over Y, put $T_0=P$ and $T_{i+1}=J(T_i,Y)$. For
   some finite $k\ge1$, P favors X over $T_k$. Only the successful comparison is
   required. Pass over a stage with $T_i=X$. There is no uniform bound on k.

The last rule allows a participant to judge a grouping in which it participates.
Section 3 also derives comparisons of this kind. A ban on all overlap between a
subject and an alternative would change the problem. No rule asks how similar an
Entity is to itself.

### 2.4 What is being assumed about grouping?

For example $J(A,J(B,C))$ gives A as much influence as B and C together.
Replacing this expression by $J(J(A,B),C)$ generally changes its effect. The
following regrouping preserves each contribution.

$$
J(J(A,B),J(C,D))=J(J(A,C),J(B,D)).
$$

This identity, commutativity and the redundant-fork convention suffice for the
list formulation. In the proof expand shorter branches to uniform depth using
redundant forks. The displayed identity interchanges two consecutive levels of
choices in the resulting tree. Bring any bit of a leaf address to the last
level, transpose one pair of siblings, and undo the level changes. This allows a
transposition along any edge of the cube of binary addresses. Such
transpositions generate every permutation, since any two addresses are joined by
a path. Equal lists can therefore be regrouped into each other. The expansion is
a proof about terms.

Lean checks
[the three laws from the list rule](lean/ReasonSpace/ReasonSpace/Grouping.lean#L18)
and
[the list rule from the three laws](lean/ReasonSpace/ReasonSpace/Grouping.lean#L173).

Equal contribution is a mathematical assumption. It supplies an operation with
the algebraic laws of averaging. The question still open at this point is what
kind of comparison can coexist with it.

## 3. The two-point test and the derivation of Balance

**Counterexample without the added clause.** Let A and B be the only effects and
let every term involving A give A. A term using only B gives B. This operation
is commutative, respects regrouping by contributions and permits arbitrary
nesting. There is one difference. No three distinct roles exist, so Common
Context, Agreement and Stability have no instances. The effect of the pair is A,
which cannot be the arithmetic mean of two distinct Euclidean points.

The failure concerns the joint operation. The single original difference alone
is realizable. With two original points the added clause amounts to requiring
that considering them together gives an effect distinct from both. Otherwise all
nestings still give one of the two inputs. With three or more original points
the clause is automatic.

**Lemma 1 (no absorption).** With at least three effects, $J(A,B)$ differs from
A and B whenever $A\ne B$.

Suppose $J(A,B)=A$. Choose C different from both and write $P=J(A,C)$ and
$Q=J(B,C)$. Common Context gives $P\ne Q$ and $d(P,Q)<d(A,B)$. By Grouping,

$$
J(A,Q)=J(J(A,B),J(A,C))=J(A,P).
$$

The map $h_A(X)=J(X,A)$ is injective away from A by Common Context. So one of P
and Q must be A. The other maps to A under $h_A$, as does B, and hence must be
B. This contradicts the strict decrease. Interchange A and B to exclude the
other possibility. Consequently $h_A$ is injective everywhere, including the
unchanged input.

If every two-point stage is required to admit a third point while preserving all
prior effect identities, the clause in Collection already follows. The
counterexample would violate Lemma 1 at that later stage. The explicit clause
permits a theorem about one stage without reasoning about future creation.

**Lemma 2 (Balance).** For $M=J(A,B)$ with $A\ne B$,

$$
 d(A,M)=d(B,M)=F(d(A,B))<d(A,B).
$$

There are arbitrarily many effects. Repeatedly group a pair with a third effect.
The new pair has strictly smaller degree and remains distinct, so no finite set
of degrees could suffice. Choose C different from A and B with $P=J(A,C)\ne B$
and $Q=J(B,C)\ne A$. Injectivity excludes at most two further choices. In
particular C may itself be a joint consideration of the only two existing
points. Both P and Q differ from M by injectivity. Put

$$
 U=J(P,M)=J(A,Q),\qquad V=J(Q,M)=J(B,P).
$$

The identities follow by Grouping. Using contexts M, Q and P respectively and
using Symmetry gives

$$
 F(d(P,Q))=d(U,V)=F(d(A,M))=F(d(B,M)).
$$

All three applications have a distinct third input. Since F is strictly
increasing, cancel it and use $d(P,Q)=F(d(A,B))$. This proves the lemma.

Thus the formula for $h_T$ on pairs holds also when T is one endpoint, leaving
that endpoint unchanged. No extra Common Context assumption is needed for this
case. With zero or one original point the representation is trivial. In what
follows assume at least two.

### 3.1 What a collection can compare

Suppose $A,B,C,D$ are four distinct effects. Use $P=J(A,C)$, $X=J(B,C)$ and
$Y=J(A,D)$. By Common Context the degrees from P to X and Y are $F(d(A,B))$ and
$F(d(C,D))$. Since F is strictly increasing, the Similarity answer reproduces
the comparison between AB and CD. This links judgments on disjoint original
pairs to one question on three collections.

What if $X=Y$ as effects? Exchange C and D. Failure of both versions would give
$J(B,C)=J(A,D)$ and $J(B,D)=J(A,C)$. Group the first left-hand side with the
second right-hand side, and the first right-hand side with the second left-hand
side. Regrouping gives $J(J(A,B),C)=J(J(A,B),D)$, contradicting injectivity. At
least one version supplies three distinct roles. No direct comparison of a term
with itself is needed.

All roles can vary independently in type. For example the subject can be
$J(A,B)$ and the alternatives C and $J(D,E)$. Agreement settles the result if A
and B weakly agree, with strictness as in §2.3. If they disagree the outcome is
constrained by the rest of the system. Section 7 gives the numerical identity
for this mixed question, and §8 exhibits a choice left open by original point
comparisons.

## 4. From degrees to an order on changes of contribution

**Representation theorem.** For a finite set of $n\ge2$ points with a complete
system satisfying §2, there is an injective representation of the effects in a
real Euclidean space of dimension at most $n-1$. Every joint effect is
represented by the arithmetic mean of the two inputs. Comparison of ordinary
Euclidean lengths reproduces every degree comparison, including ties and
disjoint differences. All such representations coincide up to choice of unit and
rigid motion in their affine spans. Conversely every finite configuration of
distinct Euclidean points gives such a system.

Lean checks the
[representation theorem](lean/ReasonSpace/ReasonSpace/Representation.lean#L94),
[uniqueness](lean/ReasonSpace/ReasonSpace/Rigidity.lean#L72) and the
[converse](lean/ReasonSpace/ReasonSpace/Converse.lean#L33). Its proof of §7
derives the [parallelogram law](lean/ReasonSpace/ReasonSpace/Plane.lean#L95) on
each pair of directions.

**Proof, first step.** Let $\mathbb D$ be the dyadic rationals, the numbers
$m/2^k$ for integers m and nonnegative k. Write

$$
 S_1=\{p\in\mathbb D^n:p_i\ge0,\ \sum_i p_i=1\},\qquad
 D=\{v\in\mathbb D^n:\sum_i v_i=0\}.
$$

Every list in $S_1$ is realized by a finite term. Clear a common denominator
$2^k$, split the resulting counts into two parts of total $2^{k-1}$, and
continue down to single inputs. Retain just one effect when both branches give
it. Write $[p]$ for the effect. Grouping gives $[(p+q)/2]=J([p],[q])$. In
general $[p]=[q]$ need not imply $p=q$.

Fix a strictly positive list o in $S_1$. For any finite family of changes
$v\in D$ we can take k large enough that all $o+2^{-k}v$ belong to $S_1$. This
realizes all the terms for one comparison simultaneously. At this scale use the
pair

$$
 [o],\quad [o+2^{-k}v]
$$

to represent the change v. First record whether the two effects agree. For
different effects use the degree of the pair.

- Increasing k by one applies $h_{[o]}$ to both effects. This preserves
  coincidence and distinction, and transforms every degree by the same strictly
  increasing F.
- Given two legal bases p and q for a change at the same scale, apply $h_{[q]}$
  to the first pair and $h_{[p]}$ to the second. Regrouping makes the resulting
  pairs identical. Injectivity and the same F show that coincidence and every
  comparison are independent of the base. This works on the boundary too. In
  particular, different pairs may start at different bases. Reduce each about
  its own base to a common scale before translating.

The changes giving equal effects form a subgroup K of D. Indeed, reverse a small
change to negate it, and join two sufficiently reduced changes end to end to add
them. The preceding base independence and transitivity of equality justify both
operations. K is closed under halving and doubling by scale independence. Two
legal lists give the same effect exactly when their difference belongs to K.

Work on $G=D/K$. For nonzero changes v and w, write $L(v)<L(w)$ when a common
reduction gives the first a smaller degree than the second. Replacing a
representative by another in its class leaves the relevant effects unchanged.
Comparability and Transitivity give a total preorder by taking all changes in a
test at a common scale. Identical entries in this bookkeeping require no new
question. Reversing endpoints and translating gives $L(-v)=L(v)$. Simultaneous
halving preserves every comparison, and $L(v/2)<L(v)$ for nonzero v by Lemma 2.

For the proof only, place a symbol $L(0)$ below every actual degree. Here 0
means no change in effect. We must still justify any step that might appear to
ask the Observer about that symbol.

## 5. What Agreement forces

For $z,u\in G$ define

$$
 s(z,u)=\operatorname{cmp}(L(z+u),L(z-u))
$$

with positive sign for a larger first entry. When $u\ne0$ and $z\ne\pm u$, this
is a legal preference for u over $-u$ by z, after translation and reduction. The
two alternatives differ since halving is invertible on G. Evenness gives
$s(z,u)=s(u,z)$ and negating one argument reverses the sign.

**Lemma 3 (signs).** In either argument, multiplying by a positive dyadic
preserves the sign. Two nonnegative answers in that argument add to a
nonnegative answer, strict if either is strict.

First hold u nonzero fixed. The central judgment $s(0,u)$ is neutral by Balance.
Agreement with it gives $s(z/2,u)=s(z,u)$ whenever the questions are legal. For
$z=0$ the equality is immediate.

There is a subtlety at $z=u$ and $z=-u$. To avoid relying on the artificial
bottom symbol, temporarily **assign** the missing signs by their legal values at
$z/2$. This is consistent through the skipped halving. At $z=2u$ we compare $3u$
with u in size, and at $z=u/2$ we compare $3u/2$ with $-u/2$. Evenness and
simultaneous halving give the same answer. The negative case follows by
reversal. The temporary signs are symmetric in the arguments, including on the
two diagonals. With either argument zero use the neutral sign.

Now shrink two judging inputs together by a power of two until neither input nor
their mean is either alternative. Only finitely many powers are forbidden
because successive halvings of a nonzero input strictly decrease in size. If the
judging inputs agree, retain their answer. Otherwise apply Agreement and undo
all the halvings, including the one that turned the sum into the mean. This
proves addition for nonnegative signs. Negation gives the nonpositive case.
Repeated addition and halving give positive dyadic invariance. Symmetry gives
both conclusions in the other argument.

Finally $s(3u,u)>0$ by comparing $4u$ with $2u$ using Lemma 2. The temporary
value $s(u,u)$ must therefore be positive. The temporary signs agree with the
formula using the bottom symbol. This establishes the lemma using only legal
premises.

**Consequences.** Applying the sign law to $s(v+w,v-w)$ compares $2v$ with $2w$.
Thus every common positive dyadic rescaling preserves comparisons of L. For
nonzero v, $L(av)$ increases strictly with nonnegative dyadic a, by applying the
same formula to two multiples of v and using $s(v,v)>0$.

For positive dyadics p and q there is no strict peak

$$
 L(z)>\max\{L(z-pt),L(z+qt)\}.
$$

Otherwise the two comparisons give $s(2z-pt,t)>0$ and $s(2z+qt,t)<0$, after
removing the positive factors in the second argument. Adding the nonnegative
sign for $(p+q)t$ against t to the first would make the second positive.

## 6. From Stability to measured differences

For nonzero x and y with $L(x)<L(y)$, Stability gives some finite $k\ge1$ with

$$
 L(x)<L((1-2^{-k})y).
$$

Use the same reduced base for both changes. The right side is exactly the result
of k successive groupings toward the farther alternative. There are two uses of
this witness.

**Every scale can be reached.** Given nonzero u and v, reverse u if necessary so
$s(v,u)\ge0$. Adding signs gives $s(2v+u,u)>0$, hence $L(v+u)>L(v)$. Stability
gives $t=2^k$ with

$$
 L((1-1/t)(v+u))>L(v).
$$

The input on the left lies between v and $(t-1)u$, with coefficients $1-1/t$ and
$1/t$. The no-peak result forces $L((t-1)u)>L(v)$. Thus a finite multiple of any
nonzero change outranks any given one.

Choose the change e between any two original points as a unit in the proof.
Define

$$
 N(v)=\sup\{r\in\mathbb D:r\ge0,\ L(re)\le L(v)\}.
$$

The preceding bound makes this finite. For nonzero v some power of two times v
exceeds e, so reducing both gives $N(v)>0$. Also $N(0)=0$ and $N(e)=1$. These
cuts are monotone in L. For a positive dyadic a, approximate a cut from below
and above by dyadics and multiply the comparisons by a. The two bounds give
$N(av)=aN(v)$ even when $1/a$ is not dyadic.

**Strict comparisons survive.** If $L(x)<L(y)$ and x is nonzero, the witness
gives $N(x)\le(1-2^{-k})N(y)<N(y)$. Positivity handles zero. The cuts therefore
reproduce exactly the original comparisons.

**Triangle Inequality.** Take positive dyadics $a>N(x)$ and $b>N(y)$. Put
$z=ab(x+y)$ and $t=ay-bx$. Then

$$
 z-bt=(a+b)bx,\qquad z+at=(a+b)ay.
$$

Both right sides have N at most $ab(a+b)$. The no-peak result gives the same
bound for z. Divide by $ab$ and let a and b approach their cuts from above. Thus
$N(x+y)\le N(x)+N(y)$.

**Real extension in the proof.** Pull N back to D. In the basis of differences
from one fixed coordinate vector, N is bounded by the sum of absolute
coefficients times the largest basis norm. The triangle inequality gives
$|N(v)-N(w)|\le N(v-w)$. Consequently N extends uniquely by limits to the real
space of zero-sum coefficients. The triangle inequality and homogeneity pass to
limits. Quotient by the kernel of this seminorm to obtain a finite-dimensional
real normed space V. Let H be the dense image of D. Its elements already have
all their original size comparisons.

For any fixed list o, send $[p]$ to the image of $p-o$. Two different effects
have a change of positive norm, so this is well-defined and injective. Grouping
acts by arithmetic means. The extension introduces no new point into S.

## 7. Why the norm must be Euclidean

For $0\ne u\in H$ and $z\in H$ put

$$
 f_u(z)=\sup\{r\in\mathbb D:s(z-ru,u)\ge0\}.
$$

These cuts are bounded on both sides. If $N(z)<N(u)$ then

$$
 N(z+3u)\ge3N(u)-N(z)>N(u)+N(z)\ge N(z+u),
$$

giving $s(z+2u,u)>0$. Similarly $s(z-2u,u)<0$. Shrink z by a power of two and
use Lemma 3 to obtain bounds for arbitrary z.

Every dyadic below the cut gives a positive sign, since one can start higher
with a nonnegative sign and add a positive multiple of u. Every dyadic above
gives a negative sign. Add approximations from below for two cuts, then
approximations from above. Lemma 3 yields $f_u(z+w)=f_u(z)+f_u(w)$. Also
$f_u(u)=1$. The bound $|f_u(z)|\le2$ when $N(z)<N(u)$ and additivity give
continuity at zero by rescaling. Thus $f_u$ extends to a continuous additive
function on V, real linear by rational approximation.

If $f_u(z)>0$ on H, then $N(z+tu)>N(z-tu)$ for positive dyadic t by Lemma 3. For
$f_u(z)<0$ the inequality reverses. Approach any point of the real hyperplane
$f_u(z)=0$ through H from both sides. Continuity, then density in t, give

$$
 N(z+tu)=N(z-tu)\quad\text{for every real }t\text{ when }f_u(z)=0.
$$

Subtracting the component $f_u(z)u$ puts any z in that hyperplane. Thus
$R_u(z)=z-2f_u(z)u$ is a linear isometry of N.

To see why these reflections force one inner product, choose any real
coordinates on V and form

$$
 M=\int_{N(x)\le1}xx^{\mathsf T}\,dx.
$$

The norm has a positive minimum and finite maximum on the coordinate unit
sphere. Hence the norm ball is bounded and contains a neighborhood of zero, so M
is finite and positive definite. Every linear isometry R preserves this ball,
has determinant of absolute value one by volume, and satisfies
$RMR^{\mathsf T}=M$ by change of variables. It preserves the inner product with
matrix $M^{-1}$.

Each $R_u$ negates u and fixes a hyperplane pointwise. In this one inner product
the hyperplane is perpendicular to u. Hence $R_u$ is the ordinary reflection
normal to u. The available normals are dense in direction, so all such
reflections preserve N by continuity of the ordinary reflection formula. Any two
distinct vectors of the same inner-product length are exchanged by reflection
normal to their difference. Thus N is proportional to that length. Absorb the
constant into the inner product.

**Uniqueness.** In any Euclidean realization respecting the mean operation, a
translated and reduced change represents the corresponding linear combination of
point vectors with the same reduction factor. The cuts in §6 therefore recover
every ratio to e. Squared distances determine all inner products of differences
from one origin by

$$
 2\langle x-o,y-o\rangle
 =\|x-o\|^2+\|y-o\|^2-\|x-y\|^2.
$$

Equal Gram matrices give a linear isometry of the spans by mapping corresponding
generators to each other. It is well-defined since every zero linear combination
has squared length zero on both sides. Choosing the origin and unit accounts for
the remaining freedom.

**Converse.** Given distinct Euclidean points, let each joint effect be the
arithmetic mean of its inputs. This supplies Collection, including the extra
effect, and Grouping. Common Context takes every length to half its value. For
Agreement, the difference of squared distances to fixed alternatives is affine
in the judging input, so averaging preserves a common weak sign and any
strictness. The successive distances in Stability are $(1-2^{-k})\|P-Y\|$,
eventually larger than $\|P-X\|$ whenever P favors X. This completes the proof.

**Mixed questions.** For example, compare $J(A,B)$ to C and to $J(D,E)$. Write
$s_{XY}$ for the recovered squared length. Expansion of the means shows the
first is favored precisely when

$$
 2(s_{AC}+s_{BC})+s_{DE}
 < s_{AD}+s_{AE}+s_{BD}+s_{BE}.
$$

Use equality for Indifference. Terms with coincident inputs cancel or vanish in
the calculation. The Observer asks one Similarity question. Sorting individual
cross differences alone would miss the internal term $s_{DE}$.

## 8. Falsification tests and finite records

### 8.1 An exact test for a finite record

Fix one existing point as origin. Let $G$ now denote a real symmetric matrix
indexed by the other points. For a pair of terms, subtract their participation
lists and delete the origin coordinate to get v. Put $Q(v)=v^{\mathsf T}Gv$.

A finite record admits a complete system of §2 exactly when the following
constraints have a simultaneous solution.

1. $G$ is positive semidefinite. Each pair of distinct original points has
   positive Q. With two or more points normalize one original pair to $Q=1$ if
   desired.
2. For each declared equality of effects impose $Q(v)=0$. For required
   distinctions impose $Q(v)>0$. Include the distinctness conditions for every
   question. For two separate unordered pairs exclude coincidence in either
   orientation, for example by requiring the sum of the two matching squared
   separations to be positive for each orientation.
3. Replace each comparison by the corresponding strict inequality or equality
   between the two Q values. A comparison is between the same terms after any
   further decisions.

Necessity follows from the representation theorem. Conversely, use the bilinear
form G on the coordinate space modulo its nullspace. If $Q(x)=0$, expanding
$Q(x+ty)\ge0$ for both signs of arbitrarily small t gives $x^{\mathsf T}Gy=0$
for every y. Thus the quotient has an inner product. The images of the basis
vectors and the origin, with joint effects evaluated by means, give the full
system by the converse. The dimension is the rank of G. This test needs no
dimension fixed in advance. It is an external check of consistency, with no
point variables for hypothetical probes.

Each recorded decision gives linear conditions on the entries of G. This need
not identify a unique G. For a fixed earlier _complete_ system, retain its
normalized Gram matrix as the old block. For a partial record, a new decision
can narrow the set of completions. It cannot change an earlier answer.

### 8.2 Tests of the assumptions

**The original Ordering can leave a group answer entirely open.** Take
$A=(-3,0)$, $B=(3,0)$, $X=(10,0)$ and $Y=(0,h)$ for $h=9,10,11$. In every case
$AB<BX<AY=BY<AX<XY$. The joint effect of A and B is at the origin. It favors Y,
ties, then favors X. No algorithm on those original ranks alone can choose
correctly in all three cases.

**Losing the link to disjoint pairs.** Suppose Common Context preserved only
questions with one common subject and one common added input. Use the Euclidean
means of

$$
 A=(1,0,0),\ B=(-1,0,0),\ C=(0,1,1),\ D=(0,-1,1).
$$

Only $AB$ and $CD$ have the maximum length 2. For any two terms their
displacement is a convex combination of the original displacements. Equality at
2 requires every displacement in that combination to be the same vector of
length 2, possible only for those singleton pairs. Break the top tie by
declaring $AB>CD$. Every question with a shared subject is unchanged. Yet
$J(A,C)$ remains indifferent between $J(B,C)$ and $J(A,D)$. The full Common
Context rules this out. The shortened rule would leave a nonrepresentable mean
system.

**Without Agreement.** Take ordinary means with the fourth-power norm
$\|(x,y)\|=(x^4+y^4)^{1/4}$. The other rules hold by scalar homogeneity and the
calculation for Stability. For $P=(1,0)$, $Q=(3,-1)$, $X=(2,4)$ and $Y=(-2,-4)$
the fourth powers are

| Subject  |      To X |      To Y |
| -------- | --------: | --------: |
| P        |       257 |       337 |
| Q        |       626 |       706 |
| $J(P,Q)$ | $6561/16$ | $6497/16$ |

Both favor X and together they favor Y. This is a strict failure, independent of
how ties are treated.

**Without Stability.** Order absolute coordinate differences lexicographically,
first coordinate first, with ordinary means. Common Context halves both
coordinates. For Agreement compare the two squared differences in each
coordinate. The resulting pair of differences is affine in the subject and
lexicographically nonnegative pairs are closed under addition, preserving
strictness. Take $P=(0,0), X=(1,0), Y=(1,1)$. P favors X. Every finite stage
toward Y has first coordinate less than 1, so P always favors the stage over X.
There is no Euclidean mean realization of this hierarchy.

Yet every finite portion of those comparisons has a Euclidean mean realization.
For a coordinate displacement $(a,b)$ use squared length $a^2+\varepsilon b^2$.
Among finitely many comparisons a sufficiently small positive $\varepsilon$
preserves every strict first-coordinate order and lets the second decide all
first-coordinate ties. This also preserves equality of effects. Even checking
every finite subrecord separately would miss the failure of Stability for the
whole system.

**The direction of Common Context matters.** If its strict decrease is omitted,
reverse all strict Euclidean comparisons and keep ties. Order preservation under
common grouping and Agreement survive. Stability also survives, since the
originally longer alternative outranks every shorter approximation to the other
one in the reversed ordering. Balance's strict clause fails. This does not prove
that every clause of the five rules is independent.

**What the theorem cannot establish.** Map the interval $[0,1]$ to a unit
circular arc by $t\mapsto(\cos t,\sin t)$. Send each joint effect to the point
of the arc at the mean parameter. Chord distance is $2\sin(|s-t|/2)$, strictly
increasing in the parameter difference on this interval. The entire Ordering
survives, while chord-length ratios differ from those recovered by §6. The arc
operation does not take arithmetic means in ambient coordinates. Hence the
uniqueness theorem concerns the geometry measured by the comparisons and joint
operation. It cannot force independently attached physical lengths, an ambient
geometry, or a preferred number of dimensions.

### 8.3 Dimension from the existing points

**Definition.** At a nonempty complete stage, the intrinsic dimension is the
rank of the normalized Gram matrix on the points relative to one of them. For a
singleton it is zero. By §7 this is the dimension of their affine span,
independent of origin and unit. The span of all joint effects is the same, since
taking means stays inside the span and all original points are among the
effects. Adding a point preserves the old span up to isometry and adds at most
one independent direction.

**Pure comparisons on points never lower the maximum dimension.** Fix any weak
order on the pairs of n points. Assign each tie class an increasing integer rank
$r_{ij}$ starting at 1. Form a symmetric array with diagonal zero and
off-diagonal entries $S_{ij}=1+\varepsilon r_{ij}$. For coefficients with sum
zero set

$$
 Q(c)=-\tfrac12\sum_{i,j}c_i c_j S_{ij}.
$$

At $\varepsilon=0$ this equals $\tfrac12\sum_i c_i^2$. With R the largest rank
the perturbation has absolute value at most
$\varepsilon R(\sum_i |c_i|)^2/2\le\varepsilon Rn\sum_i c_i^2/2$. For
$0<\varepsilon<1/(Rn)$ the form is positive definite on this $(n-1)$-dimensional
space. Place mark i at the difference of its coordinate vector and the first
coordinate vector. Every squared separation is exactly $S_{ij}$, and the marks
span dimension $n-1$. Use §7 for the joint answers. This establishes the claim
for all $n\ge2$, including ties. It does not extend to prescribed joint answers.

**Lower bounds.** If m points have a single common distance l, the same form on
their coefficient space is $l^2\sum c_i^2/2$. Thus their dimension is exactly
$m-1$. In particular three such points cannot lie on a line. Conversely the
coordinate-vector construction realizes every finite equal-distance
configuration. A universe retaining only undifferentiated pair degrees would
have just these shapes.

**A hinge.** Take A and C at $(-1/2,0,0),(1/2,0,0)$, B at $(0,\sqrt3/2,0)$, and
D at $(0,0,\sqrt3/2)$ or $(0,-\sqrt3/2,0)$. In both cases the five sides other
than BD are unit and BD exceeds one. The first configuration spans three
dimensions and the second spans two. Both have maximum equidistant subset size
three. The joint questions do distinguish these shapes. Put $M=J(A,C)$ and use
the two midpoint comparisons of §9.1 to test whether M bisects BD. Only the
planar configuration passes.

A point's two distances to distinct reference points fix its axial projection
and the magnitude of its perpendicular component by subtracting squared
distances. In a plane this allows at most two positions. In a larger span the
same perpendicular length allows other directions. An absent point in a finite
set establishes no dimension bound. Section 11 gives the corresponding result
for any reference set.

## 9. Straightness, betweenness and the first ruler

### 9.1 The first midpoint

For distinct roles X, T, Y use the following two ties.

$$
 XT\sim TY,\qquad J(X,T)J(T,Y)\sim XT .
$$

Juxtaposition here denotes the difference of the indicated effects. By §7 the
second left-hand side represents half the length of XY. Thus both arms have
length half XY. For any represented vectors,

$$
 \|t-x\|^2+\|t-y\|^2
 =2\|t-(x+y)/2\|^2+\tfrac12\|x-y\|^2 .
$$

The ties hold exactly at $t=(x+y)/2$. At that solution the two pairs in the
second comparison are separate, and neither pair has identical endpoints. This
test never asks the Observer to compare T with an effect equal to T. Write
$\operatorname{Mid}(X,T,Y)$ for its result.

The Observer may now create A, B, C and choose $\operatorname{Mid}(A,B,C)$. AB
supplies the unit. The mean of A and C as a collection could already have been
considered with only A and C. A point B at that position is an additional
creation.

### 9.2 Betweenness using Similarity alone

For distinct A, T, B ask whether T preserves the following agreements of A and
B. For every two alternatives U,V built from these three points for which all
three questions are legal, if A and B both favor U over V, T favors U over V.
Call this condition $\operatorname{Between}(A,T,B)$.

**Theorem.** This condition holds exactly when the represented t lies strictly
between a and b.

If t is on the segment, the difference of squared distances to the two
alternatives is affine along it. This also proves preservation of two ties, and
strictness for one strict preference and one tie at the endpoints. Distinctness
excludes both endpoints.

Conversely, if t lies outside the closed segment, let q minimize $\|t-q\|$ on it
in the proof. Moving from q toward either endpoint x cannot lower the squared
distance at first order, so $\langle t-q,x-q\rangle\le0$. Consequently each
endpoint is strictly closer to q than to $(q+t)/2$. By continuity choose an
interior dyadic division u of the segment close enough to q to preserve both
strict preferences for u over $(u+t)/2$. It is the effect of a term U built from
A and B. Use $V=J(U,T)$. Avoid the finitely many u making V an endpoint. All
questions are legal and T strictly favors V, a contradiction. The only witnesses
needed by the Observer are two finite terms. The minimizing q is used solely to
prove they exist.

**Limit of a finite record.** Take $a=0$, $b=1$ and $t=\alpha$ with $0<\alpha<1$
irrational. Every term in these three points is a dyadic affine combination. A
tie between two lengths gives

$$
 |r+s\alpha|=|r'+s'\alpha|,\qquad r,s,r',s'\in\mathbb D.
$$

Irrationality forces the two coefficient pairs to agree up to common sign. The
corresponding vector identity continues to hold wherever T is moved. An equality
of effects is handled by setting one side to zero in the proof. Any finite list
of strict comparisons and required distinctions survives a sufficiently small
displacement of T off the line into a second dimension. The perturbed system is
admissible by the converse in §7.

Thus no finite record using just these three points and their joint terms
certifies betweenness at that irrational division. This includes the finite
branch taken by any proposed always-terminating comparison test there. There is
a finite witness whenever the condition fails. There need not be a finite
certificate of its truth. Introducing arbitrary exact betweenness as a single
primitive decision would add expressive power to the finite language.

### 9.3 Consequences for the line

Three distinct points are straight if one is between the others. Two straight
triples sharing two distinct points lie on the unique affine line through those
two points, so a real parameter puts their union in strict linear order, unique
up to reversal. This yields Linear Consistency and rules out both branching on
such a line and two distinct midpoints. Non-Coincidence follows from the
separation of original effects and injectivity in §6. Creation supplied
distinctness at the outset.

For any finite collinear set containing distinct endpoints A and C, choose A as
origin and AC as positive direction. Each point has the unique coordinate $t$ in
$a+t(c-a)$. Sorting these coordinates gives all the betweenness decisions at
once. Any order giving those same decisions either preserves or reverses the
comparison of the first two marks. The middle point in each consecutive triple
then forces that same direction at every following mark. Thus there are just the
two opposite orientations. This also excludes a loop with two distinct midpoints
for one pair.

### 9.4 Extension, thirds, and any starting triangle

To double from X through T request Y with $\operatorname{Mid}(X,T,Y)$. The
represented result is $2t-x$. For bisection request the middle role instead.
Reuse an occupied position. Each request has a unique position and can be
realized by §7. The two operations starting at 0 and 1 on the ruler give all
dyadic marks. They cannot by themselves give a third, since dyadic coefficients
are closed under both operations.

**Thirds (Appendix B).** Request T with

$$
 \operatorname{Mid}(A,T,J(T,B)).
$$

This abbreviates the two earlier ties and uses no additional point. It gives
$2t=a+(t+b)/2$, hence $t=(2a+b)/3$. Exchange endpoints for the other third.
Section 11 gives the general rational construction.

**Any three points (Section 12.1 of the paper).** If one point is already the
midpoint of the others, use that frame. To test this, the equal-arm condition
must hold before the second question is needed. For equal nonzero arms the
second pair in §9.1 has distinct endpoints and cannot be the first unordered
pair. Alternatively take a shortest pair as endpoints. Its midpoint cannot be
occupied by the third point because either arm would be strictly shorter.
Request its midpoint with the two ties. This works for every one of the thirteen
labeled orders of §2.1 and every realization, even an equilateral triangle. At
most one new point is needed. If there was no midpoint among the three, at least
one is needed for a frame defined by three actual marks in that relationship.

**Measurement.** Assign successive doubled and bisected marks their signed
parameters starting from 0 and 1. By induction the distance between two marks in
units of the first step is the absolute difference of their parameters.
Comparing an existing difference to dyadic steps of this ruler therefore gives
the same cut as §6. Every requested precision needs only finitely many
comparisons, by the finite upper bound and bisection. In general the entire
exact ratio requires the cut. An already identical pair needs no comparison.

## 10. Axes, flatness and the grid

### 10.1 The fourth and fifth points

For a proof use B as origin, unit BC, $c=e_1$ and $a=-e_1$ with $\|e_1\|=1$.
Give a fourth point D the two ties

$$
 BD\sim BC,\qquad AD\sim CD .
$$

Expanding the second gives $\langle d,e_1\rangle=0$. The first gives $\|d\|=1$.
Write $e_2=d$. Thus D leaves the line, and both diagonals have length $\sqrt2$.
The direction of a new perpendicular axis is free up to an isometry fixing the
old line. The Observer need not count dimensions to impose the ties.

**Perpendicularity and neutral position.** More generally, take opposite marks
$b-v,b+v$ with $v\ne0$. For a different point x,

$$
 \|x-(b-v)\|^2-\|x-(b+v)\|^2=4\langle x-b,v\rangle .
$$

A tie is equivalent to zero component in that direction. If $x\ne b$ and it
ties, its displacement cannot be a multiple of v. This proves the off-line
assertion and identifies the geometric meaning of an independent axis. The sign
of the comparison indicates the tilt if the tie fails. Perpendicularity is
reciprocal by symmetry of the inner product. An intersection of independent axes
through B must be B, since a nonzero common displacement would be perpendicular
to itself.

The choice of a shared neutral mark is part of constructing this frame. A common
zero of every axis component is unique within its span. The analogy between zero
component and absence of a preference assigns an interpretation to the geometric
fact. Logical independence of arbitrary concepts is not assumed to imply any
metric equality.

**The fourth point already fixes a plane.** The midpoint test on A, B, C and the
two ties specifying D give the above inner products. Every completion has that
same plane configuration. In particular one cannot also prescribe a different
measured diagonal ratio. The additional opposite mark permits the second
comparison of opposite ends. It is unnecessary for the existence of an
orthogonal direction.

Request E by $\operatorname{Mid}(D,B,E)$. It gives $e=-e_2$. The five-point
frame has four unit arms, four diagonals of length $\sqrt2$ and two diameters of
length 2. The same tied constraints work in every higher dimension.

### 10.2 The first square needs exactly two comparisons

With that frame fixed, choose R by

$$
 CR\sim BC,\qquad B\,J(A,R)\sim D\,J(A,R).
$$

Let $p=(r-e_1)/2$ be the joint effect in the proof. The first equality gives
$\|p\|=1/2$. The second gives $\|p-e_2\|=1/2$. Thus p is exactly halfway from B
to D. It follows that $r=e_1+e_2$ with no component in any further direction.
Conversely this position satisfies both legal comparisons. In particular $DR=1$,
$BR=CD=\sqrt2$ and $AR=ER=\sqrt5$ follow. Section 11 proves that one comparison
cannot suffice.

### 10.3 Flatness, Roundness and admissible continuations

For midpoints $m=(a+b)/2$ and $n=(a+c)/2$, $m-n=(b-c)/2$. This proves Midpoint
Scaling, even if the three original points are collinear. For Roundness, equal
squared distances to two alternatives are a single affine equality in the
judging position. It persists at a midpoint, also directly by Agreement and the
midpoint test. In the square the two diagonal means agree since $b+r=c+d$. If an
actual point M is created at either mean, it bisects both diagonals.

A choice such as $DC_2=EC_2<BC_2$ is impossible. For any X, since B bisects DE,

$$
 \tfrac12(\|x-d\|^2+\|x-e\|^2)=\|x-b\|^2+\|d-b\|^2.
$$

If the two left-hand lengths tie, both exceed BX. No midpoint of $DC_2$ need be
created to detect the conflict. The conflicting request already fails on the
existing marks.

### 10.4 Further axes and orientation

Given a center and k opposite unit pairs, request a unit mark equally different
from the two ends of each pair. The same subtraction of squares makes the new
direction orthogonal to each old one. Reflect through the center using the
midpoint test. Existence follows by adjoining an orthogonal coordinate in the
proof. The new comparison requirements refer only to the old marks and the newly
created point. With other points already present outside the reference span,
those requirements alone need not fix their relationships to the new axis.

In an n-axis frame the $2n+1$ marks have $2n$ unit arms, $2n(n-1)$ cross-axis
differences of length $\sqrt2$ and n diameters of length 2. For a point other
than an endpoint under comparison,

$$
 \|x+e_i\|^2-\|x-e_i\|^2=4\langle x,e_i\rangle .
$$

Thus each opposite pair supplies a negative, zero or positive sign. All $3^n$
sign patterns occur on the grid, for example at coordinates in $\{-2,0,2\}$.
This gives 9 and 27 in the two frames. All ties fix the center only within the
span. In a larger space every direction perpendicular to that span also gives
ties. No upper dimension bound has been deduced.

To add displacements x and y from B, double each through its selected mark and
bisect the results. The output is $(2x+2y)/2=x+y$. Omit zero steps and reuse
identical positions. This gives the paper's $(2,1)$ and $(1,1,1)$ examples and
every finite dyadic grid. Inductively the converse theorem realizes each request
while preserving the old system, and the equations fix each in-span result
independently of the path. On a frame with rational grid marks every term has
rational coordinates in that frame. All of its degree comparisons can be checked
exactly by comparing sums of squares of rational differences. The proof asserts
existence of compatible extensions. It supplies no automatic permission to make
arbitrary conflicting decisions about the newly added point.

### 10.5 Direction, form and coverage

**Directed comparisons.** Choose which end of each pair is positive. Reflection
of a point through the center exchanges every positive and negative comparison
and preserves ties, by §10.4. Within the reference span, omitting one coordinate
leaves a hyperplane. Two points off it have the same sign in that coordinate
exactly when the segment joining them stays off the hyperplane. Indeed the
coordinate on the segment is the corresponding linear interpolation. With
opposite signs there is exactly one zero. This describes sidedness even if no
point of the universe has been created at that intersection.

In two dimensions the sign counts are four open quadrants, four axis directions
and the center. In three dimensions they are eight octants, twelve open
quadrants in coordinate planes, six axis directions and the center. More
generally exactly k nonzero signs give $\binom{n}{k}2^k$ choices. Each named
endpoint has its sign by construction, without being compared with itself.
Permuting equally scaled axes or reversing the names of the ends preserves the
unlabelled frame. No absolute handedness follows.

**Coordinates, angles and form.** In an orthonormal frame with center b, unit
length one and positive ends $b+e_i$, the coordinate of x in direction i equals
one quarter of the difference of squared distances to the negative and positive
ends, in that order. For points in the span, equality of all coordinates implies
equality of positions. If $x-b=\sum_i x_i e_i$ and $y-b=\sum_i y_i e_i$,
expansion gives

$$
 \|x-y\|^2=\sum_i(x_i-y_i)^2.
$$

For two nonzero displacements the inner product formula in §7 determines the
cosine of their angle by division by the product of their lengths. Its absolute
value is at most one by minimizing the nonnegative squared length of one
displacement minus a real multiple of the other. Thus a right angle is exactly
the case of a zero inner product. In a right triangle the squared hypotenuse is
the sum of squares of the legs. It exceeds each squared leg, and fixing one leg
makes comparison of the other legs equivalent to comparison of the hypotenuses.
Conversely equality of the sum of squares forces the angle to be right.
Equivalently, in a nondegenerate triangle the midpoint of one side is
equidistant from the three vertices exactly when the opposite angle is right, by
the midpoint identity of §9.1.

A finite labeled shape is therefore determined up to scale and isometry by the
recovered ratios. Conversely an isometry and uniform change of unit preserve
every term comparison by induction. For any two labeled collections of points
whose internal ratios agree, the same Gram argument gives an isometry between
their own spans. This places no restriction on the positions of one collection
relative to the other beyond the cross comparisons actually imposed.

**Grid precision.** Grow a whole-step ruler in either direction by reflecting
the previous mark through its successor. This gives all integer marks by
induction. Bisect each required interval finitely many times to get any
prescribed dyadic mark. Applying the addition construction finitely often
realizes any chosen finite subset of the dyadic grid. For any finite n and
positive tolerance $\delta$, rounding n coordinates to multiples of $2^{-k}$
gives error at most $\sqrt n\,2^{-k-1}$ in the represented length. Choose k to
put that bound below $\delta$. Exact rational grid positions follow from §11.3.
These are families of finite constructions. No completed infinite grid is
required.

**What the axis count means.** A frame _defined_ by n opposite pairs on
independent axes with a shared center needs $2n+1$ distinct marks. Different
pairs cannot share an endpoint because their directions are orthogonal. A set
spanning dimension n needs only $n+1$ affinely independent points, as witnessed
by the center and the n positive ends. The first count belongs to this choice of
symmetric frame. The second is the minimum for span dimension. A three-axis
frame with an admissible fourth perpendicular unit mark proves that the rules
alone do not limit space to three dimensions.

## 11. How many decisions fix a position?

**Scope.** Hold the old points fixed and allow any higher Euclidean dimension. A
decision here is one of the three answers to a comparison of two distinct
differences of finite terms, using the old points and one new point X. There are
no auxiliary new points. A compound request counts by its individual
comparisons. Declaring equality of joint effects directly is not a primitive
decision in this count. An unannounced coincidence cannot be used as an
additional hypothesis. The question is whether X can move at all while keeping
the decisions, even by reflection fixing every old point.

### 11.1 When all distances to the old marks are fixed

If the _exact distances_ from X to every old point are given, they determine its
projection onto the affine span of the old points by subtracting the equation
for one squared distance from the others. They also determine the length of the
perpendicular component. Thus, for a nonempty old set and realizable data,
uniqueness holds exactly when X is in that affine span. Otherwise negating the
perpendicular component gives another position with all the same distances.

This answers the question about a second point with identical distances in the
revised system. R in the square lies in the old span but in no straight triple
with two of the five old points. Membership in a straight triple is sufficient
but unnecessary.

### 11.2 A criterion for any proposed finite list

Choose an old point as origin. A term displacement involving x has the form
$a x+u$, with dyadic scalar a and u a dyadic combination of old vectors. After
squaring, any tie has the form

$$
 \|a x+u\|^2=\|b x+v\|^2 .
$$

If $a^2=b^2$, this is a linear constraint, possibly vacuous or inconsistent.
Otherwise it is a sphere equation with center $(bv-au)/(a^2-b^2)$ and squared
radius

$$
 \frac{\|a v-b u\|^2}{(a^2-b^2)^2}.
$$

A zero radius would force both compared displacements to vanish at the center.
Such a question is illegal.

Assume at least one legal solution. Strict inequalities and required
distinctions persist in a neighborhood of it. With only linear equalities,
perturb in a fresh perpendicular direction. Thus a sphere is necessary. Keep one
sphere and subtract its normalized equation from every other sphere equation.
The remaining affine constraints define a flat H. The original ties now mean
precisely membership in H and in the retained sphere.

**Criterion.** The list fixes a unique position exactly when the distance from
the sphere center to H equals its radius. In that case the projection is the
sole solution. Otherwise the intersection has positive radius inside H and
admits arbitrarily small perturbations, adding a perpendicular coordinate if
necessary. For example rotate the radius in H by a small angle toward that new
coordinate. All the strict decisions and distinctions survive. This proves the
criterion and the lower bound of two comparisons for §10.2. It also explains why
counting independent equations alone can mislead.

### 11.3 Two suffice for every rational affine construction

Let t be any rational affine combination of old points, with at least two old
points available. Let u be the nonzero displacement between two of them. Request
the two ties represented by

$$
 \|x-t+u\|=\|u\|,\qquad \|x-t-u\|=\|u\|.
$$

Adding their squares forces $\|x-t\|^2=0$. Conversely the proposed position
satisfies both, with nonzero compared lengths. If already occupied, reuse the
point.

To express these requests with terms, write u as the difference of two old
labels and t as an affine expression in old labels. Each displacement has
rational coefficients summing to zero. For the minus equation orient the right
side as $-u$. In both equations the lists then agree on formally substituting t
for x. Let k clear denominators. Split $k(x-t\pm u)$ into its positive and
negative counts P and Q. Make $P^*,Q^*$ by replacing the k occurrences of X by
the signed old counts for $kt$. These are integer lists on old labels, still of
equal total. Their difference is $\pm ku$. Add a common old count list to all
four lists large enough to remove any negative entries. Choose a power of two
strictly larger than the new total. Finish padding P and Q with one old label,
and $P^*,Q^*$ with a different old label. The resulting lists give four terms by
§4. The two displacements have acquired the same positive factor k divided by
that power of two. At $x=t$ the right pair is a nonzero translate of the left
pair, so they cannot be the same unordered pair. All four terms use only the
chosen nesting and available labels. This version supplies the claimed two legal
comparisons for an unoccupied position, including fractions with odd
denominators. As throughout, a redundant fork retains the input effect.

Hence two comparisons suffice for every new rational affine position, including
those reached by any sequence of ruler steps in a fixed frame. These
instructions encode a requested relation. They do not determine from an
arbitrary partial record whether a mark is occupied.

### 11.4 Three can be necessary

For a concrete fixed old configuration, use

$$
 A=(0,0,0),\quad B=(1,0,0),\quad
 C=((1+\sqrt2)/2,1+\sqrt3/2,0),\quad D=(0,0,\sqrt5/2).
$$

Request three ties $XA\sim XB$, $XB\sim XC$, $XC\sim AD$. They fix $x=(1/2,1,0)$
even allowing additional dimensions. Indeed, the first two fix the projection
onto the plane ABC at its circumcenter, the displayed x. Its squared distance
from A is already $5/4=AD^2$, leaving no perpendicular component.

Suppose two comparisons sufficed. By §11.2 they must give a sphere and a
hyperplane after elimination, with the sphere tangent to that hyperplane. The
center and the hyperplane normal have **rational coefficients in the old basis**
B,C,D. This follows directly from the center formula and subtraction of the
normalized equations. Thus the solution lies on a line through a rational
coefficient vector in a rational coefficient direction. Its first two
coefficients, together with 1, must be rationally dependent.

In fact writing $x=\alpha B+\beta C$ gives

$$
 \beta=4-2\sqrt3,\qquad
 \alpha=\tfrac12-\tfrac{1+\sqrt2}{2}\beta .
$$

Here $\beta$ is irrational and $\alpha$ does not belong to $\mathbb Q(\sqrt3)$,
since otherwise $\sqrt2$ would belong to that field. Squaring $r+s\sqrt3=\sqrt2$
for rational r,s rules this out. So $1,\alpha,\beta$ are rationally independent.
This contradiction proves that three are necessary. The old configuration is
held fixed by its complete system. It need not have been constructed from a
rational grid.

## 12. Continuing a construction

### 12.1 Deciding a request from prior relationships

There are two tasks. One is to specify a finite request using the Observer's
comparisons. The other is to determine all the comparisons it implies. A new
relation is forced only if all admissible completions agree. The following
results make the distinction precise.

**Lemma 4 (testing old expressions).** With at least two old points, the order
of the lengths of any two rational linear combinations of old displacements can
be decided using finitely many old term comparisons. One can also detect whether
such a combination vanishes. The rational coefficients here describe fixed
finite patterns of participation.

_Proof._ A displacement w has rational coefficients on the old labels summing to
zero. To encode it, clear denominators, split positive and negative counts, and
pad the two lists with one common label to equal power-of-two total, as in
§11.3. The displacement of the resulting pair is w scaled by a known common
positive factor. The following precautions make every comparison legal,
including when a prospective change is actually zero.

For this proof select a greatest old pair AB by finitely many comparisons and
put $u=b-a$, $L=\|u\|>0$. This is a convenient bound for the test. It imposes no
requirement on which pair starts a ruler. For $w=\sum_i c_i x_i$ with
$\sum_i c_i=0$, $\|w\|\le L\sum_i |c_i|$ by subtracting a from each vector.
Choose a positive dyadic h so $h\sum_i |c_i|<1$. The displacements $u+h w$,
$u-h w$ and u are nonzero. Compare the first two separately with u in length.
Both comparisons tie exactly when w vanishes, by adding their squared equations.

For any two displacements now known to be nonzero, clear denominators with the
same multiplier and choose the same power of two for all four lists. Make it
more than four times the largest count total before padding. Pad the first pair
with A, the second with B. The two endpoints of the first pair lie within $L/4$
of A and those of the second within $L/4$ of B, by the triangle inequality on
their weighted displacements. The pairs are therefore separate. This works in
particular for the two preliminary tests. It never asks for a degree of a
vanishing displacement. The numerical bounds justify legal terms. The decisions
themselves are just comparisons of the two resulting pairs. As in §2,
equal-effect subterms contribute one retained effect. $\square$

**Making the internal groupings unambiguous.** Even if the Observer requires
distinct participants at every actual fork, the encoding can be chosen to
guarantee this from old point labels alone. Use the same power-of-two number m
of leaf slots for all four lists. Pad with the same label within each pair. In
the first pair choose m strictly increasing dyadic subdivisions $R_i$ of AB
between fractions $1/2$ and $5/8$, and in the second pair between $7/8$ and 1.
These subdivisions are terms formed by grouping adjacent distinct effects,
without creating marks. Use the same sequence on both sides of a given pair.

For slot i carrying label X, begin with $J(X,A)$, retaining A if $X=A$. This
starts within $L/2$ of A and thus differs from $R_i$. Group the result with
$R_i$ repeatedly for k steps. Each step retains distinction from $R_i$ by
Lemma 1. In the proof the slot now represents

$$
 (1-2^{-k})r_i+2^{-k}(x+a)/2 .
$$

Its distance from $r_i$ is at most $2^{1-k}L$. Choose k so twice this bound is
smaller than the least separation between the chosen anchors, including the
separation of the two ranges. Combine neighboring slots in a balanced binary
tree, always combining consecutive blocks. Each block mean stays within the same
bound of its anchor mean. The two anchor means at any fork are separated by at
least the least anchor separation, so the fork always has distinct inputs. The
two ranges keep the compared pairs separate. Subtracting the final two
expressions in each pair cancels all anchors and multiplies the desired
displacement by the same further factor $2^{-k-1}$. Thus the test never relies
on an oracle for equality of intermediate effects.

**Corollary (reuse and prediction).** For a proposed rational affine position,
test its difference from each existing mark by Lemma 4. If already occupied the
unique occupant can be reused. Otherwise the two requests of §11.3 suffice upon
creation. To answer any given comparison involving this constructed point,
expand each term's participations and substitute the prescribed rational affine
expression. The two resulting displacements are old rational combinations, so
the lemma gives their comparison. This includes any finite composition of
rational constructions. It uses no uncreated marks. It does require access to
answers about old collections beyond a bare point Ordering.

### 12.2 Adding directions with other marks present

If only a given axis frame is relevant, the requests in §10.4 suffice. If a
direction perpendicular to the _entire old span_ is wanted, there is also a
finite request independent of any dimension count. Choose B as center and any
existing unit difference. Create F with BF of that degree. For each old X other
than B require

$$
 B\,J(F,X)\ \sim\ J(B,F)J(B,X).
$$

With B as origin the two lengths are $\|f+x\|/2$ and $\|f-x\|/2$, so the test
says $\langle f,x\rangle=0$. At the proposed solution the displacements are
nonzero and the second pair has no endpoint at B. All tests are legal. Adjoining
an orthogonal unit vector in the proof witnesses existence, and every completion
has the same distances to all old points by the sum of squares. Reflecting F
through B then supplies the negative mark.

For every old combination w and coefficient a, the resulting lengths are fixed
by $\|w+af\|^2=\|w\|^2+a^2\|f\|^2$. This describes the unique completion of such
a step given a complete old system. On a rational grid all resulting questions
can be settled by finite rational calculations in the proof. For arbitrary real
input ratios the formula determines the answer from the completed ratios. No
general terminating equality test on partial records is assumed.

**Limit of prediction from a finite set of old answers.** The preceding
qualification is necessary. There is no procedure that, for every old system,
can predict every such new comparison after only finitely many queries on old
terms.

Take the four old marks $B,X_1,X_2,X_3$ with B at the origin. Choose $0<t<1/10$
satisfying no nonzero rational polynomial. Such t exist because those
polynomials are countable and each has finitely many roots. Use the Gram matrix

$$
 G=\begin{pmatrix}
 1&t^2&t^3\\
 t^2&1+t&t^4\\
 t^3&t^4&2+t
 \end{pmatrix}.
$$

This is positive definite, since in every row the diagonal exceeds the sum of
the absolute off-diagonal entries. Expand the quadratic form and use
$2|ab|\le a^2+b^2$ to see this directly.

A tie of two old lengths satisfies $u^{\mathsf T}Gu=v^{\mathsf T}Gv$ for
rational coefficient columns u,v. Put $H=uu^{\mathsf T}-vv^{\mathsf T}$. The
coefficients of the polynomial $\operatorname{tr}(GH)$ must all vanish. Its
three highest powers force the off-diagonal entries of H to vanish. Its constant
and linear terms leave only multiples of $\operatorname{diag}(1,1,-1)$. But H
has rank at most two, so $H=0$. Every old tie therefore survives every small
perturbation of G. Equality of effects also survives, since positive
definiteness makes it equality of coefficient lists.

Now request the new orthogonal F with $BF\sim BX_1$. The comparison of $FX_2$ to
$BX_3$ is a tie because $G_{11}+G_{22}=G_{33}$. Change $G_{33}$ by a
sufficiently small amount of either sign. Any specified finite set of old strict
judgments survives, as do all old ties, yet the required new answer changes in
either direction. This also defeats a finite adaptive query path on the
unperturbed system. The finite request for F remains valid in all three cases.
What fails is finite prediction from old comparisons alone. Once F exists, the
Observer can ask the new question directly. Its answer must still be consistent
with the earlier system.

### 12.3 Existence and preservation theorem

Begin with the empty record, a single fresh point, or any admissible finite
record. Continue by the following rules.

1. Use a completion whenever a particular consistency witness is needed in the
   proof. A comparison of existing terms can be decided in any way retaining at
   least one completion. If it is already forced, only that outcome is
   available.
2. Create a fresh point for a specified unoccupied rational affine construction,
   or reuse its existing occupant. To add a perpendicular direction follow §10
   or §12.2. If the starting stage is empty or a singleton, introduce fresh
   points until there is a pair. Two distinct represented points always supply
   the first joint effect.
3. Record the requested comparisons involving the new point. For each additional
   question retain the earlier decisions, including ties, and choose
   consistently with them. The comparison and grouping rules apply to every such
   question.

**Proof of continuation.** Induct on the number of steps. Initial models are
given by the empty set, a singleton, and a unit pair respectively. An old
decision selected as in step 1 retains a model. For a construction, take the
previous representation and insert the specified vector, or use the previous
occupant. The rational tests or orthogonal tests just proved give the request.
Any increase of the ambient dimension includes the old space isometrically. By
induction on expressions, all old means, their coincidences, and every
comparison remain the same. Section 7 supplies all five rules on the enlarged
system. This proves the induction for every finite history of these steps. It
also witnesses simultaneous consistency of the axioms about the Observer, the
comparison rules, and the construction rules.

In particular every admissible stage permits more creation. For a nontrivial
finite stage, a shortest pair of original points has no existing point halfway
between them. Bisection therefore supplies a fresh point even without
introducing a further dimension. Every specified midpoint can be realized or
reused. A request for two different points with the same exact position is
impossible, and a contradictory collection of constraints cannot be retained.
Neither obstruction halts all possible creation from the previous admissible
stage.

Lean checks both the
[fresh joint effect](lean/ReasonSpace/ReasonSpace/Continuation.lean#L9) and
[continuation for any finite number of steps](lean/ReasonSpace/ReasonSpace/History.lean#L10).

**No dependence on path.** Two constructions prescribing the same affine
displacement from the same marks give the same position in every completion.
Orthogonal extensions with fixed old distances are unique up to isometry fixing
the old span, by §7. Positions specified in the resulting labeled frame
therefore agree across construction paths up to that same isometry. Where a
request leaves some relationships open, uniqueness is only for the relationships
proved to be forced.

### 12.4 Scope

- For each fixed finite stage, consistent comparisons of all finite groupings
  characterize Euclidean configurations with arithmetic joint effects. This uses
  the third effect in §2.3 and the precise meaning of equal contribution in
  §2.4.
- The Observer can state the requests for the ruler, axes, grids and rational
  subdivisions in the language of comparisons. Their proofs of existence use a
  representation of the earlier answers. No pre-existing continuum of points is
  among the Observer's premises.
- Any finite set of desired locations can be included in some such system by the
  converse theorem. Only countably many finite comparison records can be written
  over a fixed finite alphabet of old labels and one new label. They cannot each
  single out a different one of all real positions. Approximation to arbitrary
  precision, admission of a real location, and exact finite specification are
  distinct.
- The theorem places no cap of three on dimension and makes no empirical claim
  that human observers follow the rules. It also supplies no proof that these
  are the weakest possible assumptions.
