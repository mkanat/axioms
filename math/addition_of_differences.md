# Adding Differences Before Measuring Them

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 21, 2026_

## Abstract

Suppose two sticks have equal handles. Which stick is longer? We can answer by
comparing just the parts beyond the handles. We derive this rule from the laws
of Similarity in [Space From Reason Alone](../space/space_from_reason_alone.md).
It gives both addition of equals and cancellation for differences between
existing individuals. The proof compares Collections made from the ends of each
stick. It uses no Euclidean representation, unit of length or numerical measure
of difference.

## 1. What would make a sum well defined?

Say that $B$ is between $A$ and $C$. We would like to write

$$
                         AB + BC = AC.
$$

Here $AB$ names the degree of difference between $A$ and $B$. Suppose we find
the same two differences elsewhere, with $E$ between $D$ and $F$, $DE=AB$ and
$EF=BC$. What prevents $DF$ from being a different answer to the same addition
problem?

[Hilbert's axiom III, 3](https://sidoli.w.waseda.jp/Hilbert_1968_Fundations_Geometry_10thEd_Chap_1.pdf#page=11)
requires the wholes to agree. In Tarski's geometry the result follows from the
five-segment axiom, as in
[GeoCoq, Lemma 2.11](https://geocoq.github.io/GeoCoq/html/GeoCoq.Tarski_dev.Ch02_cong.html#l2_11).
The
[space formalization, §33.2](../space/formalized.md#332-proof-of-the-segment-form-of-the-common-notions-t3-and-t5)
proves it by adding lengths in a Euclidean drawing. Here we ask how far we can
get before we have such a drawing.

**Theorem 1.** Let $B$ be between $A$ and $C$, and $E$ between $D$ and $F$. If
$AB=DE$, then the comparison of $AC$ with $DF$ gives the same result as the
comparison of $BC$ with $EF$, including a tie.

Think of $A$ and $C$ as the two ends of a stick and $B$ as the place where the
handle ends. We will ask both ends to compare $B$ with a Collection made of just
$A$ and $C$. If one end favors $B$, the other must favor the Collection. This is
the step that will let us dispense with measuring the handle.

## 2. What can the ends tell us?

Fix a finite set of at least three individuals and any complete system of
answers obeying the
[formation rules](../space/formalized.md#8-formation-and-domain) and
[laws of comparison](../space/formalized.md#9-laws-of-comparison). A participant
is an individual or a Collection. We write $(X,Y)$ for the Collection of two
distinct participants. Each contributes half. A Similarity question asks a
subject which of two alternatives it favors, allowing a tie. The three
participants must be distinct and we must be able to select a different
individual from each.

We use
[Betweenness](../space/formalized.md#definitions-for-a-straight-line-paper-12-and-44)
in its original logical sense. For three distinct individuals $A,B,C$, say $B$
is **between** $A$ and $C$ if $B$ agrees whenever $A$ and $C$ both strictly
favor the same alternative. We test only pairs of Collections of these three
individuals that all three can compare.

Now form a Collection $T$ entirely of $A$ and $C$, using both. By Agreement, if
the ends favor the same alternative, so must $T$, provided the question is
permissible at every pairing in its description.

We can ask each end about $B$ and $T$. At $A$, for example, we select $A$ from
itself, $B$ from itself and $C$ from $T$.

**Lemma 2.** If $B$ is between $A$ and $C$, ask $A$ and $C$ which they favor,
$B$ or $T$. They either favor opposite alternatives or both give a tie.

There is a catch. If both ends favor $T$, we cannot appeal to Betweenness to ask
$B$ whether it agrees. That would ask $B$ to compare itself with $T$.

**Proof.** Suppose one end favors $X$ over $Y$ and the other favors $X$ or ties,
where $X,Y$ are $B,T$ in either order. Form

$$
                         U=(X,Y),\qquad V=(U,Y).
$$

![U gives half the say to X and half to Y. V gives a quarter to X and three quarters to Y.](figures/addition_comparison.svg)

_Figure 1: The shares of the two alternatives in $U$ and $V$._

We have given $Y$ a larger share in $V$ than in $U$. The calculation in Appendix
A.4 shows what this does. Since one end strictly favors $X$ over $Y$, both ends
now strictly favor $U$ over $V$, even if one originally tied. Meanwhile $Y$
strictly favors $V$ over $U$.

If $Y=B$, Betweenness forces $Y$ to favor $U$. If $Y=T$, Agreement forces the
same answer at every pairing used to form $T$. Either way we have a
contradiction. Both $U$ and $V$ contain all three individuals and differ from
$B$ and every participant made solely of $A,C$. Thus every question in this
argument passes Participation.

## 3. Comparing the wholes

We need a way to vary the share of $C$ in $T$. A **dyadic** is a fraction whose
denominator is a power of two. Any dyadic $t$ strictly between zero and one is
possible. For example, $T=(A,(A,C))$ gives $C$ a quarter of the say. Write $T_t$
for the Collection giving $C$ share $t$ and $A$ the rest.

The Appendix shows how the answers put differences in one order, allowing ties.
A smaller rank means greater Similarity. Even $AB=DE$ for four distinct
individuals has a direct test. Ask $(A,D)$ whether it favors $(B,D)$ or $(A,E)$.
A tie means the two differences are equal.

Write $t\,AC$ for the rank of the change from $A$ to $T_t$. For instance,
$(A,(A,C))$ gives us $\tfrac14 AC$ when we ask at $A$ and $\tfrac34 AC$ when we
ask at $C$. The fractions count shares. We have assigned no number to $AC$. In
general the two ranks are $t\,AC$ and $(1-t)AC$. Scaling both sides of a
comparison by the same positive dyadic preserves its answer. Larger shares of
$C$ give strictly larger differences from $A$.

Lemma 2 therefore gives a way to read the second part from the first.

$$
\begin{array}{c|c}
\text{Answer at }A & \text{Answer at }C \\
\hline
 AB < t\,AC & BC > (1-t)AC \\
 AB = t\,AC & BC = (1-t)AC \\
 AB > t\,AC & BC < (1-t)AC
\end{array}
$$

How finely can we vary a share? By **Stability**, if $x<y$ we can reduce $y$ to
$qy$ for some dyadic $0<q<1$ and still have $x<qy$. Appendix A.2 uses this to
show that given any positive rank $h$, some positive dyadic multiple of $h$
falls strictly between any two different ranks.

In particular $AB<AC$. Otherwise choose a positive dyadic multiple of $AC$ below
both $BC$ and $AC$, and write it as $(1-t)AC$. Then $AB>t\,AC$, contrary to the
last row. The same argument works for every part.

**Proof of Theorem 1.** Write $h=AB=DE$. Suppose $AC>DF$. We want the same share
$t$ to give a difference greater than the handle on the first stick and smaller
than the handle on the second.

By Stability choose $q<1$ with $DF<q\,AC$. Choose a dyadic multiple of $DF$
strictly between $qh$ and $h$.

$$
                         qh<t\,DF<h.
$$

Since $h<DF$, we have $0<t<1$. Also $qh<t\,DF<tq\,AC$, so $h<t\,AC$. We have
found a single share $t$ that gives opposite answers at $A$ and $D$.

$$
\begin{array}{ccc}
 AB<t\,AC &\Longrightarrow& BC>(1-t)AC,\\
 DE>t\,DF &\Longrightarrow& EF<(1-t)DF.
\end{array}
$$

But $(1-t)AC>(1-t)DF$. Hence $BC>EF$. Exchanging the two triples handles
$AC<DF$.

Finally suppose $AC=DF$. If $BC$ and $EF$ differed, choose a dyadic multiple
$s\,AC=s\,DF$ strictly between them. Both parts rank below the whole, so
$0<s<1$. Use the table with $t=1-s$. The opposite comparisons at $C$ and $F$
would force opposite comparisons at $A$ and $D$, impossible since $AB=DE$.

## 4. What addition have we obtained?

Define $x+y=z$ when some existing triple $A,B,C$ has $B$ between $A$ and $C$ and
gives $AB=x$, $BC=y$, $AC=z$. Compare the
[definition of segment addition in GeoCoq](https://geocoq.github.io/GeoCoq/html/GeoCoq.Tarski_dev.Definitions.html#SumS).

Read Theorem 1 first from the parts to the wholes. If the second parts tie, so
do the wholes. This makes the answer independent of the triple. Now read it
backwards. If the wholes tie, so do the second parts. This lets us cancel a
common first part. Reversing a triple shows that the order of the parts makes no
difference.

This is **partial addition**. For instance, take the greatest difference in a
finite set of individuals. No triple there can exhibit its sum with itself,
since each part must be smaller than the whole. This differs from the
[addition of numerals](mathematics_from_creation.md), where we can always write
another finite expression.

[Lean proofs and dependency audit](lean/README.md#adding-differences-before-measuring-them)

## Appendix. Why the comparisons work without measurement

Here we supply the rank argument. We use arithmetic on finite descriptions,
including induction and comparisons of dyadic shares. The proof ranges over all
finite Collections. It gives the Observer no instruction to enumerate them or to
decide Betweenness by an infinite search.

### A.1 What we take from the space proof

By
[§13](../space/formalized.md#13-proof-of-the-list-description-and-the-domain-test),
a participant is described by its list of dyadic shares, nonnegative and summing
to one. A **full** list gives every individual positive share. A **change** is a
signed dyadic list of sum zero. At a full list $P$ we can compare two distinct
nonzero changes $v,w$ by asking $P$ about $P+sv,P+sw$ for sufficiently small
positive dyadic $s$. All three lists are full.

We use the following results of
[§§14–20](../space/formalized.md#14-proof-of-the-local-comparison-rules).

- At each full $P$ the changes have a weak order. Write $[v]$ for rank,
  suppressing $P$. The least rank is $[0]$. Changes of this rank are **null**.
  Adding a null change leaves every rank unchanged. Opposites tie. Write
  $a[v]=[av]$ for positive dyadic $a$. This preserves and reflects order, and
  $a[v]$ strictly increases with $a$ for non-null $v$.
- A weighted average of two changes ranks no higher than the higher of the two
  ranks (Lemma 20, part 1). The weights can be any nonnegative rationals summing
  to one if the resulting change has dyadic entries.
- For $x<y$, Stability gives $x<qy$ with $q=1-2^{-j}$ for some positive integer
  $j$. For $h>[0]$, some integer multiple of $h$ exceeds any given rank (Lemma
  20, parts 2–3).
- Moving the full base by a dyadic combination of the two changes being compared
  preserves their comparison (Lemma 17 and the zero cases of §19).

### A.2 A finite way to separate two ranks

Let $x<y$ and $h>[0]$. Choose $q$ as above. Choose $d=2^{-m}$ small enough that
$dh<(1-q)y$, using the integer bound for $(1-q)y$. Take the first positive
integer $k$ with $kdh>x$, using the bound for $dh$. If $kdh\ge y$, then

$$
                    dh<(1-q)y\le (1-q)kdh.
$$

Thus $qk<k-1$, giving $x<qy\le qkdh<(k-1)dh\le x$, a contradiction. Here
$0h=[0]$. So $x<kdh<y$.

This also removes the need for the supremum in the
[common order argument of §21](../space/formalized.md#21-proof-that-the-ranking-is-independent-of-the-full-base).
At full bases $P,Q$ take $h=[Q-P]$. Whether $h$ is positive agrees at the two
bases by comparing the change with its double. If positive, we can transfer any
strict comparison $x<y$ at $P$ to $Q$. Choose $q$ as above and apply the
preceding result to put $t x$ strictly between $qh$ and $h$ if $x$ is positive.
Then $tx<h<ty$, since $qh<tx<tqy$. If $x$ is null, take any positive integer $t$
with $ty>h$. Both comparisons with $h$ transfer by Lemma 17, since one change is
$Q-P$ itself. Cancel $t$ at $Q$. The reverse argument transfers strict
comparisons back, so ties agree as well.

If $Q-P$ is null at $P$ and some change there is non-null, scale that change
down to go from $P$ to a full $R$. The orders at $P,R$ agree, and $Q-R$ is
non-null there, so the orders at $R,Q$ agree. If only $Q$ offers a non-null
change, start there. If neither does, both orders are trivial.

### A.3 Recovering the actual answers

For any permissible question at $P$ about $X,Y$, the answer compares $[X-P]$ and
$[Y-P]$. Here is the justification for using this rule even when some shares
vanish.

Use the sign $F(z,u)$ of
[§§16–19](../space/formalized.md#16-proof-of-separate-scaling-at-a-full-subject).
It is positive, zero or negative according as $[z-u]$ is smaller than, tied with
or larger than $[z+u]$. Positive dyadic scaling in either argument leaves it
unchanged. Put $M=(X+Y)/2$, $z=M-P$, $u=(Y-X)/2$. The predicted answer is
$F(z,u)$. For $z=0$, Balance gives the predicted tie.

**One or both alternatives full.** Follow the
[reflections of §23, steps 1–2](../space/formalized.md#23-proof-that-the-measure-recovers-every-answer).
Suppose $Y$ is full, so $M$ is full. Move the subject to $P'=M-sz$ for
sufficiently small positive dyadic $s$, avoiding $X,Y$. Lemma 15 preserves the
answer. If both alternatives are full, so are their reflections about $P'$ for
small $s$. Thus Lemma 16 gives the answer $F(sz,u)=F(z,u)$. Otherwise replace
$X$ by $2P'-X=Y-2sz$, full and distinct from $Y$. Balance and Transitivity
preserve the answer at $P'$. The replacement reverses one change, preserving its
rank, so the case of two full alternatives applies. Interchange $X,Y$ if
necessary.

**Neither alternative full.** We first check that a strict comparison survives a
small change of shares. Suppose $[v]<[w]$. Choose $n=2^j$ by Stability so
$[v]<(1-1/n)[w]$. Then $(1+1/n)[v]<[w]$. For any change $z$ choose a positive
dyadic $b$ so small that $(n+1)b[z]<[w]$. The list $v+bz$ is a mixture of
$(1+1/n)v$ and $(n+1)bz$ with respective weights $n/(n+1)$ and $1/(n+1)$. Thus
$[v+bz]<[w]$ by Lemma 20, part 1. Also $[v]<[w+bz]$. Otherwise
$(1+1/n)[w+bz]\le(1+1/n)[v]<[w]$. Mixing $(1+1/n)(w+bz)$ with $-(n+1)bz$ in the
same proportions gives $w$, though both rank below it.

If $[X-P]<[Y-P]$, choose $a$ by Stability so that $[X-P]<a[Y-P]<[Y-P]$. Mix
$Z=(1-a)P+aY$ with a full list $H$, giving $H$ a sufficiently small positive
dyadic share $b$. By the preceding paragraph with $z=H-Z$, the resulting full
alternative still ranks strictly between the two at $P$. Both comparisons
through it are permissible. Transitivity gives the required answer.

At equal positive ranks a strict preference would survive some step of
Stability, which strictly lowers the losing rank, contradicting the strict case.
If both changes are null, $X-Y$ is null. At every full subject the alternatives
therefore tie in rank. A strict preference there would survive a step of
Stability with a full alternative of no higher rank, contradicting the full
case. A nonfull subject giving a strict answer would pass it by Agreement to its
pairing with a full subject, again impossible. Here both alternatives are
nonfull, so the full subjects differ from both.

Thus null differences between distinct individuals would give identical answers
to every common question, contrary to Separation. We may write $AB=[B-A]$. In
the test at $(A,D)$ in §3 the changes are $(B-A)/2$ and $(E-D)/2$.
Representatives $A,B,E$ work. Cancel the common factor to compare $AB$ and $DE$.
Likewise $T_t-A=t(C-A)$ and $T_t-C=(1-t)(A-C)$ justify both expressions in the
table.

### A.4 Why the two new Collections work

For the sign $F$ in A.3, Lemma 18 says that two nonnegative signs with a common
second argument remain nonnegative on adding the first arguments, strictly if
one sign is positive.

At a subject $P$ use $z,u$ as in A.3. Favoring $X$ or tying means $F(z,u)\ge0$.
A strict answer somewhere implies $u$ is non-null since a null change preserves
every rank. Hence $F(u,u)>0$. For $U,V$ of Figure 1, the new mean relative to
$P$ is $z+u/4$ and the new half-difference is $u/4$. The sign is therefore

$$
         F(z+u/4,u/4)=F(z+u/4,u)>0.
$$

Finally $V-Y=(U-Y)/2$ with $U-Y=-u$ non-null. So $Y$ strictly favors $V$. Every
use of this calculation in Lemma 2 is a question on the original three
individuals and their Collections.
