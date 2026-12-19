# Space From Reason Alone — Mathematical formalization

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

## Abstract

When do judgments of relative similarity admit a Euclidean drawing? Starting
with finitely many distinct Entities, an Observer can repeatedly form
Collections whose members contribute equally. Both Entities and Collections can
serve as the subject of a comparison or as either alternative. Although the set
of Entities is finite, a complete system answers infinitely many permissible
questions once there are at least three Entities.

We prove that six laws characterize exactly the complete systems in which
nearness in a Euclidean drawing gives every answer and each Collection lies at
the arithmetic mean of its members (T1). Each question compares two alternatives
at one subject. We first prove that the answers determine a single ordering of
differences, including ties, even for pairs with no endpoint in common. We then
derive a numerical measure for this ordering. The complete answers determine all
distance ratios and the dimension of the affine span, hence the shape up to
similarity (T3). Each law is independent of the other five. Three Entities
suffice to exhibit the failure of representation when any one law is dropped
(T9).

To the author's knowledge, this is the first characterization of Euclidean
geometry, up to similarity, through qualitative comparisons among a finite set
of entities and their recursively formed equal-contribution collections, subject
to the stated restrictions on permissible comparisons.

We also show how to construct rulers, perpendiculars and grids and how to
compare orientations (T5–T8). These constructions give mathematical content to
the question in [Space From Reason Alone](space_from_reason_alone.md) of how an
Observer can arrive at quantitative spatial relations through qualitative
decisions. The theorem concerns the geometry of those decisions and leaves the
physical dimension of space open.

