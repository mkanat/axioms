# Space From Reason Alone — Mathematical formalization

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

## Abstract

We prove that comparisons of similarity alone can determine the exact shape of a
finite set of points, down to the ratio of any two distances. We assume no
distances, coordinates or dimension at the outset.

Comparing individual points takes us only so far. Even if we know which of three
points is closest to each of the others, we may still be unable to tell a
straight line from a triangle.

The key idea in [Space From Reason Alone](space_from_reason_alone.md) is that we
can also compare groups. We can take two points together as a Collection, with
each contributing equally. We can then compare that Collection with individual
points or other Collections, and group them in turn.

We give six independent laws for these comparisons. If the answers obey all six,
we can draw the points in Euclidean space so that distance reproduces every
answer. More similar things are closer together, and equally similar things are
equally far away. In this drawing each Collection lies halfway between its
members. Conversely, every such drawing gives answers that obey all six laws.

All drawings that give the same complete set of answers have the same shape and
dimension. Choosing a unit of length fixes every distance.

To the author's knowledge, this is the first characterization of Euclidean
geometry up to similarity without assuming any geometry in advance, using only
comparisons among finitely many points and the Collections we can form from them
in this way.

The
[Lean development](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md)
verifies
[both directions of the theorem and the independence of the six laws](#lean-proof-index).

## Part I. Foundations and axioms

### 1. The Observer and a stage of creation

**Existence and Entities (paper §§1–3).** A designated Observer can make
decisions. There may be individual Entities distinct from the Observer.

**Creation and Point Difference (paper §§3–4).** At each **stage** let $S$ be a
finite set of labels, one per individual Entity created so far. A **point** is
an individual Entity. Its label serves only to identify it. Write $n=|S|$.
Initially $S$ is empty. Each creation adds one Entity distinct from the Observer
and all existing Entities.

**Participants.** Each point is a participant. Two distinct participants can
form a Collection, which is in turn a participant. A Similarity question asks
which of two alternatives the subject is more similar to, allowing a tie.

**No Imaginary Points (paper §8).** A decision about Similarity can use only
current labels and their Collections. Creation introduces one label together
with the answers concerning it. No earlier question mentions that label. Every
old answer stands, even if the Observer never asked the question. A history may
contain any finite number of creations and decisions.

**A Logical Universe (paper §23).** The Observer intends to reason consistently,
values being able to know things (Knowledge) and wants to be able to keep
creating Entities to learn more (Freedom). These premises motivate the rules.
For another finite construction approach see
[Suppes 2001](#ref-suppes-finitism). The geometric conclusions require only the
formal rules. They make no claim about the physical origin of the universe or
the laws of every logic.

### 2. Mathematical conventions

Section numbers refer to this formalization unless marked “paper,” which refers
to [Space From Reason Alone](space_from_reason_alone.md). Figures here have an F
prefix.

Parts I and II state the axioms and prove the Euclidean representation theorem
(T1). The remaining parts can be read by topic. Part III asks what the answers
determine. Part IV derives betweenness, midpoints and Euclid's Common Notions.
Parts V and VI construct rulers and grids. Part VII tests the independence of
the laws. Part VIII finds the fewest ties and labels that force the golden
ratio.

The identifiers T1–T10 match the Lean proof index. Letters distinguish
individual conclusions. We prove results as needed, so continuation (T8)
precedes the ruler construction (T5c).

Write $i,j,\ldots$ or $A,B,C,\ldots$ for individual labels and $P,X,Y,\ldots$
for participants in general. A dyadic rational has the form $m/2^k$ with
$m\in\mathbb Z$ and $k$ a nonnegative integer.

The proof uses arithmetic and limits. The Observer has no primitive for
measuring distances, adding lengths, taking limits or referring to uncreated
points. Every Similarity question, even in a proof, must satisfy the formation
and participation rules.

### 3. Finite expressions and contributions

A **description** is a finite binary tree with existing labels at its leaves.
Read each branch $[X,Y]$ from the leaves up. If $X,Y$ name distinct
participants, the branch names their **Collection** $J(X,Y)$, also written
$(X,Y)$. If both name the same participant, keep it. Repeated references never
form a Collection of a participant with itself.

The **support** of a description is the set of labels occurring in it. For the
proof, assign a list $w$ to each description. A single label $i$ has list $e_i$,
with entry one at $i$ and zero elsewhere. At a branch put

$$
w([X,Y])=(w(X)+w(Y))/2.
$$

Each entry gives one label's share. In $J(A,J(B,C))$, $A$ contributes half and
$B,C$ divide the other half. We can count these shares before we know a single
Similarity answer or have any positions to average.

At a common depth $k$ in a binary expression, a leaf at depth $j$ counts for
$2^{k-j}$ of the $2^k$ slots. The labels with positive share are precisely the
support. Write $P_i$ for label $i$'s share in $P$ and use $P$ itself for the
list $w(P)$ in calculations. Two descriptions name the same participant exactly
when their lists agree, entry by entry.

For example, $J(J(A,C),J(B,C))$ gives shares $1/4,1/4,1/2$ to $A,B,C$,
respectively. The description $[[A,B],[C,C]]$ gives the same list. Since $[C,C]$
refers to $C$ twice, we read it as $J(J(A,B),C)$. Both descriptions name the
same participant.

### 4. Questions, answers and distinguishability

**Participation.** May we ask whether $P$ is more similar to $X$ or to $Y$? The
question is **permissible** if and only if $P,X,Y$ are distinct participants and
we can select three distinct individual labels, one from each support. The label
selected from a support is that participant's **representative**.

For example, at $A$ we can compare $B$ with $J(A,C)$. We can select $A,B,C$,
respectively. At $J(A,B)$ we cannot compare $A$ with $B$. The three participants
are distinct, but between them they have only two labels.

**Answers.** Write $\sigma(P;X,Y)$ for the answer. It is $+$ if $P$ is more
similar to $X$ (we say it favors $X$), $-$ if it favors $Y$, and $0$ if it is
equally similar to both. Reversing the alternatives reverses the sign and leaves
the subject fixed. We order the signs by $-<0<+$.

| Notation       | Meaning                          | Signs      |
| -------------- | -------------------------------- | ---------- |
| $X\succ_P Y$   | $P$ strictly favors $X$ over $Y$ | $+$        |
| $X\sim_P Y$    | $P$ ties $X$ and $Y$             | $0$        |
| $X\succeq_P Y$ | $P$ weakly favors $X$ over $Y$   | $+$ or $0$ |

Thus $X\succ_P Y$ reads $X\leftarrow P\mathrel{-}Y$ in the paper.

**Totality and the domain convention.** We can express each answer by two truth
values (bits), $X\succeq_P Y$ and $Y\succeq_P X$. At least one must be true for
every permissible question (totality). Both are true at a tie. For a forbidden
question we set both to false, meaning that there is no answer.

**Distinguishability (paper §32).** Participants $P,Q$ are distinguishable if
they give different answers about the same alternatives. For some $X,Y$, both
questions must be permissible and $\sigma(P;X,Y)\ne\sigma(Q;X,Y)$. Equivalently,
exactly one subject weakly favors $X$ over $Y$ for some ordered pair $X,Y$.
Testing both orders catches a tie against a strict preference. Distinct
participants can be indistinguishable.

### 5. Records and consistency

A **complete system** answers every permissible question on the current labels
and their Collections, even questions the Observer never asks. The answers must
satisfy §§8–9.

A **record** is a finite set of decisions about permissible questions. It
supplies premises for a proof. The axioms give the Observer no operation for
keeping or consulting a record.

A **completion** is a complete system on the same labels that agrees with the
record. A record is **consistent** if it has a completion. A consistent record
**forces** a fact if the fact holds in every completion. A contrary decision
leaves no completion. We can still reason from any consistent part of the
record.

The Observer need never enumerate a complete system (paper §37). Collections may
be nested arbitrarily deeply. Every expression is finite.

### 6. Finite reasoning in a construction (paper §§7.2 and 36–39)

Every construction must finish in finitely many steps, including the reasoning
used to choose each step. The number may depend on the input and on earlier
answers. Every sequence of answers consistent with the premises must lead to
termination. No step may require an infinite search or a limit.

The proof may quantify over all finite expressions and completions. One
completion suffices to show that a decision is possible. A construction might
ask only individual questions and questions of the form $\sigma(A;B,J(A,C))$ for
distinct individuals. Each completion must still obey the laws at every finite
nesting depth.

### 7. Representation and dimension

In §3 we counted the shares of $J(A,J(B,C))$ from its description alone. To draw
it we need positions for $A,B,C$.

A **drawing** assigns each individual label $i$ a **mark** $p_i$ in a real
finite-dimensional inner product space. Different labels must have different
marks. To draw a Collection, put its mark halfway between its members' marks.
For $J(A,J(B,C))$, mark the midpoint of $B$ and $C$, then the midpoint of $A$
and that mark.

Thus $p_{J(X,Y)}=(p_X+p_Y)/2$. Applying this rule at each branch gives
$p_X=\sum_i X_i p_i$ by §3. In our example the mark is $p_A/2+p_B/4+p_C/4$.
Different participants may have the same mark. A Collection's mark need not be
occupied by an individual point.

A drawing **represents** an answer $\sigma(P;X,Y)$ if the nearer alternative is
the one favored and equal distances give a tie. Thus $+$ means
$\|p_X-p_P\|<\|p_Y-p_P\|$, $-$ means the reverse, and $0$ means equality.

For participants $X,Y$ write $XY$ for the distance $\|p_X-p_Y\|$ between their
marks. Ordering the **differences** between pairs of points in a drawing means
ordering these distances. The **dimension** of the drawing is the dimension of
its affine span, the maximum number of linearly independent displacements
$p_i-p_j$ we can take from one fixed mark $p_j$. We take it to be zero for the
empty drawing. A set of answers is **realizable** if one drawing represents all
of them.

**Can the answers distinguish a line from a triangle?** Ask each of $A,B,C$
which of the other two it favors. In both drawings in Figure F1, $A$ and $C$
favor $B$, and $B$ ties $A$ and $C$. Up to reversal, these are all the questions
we can ask using the three individuals alone.

![A line and a triangle with the same individual answers](figures/formal_three_answers.svg)

_Figure F1: The dots mark $A,B,C$. The ring marks the Collection $M=J(A,C)$.
Only on the left does $B$ coincide with $M$._

Now ask $A$ about $B$ and $M$, as in §4. Put $A=(0,0)$ and $C=(2,0)$ in both
drawings, so $AM=1$. On the left $B=(1,0)$ and $AB=1$. On the right $B=(1,1)$
and $AB=\sqrt{2}$. The tie becomes a preference for $M$. We asked one more
question without adding a fourth point.

Here we started with drawings and read off answers. Our main problem runs in the
other direction. Given only answers, when can we draw the individuals so that
the same drawing gives every answer, including those about Collections?

### 8. Formation and domain

These rules specify what we can ask. Section 9 constrains the answers.

**Collection (paper §§7 and 26).** Any two distinct participants may form a
Collection, even if their supports overlap. It can serve in any role in a
Similarity question or be a member of another Collection.

**Regrouping (paper §§30–31).** Two descriptions name the same participant
exactly when a finite sequence of these replacements connects them. We can make
each replacement in either direction inside any description.

$$
[X,Y]\leftrightarrow[Y,X],\qquad
[[X,Y],[U,V]]\leftrightarrow[[X,U],[Y,V]],\qquad
[X,X]\leftrightarrow X.
$$

Each replacement preserves support. The last concerns references only. When
reading a description from the leaves up, keep the common participant whenever
the two children name the same one. Regrouping any of the three descriptions in
a question leaves the answer unchanged.

We can also tell whether two descriptions name the same participant by counting
contributions. Section 13 proves that the following formulation gives exactly
the same identifications.

**Equal Contribution (paper §30).** Each member contributes half of a
Collection's total. The contribution of an individual label is the sum of its
shares over all its occurrences, as in §3.

**Uniqueness of Collections (paper §31).** Two descriptions identify the same
participant exactly when every individual label makes the same total
contribution to both. Either description may replace the other inside any larger
description.

**Participation (paper §28).** A question is permissible exactly when its three
participants are pairwise distinct and admit three different representatives,
one label from each support. Every question in an application of a rule,
including its conclusion, must be permissible. There is no answer outside this
domain.

**Similarity, Universal Similarity and Selection (paper §§5–6, 25, 27).** Each
permissible question has exactly one of the three answers. There is no priority
among questions. The order of the names of the alternatives has no significance,
so $\sigma(P;Y,X)=-\sigma(P;X,Y)$. The subject remains the subject.

### 9. Laws of comparison

Throughout these laws, every comparison in the premises and the conclusion must
pass Participation.

**Transitivity (paper §24).** If $X\succeq_P Y$ and $Y\succeq_P Z$, then
$X\succeq_P Z$.

**Agreement (paper §29).** If $X\succeq_P Y$ and $X\succeq_Q Y$, then
$X\succeq_{J(P,Q)}Y$, strictly if either premise is strict.

**Separation (paper §32).** For $n\ge3$ any two distinct individual Entities are
distinguishable.

**Balance (paper §33).** For $T=J(X,Y)$, $X\sim_T Y$.

**Affinity (paper §34).** If $T=J(X,Y)$ and $X,Y$ are distinguishable, then
$T\succ_X Y$ and $T\succ_Y X$.

**Stability (paper §35).** Suppose $X\succ_P Y$. Start with $J(P,Y)$. At each
further step, group the result with $Y$ again. At some finite step we must
obtain a Collection $Z$ for which the question $\sigma(P;X,Z)$ is permissible
and $X\succ_P Z$. No intermediate answer is required. In particular, a step at
which the Collection is $X$ must be skipped.

The laws assume no numerical measure of difference, no ordering of differences
between disjoint pairs of points and no dimension for the universe.

<a id="part-v-proofs-of-representation"></a>

## Part II. The Euclidean Representation Theorem

### 10. Representation theorem (paper §37)

**T1. Euclidean representation.** Fix the participants and permissible questions
of §8 on $n$ labels, identifying participants by regrouping. Give each
permissible question one answer, with reversal of the alternatives as in §8. The
following conditions are equivalent.

1. The answers satisfy all six laws of §9.
2. There is a drawing as in §7 representing every answer simultaneously.

One can take the dimension to be at most $\max(0,n-1)$. In such a drawing the
mark of $J(X,Y)$ is $(p_X+p_Y)/2$. Distinct labels must have distinct marks, but
distinct participants can have the same mark.

### 11. Proof strategy

How can we construct a drawing from the laws alone? Conversely, does every
choice of distinct individual marks give answers that obey the laws?

In the forward direction we assume the laws and construct a drawing. For $n<3$
no question passes Participation. The empty drawing, a single mark or two
distinct marks on a line suffice. For the rest of the forward proof assume
$n\ge3$ and the six laws of §9.

**The same comparison in three forms.** Recall the question in Figure F1. Does
$A$ favor $B$ or $M=J(A,C)$? We will see it again in two questions where every
participant contains every label.

Consider a stage with four labels, listed in the order $A,B,C,E$. The fourth
label lets us vary a share that neither transfer touches.

A **change** is a list of signed dyadic entries summing to zero, such as the
difference of two lists of shares. Start at either subject in the table. To get
the first alternative, transfer two eighths from $A$ to $B$. To get the second,
start again and transfer one eighth from $A$ to $C$.

$$
\begin{array}{c|cc}
\text{Subject} & \text{First alternative} & \text{Second alternative}\\
P=(3,3,1,1)/8 & (1,5,1,1)/8 & (2,3,2,1)/8\\
Q=(3,1,1,3)/8 & (1,3,1,3)/8 & (2,1,2,3)/8
\end{array}
$$

Each list describes a Collection. Fill eight slots according to the numerators
and pair them in three rounds as in §3. In either row $A,B,C$ serve as
representatives. The changes $v=(-2,2,0,0)/8$ and $w=(-1,0,1,0)/8$ describe the
transfers. Neither is a participant.

If we had a drawing, the distances in either row would be $AB/4$ and $AC/8$.
These are exactly a quarter of the distances from $A$ to $B$ and to $M$. So both
rows would have to give the same answer as $A$. How can we deduce this from the
laws before we have a drawing?

1. **Compare changes at one list (§§13–16).** Start where every label has a
   positive share. Any two changes can then be made small enough to compare.
   Balance and Transitivity allow opposite changes to replace one another.
   Agreement lets us vary the scale without changing the answer.
2. **Pass from one list to all lists (§§17–21).** Shifting the starting list
   along either change lets us combine comparisons. Affinity identifies the
   changes that count as zero. Stability lets us compare rankings at different
   lists against a common standard. The rankings agree at all lists with
   positive shares.
3. **Recover every answer (§§22–23).** Choose a unit and measure a change by
   comparing it with dyadic multiples of the unit. We prove the triangle
   inequality and recover the original answers, including those involving lists
   with zero entries. This last step covers the individual labels.
4. **Identify the geometry (§§24–26).** Equal measures imply a reflection
   identity. From it we derive the parallelogram identity, which gives an inner
   product after changes of measure zero are identified. Separation ensures that
   different individual labels have different images.

Section 27 proves the converse directly in a drawing. All changes, auxiliary
lists and limits in the forward argument concern the same finite set of labels.

### 12. Notation for the forward proof

The **base** $P$ is the starting list. A change $v$ shifts it to $P+v$, entry by
entry. The mean of two distinct lists describes their Collection. A **weak
order** ranks every pair transitively, allowing ties. A change's **rank** is its
place in this order at $P$. We drop the subscript $P$ once we prove that the
rank and sign are independent of the base.

| Notation       | Meaning                                                | Introduced in |
| -------------- | ------------------------------------------------------ | ------------- |
| $D$            | Signed dyadic changes whose entries sum to zero        | §13           |
| $R_P(z,u)$     | Answer at $P$ with alternatives $P+z-u$ and $P+z+u$    | §16           |
| $F_P(z,u)$     | Sign obtained by scaling the two arguments separately  | §16           |
| $L_P(v)$       | Rank of the change $v$, smaller for more similar       | §§16, 19      |
| $L(v), F(z,u)$ | Common rank and sign, independent of the starting list | §21           |
| $N(v)$         | Numerical measure in a chosen unit                     | §22           |

### 13. Proof of the list description and the domain test

**Lemma 13 (lists and permissible questions).** Participants correspond exactly
to nonnegative dyadic lists of sum one. Regrouping identifies exactly the
descriptions with the same list. For $n\ge3$, three distinct lists admit a
question if at least one is **full**, meaning that every share is positive.

**Proof of the identity test.** Each replacement in §8 preserves the list of
total contributions in §3. For the converse, take two descriptions with equal
lists and let $k$ be the maximum of their depths. Extend each shallower leaf to
depth $k$ using $X\mapsto[X,X]$. Only references repeat. Each label $i$ now
occurs $2^k w_i$ times in each tree.

Any two leaves in a tree of uniform depth can trade places. For siblings use the
first replacement. For leaves in the same half use induction within that half.
For leaves in opposite halves, write the tree as $[[X,Y],[U,V]]$, using swaps to
put the chosen leaves in $X$ and $U$. Regroup to $[[X,U],[Y,V]]$, exchange the
leaves inside $[X,U]$ by induction, then undo the regrouping and the preliminary
swaps. Thus no other leaf has moved. Matching the leaves one at a time and
reversing the extension of the second tree gives a finite sequence of
replacements.

To test identity, match occurrences of each label at the common depth. We need
never search through rewrites. Every description names a legal participant by
induction. If the two children name the same one, replace one description by the
other and replace $[X,X]$ by $X$. Otherwise form the Collection.

**Available lists.** Induction on expressions gives nonnegative dyadic entries
summing to one. Conversely clear denominators to $2^k$ and fill that many slots
with labels according to the numerators. Combine the halves recursively. If two
halves give the same list, retain just one of those participants. Thus every
such list has a finite description using existing labels. The construction
introduces no new point. For dyadic distributions in free midpoint algebras see
[Ježek and Kepka 1976](#ref-jezek-kepka). The averaging identities are related
to the midpoint algebra of [Escardó and Simpson 2001](#ref-escardo-simpson).

**Transferring answers.** To compare three such lists, choose a description of
each. A label has positive share exactly when it occurs in the description.
Together with the identity test, this shows that Participation permits exactly
the same questions in both languages. Regrouping preserves the answers, so the
choice of descriptions cannot affect which participants we can distinguish.

Joining descriptions takes the mean of their lists. Thus each pairing in
Stability corresponds to one step of $Y_0=P$, $Y_{k+1}=J(Y_k,Y)$. Every positive
step count gives such a finite chain, and every chain gives a positive step
count. All six laws therefore carry over in both directions.

**Full lists.** For $n\ge 3$, form a full list by attaching the labels one at a
time. Any three distinct lists including a full one pass Participation. The
other two admit distinct representatives, since otherwise both would be
concentrated on the same single label. Choose a third from the full list. A pair
with a full member is full.

**Changes.** Let $D$ be the additive group of signed dyadic lists of sum zero.
For a full $P$, any finite family of shifts $P+2^{-k}v$ with $v\in D$ is full
for sufficiently large finite $k$, by the positive minimum share. In each
calculation below, a shift is used as a participant only when it is a
nonnegative list of sum one. Multiples along a line of lists are restricted to
available dyadic lists.

### 14. Proof of the local comparison rules

**Lemma 14 (substitution).** At one subject we may replace a tied alternative in
any common comparison.

**Proof.** Suppose $X\sim_P Y$ and all the comparisons with $Z$ are permissible.
If $X\succeq_P Z$, then $Y\succeq_P X$ and Transitivity give $Y\succeq_P Z$.
Interchanging $X,Y$ gives the converse. With $Z$ first, the same argument gives
$Z\succeq_P X$ exactly when $Z\succeq_P Y$. Both truth values of §4 are
unchanged, so the answer is unchanged.

**Correspondence with the paper.** A weak preference is either a tie or a strict
preference. The four cases in paper §24 therefore imply the Transitivity rule of
§9. Conversely, under §9 a strict premise forces a strict conclusion. The
reverse weak conclusion would contradict that premise by Transitivity. Two ties
give both directions. Splitting the premises of Agreement gives the tie, strict
and mixed cases of paper §29 in either order. Opposed strict preferences give no
premise for Agreement.

**Agreement on ties.** If two distinct subjects both tie the alternatives,
Agreement applied in both orders gives a tie at their mean whenever the question
is permissible. Identical lists equal their own mean.

### 15. Proof of constancy along a ray of subjects

Fix distinct alternatives $X,Y$ with full mean $M$. By §13 we can ask $M$ about
$X,Y$, and by Balance it ties them. If a subject $P$ favors $X$, Agreement says
that $J(P,M)$ still favors $X$ whenever the question is permissible. This halves
the change from $M$ to $P$. How far can we vary the size of that change and keep
the answer?

Two lists lie on the same **open ray** from $M$ if their differences from $M$
are nonzero positive multiples of one another. This is a condition on shares.

**Lemma 15 (one ray).** Fix distinct alternatives $X,Y$ whose mean $M=J(X,Y)$ is
full. If two permissible subjects lie on the same open ray from $M$ in the space
of lists, they give the same answer about $X,Y$.

**Proof.** Fix a nonzero change $v$ and write $f(t)=\sigma(M+tv;X,Y)$ whenever
the list and question are available. Here $t$ parametrizes a change in shares.
We use only values for which $tv$ is dyadic. Balance gives $f(0)=0$. Whenever
both answers exist, $f(-t)=-f(t)$. Otherwise the two subjects would weakly favor
the same alternative, at least one strictly, and Agreement would force a strict
answer at their mean $M$.

**Near the mean.** For sufficiently small arguments the subjects are full and
avoid $X,Y$. In that interval, averaging with $M$ preserves an answer by
Agreement. Thus $f(t/2)=f(t)$. If $f(a),f(b)$ are nonnegative and $a+b$ is still
in the interval, first average the subjects and then undo the halving. This
gives $f(a+b)\ge0$, strictly if either sign was positive. Reversal gives the
corresponding rule for nonpositive signs.

Any two available positive arguments $a,b$ here are integer multiples of a
common positive step $d$ with $dv$ dyadic. Indeed a nonzero entry of $v$ shows
$a/b$ is rational. Write $a=md,b=nd$ with coprime positive integers $m,n$.
Bézout's identity writes $dv$ as an integral combination of $av,bv$. Repeated
addition stays in the interval and gives $f(a)=f(d)=f(b)$.

**A strict answer farther out.** Successive halvings toward $M$ preserve a
strict answer as long as the resulting subject differs from both alternatives.
Suppose $f(t)=+$ and the next subject, at $t/2$, equals one of them. The other
alternative is at $-t/2$. We can reach a smaller argument without asking either
forbidden question.

- If $f(t/4)=+$, continue from $t/4$.
- Otherwise $f(-t/4)\ge0$. Averaging the subjects at $t$ and $-t/4$ gives
  $f(3t/8)=+$ by Agreement.

These new subjects are full, and all later halvings avoid both alternatives. The
case $f(t)=-$ follows by reversing $X,Y$. Thus every strict answer agrees with
the sign near the mean.

**A tie farther out.** Suppose $t>0$, $f(t)=0$, and the nearby positive
arguments give a strict answer. Choose a small positive dyadic multiple $s$ of
$t$ with $s<t$. Then $f(-s)$ has the opposite strict sign. We can avoid the at
most two values of $s$ that make the subject at $(t-s)/2$ an alternative.
Agreement forces that opposite strict sign at a positive argument, contradicting
the preceding step. This proves the lemma, including subjects with some zero
shares.

### 16. Proof of separate scaling at a full subject

Recall the two transfers $v$ and $w$ in §11. Starting at $Q=(3,1,1,3)/8$ we can
make either transfer. But to use Balance we would also like to take the opposite
changes. This fails even for the first one. $Q-v=(5,-1,1,3)/8$ has a negative
share. Shrinking both changes by a common factor makes all four lists available
(§13). Does the choice of factor affect the answer?

**The two arguments.** Fix a full list $P$. For alternatives $X,Y$ put
$z=(X+Y)/2-P$ and $u=(Y-X)/2$. Then $P+z$ is their mean and the alternatives
differ from that mean by $-u$ and $+u$. Whenever the question is permissible,
write

$$
 R_P(z,u)=\sigma(P;P+z-u,P+z+u).
$$

A positive sign favors the alternative with $-u$. If $z=0$, Balance gives a tie.
If $u=0$ the alternatives coincide, and if $z=\pm u$ one of them is the subject.
In either of these last two cases there is no question.

**Reflection conditions.** Reflecting a list $P+v$ about $P$ means taking $P-v$.
To compare both alternatives and their reflections we require $z,u\ne0$,
$z\ne\pm u$ and all four lists $P\pm z\pm u$ to be full. They are then distinct
from one another and from $P$, so §13 permits every comparison between them at
$P$.

**Lemma 16 (separate scaling).** For positive factors $a,b$,

$$
 R_P(az,bu)=R_P(z,u)
$$

whenever both pairs of arguments are dyadic changes satisfying the reflection
conditions. This lets us define a sign for arbitrary pairs of changes and rank
all nonzero changes at $P$, allowing ties.

Figures F2–F4 depict lists of shares. They illustrate identities among lists. No
length or angle in the figures is used to infer an answer.

**Proof by reflection.** Balance ties $P+v$ with $P-v$ at $P$, since their mean
is $P$. In particular we can replace $P+z-u$ by $P-z+u$ using Lemma 14. The
second alternative $P+z+u$ stays fixed. This single replacement interchanges the
arguments. Reversing the alternatives negates $u$. Together these operations
give

$$
 R_P(z,u)=R_P(u,z),\qquad
 R_P(z,-u)=-R_P(z,u),\qquad R_P(-z,u)=-R_P(z,u).
$$

**Changing the first argument.** By symmetry it suffices to scale $z$. Lemma 15
lets us change the subject while holding the alternatives fixed. We seek a
second subject at which Balance relates the two comparisons at $P$.

Let $t>0$ and suppose $(z,u)$ and $(tz,u)$ both satisfy the reflection
conditions. Compare the two rows in the indicated order of alternatives.

$$
\begin{array}{c|cc}
\text{Mean} & \text{First alternative} & \text{Second alternative}\\
P+z   & P+z-u  & P+z+u\\
P-tz  & P-tz-u & P-tz+u
\end{array}
$$

Take $Q=P+(1-t)z/2$, the mean of the two row means. Suppose first that $Q$
differs from every alternative. The first entry of either row and the second
entry of the other row have mean $Q$. At $Q$ these opposite entries tie by
Balance. Write the rows as $(X_1,Y_1)$ and $(X_2,Y_2)$. Since
$X_1-X_2=(1+t)z\ne0$, the middle question below is permissible. Substitute $X_2$
for $Y_1$ and then $Y_2$ for $X_1$ by Lemma 14.

$$
 \sigma(Q;X_1,Y_1)=\sigma(Q;X_1,X_2)=\sigma(Q;Y_2,X_2)
 =-\sigma(Q;X_2,Y_2).
$$

For the first row, $P$ and $Q$ are on the same ray from $P+z$. Their offsets are
$-z$ and $-(1+t)z/2$. For the second row the offsets from $P-tz$ are $tz$ and
$(1+t)z/2$. Lemma 15 therefore gives opposite answers at $P$ too. Using the sign
reversal just proved,

$$
 R_P(z,u)=-R_P(-tz,u)=R_P(tz,u).
$$

![Two pairs with opposite endpoints joined through Q](figures/formal_reflection.svg)

_Figure F2: Reflection through $Q$ exchanges the two pairs and reverses the
offsets. Each dashed segment has midpoint $Q$._

If $Q$ coincides with an alternative, insert an intermediate first argument
$rz$. For sufficiently small positive dyadic $r$, all four lists $P\pm rz\pm u$
are full because $P\pm u$ are full. Each coincidence to avoid has the form
$rz=\pm u$, $(1+r)z/2=\pm u$ or $(r+t)z/2=\pm u$. Since $z\ne0$, only finitely
many $r$ are excluded. Compare first with $(rz,u)$ and then with $(tz,u)$.
Interchanging the arguments proves the same result for scaling the second one.

**Extending the sign.** Given arbitrary nonzero $z,u\in D$, define

$$
 F_P(z,u)=R_P(az,bu)
$$

using small positive dyadic $a,b$ satisfying the reflection conditions. Such
choices exist by §13, avoiding $az=\pm bu$. To connect any two choices
$(a,b),(a',b')$, first reduce $a$ to a common smaller value $c$ for which $cz$
differs from $\pm bu$ and $\pm b'u$. Change $b$ to $b'$ and then $c$ to $a'$.
The intermediate lists are full because reducing just one argument takes each
list toward the mean of two full lists. Each step preserves the answer by
separate scaling.

Set $F_P(z,u)=0$ when either argument is zero. On $D\times D$, $F_P$ is
symmetric, odd in each argument and invariant under separate positive scaling
that preserves dyadic entries. It agrees with $R_P$ under the reflection
conditions. To compute $F_P(v,v)$ for $v\ne0$, scale the two arguments
differently. This keeps $P$ out of its own alternatives.

**Ranking changes.** For distinct nonzero changes $v,w$, compare $P+sv$ and
$P+sw$ at $P$ for a common sufficiently small positive dyadic $s$. Substituting
$z=s(v+w)/2$ and $u=s(w-v)/2$ in $R_P$ and removing the common scale gives

$$
 \sigma(P;P+sv,P+sw)=F_P\left(\frac{v+w}{2},\frac{w-v}{2}\right).
$$

For $v=-w$ both sides vanish by Balance and the definition at zero. Otherwise
separate scaling gives the equality. Thus the answer is independent of $s$. Give
identical changes the same rank. For any three distinct nonzero changes, one
sufficiently small scale works for all three comparisons. Transitivity at $P$
gives a weak order.

Write $L_P(v)$ for the rank of $v$. Tied changes share a rank. A positive sign
gives $L_P(v)<L_P(w)$, so the more similar alternative has the smaller rank. We
still need to rank zero and compare rankings at different subjects.

### 17. Proof of invariance for shifts along the two arguments

Could two full lists rank the same changes differently? First consider lists we
can reach from one another using the changes being compared.

**Lemma 17 (moving the starting list).** Let $P,Q$ be full. If $Q-P$ is a dyadic
linear combination of $z,u$, then $F_Q(z,u)=F_P(z,u)$. Consequently, the
comparison of nonzero $v,w$ is unchanged by shifting the starting list by a
dyadic linear combination of $v,w$.

**Proof.** Zero arguments are immediate. Otherwise choose small $az,bu$ as in
§16. Keep the two alternatives $P+az\pm bu$ fixed and move the subject to
$P'=P+\delta z$. At this subject the same alternatives are
$P'+(a-\delta)z\pm bu$. For sufficiently small dyadic $\delta$ with
$|\delta|<a/2$ the reflection conditions still hold and both subjects lie on one
ray from the common mean of the alternatives. Thus

$$
 F_P(z,u)=R_P(az,bu)=R_{P'}((a-\delta)z,bu)=F_{P'}(z,u).
$$

The middle equality uses Lemma 15, and the outer equalities use Lemma 16.
Symmetry of $F_P$ gives the same conclusion for a small move along $u$.

![Two subjects on the same ray from the center of a fixed pair](figures/formal_shift.svg)

_Figure F3: Moving the subject along $z$ leaves the alternatives fixed. The
offset of their center from the subject changes from $az$ to $(a-\delta)z$._

To pass from a small move to $Q-P=\alpha z+\beta u$, subdivide the move into
$2^k$ equal steps. Perform each step first along $z$ and then along $u$. Every
entry on the segment of lists from $P$ to $Q$ is bounded below by the smallest
entry of either endpoint. We can therefore choose one pair $a,b$ small enough
for the whole segment and then take $k$ large enough that the intermediate lists
and their reflections remain full. Further halving avoids any exceptional
nonzero step sizes. Applying the small-move result finitely many times proves
the claim. For the last assertion use $z=(v+w)/2$ and $u=(w-v)/2$, so that
$v=z-u$ and $w=z+u$.

### 18. Proof of addition of signs

To combine two signs at $P$ by Agreement, we need two subjects facing the same
alternatives. Lemma 17 lets us move the subjects so the alternatives match.
Averaging the subjects then averages the first arguments of $F_P$. By separate
scaling, their average and sum give the same sign.

**Lemma 18 (addition of signs).** Fix a full $P$ and a change $u$. If $F_P(z,u)$
and $F_P(z',u)$ are nonnegative, then $F_P(z+z',u)$ is nonnegative. It is
positive if either premise is positive. Two zeros give zero. The same rules hold
in the other argument.

**Proof.** If $u=0$ all signs are zero. Otherwise, for the three changes
$v=z,z',(z+z')/2$, choose one positive dyadic $t$ avoiding $tv=\pm u$ in all
three cases. Take a positive dyadic $s$ sufficiently small that the lists and
reflections used here are full (§13).

Fix the alternatives $P-su,P+su$. For each $v$ use the subject $Q_v=P-stv$. Its
offset to the mean of the alternatives is $stv$. Hence

$$
 \sigma(Q_v;P-su,P+su)=F_{Q_v}(v,u)=F_P(v,u).
$$

The first equality follows by §16 (or Balance for $v=0$), the second by §17.

The mean of $Q_z,Q_{z'}$ is $Q_{(z+z')/2}$. Agreement gives the desired sign at
this mean, and separate scaling removes the factor $1/2$. If the two subjects
coincide, scaling alone suffices. Reversing the alternatives proves the
assertion for two zeros. Symmetry exchanges the arguments.

### 19. Proof of the null subgroup and the least rank

**Lemma 19 (zero rank).** Fix a full $P$. Call a change $v$ **null at $P$** if
$F_P(v,w)=0$ for every $w\in D$. The null changes form an additive subgroup
closed under halving. They comprise the least rank when the ranking of §16 is
extended to zero. Every non-null change has $F_P(v,v)>0$.

**Proof. Why Affinity is needed.** Comparing $v$ directly with zero at $P$ would
make $P$ its own alternative. Instead compare moving halfway with moving the
whole way. For $v\ne0$ and sufficiently small positive dyadic $s$, separate
scaling gives

$$
 F_P(v,v)=R_P(3sv/4,sv/4)=\sigma(P;P+sv/2,P+sv).
$$

The first alternative is the Collection of the subject and the second
alternative. If $F_P(v,v)\le0$, Affinity implies that $P$ and $P+sv$ are
indistinguishable. This holds for every sufficiently small $s$.

Fix $w\ne0,\pm v$. Take $s$ small enough for both subjects to compare $P-sw$ and
$P+sw$, with all reflected lists full. Balance gives a tie at $P$, hence also at
$P+sv$. The mean of the alternatives is $P$, so the second tie gives

$$
 0=F_{P+sv}(-v,w)=F_P(-v,w)
$$

by §17. Taking $w=2v$ and using scaling and sign reversal covers $w=\pm v$ as
well. The case $w=0$ is automatic. Thus $v$ is null. Conversely a null change
has **diagonal sign** $F_P(v,v)=0$ by definition.

**Removing null changes.** Sign reversal, separate scaling and Lemma 18 show
that the null changes contain zero and are closed under negation, halving and
addition. Applying Lemma 18 in both orders shows that adding a null change to
either argument preserves every sign.

Two nonzero null changes therefore tie in the ranking of §16. A nonzero null
change $w$ ranks below any non-null $v$, since

$$
 F_P\left(\frac{v+w}{2},\frac{v-w}{2}\right)=F_P(v,v)>0.
$$

Give zero this same least rank, inserting a new least rank if there was no
nonzero null change. We can now compare $z-u$ with $z+u$ even when one of them
is zero. For all $z,u$ we have

$$
 F_P(z,u)=+
 \quad\Longleftrightarrow\quad L_P(z-u)<L_P(z+u).
$$

Equality of ranks gives sign zero and the reverse inequality gives sign $-$. For
nonzero distinct changes this is §16. The new cases $z=\pm u$ follow from the
diagonal sign just proved and its reversal.

**Consequences.** Opposite changes tie by Balance, so $L_P(-v)=L_P(v)$. Adding a
null change to a ranked change preserves its rank by the comparison formula.
Multiplying both changes by a common positive dyadic preserves their order.
Finally, if $v$ is non-null and $0<a<b$ are dyadic, the comparison of $av$ with
$bv$ has arguments $(a+b)v/2$ and $(b-a)v/2$. Both factors are positive, so the
sign is $F_P(v,v)>0$. Hence $L_P(av)<L_P(bv)$.

### 20. Proof of the Archimedean bounds

Can any non-null change $h$ serve as a standard? It would fail if some change
outranked every multiple of $h$. The third bound rules this out. The first two
show how to derive it from a finite witness to Stability.

**Lemma 20 (finite comparison bounds).** Fix a full $P$.

1. If $z$ lies between two changes on a line of lists, its rank cannot exceed
   both endpoint ranks. Explicitly, for $z,t\in D$ and $a,b>0$ with
   $at,bt\in D$, $L_P(z)\le\max\{L_P(z-at),L_P(z+bt)\}$.
2. If $L_P(x)<L_P(y)$, then $L_P(x)<L_P(qy)$ for some $q=1-2^{-k}$ with $k\ge1$.
3. For every non-null $h$ and every $v$, some positive integer multiple of $h$
   ranks strictly above $v$.

The third bound is the Archimedean property.

**Proof of 1.** For a change $t$ and positive dyadic $a,b$, suppose that
$L_P(z)$ exceeds both $L_P(z-at)$ and $L_P(z+bt)$. By §19 and separate scaling
these inequalities give

$$
 F_P(2z-at,t)>0,\qquad F_P(2z+bt,t)<0.
$$

But $2z+bt=(2z-at)+(a+b)t$, and $F_P((a+b)t,t)\ge0$ by the diagonal sign. Lemma
18 contradicts the second inequality. The same argument works for any positive
$a,b$ with $at,bt\in D$, since separate scaling requires only that the resulting
changes be dyadic.

**Proof of 2.** If $x=0$, take $q=1/2$. Otherwise choose a common positive
dyadic $s$ small enough to compare $P+sx$ and $P+sy$ at $P$. The subject
strictly favors the first. At step $k$ of Stability the second alternative has
become $P+s(1-2^{-k})y$. Each of these changes remains small enough to use §16.
The finite witness supplied by Stability gives the required strict inequality,
skipping any unavailable question.

**Proof of 3.** We may reverse $h$ so that $F_P(v,h)\ge0$. Since $F_P(h,h)>0$
and $F_P(2v,h)\ge0$, Lemma 18 gives $F_P(2v+h,h)>0$. This compares $2v$ with
$2(v+h)$, so $L_P(v+h)>L_P(v)$. Part 2 gives $m=2^k$ and $q=1-1/m$ with
$L_P(q(v+h))>L_P(v)$. Now

$$
 q(v+h)=qv+\frac{1}{m}(m-1)h.
$$

The change on the left lies between $v$ and $(m-1)h$. By part 1, the other
endpoint must rank at least as high as $q(v+h)$ and therefore strictly above
$v$. This supplies the bound used in Archimedean measurement
([Hölder 1901](#ref-holder)) from the finite witness in Stability.

### 21. Proof that the ranking is independent of the full base

Neither transfer in §11 affects $E$. No combination of them can move us from $P$
to $Q$, since $E$'s share rises from $1/8$ to $3/8$. So Lemma 17 cannot compare
the two rows directly.

Instead try the change $h=Q-P$ itself as a common standard. Compare $v$ with
$h$, then $w$ with $h$. In each comparison the move from $P$ to $Q$ is now along
one of the changes being compared, exactly the move Lemma 17 permits. We will
need these comparisons at different scales.

**Lemma 21 (common order).** For any full lists $P,Q$ and changes $v,w$,

$$
 L_P(v)\le L_P(w)\quad\Longleftrightarrow\quad L_Q(v)\le L_Q(w).
$$

Consequently $F_P=F_Q$.

**Proof. A common standard.** If $P=Q$ the orders agree. Otherwise compare
positive dyadic multiples of each nonzero change with $h$ at both bases. These
comparisons will recover the whole order, including its least rank.

First suppose $h$ is non-null at $P$. Then $L_P(h)<L_P(2h)$, so the same is true
at $Q$. At either list, a change $v$ is non-null exactly when some positive
multiple of $v$ ranks above $h$, by §20. The two lists therefore agree on which
changes are null.

**How much of $v$ reaches the rank of $h$?** For non-null $v$ define the **cut**
as the supremum of the positive dyadic factors $a$ for which $av$ ranks at or
below $h$.

$$
 b_P(v)=\sup\{a>0\text{ dyadic}:L_P(av)\le L_P(h)\}.
$$

This is positive and finite. A sufficiently large multiple of $v$ exceeds $h$,
and a sufficiently large power-of-two multiple of $h$ exceeds $v$. Scaling the
latter comparison down gives a positive member of the set. Since every test
defining the set has the same result at $Q$, we have $b_P(v)=b_Q(v)$. Strict
increase along a non-null ray gives a strict comparison below the cut and the
opposite strict comparison above it. No answer at the cut itself is needed.

**Recovering the order from the cuts.** Suppose $L_P(v)<L_P(w)$ and both changes
are non-null. By §20 choose $0<q<1$ dyadic with $L_P(v)<L_P(qw)$. For every
positive dyadic $a<b_P(w)/q$ we have

$$
 L_P(av)<L_P(aqw)<L_P(h).
$$

Thus $b_P(v)\ge b_P(w)/q>b_P(w)$. A larger change reaches the standard with a
smaller multiplier. Choose a dyadic $a$ strictly between the two cuts. They are
unchanged at $Q$, so

$$
 L_Q(av)<L_Q(h)<L_Q(aw).
$$

Thus $L_Q(v)<L_Q(w)$. Interchanging $P,Q$ proves the converse. Totality then
gives agreement on ties. Null changes already occupy the least rank at both
lists.

**When $h$ is null.** If some $v$ is non-null at $P$, take a small positive
dyadic $s$ for which $T=Q+sv$ is full. The change $T-P=h+sv$ is non-null at $P$
by §19. The preceding argument therefore gives the same order at $P$ and $T$. In
that order $Q-T=-sv$ is non-null, so the argument applies again from $T$ to $Q$.
If every change is null at $P$ but some change is non-null at $Q$, starting at
$Q$ gives a contradiction by the cases just proved.

We may now write $L$ for the common order and $F$ for the common sign, since §19
recovers the sign from the order. For distinct individual labels $A,B$, the
change from $A$ to $B$ is $e_B-e_A$. Reversal negates it and preserves its rank.
We can rank even disjoint pairs by comparing small common multiples at one full
list. This constructs a symmetric order before assigning numbers to ranks. It
remains to verify that the order recovers questions asked at individual labels,
whose lists are never full here.

![The same changes at two full bases](figures/formal_ranking.svg)

_Figure F4: The dashed segments translate one comparison to the other. For
sufficiently small common $s$, the two subjects give the same ranking of $v$ and
$w$._

In §11 the two rows therefore agree for sufficiently small transfers. What about
the original amounts? And what about the question at $A$?

### 22. Proof of a numerical measure for the ranking

In §21 we scaled the change $v$ to reach a fixed standard. Now reverse the
roles. How much of a fixed unit can we take before exceeding the rank of $v$?

**Lemma 22 (measurement).** There is a nonnegative function $N$ on $D$ with

$$
 L(v)\le L(w)\quad\Longleftrightarrow\quad N(v)\le N(w).
$$

Its zeros are precisely the null changes. It satisfies $N(av)=|a|N(v)$ for
dyadic $a$ and the triangle inequality $N(v+w)\le N(v)+N(w)$.

**Proof. Choosing a unit.** If all changes are null, take $N=0$. Otherwise
choose a non-null change $e$ and define

$$
 N(v)=\sup\{r\ge0\text{ dyadic}:L(re)\le L(v)\}.
$$

In particular $N(e)=1$. The bounds of §20 give finiteness and positivity on
non-null changes. The definition gives monotonicity, evenness and value zero on
the null subgroup.

**Scaling and strict comparisons.** For non-null $v$ choose dyadics
$0\le r<N(v)<t$. Then $L(re)<L(v)<L(te)$. Scaling by a positive dyadic $a$ gives
$ar\le N(av)\le at$. Taking $r,t$ arbitrarily close to $N(v)$ proves
$N(av)=aN(v)$. Null changes and zero factors are immediate, and evenness handles
negative factors. If $L(x)<L(y)$, §20 gives $q<1$ with $L(x)<L(qy)$. Hence
$N(x)\le qN(y)<N(y)$. The numerical measure thus preserves and reflects the
entire order.

**Triangle inequality.** Choose positive dyadics $a>N(x)$ and $b>N(y)$. We want
$N(x+y)\le a+b$. By §20 it suffices to put a multiple of $x+y$ between two
changes whose measures we can bound. Multiplying $x$ by $b$ and $y$ by $a$ gives
both the same upper bound $ab$. To combine the two without dividing by $a+b$,
put $z=ab(x+y)$ and $t=ay-bx$. Then

$$
 z-bt=(a+b)bx,\qquad z+at=(a+b)ay.
$$

Both have measure at most $ab(a+b)$ by homogeneity. The measure at $z$ cannot
exceed both, so $abN(x+y)\le ab(a+b)$. Divide by $ab$ and take $a,b$ down to
$N(x),N(y)$. This proves $N(x+y)\le N(x)+N(y)$ and in particular

$$
 \big|N(x)-N(y)\big|\le N(x-y).
$$

This estimate lets us perturb a list while preserving a strict comparison.

### 23. Proof that the measure recovers every answer

**Lemma 23 (recovery).** For every permissible question,

$$
 X\succeq_P Y \quad\Longleftrightarrow\quad N(X-P)\le N(Y-P).
$$

**Proof.** At a full list we could reflect small changes (§16). At an individual
label only one share is positive. Even a small reflection may produce a negative
entry. How can we recover the answer without that reflection?

Write $M=(X+Y)/2$, $z=M-P$ and $u=(Y-X)/2$. Then $X-P=z-u$ and $Y-P=z+u$. By
§§19–22, comparing $N(z-u)$ with $N(z+u)$ predicts the sign $F(z,u)$. We must
show that $\sigma(P;X,Y)$ actually has that sign. If $z=0$, Balance gives the
predicted tie. Assume $z\ne0$.

**Step 1. Both alternatives are full.** Move the subject toward $M$ to $P'=M-sz$
with $s>0$ dyadic and small, avoiding $sz=\pm u$. This is a full list, and Lemma
15 preserves the answer. The four lists for reflection at $P'$ are

$$
 P'+sz-u=X,\quad P'+sz+u=Y,\quad
 P'-sz-u=X-2sz,\quad P'-sz+u=Y-2sz.
$$

All are full for sufficiently small $s$ because every entry of both $X,Y$ is
positive. Thus the actual answer at $P'$ is $R_{P'}(sz,u)=F(z,u)$ by separate
scaling and the common order.

**Step 2. One alternative is full.** Suppose it is $Y$. The mean $M$ is still
full, so we can move to $P'$ as above. We need just one reflection,

$$
 X'=2P'-X=Y-2sz.
$$

For sufficiently small $s$, $X'$ is full and differs from $Y$ since $z\ne0$.
Balance ties $X$ and $X'$ at $P'$. Lemma 14 allows substitution, and Step 1
applies to $X',Y$. The prediction is also unchanged by the substitution, since
$X'-P'=-(X-P')$ and $N$ is even. Thus the answer at $P'$ is $F(sz,u)=F(z,u)$.
Reversal covers the case where only $X$ is full.

When neither alternative is full, three cases remain.

**Step 3. Unequal measures.** Suppose $N(X-P)<N(Y-P)$. Choose a dyadic $0<a<1$
with

$$
 N(X-P)<aN(Y-P)<N(Y-P).
$$

The list $Z=(1-a)P+aY$ has the intermediate measure from $P$. To obtain a full
list, take a full $T$ and set $U=(1-b)Z+bT$ for a small positive dyadic $b<1$.
By §22 the change in the intermediate measure is at most $bN(T-Z)$. Choose $b$
so that both inequalities remain strict.

Now $U$ differs from $P,X,Y$ and is full. Both new comparisons pass
Participation. Step 2 gives $X\succ_P U$ and $U\succ_P Y$, so Transitivity gives
the required $X\succ_P Y$. Reverse the alternatives for the other strict order.

**Step 4. Equal positive measures.** Suppose both measures equal $d>0$ but $P$
strictly favors $X$. Stability gives a permissible comparison in which $P$ still
favors $X$ over $Y_k$. Yet

$$
 N(Y_k-P)=(1-2^{-k})d<d.
$$

The preceding steps force $P$ to favor $Y_k$. The same contradiction rules out a
strict preference for $Y$.

**Step 5. Both measures are zero.** Shortening the losing change would now leave
its measure zero. Instead change the subject. The triangle inequality gives
$N(X-Y)=0$, so the two measures agree at every subject.

Every full subject $T$ must tie $X,Y$. Indeed, if $T$ favored $X$, Stability
would give a permissible comparison with $Y_k=2^{-k}T+(1-2^{-k})Y$ still losing.
But $Y_k$ is full, and its measure from $T$ is at most that of $X$. Step 2
excludes this preference, and reversal excludes the other one.

If $P$ is full we are done. Otherwise choose any full $T$. Both $T$ and $J(P,T)$
are full and therefore tie the two nonfull alternatives. A strict answer at $P$
would force the same strict answer at $J(P,T)$ by Agreement. Thus $P$ also gives
a tie.

**The three answers in §11.** We can now return to the original transfers. Since
$M=(e_A+e_C)/2$ as a list, we have

$$
 v=(e_B-e_A)/4,\qquad w=(M-e_A)/4.
$$

Thus both rows compare $N(e_B-e_A)/4$ with $N(M-e_A)/4$. Canceling the common
factor gives precisely the comparison at $A$. By Lemma 23,

$$
 \sigma(P;P+v,P+w)=\sigma(Q;Q+v,Q+w)=\sigma(A;B,M).
$$

We have proved the agreement predicted by a drawing. It remains to show that $N$
gives Euclidean distances.

### 24. Proof of extension and reflection

A **real change** is a list of real entries summing to zero. A **seminorm**
satisfies the nonnegativity, scaling and triangle laws of Lemma 22 with all real
factors allowed. It may vanish on a nonzero change. We call a real change
**null** if its measure is zero, extending the terminology of §19 by Lemma 22.

**Lemma 24 (reflection and exchange).** The measure $N$ extends uniquely to a
continuous seminorm on the real space of lists of sum zero. In this space we
have the reflection law

$$
 N(x-y)=N(x+y)\quad\Longrightarrow\quad
 N(x-ty)=N(x+ty)\quad(t\in\mathbb R)
$$

and the exchange law

$$
 N(u)=N(v)\quad\Longrightarrow\quad
 N(au+bv)=N(bu+av)\quad(a,b\in\mathbb R).
$$

**Why reflection matters.** The triangle inequality alone would allow the
taxicab norm $m(a,b)=|a|+|b|$. Take $x=(1,2)$ and $y=(1,-1)$. Then

$$
 m(x-y)=m(x+y)=3,\qquad m(x-2y)=5,\quad m(x+2y)=3.
$$

Doubling $y$ breaks the tie. We will show that separate scaling in §16 rules
this out for $N$. The hypothesis $N(x-y)=N(x+y)$ is the isosceles orthogonality
relation studied by [James 1945](#ref-james). It makes sense before we have an
inner product.

**Proof of extension.** We know $N$ on dyadic changes. To assign a value to a
real change by approximation, we must ensure that small errors in individual
entries give a small error in $N$. Fix a label $o$. In the basis $e_i-e_o$ for
$i\ne o$, the lists in $D$ are those with dyadic coefficients. They are dense in
the real space. By §22,

$$
 N\left(\sum_{i\ne o} a_i(e_i-e_o)\right)
 \le \sum_{i\ne o}|a_i|N(e_i-e_o).
$$

Together with the bound on $|N(x)-N(y)|$, this gives a unique continuous
extension. Approximation of both lists and scalars by dyadic ones gives the
triangle inequality and real absolute homogeneity. The real space enters only in
constructing the representation.

**Proof of reflection.** A strict comparison survives small perturbations. A tie
can break when we approximate real changes by dyadic ones. We approach the tie
from both sides to obtain both inequalities.

Fix a positive integer $k$. For dyadic changes, separate scaling of the sign
carries $N(x-y)<N(x+y)$ to the same strict inequality with $ky$ in place of $y$.
If the original inequality is strict for real vectors, it persists along
sufficiently close dyadic approximations. Continuity therefore gives
$N(x-ky)\le N(x+ky)$ in the limit.

Suppose now that $N(x-y)=N(x+y)>0$. To make the sum larger while keeping the
difference fixed, add the same small multiple of the sum to both arguments. Put

$$
 x'=x+s(x+y),\qquad y'=y+s(x+y),\qquad s>0.
$$

Then $x'-y'=x-y$ and $x'+y'=(1+2s)(x+y)$. This produces the strict premise just
treated. Letting $s$ decrease to zero gives $N(x-ky)\le N(x+ky)$. Replace $y$ by
$-y$ to get the reverse inequality. If both original measures vanish, the
triangle inequality applied to the sum and difference shows $N(x)=N(y)=0$.

For $t=m/n$ with positive integers $m,n$, first replace $y$ by $my$, then
interchange the arguments using evenness and replace $x$ by $nx$. Divide the
resulting equality by $n$. Reversal and continuity give every real $t$.

**Proof of exchange.** Swapping the coefficients in $au+bv$ leaves the
contribution along $u+v$ unchanged and reverses the one along $u-v$. This is the
sign change that reflection allows. Set $x=(u+v)/2$ and $y=(u-v)/2$. The
hypothesis $N(u)=N(v)$ gives the reflection hypothesis for $x,y$. The
combinations $au+bv$ and $bu+av$ are $(a+b)x\pm(a-b)y$. For $a+b\ne0$ use
reflection with $t=(a-b)/(a+b)$ and homogeneity. For $a+b=0$ use evenness.

**Remark. Why a neutral answer matters.** Suppose $P$ favors $X$ over $Y$ and
put $M=J(X,Y)$. When all three questions are permissible, Balance says that $M$
ties the alternatives and Agreement says that $J(P,M)$ still favors $X$. How
much of this conclusion do we need? Given the continuous seminorm above and the
recovery of answers in §23, it suffices to rule out a reversal.

Fix a full list $P$ on at least three labels. Choose nonzero dyadic changes
$x,y$ with $x\ne\pm y$ and $x\ne\pm 2y$. For a sufficiently small positive
dyadic $s$, put

$$
 X=P+s(x-y),\qquad Y=P+s(x+y).
$$

Then $M=P+sx$ and $J(P,M)=P+sx/2$. All five lists are full and distinct, so all
three questions pass Participation (§13). From $P$ the changes to $X,Y$ are
$s(x-y),s(x+y)$. From $J(P,M)$ they are $(s/2)(x-2y),(s/2)(x+2y)$. Thus the rule
against reversing a preference gives

$$
 N(x-y)<N(x+y)\quad\Longrightarrow\quad N(x-2y)\le N(x+2y).
$$

The allowed dyadic pairs are dense. The strict premise and continuity therefore
give the same implication for real changes. Approaching a tie from both sides as
in the proof of reflection gives $N(x-2y)=N(x+2y)$ whenever $N(x-y)=N(x+y)$.

Identifying changes whose difference is null gives a normed space. By
[Lorch's criterion](#ref-lorch), preserving ties for this single factor $2$
already forces its norm to come from an inner product. The proof below
establishes the parallelogram identity directly.

### 25. Proof of the parallelogram identity

**Lemma 25 (parallelogram law).** For all real changes $x,y$,

$$
 N(x+y)^2+N(x-y)^2=2N(x)^2+2N(y)^2.
$$

**Proof.** Call $x,y$ a **reflecting pair** if $N(x-y)=N(x+y)$. We first prove
$N(ax+by)^2=a^2+b^2$ for a reflecting pair of unit measure. This suffices
because the sum and difference of any two unit vectors form a reflecting pair.

To prove two nonnegative coefficients equal, we will compare measures. For a
reflecting pair $z,x$ with $N(x)=1$, we will show that $N(z+ax)$ determines $a$
uniquely for $a\ge0$. First consider a step that leaves the measure unchanged in
both directions.

**Three equal values.** Suppose $N(z+w)=N(z-w)=N(z)$. We can repeat the step $w$
any whole number of times without changing the measure. The coefficients
$k+1,-k$ sum to one, so exchanging them keeps the $z$ term fixed and relates two
consecutive steps. Exchange the equal-measure vectors $z+w$ and $z$ with these
coefficients. Reflection then gives

$$
 N(z+(k+1)w)=N(z-kw)=N(z+kw).
$$

Induction gives $N(z+kw)=N(z)$ for every nonnegative integer $k$. Hence
$kN(w)\le N(z+kw)+N(z)=2N(z)$ for every $k$, forcing $N(w)=0$.

**Uniqueness on one side.** Suppose $N(x)=1$ and $N(z-x)=N(z+x)$. Let $a,b\ge0$
and suppose $N(z+ax)=N(z+bx)$. If $a\ne b$, we can reduce to the three equal
values just considered. Choose coefficients that sum to one to retain $z$, and
whose weighted sum of $a,b$ is zero to cancel $x$. These are $-b/(a-b),a/(a-b)$.
Exchanging the coefficients makes the coefficient of $x$ equal to $a+b$. Thus

$$
 N(z)=N(z+(a+b)x)=N(z-(a+b)x),
$$

where the last equality uses reflection. The preceding paragraph would give
$N((a+b)x)=0$, impossible since $a+b>0$. Therefore $a=b$.

**The sum of squares for a reflecting pair.** Take $N(x)=N(y)=1$ and
$N(x-y)=N(x+y)$. By reflection and homogeneity we can reverse the sign of either
coefficient in $ax+by$ without changing its measure. Put $w=ax+by$ and $r=N(w)$.
Since $2ax$ is the sum of $ax+by$ and $ax-by$, the triangle inequality gives
$|a|\le r$.

We want $r^2-a^2=b^2$. Both sides are nonnegative, so we can use them as the two
coefficients of $x$ in the uniqueness result. We need the same $y$ term on both
sides and the same measure. To obtain $r^2-a^2$, form $r(rx)-aw$. This leaves
$-ab y$ as the other term. Since $w$ and $rx$ both have measure $r$, we can
exchange them. The $x$ terms then cancel.

$$
\begin{aligned}
 N((r^2-a^2)x-ab y)
 &=N(-aw+r(rx))\\
 &=N(rw-a(rx))=|rb|.
\end{aligned}
$$

Next exchange $x,y$ in $bw=ab x+b^2y$. This gives $N(b^2x+ab y)=|b|r$. Reversing
the sign of the $y$ component in the first calculation now yields

$$
 N((r^2-a^2)x+ab y)=N(b^2x+ab y).
$$

Apply uniqueness on one side with $z=ab y$. Both coefficients of $x$ are
nonnegative, so $r^2-a^2=b^2$. Normalization gives the same conclusion for any
reflecting pair of non-null vectors. Adding a null vector leaves the measure
unchanged by the triangle inequality.

**An arbitrary pair.** For non-null $x,y$ write $u=x/N(x)$ and $v=y/N(y)$. The
vectors $u+v,u-v$ satisfy the reflection hypothesis because their sum and
difference are $2u,2v$. To handle $x+y$ and $x-y$ together, keep the
coefficients variable for now. Writing
$au+bv=\tfrac12(a+b)(u+v)+\tfrac12(a-b)(u-v)$ and applying the sum of squares
formula gives

$$
 N(au+bv)^2=\tfrac14(a+b)^2N(u+v)^2+\tfrac14(a-b)^2N(u-v)^2.
$$

Setting $a=1,b=0$ gives $N(u+v)^2+N(u-v)^2=4$. Adding the formulas for $b$ and
$-b$ therefore gives $2(a^2+b^2)$. Taking $a=N(x),b=N(y)$ proves the
parallelogram law. If either vector is null the identity follows directly from
invariance under addition of a null vector.

### 26. Proof of the forward representation (T1)

**Proof of T1, forward direction.** Identify two real changes when their
difference has measure zero. Write $[v]$ for the resulting class of $v$. On this
quotient the value $\|[v]\|=N(v)$ is well defined by the triangle inequality and
vanishes only on the zero class. This norm satisfies the parallelogram identity
of §25. We use the real version of the
[Jordan–von Neumann characterization](#ref-jordan-von-neumann) to obtain the
inner product

$$
 \langle [x],[y]\rangle=\tfrac14\big(N(x+y)^2-N(x-y)^2\big).
$$

**Locating the labels.** Use the fixed label $o$ as origin and set
$p_i=[e_i-e_o]$. For a participant $X$ the shares sum to one, so its mark and
its distance from the mark of $P$ satisfy

$$
 p_X=\sum_i X_i p_i=[X-e_o],\qquad
 \|p_X-p_P\|=N(X-P).
$$

Thus averaging shares averages marks. Lemma 23 now tells us that this one
drawing gives every answer. Separation ensures that different labels have
different marks, since coincident marks give identical answers to all common
questions. The space of real changes has dimension $n-1$, so the quotient has
dimension at most $n-1$.

**On the characterization.** The 1935 paper treats complex spaces and notes the
analogous real case. The
[Lean construction](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/InnerProduct/Inner.lean#L12)
verifies the parallelogram identity on the quotient and applies
[mathlib's real inner product construction](#ref-mathlib).

### 27. Proof of the converse (T1)

**Proof of T1, reverse direction.** Assign arbitrary distinct positions to the
current labels. Evaluate lists by weighted sums. Equality of lists implies
equality of positions, and every pair averages the two positions. Restrict
comparison of distances to the permitted questions. Numerical order gives
Selection and Transitivity. For fixed alternatives the expression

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

**Separation.** When $n\ge3$, start with a full list and pair it repeatedly with
each of two distinct labels separately. The resulting full lists can be put
within a third of the separation of the corresponding marks in finitely many
steps. The two labels favor opposite lists and §13 permits both questions.

**Stability.** By induction on $k$, $p_{Y_k}-p_P=(1-2^{-k})(p_Y-p_P)$. For a
strict preference choose a finite $k$ making this length greater than
$\|p_X-p_P\|$. The new list retains every label of $Y$ and thus the original
distinct representatives work. Strictness excludes equality with $X$, and the
positive length excludes equality with $P$. This proves T1.

<a id="11-consequences-for-decisions-paper-511-and-part-v"></a>

## Part III. What the answers determine

By §27 each drawing in Figure F1 gives a complete system obeying all six laws.
The individual answers agree even though the dimensions differ. We saw how one
Collection question separates these drawings. Can two different shapes still
agree on _all_ the answers? And how much can a finite record settle?

### Comparison rules (paper §§42.1, 49–50)

**T2a. Substitution and choice.** At a fixed subject, tied alternatives are
interchangeable in every comparison available for both. Every nonempty finite
family of pairwise comparable alternatives has a most similar member.

**T2b. Common context.** Pairing the subject and both alternatives with the same
participant $T$ preserves the answer. In symbols,

$$
 \sigma(J(P,T);J(X,T),J(Y,T))=\sigma(P;X,Y)
$$

whenever all three pairings and both questions are permissible.

### Proof of the comparison rules (T2)

**T2a. Substitution and choice.** Lemma 14 gives substitution directly. To find
a most similar member, start with any member. Compare it with the next, keeping
the one the subject favors or either at a tie. Continue through the family. By
Transitivity each retained member is at least as similar to the subject as all
others considered so far. Neither argument needs T1.

**T2b. Common context.** In the drawing supplied by T1, pairing $P,X,Y$ each
with $T$ changes the two displacements from $p_X-p_P,p_Y-p_P$ to
$(p_X-p_P)/2,(p_Y-p_P)/2$. Both distances are halved, preserving the comparison
including ties. This calculation allows the support of $T$ to overlap any of the
other supports.

### Shape and distinguishability (paper §§9–11, 32, 40–41, 46–47)

**T3a. Symmetry and ordering.** All comparisons of individual points agree with
one weak order on unordered pairs of distinct labels. The answers determine this
order even for pairs with no endpoint in common. Distances are positive for
distinct labels and satisfy the triangle inequality.

**T3b. Ratios and rigidity.** Any two drawings of the same complete system give
the same ratios of pairwise distances. After choosing a common unit and
translating corresponding origins to zero, there is a linear isometry of the
spans carrying each mark to its counterpart. In particular, the dimension of the
affine span is determined. With fewer than two labels the span has dimension
zero and no unit is needed.

**T3c. Distinguishability.** For $n\ge3$, two participants give the same answers
as subjects to all common questions exactly when their marks coincide. For every
$n$, indistinguishable participants may replace one another as alternatives
whenever both questions are permissible.

### 28. Proof of symmetry, comparison and uniqueness (T3)

**T3a. Symmetry and ordering.** In any drawing the separation of two marks is
symmetric. Distinct labels have positive separation by §26. The triangle
inequality holds for the inner product norm. For pairs $AB,CD$ with no endpoint
in common, ask $J(A,C)$ about $J(B,C)$ and $J(A,D)$. These three lists are
distinct and representatives $A,B,D$ work. The two lengths being compared are
$AB/2,CD/2$. For pairs sharing an endpoint, ask at that endpoint. The cycle in
Figure 4 of the paper would require $AB<AZ$, $BZ<AB$ and $AZ<BZ$ simultaneously.

![Three midpoints used to compare disjoint distances](figures/formal_disjoint.svg)

_Figure F5: From $(A,C)$ the heavy segments to $(B,C)$ and $(A,D)$ are parallel
to $AB$ and $CD$, respectively, and half as long._

**T3b. Ratios.** The transfers in §11 tested $AB/AC$ against $1/2$. Varying the
amounts lets us test any positive rational ratio. Suppose $n\ge3$. To compare
$AB/CD$ with $a/b$ for positive integers $a,b$, take the two changes

$$
 v=b(e_B-e_A),\qquad w=a(e_D-e_C).
$$

Choose a full list $P$ and a positive dyadic $s$ small enough that $P+sv$ and
$P+sw$ are full. If $v=w$, the ratio is $a/b$ in every drawing. Otherwise §13
permits the question at $P$ about those two lists. In every drawing their
distances from $P$ are $sb\,AB$ and $sa\,CD$. Thus one question compares $AB/CD$
with $a/b$. If two drawings gave different ratios, a rational strictly between
them would give opposite answers. With two labels there is only one length to
normalize.

[Tversky and Krantz 1970](#ref-tversky-krantz), Theorem 1(b), give conditions
under which dissimilarity judgments determine an interval scale within each
specified dimension. Here one choice of unit fixes every pairwise distance.

**Rigidity.** For zero or one label both spans are zero. Otherwise use the same
pair of labels as the unit of length in both drawings and translate the same
label to the origin. The **Gram matrix** lists all inner products of the
resulting vectors, one row and column per label. The distances determine every
entry by the identity $2\langle x,y\rangle=\|x\|^2+\|y\|^2-\|x-y\|^2$. Sending
corresponding generators to each other preserves all inner products and is well
defined since every zero combination has squared length zero in both drawings.
The isometry fixes relative shape and intrinsic dimension. Translation and
common positive scaling preserve all answers.

#### 28.1 Proof that answers as subjects suffice (T3)

**T3c. Distinguishability.** Suppose $n\ge3$ and participants $P,Q$ have marks
at distance $d>0$. Form $J(P,Q)$ and mix it once with $P$. Its mark is now at
distance $d/4$ from the mark of $P$. Mix this list with a full list in a
sufficiently small positive dyadic share. The resulting full list $X$ has
distance strictly between $0$ and $d/2$ from $P$. Do the same for $Q$ to obtain
$Y$. These are finite Collections on the existing labels.

By the triangle inequality $P$ strictly favors $X$ and $Q$ strictly favors $Y$.
Both alternatives differ from each other and from both subjects. Their full
support permits both questions. Conversely, coincident marks give the same
answer to every common question by T1. Substitution as either alternative then
also leaves the comparison unchanged. For $n<3$ there are no permissible
questions in any role.

### Consistency of a finite record

For a list of coefficients $v$, the squared length of $\sum_i v_i p_i$ is
$v^{\mathsf T}Gv$ when $G$ is the Gram matrix of the marks. In particular $G$ is
**positive semidefinite**, meaning it is symmetric and this expression is
nonnegative for every real $v$. Taking $v=X-P$ gives the squared distance
between the marks of $X$ and $P$.

**T3d. Finite consistency.** A finite record is consistent exactly when a single
drawing realizes all its decisions. This is equivalent to feasibility of a
finite system of linear constraints on a positive semidefinite matrix indexed by
the labels. An answer is forced by a consistent record exactly when adding that
answer preserves feasibility and adding either other answer does not.

### 29. Proof of the finite record test (T3)

**T3d. Finite consistency.** Take a symmetric positive semidefinite $n$ by $n$
matrix $G$. If $n\ge1$ we may put a chosen label $o$ at the origin, fixing row
$o$ to zero. Set $q(v)=v^{\mathsf T}Gv$. Require $q(e_i-e_j)>0$ for distinct
labels. A recorded answer $+$ imposes $q(X-P)<q(Y-P)$, a tie imposes equality
and $-$ reverses the inequality. The entries of $P,X,Y$ are fixed by the
descriptions. Thus $q(X-P)$ and $q(Y-P)$ are linear in the unknown entries of
$G$, even though $q$ is quadratic in its argument.

For example, take the two ties on the left of Figure F1 with $A$ at the origin.
The tie at $A$ between $B$ and $J(A,C)$ gives $G_{BB}=G_{CC}/4$. The tie at $B$
between $A$ and $C$ gives $2G_{BC}=G_{CC}$. Each answer fixes a relation between
entries without requiring a choice of coordinates for $B$ or $C$.

If a completion exists, §26 gives such a Gram matrix. Conversely $q$ induces an
inner product on the quotient by its kernel. Indeed nonnegativity of $q(u+tv)$
for all real $t$ forces $u^{\mathsf T}Gv=0$ whenever $q(v)=0$. Send $i$ to the
class of $e_i$. These images are distinct and §27 completes all the decisions.
The empty record on the empty set is immediate. This is the Gram criterion of
distance geometry ([Schoenberg 1935](#ref-schoenberg)) applied to finite shares.
Equivalently one can use $n$ real coordinates per label and write just a finite
system of polynomial equalities and strict inequalities after clearing powers of
two. The test uses only existing labels. It gives no uniform depth at which one
can stop forming Collections and declare a record consistent.

For a permissible question, test each possible answer in turn. A consistent
record admits at least one. By §5 it forces an answer exactly when only one of
the three tests succeeds.

#### 29.1 Checking a rational witness

Given a record and rational coordinates for each label, we can check the drawing
without taking square roots.

1. Reject the drawing if any two labels have identical coordinates.
2. For each question, compute the shares of each participant by averaging up its
   description. Reject repeated participants, even if their descriptions differ.
   Check for three distinct representatives with positive shares in their
   respective roles.
3. Average the coordinates up the same descriptions. Sum the squared coordinate
   differences from the subject to each alternative. Check that the order of the
   two sums, including equality, matches the recorded answer.

The shares in step 2 give the identity and support tests of §8. By induction on
the descriptions, step 3 computes the marks in T1 and compares their squared
Euclidean distances. All arithmetic is rational. By §27 an accepted drawing
supplies a complete system satisfying the record. Rejection rules out only that
drawing.

### Dimension from the ordering of individual differences (paper §§10–11)

**T4. Point orderings and dimension.** For $n\ge1$ every weak order on the
unordered pairs of distinct labels has a realization of dimension $n-1$.
Equidistance forces that dimension. In contrast, the same ordering of the six
differences among four labels can hold in both a planar and a nonplanar drawing.
A Collection comparison can distinguish the two.

### 30. Proof of the dimension claim about point orderings (T4)

**T4. Realizing the ordering.** A singleton is immediate. For $n\ge2$ number the
tie classes from shortest to longest, starting at one. Write $r_{ij}$ for the
number assigned to the pair $i,j$. We seek squared distances
$S_{ij}=1+\varepsilon r_{ij}$ for $i\ne j$, a small perturbation of equal
distances. Set $S_{ii}=0$. On coefficient lists of sum zero set
$q(c)=-\tfrac12\sum_{i,j}c_i c_j S_{ij}$. At zero perturbation this is
$\tfrac12\sum_i c_i^2$. If the largest rank is $R$, the perturbation is at most
$\varepsilon R n\sum_i c_i^2/2$ in absolute value. Choose $0<\varepsilon<1/(Rn)$
for $n\ge2$. This is a positive definite form on an $(n-1)$-dimensional space.
Choose a label $o$ and map $i$ to $e_i-e_o$. Squared separations are $S_{ij}$
and the images affinely span the space. This proves the point-order result
including ties, as in
[Almendra-Hernández and Martínez-Sandoval, Prop. 8](#ref-almendra-martinez).

For equal distances $\ell$ the same calculation gives the positive definite form
$\ell^2\sum_i c_i^2/2$, forcing dimension $n-1$ by the Gram identity. In
particular an equilateral triple is never collinear.

### 31. Proof for the diamond and the fold (T4)

**T4. The same ordering in a plane and in three dimensions.** Here we write each
label for its mark in the drawing. Take $A=(-1,-1,0)$, $C=(1,1,0)$ and
$B=(1,-1,2)$. For the flat diamond take $D=(-1,1,-2)$, and for the fold take
$D=(1,-1,-2)$. In both drawings the five squared distances other than $BD^2$ are
eight. The values of $BD^2$ are respectively 24 and 16, so the orderings agree.

The origin lies halfway between $A$ and $C$. In the flat drawing $D=-B$, so the
two independent vectors $B,C$ span the drawing. In the fold, $B+D=(2,-2,0)$ and
$B-D=(0,0,4)$ are independent of each other and perpendicular to $C$. Thus the
second drawing spans three dimensions.

![Flat diamond and projection of the folded diamond](figures/formal_fold.svg)

_Figure F6: The midpoint $O$ of $AC$ coincides with the midpoint $M$ of $BD$ in
the flat diamond (left). In the fold (right, projected), the midpoints
separate._

Ask $A$ about $(A,C)$ and $(B,D)$, choosing representatives $A,C,B$. The mark of
$(A,C)$ is the origin in both drawings. In the flat drawing the mark of $(B,D)$
is also the origin. In the fold it is $(1,-1,0)$, at squared distance four from
$A$ instead of two. The same permissible question therefore gives a tie in the
first drawing and a preference for $(A,C)$ in the second. This distinguishes the
two arrangements in Figure 9 of the paper.

## Part IV. Betweenness, midpoints and magnitudes

### Definitions for a straight line (paper §§12 and 44)

For distinct individual labels $A,B,C$, **Between**$(A,B,C)$ holds if, for every
pair of Collections $U,V$ built from those labels for which all three questions
are permissible,

$$
 U\succ_A V\ \land\ U\succ_C V\quad\Longrightarrow\quad U\succ_B V.
$$

Here $U,V$ can equivalently range over participants supported on $A,B,C$. An
individual among them would prevent one of the three questions, since that
individual would have to serve as both subject and alternative.

A triple is **straight** if one point is between the other two. A set of points
lies on a **line** if every triple of distinct points in it is straight. A
**midpoint** is between its endpoints and ties them.

Define the **two decisions** $M(X,T,Y)$ for participants by

$$
 X\sim_T Y,\qquad T\sim_X J(X,Y).
$$

They can be requested only when the expressions and both questions are
permissible. This syntax covers decisions about a point and decisions about a
Collection. It says nothing in advance about the positions of their marks.

### Betweenness and the two midpoint decisions

**T5a. Betweenness.** For three distinct labels, $\operatorname{Between}(A,B,C)$
holds exactly when the mark of $B$ is in the open segment from $A$ to $C$.
Equivalently, $AB+BC=AC$.

**T5b. Midpoints.** For any participants for which both questions are
permissible, $M(X,T,Y)$ holds exactly when $p_T=(p_X+p_Y)/2$. For individual
points this is equivalent to betweenness and equal distance to the endpoints. At
most one individual can occupy the midpoint.

### 32. Proof of betweenness (T5)

**T5a. Betweenness.** For a mark on the segment, the affine formula in §27
preserves every strict agreement of the ends. Conversely write $a,b,c$ for the
three marks and suppose $b$ lies outside $[a,c]$. Choose in the proof the
nearest $q$ on that closed segment. Moving toward either endpoint $x$ cannot
decrease squared distance to first order. Hence $\langle b-q,x-q\rangle\le0$.
For $0<t\le1$,

$$
 \|x-(q+t(b-q))\|^2\ge\|x-q\|^2+t^2\|b-q\|^2>\|x-q\|^2.
$$

For each of $t=1$ and $t=1/2$, the strict comparison of the outer terms persists
at both endpoints when we replace $q$ by a sufficiently close mark $u=(1-s)a+sc$
with $0<s<1$ dyadic. Such choices approximate any point of $[a,c]$, including
its endpoints. By §13 this is the mark of a Collection $U$ of $A,C$. No point at
$q$ is requested.

The case $t=1$ lets both endpoints favor $U$ over $B$. This alone would suffice
for a test asking only the endpoints. On the segment the triangle inequality
rules out any such joint improvement. But $B$ cannot answer that question, since
it would be one of its own alternatives.

For the test in the definition of Between put $V=J(U,B)$. The case $t=1/2$ says
that $A,C$ both favor $U$ over $V$. Since $u\ne b$, $B$ strictly favors $V$. For
each question choose the subject itself, a different label from $U$, then the
remaining label from $V$, which contains all three labels. The lists are
distinct, so every question is permissible. Distinct labels exclude the
endpoints. This gives ordinary metric betweenness ([Menger 1928](#ref-menger),
[Chvátal 2002, §6](#ref-chvatal)). For the contrast with a test requiring a
fourth point see
[van Benthem and Bezhanishvili](#ref-van-benthem-bezhanishvili).

**Equality in the triangle inequality.** On the segment, writing $b=(1-s)a+sc$
with $0<s<1$ gives $AB=s\,AC$ and $BC=(1-s)AC$, so $AB+BC=AC$. Conversely, put
$u=b-a$ and $v=c-b$. Equality in $\|u+v\|\le\|u\|+\|v\|$ gives
$\langle u,v\rangle=\|u\|\|v\|$ by squaring. Thus $\|u\|v-\|v\|u$ has squared
norm zero. The two nonzero vectors point in the same direction, placing $b$
strictly between $a$ and $c$.

### 33. Proof of the midpoint test and the first line (T5)

**T5b. The two ties.** Write $x,t,y$ for marks and $m=(x+y)/2$. The two
decisions require $\|t-x\|=\|t-y\|=\|x-y\|/2$. Expanding squares gives

$$
 2\|t-m\|^2=\|t-x\|^2+\|t-y\|^2-\tfrac12\|x-y\|^2=0.
$$

Conversely $t=m$ gives both ties. This calculation includes coincident marks
when the questions themselves are permissible. For three distinct individuals
both questions are permissible, selecting $X,T,Y$ in subject-first order in the
second.

For these three individuals the ties give $XT+TY=XY$ and $XT=TY$. By §32 this
says exactly that $T$ is between the endpoints and ties them.

**Why both ties matter.** Take $x=(0,0)$ and $y=(2,0)$. The first tie alone
allows $t=(1,1)$, as on the right of Figure F1. The second alone allows
$t=(0,1)$. Together they force $t=(1,0)$, as on the left. The calculation above
rules out a displacement in any extra dimension as well.

**Uniqueness.** In a line through two distinct marks every point has one scalar
parameter. Two such lines sharing the two marks have the same span and order up
to reversal. There is at most one individual at the mean.

#### 33.1 Magnitudes and the Common Notions (paper §51)

Fix distinct labels $a,b$ and use $ab$ as the unit. In the span of the
normalized marks $v_i=(p_i-p_a)/\|p_b-p_a\|$, a set $I$ of existing labels
specifies the **convex hull** of the $v_i$ for $i\in I$, the smallest convex set
containing those marks. This describes, for example, the square bounded by four
given corners. The hull belongs to the mathematical drawing. Its interior
supplies no new Entities.

Write $m_d$ for Euclidean $d$-dimensional measure, normalized to agree with
ordinary volume in dimension $d$ ([Wang](#ref-mathlib-volume)). Thus $m_1$
measures length, $m_2$ area and $m_3$ volume, even in a drawing of higher
dimension. The **magnitude** of a measurable figure in dimension $d$ is its
measure $m_d$. We compare finite magnitudes of the same dimension. To join two
measurable figures, take their union when their intersection has measure zero in
that dimension. To remove a measurable part, take the set difference.

**Corollary to T1 and T3 (paper §51).** Fix a complete system, a unit $ab$, a
set of existing labels and a dimension $d$. There is a unique value $M$ such
that in every drawing representing the system in that unit, the convex hull of
the selected marks has $d$-dimensional measure $M$. In particular the volume of
a simplex is fixed in every dimension.

The five Common Notions of [Euclid](#ref-euclid) hold for these magnitudes. Fix
$m=m_d$ and let $E,F,G,H$ be measurable figures of finite measure.

1. If $m(E)=m(G)$ and $m(F)=m(G)$, then $m(E)=m(F)$.
2. If $m(E)=m(G)$ and $m(F)=m(H)$, then joining $E,F$ and joining $G,H$ give
   equal magnitudes.
3. Under the same equalities, if $F\subseteq E$ and $H\subseteq G$, then
   $m(E\setminus F)=m(G\setminus H)$.
4. If an isometry carries $E$ onto $F$, then $m(E)=m(F)$.
5. If $F\subseteq E$ and $m(E\setminus F)>0$, then $m(F)<m(E)$. In a
   $d$-dimensional space this holds for every compact proper subset of a convex
   figure with nonempty interior.

**Segment form (T3 and T5).** Here are the five statements for the segments in
paper §51. In statements 2, 3 and 5 assume $B$ is between $A$ and $C$. In 2 and
3 also assume $E$ is between $D$ and $F$.

1. If $AB = EF$ and $CD = EF$, then $AB = CD$.
2. If $AB = DE$ and $BC = EF$, then $AC = DF$.
3. If $AC = DF$ and $AB = DE$, then $BC = EF$.
4. Segments whose corresponding endpoint marks coincide, directly or after an
   isometry, have equal lengths. The marks may include those of Collections.
5. $AB < AC$ and $BC < AC$.

#### 33.2 Proof of the segment form of the Common Notions (T3 and T5)

By §28, even comparisons of disjoint pairs agree with the ordering of distances
in one representation. Transitivity of equality in that ordering gives 1.

By §32, $AC = AB + BC$ and $DF = DE + EF$. Given $AB = DE$, substitution gives
$AC = DF$ from $BC = EF$ (2), and cancellation of the common first length gives
$BC = EF$ from $AC = DF$ (3). The sums occur only in the proof. The hypotheses
and conclusions concern betweenness and equalities of existing lengths.

For 4, if an isometry $g$ takes the endpoint marks $x,y$ to $u,v$, then
$d(x,y) = d(g(x),g(y)) = d(u,v)$. Take the identity when the marks already
coincide. For 5, injectivity on individual Entities (§26) makes both $AB$ and
$BC$ positive. Each is therefore strictly less than their sum $AC$.

#### 33.3 Proof that the vertices determine the magnitude (T1 and T3)

Take a drawing from §26, normalize it using $ab$ and measure the selected hull.
By §28 a linear isometry carries its marks to the corresponding marks in any
other drawing in the same unit. Linearity preserves convex combinations, so the
map carries one hull onto the other. Isometries preserve $m_d$, even when we
include a subspace in a larger space ([Wang](#ref-mathlib-volume)). Thus every
drawing gives the same value, namely the measure of the first hull.

For $d+1$ affinely independent marks, the hull is a closed $d$-simplex.
[Wang's simplex theorem](#ref-mathlib-volume) identifies its $m_d$ with the
volume computed recursively from base and height. In dimension one this is the
distance between the endpoints. The Observer supplies the labels and decisions
fixing the figure. The proof measures it.

#### 33.4 Proof of the Common Notions for magnitudes (T3)

Return to the first list in §33.1, with $m=m_d$. Equality of real numbers
gives 1. For 2, the overlap condition in §33.1 gives $m(E\cup F)=m(E)+m(F)$, and
likewise for $G,H$. Substituting the two equalities gives equal totals. For 3,
the disjoint union of $F$ and $E\setminus F$ is $E$. Thus
$m(E\setminus F)=m(E)-m(F)$, and the same subtraction gives $m(G\setminus H)$.
Finiteness permits cancellation. The isometry invariance used in §33.3 gives 4,
including the identity isometry. For 5, the same disjoint union gives a strict
inequality when the remainder has positive measure.

A set of finite $k$-dimensional measure has measure zero in every higher
dimension ([Wang](#ref-mathlib-volume)). A point has finite measure in dimension
zero and a segment in dimension one. Thus the shared side in paper §51.2
contributes no area, and omitting one corner in paper §51.5 leaves the volume
unchanged.

For the geometric assertion in 5, work in dimension $d$. Every point of a convex
figure $E$ with nonempty interior lies in the closure of its interior. Indeed,
join it to an interior point. A ball about the latter scales to a ball inside
$E$ at each intermediate point. If a compact proper subset $F$ contained the
entire interior, closedness would therefore give $E\subseteq F$. So the interior
of $E$ outside $F$ is a nonempty open set. It has positive $d$-dimensional
measure, proving the strict inequality.

## Part V. Finite construction on a line

The midpoint test tells us where a label must be if it passes. Can we obtain a
label there while preserving every earlier answer?

### Continuation and recovery (paper §§7.2, 8 and 36)

An **extension** adds labels and supplies all answers on the enlarged set while
preserving every old answer. A **request** specifies answers we want on creation
of the next label. We can fulfill it if some extension by that label gives those
answers.

**T8. Continuation.** Every complete system admits an extension by one fresh
label preserving all old answers, and hence an extension by any prescribed
finite number of labels. A particular request can be incompatible with a stage.
With finitely many additional creations, the answer to any given permissible
question can be recovered using individual comparisons and questions of the form
$\sigma(A;B,J(A,C))$ on three distinct labels.

### 34. Proof of extension while preserving earlier answers (T8)

**T8. Continuation.** Take a drawing of the old stage (§26). If necessary, embed
it in one more dimension by appending a zero coordinate. Give the new label any
unoccupied mark and apply §27. The new label contributes nothing to any old
description, so all old marks and answers stand. For a consistent record, apply
this argument to each completion separately.

**Finding a possible next step.** With at least two labels, test pairs in any
order. For each pair check the other existing labels for the two ties of §33.
Stop at the first pair with no label at its midpoint. Create the new label with
both ties for that pair.

Why must the search succeed? In a drawing, take a closest pair of individual
marks. Its midpoint must be unoccupied, since either half would be shorter. The
search must therefore succeed even though the Observer never has to identify a
closest pair.

With zero or one label simply adjoin a fresh one. Induction gives any finite
number of creations. If the desired midpoint is already occupied, reuse that
label. A second label there would contradict Separation.

**Using only the Collection question of paper §7.2.** Fix a permissible question
in a complete system. We can recover its answer using additional creations.

Work from the leaves of each of the three finite expressions. For each member of
a pair, suppose we already have an individual at its mark. If these are the same
individual, reuse it. Otherwise test the other existing individuals for the two
ties of §33. Reuse the midpoint if found, or create it as above. The only
Collection question in the test has the required form. Induction gives an
individual at each of the three marks while preserving every old answer. If the
individuals are distinct, compare them. If the two alternatives have the same
mark, the answer is a tie. If just one alternative shares the subject's mark,
the subject favors that alternative. Neither case requires a self-comparison.

This argument leaves open whether the simpler comparisons on the original labels
alone force the answer. For a partial record, the procedure applies to each
completion separately.

### The first line and its subdivisions (paper §§12–13 and Appendix A)

We use two operations on existing labels $X,Y$. Each specifies a result $Z$ by
the two ties of §33.

- **Bisection** puts $Z$ halfway between $X$ and $Y$ by requiring $M(X,Z,Y)$.
- **Reflection** of $X$ in $Y$ puts $Y$ halfway between $X$ and $Z$ by requiring
  $M(X,Y,Z)$.

For either operation, if the inputs coincide, simply return that label without
asking a question. A **recipe** starts with existing labels and applies a finite
sequence of these operations, using earlier results as needed.

**T5c. The first line and the ruler.** Starting with exactly three labels, one
can obtain a straight triple using at most one new label. On a line the order is
fixed up to reversal. From two distinct endpoints designated zero and one,
bisection and reflection in an existing point reach exactly the signed dyadic
rationals. Each requested position takes finitely many operations and preserves
every old answer.

**T5d. Thirds and other rational positions.** The two ties in $M(A,T,J(T,B))$
place $T$ one third of the way from $A$ to $B$. With nested Collections a single
tie on three labels suffices to specify any prescribed rational position other
than the endpoints. In either construction, one can identify the unique existing
label there or create one if the position is unoccupied.

### 35. Proof for arbitrary triples and the ruler (T5)

**T5c. The first line.** For each proposed midpoint of the three initial points,
ask the two questions of §33. If both answers are ties, reuse that point. If no
candidate passes both tests, the mean of any chosen pair is unoccupied. Create
the fourth label with the two ties for that pair (§§33–34).

For a partial record, each branch preserves every completion compatible with the
answers obtained in that branch. For example, $A\sim_B C$ alone allows both an
equilateral triangle and $B$ halfway between $A,C$. The second question
distinguishes them. Of these two completions, only the triangle allows a fresh
label at the mean of $A,C$.

**The ruler.** Give $A$ coordinate zero and $B$ coordinate one. Reflecting $A$
in $B$ gives two. In general, $M(B,C,P)$ forces $p_P=2p_C-p_B$, so reflecting
the point at one in the point at two gives three. Repeating the step reaches
every positive integer. Reflecting through the origin gives the negative
integers. Repeated bisection of unit intervals reaches every dyadic position
between their endpoints.

Conversely, if two inputs have a common denominator $2^j$, reflection preserves
that denominator and bisection needs at most $2^{j+1}$. Induction covers every
finite recipe starting at zero and one. Thus these operations reach exactly the
signed dyadic rational positions.

To reach just one integer position, read its magnitude in binary. Start at the
unit for the leading one. Given position $q$, reflect zero in $q$ for $2q$, or
reflect $-1$ in $q$ for $2q+1$. The negative unit itself takes one reflection.
Each additional digit costs at most two operations. For $m\ne0$, $m/2^j$ takes
at most $2\lfloor\log_2|m|\rfloor+1+j$ operations, including a possible final
change of sign. Zero is already available.

**Implementing a step.** If both inputs are the same label, reuse it. Otherwise,
for inputs $X,Y$, test the existing labels $Z$ distinct from both. For bisection
test $M(X,Z,Y)$. For reflection of $X$ in $Y$ test $M(X,Y,Z)$. Reuse a label
that passes both questions of the relevant test. If none passes, create a fresh
label with the two decisions for it. In either case the three labels are
distinct, so both questions are permissible. By §§33–34 the step preserves every
completion compatible with the answers so far. Induction realizes the recipe.
The Observer needs no vector arithmetic.

**Independence of the scan order.** Section 33 fixes the result's mark. At most
one label can occupy it. Every scan therefore returns the same label or calls
for creation, regardless of the order of the tests.

**Question bound.** For a recipe of $n$ operations on $k$ initial labels,
enumerate the current labels once per scan. After $j$ operations there are at
most $k+j$ labels. A scan skips both endpoints. If they coincide, the result is
already known. Thus there are at most $\max(k-2,0)+j$ candidates. Each costs at
most two questions, and creation requires two more decisions. Summing over
$0\le j<n$ gives a bound of $2n\max(k-2,0)+n(n+1)$ on every branch. A recipe
consisting of a single existing label costs zero.

### 36. Proof of exact thirds (paper Appendix A, T5)

**T5d. Thirds.** Reflecting and bisecting from zero and one always leaves a
power of two in the denominator (§35). How can the same midpoint test give a
third? Let the candidate $T$ occur in one of the endpoints of the test.

**The test.** Put $X=J(T,B)$ and require $M(A,T,X)$. In subject-first order the
first question admits representatives $T,A,B$ and the second $A,T,B$. The three
lists in each question are distinct.

**Why it works.** Write $a,b,t,x$ for the marks. The test puts $T$ halfway from
$A$ to $X$, and the Collection puts $X$ halfway from $T$ to $B$. Thus the three
steps from $A$ through $T$ and $X$ to $B$ are identical.

$$
 t-a=x-t=b-x.
$$

Their sum is $b-a$, so $3(t-a)=b-a$, or $3t=2a+b$. Conversely this equation and
$2x=t+b$ give the three equal steps and hence both ties.

**Construction.** Test each existing label other than $A,B$ for the two ties. At
most one can pass, since distinct labels have distinct marks. Reuse it if found.
Otherwise §34 permits us to create $T$ with both ties while preserving all
earlier answers. The other endpoint $X$ is already specified by $T$ and $B$.
With $k$ labels, a full scan takes at most $2(k-2)$ questions. Including
creation gives at most $2(k-1)$ decisions.

**A test with less nesting.** Require $A\sim_T J(T,B)$ and
$J(T,A)\sim_T J(A,B)$. Each question admits representatives $T,A,B$ in
subject-first order. Write $U=J(T,A)$ and $L=J(A,B)$. The ties give $TU=TL=TA/2$
and $UL=TB/2=TA$, so $T$ is halfway between $U$ and $L$. Substitution gives
$3t=2a+b$ again, and the converse follows by substitution. If $H$ already
occupies the midpoint of $A,B$ before $T$ is introduced (paper Figure 13), the
second tie can instead be written $H\sim_T J(T,A)$. Both questions then have the
single form used in paper §7.2.

### 36.1 Proof of exact rational positions with one tie (T5)

**T5d. One tie.** Let $A,B$ be the origin and unit labels. For any other
candidate $T$, form $X=J(A,J(T,B))$ and ask for the tie

$$
X \sim_T J(T,X).
$$

The mark of $J(T,X)$ lies halfway from $T$ to $X$. Equal distances from $T$
therefore force both distances to vanish. Writing lower-case letters for marks
gives $t=x=(2a+t+b)/4$, or $3(t-a)=b-a$. Conversely this position gives the tie.
One question suffices for a third. The two-question tests in §36 need less
nesting.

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

## Part VI. Perpendiculars, grids and dimension

### From a straight triple to a square (paper §§14–16 and 42–45)

**T6a. Perpendicularity and Pythagoras.** For four distinct labels with
$M(A,B,C)$, we have

$$
AD^2+CD^2=2AB^2+2BD^2.
$$

If $A\sim_D C$, the four marks span a plane, $BD$ is perpendicular to $AC$, and
$AD^2=AB^2+BD^2$. The arms need not have equal lengths.

**T6b. The square.** For five distinct labels assume $M(A,B,C)$, $A\sim_D C$,
$BD=AB$ and $M(D,B,E)$. Taking $AB$ as the unit, the two lines carry equal
perpendicular unit arms. For a further label $R$ distinct from the five, the
requirements $CR=DR=BC$ and $BR=CD$ together are equivalent to $M(C,J(B,R),D)$,
in any ambient dimension.

**T6c. Flatness and Roundness.** Pairing two participants with a common third
halves their displacement in the drawing. The **bisector** of two distinct
marks, the set of positions equally far from both, is an affine hyperplane. In
particular the mean of two marks on it also lies on it.

### 37. Proof of the perpendicular point and shared center (T6)

**T6a. Pythagoras (paper §45).** Put $B=0$ in the drawing. By §33 the midpoint
decisions give $C=u$ and $A=-u$. Write $D=v$. The parallelogram identity of §25
gives

$$
 AD^2+CD^2=\|v+u\|^2+\|v-u\|^2=2\|u\|^2+2\|v\|^2=2AB^2+2BD^2.
$$

The tie $A\sim_D C$ makes the two terms on the left equal. Dividing by two gives
$AD^2=AB^2+BD^2$. Section 25 also proves this perpendicular case directly.

**The frame.** Now choose $AB=1$. For any $x$,

$$
 \|x+u\|^2-\|x-u\|^2=4\langle x,u\rangle.
$$

Thus $AD=CD$ forces $v$ perpendicular to $u$. On the original line only $B$
could tie the ends. The distinct label $D$ cannot occupy $B$, so $v\ne0$ and the
four marks span a plane whatever the length of $BD$. The further decision
$BD=AB$ gives $\|v\|=1$. Such a choice exists by §34 in one further coordinate.
Then $AB=BC=BD=1<AD=CD=\sqrt2<AC=2$. Folding about $BD$ so that $A,B,C$ cease to
be straight contradicts §33. Requiring $M(D,B,E)$ gives $E=-v$. The common
center is the unique point of this plane with both components zero. Assigning
zero the interpretation of no feeling is a choice of example in §§14.1–2 of the
paper.

### 38. Proof of equivalence of the square constructions (T6)

**T6b. The square.** Write $R=r$ in the same drawing. The first prescription
gives $\|r-u\|^2=\|r-v\|^2=1$ and $\|r\|^2=\|u-v\|^2=2$. Thus
$\langle r,u\rangle=\langle r,v\rangle=1$. It follows that $\|r-u-v\|^2=0$, even
in a larger space. Conversely $r=u+v$ satisfies all the equalities. Equal sides
alone also allow $r=(u+v)/2+w$ with $w$ perpendicular to both and $\|w\|^2=1/2$,
giving $\|r\|^2=1$. Thus the diagonal condition has content.

The alternative prescription $M(C,(B,R),D)$ asks $(B,R)$ about $C,D$ and then
$C$ about $(B,R),(C,D)$. In subject-first order the representatives $B,C,D$ and
$C,B,D$, respectively, make the questions permissible. By §33 it gives exactly
$r/2=(u+v)/2$. Hence the two prescriptions are equivalent. The new distances to
$A,E$ both equal $\sqrt5>2$. All old and new pair lengths are now fixed. The
diagonal comparison $BR=CD$ is available by §28.

### 39. Proof of Flatness (paper §42, T6)

**T6c. Flatness.** For any three marks $a,c,d$, subtracting the mean of $a,c$
from that of $d,c$ gives $(d-a)/2$. This fixes length and direction. Conversely
doubling the two arms from a vertex doubles the opposite side. This is the
midpoint form of the Euclidean similarity construction ([Euclid](#ref-euclid)).

![Midpoint segment in a triangle](figures/formal_flatness.svg)

_Figure F7: The change between the two midpoints is $(d-a)/2$ for every choice
of the common mark $c$._

**Illustration.** Take right triangles with legs $a,b>0$ and hypotenuse $c$,
choosing $a+b<\pi/2$. In the hyperboloid model use $(1,0,0)$ and the two ends
$(\cosh a,\sinh a,0)$ and $(\cosh b,0,\sinh b)$. The Lorentz product, with the
time coordinate positive, gives the hyperbolic cosine of the separation. On the
unit sphere use $(1,0,0)$, $(\cos a,\sin a,0)$ and $(\cos b,0,\sin b)$. The
ordinary inner product gives the cosine of the separation. Thus the right-angle
cases of the cosine rules ([Calegari](#ref-calegari)) give
$\cosh c=\cosh a\cosh b$ or $\cos c=\cos a\cos b$ at unit curvature magnitude.
Subtracting the expression for twice the old opposite side from that for the new
side gives $2(\cosh^2 a-1)(\cosh^2 b-1)>0$ in the first case and
$2(1-\cos^2 a)(1-\cos^2 b)>0$ in the second. Cosine decreases on the range of
spherical lengths here. Thus doubling the legs more than doubles the hyperbolic
hypotenuse and less than doubles the spherical one. These examples illustrate
Flatness. Its proof uses neither curvature model.

### 40. Proof of Roundness (paper §43, T6)

**T6c. Roundness.** If $P,Q$ both tie $A,B$, Agreement gives the same tie at
$(P,Q)$ when permissible. The affine identity of §27 gives the conclusion at any
point occupying that mark. In particular both $C,D$ tie $B,R$ in the square.
Their mean is equally far from $B,R$. More generally the bisector of distinct
marks is an affine hyperplane by §27. For context see
[Bankston and McCluskey 2023](#ref-bankston-mccluskey).

For contrast, measure a displacement $(u,v)$ by $(u^4+v^4)^{1/4}$. In this
fourth-power metric take endpoints $\pm(1,2)$. Subtracting fourth powers gives
the bisector equation $f(x,y)=x^3+x+2y^3+8y=0$. It contains the origin and
$(2,-1)$, since $2^3+2=10$. At their mean $(1,-1/2)$ the value is $2-1/4-4\ne0$.
Thus two ties can fail to persist under ordinary averaging in this metric.

![A curved bisector and a chord whose midpoint misses it](figures/formal_bisector.svg)

_Figure F8: In the fourth-power metric the solid curve is the bisector of
$\pm(1,2)$. The endpoints of the dashed chord give ties, but its midpoint (open
circle) does not._

### Frames in any finite dimension (paper §§17–21)

**Definition of a frame.** Choose an origin $B$, a unit label $U\ne B$ and a
finite family of pairs of labels $D_i^-,D_i^+$. Each pair specifies one ruler,
with $D_i^+$ its positive end. Require the following decisions.

1. For each $i$, require $M(D_i^-,B,D_i^+)$.
2. For each $i$, either $D_i^+=U$ or $D_i^+\sim_B U$.
3. For each pair of rulers, the positive end of one ties the two ends of the
   other. Either choice of subject suffices.

In a drawing, take $B$ as the origin. The **span of the frame** is the span of
the displacements $p_{D_i^+}-p_B$. A **dyadic grid position** is a sum of these
displacements with dyadic coefficients. The coefficients are the frame
coordinates once we establish that the displacements are independent.

**T7a. Grids and orientation.** In every drawing of a frame, the rulers are
mutually perpendicular and all arms have length $BU$. Finite constructions reach
every dyadic grid position in its span and approximate any prescribed position
there to any positive tolerance. Comparing a point with the two ends of a ruler
determines the sign of its coordinate along that ruler whenever the question is
permissible.

**T7b. Dimension.** A fresh point tying every pair of opposite ends lies outside
the span of the frame. Frames can be extended through every finite dimension.
Three is the least dimension of a frame in which three distinct rulers can
supply the three participants in a question. Pairing the origin with one unit
endpoint of each ruler preserves the comparison of those endpoints.

### 41. Proof of the grid construction (T7)

**T7a. From the decisions to a frame.** Put $B$ at the origin and use $BU$ as
the unit. By §33 the first requirement in the frame definition puts each pair of
ends at opposite marks $-e_i,e_i$. The second gives $\|e_i\|=1$. By §37 a single
tie in the third requirement gives $\langle e_i,e_j\rangle=0$ whichever end was
the subject. This yields the orthonormal family used below.

**Adding components.** Suppose two existing labels have marks $x,y$. Bisect
$x,y$ and reflect the origin in their midpoint (§35). These two operations give
$x+y$. For the square we bisect $CD$ and reflect $B$ in the result. This is the
construction used in Lean.

We can also double each component first and then bisect. In paper §17 the
midpoint of $(4,0)$ and $(0,2)$ gives $(2,1)$, the same mark as reflecting
$(0,1)$ in $(1,1)$. In paper §20 the midpoint of $(2,2,0)$ and $(0,0,2)$ gives
$(1,1,1)$. In either construction we can omit zero steps and reuse occupied
marks. Section 34 ensures that each step preserves all earlier answers.

Induction adds any finite list of chosen dyadic components along orthonormal
axes. Rounding each of $d$ real coefficients to a multiple of $2^{-k}$ gives
total error at most $\sqrt d\,2^{-k-1}$ by the sum of squares. For any positive
tolerance some finite $k$ suffices. Choose the integers and denominator before
selecting a completion of the frame decisions. The same finite recipe works in
every completion, with the question bound of §35. Approximation to arbitrary
precision does not imply that a finite record can specify every real coefficient
exactly.

### 42. Proof of the orientation and extension tests (T7)

**T7a. Orientation.** Let $x$ be the displacement of the point being tested from
the origin. For a frame with origin $B$ and ends $\pm e_i$ in $d$ orthogonal
unit directions, §37 gives a sign test for $\langle x,e_i\rangle$. The positive
sign favors $+e_i$, the negative sign favors $-e_i$. The ends under comparison
have their signs by designation. The test depends on the choice of positive end.
For background on such sign regions see [Zaslavsky](#ref-zaslavsky).

**T7b. Extending the frame.** In the span of the frame only the origin ties
every pair of opposite ends. A fresh label giving all those ties therefore
raises the dimension of the frame's span from $d$ to $d+1$. Other points may
already lie outside the frame.

Request a fresh $X$ tying each pair of opposite ends and require $X\sim_B U$. To
satisfy these ties, adjoin a coordinate as in §34 and put $X$ one unit along it.
The ties force perpendicularity to the frame even if they leave other
relationships open.

Once $X$ exists, reflect it through $B$ by the procedure of §35. Reuse the
opposite end if already present. In the particular drawing just constructed,
both ends are new, so two successive creations are possible. This is the
inductive step of the dimensional ladder (compare
[Veblen and Young 1910](#ref-veblen-young)). For $d=3$ there are six arms of
length one, twelve cross-axis pairs of length $\sqrt2$, and three diameters of
length two. In the span, tying the last two ends places the mark in the plane of
the first two axes.

Each of the $3^d$ sign vectors occurs, for example using components $-2,0,2$.
Exactly $k$ nonzero entries give $\binom dk2^k$ possibilities. This gives the
nine and twenty-seven cases in the paper. Orthogonality also gives
$\|x-y\|^2=\sum_i(x_i-y_i)^2$ in frame coordinates, so all relative sizes and
angles there are determined by the grid and the unit.

### 43. Proof concerning three axes (paper §21, T7)

Choose three rulers with positive ends $C,D,F$. If we represent each ruler by
the Collection of its two opposite ends, all three Collections have mark $B$ and
the answer is a tie regardless of the directions. Instead take $X=(B,C)$,
$Y=(B,D)$ and $Z=(B,F)$. Their lists are distinct and $C,D,F$ are distinct
representatives. By T2b the answer at $Z$ about $X,Y$ is exactly the answer at
$F$ about $C,D$.

With $B$ at zero and unit endpoints $c,d,f$, the squared distances from $F$ to
$C,D$ are $2-2\langle f,c\rangle$ and $2-2\langle f,d\rangle$. Both are two in
the orthogonal frame. If instead $\langle f,c\rangle>0$ and
$\langle f,d\rangle=0$, then $Z$ favors $X$. The tie alone does not imply
orthogonality.

The orthonormal directions span one dimension per ruler. Three distinct rulers
therefore require at least three dimensions. Conversely, in any frame of
dimension at least three we can ask the question above. Section 42 constructs
frames of every finite dimension. The suggestion about human experience in paper
§21 is interpretive.

## Part VII. Independence of the comparison laws

To test a law for **independence**, keep the other laws and ask whether a system
can violate just the chosen law.

**T9. Independence.** With §8 fixed, each of the six laws in §9 is independent
of the others. Dropping any one law admits a system of answers with no Euclidean
drawing. Three labels are necessary and sufficient for each counterexample.

In the two-bit formulation of §4 we can also vary totality and the convention
that both bits are false outside the permitted domain. Each is independent of
the remaining requirements. Only the latter omission can leave all permissible
answers unchanged while violating exact equality with the relation read from a
drawing.

### 44. Proof of independence of the comparison rules (T9)

**What is being varied?** Fix the participants and permissible questions of §§3
and 8. Vary only the weak preference relation $r$. Its two bits are $r(P,X,Y)$
for $X\succeq_P Y$ and $r(P,Y,X)$ for the reverse. Totality requires at least
one true bit on every permissible question. The domain convention sets both bits
to false elsewhere. Together with the six laws of §9, these give eight
requirements.

For each requirement we exhibit a relation that violates it and satisfies the
other seven. No injective Euclidean drawing gives any of these eight relations,
since every such drawing satisfies all eight requirements (§27). This
establishes independence for the given rules of Collection formation and
Participation.

When we omit totality or one of the six laws, the discrepancy must occur on a
permissible question. Both relations vanish elsewhere. These seven examples
require at least three labels. With fewer, no question admits three distinct
representatives, so the domain convention forces the empty relation, which
satisfies every law.

#### 44.1 Common conventions for the counterexamples

Use three labels $A,B,O$. Write $X=(X_1,X_2)$ for a participant with shares
$X_1$ of $A$ and $X_2$ of $B$. The remaining share is one minus their sum. Thus
the three labels are $(1,0),(0,1),(0,0)$, respectively, and $J$ averages
corresponding shares as in §3. Each rule covers **all** finite descriptions on
these labels. Except in the example about forbidden questions, set both bits
false outside the permitted domain.

Three observations will be useful.

- **Separation.** For two different labels $I,L$ let $K$ be the remaining label.
  Use alternatives $X=(7I+K)/8$ and $Y=(7L+K)/8$, obtained by three successive
  pairings with $I$ and $L$, respectively, starting at $K$. At subject $I$ take
  representatives $I,K,L$ and at $L$ take $L,I,K$. To check Separation it
  suffices to substitute these alternatives and verify that $r(I,X,Y)$ differs
  from $r(L,X,Y)$ for each of the three pairs of labels.
- **Stability.** For fixed $P,X$, suppose the test for $r(P,Y,X)$ before
  restricting the domain holds on a closed set of $Y$. The sequence in Stability
  (§9) has the explicit form $Y_k=Y+2^{-k}(P-Y)$ and converges to $Y$. If the
  test fails at $Y$, it therefore fails at $Y_k$ for all sufficiently large $k$.
  The original representatives still work because $Y_k$ contains the support of
  $Y$ for $k>0$. Eventually $Y_k$ differs from both $P$ and $X$. This proves the
  Stability clause of §9 under totality. To test what happens without totality
  we use the precise condition in Lean. If the reverse bit is false, it must
  still be false at some permissible positive step.
- **Agreement.** If a score is affine in the subject and its sign decides
  preference, its value at the mean is the mean of its two values. Nonnegativity
  at both subjects gives nonnegativity there, strictly so if either was
  positive.

#### 44.2 Transitivity

Put $d_P(X)=(X_1-P_1)^2+(X_2-P_2)^2$ and write $\det(u,v)=u_1v_2-u_2v_1$. Favor
$X$ weakly over $Y$ when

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

**Omit Balance.** Assign each participant $X$ the number $z(X)=2X_1+X_2$. Write
$p=z(P)$, $x=z(X)$ and $y=z(Y)$. At subject $P$, rank alternatives by the cost
$3|x-p|+(x-p)$, smaller first. For $x<y$, the first alternative is weakly
favored exactly when $3p\le x+2y$, with equality at a tie. This gives Agreement
in either order. Equal numbers always tie and give identical answers in every
role. For unequal numbers, moving halfway toward an alternative halves its
positive cost. Affinity therefore holds. The cost is continuous.

The numbers for $A$ and $J(B,O)$ are $2$ and $1/2$. From their mean $5/4$ the
costs are $3$ and $3/2$. The midpoint fails to tie the members.

**Omit Affinity.** Rank larger values of $d_P(X)$ first. This reverses ordinary
comparisons, retaining totality, Transitivity, Agreement, Balance and Stability.
The members $A,J(B,O)$ are distinguishable. As subjects comparing $B$ with
$J(A,O)$, the former favors $B$ and the latter favors $J(A,O)$. Yet $A$ favors
$J(B,O)$ over their midpoint, violating Affinity.

#### 44.5 Stability

Rank each $X$ by $((X_1-P_1)^2,(X_2-P_2)^2)$, smaller first. Compare the first
entries and consult the second only at a tie. This is a total transitive
comparison. Coordinatewise halving gives Balance and Affinity.

For Agreement, subtract the two alternatives' squared differences in each
coordinate. Both resulting differences are affine in the subject. If both
subjects weakly favor $X$, their first differences are nonpositive. A negative
one settles the comparison at the mean. If both vanish, apply the same reasoning
to the second differences.

At $P=O$ take $X=J(A,O)$ and $Y=J(A,B)$. Both have first share $1/2$, and the
second comparison favors $X$. But in the sequence of §9, $Y_k$ has first share
$(1-2^{-k})/2<1/2$ at every finite positive step. It always wins on the first
comparison.

#### 44.6 Totality

Without totality, failure of the reverse bit need not make the forward bit true.
We check Stability in the form given in §44.1 and check Affinity by requiring
that a distinguishable member cannot weakly favor the other member over their
Collection.

Require **both** squared coordinate differences of $X$ to be at most the
corresponding ones of $Y$. This retains Transitivity. The two affine differences
used in §44.5 give Agreement component by component, including its strict part.
Balance and Affinity follow by halving. The reverse test is an intersection of
closed conditions, giving Stability by §44.1. At $O$, neither $A$ nor $B$ is
weakly favored over the other. Both bits are false on a permissible question.

**Separation in these examples.** For each rule in §§44.2–44.6, the test in
§44.1 gives different weak bits at the two subjects. Lean checks the three cases
$(A,B)$, $(A,O)$ and $(B,O)$ for each rule.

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

The original drawing still represents every permissible answer. Lean requires
equality of the ternary relations everywhere, so it needs the domain convention
too.

## Part VIII. The minimum for the golden ratio

How many ties does it take to force the golden ratio? Four suffice on five
labels. With one fewer tie no number of labels suffices. With one fewer label no
finite number of ties suffices. We first show why knowing that one point lies
between two others changes the count.

### Two constructions and the lower bounds (paper §52)

**T10. The golden ratio.** Let $\varphi=(1+\sqrt5)/2$. Throughout this part $M$
abbreviates the Collection $J(A,C)$. Thus $MB$ is the distance from the mark of
that Collection to the mark of $B$.

**With Betweenness given (paper §52.1).** Take four distinct labels $A,B,C,D$
with $\operatorname{Between}(A,C,B)$. Consider the three ties

$$
 A\sim_D M,\qquad D\sim_M B,\qquad A\sim_B D
$$

They are consistent and force $AB/MB=MB/AM=\varphi$.

**From four answers alone (paper §52.2).** On five distinct labels $A,B,C,D,E$,
the following four ties $X\sim_P Y$ are consistent and force both
$MB/AM=\varphi$ and $AD/BD=\varphi$. Read each row as one question with subject
in the middle. Within the table a string describes a participant, with one equal
share per occurrence of a letter. For example, the second subject $ABBD$ is
$J(J(A,B),J(B,D))$, with $B$ contributing half.

$$
\begin{array}{ccc}
X & P & Y\\
ABBBBCDE & AABCDDDD & AAAACCDD\\
CCEE & ABBD & BBBB\\
CCEE & ADDD & AACC\\
AADDDDDD & ABBBBBBC & AAAAAAEE
\end{array}
$$

**Minimum without prior geometric facts.** Four ties and five labels are both
necessary. If a consistent finite record has at most three ties **or** at most
four labels, it admits a drawing with all squared distances between participant
marks rational. No such record forces a ratio of two distances whose square is
irrational.

We count specified answers, allowing arbitrary finite Collections. We impose no
dimension bound. The denominator must be positive. A sum of distances does not
count as a single distance. The claim concerns what follows from the answers,
independently of the order of creation. It gives no license to change an earlier
answer to obtain the pattern.

### 45. The golden ratio (T10)

We verify both constructions, then use the matrix test of §29 to prove that four
ties and five labels are necessary when no geometric facts are given.

#### 45.1 Proof with Betweenness given

By §32, A, M, C, B occur in that order on a line. The ties give $AD=DM=MB$ and
$AB=BD$. D cannot be on the line, since it would be halfway between A and M and
$AD$ would be smaller than $MB$. Triangles ADM and ABD are isosceles with the
same base angle at A. Matching equal sides and bases gives $AB/AD=AD/AM$. Thus
$x=MB/AM>0$ satisfies $x^2=x+1$. For existence use $A=(0,0)$, $C=(2,0)$,
$B=(1+\varphi,0)$ and $D=(1/2,\sqrt{\varphi^2-1/4})$. The Betweenness hypothesis
quantifies over a family of questions.

#### 45.2 Proof from four ties alone

Take the four rows in T10. The three lists in each row are distinct. In column
order one can select representatives $(E,D,A)$, $(C,A,B)$, $(E,D,A)$ and
$(D,B,E)$ respectively. Thus the four comparisons satisfy Participation.

Use §26 and denote the point vectors by lower case letters. Put

$$
u=c-a,\qquad v=2b-a-c,\qquad w=d-e,\qquad z=2d-2b.
$$

Write $x,p,y$ for the marks in one row and $\cdot$ for the inner product.
Expanding $\|x-p\|^2=\|y-p\|^2$ shows that a tie says $(x-y)\cdot(x+y-2p)=0$.
Substituting the shares and clearing the nonzero factors gives $F_i=0$, where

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

#### Strategy for the two lower bounds

If a record forces the golden ratio, two squared distances must have ratio
$\varphi^2=1+\varphi$ in every drawing. This number is irrational. To rule out
such a record below either bound, it suffices to find one rational Gram matrix
satisfying the record. Since all shares are dyadic, the matrix makes every
squared distance rational, even if the coordinates are irrational.

1. **Keep the ties exact (§45.3).** The ties give linear equations with rational
   coefficients. A small error in a matrix entry can break a tie, so we
   approximate only within the solution space of those equations. The strict
   inequalities survive sufficiently small changes. The remaining difficulty is
   keeping the matrix positive semidefinite.
2. **Use the bound on ties (§45.4).** With at most three independent tie
   equations, either we can approximate directly or we can remove a coordinate
   after a rational change of basis. Each removal makes the matrix smaller,
   however many labels we started with.
3. **Use the bound on labels (§45.5).** With at most four labels, placing one at
   the origin leaves a matrix of size at most three. A symmetric three-by-three
   matrix has only six independent entries. If more than three independent tie
   equations constrain them, at most two free parameters remain.

#### 45.3 Proof of the rational reduction

A positive definite matrix stays positive definite under sufficiently small
symmetric perturbations. A singular positive semidefinite matrix can acquire a
negative eigenvalue. When every feasible matrix is singular, we will look for a
nonzero rational vector that every feasible matrix sends to zero. This would let
us remove one coordinate before approximating.

The empty set of labels needs no proof. Otherwise translate one label to zero.
The unknown Gram matrix $G$ acts on the remaining $n-1$ formal coordinates. For
a tie $X\sim_P Y$ form the two lists $f=X-Y$ and $g=X+Y-2P$, omitting the origin
coordinate. Both factors are rational. The difference of squared distances is
$f^{\mathsf T}Gg$. To write this as an inner product of symmetric matrices, use
$\langle G,S\rangle=\operatorname{tr}(GS)$, where the trace is the sum of the
diagonal entries. The tie becomes

$$
 \operatorname{tr}(GS)=0,\qquad S=(fg^{\mathsf T}+gf^{\mathsf T})/2.
$$

Let $L$ be the span of these **tie matrices** $S$. Thus $L^\perp$ consists of
exactly the symmetric matrices satisfying the ties. All the other requirements,
including distinctness of labels, are strict inequalities. We can also keep any
specified denominator positive.

**When a positive definite solution to the ties exists.** If $L^\perp$ contains
a positive definite matrix, mix a sufficiently small positive fraction of it
into a feasible $G$. Finitely many strict inequalities persist. Approximate
within $L^\perp$ using a rational basis. Positive definiteness and the strict
inequalities persist, giving a rational witness.

**Reducing the number of coordinates.** If all feasible matrices kill a common
nonzero rational vector, let the columns of $R$ be a rational basis for its
orthogonal complement and write $G=R G' R^{\mathsf T}$. The new factors are
$R^{\mathsf T}f,R^{\mathsf T}g$. This reduces the size by one, preserves the
form of the problem and lifts rational witnesses to rational witnesses. Size
zero is immediate.

**Finding a common kernel.** Whenever no positive definite matrix lies in
$L^\perp$, there is a nonzero positive semidefinite $Z$ in $L$. Indeed, if $L$
misses the compact convex set of positive semidefinite matrices of trace one,
take a closest member $T$ and set $Y=T-\operatorname{proj}_L T$. Moving from $T$
toward any other member $H$ cannot decrease squared distance to $L$ to first
order. Thus $\langle Y,H\rangle\ge\|Y\|^2>0$. Taking $H=hh^{\mathsf T}$ for each
unit vector $h$ makes $Y$ positive definite in $L^\perp$, a contradiction. Every
feasible $G$ kills the range of $Z$, since $\operatorname{tr}(GZ)=0$ and both
matrices are positive semidefinite. The range need not have an evident rational
basis. To reduce the problem we need only one nonzero rational vector in the
common kernel of the feasible matrices.

#### 45.4 Proof that three ties cannot suffice

**Bounding the relevant dimension.** At most three ties give $\dim L\le3$. We
prove the bound under this dimension hypothesis. If the positive definite case
of §45.3 applies, we are done. Otherwise choose a basis from the ties and keep
just the $k$ terms with nonzero coefficients in an expansion of $Z$ from §45.3.
Call these $k$ tie matrices **active**. Let $F$ be the span of their rational
factors. Its dimension $d$ is at most $k$. To see this, write each active term
as a difference of two outer squares using

$$
 \frac{fg^{\mathsf T}+gf^{\mathsf T}}{2}
 =\frac{(f+g)(f+g)^{\mathsf T}-(f-g)(f-g)^{\mathsf T}}{4}.
$$

Absorb the absolute value of the coefficient into the squares and exchange them
if the coefficient is negative. Call the vectors in the added squares the
positive factors, and those in the subtracted squares the negative factors.
Together these vectors still span $F$. Any vector perpendicular to all the
positive factors is perpendicular to the negative ones by positivity of $Z$. The
positive factors therefore span $F$.

**Rank at least $d-1$.** If $Z$ has rank $d$, its range is $F$ and we can
reduce. At rank $d-1$, every feasible form restricted to $F$ is supported on the
same line, $F\cap\ker Z$. If the restrictions all vanish we can again reduce.
Otherwise one restriction is $hh^{\mathsf T}$ for a nonzero $h$ on that line.
Each active tie has a factor perpendicular to $h$. Select one such factor per
tie. Any vector in $F$ perpendicular to the selected factors annihilates the
quadratic form of $Z$, hence belongs to its kernel. The selected rational
equations therefore define this very line. Its perpendicular in $F$ contains a
nonzero rational vector killed by every feasible form.

**Rank one in dimension three.** The preceding cases remove a coordinate
whenever the rank is $d$ or $d-1$. Since $1\le\operatorname{rank}Z\le d\le3$,
only $d=3$ and $Z=xx^{\mathsf T}$ of rank one remain. If $x$ lies on a rational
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
rank is at most two. The space $Ly=\{Sy:S\in L\}$ is then spanned by at most two
rational vectors but contains $Zy$, a nonzero multiple of $x$. This contradicts
the assumed dimension. Repeating the reduction proves rational feasibility.

#### 45.5 Proof that four labels cannot suffice

With at most four labels the matrix size is at most three. For $\dim L\le3$
apply §45.4. Otherwise the size is three and $\dim L^\perp=6-\dim L\le2$. By
§45.3 we can assume there is no positive definite solution. We now consider the
dimension of the solution space and the rank of a feasible matrix. A
one-dimensional rational solution space allows rational approximation by
positive rescaling. For a rank-one witness $hh^{\mathsf T}$, choose one factor
perpendicular to $h$ per tie as above and approximate $h$ within their rational
common perpendicular. Rank zero is already rational.

**The remaining case.** It remains to handle a rank-two witness in a
two-dimensional solution space with no positive definite member. Up to positive
scaling the witness is $U+\lambda V$ for a rational basis $U,V$, choosing signs
and order as needed. We can vary the parameter slightly while preserving all the
ties and strict inequalities. Two eigenvalues stay positive nearby, so the sign
of the determinant tells us whether the third is nonnegative. If $\det(U+xV)$
vanishes identically, nearby rational parameters work. Otherwise $\lambda$ is a
multiple root, since a simple root would give a positive determinant on one side
and therefore a positive definite member. A nonzero rational polynomial of
degree at most three cannot have a repeated irrational root. The minimal
polynomial of such a root would divide it twice. Thus $\lambda$ is rational.

Below either bound we have a rational Gram matrix. Together with §45.2 this
proves both minima.

## Lean proof index

The main results belong to the `ReasonSpace.Paper` namespace. Lean proves some
intermediate results in a different order.

**The theorem (§10).** In `euclideanRepresentation`, the inputs are a finite
type of labels and an answer relation on finite descriptions. The theorem says
that `Rules` holds for this relation exactly when one Euclidean drawing gives
every answer. To read a description in the drawing, start with the marks of its
labels and take the midpoint at each branch.

**Questions and laws (§§3–9).** `Permitted` checks Participation by looking at
the labels that occur in the descriptions. The rule `regroup` lets us replace
any description by another name for the same participant. The two orders of the
alternatives give the two truth values of §4. The domain and totality rules
specify when there is an answer. The remaining six rules are the laws of §9.

**Encoding (§§8, 13).** For the proof we translate descriptions into lists of
shares. In this language `Ask` checks Participation and `Laws` states the rules
on answers. Regrouping needs no separate clause here because equivalent
descriptions have identical lists. Lean proves that translating in either
direction and back preserves every answer.

**Local comparisons (§§14–19).**
[`Laws.Sign`](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Comparison/LocalSign.lean#L27)
expresses $F_P(z,u)\ge0$. When both arguments are nonzero it uses two
independent reductions by powers of two and one permissible comparison. Either
zero argument gives the weak sign directly. Reversing the second argument gives
the opposite weak sign. The reductions suffice because the invariance proof in
§16 allows any sufficiently small admissible scales. Lean proves invariance for
these reductions first and treats integer multiples using addition of signs.

**Measurement (§§20–22).** Here we first obtain a common order and then measure
it. Lean removes the null changes at each full list $P$ and defines `Base.size`
there using the supremum of ratios $a/b$ of natural numbers with $b>0$ and
$L_P(ae)\le L_P(bv)$. For a non-null unit $e$, this gives the same supremum as
in §22. Clearing denominators gives the dyadic tests, and every positive
rational passing the test can be approximated from below by dyadics that pass
it. With $e=Q-P$ non-null, `Base.ratio` proves equality of the two measures by
comparing dyadic multiples of $v$ with $e$. For non-null $v$ this measures
$1/b_P(v)$ in the notation of §21. `Base.common_sign` gives the common sign.

**Recovery (§§23–26).** The text recovers answers from $N$ before forming the
inner product space. Lean constructs coordinates first. `Base.Encodes` says that
distances in these coordinates reproduce the ranking of changes.
`Base.Encodes.recover` then proves that the distances give the original answers
even for lists with zero entries. In both arguments Separation gives injectivity
on the individual labels.

**Consequences.** For results about lengths and dimensions,
[the model](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L33)
chooses a witness to T1 for the given complete system. The proof of
[normalization](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L124)
justifies moving the origin and choosing a unit. T3 compares this witness with
every other drawing of the same answers.

**Finite instructions (§§34–36 and 41).** The search in `FiniteSearch.choose`
takes an operation, its two labels and an enumeration of the current labels. It
skips the endpoints. For each remaining candidate, `Tree.run` receives the two
tie answers of the midpoint test. The third and fraction searches use their
respective questions from §§36–36.1. All tests concern current labels. A failed
scan leads to a request whose decisions hold at the new stage.

The ruler and grid programs use integer parameters to build finite recipes. For
example, appending a binary digit specifies which reflection to perform. The
proof evaluates a recipe in a drawing to establish where the resulting label
lies. The scan has no access to this evaluation. The precision result proves
that suitable finite instructions exist for each real target and positive
tolerance. It gives the Observer no operation on arbitrary real inputs.

**Frames.** For T6, `Cross` records $M(A,B,C)$ and the two ties $BD=BA$ and
$DA=DC$. The square theorem compares the two prescriptions for $R$ directly as
decisions. For T7, `Frame` records the midpoint and equal-radius decisions and
one bisector tie for each pair of rulers. Orthogonality follows from these
decisions. In both cases the result applies to every completion containing the
stated decisions.

For T10, Lean checks that the four specified ties force the vector identities
and both distance ratios in §45.2, and that the coordinates given there satisfy
the four ties. The argument from Betweenness and the lower bounds are given here
in the text.

[Build and verification instructions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md)
include the correspondence between the mathematical proof and the Lean proof.

| Formalization        | Lean declarations                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| §§1–9                | [Descriptions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Language/Descriptions.lean#L6), [Regrouping rules](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Language/Descriptions.lean#L29), [Participation](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Language/Comparisons.lean#L17), [distinguishability](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Language/Comparisons.lean#L34), [rules on descriptions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Language/Comparisons.lean#L38)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| T1, §10              | [Euclidean Representation Theorem](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Theorem.lean#L51), [drawing](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Theorem.lean#L12), [forward theorem](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Theorem.lean#L34), [converse theorem](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Theorem.lean#L43)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| §§3, 8, 13           | [Finite formation](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Formation.lean#L17), [identity by contributions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Regrouping.lean#L35), [legal descriptions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Regrouping.lean#L54), [permission on lists](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Encoding.lean#L27), [a full list permits a question](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Questions.lean#L89)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| §§8–9                | [laws on lists](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Questions.lean#L139), [encoding](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Encoding.lean#L84), [decoding](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Encoding.lean#L146), [round trip on descriptions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Encoding.lean#L185), [round trip on lists](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Encoding.lean#L171)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| T1, §§13–27          | [Common sign at all full bases (§21)](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Measurement/CommonOrder.lean#L104), [unique extension (Lemma 24)](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/InnerProduct/Extension.lean#L124), [representation on lists](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/ByShares.lean#L27), [construction of the converse](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Drawing.lean#L110)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| T2, §14 and Part III | [Interchangeable ties](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Certificates.lean#L16), [most similar](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Certificates.lean#L24), [preservation](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Comparisons.lean#L119)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| T3, §28              | [Lengths and triangle inequality](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L64), [disjoint pairs](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L74), [ratios and isometry](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L81), [intrinsic dimension](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L174), [Figure 4 cycle](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Certificates.lean#L50)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| T3, §28.1            | [Answers as subjects](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Distinguishability.lean#L24), [substitution as alternatives](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Distinguishability.lean#L47)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| T3, §29              | [Finite records](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Records.lean#L29), [matrix certificate](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Certificates.lean#L88), [forced answers](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Orders.lean#L112)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| T3, §29.1            | [Rational checker](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L53), [Participation check](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L73), [exact squared distances](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L93), [witness criterion](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L131), [consistency on acceptance](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/RationalWitness.lean#L141)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| T4, §30              | [Weak orders and rank](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Orders.lean#L18), [equidistance](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Orders.lean#L74)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| T4, §31              | [Diamond distances](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Illustrations.lean#L32), [same ordering](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Diamond.lean#L93), [dimensions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Diamond.lean#L27), [different answers](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Diamond.lean#L68)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| T5, §§32–33          | [Strict betweenness](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L100), [midpoint questions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L94), [midpoint definition](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Lines.lean#L13), [common line](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L108), [collinear labels](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Lines.lean#L38), [unique midpoint](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Lines.lean#L25), [indistinguishable marks](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Model.lean#L115), [either tie alone](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Illustrations.lean#L41)                                                                                                                                                                                             |
| T3, T5, §33.2        | [Equal lengths](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/CommonNotions.lean#L9), [Joining and removing equal lengths](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/CommonNotions.lean#L15), [Coincident ends](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/CommonNotions.lean#L25), [Whole and part](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/CommonNotions.lean#L32)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| T1, T3, §33.3        | [Magnitude from vertices](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L24), [Existence and uniqueness of magnitude](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L40), [Simplex volume](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L61)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| T3, §33.4            | [Common magnitude](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L75), [Addition](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L79), [Subtraction](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L86), [Superposition](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L93), [Positive remainder](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L98), [Compact parts](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L129)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| T3, §33.4            | [Omitting a point](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L106), [Area of a segment](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Magnitudes.lean#L119)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| T5, §35              | [Bisection and extension](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Steps.lean#L94), [ruler](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L188), [finite recipes](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Steps.lean#L193), [search bound](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/FiniteSearch.lean#L91), [permissible questions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/FiniteSearch.lean#L103), [reuse or creation](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/FiniteSearch.lean#L211), [independence of the scan order](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Steps.lean#L121)                                                                                                                                                                                                                                                                                                    |
| T5, §§34–35          | [Question bound](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Recipes.lean#L88), [reachable targets](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L11), [certified histories](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Recipes.lean#L166), [Collection program](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L127), [addition cost](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L23), [binary bound](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L37), [signed ruler bound](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L57), [ruler program](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L140)                                                                                                                                                       |
| T5, §36              | [Exact thirds by all three tests](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Steps.lean#L161), [reuse or creation of a third](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Steps.lean#L185), [third questions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Thirds.lean#L9), [finite third search](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Thirds.lean#L36), [exact dyadic range](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Dyadic.lean#L21), [bisection limit](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Dyadic.lean#L34)                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| T5, §36.1            | [Balanced description](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Shares.lean#L199), [leaf counts](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Shares.lean#L207), [fraction question](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Fractions.lean#L144), [legality](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Fractions.lean#L158), [one-tie equivalence](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Fractions.lean#L201), [unique reuse or creation](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Fractions.lean#L226), [candidate count](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Candidates.lean#L14), [fraction search](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Fractions.lean#L250), [search correctness](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Fractions.lean#L257) |
| T6, §37              | [Decisions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Cross.lean#L69), [creation of D](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Steps.lean#L197), [perpendicularity](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Cross.lean#L29), [squared distances](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Cross.lean#L146), [Pythagoras](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Cross.lean#L162), [plane](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Cross.lean#L37), [fifth point](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Frames.lean#L39)                                                                                                                                                                                                                                                                                                                                                                                               |
| T6, §38              | [Square equivalence](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Cross.lean#L102), [fourth corner](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Cross.lean#L117), [existence and uniqueness](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Steps.lean#L205), [square program](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L147), [remaining distances](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Cross.lean#L126)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| T6, §§39–40          | [Flatness](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Cross.lean#L140), [Roundness](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Square.lean#L81), [cosine-rule algebra](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Illustrations.lean#L54), [fourth-power example](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/Illustrations.lean#L62)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| T7, §41              | [Frame decisions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Frames.lean#L26), [orthonormality](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Frames.lean#L62), [exact grid](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L206), [grid distances](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Frames.lean#L124), [prescribed precision](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L194)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| T7, §41              | [Grid program](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L158), [uniform precision](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L171)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| T7, §42              | [Orientation](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Frames.lean#L105), [sign patterns](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Programs.lean#L217), [increase in rank](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Frames.lean#L90), [new ruler](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Dimensions.lean#L23), [finite ladder](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Dimensions.lean#L55), [starting from a unit](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Dimensions.lean#L68)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| T7, §43              | [Frame rank](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Frames.lean#L84), [Three rulers](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Frames.lean#L132), [three-ruler question](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Frames.lean#L141), [opposite ends](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Grid.lean#L105), [one arm per axis](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Grid.lean#L125)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| T8, §34              | [Unoccupied midpoint](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Creation.lean#L127), [finite continuation](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Creation.lean#L143), [starting with no labels](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Creation.lean#L153), [incompatible request](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Dimensions.lean#L10), [recovering a comparison](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/Steps.lean#L86)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| T9, §44              | [Clause definitions](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Criteria.lean#L23), [equivalence to Laws](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Criteria.lean#L37), [independence theorem](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Theorem.lean#L11), [no drawing](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Criteria.lean#L64), [permissible answers](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Theorem.lean#L32), [domain exception](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Theorem.lean#L48), [minimal label count](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Foundations/Questions.lean#L179)                                                                                                                                                                                                                                                                                                                                                                                                                 |
| T9, §§44.1–44.4      | [Separation tests](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Three.lean#L53), [closed comparisons](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Criteria.lean#L90), [Transitivity](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Skew.lean#L71), [Agreement](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Costs.lean#L21), [Balance](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Costs.lean#L86), [Affinity](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Skew.lean#L93)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| T9, §§44.5–44.7      | [Stability](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Orders.lean#L114), [totality](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Orders.lean#L85), [Separation](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Boundary.lean#L9), [domain convention](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Independence/Boundary.lean#L32)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| T10, §45.2           | [Four golden ratio ties](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/GoldenRatio.lean#L73), [forced vectors](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/GoldenRatio.lean#L105), [distance to the Collection](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/GoldenRatio.lean#L111), [triangle side ratio](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/GoldenRatio.lean#L144), [coordinates satisfying the ties](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Geometry/GoldenRatio.lean#L200)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |

## Relationship to Previous Work

Section numbers in this discussion refer to
[Space From Reason Alone](space_from_reason_alone.md). The Acknowledgements
credit L. Ron Hubbard's [_The Factors_](#ref-hubbard) and
[_The Axioms of Scientology_](#ref-hubbard-axioms) as inspirations for the
project. The mathematical question is which decisions about existing Entities
suffice to determine the geometry of their relationships.

Three points alone admit three Similarity questions. Forming Collections of
those points gives us many more questions while leaving the universe at three
points.

### From Similarity to an Ordering (§§5–9 and 40–41)

[Robb](#ref-robb) developed a geometry of time and space from the relation
_after_. [Pieri](#ref-pieri), p. 345, started with points and a relation
expressing that one point is equidistant from two others.
[Van Benthem and Bezhanishvili](#ref-van-benthem-bezhanishvili), §4.2, discuss a
relation especially close to Similarity. For fixed $P$, they ask whether $X$ is
nearer to $P$ than $Y$ is. Our Observer can ask this question before any
distance function exists. We must even prove that the answers at different
subjects fit one ordering.

[Darling, Grilliette and Logan](#ref-darling) study the distinction between
local rankings and rankings compatible with a metric. In Figure 4 each of three
Entities ranks its two alternatives transitively. Together their rankings
require a strict cycle among the three distances.
[Victor, Aguilar and Waraich](#ref-victor) consider probabilities of choosing
one of two alternatives. After Proposition 2.1 they explain why checking each
triple separately for compatibility with symmetry can miss longer cycles. Our
laws must ensure consistency across all permissible questions, including those
involving Collections.

[Baron and Darling](#ref-baron-darling), Lemma 5.5, show that a finite system of
strict local rankings admits a metric exactly when a common partial order on
pairs extends all the local rankings. Such a partial order on a finite set can
always be extended to a linear order. There may be several extensions. Place
$A,B,C,D$ in that order on a line with successive gaps $1,4,2$, then change the
gaps to $2,4,1$. At each point the ranking of the other three is unchanged, yet
$AB<CD$ in the first drawing and $AB>CD$ in the second. Ask $(A,C)$ about
$(B,C)$ and $(A,D)$. The answer reverses because the distances are $AB/2$ and
$CD/2$ (§28 of this formalization).

[Aiello and van Benthem](#ref-aiello), §§4.1 and 4.3 (Fact 5), discuss how to
express four-point equidistance using comparative nearness in the Euclidean
plane. Once equidistance is available, one can choose a point $E$ with $AE=CD$
and compare $B$ with $E$ at $A$. A finite set of Entities need not contain such
a point.

[Menger](#ref-menger), III, pp. 142–143, describes a qualitative distance
structure in which any two point-pairs can be compared. He then considers
ordered values that admit subtraction. [Euclid](#ref-euclid), Common Notion 3
and Proposition I.3, gives much earlier examples of reasoning about the
remainders of magnitudes. Compare the earlier approach in §11.1. Our proof
orders differences without requiring the Observer to subtract.

The resulting order on pairs of distinct individual Entities corresponds to the
off-diagonal information in an ordinal space in the sense of
[Keller and Petrov](#ref-keller-petrov), Definitions 1.1–1.2. Their definition
also handles the diagonal. Here Participation excludes self-comparisons.

Why must all these comparisons fit together? With formation and Participation
fixed, §§16–21 of this formalization derive a common order on changes in shares.
Sections 22–28 of this formalization show why every drawing must give the same
ordering of pairwise distances, ties included.

To the author's knowledge, this is the first derivation of a uniquely determined
global ordering of all pairwise differences from local similarity judgments
among finitely many Entities and their recursively formed Collections under the
formation and Participation rules of §8 of this formalization, without
presupposing a metric, an ambient geometry, or a global ordering of differences.

### How much geometry can ordinal data determine? (§§10–11 and 37)

[Shepard](#ref-shepard) and [Kruskal](#ref-kruskal) developed methods of
multidimensional scaling for data in which relative proximity is informative
even when the distance scale is unknown.
[Tversky and Krantz](#ref-tversky-krantz) give conditions for representing
dissimilarity judgments on stimuli with specified dimensions.
[D'Agostino and Dardanoni](#ref-dagostino-dardanoni), Theorem 1, give five
properties characterizing distance measures on $D^n$ as $n$ varies. They
consider $D=[0,a]$ with $a\ge 1$, the nonnegative reals and the real line. The
measure is $H(\sum_i(x_i-y_i)^2)$ for a single continuous, strictly increasing
function $H$ with $H(0)=0$. There the coordinates and a numerical measure are
given in advance. [Tabaghi and coauthors](#ref-tabaghi) study what patterns of
ordinal comparisons imply about the dimension and curvature of a space used to
realize them. In our problem the dimensions themselves have to be recovered.

Two results help distinguish the questions in §11.

- [Schoenberg](#ref-schoenberg), Theorem 1, pp. 724–725, gives a criterion for
  realizing prescribed numerical distances by Euclidean points. In the version
  with a chosen origin, the associated Gram matrix must be positive
  semidefinite. Its rank gives the dimension of the affine span. Compare
  [Menger](#ref-menger-euclidean) and the historical account by
  [Liberti and Lavor](#ref-liberti-lavor).
- [Almendra-Hernández and Martínez-Sandoval](#ref-almendra-martinez),
  Proposition 8, address the case in which only the ordering, including ties, is
  prescribed. Their construction perturbs the distances of a regular simplex
  while keeping the Gram matrix positive definite. It realizes the prescribed
  order on $n$ points in full dimension $n-1$.

Thus even the ordering of distances on a straight ruler admits a realization in
full dimension. The drawings in Figure 9 agree on the individual pairs.
Comparing the Collections of opposite vertices distinguishes them.

There are also uniqueness theorems for sufficiently rich ordinal data.
[Kleindessner and von Luxburg](#ref-kleindessner), Theorem 3, consider
comparisons on a dense subset of a Euclidean domain. [Le Gouic](#ref-le-gouic),
Theorem 2, recovers scale up to a constant from full distance comparisons under
a surjection between complete geodesic spaces. In §37 we have finitely many
Entities but allow every finite nesting of their Collections. A finite sample of
answers can still admit many drawings.

[Arias-Castro](#ref-arias-castro), Theorem 1, shows that on a dense subset of a
bounded, connected open set in Euclidean space, even local preservation of
relative nearness forces an injective map into the same Euclidean dimension to
agree with a similarity. In a drawing from T1, repeated pairing gives a dense
set in the convex hull of the original marks, since it realizes all convex
combinations with dyadic coefficients. This helps explain the information
available for uniqueness in T3. The forward direction of T1 addresses the prior
question of whether any drawing realizes the answers at all.

[Arias-Castro, Berenfeld and Kane](#ref-arias-berenfeld-kane), Theorem 3.2, show
that on a Euclidean set with nonempty interior, an injective weakly isotonic map
into the same Euclidean dimension is a similarity. Thus comparisons with a
shared endpoint can already determine the order of disjoint distances in that
setting. Here the original Entities can form a finite set with empty interior,
and the proof must establish Euclidean realizability.

#### Schoenberg's criterion in terms of Collections

Suppose we are given positive distances $d_{ij}=d_{ji}$ between distinct labels
in a finite set of at least two labels. For two lists of contributions $P,Q$,
write

$$
 W(P,Q)=\sum_{i\ne j}P_iQ_jd_{ij}^2.
$$

This is the weighted mean squared distance between the two groups, counting
ordered pairs. Equal labels contribute nothing. The sums belong to the proof.
The Observer never compares an Entity to itself.

The distances admit a Euclidean drawing exactly when every pair of finite
Collections satisfies

$$
 W(P,Q)\ \ge\ \tfrac12 W(P,P)+\tfrac12 W(Q,Q).
$$

In a Euclidean drawing the difference between the two sides is precisely the
squared distance between the marks for $P$ and $Q$. Thus equality means that the
marks coincide, even if the contributions differ. See
[Kelleher and coauthors](#ref-kelleher), Lemma 5.1 and Theorem 5.2.

For the converse, let $S$ have entries $d_{ij}^2$ off the diagonal and zeros on
it. The difference above is $-\tfrac12(P-Q)^{\mathsf T}S(P-Q)$. By §13 of this
formalization, the lists of finite Collections are dense among nonnegative real
lists of sum one, since we can approximate any shares by positive dyadic shares.
Continuity extends the inequality to all such real lists. Every nonzero list $v$
of sum zero is a positive multiple of a difference $P-Q$ of this kind, by
normalizing its positive and negative parts separately. Hence
$-\tfrac12 v^{\mathsf T}Sv\ge0$ on that subspace. Fix an origin label $o$. In
the basis $e_i-e_o$ for $i\ne o$ this form has exactly the Gram matrix of
[Schoenberg's Theorem 1](#ref-schoenberg). Here the distances are given. In §29
of this formalization we seek a Gram matrix that fits the given Similarity
answers.

### Three ways to discuss dimension (§§11.1–11.2 and 21)

The three tests in §11.1 address different questions.

1. **Equidistant points.** In Euclidean dimension $d$, a regular simplex has
   $d+1$ vertices. Its pairwise distances require dimension at least $d$. This
   gives a lower bound from a simplex already present. A finite configuration
   need not contain a regular simplex spanning its dimension. The two drawings
   in Figure 9 have the same largest equidistant subsets. See the
   distance-matrix discussion above.
2. **Reflection.** The upper dimension axiom in
   [Tarski's plane geometry](#ref-tarski-givant) (p. 182, Ax. 9($n$) with $n=2$)
   says that if three points are each equidistant from the same two distinct
   points, the three are collinear. In the plane, fixing the distances to two
   distinct centers permits at most two locations, interchanged by reflection
   when distinct. An upper dimension axiom can restrict existing points. Failure
   to find a third location among those points alone cannot establish such a
   bound.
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
$((A,C),(B,D))$. Averaging a list with itself returns that list. In Collection
syntax we omit the redundant pairing. This neither duplicates an Entity nor asks
it to compare itself.

[Ježek and Kepka](#ref-jezek-kepka), Theorems 2.14–2.15, describe the free
algebra for these laws. [Mardare, Panangaden and Plotkin](#ref-mardare), p. 15,
give the formulation using finitely supported probability distributions with
dyadic weights. These are precisely the lists of total contributions in §31. The
distribution terminology refers only to the values of the entries. The Observer
conducts no random experiment.

These laws settle the **identity of a Collection**. Can distinct Collections
give identical answers? In the square of §16.1 the pairs of opposite corners
have disjoint supports, yet their marks coincide. The algebra of contributions
alone supplies no notion of nearness and cannot establish this coincidence.

What if a metric is already available? [Capraro and Fritz](#ref-capraro-fritz),
Theorem 9, start with a complete metric space and operations for all finite
probability weights satisfying their convexity axioms. They obtain an affine
isometry onto a closed convex subset of a Banach space. Here we start with equal
contributions from each member of a pair and qualitative comparisons. We must
determine which lists have the same mark, obtain a metric on the resulting
classes and show that it comes from an inner product.

### Agreement, Betweenness and the first straight line (§§12, 29–30, 38 and 44)

The committee example has a precise counterpart in the literature on
intermediate preferences. [Demange](#ref-demange), §2.1, following
[Kemeny and Snell](#ref-kemeny-snell), describes when one ordering is between
two others. A weak preference common to both must be preserved, strictly if
either preference is strict. Agreement takes the Collection of the two
respondents as the third respondent. The rule applies whenever Participation
permits all three questions.

[Gilboa and Schmeidler](#ref-gilboa-schmeidler), §2, use a rule of the same form
for rankings of eventualities by memories of past cases. Their Combination axiom
preserves a weak preference shared by two disjoint memories when the memories
are united, strictly if either is strict. Their Richness assumption supplies
infinitely many equivalent copies of each case. Under that assumption,
Combination together with Order, the Archimedean axiom and Diversity yields a
representation that adds numbers over the cases in a memory. A memory has the
role of our subject. Diversity requires some memory to produce each strict
ordering of any four eventualities, and hence of any three among them. That
fails here, since a Collection is never the least similar of itself and its two
members. Their Archimedean axiom uses disjoint equivalent copies of a memory,
while Stability moves an alternative. They assume no relation between cases and
eventualities. Here the same participants serve as subjects and alternatives.
Balance and Affinity relate the two roles.

[Azrieli](#ref-azrieli), Theorem 1, characterizes rankings of candidates by
voters at every location $y$ in a given $\mathbb{R}^d$, $d\ge 2$. Under axioms
(A1)–(A4), candidates have positions $x_i$ and scores $v_i$ with the pairs
$(x_i,v_i)$ in general position. Voters rank candidates by $v_i-\|x_i-y\|^2$.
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

[Eguia](#ref-eguia), Theorem 4 of the 2008 manuscript, derives a common spatial
representation from preferences over lotteries. Under his conditions each agent
ranks alternatives by a weighted squared distance from an ideal point. The
weights are positive and common to the agents, so rescaling each coordinate by
the square root of its weight gives ordinary squared Euclidean distance. The
ordered attributes specify the axes in advance. In our system a mixture can
itself be a subject, and the answers determine how many dimensions are needed.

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
role of Linear Consistency in §48.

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
on a convex domain. In §§15–25 of this formalization we must obtain a numerical
measure from the permitted comparisons themselves and justify extending it from
dyadic combinations to real vectors.

### Stability, measurement and Roundness (§§33–35 and 42–43)

[Euclid](#ref-euclid), Book V, Definitions 4–5, compares magnitudes and ratios
by taking multiples. [Hölder](#ref-holder) gives an axiomatic account of
numerical measurement. As [Błaszczyk and Fila](#ref-blaszczyk-fila), §6.4,
explain, Hölder deduces the Archimedean property from axioms that include a
condition on Dedekind cuts. The connection here is the need to exclude a
positive change so small that no finite multiple can exceed a chosen unit.
Stability concerns a single strict preference and a succession of finite
Collections. We derive the comparison of multiples without giving the Observer
an operation for adding lengths.

Even with a norm, we must still recover an inner product. The condition
$\|x+y\|=\|x-y\|$ is called isosceles orthogonality. [James](#ref-james)
characterizes inner product norms by the homogeneity of this relation. See also
[Hao and Wu](#ref-hao-wu), §1. [Lorch](#ref-lorch), §II, implication $I_1$,
shows that it suffices to preserve the equality when $y$ is multiplied by a
single fixed real factor other than $0$ or $\pm1$. See [Tanaka](#ref-tanaka),
Theorem 2, for a proof. The remark in §24 of this formalization derives the
factor $2$ from pairing a subject with a Collection that ties the alternatives.

[Panda and Kapoor](#ref-panda-kapoor), Corollary 1.3, and
[Bankston and McCluskey](#ref-bankston-mccluskey), Corollary 5.2, give closely
related characterizations by convexity of equidistance sets in normed spaces. In
Figure F8 two points lie on one bisector, but their arithmetic midpoint lies off
it.

Those characterizations start with a normed vector space. Agreement constrains
only permissible answers. We must derive a norm and extend the dyadic
comparisons to real vectors. At the last step, the
[Jordan–von Neumann theorem](#ref-jordan-von-neumann) identifies the
parallelogram identity as the condition for a norm to come from an inner
product. The [mathlib formalization](#ref-mathlib) supplies the construction of
this inner product once the identity has been proved.

The word _Roundness_ in §43 names a bisector property. The metric invariants
called roundness and generalized roundness in [Faver and coauthors](#ref-faver)
have different definitions. Likewise the midpoint scaling called _Flatness_
holds in every normed vector space. The spherical and hyperbolic examples in §39
are instances of the respective cosine rules given in [Calegari](#ref-calegari),
§1.2.3.

### Finite constructions, the ruler and the grid (§§8, 12–17, 20 and Appendix A)

[Suppes](#ref-suppes-finitism), §§2–5, gives a particularly close precedent for
the Observer's rule about existing points. Each step of a finite construction
refers to initial or previously constructed points. His
[constructive affine geometry](#ref-suppes-affine) takes bisection, doubling and
linearity as primitive. Here the same two Similarity decisions serve for either
construction, depending on which of the three points we create.
[Beeson](#ref-beeson) relates constructive axioms to ruler and compass
constructions. [Burke](#ref-burke) develops a quantifier-free first-order system
for constructive geometry. Their logical restrictions differ from the
restriction on which Entities the Observer can use.

[Euclid](#ref-euclid), I.10, treats bisection. The proportionality theorem VI.2
describes the geometry of the grid construction, and VI.9 explicitly constructs
a third using an auxiliary direction. Compare also [Suppes](#ref-suppes-affine),
Figure 11. Appendix A keeps the original unit and works on a single line. The
Observer can specify both ties involving $(T,B)$ on creation of $T$.

[Veblen and Bussey](#ref-veblen-bussey), §5, p. 248, give the harmonic
construction whose affine coordinate recurrence is $a_{k+1}=2a_k-a_{k-1}$. Over
a field of odd prime characteristic $p$, the sequence starting from $0,1$
returns to $0$ after $p$ steps. In characteristic two, division by two is
unavailable. Our ruler uses the same recurrence in its real representation.
Every finite sequence of positive unit steps reaches distinct positions without
presupposing an infinite line of points.

[Van Bendegem](#ref-van-bendegem) surveys several meanings of finitism in
geometry, including fixed discrete grids and finite-field models.
[Fritz](#ref-fritz) analyzes the large-scale geometry of periodic graphs. Our
grid specifies positions. Its edges impose no obligation to count distance in
grid steps. The unit square's diagonal already has length $\sqrt{2}$ at the
finite stage of §16. The Observer's restriction to finite constructions permits
ordinary real analysis in the representation proof.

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
  [Theoretical Foundations of Ordinal Multidimensional Scaling, Including Internal Unfolding and External Unfolding](https://arxiv.org/abs/2310.00211v3).
  arXiv:2310.00211v3, 2025, Theorem 3.2.
- <a id="ref-azrieli"></a>Azrieli, Yaron.
  [An Axiomatic Foundation for Multidimensional Spatial Models of Elections with a Valence Dimension](https://mpra.ub.uni-muenchen.de/17614/2/MPRA_paper_17614.pdf).
  MPRA Paper 17614, 2009, Theorem 1 and Proposition 1.
- <a id="ref-bankston-mccluskey"></a>Bankston, Paul, and Aisling McCluskey.
  [On Betweenness and Equidistance in Metric Spaces](https://doi.org/10.68381/jca30021).
  _Journal of Convex Analysis_ 30 (2023), 371–400.
- <a id="ref-baron-darling"></a>Baron, Jacob D., and R. W. R. Darling.
  [K-Nearest Neighbor Approximation via the Friend-of-a-Friend Principle](https://arxiv.org/abs/1908.07645v4).
  arXiv:1908.07645v4, 2020, Lemma 5.5.
- <a id="ref-beeson"></a>Beeson, Michael.
  [A Constructive Version of Tarski's Geometry](https://doi.org/10.1016/j.apal.2015.07.006).
  _Annals of Pure and Applied Logic_ 166 (2015), 1199–1273.
- <a id="ref-blaszczyk-fila"></a>Błaszczyk, Piotr, and Marlena Fila.
  [Cantor on Infinitesimals. Historical and Modern Perspective](https://doi.org/10.18778/0138-0680.2020.09).
  _Bulletin of the Section of Logic_ 49 (2020), 149–179.
- <a id="ref-burke"></a>Burke, John.
  [A Finite, Feasible, Quantifier-Free Foundation for Constructive Geometry](https://arxiv.org/abs/2009.06786).
  arXiv:2009.06786, 2020.
- <a id="ref-calegari"></a>Calegari, Danny.
  [Hyperbolic Geometry](https://math.uchicago.edu/~dannyc/books/3manifolds/3_manifolds_chapter_2.pdf).
  University of Chicago notes on 3-manifolds, Chapter 2, §1.2.3, equations
  (1.9)–(1.10).
- <a id="ref-capraro-fritz"></a>Capraro, Valerio, and Tobias Fritz.
  [On the axiomatization of convex subsets of Banach spaces](https://doi.org/10.1090/S0002-9939-2013-11465-6).
  _Proceedings of the American Mathematical Society_ 141 (2013), 2127–2135.
  [Author version](https://arxiv.org/abs/1105.1270), Theorem 9.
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
- <a id="ref-eguia"></a>Eguia, Jon X.
  [Foundations of Spatial Preferences](https://haas.berkeley.edu/wp-content/uploads/archive/eguia_fsp.pdf).
  Manuscript of December 4, 2008, Theorem 4.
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
  [The Axioms of Scientology](https://www.scientologyreligion.org/background-and-beliefs/the-axioms-of-scientology.html). 1954.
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
- <a id="ref-kelleher"></a>Kelleher, Casey, Daniel Miller, Trenton Osborn, and
  Anthony Weston.
  [Polygonal Equalities and Virtual Degeneracy in $L_p$-Spaces](https://doi.org/10.1016/j.jmaa.2014.01.063).
  _Journal of Mathematical Analysis and Applications_ 415 (2014), 247–268.
  Numbering from [arXiv:1203.5837v6](https://arxiv.org/abs/1203.5837v6).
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
- <a id="ref-lorch"></a>Lorch, E. R.
  [On Certain Implications Which Characterize Hilbert Space](https://doi.org/10.2307/1969042).
  _Annals of Mathematics_ 49 (1948), 523–532.
- <a id="ref-mathlib"></a>Macbeth, Heather.
  [Inner product space derived from a norm](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Analysis/InnerProductSpace/OfNorm.lean).
  Lean mathlib, module `Mathlib.Analysis.InnerProductSpace.OfNorm`, construction
  `InnerProductSpace.ofNorm`.
- <a id="ref-mardare"></a>Mardare, Radu, Prakash Panangaden, and Gordon D.
  Plotkin.
  [Free Complete Wasserstein Algebras](https://lmcs.episciences.org/4826).
  _Logical Methods in Computer Science_ 14, no. 3 (2018), article 19.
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
  [Bregman Voronoi Diagrams: Properties, Algorithms and Applications](https://arxiv.org/abs/0709.2196v1).
  arXiv:0709.2196v1, 2007, Lemma 2.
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
- <a id="ref-tanaka"></a>Tanaka, Ryotaro.
  [Certain Characterizations of Inner Product Spaces](https://www.kurims.kyoto-u.ac.jp/~kyodo/kokyuroku/contents/pdf/1841-13.pdf).
  _RIMS Kôkyûroku_ 1841 (2013), 99–104.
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
- <a id="ref-victor"></a>Victor, Jonathan D., Guillermo Aguilar, and Suniyya A.
  Waraich.
  [Ordinal Characterization of Similarity Judgments](https://doi.org/10.46298/mna.12457).
  _Mathematical Neuroscience and Applications_ 5 (2025), article 1, 1–64.
- <a id="ref-mathlib-volume"></a>Wang, Weiyi.
  [Volume measure for Euclidean geometry](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Geometry/Euclidean/Volume/Measure.lean)
  and
  [Connect the algebraic definition and measure theory for the volume of a simplex](https://github.com/leanprover-community/mathlib4/blob/fc4f59e577feb1a4956671bc04ac18aaaf8cd842/Mathlib/Geometry/Euclidean/Volume/MeasureSimplex.lean).
  Lean mathlib, version 4.36.0 (2026).
- <a id="ref-zaslavsky"></a>Zaslavsky, Thomas.
  [Perpendicular Dissections of Space](https://arxiv.org/abs/1001.4435).
  _Discrete & Computational Geometry_ 27 (2002), 303–351.
- <a id="ref-ziegler"></a>Ziegler, Günter M., Laura Anderson, and Kolja Knauer.
  [Oriented Matroids Today](https://doi.org/10.37236/25). _Electronic Journal of
  Combinatorics_, Dynamic Survey 4, fourth version, 2024.