References to the paper use its own section numbers. The
[Lean development](lean/ReasonSpace/README.md) checks both directions of the
representation theorem and proves the independence of the comparison rules
(§44). The [proof index](#lean-proof-index) links each result to its Lean
declaration.

## Part I. Setup

### 1. The Observer and a stage of creation

**Existence and Entities (paper §§1–3).** A designated Observer can make
decisions. There can be individual Entities distinct from the Observer.

**Creation and Point Difference (paper §§3–4).** The initial set $S$ of
individual Entities is empty. A creation adjoins one fresh element to $S$,
distinct from the Observer and every element already in $S$. A history has
finitely many such operations and decisions. There is no prescribed bound on its
length. Names for the elements carry no attributes. A point means an individual
Entity. Write $n=|S|$.

**No Imaginary Points (paper §8).** A decision is made at a stage and refers
only to the current $S$. In particular a request concerning a new point first
introduces its label. A continuation must preserve every answer about the old
Entities and their Collections, even if the Observer never asked the question.

**A Logical Universe (paper §23).** The Observer's existence, intention to
reason consistently, and preferences for Knowledge and Freedom motivate the
choice of rules. They are premises about the intended interpretation. For
another finite construction approach see [Suppes 2001](#ref-suppes-finitism).
The geometric conclusions use only the formal operations and restrictions below.
No claim about the laws of every logic or the physical origin of the universe is
needed.

### 2. Mathematical conventions

Use $P,X,Y,\ldots$ for participants and $i,j,\ldots$ for individual labels. Call
$m/2^k$ dyadic for $m\in\mathbb Z$ and $k\in\mathbb N$. Arithmetic on counts,
functions and their limits belongs to the proof. The Observer has no primitive
for measuring a distance, adding lengths, taking limits or referring to an
uncreated point. Even an expression that occurs in a proof can enter a
Similarity question only by satisfying the formation and participation rules.

## Part II. Definitions

### 3. Finite expressions and contributions

A **description** is a finite binary tree with existing labels at its leaves.
Write $[X,Y]$ for a branch with descriptions $X,Y$. Its two slots may refer to
the same participant. A **Collection** $J(X,Y)$, also written $(X,Y)$, has two
distinct participants as members. A repeated reference in a description never
forms a Collection of a participant with itself.

The **support** of a description is the set of labels occurring in it. For the
proof, assign a list $w$ to each description. A single label $i$ has list $e_i$,
with entry one at $i$ and zero elsewhere. At a branch put

$$
w([X,Y])=(w(X)+w(Y))/2.
$$

This is a count of shares. At a common depth $k$ in a binary expression, a leaf
at depth $j$ counts for $2^{k-j}$ of the $2^k$ slots. The labels with positive
share are precisely the support. Write $P$ also for $w(P)$ when computing with
lists.

### 4. Questions, answers and distinguishability

A question has a subject $P$ and alternatives $X,Y$. Its answer $\sigma(P;X,Y)$
is $+$ for favoring $X$, $-$ for favoring $Y$, and $0$ for a tie. The signs
record three alternatives. In particular a tie is an answer. Write
$X\succeq_P Y$ for $+$ or $0$, $X\succ_P Y$ for $+$, and $X\sim_P Y$ for $0$.
Thus $X\succ_P Y$ reads $X\leftarrow P\mathrel{-}Y$ in the paper.

**Distinguishability (paper §32).** Two participants $P,Q$ are distinguishable
if they give different answers to the same Similarity question. In symbols,
there are alternatives $X,Y$ such that both questions are permissible and
$\sigma(P;X,Y)\ne\sigma(Q;X,Y)$. Only the subject changes. Equivalently, for
some ordered pair of alternatives the weak preference holds for exactly one
subject. Testing both orders includes the case of a tie against a strict
preference. This test is separate from identity of participants.

### 5. Records and consistency

A **record** is a finite set of decisions about permissible questions that we
use as premises in a proof. Every record is a proof artifact. The axioms give
the Observer no operation for keeping or consulting a record. By Universal
Similarity, every permissible question has an answer in the universe even when
our proof leaves that answer unspecified.

A **complete system** assigns one answer to each permissible question on the
current labels and their finite expressions and satisfies all the axioms. A
record is **consistent** if some complete system extends it. A fact is
**forced** by a consistent record if it holds in every such completion. A
decision against a forced fact leaves no completion. One can still reason from
any consistent part of the record.

These quantifiers express the uniformity of the rules in paper §37. A complete
system is a mathematical model of possible answers. The Observer need never
enumerate it. There is no largest allowed nesting depth, and no expression of
infinite depth.

**Construction and proof (paper §§7.2 and 36–39).** Every construction must
terminate after finitely many steps, including all reasoning the Observer uses
to select each step. If the next step depends on earlier answers, the
construction must finish for every sequence of answers consistent with its
premises. The number of steps may depend on the input and the answers. No step
may require the Observer to complete an infinite search or take a limit.

The proof may quantify over all finite expressions and all completions of a
record. To prove that the decisions are possible we need one completion. To
prove that they force a conclusion we must show that it holds in every
completion. Even if the construction uses only individual comparisons and
questions of the form $\sigma(A;B,J(A,C))$ for distinct individuals, the
completion must satisfy the laws on the whole domain of §8. For example,
Stability can require comparisons at arbitrarily large finite depths. Using
fewer questions in a construction leaves both the hypotheses of T1 and the
questions permitted by Participation unchanged.

### 6. Construction language

For distinct individual labels $A,B,C$, **Between**$(A,B,C)$ holds if, for every
pair of Collections $U,V$ built from those labels for which all three questions
are permissible,

$$
 U\succ_A V\ \land\ U\succ_C V\quad\Longrightarrow\quad U\succ_B V.
$$

Here $U,V$ can equivalently range over participants supported on $A,B,C$. An
individual among them would prevent one of the three questions, since that
individual would have to serve as both subject and alternative.

A triple is straight if one is between the other two. A line consists of
mutually straight points. A midpoint is between its endpoints and ties them.

Define the **two decisions** $M(X,T,Y)$ for participants by

$$
 X\sim_T Y,\qquad T\sim_X J(X,Y).
$$

They can be requested only when the expressions and both questions are
permissible. This syntax covers decisions about a point and decisions about a
Collection. It says nothing in advance about the positions of their marks.

### 7. Representation and dimension

A **drawing** is an injective assignment $i\mapsto p_i$ into a real
finite-dimensional inner product space. In this proposed interpretation, the
mark of a participant is $p_X=\sum_i X_i p_i$. A drawing **represents** an
answer when $+$ means $\|p_X-p_P\|<\|p_Y-p_P\|$, $-$ means the reverse, and $0$
means equality. A mark need not be occupied by a point. Different participants
may have the same mark.

In a drawing, write $AB$ for the distance between distinct individual points,
and order differences by these lengths. The dimension is that of the span of the
differences from any one point, taken to be zero for the empty drawing.
Statements about realizability quantify over drawings of the given finite
labels. No drawing is part of the input to the forward theorem.

#### 7.1 Magnitudes in a drawing

Fix distinct labels $a,b$ and use $ab$ as the unit. In the span of the
normalized marks $v_i=(p_i-p_a)/\|p_b-p_a\|$, a set $J$ of existing labels
specifies the convex hull of the $v_i$ for $i\in J$. This describes, for
example, the square bounded by four given corners. The hull belongs to the
mathematical drawing. Its interior supplies no new Entities.

Write $m_d$ for Euclidean $d$-dimensional measure, normalized to agree with
ordinary volume in dimension $d$ ([Wang](#ref-mathlib-volume)). Thus $m_1$
measures length, $m_2$ area and $m_3$ volume, even in a drawing of higher
dimension. Compare finite magnitudes of the same dimension. To join two
measurable figures, take their union when their intersection has measure zero in
that dimension. To remove a measurable part, take the set difference.

## Part III. Axioms

### 8. Formation and domain

**Collection (paper §§7 and 26).** Any two distinct participants may form a
Collection, even if their supports overlap. It can serve in any role in a
Similarity question or be a member of another Collection.

**Equal Contribution (paper §30).** Each member contributes half of a
Collection's total. The contribution of an individual label is the sum of its
shares over all its occurrences, as in §3.

**Uniqueness of Collections (paper §31).** Two descriptions identify the same
participant exactly when every individual label makes the same total
contribution to both. Either description may replace the other inside any larger
description.

**Equivalent formulation without arithmetic.** The same identity test can be
stated using only regrouping. Two descriptions identify the same participant
exactly when a finite sequence of the following replacements connects them. Each
is allowed in either direction inside any description.

$$
[X,Y]\leftrightarrow[Y,X],\qquad
[[X,Y],[U,V]]\leftrightarrow[[X,U],[Y,V]],\qquad
[X,X]\leftrightarrow X.
$$

Each replacement preserves support. The last convention concerns references
only. When reading a description from the leaves up, keep the common participant
whenever the two children name the same one.

**Participation (paper §28).** A question is permissible exactly when its three
participants are pairwise distinct and admit three different representatives,
one label from each support. Every question in an application of a rule,
including its conclusion, must be permissible. There is no answer outside this
domain.

**Similarity, Universal Similarity and Selection (paper §§5–6, 25, 27).** Each
permissible question has exactly one of the three answers. There is no priority
among questions. The order of the names of the alternatives has no significance,
so $\sigma(P;Y,X)=-\sigma(P;X,Y)$. The subject remains the subject.

Equivalently, record two truth values, $X\succeq_P Y$ and $Y\succeq_P X$. Both
are true at a tie. Exactly one is true for a strict answer. Both are false for a
forbidden question, which cannot be entered in a record.

### 9. Laws of comparison

**Transitivity (paper §24).** If $X\succeq_P Y$ and $Y\succeq_P Z$, then
$X\succeq_P Z$.

**Agreement (paper §29).** If $X\succeq_P Y$ and $X\succeq_Q Y$, then
$X\succeq_{J(P,Q)}Y$, strictly if either premise is strict.

**Separation (paper §32).** For $n\ge3$ any two distinct individual Entities are
distinguishable.

**Balance (paper §33).** For $T=J(X,Y)$, $X\sim_T Y$.

**Affinity (paper §34).** If $T=J(X,Y)$ and $X,Y$ are distinguishable, then
$T\succ_X Y$ and $T\succ_Y X$.

**Stability (paper §35).** Given $X\succ_P Y$, put $Y_0=P$ and
$Y_{k+1}=J(Y_k,Y)$. For some finite $k\ge1$, the question is permissible and
$X\succ_P Y_k$. No intermediate answer is required. In particular, a step with
$Y_k=X$ must be skipped.

There is no axiom of endpoint symmetry, order of disjoint differences,
preservation under a common context, spatial dimension, or comparison of gaps.
Each comparison in Balance and Affinity is subject to Participation.

## Part IV. Statements of the results

### 10. Representation theorem (paper §37)

**T1.** Every complete system on $n$ labels has a drawing of dimension at most
$\max(0,n-1)$ representing all its answers. Conversely every drawing gives a
complete system. A Collection's mark in this representation is the arithmetic
mean of its members' marks. The theorem allows zero separation between marks of
different Collections.

### 11. Consequences for decisions (paper §§5–11 and Part V)

**T2.** For a fixed subject, alternatives that tie are interchangeable in common
comparisons. Every nonempty finite family of pairwise comparable alternatives
has a most similar member. Pairing each participant with the same additional
participant preserves the answer when both questions and all pairings are
allowed.

**T3.** A complete system determines the same distance ratios in every drawing
representing it. It determines a symmetric weak ordering of all point
differences, including disjoint pairs, and determines shape up to translation,
isometry of the spans and choice of unit. Intrinsic dimension is well defined.
The triangle inequality holds. An individual point cannot coincide with another.
For $n\ge3$, two participants are indistinguishable exactly when their marks
coincide. For any $n$, indistinguishable participants can replace one another as
alternatives without changing the answer whenever both questions are
permissible. A finite record is consistent exactly when one drawing realizes all
its decisions.

**T4.** Every weak order on the unordered pairs of $n$ labels alone admits
dimension $n-1$ for $n\ge 1$. Equidistance forces that dimension. The diamond in
the paper admits different dimensions until further comparisons are prescribed.

### 12. Consequences for construction (paper §§12–21, 38–44, 46–49, 52 and Appendix A)

**T5.** Between means strict Euclidean betweenness. When both questions are
permissible, the decisions $M(X,T,Y)$ are equivalent to the middle mark being
the arithmetic mean of the other two. The resulting straightness, midpoint
uniqueness, extension, linear consistency, subdivision and the start from
arbitrary consistent triples hold with no change of any old answer. Exact thirds
of a fixed unit are possible. Starting with the two endpoints, bisection and
reflection alone reach exactly the signed dyadic positions. With nested
Collections a single tie on three labels can specify any rational position other
than the endpoints, which are already available.

**Corollary to T1 and T3 (paper §52).** Fix a complete system, a unit $ab$, a
set of existing labels and a dimension $d$. There is a unique value $M$ such
that in every drawing representing the system in that unit, the convex hull of
the selected marks has $d$-dimensional measure $M$. In particular the volume of
a simplex is fixed in every dimension.

The five Common Notions of [Euclid](#ref-euclid) hold for the magnitudes in
§7.1. Fix $m=m_d$ and let $E,F,G,H$ be measurable figures of finite measure.

1. If $m(E)=m(G)$ and $m(F)=m(G)$, then $m(E)=m(F)$.
2. If $m(E)=m(G)$ and $m(F)=m(H)$, then joining $E,F$ and joining $G,H$ give
   equal magnitudes.
3. Under the same equalities, if $F\subseteq E$ and $H\subseteq G$, then
   $m(E\setminus F)=m(G\setminus H)$.
4. If an isometry carries $E$ onto $F$, then $m(E)=m(F)$.
5. If $F\subseteq E$ and $m(E\setminus F)>0$, then $m(F)<m(E)$. In a
   $d$-dimensional space this holds for every compact proper subset of a convex
   figure with nonempty interior.

**Segment form (T3 and T5).** For the examples in paper §52, in 2, 3 and 5 take
$B$ between $A$ and $C$. In 2 and 3 also take $E$ between $D$ and $F$.

1. If $AB = EF$ and $CD = EF$, then $AB = CD$.
2. If $AB = DE$ and $BC = EF$, then $AC = DF$.
3. If $AC = DF$ and $AB = DE$, then $BC = EF$.
4. Segments whose corresponding endpoint marks coincide, directly or after an
   isometry, have equal lengths. The marks may include those of Collections.
5. $AB < AC$ and $BC < AC$.

**T6.** The four points of paper §14 force a plane. Whenever $M(A,B,C)$ holds,
$AD^2+CD^2=2AB^2+2BD^2$. If $A\sim_D C$, then $AD^2=AB^2+BD^2$ (Pythagoras,
paper §46), with no requirement that $AB=BD$. The fifth point completes an
orthogonal frame. The two square constructions are equivalent, including in
larger ambient dimensions. Flatness and Roundness in paper §§42–43 follow.

**T7.** A new point tying each pair of opposite ends of a full frame lies
outside its span. Frames can be extended through every finite dimension. The
grid constructions, sign tests for orientation and prescribed finite precision
hold. Three is the least dimension in which three mutually perpendicular rulers
can supply the three participants in a question. Pairing the origin with one
unit endpoint of each ruler preserves the comparison of those endpoints.

**T8.** Every consistent finite stage admits a further creation, preserving old
answers. The same holds for any prescribed finite number of further creations. A
specific request can be incompatible with a stage.

### 12.1 Independence of the comparison rules

**T9.** With §8 fixed, each of the six laws in §9 is independent of the others.
Dropping any one law admits a system of answers with no Euclidean drawing. Three
labels are necessary and sufficient for each counterexample.

In the two-bit formulation we can also vary totality and the convention that
both bits are false outside the permitted domain. Each is independent of the
remaining requirements. Only the latter omission can leave all permissible
answers unchanged while violating exact equality with the relation read from a
drawing.

### 12.2 A minimum for the golden ratio (paper §53)

**T10.** Write $M=J(A,C)$ and $\varphi=(1+\sqrt5)/2$. Given that C is between A
and B, the three ties in paper §53.1 force $AB/MB=MB/AM=\varphi$. Distances here
may have a Collection's mark as an endpoint.

With no prior geometric facts, the four ties of paper §53.2 on five distinct
labels are consistent and force both $MB/AM=\varphi$ and $AD/BD=\varphi$. Both
counts are minimal. If a consistent finite record has at most three ties **or**
at most four labels, it admits a drawing with all squared distances between
participant marks rational. No such record forces a ratio of two distances whose
square is irrational.

We count specified answers, allowing arbitrary finite Collections. We impose no
dimension bound. The denominator must be positive. A sum of distances does not
count as a single distance. The claim concerns what follows from the answers,
independently of the order of creation. It gives no license to change an earlier
answer to obtain the pattern.

## Part V. Proofs of representation

The proof works first in lists of contributions. In particular a change in a
list is a signed tally. No space of locations, ordering on lengths, or common
scale has yet been supplied. In the forward proof Affinity enters in §19,
Stability in §§20 and 23, and Separation in §26.

### 13. Proof of the list description and the domain test

**Equivalence of the two identity tests.** Each replacement in §8 preserves the
list of total contributions in §3. For the converse, take two descriptions with
equal lists and let $k$ be the maximum of their depths. Extend each shallower
leaf to depth $k$ using $X\mapsto[X,X]$. This is an operation on references in
the proof. Each label $i$ now occurs $2^k w_i$ times in each tree.

Any two leaves in a tree of uniform depth can trade places. For siblings use the
first replacement. For leaves in the same half use induction within that half.
For leaves in opposite halves, write the tree as $[[X,Y],[U,V]]$, using swaps to
put the chosen leaves in $X$ and $U$. Regroup to $[[X,U],[Y,V]]$, exchange the
leaves inside $[X,U]$ by induction, then undo the regrouping and the preliminary
swaps. Thus no other leaf has moved. Matching the leaves one at a time and
reversing the extension of the second tree gives a finite sequence of
replacements.

This also gives a finite identity test. At the common depth, match occurrences
of each label in one description with occurrences in the other. No search
through all rewrites is needed. Every description names a legal participant by
induction. If the two children name the same one, replace one description by the
other and replace $[X,X]$ by $X$. Otherwise form the Collection.

**Available lists.** Induction on expressions gives nonnegative dyadic entries
summing to one. Conversely clear denominators to $2^k$ and fill that many slots
with labels according to the numerators. Combine the halves recursively. If two
halves give the same list, retain just one of those participants. This proves
that every such list is available using finite expressions. It proves neither
the existence of a point with those shares nor the existence of any extra label.
For dyadic distributions in free midpoint algebras see
[Ježek and Kepka 1976](#ref-jezek-kepka). The averaging identities are related
to the midpoint algebra of [Escardó and Simpson 2001](#ref-escardo-simpson).

For the rest of the forward proof suppose $n\ge3$. Call a list **full** if all
its shares are positive. Such lists exist by attaching the labels one at a time.
Any three distinct lists including a full one pass Participation. The other two
admit distinct representatives, since otherwise both would be concentrated on
the same single label. Choose a third from the full list. A pair with a full
member is full.

Let $D$ be the additive group of signed dyadic lists of sum zero. For a full
$P$, any finite family of shifts $P+2^{-k}v$ with $v\in D$ is full for
sufficiently large finite $k$, by the positive minimum share. In each
calculation below, a shift is used as a participant only when it is a
nonnegative list of sum one. Multiples along a line of lists are restricted to
available dyadic lists.

### 14. Proof of the local comparison rules (first part of T2)

The two truth values of §8 make the weak relation total on every permitted pair.
The four cases of Transitivity in paper §24 imply weak Transitivity by splitting
each premise into a tie or a strict preference. Conversely, if one premise is
strict, a reverse weak conclusion would contradict that premise by weak
Transitivity. Two tied premises give both directions. Thus the Transitivity rule
in §9 is equivalent to paper §24. Splitting the two premises of Agreement in the
same way gives the tie, strict and mixed cases of paper §29. Reversing the
alternatives gives the other direction. Opposed strict preferences give no
premise for Agreement.

If $X\sim_P Y$, weak Transitivity in both directions gives $X\succeq_P Z$
exactly when $Y\succeq_P Z$, and likewise with $Z$ first. This proves
substitution for all three answers, including the mixed strict rules, whenever
the questions are available. Induct on the size of a pairwise comparable family,
keeping the better of the current best and the next member, retaining either at
a tie. Transitivity proves maximality at each step.

**Agreement on ties.** If two distinct subjects both tie the alternatives,
Agreement applied in both orders gives a tie at their mean whenever the question
is permissible. For identical input lists the mean is the original list, so the
comparison is already known.

### 15. Proof of constancy along a ray of subjects

Fix different alternatives $X,Y$ with full mean $M$. For $v\ne0$ write
$f(t)=\sigma(M+tv;X,Y)$ whenever permissible. Balance gives $f(0)=0$. Opposite
arguments with answers have opposite signs, since any other combination would
force a strict answer at zero by Agreement.

For sufficiently small arguments every subject is full and avoids $X,Y$. Halving
preserves the sign by Agreement with zero. Two nonnegative signs add to a
nonnegative sign whenever all three arguments are in this interval. Average the
subjects, then undo halving. The result is strict if either was strict. Negating
gives the other direction. Any two positive arguments in this interval are
integer multiples of a common smaller positive step whose change is dyadic.
Indeed their ratio is rational by a nonzero entry of $v$, and Bézout's identity
for the relatively prime multipliers gives the step as an integral combination.
Repeated addition stays in the interval. This proves constancy near zero on each
ray.

For a distant strict answer, repeated halving toward zero preserves it unless a
subject hits an alternative. If the next argument $t/2$ hits a hole, the other
hole is $-t/2$. Suppose $f(t)=+$. Either $f(t/4)=+$, or $f(-t/4)\ge0$. In the
latter case averaging $t$ and $-t/4$ gives $f(3t/8)=+$. These interior arguments
are full and no further hole intervenes. The negative case follows by reversal.
Finally a distant tie on a ray with a strict local sign would combine with a
small opposite argument to give the wrong strict sign on the original ray.
Choose the small argument to avoid the two holes at the mean. Thus every
available answer on a positive ray is the same, even at a subject missing some
labels.

### 16. Proof of separate scaling at a full subject

Figures F1–F3 are schematic drawings of contribution lists. They show addition,
scaling and taking means. No length or angle in these drawings is used to infer
a Similarity answer.

**The actual question.** At a full subject $P$, write

$$
 R_P(z,u)=\sigma(P;P+z-u,P+z+u)
$$

only when this question is permissible. For $z=0$ Balance gives a tie. For the
reflection and scaling arguments assume that $z,u$ are nonzero changes,
$z\ne\pm u$, and all four lists $P\pm z\pm u$ are full. These conditions make
both alternatives and their reflections in $P$ distinct from $P$ and from one
another.

By Balance, $P$ ties each alternative with its reflection. By §14 we may
substitute the reflection in the comparison. Reflecting the first alternative
interchanges $z,u$. Reversing the alternatives negates $u$ and reverses the
sign. By interchange, negating $z$ also reverses it.

**Scaling lemma.** If the same conditions hold for $(tz,u)$, where $t$ is
positive rational and $tz$ is dyadic, then $R_P(z,u)=R_P(tz,u)$. The four full
lists at each end of the comparison suffice, regardless of the size of $u$.

Consider the pairs centered at $P+z$ and $P-tz$, each with offsets $-u,+u$.
Their centers and the mean $Q=P+(1-t)z/2$ of the centers are full. From each
center, $P$ and $Q$ lie on the same ray. Suppose first that $Q$ is distinct from
all four alternatives. Reflecting the first pair in $Q$ gives the second in
reverse order. Hence the signs at $Q$ are opposite by Balance and §14. By §15
they are opposite at $P$ as well. The signs at $P$ are $R_P(z,u)$ and
$R_P(-tz,u)$, proving the equality.

![Two pairs with opposite endpoints joined through Q](figures/formal_reflection.svg)

_Figure F1: Reflection through $Q$ exchanges the two pairs and reverses the
offsets. Each dashed segment has midpoint $Q$._

If $Q$ coincides with an alternative, compare first with $(rz,u)$ and then with
$(tz,u)$. For sufficiently small positive dyadic $r$ all four lists
$P\pm rz\pm u$ are full since $P\pm u$ are full. Only finitely many $r$ give
$rz=\pm u$ or a coincidence at either intermediate subject. Choose any other
such $r$. Interchanging the arguments gives scaling in the second argument.

**The extended sign.** For arbitrary nonzero $z,u\in D$, set
$F_P(z,u)=R_P(az,bu)$ using sufficiently small positive dyadic factors $a,b$
satisfying the conditions above. To connect two choices, first reduce the first
factor to one common smaller value avoiding both forbidden pairs, then change
the second factor, then restore the intended first factor. Fullness is preserved
under reduction of one factor by convexity. The scaling lemma gives the same
sign throughout. Thus $F_P$ agrees with $R_P$ wherever the reflection conditions
hold and is defined even when $z=\pm u$. Set $F_P$ to zero if either argument is
zero. In particular, a value assigned on a missing diagonal gives no answer to a
forbidden question.

For different nonzero $v,w$ the ranking at $P$ of the two changes is the
comparison of $P+sv,P+sw$ for a sufficiently small positive dyadic $s$. Its sign
is $F_P((v+w)/2,(w-v)/2)$, independently of $s$. For $v=-w$ use Balance. For
identical changes record a tie in the ranking. A single sufficiently small scale
for each triple proves Transitivity.

### 17. Proof of invariance for shifts along the two arguments

Keep the operands $az,bu$ small and unequal up to sign. Shift the subject from
$P$ to $P+\delta z$ keeping the alternatives $P+az\pm bu$ fixed. For
$|\delta|<a/2$ the two subjects are on one ray from the same center. Avoid the
finitely many $\delta$ for which the new question is unavailable. Section 15
preserves the sign. Section 16 restores the first argument from $(a-\delta)z$ to
$az$. The same argument works along $u$.

![Two subjects on the same ray from the center of a fixed pair](figures/formal_shift.svg)

_Figure F2: Moving the subject along $z$ leaves the alternatives fixed. The
offset of their center from the subject changes from $az$ to $(a-\delta)z$._

For a move to another full base along a dyadic combination of these two
directions, subdivide it into sufficiently many equal power-of-two steps and
perform each step in its two components. The segment has a positive lower bound
for every entry, so the detours and all operand shifts can be chosen full.
Halving the step further avoids the exceptional nonzero values. Thus the sign is
invariant for the entire move. In particular comparisons of $v,w$ are preserved
when the base moves by a dyadic combination of $v,w$.

### 18. Proof of addition of signs

Fix $P,u$. Two nonnegative signs $F_P(z,u),F_P(z',u)$ imply $F_P(z+z',u)\ge0$,
strictly if either input is positive. For $u\ne0$ use subjects $P-stz,P-stz'$
and their mean with fixed alternatives $P\pm su$. Choose a positive dyadic $t$
avoiding the finitely many coincidences with alternatives, then a common small
positive dyadic $s$ making everything full. Sections 16–17 identify all three
signs. Agreement gives the claim. For equal subjects use scaling. For a zero
second slot the result is immediate. Reversing signs proves addition of two
zeros and symmetry gives the law in either slot.

### 19. Proof of the null subgroup and the least rank

At this base call $v$ **null** if $F_P(v,w)=0$ for every $w$. For $v\ne0$
suppose $F_P(v,v)\le0$. For sufficiently small positive dyadic $s$, the
definition in §16 gives

$$
 F_P(v,v)=R_P(3sv/4,sv/4)=\sigma(P;P+sv/2,P+sv).
$$

Thus $P$ does not favor $P+sv/2$ over $P+sv$. Affinity implies that $P$ and
$P+sv$ are indistinguishable. Ask both about $P\pm sw$. The former ties these
alternatives, so the latter does too, for any fixed $w\ne0,\pm v$ and
sufficiently small $s$. Shift the base back using §17 to obtain $F_P(-v,w)=0$.
Taking $w=2v$ also covers the skipped diagonal by scaling. Thus every non-null
change has strictly positive diagonal sign.

The null changes form an additive subgroup closed under halving by §§16 and 18.
Adding a null change in either slot preserves the sign, by adding it and then
its negative. Write $L(v)$ for the rank of $v$, smaller for more similar, using
the ranking of §16. Nonzero null changes tie because their difference is null.
Any such change $w$ ranks below every non-null $v$, as the slots
$(v+w)/2,(v-w)/2$ give the positive diagonal sign of $v$. Give zero the null
rank, adjoining a least element if needed. We now have for all arguments,
including skipped cases,

$$
 F_P(z,u)=\operatorname{sgn}\bigl(L(z+u)\ \text{compared with}\ L(z-u)\bigr),
$$

where a larger first rank means a positive sign. In particular $L(-v)=L(v)$,
adding a null change preserves rank, multiplying both changes by the same
positive dyadic preserves their order, and $L(av)$ increases strictly with
positive dyadic $a$ for non-null $v$. The last assertion uses the two positive
multiples of $v$ in the slots for comparing a smaller to a larger multiple.

### 20. Proof of the Archimedean bounds

There is no strict peak. For positive dyadic $a,b$, $L(z)$ cannot exceed both
$L(z-at)$ and $L(z+bt)$. Otherwise $F_P(2z-at,t)>0$ and $F_P(2z+bt,t)<0$ by
separate scaling. Adding the nonnegative diagonal sign $F_P((a+b)t,t)$ to the
first contradicts the second.

For $L(x)<L(y)$ there is $q=1-2^{-k}$ with $k\ge1$ such that $L(x)<L(qy)$. For
$x=0$ this is immediate. Otherwise apply Stability to the two small changes from
$P$ at a common scale. Every modified change remains small. The successful
comparison avoids any forbidden equality.

For every non-null $h$ and every $v$, some positive integer multiple of $h$
outranks $v$ in size. Reverse $h$ if necessary so $F_P(v,h)\ge0$. Adding its
positive diagonal to $F_P(2v,h)$ gives $L(v+h)>L(v)$. Choose $q=1-1/m$ as above
with $L(q(v+h))>L(v)$. The argument $q(v+h)$ is the weighted mean of $v$ and
$(m-1)h$ with weights $q,1/m$. The absence of a strict peak gives
$L((m-1)h)>L(v)$. This supplies the comparison bound used in Archimedean
measurement ([Hölder 1901](#ref-holder)) directly from the finite witness in
Stability.

### 21. Proof that the ranking is independent of the full base

Write $L_P,L_Q$ for the rankings at full bases $P,Q$ and put $h=Q-P$. If $h$ is
non-null at $P$, §17 gives the same property at $Q$ and the same comparisons of
$h$ against every positive dyadic multiple of every $v$. By §20 a change is
non-null exactly when one of those multiples exceeds $h$. Thus the two bases
agree on which changes are null.

For non-null $v$ put

$$
 b_P(v)=\sup\{a>0\text{ dyadic}:L_P(av)\le L_P(h)\}.
$$

The bounds in §20 in both directions make this positive and finite. The
comparisons just established give $b_P(v)=b_Q(v)$. Strict increase along a ray
gives strict comparisons below and above the cut.

If $L_P(v)<L_P(w)$ for non-null $v,w$, choose $q$ from §20 with
$L_P(v)<L_P(qw)$. For every positive dyadic $a<b_P(w)/q$ we have
$L_P(av)<L_P(aqw)<L_P(h)$. Thus $b_P(v)\ge b_P(w)/q>b_P(w)$. Choose a dyadic $a$
strictly between the two cuts. At $Q$ this gives $L_Q(av)<L_Q(h)<L_Q(aw)$, hence
$L_Q(v)<L_Q(w)$. Reversing the roles of $P,Q$ proves the converse, so ties agree
too.

If $h$ is null but some $v$ is non-null at $P$, first go to $Q+sv$ for small
positive dyadic $s$. This first displacement is non-null at $P$. The return to
$Q$ is along a non-null direction in the common order. If no direction at $P$ is
non-null, none can be non-null elsewhere, by reversing the argument. Denote the
common order and sign by $L,F$.

For two distinct individual Entities $A,B$, take the change from the list of $A$
to the list of $B$. Reversing the pair negates the change and preserves its rank
by Balance (§16). Thus $L$ gives a weak order on unordered pairs. Any two such
changes can be compared at the same full base after a common reduction, even if
the pairs share no endpoint. Section 16 shows that the scale chosen for this
comparison is immaterial, and §21 shows the same for the base. We therefore have
a common ranking before assigning numbers to its ranks. Section 23 verifies
agreement with the original questions, and §28 gives a direct test for disjoint
pairs.

![The same changes at two full bases](figures/formal_ranking.svg)

_Figure F3: The dashed segments translate one comparison to the other. For
sufficiently small common $s$, the two subjects give the same ranking of $v$ and
$w$._

### 22. Proof of a numerical measure for the ranking

If all changes are null take $N=0$. Otherwise fix a non-null change $e$ and put
$N(v)=\sup\{r\ge0\text{ dyadic}:L(re)\le L(v)\}$. Section 20 gives finite bounds
and positivity on non-null changes. This cut is monotone, even and zero on the
null subgroup. For non-null $v$ choose dyadics $0\le r<N(v)<t$. Then
$L(re)<L(v)<L(te)$. Scaling these comparisons by a positive dyadic $a$ gives
$ar\le N(av)\le at$. Letting the bounds approach $N(v)$ gives $N(av)=aN(v)$. For
null $v$ both sides vanish. For $L(x)<L(y)$, §20 yields $N(x)\le qN(y)<N(y)$.
Hence the cuts reproduce and reflect the entire order.

Take positive dyadics $a>N(x)$ and $b>N(y)$. Set $z=ab(x+y)$ and $t=ay-bx$. The
two expressions $z-bt=(a+b)bx$ and $z+at=(a+b)ay$ have measure at most
$ab(a+b)$. The no-peak property gives the same bound for $N(z)$. Divide by $ab$
and let the upper bounds decrease to $N(x),N(y)$. Thus $N(x+y)\le N(x)+N(y)$. In
particular a change by a dyadic fraction of a fixed list changes the measure by
at most that fraction of its measure. These cuts are used to prove existence of
a representation. They are never a task assigned to the Observer.

### 23. Proof that the measure recovers every answer

We must show that $\sigma(P;X,Y)$ is the comparison of $N(X-P),N(Y-P)$ even when
some labels are absent from a list. Set $M=(X+Y)/2$, $z=M-P$, $u=(Y-X)/2$. The
predicted sign is $F(z,u)$.

**Both alternatives full.** For $z=0$ use Balance. Otherwise move the subject to
$P'=M-sz$ with $s$ a sufficiently small positive dyadic, avoiding $sz=\pm u$.
Section 15 preserves the answer. The four lists $P'\pm sz\pm u$ are
$X,Y,X-2sz,Y-2sz$. All are full because $X,Y$ have a positive minimum share.
Thus §16 applies directly at $P'$, even for large $u$. We obtain
$R_{P'}(sz,u)=F_{P'}(sz,u)=F(z,u)$ by §§16 and 21.

**One full alternative.** Suppose $Y$ is full. Then $M$ is full. Again handle
$z=0$ directly and otherwise move to $P'$ as above. The opposite
$X'=2P'-X=Y-2sz$ is full for sufficiently small $s$ and differs from $Y$. By
Balance $P'$ ties $X,X'$. Transitivity reduces to two full alternatives.
Evenness of $N$ and separate scaling give the prediction for the original
subject.

**Neither alternative full, unequal predicted measures.** Between the two
measures choose the measure of a dyadic fraction (strictly between zero and one)
of the larger change from $P$. Mix the resulting list with a full list in a
sufficiently small positive dyadic share. Section 22 retains both strict
inequalities. This gives a full alternative distinct from all three
participants. The preceding case and Transitivity force the sign.

**Neither alternative full, equal positive measures.** A strict preference would
survive, by Stability, at some finite step toward the losing alternative. That
step strictly reduces its positive measure from the subject. The unequal case
just proved forces the opposite answer.

**Neither alternative full, equal zero measures.** Here $N(X-Y)=0$. Every full
subject ties these alternatives. Indeed their two measures from that subject
coincide by the triangle inequality. For a strict preference Stability would
produce a full modified alternative with measure at most that of the alleged
winner, contrary to the one-full case. Choose a full subject $T\ne P$. If $P$ is
full, pairing it with any individual label gives such a $T$. Otherwise any full
list works. Both $T$ and $(P,T)$ are full, so neither can be $X$ or $Y$. Both
therefore tie the alternatives. Agreement excludes a strict answer at $P$.

This finishes the passage from local answers to a single measure.

### 23.1 Proof of preservation under a common context (remainder of T2)

Pairing $P,X,Y$ each with $T$ changes the two lists of differences from
$X-P,Y-P$ to $(X-P)/2,(Y-P)/2$. By §§22–23 the comparison is unchanged,
including at a tie. This calculation does not require the support of $T$ to be
disjoint from any of the other supports.

### 24. Proof of extension and reflection

The group $D$ is dense in the real space of lists of sum zero. In the basis
$e_i-e_o$ for one fixed label $o$, the triangle inequality bounds $N$ by a
constant times the sum of absolute coefficients. Thus $N$ extends uniquely by
continuity to a seminorm on this real space. Approximation preserves the
triangle inequality and gives real absolute homogeneity.

For every positive integer $k$, separate scaling of the sign gives
$N(x-ky)\le N(x+ky)$ if $N(x-y)<N(x+y)$, first for dyadic lists and then by
continuity for any such strict inequality. Suppose the original measures tie.
Replace $x,y$ by $x+t(x+y),y+t(x+y)$ for $t>0$. The difference stays the same
and the sum is multiplied by $1+2t$. Unless both measures vanish this gives
strictness. Taking $t$ down to zero gives the weak inequality. Replacing $y$ by
$-y$ yields equality. If both measures vanish, $x,y$ are null by the triangle
inequality.

This proves the equalities at integers. Interchanging $x,y$ using evenness,
multiplying by a denominator and dividing back gives every rational factor.
Continuity gives

$$
 N(x-y)=N(x+y)\quad\Longrightarrow\quad
 N(x-ty)=N(x+ty)\quad(t\in\mathbb R).
$$

This is the isosceles orthogonality relation studied by
[James 1945](#ref-james). Taking half the sum and half the difference of two
vectors $u,v$ of equal measure gives the exchange law $N(au+bv)=N(bu+av)$ for
all real $a,b$. For $a+b\ne0$ use the displayed identity with $t=(a-b)/(a+b)$
and homogeneity. The other case uses evenness.

### 25. Proof of the parallelogram identity

First suppose $N(z+w)=N(z-w)=N(z)$. Then $N(z+kw)=N(z)$ for every nonnegative
integer $k$. For induction, exchange $z+w$ and $z$ with coefficients $k+1,-k$
and use §24 at $-k$. Hence $kN(w)\le2N(z)$ for all $k$, forcing $N(w)=0$.

If $N(x)=1$, $N(z-x)=N(z+x)$ and $a,b\ge0$, then equality of $N(z+ax)$ and
$N(z+bx)$ implies $a=b$. Otherwise exchange these two vectors with coefficients
$-b/(a-b),a/(a-b)$ to get $N(z)=N(z+(a+b)x)$. Reflection gives the opposite
equality too, contrary to the preceding paragraph.

Now suppose $x,y$ have measure one and $N(x-y)=N(x+y)$. Put $w=ax+by$, $r=N(w)$.
Reflection gives $N(ax-by)=r$, so $|a|\le r$. Exchange $w$ and $rx$ with
coefficients $r,-a$. Reflecting a sign gives

$$
 N((r^2-a^2)x+ab y)=|rb|=N(b^2 x+ab y),
$$

where the second equality exchanges $x,y$ and uses $N(bw)=|b|r$. The preceding
uniqueness result with $z=ab y$ forces $r^2=a^2+b^2$. Normalization gives the
same sum of squared component measures for any pair satisfying the reflection
hypothesis. A null component drops out by the triangle inequality.

For arbitrary non-null $x,y$ put $u=x/N(x),v=y/N(y)$. The pair $u+v,u-v$
satisfies the reflection hypothesis since $N(2u)=N(2v)$. Thus

$$
 N(au+bv)^2=\tfrac14(a+b)^2N(u+v)^2+\tfrac14(a-b)^2N(u-v)^2.
$$

Adding this identity for $b$ and $-b$ and using the same formula for the two
single components proves $N(x+y)^2+N(x-y)^2=2N(x)^2+2N(y)^2$. Null cases are
immediate.

### 26. Proof of the forward representation (T1)

Quotient the real list space of sum zero by the kernel of $N$. The resulting
norm satisfies the parallelogram identity of §25. We use the real version of the
[Jordan–von Neumann characterization](#ref-jordan-von-neumann). The 1935 paper
treats complex spaces and notes the analogous real case. Here the inner product
is $(N(x+y)^2-N(x-y)^2)/4$. The
[Lean construction](lean/ReasonSpace/ReasonSpace/Representation/InnerProduct/Inner.lean#L10)
verifies the identity on the quotient and applies
[mathlib's real inner product construction](#ref-mathlib).

Map a list $X$ to the class of $X-e_o$. This gives exactly the weighted sum of
the images of the labels. Pairing averages the images and §23 recovers every
answer. If two labels had the same image, they would give the same answer to
every question both could answer, violating Separation. The quotient has
dimension at most $n-1$. For $n<3$ no questions are permitted. Use the empty
assignment, a single origin, or two distinct marks on a line as appropriate.
This proves T1 in the forward direction.

### 27. Proof of the converse (T1)

Assign arbitrary distinct positions to the current labels. Evaluate lists by
weighted sums. Equality of lists implies equality of positions, and every pair
averages the two positions. Restrict comparison of distances to the permitted
questions. Numerical order gives Selection and Transitivity. For fixed
alternatives the expression

$$
 \|p_P-p_Y\|^2-\|p_P-p_X\|^2
 =2\langle p_P,p_X-p_Y\rangle+\|p_Y\|^2-\|p_X\|^2
$$

is affine in the subject. Its value at a pair is the average of the two values,
which proves Agreement, including strictness. This is the
intermediate-preference property discussed in
[Demange 2012, §2.1](#ref-demange).

The pair ties its members, proving Balance. For Affinity, distinguishable
members have different positions, since coincident marks never distinguish
participants. Each member is then half as far from the pair as from the other
member, so each strictly prefers the pair.

For Separation when $n\ge3$, start with a full list and pair it repeatedly with
each of two distinct labels separately. The resulting full lists can be put
within a third of the separation of the corresponding marks in finitely many
steps. The two labels favor opposite lists and §13 permits both questions. For
Stability, $p_{Y_k}-p_P=(1-2^{-k})(p_Y-p_P)$. For a strict preference choose a
finite $k$ making this length greater than $\|p_X-p_P\|$. The new list retains
every label of $Y$ and thus the original distinct representatives work.
Strictness excludes equality with $X$, and the positive length excludes equality
with $P$. All axioms hold. This completes T1.

## Part VI. Proofs of consequences for decisions

### 28. Proof of symmetry, comparison and uniqueness (T3)

In any drawing the separation of two marks is symmetric. Disjoint differences
$AB,CD$ can be compared by asking $(A,C)$ about $(B,C)$ and $(A,D)$. These three
lists are distinct and representatives $A,B,D$ work. The two lengths being
compared are $AB/2,CD/2$. Shared endpoints use the original question. This gives
one ordering with ties. In particular the cycle in Figure 4 of the paper would
require $AB<AZ$, $BZ<AB$ and $AZ<BZ$ simultaneously.

![Three midpoints used to compare disjoint distances](figures/formal_disjoint.svg)

_Figure F4: From $(A,C)$ the heavy segments to $(B,C)$ and $(A,D)$ are parallel
to $AB$ and $CD$, respectively, and half as long._

More generally, take any full list $P$ and two changes $v,w$ from §13. After
common reduction the question at $P$ between $P+sv,P+sw$ compares their image
lengths in **every** drawing. With nonzero distinct list changes this is
permissible. Equal changes give identical lengths. For two nonzero point
differences, apply this also to their positive integer multiples. All
comparisons of the ratio with positive rationals are thereby fixed. Density
determines the ratio. With two points there is only one length to normalize.
This gives the uniqueness assertion behind the measurement interpretation of
comparative data, related to [Tversky and Krantz 1970](#ref-tversky-krantz).

Choose a unit and subtract one origin. The identity
$2\langle x,y\rangle=\|x\|^2+\|y\|^2-\|x-y\|^2$ recovers the Gram matrix.
Sending corresponding generators to each other preserves all inner products and
is well defined since every zero combination has squared length zero in both
drawings. The spans are isometric. This proves intrinsic dimension and relative
shape are fixed. Translation and common positive scaling preserve all answers.
Non-coincidence for individual points follows from §26 and the triangle
inequality from the inner product norm.

#### 28.1 Proof that answers as subjects suffice (T3)

Suppose $n\ge3$ and participants $P,Q$ have marks at distance $d>0$. Form
$J(P,Q)$ and mix it once with $P$. Its mark is now at distance $d/4$ from the
mark of $P$. Mix this list with a full list in a sufficiently small positive
dyadic share. The resulting full list $X$ has distance strictly between $0$ and
$d/2$ from $P$. Do the same for $Q$ to obtain $Y$. These are finite Collections
on the existing labels.

By the triangle inequality $P$ strictly favors $X$ and $Q$ strictly favors $Y$.
Both alternatives differ from each other and from both subjects. Their full
support permits both questions. Conversely, coincident marks give the same
answer to every common question by T1. Substitution as either alternative then
also leaves the comparison unchanged. For $n<3$ there are no permissible
questions in any role.

### 29. Proof of the finite record test (T3)

Take an $n$ by $n$ symmetric positive semidefinite matrix $G$. One may
optionally translate a chosen label $o$ to the origin when $n\ge1$, fixing row
$o$ to zero. Set $q(v)=v^{\mathsf T}Gv$. Require $q(e_i-e_j)>0$ for distinct
labels. For each recorded question impose the given comparison between $q(X-P)$
and $q(Y-P)$.

If a completion exists, §26 gives such a Gram matrix. Conversely $q$ induces an
inner product on the quotient by its kernel. Indeed nonnegativity of $q(u+tv)$
for all real $t$ forces $u^{\mathsf T}Gv=0$ whenever $q(v)=0$. Send $i$ to the
class of $e_i$. These images are distinct and §27 completes all the decisions.
The empty record on the empty set is immediate. This is the Gram criterion of
distance geometry ([Schoenberg 1935](#ref-schoenberg)) applied to finite shares.
Equivalently one can use $n$ real coordinates per label and write just a finite
system of polynomial equalities and strict inequalities after clearing powers of
two. The test uses no additional labels. Rational grid drawings can be checked
by finite exact arithmetic. The equivalence is a feasibility criterion. It gives
no uniform depth at which one can stop forming Collections and declare a record
consistent.

For a given permissible question, impose each of its three possible answers in
turn on the same matrix test. For a consistent record at least one test
succeeds. The answer is forced exactly when only one succeeds, by the definition
of a forced fact in §5. This reduces the question about all completions to three
finite systems involving only the labels in the record's universe.

#### 29.1 Checking a rational witness

Suppose someone supplies a finite list of decisions and rational coordinates for
each label. We can check the proposed drawing without taking square roots.

1. Reject the drawing if any two labels have identical coordinates.
2. For each question, compute the shares of each participant by averaging up its
   description. Reject repeated participants, even if their descriptions differ.
   Check for three distinct representatives with positive shares in their
   respective roles.
3. Average the coordinates up the same descriptions. Sum the squared coordinate
   differences from the subject to each alternative. Check that the order of the
   two sums, including equality, matches the recorded answer.

All the arithmetic is rational. The shares in step 2 give exactly the identity
and support tests of §8. By induction on the description, interpreting each
coordinate in the reals gives the corresponding coordinate of the mark in T1.
The two sums are therefore the squared Euclidean distances. By §27, acceptance
gives one complete system satisfying the entire record. Rejection rules out that
particular witness. Another drawing may still work.

### 30. Proof of the dimension claim about point orderings (T4)

Assign a positive integer rank $r_{ij}$ to each tie class. Put $S_{ii}=0$ and
$S_{ij}=1+\varepsilon r_{ij}$ off the diagonal. On coefficient lists of sum zero
set $q(c)=-\tfrac12\sum_{i,j}c_i c_j S_{ij}$. At zero perturbation this is
$\tfrac12\sum_i c_i^2$. If the largest rank is $R$, the perturbation is at most
$\varepsilon R n\sum_i c_i^2/2$ in absolute value. Choose $0<\varepsilon<1/(Rn)$
for $n\ge2$. This is a positive definite form on an $(n-1)$-dimensional space.
Map $i$ to $e_i-e_o$. Squared separations are $S_{ij}$ and the images affinely
span the space. This proves the point-order result including ties, as in
[Almendra-Hernández and Martínez-Sandoval, Prop. 8](#ref-almendra-martinez). A
singleton is immediate. For equal distances the same calculation gives the
positive definite form $\ell^2\sum_i c_i^2/2$, forcing dimension $n-1$ by the
Gram identity. In particular an equilateral triple is never collinear.

### 31. Proof for the diamond and the fold (T4)

Take $A=(-1,-1,0)$, $C=(1,1,0)$ and $B=(1,-1,2)$. For the flat diamond take
$D=(-1,1,-2)$, and for the fold take $D=(1,-1,-2)$. In both drawings the five
squared distances other than $BD^2$ are eight. The values of $BD^2$ are
respectively 24 and 16, so the orderings agree.

The origin lies halfway between $A$ and $C$. In the flat drawing $D=-B$, so the
two independent vectors $B,C$ span the drawing. In the fold, $B+D=(2,-2,0)$ and
$B-D=(0,0,4)$ are independent of each other and perpendicular to $C$. Thus the
second drawing spans three dimensions.

![Flat diamond and projection of the folded diamond](figures/formal_fold.svg)

_Figure F5: The midpoint $O$ of $AC$ coincides with the midpoint $M$ of $BD$ in
the flat diamond (left). In the fold (right, projected), the midpoints
separate._

Ask $A$ about $(A,C)$ and $(B,D)$, choosing representatives $A,C,B$. The mark of
$(A,C)$ is the origin in both drawings. In the flat drawing the mark of $(B,D)$
is also the origin. In the fold it is $(1,-1,0)$, at squared distance four from
$A$ instead of two. The same permissible question therefore gives a tie in the
first drawing and a preference for $(A,C)$ in the second. This distinguishes the
two arrangements in Figure 9 of the paper.

## Part VII. Proofs of the constructions

### 32. Proof of betweenness (T5)

For a mark on the segment, the affine formula in §27 preserves every strict
agreement of the ends. Conversely write $a,b,c$ for the three marks and suppose
$b$ lies outside $[a,c]$. Choose in the proof the nearest $q$ on that closed
segment. Moving toward either endpoint $x$ cannot decrease squared distance to
first order. Hence $\langle b-q,x-q\rangle\le0$. For $0<t\le1$,

$$
 \|x-(q+t(b-q))\|^2\ge\|x-q\|^2+t^2\|b-q\|^2>\|x-q\|^2.
$$

For each of $t=1$ and $t=1/2$, the strict comparison of the outer terms persists
at both endpoints when we replace $q$ by a sufficiently close internal dyadic
division $u$ of $[a,c]$. By §13 this is the mark of a Collection $U$ of $A,C$.
No point at $q$ is requested.

The case $t=1$ lets both endpoints favor $U$ over $B$. This alone would suffice
for a test asking only the endpoints. On the segment the triangle inequality
rules out any such joint improvement. But $B$ cannot answer that question, since
it would be one of its own alternatives.

For the test in §6 put $V=(U,B)$. The case $t=1/2$ says that $A,C$ both favor
$U$ over $V$. Since $u\ne b$, $B$ strictly favors $V$. For each question choose
the subject itself, a different label from $U$, then the remaining label from
$V$, which contains all three labels. The lists are distinct, so every question
is permissible. Distinctness excludes endpoints, proving equivalence with
ordinary metric betweenness ([Menger 1928](#ref-menger),
[Chvátal 2002, §6](#ref-chvatal)). For the contrast with a test requiring a
fourth point see
[van Benthem and Bezhanishvili](#ref-van-benthem-bezhanishvili).

### 33. Proof of the midpoint test and the first line (T5)

Write $x,t,y$ for marks and $m=(x+y)/2$. The two decisions require
$\|t-x\|=\|t-y\|=\|x-y\|/2$. Expanding squares gives

$$
 2\|t-m\|^2=\|t-x\|^2+\|t-y\|^2-\tfrac12\|x-y\|^2=0.
$$

Conversely $t=m$ gives both ties. This calculation includes coincident marks
when the questions themselves are permissible. For three distinct individuals
both questions are permissible, selecting $X,T,Y$ in the second. On a segment
the two distances to the ends sum to the distance between the ends, by the
segment parametrization. Thus §32 and equality of these two distances give
exactly the midpoint definition in §6. Off the segment the triangle inequality
is strict. Indeed equality in $\|u+v\|\le\|u\|+\|v\|$ would give $\|u\|v=\|v\|u$
by expanding the squared norm of the difference of these products. With $u=t-x$
and $v=y-t$ this would put $t$ on the segment. Neither tie suffices by itself.
For $x=(0,0),y=(2,0)$ the first allows $t=(1,1)$ and the second allows
$t=(0,1)$. In a line through two distinct marks every point has one scalar
parameter. Two such lines sharing the two marks have the same span and order up
to reversal. There is at most one individual at the mean.

#### 33.1 Proof of the segment form of the Common Notions (T3 and T5)

By §28, even comparisons of disjoint pairs agree with the ordering of distances
in one representation. Transitivity of equality in that ordering gives 1.

By §§32–33, $AC = AB + BC$ and $DF = DE + EF$. Given $AB = DE$, substitution
gives $AC = DF$ from $BC = EF$ (2), and cancellation of the common first length
gives $BC = EF$ from $AC = DF$ (3). The sums occur only in the proof. The
hypotheses and conclusions concern betweenness and equalities of existing
lengths.

For 4, if an isometry $g$ takes the endpoint marks $x,y$ to $u,v$, then
$d(x,y) = d(g(x),g(y)) = d(u,v)$. Take the identity when the marks already
coincide. For 5, injectivity on individual Entities (§26) makes both $AB$ and
$BC$ positive. Each is therefore strictly less than their sum $AC$.

#### 33.2 Proof that the vertices determine the magnitude (T1 and T3)

By the Euclidean representation theorem (§26), the system has a drawing.
Normalize it using $ab$ and take the measure of the selected hull in that
drawing. Compare it with any other drawing representing the system in the same
unit.

By §28, the two spans are related by a linear isometry carrying each mark to the
corresponding mark. A linear map carries a convex hull onto the convex hull of
the images, since it preserves convex combinations. Euclidean $d$-dimensional
measure is invariant under isometries, including the inclusion of a subspace
([Wang](#ref-mathlib-volume)). Hence the two hulls have the same $m_d$,
independently of the dimension in which we draw them. This gives existence. Any
proposed common value must agree with the measure in the first drawing, giving
uniqueness.

For $d+1$ affinely independent marks, the hull is a closed $d$-simplex.
[Wang's simplex theorem](#ref-mathlib-volume) identifies its $m_d$ with the
volume computed recursively from base and height. In dimension one this is the
distance between the endpoints. The proof measures a figure specified by
finitely many labels. The Observer need only supply the labels and the decisions
fixing the figure.

#### 33.3 Proof of the Common Notions for magnitudes (T3)

Equality of real numbers gives 1. For 2, the overlap condition in §7.1 gives
$m(E\cup F)=m(E)+m(F)$, and likewise for $G,H$. Substituting the two equalities
gives equal totals. For 3, the disjoint union of $F$ and $E\setminus F$ is $E$.
Thus $m(E\setminus F)=m(E)-m(F)$, and the same subtraction gives
$m(G\setminus H)$. Finiteness permits cancellation. The isometry invariance used
in §33.2 gives 4, including the identity isometry. For 5, the same disjoint
union gives a strict inequality when the remainder has positive measure.

In particular, a point has zero measure in every positive dimension, and a
segment has zero area. Both follow from the dimension comparison for Euclidean
measure ([Wang](#ref-mathlib-volume)). A set of finite $k$-dimensional measure
has measure zero in every higher dimension. Apply this to a singleton in
dimension zero and to a segment in dimension one. Thus the shared side in paper
§52.2 contributes no area, and omitting just one corner point in §52.5 leaves
the volume unchanged.

For the geometric assertion in 5, work in dimension $d$. Every point of a convex
figure $E$ with nonempty interior lies in the closure of its interior. Indeed,
join it to an interior point. A ball about the latter scales to a ball inside
$E$ at each intermediate point. If a compact proper subset $F$ contained the
entire interior, closedness would therefore give $E\subseteq F$. So the interior
of $E$ outside $F$ is a nonempty open set. It has positive $d$-dimensional
measure, proving the strict inequality.

### 34. Proof of extension while preserving earlier answers (T8)

Represent the old stage by §26. If the premises are a consistent record, apply
the argument to each of its completions separately. Give the fresh label any
unoccupied mark, keeping every old mark. The converse in §27 supplies a full set
of answers. A term restricted to old labels has zero contribution from the new
one, so its mark and every old answer are unchanged. One may also embed the old
drawing isometrically into one more dimension with last coordinate zero. This is
a proof of existence of answers after creation.

With at least two labels take a pair minimizing positive distance. Its mean is
unoccupied, since either half would contradict minimality. Request the two
decisions of §33 for that pair and the fresh label. With zero or one label
simply adjoin a fresh one. Induction supplies every finite length of history.
There is no instruction to construct an infinite sequence or to choose a
globally shortest pair for an ordinary step. If another construction already
occupies the requested position, reuse that label. A second label there would
contradict Separation.

**Using only the Collection question of paper §7.2.** Fix a complete system and
any one permissible question about its existing labels. With additional
creations allowed, the Observer can recover the answer using only comparisons of
individuals and questions of the form $\sigma(A;B,J(A,C))$.

Work from the leaves of each of the three finite expressions. For each member of
a pair, suppose we already have an individual at its mark. If these are the same
individual, reuse it. Otherwise test the other existing individuals for the two
ties of §33. Reuse the midpoint if found, or create it as above. The only
Collection question in the test has the required form. Induction gives an
individual at each of the three marks while preserving every old answer. If the
individuals are distinct, compare them. If two coincide, identity and Point
Difference determine the answer without a forbidden comparison.

This proves that each such question can be answered by a finite construction. It
does not follow that its answer was forced by the simpler comparisons on the
original labels. For a partial record, the argument applies separately to each
completion.

### 35. Proof for arbitrary triples and the ruler (T5)

For each proposed midpoint of the three initial points, ask the two questions of
§33. If both answers are ties, reuse that point. If no candidate passes both
tests, the mean of any chosen pair is unoccupied. Create the fourth label and
apply §§33–34 to that pair.

For a partial record, each branch preserves every completion compatible with the
answers obtained in that branch. For example, $A\sim_B C$ alone allows both an
equilateral triangle and $B$ halfway between $A,C$. The second question
distinguishes them. Of these two completions, only the triangle allows a fresh
label at the mean of $A,C$.

With origin $A$ and unit vector $B-A$, requiring $M(B,C,P)$ forces
$p_P=2p_C-p_B$. Starting with successive marks $0,1,2$ gives $3$. Reflection at
the other end gives the negative direction. Induction gives every requested
finite interval of whole steps. Requiring $M(A,H,B)$ halves the interval.
Repeated halving gives all dyadic marks in any such interval. Each unoccupied
mark can be added by §34. More precisely, build a finite recipe by starting with
existing points and adjoining either the mean of two positions or the reflection
of one in the other. For a compound recipe first realize the left subrecipe,
then the right in the extended stage. The first result is still available by
§34.

To reach just one integer position, read its magnitude in binary. Start at the
unit for the leading one. Given position $q$, reflect zero in $q$ for $2q$, or
reflect $-1$ in $q$ for $2q+1$. The negative unit itself takes one reflection.
Each additional digit therefore costs at most two operations. For $m\ne0$,
$m/2^j$ takes at most $2\lfloor\log_2|m|\rfloor+1+j$ operations, including a
possible final change of sign. Zero is already available.

If both inputs are the same label, reuse it. Otherwise, for inputs $X,Y$, test
the existing labels $Z$ distinct from both. For bisection test $M(X,Z,Y)$. For
reflection of $X$ in $Y$ test $M(X,Y,Z)$. Reuse a label that passes both
questions of the relevant test. If none passes, create a fresh label and make
the two decisions for it. In either case the three labels are distinct, so both
questions are permissible. By §§33–34 this step works in every completion
compatible with the answers obtained so far. This induction realizes the recipe
by a finite creation history. The operations on vectors verify the result of the
decisions and require no primitive for vector arithmetic.

For a recipe of $n$ operations on $k$ initial labels, enumerate the current
labels once per scan. After $j$ operations there are at most $k+j$ labels. A
scan skips both endpoints. If they coincide, the result is already known. Thus
there are at most $\max(k-2,0)+j$ candidates. Each costs at most two questions,
and creation requires two more decisions. Summing over $0\le j<n$ gives a bound
of $2n\max(k-2,0)+n(n+1)$ on every branch. A recipe consisting of a single
existing label costs zero.

### 36. Proof of exact thirds (paper Appendix A, T5)

Seek an existing or fresh label $T$ for which both ties of $M(A,T,J(T,B))$ hold.
In the displayed order in Appendix A, the first question admits representatives
$A,T,B$ and the second $T,A,B$. The three lists in each question are distinct.
Write $X=J(T,B)$ for the Collection. The two equations are $2t=a+x$ and
$2x=t+b$. Elimination gives $3t=2a+b$, and substitution verifies both equations.
If this unique position is unoccupied, §34 gives a complete extension preserving
all old answers and satisfying both ties at once. For each existing candidate
other than $A,B$, test the two ties. Reuse the first match. If the scan finds
none, the position is unoccupied and the two ties can be requested on creation.
Since distinct labels have distinct marks, at most one label can pass both
tests. On $k$ labels a full scan takes $2(k-2)$ questions. Including the two
decisions for creation gives a total of at most $2(k-1)$.

**The limit of ordinary ruler operations.** Starting with zero and one,
bisection and reflection reach exactly the signed dyadic rationals. Section 35
constructs every such position. Conversely, if the two inputs have a common
denominator $2^j$, reflection preserves that denominator and bisection needs at
most $2^{j+1}$. Induction covers every finite sequence, however the steps were
chosen. Thus no such sequence reaches $1/3$, since no power of two is divisible
by three. The decisions above constrain $T$ through a Collection that includes
$T$ itself.

Nesting can also be avoided. Require $A\sim_T J(T,B)$ and $J(T,A)\sim_T J(A,B)$.
Each question admits representatives $T,A,B$ in subject-first order. Write
$U=J(T,A)$ and $L=J(A,B)$. The ties give $TU=TL=TA/2$ and $UL=TB/2=TA$, so $T$
is halfway between $U$ and $L$. Substitution gives $3t=2a+b$ again, and the
converse follows by substitution. If $H$ already occupies the midpoint of $A,B$
before $T$ is introduced (paper Figure 13), the second tie can instead be
written $H\sim_T J(T,A)$. Both questions then have the single form used in paper
§7.2.

### 36.1 Proof of exact rational positions with one tie (T5)

Let $A,B$ be the origin and unit labels. For any other candidate $T$, form
$X=J(A,J(T,B))$ and ask for the tie

$$
X \sim_T J(T,X).
$$

The second alternative is halfway from $T$ to the first. Their distances from
$T$ can be equal only if both are zero. Writing lower-case letters for marks
gives $t=x=(2a+t+b)/4$, or $3(t-a)=b-a$. Conversely this position gives the tie.
Thus a single question suffices for the third in the full language of
Collections. The two-question versions in §36 allow shallower descriptions.

**Every interior fraction.** Let $0<m<d$ be integers. Take the least power of
two $N$ at least $d$. Fill the leaves of a balanced description with $d-m$
references to $A$, $m$ to $B$ and $N-d$ to $T$. Call the result $X$. When two
children are identical, keep one as in §8. For example, two fifths uses eight
leaves, three each for $A$ and $T$ and two for $B$.

The same question is permissible. The participants $T,X,J(T,X)$ admit the
respective representatives $T,A,B$. Their shares of $B$ are $0,m/N,m/(2N)$, so
they are distinct even when their marks coincide. Again the tie holds exactly
when $t=x$. Since

$$
Nx=(d-m)a+mb+(N-d)t,
$$

this is equivalent to $d(t-a)=m(b-a)$. It forces the desired mark in every
drawing, in any dimension.

**Beyond the endpoints.** For $m>d>0$, test whether $B$ is at the fraction $d/m$
from $A$ to $T$, with $B$ as subject. For $m=-k<0$ and $d>0$, test whether $A$
is at the fraction $k/(d+k)$ from $T$ to $B$, with $A$ as subject. Substitution
in each case yields the same equation $d(t-a)=m(b-a)$. The positions zero and
one need no question.

**Finding the label.** Test each existing label other than $A,B$ once, stopping
at the first tie. At most one can pass because different labels have different
marks. If none passes, the required position is unoccupied. Section 34 permits
the creation of a single new label with the tie while preserving every old
answer. With $n$ current labels this costs at most $n-2$ questions for the
search and one decision on creation. The size of the description depends on the
fraction.

### 37. Proof of the perpendicular point and shared center (T6)

**Pythagoras (paper §46).** Put $B=0$ in the drawing. By §33 the midpoint
decisions give $C=u$ and $A=-u$. Write $D=v$. The parallelogram identity of §25
gives

$$
 AD^2+CD^2=\|v+u\|^2+\|v-u\|^2=2\|u\|^2+2\|v\|^2=2AB^2+2BD^2.
$$

The tie $A\sim_D C$ makes the two terms on the left equal. Dividing by two gives
$AD^2=AB^2+BD^2$. This is also the perpendicular case established directly in
§25 before the general identity.

**The frame.** Now choose $AB=1$. For any $x$,

$$
 \|x+u\|^2-\|x-u\|^2=4\langle x,u\rangle.
$$

Thus $AD=CD$ forces $v$ perpendicular to $u$. On the original line only $B$
could tie the ends. The fresh label cannot occupy $B$. $BD=AB$ gives $\|v\|=1$.
Such a choice exists by §34 in one further coordinate. The span now has
dimension exactly two and $AB=BC=BD=1<AD=CD=\sqrt2<AC=2$. Folding about $BD$ so
that $A,B,C$ cease to be straight contradicts §33. Requiring $M(D,B,E)$ gives
$E=-v$. The common center is the unique point of this plane with both components
zero. Assigning zero the interpretation of no feeling is a choice of example in
§§14.1–2 of the paper.

### 38. Proof of equivalence of the square constructions (T6)

Write $R=r$ in the same drawing. The first prescription gives
$\|r-u\|^2=\|r-v\|^2=1$ and $\|r\|^2=\|u-v\|^2=2$. Thus
$\langle r,u\rangle=\langle r,v\rangle=1$. It follows that $\|r-u-v\|^2=0$, even
in a larger space. Conversely $r=u+v$ satisfies all the equalities. Equal sides
alone also allow $r=(u+v)/2+w$ with $w$ perpendicular to both and $\|w\|^2=1/2$,
giving $\|r\|^2=1$. Thus the diagonal condition has content.

The alternative prescription $M(C,(B,R),D)$ is permissible with representatives
$C,B,D$ in the first question and $B,C,D$ in the second. By §33 it gives exactly
$r/2=(u+v)/2$. Hence the two prescriptions are equivalent. The new distances to
$A,E$ both equal $\sqrt5>2$. All old and new pair lengths are now fixed. The
diagonal comparison $BR=CD$ is available by §28.

### 39. Proof of Flatness (paper §42, T6)

For any three marks $a,c,d$, subtracting the mean of $a,c$ from that of $d,c$
gives $(d-a)/2$. This fixes length and direction. Conversely doubling the two
arms from a vertex doubles the opposite side. This is the midpoint form of the
Euclidean similarity construction ([Euclid](#ref-euclid)).

![Midpoint segment in a triangle](figures/formal_flatness.svg)

_Figure F6: The change between the two midpoints is $(d-a)/2$ for every choice
of the common mark $c$._

**Illustration.** For the contrast in Figure 50, take right triangles with legs
$a,b>0$ and hypotenuse $c$, choosing $a+b<\pi/2$. In the hyperboloid model use
$(1,0,0)$ and the two ends $(\cosh a,\sinh a,0)$ and $(\cosh b,0,\sinh b)$. The
Lorentz product, with the time coordinate positive, gives the hyperbolic cosine
of the separation. On the unit sphere use $(1,0,0)$, $(\cos a,\sin a,0)$ and
$(\cos b,0,\sin b)$. The ordinary inner product gives the cosine of the
separation. Thus the right-angle cases of the cosine rules
([Calegari](#ref-calegari)) give $\cosh c=\cosh a\cosh b$ or
$\cos c=\cos a\cos b$ at unit curvature magnitude. Subtracting the expression
for twice the old opposite side from that for the new side gives
$2(\cosh^2 a-1)(\cosh^2 b-1)>0$ in the first case and
$2(1-\cos^2 a)(1-\cos^2 b)>0$ in the second. The cosine is decreasing for the
small spherical triangles here, giving opposite strict length comparisons. These
examples illustrate the distinction. Neither curvature model is used to prove
Flatness.

### 40. Proof of Roundness (paper §43, T6)

If $P,Q$ both tie $A,B$, Agreement gives the same tie at $(P,Q)$ when
permissible. The affine identity of §27 gives the conclusion at any point
occupying that mark. In particular both $C,D$ tie $B,R$ in the square. Their
mean is equally far from $B,R$. More generally the bisector of distinct marks is
an affine hyperplane by §27. For context see
[Bankston and McCluskey 2023](#ref-bankston-mccluskey).

For an explicit contrast in the fourth-power metric take endpoints $\pm(1,2)$.
The bisector equation is $f(x,y)=x^3+x+2y^3+8y=0$ by subtracting fourth powers.
It contains the origin and $(t,-1)$ where $t^3+t=10$, so $t=2$. At their mean
$(1,-1/2)$ the value is $2-1/4-4\ne0$. Thus two ties can fail to persist under
ordinary averaging in this metric.

![A curved bisector and a chord whose midpoint misses it](figures/formal_bisector.svg)

_Figure F7: In the fourth-power metric the solid curve is the bisector of
$\pm(1,2)$. The endpoints of the dashed chord give ties, but its midpoint (open
circle) does not._

### 41. Proof of the grid construction (T7)

Subtract the common origin. Extend through $x$ to $2x$ and through $y$ to $2y$
by §35. Taking the mean produces $x+y$. The Lean program obtains the same sum in
two operations. It bisects $x,y$ and reflects the origin in their midpoint. For
the square these are the midpoint of $CD$ and the reflection of $B$. Coincident
or zero steps can be omitted and already occupied marks reused. In paper §17
this gives $(2,1)$ from $(4,0),(0,2)$, the same result as extending from $(0,1)$
through $(1,1)$. In paper §20 it gives $(1,1,1)$ from $(2,2,0)$ and $(0,0,2)$.
All intermediate positions and answers are compatible by §34.

Induction adds any finite list of chosen dyadic components along orthonormal
axes. Rounding each of $d$ real coefficients to a multiple of $2^{-k}$ gives
total error at most $\sqrt d\,2^{-k-1}$ by the sum of squares. For any positive
tolerance some finite $k$ suffices. This estimates the precision of the
available constructions. The integers and denominator can be chosen before
selecting a completion of the frame decisions. The same finite recipe then works
in every such completion, with the question bound of §35. This makes no
assertion that every real coefficient can be specified exactly by a finite
record.

### 42. Proof of the orientation and extension tests (T7)

For a frame with origin $B$ and ends $\pm e_i$ in $d$ orthogonal unit
directions, §37 gives a sign test for $\langle x,e_i\rangle$. The positive sign
favors $+e_i$, the negative sign favors $-e_i$. The ends under comparison have
their signs by designation. The test depends on the choice of positive end. For
background on such sign regions see [Zaslavsky](#ref-zaslavsky).

Within the span of the frame all ties force $x=0$. A fresh label giving all ties
therefore spans exactly $d+1$ dimensions together with the frame. Other points
of the stage may already lie outside that frame. To obtain a unit arm
perpendicular to the entire old drawing, adjoin a coordinate as in §34.
Reflection through $B$ supplies the opposite end. This is the inductive step of
the dimensional ladder (compare [Veblen and Young 1910](#ref-veblen-young)). For
$d=3$ there are six arms of length one, twelve cross-axis pairs of length
$\sqrt2$, and three diameters of length two. In the span, tying the last two
ends places the mark in the plane of the first two axes.

Each of the $3^d$ sign vectors occurs, for example using components $-2,0,2$.
Exactly $k$ nonzero entries give $\binom dk2^k$ possibilities. This gives the
nine and twenty-seven cases in the paper. Orthogonality also gives
$\|x-y\|^2=\sum_i(x_i-y_i)^2$ in frame coordinates, so all relative sizes and
angles there are determined by the grid and the unit.

### 43. Proof concerning three axes (paper §21, T7)

For pairs of opposite ends the marks all coincide with the origin $B$, so the
comparison is a tie regardless of the directions. Instead take $X=(B,C)$,
$Y=(B,D)$ and $Z=(B,F)$. Their lists are distinct and $C,D,F$ are distinct
representatives. By §23.1 the answer at $Z$ about $X,Y$ is exactly the answer at
$F$ about $C,D$.

With $B$ at zero and unit endpoints $c,d,f$, the squared distances from $F$ to
$C,D$ are $2-2\langle f,c\rangle$ and $2-2\langle f,d\rangle$. Both are two in
the orthogonal frame. If instead $\langle f,c\rangle>0$ and
$\langle f,d\rangle=0$, then $Z$ favors $X$. The tie alone does not imply
orthogonality.

The dimension of the span of the frame equals the number of rulers, since their
unit directions are orthonormal. Supplying one distinct ruler per role therefore
requires a span of dimension at least three. Conversely, in any frame of rank at
least three we can choose three rulers and ask the question above. Section 42
constructs frames of every finite rank. The suggestion about human experience in
paper §21 is interpretive.

## Part VIII. Independence

### 44. Proof of independence of the comparison rules (T9)

**What is being varied?** Keep the labels, finite descriptions, contributions,
identity test and permissible questions of §§3 and 8 fixed. On those
participants choose a ternary relation $r(P,X,Y)$ for weak preference. There are
eight requirements on this relation. Totality requires at least one true bit on
each permissible question. The domain convention requires both bits to be false
elsewhere. The other six requirements are the laws of §9. For each requirement
we give a relation satisfying the other seven and violating that one. This is
independence relative to the fixed language. It leaves open what happens if one
changes how Collections are formed or which questions may be asked.

By §27, the relation read from any injective Euclidean drawing satisfies all
eight requirements. Thus none of the eight relations below can equal the
relation read from such a drawing. In particular, each of the six comparison
laws is necessary for the forward implication of T1 even if the other five and
the two requirements on the bits are retained.

For these six omissions and the omission of totality, no injective drawing can
even agree on all permissible questions. Both relations already vanish on
forbidden questions, so agreement on the rest would imply equality. Three labels
are minimal for all seven examples. With fewer labels no question can have three
different representatives. The domain convention then forces the empty relation,
which satisfies every law.

#### 44.1 Common conventions for the counterexamples

Use three labels $A,B,O$. Write each participant as the pair of its shares of
$A$ and $B$. The remaining share is one minus their sum. Thus the three labels
are $(1,0),(0,1),(0,0)$, respectively, and $J$ averages corresponding shares as
in §3. Every rule below applies to **all** finite descriptions over the three
labels. Except in the example about forbidden questions, set both bits false
outside the permitted domain.

Three observations will be useful.

- **Separation.** For two different labels $I,L$ let $K$ be the remaining label.
  Use alternatives $X=(7I+K)/8$ and $Y=(7L+K)/8$, obtained by three successive
  pairings with $I$ and $L$, respectively, starting at $K$. At subject $I$ take
  representatives $I,K,L$ and at $L$ take $L,I,K$. For each rule in §§44.2–44.6,
  substitution gives different weak bits $r(I,X,Y)$ and $r(L,X,Y)$. Lean checks
  this for $(A,B)$, $(A,O)$ and $(B,O)$.
- **Stability.** For fixed $P,X$, suppose the test for $r(P,Y,X)$ before
  restricting the domain holds on a closed set of $Y$. If it fails at $Y$, it
  still fails at $Y_k=Y+2^{-k}(P-Y)$ for all sufficiently large $k$. The
  original representatives still work because $Y_k$ contains the support of $Y$
  for $k>0$. Eventually $Y_k$ differs from both $P$ and $X$. This proves the
  Stability clause of §9 under totality. In §44.6 we retain the precise
  condition used by Lean. If the reverse bit is false, it must still be false at
  some permissible positive step.
- **Agreement.** If a score is affine in the subject and its sign decides
  preference, its value at the mean is the mean of its two values. Nonnegativity
  at both subjects gives nonnegativity there, strictly so if either was
  positive.

#### 44.2 Transitivity

Put $d_P(X)=(X_1-P_1)^2+(X_2-P_2)^2$. Favor $X$ weakly over $Y$ when

$$
d_P(Y)-d_P(X)+4\det(X-P,Y-P)\ \ge 0.
$$

Interchanging $X,Y$ negates the score, giving totality. The quadratic terms in
$P$ cancel, so Agreement follows from §44.1. The score is continuous. The
determinant vanishes when the subject and alternatives lie on one line, so both
Balance and Affinity hold.

Take $P=J(O,J(A,B))=(1/4,1/4)$. The scores for $(A,B),(B,O),(A,O)$ are
$2,1/2,-3/2$. The first two preferences contradict the third. All three
questions are permissible because $P$ has full support.

#### 44.3 Agreement

Rank alternatives by smaller cost $|X_1-P_1|+|X_2-P_2|$. Ranking by a real cost
gives totality and Transitivity. The cost is continuous and going halfway halves
it, so Stability, Balance and Affinity hold.

Compare $O$ with $J(A,B)$. The subjects $A$ and $J(B,O)$ each give a tie, with
respective costs $1$ and $1/2$ to either alternative. Their mean $(1/2,1/4)$ has
costs $3/4$ and $1/4$. It breaks the tie.

#### 44.4 Balance and Affinity

**Omit Balance.** Give a participant the number $z(X)=2X_1+X_2$. For subject
number $p$ rank smaller values of $3|x-p|+(x-p)$ first. For $x<y$, the first
alternative is weakly favored exactly when $3p\le x+2y$, with equality at a tie.
This gives Agreement in either order. Equal numbers always tie and give
identical answers in every role. For unequal numbers, moving halfway toward an
alternative halves its positive cost. Affinity therefore holds. The cost is
continuous.

The numbers for $A$ and $J(B,O)$ are $2$ and $1/2$. From their mean $5/4$ the
costs are $3$ and $3/2$. The midpoint fails to tie the members.

**Omit Affinity.** Rank larger values of $d_P(X)$ first. This reverses ordinary
comparisons, retaining totality, Transitivity, Agreement, Balance and Stability.
The members $A,J(B,O)$ are distinguishable. As subjects comparing $B$ with
$J(A,O)$, the former favors $B$ and the latter favors $J(A,O)$. Yet $A$ favors
$J(B,O)$ over their midpoint, violating Affinity.

#### 44.5 Stability

Rank the two squared coordinate differences from the subject lexicographically,
smaller first. Compare first coordinates and consult the second only at a tie.
This is a total transitive comparison. Coordinatewise halving gives Balance and
Affinity.

For Agreement, subtract the two alternatives' squared differences in each
coordinate. Both resulting differences are affine in the subject. If both
subjects weakly favor $X$, their first differences are nonpositive. A negative
one settles the comparison at the mean. If both vanish, apply the same reasoning
to the second differences.

At $P=O$ take $X=J(A,O)$ and $Y=J(A,B)$. Both have first share $1/2$, and the
second comparison favors $X$. But $Y_k$ has first share $(1-2^{-k})/2<1/2$ at
every finite positive step. It always wins on the first comparison.

#### 44.6 Totality

Require **both** squared coordinate differences of $X$ to be at most the
corresponding ones of $Y$. This retains Transitivity. The two affine differences
used in §44.5 give Agreement component by component, including its strict part.
Balance and Affinity follow by halving. The reverse test is an intersection of
closed conditions, giving Stability by §44.1. At $O$, neither $A$ nor $B$ is
weakly favored over the other. Both bits are false on a permissible question.

#### 44.7 Separation and the domain convention

**Omit Separation.** Tie every permissible comparison. This satisfies totality,
Transitivity, Agreement and Balance. There are no distinguishable pairs and no
strict preferences, so Affinity and Stability hold vacuously. No two individuals
are distinguishable.

**Omit the prohibition of bits outside the domain.** Start with any injective
drawing of the three labels and additionally set $r(P,P,P)$ true. This violates
the domain condition. All permissible answers are unchanged. An added bit in a
premise of Transitivity would repeat the subject in the conclusion. In Agreement
it would repeat the alternatives. Both conclusions would be forbidden. The other
tests use only permissible questions.

This last example concerns the encoding. If one compares answers only on
permissible questions, the original drawing still represents them. The example
establishes the need for the domain convention in the exact equality of ternary
relations used by Lean.

## Part IX. Proofs of the minimum for the golden ratio

### 45. The golden ratio (T10)

#### 45.1 Proof with Betweenness given

By §32, A, M, C, B occur in that order on a line. The ties give $AD=DM=MB$ and
$AB=BD$. D cannot be on the line, since it would be halfway between A and M and
$AD$ would be smaller than $MB$. Triangles ADM and ABD are isosceles with the
same base angle at A. Matching equal sides and bases gives $AB/AD=AD/AM$. Thus
$x=MB/AM>0$ satisfies $x^2=x+1$. For existence use $A=(0,0)$, $C=(2,0)$,
$B=(1+\varphi,0)$ and $D=(1/2,\sqrt{\varphi^2-1/4})$. The Betweenness hypothesis
quantifies over a family of questions.

#### 45.2 Proof from four ties alone

In each row below the middle participant ties the outer two. Each letter
accounts for an equal share of its string, as in §13. For example, the second
subject is $J(J(A,B),J(B,D))$.

$$
\begin{array}{ccc}
X & P & Y\\
ABBBBCDE & AABCDDDD & AAAACCDD\\
CCEE & ABBD & BBBB\\
CCEE & ADDD & AACC\\
AADDDDDD & ABBBBBBC & AAAAAAEE
\end{array}
$$

The three lists in each row are distinct. In column order one can select
representatives $(E,D,A)$, $(C,A,B)$, $(E,D,A)$ and $(D,B,E)$ respectively. Thus
the four comparisons satisfy Participation.

Use §26 and denote the point vectors by lower case letters. Put

$$
u=c-a,\qquad v=2b-a-c,\qquad w=d-e,\qquad z=2d-2b.
$$

For marks $x,p,y$ a tie says $(x-y)\cdot(x+y-2p)=0$. Substituting the shares and
clearing the nonzero factors gives $F_i=0$, where

$$
\begin{aligned}
F_1&=(u+2v-w)\cdot(v+w+2z),\\
F_2&=(u-v-2w+z)\cdot(u-w),\\
F_3&=(u+v-2w+z)\cdot(u-v-w-z),\\
F_4&=(2u+v+w-2z)\cdot(u+v+w+z).
\end{aligned}
$$

In fact the four squared distance differences are respectively
$-F_1/64,F_2/8,F_3/8,-F_4/16$. Set $t=\varphi$, $r=v-tu$ and $s=z-tw$. Expanding
with $t^2=t+1$ gives

$$
\begin{aligned}
&-3F_1+(3+3t)F_2-(3+2t)F_3+tF_4\\
&\qquad=\tfrac32\big((2-t)\|r-s\|^2+(3t-4)\|r\|^2+t\|s\|^2\big).
\end{aligned}
$$

Since $3/2<t<2$, all three coefficients are positive. Hence $r=s=0$. In
particular $b-m=t(m-a)$, where $m=(a+c)/2$. This puts B beyond C and gives
$MB=t\,AM$.

To recover the triangle, write $H=\|w\|^2-t\|u\|^2$ and $K=u\cdot w$. After
substitution the first two equations become

$$
-(1+2t)H+(5+7t)K=0,\qquad (2-t)H+(2t-3)K=0.
$$

The coefficients of $H$ have opposite signs and those of $K$ are positive, so
$H=K=0$. Conversely these two equalities together with $v=tu,z=tw$ annul all
four products. In units of $AM$, a witness is

$$
a=(-1,0),\quad c=(1,0),\quad b=(t,0),\quad
d=(t,t\sqrt t),\quad e=(t,(t-2)\sqrt t).
$$

The five points are distinct and §27 supplies a complete system. In every
solution $AB$ is perpendicular to $BD$, $AB=(1+t)AM$ and $BD^2=t^3 AM^2$. Thus
$AD^2/BD^2=1+t=t^2$, proving the other ratio.

#### 45.3 Proof of the rational reduction

Translate one label to zero in §29. The unknown Gram matrix $G$ acts on the
remaining $n-1$ formal coordinates. A tie is a homogeneous equation
$\operatorname{tr}(GS)=0$ with

$$
S=(fg^{\mathsf T}+gf^{\mathsf T})/2,\quad f=X-Y,\quad g=X+Y-2P,
$$

omitting the origin coordinate. Both factors are rational. Let $L$ be the span
of the tie matrices, with orthogonality given by the trace inner product. All
the other requirements, including distinctness of labels, are strict
inequalities. We can also keep any specified denominator positive.

If $L^\perp$ contains a positive definite matrix, mix a sufficiently small
positive fraction of it into a feasible $G$. Finitely many strict inequalities
persist. Approximate within $L^\perp$ using a rational basis. Positive
definiteness and the strict inequalities persist, giving a rational witness.

If all feasible matrices kill a common nonzero rational vector, take a rational
basis matrix $R$ for its orthogonal complement and write $G=R G' R^{\mathsf T}$.
The new factors are $R^{\mathsf T}f,R^{\mathsf T}g$. This reduces the size by
one, preserves the form of the problem and lifts rational witnesses to rational
witnesses. Size zero is immediate.

Whenever no positive definite matrix lies in $L^\perp$, there is a nonzero
positive semidefinite $Z$ in $L$. Indeed, if $L$ misses the compact convex set
of positive semidefinite matrices of trace one, take a closest member $T$ and
set $Y=T-\operatorname{proj}_L T$. Moving from $T$ toward any other member $H$
cannot decrease squared distance to $L$ to first order. Thus
$\langle Y,H\rangle\ge\|Y\|^2>0$. Taking $H=hh^{\mathsf T}$ for each unit vector
$h$ makes $Y$ positive definite in $L^\perp$, a contradiction. Every feasible
$G$ kills the range of $Z$, since $\operatorname{tr}(GZ)=0$ and both matrices
are positive semidefinite.

#### 45.4 Proof that three ties cannot suffice

Suppose $\dim L\le3$. Choose a basis from the ties and keep just the $k$ terms
with nonzero coefficients in an expansion of $Z$ from §45.3. Let $F$ be the span
of their rational factors. Its dimension $d$ is at most $k$. Indeed each term is
a difference of two outer squares by polarization, absorbing the coefficient and
interchanging the squares if necessary. Any vector perpendicular to all the
positive factors is perpendicular to the negative ones by positivity of $Z$. The
positive factors therefore span $F$.

If $Z$ has rank $d$, its range is $F$ and we can reduce. At rank $d-1$, every
feasible form restricted to $F$ is supported on the same line, $F\cap\ker Z$. If
the restrictions all vanish we can again reduce. Otherwise one restriction is
$hh^{\mathsf T}$ for a nonzero $h$ on that line. Each active tie has a factor
perpendicular to $h$. Select one such factor per tie. Any vector in $F$
perpendicular to the selected factors annihilates the quadratic form of $Z$,
hence belongs to its kernel. The selected rational equations therefore define
this very line. Its perpendicular in $F$ contains a nonzero rational vector
killed by every feasible form.

Only $d=3$ and $Z=xx^{\mathsf T}$ of rank one remain. If $x$ lies on a rational
line, reduce as before. If its coordinates span two dimensions over the
rationals, rescale so $x=a+\lambda b$ with independent rational $a,b$ and
irrational $\lambda$. Membership of $xx^{\mathsf T}$ in $L$ gives rational
polynomials of degree at most two in $\lambda$. If all are identically zero,
$aa^{\mathsf T}\in L$. Otherwise $\lambda$ is quadratic and its real conjugate
gives a second outer square in $L$. Their sum is rational, positive semidefinite
and nonzero. Either way §45.3 gives a rational direction to remove.

Finally, if the coordinates span three dimensions over the rationals, no nonzero
rational vector in $F$ is perpendicular to $x$. Indeed $F$ is rational of
dimension three, and such a vector would put $x$ in a rational plane. Choose a
nonzero rational $y$ in $F$ killed by one active matrix, possible because its
rank is at most two. Then $Ly$ is spanned by at most two rational vectors but
contains $Zy$, a nonzero multiple of $x$. This contradicts the assumed
dimension. Repeating the reduction proves rational feasibility.

#### 45.5 Proof that four labels cannot suffice

With at most four labels the matrix size is at most three. For $\dim L\le3$
apply §45.4. Otherwise the size is three and $\dim L^\perp\le2$. A
one-dimensional rational solution space allows rational approximation by
positive rescaling. For a rank-one witness $hh^{\mathsf T}$, choose one factor
perpendicular to $h$ per tie as above and approximate $h$ within their rational
common perpendicular. Rank zero is already rational.

It remains to handle a rank-two witness in a two-dimensional solution space with
no positive definite member. Up to positive scaling the witness is $U+\lambda V$
for a rational basis $U,V$, choosing signs and order as needed. Two eigenvalues
stay positive nearby. If $\det(U+xV)$ vanishes identically, nearby rational
parameters work. Otherwise $\lambda$ is a multiple root, since a simple root
would give a positive determinant on one side and therefore a positive definite
member. A nonzero rational polynomial of degree at most three cannot have a
repeated irrational root. The minimal polynomial of such a root would divide it
twice. Thus $\lambda$ is rational.

In either bound the rational Gram matrix makes every squared distance between
finite Collections rational. Their quotient cannot equal $\varphi^2=1+\varphi$.
Together with §45.2 this proves both minima.

## Lean proof index

The main results are in the `ReasonSpace.Paper` namespace. For results about
lengths and dimensions,
[the model](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L21)
chooses a witness to T1 for the given complete system. The proof of
[normalization](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L84)
justifies moving the origin and choosing a unit. T3 compares this witness with
every other drawing of the same answers.

For T6, `Cross` records $M(A,B,C)$ and the two ties $BD=BA$ and $DA=DC$. The
square theorem compares the two prescriptions for $R$ directly as decisions. For
T7, `Frame` records the midpoint and equal-radius decisions and one bisector tie
for each pair of rulers. Orthogonality follows from these decisions. In both
cases the result applies to every completion containing the stated decisions.

For T10, Lean checks that the four specified ties force the vector identities
and both distance ratios in §45.2. The argument from Betweenness, the existence
witnesses and the lower bounds are given here in the text.

[Build and verification instructions](lean/ReasonSpace/README.md) include the
correspondence between the mathematical proof and the Lean proof.

| Formalization     | Lean declarations                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| §§1–9             | [Finite formation](lean/ReasonSpace/ReasonSpace/Foundations/Formation.lean#L11), [Participation](lean/ReasonSpace/ReasonSpace/Foundations/Questions.lean#L11), [distinguishability](lean/ReasonSpace/ReasonSpace/Foundations/Questions.lean#L91), [laws](lean/ReasonSpace/ReasonSpace/Foundations/Questions.lean#L95), [drawing](lean/ReasonSpace/ReasonSpace/Representation/Drawing.lean#L35)                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| §§3, 8, 13        | [Regrouping rules](lean/ReasonSpace/ReasonSpace/Foundations/Regrouping.lean#L10), [identity by contributions](lean/ReasonSpace/ReasonSpace/Foundations/Regrouping.lean#L61), [legal descriptions](lean/ReasonSpace/ReasonSpace/Foundations/Regrouping.lean#L79)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| T1, §§13–27       | [Common sign at all full bases (§21)](lean/ReasonSpace/ReasonSpace/Representation/Measurement/CommonOrder.lean#L94), [forward theorem](lean/ReasonSpace/ReasonSpace/Representation/Theorem.lean#L26), [construction of the converse](lean/ReasonSpace/ReasonSpace/Representation/Drawing.lean#L114), [converse theorem](lean/ReasonSpace/ReasonSpace/Representation/Drawing.lean#L137)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| T2, §§14 and 23.1 | [Interchangeable ties](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Certificates.lean#L13), [most similar](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Certificates.lean#L18), [preservation](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Comparisons.lean#L108)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| T3, §28           | [Lengths and triangle inequality](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L30), [disjoint pairs](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L42), [ratios and isometry](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L49), [intrinsic dimension](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L138), [Figure 4 cycle](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Certificates.lean#L25)                                                                                                                                                                                                                                                                                                                                                                                       |
| T3, §28.1         | [Answers as subjects](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Distinguishability.lean#L23), [substitution as alternatives](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Distinguishability.lean#L46)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| T3, §29           | [Finite records](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Records.lean#L26), [matrix certificate](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Certificates.lean#L55), [forced answers](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Orders.lean#L71)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| T3, §29.1         | [Rational checker](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L41), [Participation check](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L59), [exact squared distances](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L78), [witness criterion](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L109), [consistency on acceptance](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L119)                                                                                                                                                                                                                                                                                                                                        |
| T4, §30           | [Weak orders and rank](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Orders.lean#L13), [equidistance](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Orders.lean#L48)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| T4, §31           | [Diamond distances](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Illustrations.lean#L21), [same ordering](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Diamond.lean#L86), [dimensions](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Diamond.lean#L24), [different answers](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Diamond.lean#L63)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| T5, §§32–33       | [Strict betweenness](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L64), [midpoint questions](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L60), [midpoint definition](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Lines.lean#L12), [common line](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L70), [unique midpoint](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Lines.lean#L23), [indistinguishable marks](lean/ReasonSpace/ReasonSpace/Consequences/Decisions/Model.lean#L75), [either tie alone](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Illustrations.lean#L29)                                                                                                                                                                                                                   |
| T3, T5, §33.1     | [Equal lengths](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/CommonNotions.lean#L9), [Joining and removing equal lengths](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/CommonNotions.lean#L15), [Coincident ends](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/CommonNotions.lean#L25), [Whole and part](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/CommonNotions.lean#L32)                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| T1, T3, §33.2     | [Magnitude from vertices](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L24), [Existence and uniqueness of magnitude](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L40), [Simplex volume](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L61)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| T3, §33.3         | [Common magnitude](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L75), [Addition](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L79), [Subtraction](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L86), [Superposition](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L93), [Positive remainder](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L98), [Compact parts](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L129)                                                                                                                                                                                                                                                                                                                |
| T3, §33.3         | [Omitting a point](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L106), [Area of a segment](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L119)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| T5, §35           | [Bisection and extension](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Steps.lean#L22), [ruler](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Steps.lean#L88), [finite recipes](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Steps.lean#L95), [search bound](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/FiniteSearch.lean#L69), [permissible questions](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/FiniteSearch.lean#L80), [reuse or creation](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/FiniteSearch.lean#L160)                                                                                                                                                                                                                                                                              |
| T5, §§34–35       | [Question bound](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L22), [reachable targets](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L100), [certified histories](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L86), [Collection program](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L219), [addition cost](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L125), [binary bound](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L138), [signed ruler bound](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L156), [ruler program](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L231)                                                                              |
| T5, §36           | [Exact thirds by all three tests](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Steps.lean#L44), [reuse or creation of a third](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Steps.lean#L78), [third questions](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Thirds.lean#L8), [finite third search](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Thirds.lean#L34), [exact dyadic range](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Dyadic.lean#L20), [bisection limit](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Dyadic.lean#L32)                                                                                                                                                                                                                                                               |
| T5, §36.1         | [Balanced description](lean/ReasonSpace/ReasonSpace/Foundations/Shares.lean#L98), [leaf counts](lean/ReasonSpace/ReasonSpace/Foundations/Shares.lean#L105), [fraction question](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Fractions.lean#L113), [legality](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Fractions.lean#L132), [one-tie equivalence](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Fractions.lean#L176), [unique reuse or creation](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Fractions.lean#L215), [candidate count](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Fractions.lean#L235), [fraction search](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Fractions.lean#L245), [search correctness](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Fractions.lean#L250) |
| T6, §37           | [Decisions](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Cross.lean#L19), [creation of D](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Steps.lean#L100), [perpendicularity](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Cross.lean#L33), [squared distances](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Cross.lean#L106), [Pythagoras](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Cross.lean#L121), [plane](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Cross.lean#L47), [fifth point](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L22)                                                                                                                                                                                                                                                        |
| T6, §38           | [Square equivalence](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Cross.lean#L59), [fourth corner](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Cross.lean#L78), [existence and uniqueness](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Steps.lean#L106), [square program](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L238), [remaining distances](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Cross.lean#L87)                                                                                                                                                                                                                                                                                                                                                                                              |
| T6, §§39–40       | [Flatness](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Cross.lean#L100), [Roundness](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Square.lean#L70), [cosine-rule algebra](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Illustrations.lean#L42), [fourth-power example](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/Illustrations.lean#L48)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| T7, §41           | [Frame decisions](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L14), [orthonormality](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L51), [exact grid](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L114), [grid distances](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L109), [prescribed precision](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L121)                                                                                                                                                                                                                                                                                                                                                                                           |
| T7, §41           | [Grid program](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L248), [uniform precision](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Programs.lean#L261)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| T7, §42           | [Orientation](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L91), [sign patterns](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L132), [increase in rank](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L76), [new ruler](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Dimensions.lean#L42), [finite ladder](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Dimensions.lean#L73), [starting from a unit](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Dimensions.lean#L85)                                                                                                                                                                                                                                                                                           |
| T7, §43           | [Frame rank](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L72), [Three rulers](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Frames.lean#L149), [opposite ends](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Grid.lean#L109), [one arm per axis](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Grid.lean#L128)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| T8, §34           | [Unoccupied midpoint](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Creation.lean#L72), [finite continuation](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Creation.lean#L86), [starting with no labels](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Creation.lean#L107), [incompatible request](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Dimensions.lean#L31), [recovering a comparison](lean/ReasonSpace/ReasonSpace/Consequences/Constructions/Steps.lean#L16)                                                                                                                                                                                                                                                                                                                                                     |
| T9, §44           | [Clause definitions](lean/ReasonSpace/ReasonSpace/Independence/Criteria.lean#L19), [equivalence to Laws](lean/ReasonSpace/ReasonSpace/Independence/Criteria.lean#L33), [independence theorem](lean/ReasonSpace/ReasonSpace/Independence/Theorem.lean#L12), [no drawing](lean/ReasonSpace/ReasonSpace/Independence/Criteria.lean#L57), [permissible answers](lean/ReasonSpace/ReasonSpace/Independence/Theorem.lean#L34), [minimal label count](lean/ReasonSpace/ReasonSpace/Independence/Theorem.lean#L49)                                                                                                                                                                                                                                                                                                                                                            |
| T9, §§44.1–44.4   | [Separation tests](lean/ReasonSpace/ReasonSpace/Independence/Three.lean#L44), [closed comparisons](lean/ReasonSpace/ReasonSpace/Independence/Criteria.lean#L99), [Transitivity](lean/ReasonSpace/ReasonSpace/Independence/Skew.lean#L66), [Agreement](lean/ReasonSpace/ReasonSpace/Independence/Costs.lean#L23), [Balance](lean/ReasonSpace/ReasonSpace/Independence/Costs.lean#L83), [Affinity](lean/ReasonSpace/ReasonSpace/Independence/Skew.lean#L88)                                                                                                                                                                                                                                                                                                                                                                                                             |
| T9, §§44.5–44.7   | [Stability](lean/ReasonSpace/ReasonSpace/Independence/Orders.lean#L94), [totality](lean/ReasonSpace/ReasonSpace/Independence/Orders.lean#L69), [Separation](lean/ReasonSpace/ReasonSpace/Independence/Boundary.lean#L9), [domain convention](lean/ReasonSpace/ReasonSpace/Independence/Boundary.lean#L29)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| T10, §45.2        | [Four golden ratio ties](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/GoldenRatio.lean#L72), [forced vectors](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/GoldenRatio.lean#L81), [distance to the Collection](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/GoldenRatio.lean#L95), [triangle side ratio](lean/ReasonSpace/ReasonSpace/Consequences/Geometry/GoldenRatio.lean#L127)                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |

## Relationship to Previous Work

Section numbers in this discussion refer to
[Space From Reason Alone](space_from_reason_alone.md). The Acknowledgements
credit L. Ron Hubbard's [_The Factors_](#ref-hubbard) and
[_The Axioms of Scientology_](#ref-hubbard-axioms) as inspirations for the
project. The mathematical question is which decisions about existing Entities
suffice to determine the geometry of their relationships.

The distinction between a point and a Collection matters throughout this
comparison. A universe of three points still has only three points after we have
considered any number of Collections. Yet the comparisons available to us are
much richer than the three questions we can ask about the points alone.

### From Similarity to an Ordering (§§5–9 and 40–41)

[Robb](#ref-robb) developed a geometry of time and space from the relation
_after_. [Pieri](#ref-pieri) took points and equidistance as primitive.
[Van Benthem and Bezhanishvili](#ref-van-benthem-bezhanishvili), §4.2, discuss a
relation especially close to Similarity. For fixed $P$, they ask whether $X$ is
nearer to $P$ than $Y$ is. In the present system the Observer can ask this
question before there is any distance function. Even the statement that the
answers at different subjects fit a single ordering needs proof.

[Darling, Grilliette and Logan](#ref-darling) study the distinction between
local rankings and rankings compatible with a metric. Figure 4 illustrates it on
three Entities. Each subject can give a transitive ranking of its two
alternatives while the three subjects together require a cycle of strict
inequalities among the three distances. Transitivity at each subject alone
cannot exclude that cycle.

[Baron and Darling](#ref-baron-darling), Lemma 5.5, show that a finite system of
strict local rankings admits a metric precisely when the rankings extend to a
common linear order on unordered pairs. Such an extension can leave a choice.
Place $A,B,C,D$ in that order on a line with successive gaps $1,4,2$, then
change the gaps to $2,4,1$. At each point the ranking of the other three is
unchanged, yet $AB<CD$ in the first drawing and $AB>CD$ in the second. The
Collection question below distinguishes the drawings.

[Aiello and van Benthem](#ref-aiello), §§4.1 and 4.3, discuss how to express
four-point equidistance using comparative nearness in the Euclidean plane. Once
equidistance is available, one can choose a point $E$ with $AE=CD$ and compare
$B$ with $E$ at $A$. A finite set of Entities need not contain such a point.

[Menger](#ref-menger), III, pp. 142–143, describes a qualitative distance
structure in which any two point-pairs can be compared. He then considers
ordered values that admit subtraction. [Euclid](#ref-euclid), Common Notion 3
and Proposition I.3, gives much earlier examples of reasoning about the
remainders of magnitudes. These are relevant to the earlier approach mentioned
in §11.1. The present proof derives an ordering of pair differences and requires
no subtraction operation on the Observer's part.

The resulting order on pairs of distinct individual Entities corresponds to the
off-diagonal information in an ordinal space in the sense of
[Keller and Petrov](#ref-keller-petrov), Definitions 1.1–1.2. Their definition
also handles the diagonal. Here Participation excludes self-comparisons. How can
we use the original language to compare $AB$ with $CD$ when the four Entities
are distinct? Ask whether $(A,C)$ favors $(B,C)$ or $(A,D)$. This is a permitted
question, and the representation makes its two distances half of $AB$ and half
of $CD$, respectively.

The question gives a decision for each pair of differences. Why must all these
decisions fit together? With formation and Participation fixed, §§16–21 derive a
common order from the comparison laws. Sections 22–28 show why every drawing
must give exactly that order, ties included.

To the author's knowledge, this is the first derivation of a uniquely determined
global ordering of all pairwise differences from local similarity judgments
among finitely many Entities and their recursively formed Collections, without
presupposing a metric, an ambient geometry, or a global ordering of differences.

### How much geometry can ordinal data determine? (§§10–11 and 37)

[Shepard](#ref-shepard) and [Kruskal](#ref-kruskal) developed methods of
multidimensional scaling for data in which relative proximity is informative
even when the distance scale is unknown.
[Tversky and Krantz](#ref-tversky-krantz) give conditions for representing
dissimilarity judgments on stimuli with specified dimensions.
[D'Agostino and Dardanoni](#ref-dagostino-dardanoni), Theorem 1, give five
properties that single out the increasing functions of Euclidean distance among
continuous distance measures on real vectors. There the coordinates and a
numerical measure are given in advance. [Tabaghi and coauthors](#ref-tabaghi)
study what patterns of ordinal comparisons imply about the dimension and
curvature of a space used to realize them. In our problem the dimensions
themselves have to be recovered.

Two results help distinguish the questions in §11.

- [Schoenberg](#ref-schoenberg) gives a criterion for realizing prescribed
  numerical distances by Euclidean points. In the version with a chosen origin,
  the associated Gram matrix must be positive semidefinite. Its rank gives the
  dimension of the affine span. Compare [Menger](#ref-menger-euclidean) and the
  historical account by [Liberti and Lavor](#ref-liberti-lavor).
- [Almendra-Hernández and Martínez-Sandoval](#ref-almendra-martinez),
  Proposition 8, address the case in which only the ordering, including ties, is
  prescribed. Their construction perturbs the distances of a regular simplex
  while keeping the Gram matrix positive definite. It realizes the prescribed
  order on $n$ points in full dimension $n-1$.

The second result is the application of Schoenberg's criterion relevant to §11.
Even a ranking obtained from a straight ruler admits a realization of maximal
dimension if we retain only the ordering of the individual pairs. The two
drawings in Figure 9 agree on that ordering. Their answers about the two
Collections formed from opposite vertices differ.

There are also uniqueness theorems for sufficiently rich ordinal data.
[Kleindessner and von Luxburg](#ref-kleindessner), Theorem 3, consider
comparisons on a dense subset of a Euclidean domain. [Le Gouic](#ref-le-gouic),
Theorem 2, recovers scale up to a constant from full distance comparisons under
a surjection between complete geodesic spaces. In §37 the individual Entities
form a finite set. The richness of the data comes from allowing every finite
nesting of Collections of these same Entities. A finite sample of their answers
can still leave many realizations possible.

[Arias-Castro](#ref-arias-castro), Theorem 1, shows that on a dense subset of a
bounded, connected open set in Euclidean space, even local preservation of
relative nearness forces a map into the same Euclidean dimension to agree with a
similarity. In a drawing from T1, repeated pairing gives a dense set in the
convex hull of the original marks, since it realizes all convex combinations
with dyadic coefficients. This helps explain the information available for
uniqueness in T3. The forward direction of T1 addresses the prior question of
whether any drawing realizes the answers at all.

[Arias-Castro, Berenfeld and Kane](#ref-arias-berenfeld-kane), Theorem 3.2, show
that on a Euclidean set with nonempty interior, a weakly isotonic map into the
same Euclidean dimension is a similarity. Thus comparisons with a shared
endpoint can already determine the order of disjoint distances in that setting.
Here the original Entities can form a finite set with empty interior, and the
proof must establish Euclidean realizability.

### Three ways to discuss dimension (§§11.1–11.2 and 21)

The three tests in §11.1 address different questions.

1. **Equidistant points.** In Euclidean dimension $d$, a regular simplex has
   $d+1$ vertices. Its pairwise distances require dimension at least $d$. This
   gives a lower bound from a simplex already present. A finite configuration
   need not contain a regular simplex spanning its dimension. The two drawings
   in Figure 9 have the same largest equidistant subsets. See the
   distance-matrix discussion above.
2. **Reflection.** The upper dimension axiom in
   [Tarski's plane geometry](#ref-tarski-givant) makes three points equidistant
   from the same two distinct points collinear. In the plane, fixing the
   distances to two distinct centers permits at most two locations, interchanged
   by reflection when distinct. An upper dimension axiom can be stated as a
   restriction on existing points. Inferring the dimension of a particular
   finite configuration from the observed relationships requires a further
   argument. Merely failing to find a third location among the points created so
   far gives no such inference.
3. **Generating a space by lines.** [Fano](#ref-fano), pp. 106–107, takes up a
   question posed by Corrado Segre. Which postulates suffice to derive a
   coordinate description? [Veblen and Young](#ref-veblen-young), Chapter I,
   §§6–12, distinguish alignment, extension to a higher dimension, and closure
   at a specified dimension. Their construction of a plane from a line and a
   point off it illustrates the sweep described in §11.1. The incidence
   assumptions specify what lines and intersections are available. Our
   construction starts with a finite straight triple and uses comparisons with
   opposite ends of the axes already built.

Extension and closure remain separate issues here. The $2d+1$ marks in the
symmetric frame are a common origin and two ends for each of $d$ axes. Only
$d+1$ affinely independent points are needed to span that dimension. The
observation about comparing three axes in §21 gives no upper bound on dimension.

### Collections and equal contributions (§7 and §§26–31)

The algebra of contributions has a close precedent in the theory of **midpoint
algebras**. [Escardó and Simpson](#ref-escardo-simpson), Definition 2.1, give
the laws of idempotence, commutativity and transposition. The last of these,
also called the medial law, identifies the contributions in $((A,B),(C,D))$ and
$((A,C),(B,D))$. On contribution lists, the average of a list with itself is the
original list. In Collection syntax we keep that list and omit the redundant
pairing. This convention introduces neither a second copy of an Entity nor a
question about an Entity's Similarity to itself.

[Ježek and Kepka](#ref-jezek-kepka), Theorems 2.14–2.15, describe the free
algebra for these laws. [Mardare, Panangaden and Plotkin](#ref-mardare), p. 15,
give the formulation using finitely supported probability distributions with
dyadic weights. These are precisely the lists of total contributions in §31. The
distribution terminology refers only to the values of the entries. The Observer
conducts no random experiment.

This accounts for the **identity of a Collection**. A separate question is
whether two different Collections have the same effect on Similarity
comparisons. In the square of §16.1 the two pairs of opposite corners have
entirely different contribution lists. The representation puts their marks at
the same position. The algebra of contributions alone does not establish this
coincidence or supply a notion of nearness.

### Agreement, Betweenness and the first straight line (§§12, 29–30, 38 and 44)

The committee example has a precise counterpart in the literature on
intermediate preferences. [Demange](#ref-demange), §2.1, following
[Kemeny and Snell](#ref-kemeny-snell), describes when one ordering is between
two others. A weak preference common to both must be preserved, strictly if
either preference is strict. Applied to a pair of alternatives for which all
three questions are permitted, this is the content of Agreement. The Observer
uses the Collection of the two respondents as the third respondent.
Participation can leave some comparisons unavailable.

[Gilboa and Schmeidler](#ref-gilboa-schmeidler), §2, use a rule of the same form
for rankings of eventualities by memories of past cases. Their Combination axiom
preserves a weak preference shared by two disjoint memories when the memories
are united, strictly if either is strict. Together with axioms of Order,
Archimedean comparison and Diversity, it yields a representation that adds
numbers over the cases in a memory. A memory has the role of our subject.
Diversity requires some memory to produce each strict ordering of any four
eventualities, and hence of any three among them. That fails here, since a
Collection is never the least similar of itself and its two members. Their
Archimedean axiom repeats a memory, while Stability moves an alternative. They
assume no relation between cases and eventualities. Here the same participants
serve as subjects and alternatives. Balance and Affinity relate the two roles.

[Azrieli](#ref-azrieli), Theorem 1, characterizes rankings of candidates by
voters at every location $y$ in a given $\mathbb{R}^d$. Candidate $i$ has a
position $x_i$ and a score $v_i$. Voters rank candidates by $v_i-\|x_i-y\|^2$.
The difference of two such expressions is affine in $y$, so a preference shared
by two voters holds at their midpoint, strictly if either preference is strict.
This is Agreement. Here we have to recover the locations of the subjects
themselves and the dimension they span. The same participants can also be
alternatives, and Balance requires their midpoint to give a tie. In Azrieli's
formula such a tie would force the two scores $v_i$ and $v_j$ to be equal.

Azrieli's Proposition 1 also implies a common ordering of distances between
candidate positions. All representations differ in their positions only by a
translation and a common positive scale factor, so even distances between
disjoint candidate pairs have a fixed order. The voter locations and dimension
are given in advance.

[Nehring](#ref-nehring), §2, describes a related way to obtain betweenness from
shared attributes. In §44 the shared attributes are strict preferences for one
Collection over another. The alternatives are themselves built out of the three
Entities being tested. The proof must show that these tests suffice to detect
every failure of Euclidean betweenness.

The restriction to existing Entities changes the usual argument.
[Van Benthem and Bezhanishvili](#ref-van-benthem-bezhanishvili), §4.2.3, Fact
1.88 in the linked manuscript, give a definition in Euclidean space that tests
whether there exists a point closer to both endpoints than the candidate is.
With only the three vertices of an equilateral triangle available, neither
endpoint can be a strict improvement at the other, and the candidate cannot
improve on itself. The absence of a better vertex is therefore insufficient. If
we allow a Collection of the endpoints as the competing alternative, one such
Collection suffices for the two endpoint questions. Section 44 requires the
candidate to answer as well. The second Collection makes this possible, as
proved in §32 of the formalization.

[Huntington and Kline](#ref-huntington-kline) study postulates for betweenness
itself. The relation obtained here coincides, on distinct points, with the
metric betweenness studied by [Menger](#ref-menger) and [Chvátal](#ref-chvatal).
Chvátal's §6 lists nine types on four points up to relabeling. Only three occur
in a Euclidean drawing. Either no triple is collinear, exactly one is, or all
four points lie on one line in a single linear order. Two different collinear
triples would share two points and hence determine the same line. This is the
role of Linear Consistency in §49.

### Agreement and Balance in numerical models (§§29 and 33)

A related calculation explains why Balance adds so much to Agreement.
[Ovcharov](#ref-ovcharov), §2, equation (3), expresses the loss from reporting
$q$ in place of the true distribution $p$ under a proper scoring rule $S$ as
$D(p,q)=p\cdot S(p)-p\cdot S(q)$. The difference between the losses for two
reports is linear in $p$. Thus ranking reports by smaller loss gives Agreement
under equal mixtures of distributions.

More generally, consider a differentiable strictly convex function $F$ on an
open convex domain and its Bregman divergence

$$
D_F(p,x)=F(p)-F(x)-\langle\nabla F(x),p-x\rangle.
$$

For fixed alternatives $x,y$, the difference $D_F(p,x)-D_F(p,y)$ is affine in
the subject $p$. At $m=(x+y)/2$ its value is the average of its values at $x$
and $y$. Since $D_F(x,x)=D_F(y,y)=0$,

$$
D_F(m,x)-D_F(m,y)=\frac{D_F(y,x)-D_F(x,y)}{2}.
$$

Requiring Balance for every pair throughout this domain therefore forces
symmetry. Under the smoothness assumptions of
[Nielsen, Boissonnat and Nock](#ref-nielsen), Lemma 2, symmetry is equivalent to
a constant Hessian. The divergence is then a squared Euclidean distance after a
linear change of coordinates. This argument starts with a numerical divergence
on a convex domain. In §§15–25 we must obtain a numerical measure from the
permitted comparisons themselves and justify extending it from dyadic
combinations to real vectors.

### Stability, measurement and Roundness (§§33–35 and 42–43)

[Euclid](#ref-euclid), Book V, Definitions 4–5, compares magnitudes and ratios
by taking multiples. [Hölder](#ref-holder) gives an axiomatic account of
numerical measurement. The connection here is the need to exclude a positive
change so small that no finite multiple can exceed a chosen unit. Stability
concerns a single strict preference and a succession of finite Collections.
Obtaining the comparison of multiples from it is part of the proof. The Observer
is given no operation of adding lengths.

There is a second issue even after obtaining a norm. The condition
$\|x+y\|=\|x-y\|$ is called isosceles orthogonality. [James](#ref-james)
characterizes inner product norms by the homogeneity of this relation. See also
[Hao and Wu](#ref-hao-wu), §1. [Panda and Kapoor](#ref-panda-kapoor), Corollary
1.3, and [Bankston and McCluskey](#ref-bankston-mccluskey), Corollary 5.2, give
closely related characterizations by convexity of equidistance sets in normed
spaces. In Figure 51 the failure is visible in just two points of one bisector
whose arithmetic midpoint leaves it.

Those characterizations start with a normed vector space. Agreement in this
paper initially constrains only answers to permitted questions. Passing from
that statement to a norm and justifying the passage from dyadic comparisons to
real vectors require separate arguments. At the last step, the
[Jordan–von Neumann theorem](#ref-jordan-von-neumann) identifies the
parallelogram identity as the condition for a norm to come from an inner
product. The [mathlib formalization](#ref-mathlib) supplies the construction of
this inner product once the identity has been proved.

The word _Roundness_ in §43 names a bisector property. The metric invariants
called roundness and generalized roundness in [Faver and coauthors](#ref-faver)
have different definitions. Likewise the midpoint scaling called _Flatness_
holds in every normed vector space. The spherical and hyperbolic contrasts in
Figure 50 are instances of the respective cosine rules given in
[Calegari](#ref-calegari), §1.2.3.

### Finite constructions, the ruler and the grid (§§8, 12–17, 20 and Appendix A)

[Suppes](#ref-suppes-finitism), §§2–5, gives a particularly close precedent for
the Observer's rule about existing points. Each step of a finite construction
refers to initial or previously constructed points. His
[constructive affine geometry](#ref-suppes-affine) takes bisection, doubling and
linearity as primitive. Here the same two Similarity decisions serve for either
construction, depending on which of the three points we create.
[Beeson](#ref-beeson) and [Burke](#ref-burke) give other accounts of
constructive geometry. Their logical restrictions differ from the restriction on
which Entities the Observer can use.

[Euclid](#ref-euclid), I.10, treats bisection. The proportionality theorem VI.2
describes the geometry of the grid construction, and VI.9 explicitly constructs
a third using an auxiliary direction. Compare also [Suppes](#ref-suppes-affine),
Figure 11. Appendix A keeps the original unit and works on a single line. The
new Entity $T$ can occur in the Collection $(T,B)$ as soon as $T$ has been
created, so both decisions fixing its position can be made at that stage.

[Veblen and Bussey](#ref-veblen-bussey), §5, p. 248, give the harmonic
construction whose affine coordinate recurrence is $a_{k+1}=2a_k-a_{k-1}$. Over
a field of odd prime characteristic $p$, the sequence starting from $0,1$
returns to $0$ after $p$ steps. In characteristic two, division by two is
unavailable. Our ruler uses the same recurrence in its real representation.
Every finite sequence of positive unit steps has distinct positions, with no
requirement that an entire infinite line of points already exist.

[Van Bendegem](#ref-van-bendegem) surveys several meanings of finitism in
geometry, including fixed discrete grids and finite-field models.
[Fritz](#ref-fritz) analyzes the large-scale geometry of periodic graphs. Our
square grid records selected positions. Its edges impose no rule that distance
be counted in grid steps. For example, the Euclidean diagonal of the unit square
already has length $\sqrt{2}$ at the finite stage of §16. The restriction to
finite constructions applies to the Observer. It permits ordinary real analysis
in the representation proof.

### Direction and orientation (§§18–21)

[Goodman and Pollack](#ref-goodman-pollack) and [Knuth](#ref-knuth) study
combinatorial descriptions of planar configurations using order and orientation.
The orientation questions in this paper concern the side of a specified bisector
on which a point lies. [Zaslavsky](#ref-zaslavsky) studies arrangements of these
perpendicular bisectors. In the terminology of
[oriented matroids](#ref-ziegler), the answers give sign vectors of the
corresponding hyperplane arrangement. There are three signs per coordinate in
the constructed frame, hence nine patterns in the plane and twenty-seven in
three dimensions. These counts describe possible answers, without requiring a
point already present in each region.

Reflecting the whole configuration, including the reference frame, preserves
every Similarity answer and reverses handedness. Naming an end of a ruler fixes
a direction relative to that ruler. No comparison selects an absolute handedness
for space.

## Referenced Works

The entries include the sources identified in the main paper and earlier work
bearing on its constructions and proofs. Citations to related results indicate
where the hypotheses and questions differ. They do not add axioms to the system.

- <a id="ref-aiello"></a>Aiello, Marco, and Johan van Benthem.
  [A Modal Walk Through Space](https://eprints.illc.uva.nl/id/eprint/64/2/PP-2001-23.text.pdf).
  ILLC Prepublication PP-2001-23, 2001, §§4.1 and 4.3.
- <a id="ref-almendra-martinez"></a>Almendra-Hernández, Víctor Hugo, and
  Leonardo Martínez-Sandoval.
  [On Prescribing Total Preorders and Linear Orders to Pairwise Distances of Points in Euclidean Space](https://arxiv.org/abs/2111.08895v2).
  arXiv:2111.08895v2, 2026, Proposition 8.
- <a id="ref-arias-castro"></a>Arias-Castro, Ery.
  [Some Theory for Ordinal Embedding](https://arxiv.org/abs/1501.02861v2).
  arXiv:1501.02861v2, 2016, Theorem 1.
- <a id="ref-arias-berenfeld-kane"></a>Arias-Castro, Ery, Clément Berenfeld, and
  Daniel Kane.
  [Theoretical Foundations of Ordinal Multidimensional Scaling, Including Internal Unfolding and External Unfolding](https://arxiv.org/abs/2310.00211).
  arXiv:2310.00211, Theorem 3.2.
- <a id="ref-azrieli"></a>Azrieli, Yaron.
  [An Axiomatic Foundation for Multidimensional Spatial Models of Elections with a Valence Dimension](https://mpra.ub.uni-muenchen.de/17614/2/MPRA_paper_17614.pdf).
  MPRA Paper 17614, 2009, Theorem 1 and Proposition 1.
- <a id="ref-bankston-mccluskey"></a>Bankston, Paul, and Aisling McCluskey.
  [On Betweenness and Equidistance in Metric Spaces](https://doi.org/10.68381/jca30021).
  _Journal of Convex Analysis_ 30 (2023), 371–400.
- <a id="ref-baron-darling"></a>Baron, Jacob D., and R. W. R. Darling.
  [K-Nearest Neighbor Approximation via the Friend-of-a-Friend Principle](https://arxiv.org/abs/1908.07645).
  arXiv:1908.07645, Lemma 5.5.
- <a id="ref-beeson"></a>Beeson, Michael.
  [A Constructive Version of Tarski's Geometry](https://doi.org/10.1016/j.apal.2015.07.006).
  _Annals of Pure and Applied Logic_ 166 (2015), 1199–1273.
- <a id="ref-burke"></a>Burke, John R.
  [A Finite, Feasible, Quantifier-free Foundation for Constructive Geometry](https://arxiv.org/abs/2009.06786).
  arXiv:2009.06786, 2020.
- <a id="ref-calegari"></a>Calegari, Danny.
  [Hyperbolic Geometry](https://math.uchicago.edu/~dannyc/books/3manifolds/3_manifolds_chapter_2.pdf).
  University of Chicago notes on 3-manifolds, Chapter 2, §1.2.3, equations
  (1.9)–(1.10).
- <a id="ref-chvatal"></a>Chvátal, Vašek.
  [Sylvester-Gallai Theorem and Metric Betweenness](https://archive.dimacs.rutgers.edu/TechnicalReports/abstracts/2002/2002-19.html).
  DIMACS Technical Report 2002-19, 2002.
- <a id="ref-dagostino-dardanoni"></a>D'Agostino, Marcello, and Valentino
  Dardanoni.
  [What's So Special about Euclidean Distance? A Characterization with Applications to Mobility and Spatial Voting](https://doi.org/10.1007/s00355-008-0353-5).
  _Social Choice and Welfare_ 33 (2009), 211–233. Theorem number from the
  [working paper of November 2007](http://www.siepweb.it/siep/wp/wp-content/uploads/2021/03/1401049066597.pdf).
- <a id="ref-darling"></a>Darling, R. W. R., Will Grilliette, and Adam Logan.
  [Rank-based Linkage I: Triplet Comparisons and Oriented Simplicial Complexes](https://doi.org/10.46298/compositionality-8-2).
  _Compositionality_ 8, no. 2 (2026).
- <a id="ref-demange"></a>Demange, Gabrielle.
  [Majority Relation and Median Representative Ordering](https://doi.org/10.1007/s13209-011-0052-9).
  _SERIEs_ 3 (2012), 95–109.
- <a id="ref-escardo-simpson"></a>Escardó, Martín H., and Alex K. Simpson.
  [A Universal Characterization of the Closed Euclidean Interval](https://martinescardo.github.io/papers/lics2001-revised.pdf).
  _Proceedings of the 16th Annual IEEE Symposium on Logic in Computer Science_,
  2001, 115–125.
- <a id="ref-euclid"></a>Euclid.
  [_Elements_](https://mathcs.clarku.edu/~djoyce/elements/elements.html), ed.
  David E. Joyce. Book I,
  [Common Notions](https://mathcs.clarku.edu/~djoyce/elements/bookI/cn.html),
  [I.3](https://mathcs.clarku.edu/~djoyce/elements/bookI/propI3.html) and
  [I.10](https://mathcs.clarku.edu/~djoyce/elements/bookI/propI10.html). Book V,
  [Definitions](https://mathcs.clarku.edu/~djoyce/elements/bookV/bookV.html).
  Book VI,
  [VI.2](https://mathcs.clarku.edu/~djoyce/elements/bookVI/propVI2.html) and
  [VI.9](https://mathcs.clarku.edu/~djoyce/elements/bookVI/propVI9.html).
- <a id="ref-fano"></a>Fano, Gino.
  [Sui postulati fondamentali della geometria proiettiva in uno spazio lineare a un numero qualunque di dimensioni](http://bdim.dma.unina.it/item?id=GM_Fano_1892_1).
  _Giornale di Matematiche_ 30 (1892), 106–132.
- <a id="ref-faver"></a>Faver, Timothy, Katelynn Kochalski, Mathav Kishore
  Murugan, Heidi Verheggen, Elizabeth Wesson, and Anthony Weston.
  [Roundness Properties of Ultrametric Spaces](https://doi.org/10.1017/S0017089513000438).
  _Glasgow Mathematical Journal_ 56 (2014), 519–535.
- <a id="ref-fritz"></a>Fritz, Tobias.
  [Velocity Polytopes of Periodic Graphs and a No-Go Theorem for Digital Physics](https://arxiv.org/abs/1109.1963).
  _Discrete Mathematics_ 313 (2013), 1289–1301.
- <a id="ref-gilboa-schmeidler"></a>Gilboa, Itzhak, and David Schmeidler.
  [Inductive Inference: An Axiomatic Approach](https://doi.org/10.1111/1468-0262.00388).
  _Econometrica_ 71 (2003), 1–26. Section number from the
  [manuscript revised February 2001](http://www.dklevine.com/archive/refs4391749000000000544.pdf).
- <a id="ref-goodman-pollack"></a>Goodman, Jacob E., and Richard Pollack.
  [On the Combinatorial Classification of Nondegenerate Configurations in the Plane](https://www.sciencedirect.com/science/article/pii/0097316580900114).
  _Journal of Combinatorial Theory, Series A_ 29 (1980), 220–235.
- <a id="ref-hao-wu"></a>Hao, Cuixia, and Senlin Wu.
  [Homogeneity of Isosceles Orthogonality and Related Inequalities](https://doi.org/10.1186/1029-242X-2011-84).
  _Journal of Inequalities and Applications_ (2011), article 84.
- <a id="ref-holder"></a>Hölder, Otto.
  [Die Axiome der Quantität und die Lehre vom Mass](https://archiv.saw-leipzig.de/saw-archive/publikationen-quellen/publikationen/berichte-ueber-die-verhandlungen-der-koeniglich-saechsischen-gesellschaft-der-wissenschaften-zu-leipzig-mathematisch-physische-klasse-bd-1/berichte-ueber-die-verhandlungen-der-koeniglich-saechsischen-gesellschaft-der-wissenschaften-zu-leipzig-mathematisch-physische-klasse-bd-53/o-hoelder-die-axiome-der-quantitaet-und-die-lehre-vom-mass).
  _Berichte über die Verhandlungen der Königlich Sächsischen Gesellschaft der
  Wissenschaften zu Leipzig, Mathematisch-Physische Klasse_ 53 (1901), 1–64.
- <a id="ref-hubbard"></a>Hubbard, L. Ron.
  [The Factors](https://www.scientologyreligion.org/background-and-beliefs/the-factors.html).
  April 23, 1953.
- <a id="ref-hubbard-axioms"></a>Hubbard, L. Ron.
  [The Axioms of Scientology](https://www.scientologyreligion.org/background-and-beliefs/the-axioms-of-scientology.html).
  In _The Creation of Human Ability_, first published in 1954 as _Scientology:
  Auditor's Handbook_.
- <a id="ref-huntington-kline"></a>Huntington, Edward V., and J. Robert Kline.
  [Sets of Independent Postulates for Betweenness](https://www.jstor.org/stable/1988957).
  _Transactions of the American Mathematical Society_ 18 (1917), 301–325.
- <a id="ref-james"></a>James, Robert C.
  [Orthogonality in Normed Linear Spaces](https://doi.org/10.1215/S0012-7094-45-01223-3).
  _Duke Mathematical Journal_ 12 (1945), 291–302.
- <a id="ref-jezek-kepka"></a>Ježek, J., and T. Kepka.
  [Free Commutative Idempotent Abelian Groupoids and Quasigroups](https://www.dml.cz/handle/10338.dmlcz/142385).
  _Acta Universitatis Carolinae. Mathematica et Physica_ 17, no. 2 (1976),
  13–19.
- <a id="ref-jordan-von-neumann"></a>Jordan, P., and J. von Neumann.
  [On Inner Products in Linear, Metric Spaces](https://doi.org/10.2307/1968653).
  _Annals of Mathematics_ 36 (1935), 719–723.
- <a id="ref-keller-petrov"></a>Keller, Karsten, and Evgeniy Petrov.
  [Ordinal Spaces](https://arxiv.org/abs/2412.17391). _Acta Mathematica
  Hungarica_ 160 (2020), 119–152. Manuscript posted in 2024.
- <a id="ref-kemeny-snell"></a>Kemeny, John G., and J. Laurie Snell.
  [_Mathematical Models in the Social Sciences_](https://mitpress.mit.edu/9780262110471/mathematical-models-in-the-social-sciences/).
  Ginn, 1962. Reprinted by MIT Press.
- <a id="ref-kleindessner"></a>Kleindessner, Matthäus, and Ulrike von Luxburg.
  [Uniqueness of Ordinal Embedding](https://proceedings.mlr.press/v35/kleindessner14.html).
  _Proceedings of Machine Learning Research_ 35 (2014), 40–67.
- <a id="ref-knuth"></a>Knuth, Donald E.
  [_Axioms and Hulls_](https://www-cs-faculty.stanford.edu/~knuth/aah.html).
  Lecture Notes in Computer Science 606, Springer, 1992.
- <a id="ref-kruskal"></a>Kruskal, Joseph B.
  [Multidimensional Scaling by Optimizing Goodness of Fit to a Nonmetric Hypothesis](https://doi.org/10.1007/BF02289565).
  _Psychometrika_ 29 (1964), 1–27.
- <a id="ref-le-gouic"></a>Le Gouic, Thibaut.
  [Recovering Metric from Full Ordinal Information](https://arxiv.org/abs/1506.03762v4).
  arXiv:1506.03762v4, 2018.
- <a id="ref-liberti-lavor"></a>Liberti, Leo, and Carlile Lavor.
  [Six Mathematical Gems from the History of Distance Geometry](https://doi.org/10.1111/itor.12170).
  _International Transactions in Operational Research_ 23 (2016), 897–920.
- <a id="ref-mardare"></a>Mardare, Radu, Prakash Panangaden, and Gordon D.
  Plotkin.
  [Free Complete Wasserstein Algebras](https://lmcs.episciences.org/4826).
  _Logical Methods in Computer Science_ 14, no. 3 (2018), article 19.
- <a id="ref-mathlib"></a>Mathlib contributors.
  [Inner Product Space Derived from a Norm](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Analysis/InnerProductSpace/OfNorm.lean).
  Lean mathlib, module `Mathlib.Analysis.InnerProductSpace.OfNorm`, construction
  `InnerProductSpace.ofNorm`.
- <a id="ref-menger"></a>Menger, Karl.
  [Untersuchungen über allgemeine Metrik](https://doi.org/10.1007/BF01455705).
  _Mathematische Annalen_ 100 (1928), 75–163.
- <a id="ref-menger-euclidean"></a>Menger, Karl.
  [New Foundation of Euclidean Geometry](https://doi.org/10.2307/2371222).
  _American Journal of Mathematics_ 53 (1931), 721–745.
- <a id="ref-nehring"></a>Nehring, Klaus.
  [Diversity and the Geometry of Similarity](https://faculty.econ.ucdavis.edu/faculty/nehring/papers/dgs-7-99.pdf).
  University of California, Davis, manuscript of July 16, 1999.
- <a id="ref-nielsen"></a>Nielsen, Frank, Jean-Daniel Boissonnat, and Richard
  Nock.
  [Bregman Voronoi Diagrams: Properties, Algorithms and Applications](https://arxiv.org/abs/0709.2196).
  arXiv:0709.2196, 2007, Lemma 2.
- <a id="ref-ovcharov"></a>Ovcharov, Evgeni Y.
  [Proper Scoring Rules and Bregman Divergences](https://arxiv.org/abs/1502.01178v2).
  arXiv:1502.01178v2, 2015, §2.
- <a id="ref-panda-kapoor"></a>Panda, B. B., and O. P. Kapoor.
  [On Equidistant Sets in Normed Linear Spaces](https://doi.org/10.1017/S0004972700044075).
  _Bulletin of the Australian Mathematical Society_ 11 (1974), 443–454.
- <a id="ref-pieri"></a>Pieri, Mario.
  [La geometria elementare istituita sulle nozioni di «punto» e «sfera»](https://media.accademiaxl.it/memorie/S3-VXV-1908/Pieri345-450.pdf).
  _Memorie di matematica e di fisica della Società Italiana delle Scienze_,
  series 3, 15 (1908), 345–450.
- <a id="ref-robb"></a>Robb, Alfred A.
  [_A Theory of Time and Space_](https://archive.org/details/theoryoftimespac00robbrich).
  Cambridge University Press, 1914.
- <a id="ref-schoenberg"></a>Schoenberg, I. J.
  [Remarks to Maurice Fréchet's Article “Sur la définition axiomatique d'une classe d'espace distanciés vectoriellement applicable sur l'espace de Hilbert”](https://doi.org/10.2307/1968654).
  _Annals of Mathematics_ 36 (1935), 724–732.
- <a id="ref-shepard"></a>Shepard, Roger N.
  [The Analysis of Proximities: Multidimensional Scaling with an Unknown Distance Function. I](https://doi.org/10.1007/BF02289630).
  _Psychometrika_ 27 (1962), 125–140.
- <a id="ref-suppes-affine"></a>Suppes, Patrick.
  [Quantifier-Free Axioms for Constructive Affine Plane Geometry](https://suppescorpus.stanford.edu/sites/g/files/sbiybj32751/files/media/file/quantifier-free_axioms_for_constructive_affine_plane_geometry_385.pdf).
  _Synthese_ 125 (2000), 263–281.
- <a id="ref-suppes-finitism"></a>Suppes, Patrick.
  [Finitism in Geometry](https://suppescorpus.stanford.edu/sites/g/files/sbiybj32751/files/media/file/finitism_in_geometry_386.pdf).
  _Erkenntnis_ 54 (2001), 133–144.
- <a id="ref-tabaghi"></a>Tabaghi, Puoya, Jianhao Peng, Olgica Milenkovic, and
  Ivan Dokmanić.
  [Geometry of Similarity Comparisons](https://arxiv.org/abs/2006.09858v4).
  arXiv:2006.09858v4, 2021.
- <a id="ref-tarski-givant"></a>Tarski, Alfred, and Steven Givant.
  [Tarski's System of Geometry](https://doi.org/10.2307/421089). _Bulletin of
  Symbolic Logic_ 5 (1999), 175–214.
- <a id="ref-tversky-krantz"></a>Tversky, Amos, and David H. Krantz.
  [The Dimensional Representation and the Metric Structure of Similarity Data](https://doi.org/10.1016/0022-2496(70)90041-6).
  _Journal of Mathematical Psychology_ 7 (1970), 572–596.
- <a id="ref-van-bendegem"></a>Van Bendegem, Jean Paul.
  [Finitism in Geometry](https://plato.stanford.edu/entries/geometry-finitism/).
  _Stanford Encyclopedia of Philosophy_, revised December 27, 2023.
- <a id="ref-van-benthem-bezhanishvili"></a>Van Benthem, Johan, and Guram
  Bezhanishvili.
  [Modal Logics of Space](https://archive.illc.uva.nl/lgc/translation/papers/BB-chapter.pdf).
  In M. Aiello, I. Pratt-Hartmann and J. van Benthem (eds.), _Handbook of
  Spatial Logics_, Springer, 2007, 217–298.
- <a id="ref-veblen-bussey"></a>Veblen, Oswald, and W. H. Bussey.
  [Finite Projective Geometries](https://www.jstor.org/stable/1986438).
  _Transactions of the American Mathematical Society_ 7 (1906), 241–259.
- <a id="ref-veblen-young"></a>Veblen, Oswald, and John Wesley Young.
  [_Projective Geometry_, vol. I](https://books.google.com/books?id=zfrNQ9xdMhoC).
  Ginn, 1910.
- <a id="ref-mathlib-volume"></a>Wang, Weiyi.
  [Volume measure for Euclidean geometry](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Geometry/Euclidean/Volume/Measure.lean)
  and
  [Volume of a simplex and its measure](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Geometry/Euclidean/Volume/MeasureSimplex.lean).
  Lean mathlib, version 4.36.0 (2026).
- <a id="ref-zaslavsky"></a>Zaslavsky, Thomas.
  [Perpendicular Dissections of Space](https://arxiv.org/abs/1001.4435).
  _Discrete & Computational Geometry_ 27 (2002), 303–351.
- <a id="ref-ziegler"></a>Ziegler, Günter M., Laura Anderson, and Kolja Knauer.
  [Oriented Matroids Today](https://doi.org/10.37236/25). _Electronic Journal of
  Combinatorics_, Dynamic Survey 4, fourth version, 2024.
