# The Cost of Dividing a Line

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

A line segment has been divided into $n$ pieces. Can we give all the pieces to
two people so that each gets the same total length?

Suppose someone proposes a division. Reading along the line, count the $t$
places where the recipient changes. With the proposal specified, the least
worst-case work to check it is $\Theta(t)$. One Similarity read suffices. With
midpoints, reflections and at most $c\geq3$ reusable helpers, the optimal
worst-case depth is $\Theta(\log(t+1)+t/c)$.

Finding a division and deciding whether one exists are different tasks. With
**all elementary placements allowed**, decision requires $\Omega(n^{4/3})$
Similarity decisions in the worst case, even on inputs with no solution. We
count both reads and decisions imposed in constructions. With a bounded number
of imposed decisions per placement the bound improves to $\Omega(n^2/\log n)$.
For midpoint and reflection placements we get a quadratic lower bound on reads
alone.

One finite procedure solves every size with 23 additional individuals and
$\Theta(n^2 2^n)$ worst-case work. It counts through the assignments and updates
the total as each piece changes hands.

We also bound the minimum worst-case decision work through $k$ pieces by
$O(k^3\log k)$. For each cutoff we combine finite comparison trees with the
counting procedure for larger inputs. Each resulting algorithm works at every
size. Whether one algorithm can achieve polynomial work at all sizes remains
open here.

How much work can a specified input leave if it took at most $b$ actions to
construct? Checking a specified division takes $\Theta(b)$ work in the worst
case. A solver restricted to midpoint and reflection placements can need
$\Omega(b\log b)$ reads just to decide whether any division exists. Even an
unrestricted solver needs that many reads if it imposes only $o(b)$ decisions.
With the specified midpoint and reflection builder the minimum decision work is
at most quadratic in $b$. We compare the cost of starting each stage afresh with
the cost of retaining the choices and working individuals. For general PARTITION
with fixed binary fields of total width at most $S$, the worst cost over layouts
of constructing the line and answering $k$ independent requests falls from
$\Theta(S+kS)$ to $\Theta(S+k)$ with one trusted extra mark. A reader can
recover exact ratios from the cuts alone in linear work on fitting inputs. With
the format unknown and cost measured by $b$, we prove a saving factor of at
least order $\min(b,k)$.

## 1. Where did the pieces go?

Draw five individuals on a line. Here are the lengths between successive
individuals in one drawing.

| Piece  | Length | Recipient |
| ------ | ------ | --------- |
| First  | 2      | Alice     |
| Second | 3      | Bob       |
| Third  | 4      | Bob       |
| Fourth | 5      | Alice     |

Alice gets 7. So does Bob.

How many lengths did we need to add? Look again at Bob's share. He gets
everything from the end of the first piece to the beginning of the fourth. We
can ignore the mark between his two pieces. All we have to check is whether his
segment is half the whole.

Now move the mark between Bob's pieces. The same answer still works. Move either
of the two marks between Alice and Bob and the answer fails.

These two observations give us both an algorithm and a lower bound.

## 2. What does the Observer receive?

### 2.1 The input

Start with $n+1$ designated individual Entities $P_0,\ldots,P_n$ in that order
on a line, $n\geq 2$. Write $A=P_0$ and $B=P_n$. Piece $i$ lies between
$P_{i-1}$ and $P_i$. All these individuals must stay fixed. We supply the roles
in order. Discovering the order in a group of unlabelled individuals would cost
work of its own.

The pieces have a common measure. In a proof drawing their lengths are

$$
x_i=a_i g,\qquad a_i\in\{1,2,\ldots\},\qquad
\gcd(a_1,\ldots,a_n)=1.
$$

The Observer gets none of these numbers. There is no given unit, ruler, axis or
number of dimensions. The
[space representation theorem](../../space/formalized.md#10-representation-theorem-paper-35)
allows us to draw A at 0 and B at 1. This makes the lengths positive rationals
summing to one. It leaves us exactly the same Similarity answers. A working
individual needn't be on the line unless we force it there.

We measure the number of pieces by $n$. Write $N=\sum_i a_i$ when we also want
to measure the number of greatest common measures spanning AB. Even with two
pieces, $N$ can be arbitrarily large.

### 2.2 Three tasks

A division specifies a nonempty proper subset $I$ of the pieces. It succeeds if

$$
\sum_{i\in I}x_i=\sum_{i\notin I}x_i.
$$

- **Verification.** For the specified $I$, is this equality true?
- **Decision.** Does any such $I$ exist?
- **Search.** Report a successful $I$ if possible. Otherwise report that there
  is none.

Exchanging the recipients makes no difference. We can require the first piece to
go to Alice. This leaves $2^{n-1}-1$ proposals.

Through §8, as in
[The Cost of Representation](../representation/the_cost_of_representation.md#23-a-class-where-we-can-answer-the-question),
we compare finite prescriptions at a fixed size. One prescription must handle
**all** promised lengths of that size. Each report is a designated terminal
branch. The verification task fixes the proposed assignment of roles in advance.
Section 4.4 charges for reading a proposal supplied as data. Sections 9–12 take
decision over **all** sizes as one family. Section 9 also specifies how to leave
the choices in the configuration for search.

Use
[the elementary actions](../algorithm/the_cost_of_an_algorithm.md#24-actions) of
the algorithm paper. We count reads $R$, imposed Similarity decisions $F$ and
creations $C$. Unit work is $W=R+F+C$. A
[Change](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
of a helper costs the decisions specifying it. Thus the number $U$ of Changes is
at most $F$. Peak stock is $n+1+C$ starting with the bare input. Depth $D$
counts successive layers of dependent actions.

All branching is on paid answers. Every placement has to be possible and the
procedure has to succeed for every permitted outcome. There is no branch on the
failure of a construction.

### 2.3 Is this a property of the given Entities?

We can inspect the goal even before we construct any helpers. Adapt the
[Collection test for common measures](../gcd/the_cost_of_finding_the_gcd.md#23-can-we-recognize-a-correct-answer).
Give each input individual a positive dyadic share with the shares in $w$
summing to one. Write $e_i$ for a full share at $P_i$. Form

$$
v_I=w+h\sum_{i\in I}(e_i-e_{i-1})
$$

and likewise $v_J$ for the complement $J$. Choose a positive power of one half
$h$ small enough to keep every share positive. Each distribution is realized by
a finite tree of pairs with equal shares at the leaves, collapsing identical
children. The three distributions are distinct. For instance the coefficient at
the first endpoint distinguishes the perturbation for the side containing the
first piece from the other one. All three participants share at least three
supporting individuals, as required by
[Participation](../../space/formalized.md#3-finite-expressions-and-contributions).

In a drawing, the mark of $v_I$ is displaced from the mark of $w$ by
$h\sum_{i\in I}x_i$ toward B. Thus a tie at $w$ between $v_I$ and $v_J$ means
exactly that the division works. There are only finitely many divisions to
inspect.

This proves observability. How many elementary actions does it cost to obtain
the answer? We charge one decision for an ordinary comparison of three
individuals or for $\sigma(A;B,(A,C))$ on three distinct individuals. For any
other Collection question, expand the procedure resolving it recursively. Count
each elementary read in $R$, each imposed decision in $F$ and each fresh
individual in $C$. Reusing a retained result costs no new question. For example,
making a fresh midpoint and then asking one ordinary question about it costs
$(R,F,C)=(1,2,1)$. The pair in a direct half-distance question needs no such
placement.

In particular the displayed test with three large Collections gives no one-read
algorithm at these prices. The one-read procedure below pays for constructing
the individuals it compares.

## 3. How do we add lengths?

### 3.1 Two placements

We will use the
[midpoint construction](../../space/formalized.md#12-consequences-for-construction-paper-1221-3839-and-appendix-a).
To place H midway between P and Q impose

$$
P\sim_H Q,\qquad H\sim_P(P,Q).
$$

Together the ties force the midpoint even when the Observer could have placed H
off the line. To reflect P across H into Q impose those same ties with Q as the
individual being placed. Each placement costs two decisions and, if we need a
fresh individual, one creation.

### 3.2 Keep the sum outside the input

Reflect A across B to make T. In our drawing T is at 2. Start the sum at T. To
add a segment with endpoints L and V in that order, use the following two
instructions.

1. Place H halfway between the current sum point and V.
2. Reflect L across H to place the new sum point.

If we have already added length $d$ and the segment runs from $u$ to $v$, the
two placements give

$$
H=\frac{2+d+v}{2},\qquad Y=2H-u=2+d+(v-u).
$$

The second instruction uses only L and H. After the first addition we can keep
changing the same Y. T stays fixed.

Add disjoint segments in order from A toward B. Then $0\leq d\leq u<v\leq1$. It
follows that $1<H<2$ and $2<Y\leq3$. The input, T and the two working positions
are separate. Each new H is farther along than the previous H, since both the
partial sum and the right endpoint increase. Y also advances strictly. There is
no need to discover whether a desired place is occupied.

### 3.3 Check a division

A **switch** is a cut $P_i$ where pieces $i$ and $i+1$ go to different people. A
**run of pieces** is a maximal consecutive group for one person. With $t$
switches there are $t+1$ runs of pieces, alternating between the recipients.
Choose the side with fewer runs, either in case of equality. It has
$r=\lceil t/2\rceil$ runs.

Use only the endpoints of those $r$ runs in §3.2. Finally ask

$$
\sigma(T;Y,(T,B)).
$$

The distance from T to the Collection mark is half of TB, hence half of AB. The
distance from T to Y is the length received by the chosen person. Accept exactly
on a tie.

In §1, draw the marks at 0, 2, 5, 9 and 14. We place T at 28, H at $(28+9)/2$
and Y at 35. T is equally far from Y and the mark halfway between T and B. The
individual at 5 never entered the calculation.

### 3.4 The bill

Setup uses one placement. Each of the $r$ additions uses two. Here are the
counts including the last question.

| Procedure     | $R$ | $F$    | $C$    | $U$    | $W$    |
| ------------- | --- | ------ | ------ | ------ | ------ |
| Reuse H and Y | 1   | $2+4r$ | 3      | $2r-2$ | $6+4r$ |
| Always create | 1   | $2+4r$ | $1+2r$ | 0      | $4+6r$ |

With one switch there is a shortcut. Ask whether the individual at the switch
favors A or B. A tie suffices. This costs exactly one read and no other work.
For any fixed proposal there are both accepting and rejecting inputs. With no
reads the terminal branch would have to be the same for both. Thus one read is
optimal for every proposal if we can afford the other actions.

## 4. How little can verification cost?

### 4.1 Every switch matters

Fix a successful proposal and any terminating run of a correct verifier. Every
switch must occur in a **tie** that was read or imposed on that run.

To see this, draw the entire history as in
[How to Find Bounds, §8.1](../bounds/how_to_find_bounds.md#81-drawing-a-whole-history).
Keep each individual at one position until a Change of that individual. Suppose
a switch occurs in no recorded tie. Move just that input individual a
sufficiently small nonzero rational distance along AB in every stage. Keep every
other position, including each version of every helper.

All ties still hold. The finitely many strict answers stay strict by continuity.
Distinct coexisting individuals stay distinct. Any actual movement of a helper
persists. The drawings therefore realize a legal history with the same read
answers, imposed decisions and final report. The input still has positive
commensurable lengths.

But one recipient gained exactly what the other lost. The verifier has accepted
a false proposal.

An elementary question mentions at most three individuals. Let $R_{=}$ and
$F_{=}$ count just the ties among reads and imposed decisions, respectively. We
have proved on every successful input

$$
t\leq 3(R_{=}+F_{=})\leq 3(R+F).
$$

For every proposal some input succeeds. For example, give each piece as many
units of length as there are pieces on the other side. Moving one switch also
supplies a rejecting input. Thus the minimum worst-case work for each specified
proposal is $\Theta(t)$, with or without Change. The lower bound allows helpers
off the line. It depends on the elementary vocabulary. The single question of
§2.3 could mention all the switches.

### 4.2 How much can we do in parallel?

We can keep linear work and reduce depth to $O(\log(t+1))$ using $O(t)$
additional individuals. The difficulty is that simultaneous additions must never
put two individuals in the same place.

Number the chosen runs $1,\ldots,r$. In the proof drawing give run $j$ a base
$T_j$ at $b_j=16j+8$. To construct the bases, start with A and B and double by
reflections about the successive endpoints, always reflecting A. Stop at the
first power of two at least $b_r$. Bisect the gaps between successive multiples
of eight already present, including 0, until all multiples of eight up to that
power are present. Omit the intermediate marks at 1, 2 and 4 from the list of
grid endpoints. The bisections within a round are independent. This takes $O(r)$
work and $O(\log(r+1))$ layers. The prescription fixes the entire list from $r$.

At each base do the two placements of §3.2 for just its own run, in parallel.
The midpoints lie above $b_j/2$ and at most $b_j/2+1/2$, with the upper endpoint
allowed if the run ends at B. These intervals miss the grid and the sum points,
which lie strictly between $b_j$ and $b_j+1$.

Pair consecutive active sums from the left. For a pair at $b_i+d_i$ and
$b_j+d_j$, put a fresh H halfway between them and reflect $T_j$ across H into
the left sum individual. This gives

$$
2H-b_j=b_i+d_i+d_j.
$$

Retire the right sum by reflecting $T_j$ across A into it. Retire the temporary
H by reflecting $T_j$ across B into H. These positions are $-b_j$ and $2-b_j$.
Each right base retires just once. Carry an unpaired sum forward unchanged.

Why was H free? It lies strictly between $(b_i+b_j)/2$ and $(b_i+b_j)/2+1/2$
since the full chosen share is less than one. The lower endpoint is a multiple
of eight. Other active bases lie outside the pair, retired sums are negative and
the initial midpoints are near numbers congruent to 4 modulo 8. The grid misses
H as well. Within each round the pairs are disjoint and all placements for
different pairs can coexist. The left sum increases while staying less than one
past its base.

After at most $\lceil\log_2 r\rceil$ rounds the answer is at the first base plus
the chosen share. Make $-1$ by reflecting B across A. Bisect $AT_1$ to get 12
and reflect the individual at $-1$ across it to get $b_1+1$. These places are
vacant. Use the half-distance test at $T_1$ with that last individual in place
of B. Each merge cost a constant amount of work and there were $r-1$ merges.
This proves the claimed bounds.

### 4.3 How much does another helper buy?

Allow Change and at most $c\geq3$ additional individuals. Among verifiers that
place individuals only by the two instructions of §3.1 and use elementary reads,
the minimum worst-case depth for a specified division is

$$
\Theta\left(\log(t+1)+\frac{t}{c}\right).
$$

We can attain this depth with $O(t)$ work and one read.

Divide the $r$ runs into $p$ consecutive groups as equally as possible,
$1\leq p\leq r$. Use §4.2 with one base per group. At each base do the additions
of §3.2 for the group's runs in order, reusing its two helpers. The midpoints
now lie strictly between $b_j/2$ and $b_j/2+1$, still clear of all merge
positions. The additions take $O(\lceil r/p\rceil)$ layers. Setup, merges and
the test together take $O(\log(p+1))$ layers.

The last power of two used for the grid is less than $2(16p+8)\leq48p$. There
are at most $6p$ positive grid marks, two intermediate marks at 2 and 4, two
helpers per group, $p-1$ merge helpers and three final placements. Thus $13p$
additional individuals suffice. For $c\geq13$ take
$p=\min(r,\lfloor c/13\rfloor)$. For smaller caps use §3.

Why can't arbitrarily many simultaneous reads do better? Fix a depth bound $D$
and draw A at 0 and B at 1. Think of the internal cut positions as variables.
Balance is one affine equation whose nonzero coefficients are exactly at the $t$
switches. Moving a cut changes the two adjacent lengths by opposite amounts.

On a fixed branch each working position is an affine expression in the cuts. Up
to depth $D$ only finitely many expressions are possible. Start with the input
positions and at each layer add every midpoint and reflection of two positions
from earlier layers. This finite list can include places the Observer would
never use.

For any elementary read with subject at $x$ and alternatives at $y,z$, the
answer is determined by the signs of $z-y$ and $2x-y-z$, since their product is
the difference of the squared distances. For a half-distance question one
alternative is itself the average of two positions. Both factors still use at
most three individual positions. Thus we also have a finite list of possible
affine factors.

Choose a rational balanced input avoiding the zeros of every factor that doesn't
vanish identically on the balance hyperplane. Such a choice exists. The strict
order of the cuts gives a nonempty relatively open part of that hyperplane by
§4.1. Finitely many proper hyperplanes within it cannot cover this part, and
rational points are dense there since we can solve the balance equation for one
switch with rational coefficients. This also covers the case of just one
internal cut, where balance specifies a single rational point.

Some factor on the accepting branch must vanish at this input without being
identically zero on the entire input space. Otherwise all signs on the branch
would persist on a neighborhood. The same placements would remain legal and the
verifier would accept nearby unbalanced rational inputs. The chosen factor
therefore vanishes on the balance hyperplane and is a nonzero multiple of its
equation. **A single read must depend on all $t$ switches** through its operands
on this branch.

Trace those operands backward through the placements that supplied them. A read
starts with at most three individual positions. Each preceding layer can at most
double the number required, since each placement uses two earlier positions.
Also, each placement replaces one required position by at most two, increasing
the count by at most one. At most $c$ working individuals can be placed in a
layer. Hence

$$
t\leq 3\cdot 2^{D-1},\qquad t\leq 3+c(D-1).
$$

Together with $D\geq1$ these prove the lower bound. In particular, with three
helpers even unlimited elementary reads cannot improve the linear order of depth
in this class.

### 4.4 What if someone hands us the proposal?

Suppose each piece comes with one more individual inside AB, strictly favoring A
for Alice or B for Bob. These individuals are distinct and avoid all cuts. Read
the $n$ preferences in one layer. Each answer pattern has its fixed continuation
from §3, rejecting an empty share immediately. This costs $n$ extra reads and
$n$ extra input individuals. The helpers stay clear of them.

For this representation the worst-case work is $\Theta(n)$ even if we only want
to check an assignment with one switch. To see the lower bound, take a balanced
assignment with at least two pieces per recipient. If a flag never occurs in a
read or imposed decision, put it at an unoccupied place in the other half
throughout the finite history. Its new owner breaks the balance. So each flag
must occur, giving $3(R+F)\geq n$. This argument concerns a verifier required to
handle **all** assignments. A promise restricting where switches can occur
changes the task.

There is a different cost to verifying the report "no division exists." An
independent checker of that report on every input decides the problem by
reversing its two terminal answers. The converse works too. Their feasible
budgets coincide. A separate certificate explaining failure would be another
input.

## 5. What must a solver discover?

### 5.1 Make any proposed answer the only one

Choose any division with $a$ pieces for Alice and $b$ for Bob. Give every Alice
piece length $b$. Give $b-1$ Bob pieces length one and the remaining Bob piece
length $1+b(a-1)$. Each person gets $ab$.

Any share of length $ab$ must contain either none or all of Bob's pieces.
Indeed, if it contains $j$ of them, its length is congruent to $j$ modulo $b$.
Thus $b$ divides $j$, including when $b=1$. With none it must take all of
Alice's pieces. With all it can take no others.

Consequently this division is unique up to exchange. We can force any of the
$2^{n-1}-1$ search reports this way. A stopping history of read answers selects
just one report. Since each read has at most three answers, a search procedure
with worst-case read budget $r$ satisfies

$$
3^r\geq 2^{n-1}-1.
$$

This bound holds even when arbitrary finite Collection questions count as single
reads. Decision has only two reports. Counting search reports cannot give the
same conclusion for decision.

### 5.2 Make every cut matter

Alternate the recipients along the line in §5.1. The only solution switches at
every internal mark. Move any one of those marks just a little. This breaks the
solution. Every other division had a strictly unequal pair of totals. There are
finitely many, so for sufficiently small movements all stay unequal.

We have changed a yes input to a no input. Apply §4.1 to the original accepting
run of **any** correct elementary decision procedure. We obtain

$$
3(R_{=}+F_{=})\geq n-1.
$$

This also holds for search, since a search report supplies the decision. The
example uses only $2ab$ units in total, at most $n^2/2$. We didn't need enormous
lengths, a prescribed method of placing helpers or a bound on stock.

## 6. How many different ways can the answer be no?

Two inputs can both have no solution, yet a particular share is too small on one
and too large on the other. Somewhere between them that share works. How many
such inputs can we keep apart at once?

### 6.1 A family of inputs

Choose $k\geq2$ and $\ell\geq1$. Use $n=k+\ell+2$ pieces in four groups.

| Pieces                 | Lengths               | Total |
| ---------------------- | --------------------- | ----- |
| $k$ fixed pieces       | $2,4,\ldots,2^k$      | $G-2$ |
| One fixed piece        | $G=2^{k+1}$           | $G$   |
| $\ell$ variable pieces | $2q_1,\ldots,2q_\ell$ | $V$   |
| One last piece         | $V+4$                 | $V+4$ |

Independently choose each $q_j$ from 1 through $2^{k-1}$. The total length is
$2(G+V+1)$. Every piece is even and half the total is odd. Thus none of the

$$
L=2^{(k-1)\ell}
$$

inputs succeeds. The fixed first piece ensures that distinct lists also give
distinct ratios.

Take two lists differing at $j$, say $q_j<q'_j$. Take the piece of length G, all
variable pieces except the $j$th, and fixed binary pieces totaling $2s$. These
pieces can supply every integer $s$ from 0 through $2^k-1$ in units of two. The
excess of this share over half the whole is

$$
G+V-2q_j+2s-(G+V+1)=2s-2q_j-1.
$$

Set $s=q'_j$. The excess is positive on the first input and negative on the
second. This is the same subset of roles on both.

For example take $k=2$ and $\ell=1$. The two lists of lengths are $(2,4,8,2,6)$
and $(2,4,8,4,8)$. The second and third pieces together measure 12. The halves
are 11 and 13. Halfway between the lists the lengths are $(2,4,8,3,7)$ and the
chosen pieces work.

### 6.2 A yes input in between

Draw both inputs with A at 0 and B at 1. Normalization preserves the signs of
the excesses. Interpolate corresponding marks using a fraction $z$ of the way
from the first drawing to the second. Every piece stays positive. The excess
interpolates linearly. For excesses $a>0>b$ the choice $z=a/(a-b)$ makes it
zero. This fraction is rational. The interpolated input therefore still has a
common measure.

This is why an argument using intermediate positions works even though the
promise excludes irrational ratios.

### 6.3 A quadratic lower bound on reads

First suppose that every placement is a midpoint or reflection of two available
individuals, with no other changes of position. Allow even arbitrary finite
Collection reads. If at most $r$ reads are made on each of the no inputs in
§6.1, then

$$
9^r\geq 2^{(k-1)\ell}.
$$

Here is the proof. For each read with subject at $p$ and alternatives at $y$ and
$w$, record the two signs in

$$
(p-y)^2-(p-w)^2=(w-y)(2p-y-w).
$$

There are at most nine pairs. The Observer gets just the answer to the read. We
use the two signs to count histories as in
[How to Find Bounds, §7.1](../bounds/how_to_find_bounds.md#71-counting-pairs-of-signs).

Suppose two lists have the same record. They follow the same instructions. Start
a run at the intermediate input of §6.2. At every step its positions are the
interpolations of the corresponding positions of the two runs. This holds
initially. Both midpoint and reflection preserve it. A prescribed placement
cannot fail at a reachable stage, since the procedure must work on every
promised input. In particular, a collision cannot serve as an extra branch.

A fixed Collection mark is affine in the positions. The two factors therefore
interpolate linearly. Each keeps its sign, including zero, so the intermediate
run receives the same read answer. This proves the claim by induction through
termination. The intermediate run reports no on a yes input, a contradiction.

Records are thus distinct. Pad them to length $r$ with one fixed sign pair. A
stopping record cannot be a proper prefix of another because the read answers
already determine when to stop. This proves the inequality.

Choose $k-1$ and $\ell$ as equally as possible with sum $n-3$. We obtain

$$
r\geq \frac{\lfloor(n-3)^2/4\rfloor}{\log_2 9}.
$$

Even if we only charge for reads, a solver using these placements needs
$\Omega(n^2)$ work in the worst case. Section 3 used precisely these placements
to check any proposed division with one read.

### 6.4 What if placements leave choices?

Suppose on each of the no inputs we can choose one complete run in which every
position is on the line. The procedure may allow other outcomes too. Let
$r,f,c,u$ bound reads, imposed decisions, creations and Changes on the selected
runs. Write $s=n+1+c$. Then

$$
2^{(k-1)\ell}\leq 9^{r+f}(2s+1)^{c+u}.
$$

Keep the two signs for every imposed decision too. At each placement record
where the new position falls in the ordered list of the current individuals,
including the old position for a Change. There are at most $s+1$ gaps and $s$
equalities. Record the two streams in order, padding each separately. The read
answers determine the instructions and therefore how the streams are consumed.

Matching records now give matching orders at every stage. Interpolate all the
positions in the two histories, keeping the same position wherever an individual
persists. The order records keep coexisting individuals distinct and preserve
any actual movement. All the recorded answers, including the imposed ones,
persist by the two signs. Thus the drawings give a permitted run by the history
argument of §4.1. As before it would reach the wrong report. Counting the
records proves the bound.

Eliminating $u$ by $u\leq f$ gives a necessary relationship among the three
budgets,

$$
(r+f)\log_2 9+(c+f)\log_2(2n+2c+3)\geq (k-1)\ell.
$$

For balanced choices of $k-1$ and $\ell$ this requires $W=\Omega(n^2/\log n)$ in
the worst case. Indeed, if the worst work is below $n^2$ each budget is below
$n^2$ and the logarithmic factor is $O(\log n)$. Otherwise the work bound
already holds.

We cannot assume a straight run exists just because the input is straight. In
several dimensions the two linear factors used here no longer express the
comparison. Section 5.2 still applies.

### 6.5 What if the solver can place individuals anywhere?

Let $q$ bound $Q=R+F$ and let $f$ bound $F$ on **no inputs** with $n$ pieces,
over all permitted outcomes. Allow every elementary construction, arbitrary
stock and Change. Then

$$
n^2=O\left(n+q+f\log(n+q)+f^{3/2}\right).
$$

In particular every solver has a no input and a permitted run on it with

$$
R+F^{3/2}=\Omega(n^2),\qquad R+F=\Omega(n^{4/3}).
$$

To see this, take $q,f$ to be the actual maxima, if finite. If
$\sqrt f\geq\log(n+q)$ then $f\log(n+q)\leq f^{3/2}$. Otherwise the term is at
most $\log^3(n+q)=O(n+q)$. Absorb the linear term in $n$ for large $n$. Either
$q$ is at least a constant times $n^2$, or $f$ is at least a constant times
$n^{4/3}$. Take a run attaining whichever maximum gives the bound. An unbounded
$q$ already gives such a run.

Thus any solver using only $O(n)$ imposed decisions needs $\Omega(n^2)$ reads in
the worst case, wherever it puts its helpers. A solver using $o(n^2)$ reads must
impose $\Omega(n^{4/3})$ decisions in the worst case. The exponent in the
inequality expresses a constraint on possible budgets. Each imposed decision
still costs one action.

If each placement uses at most $h$ imposed decisions, we can replace $f^{3/2}$
in the first formula by $f(1+h)$. Thus even off the line, with bounded $h$ we
need $\Omega(n^2/\log n)$ decisions. A placement requiring many ties is allowed.
Every tie counts.

Here is why a superlinear bound survives. Replace the integer choices $q_j$ of
§6.1 by positive real variables $x_j$, keeping the length of the last piece
equal to $V+4$. Use these drawings only in the proof. For each integer list take
a small open box about it where all divisions still fail. Take each radius less
than $1/4$. Finitely many strict inequalities hold at the center, so we can do
this. We need the solver to work only at rational parameters.

Two boxes differing at $j$ lie on opposite sides of a wall

$$
x_j=s-\tfrac12
$$

for an attainable $s$ from §6.1. At the wall the share omitting piece $j$ has
excess $2s-2x_j-1=0$. An **open connected** set of parameters on which a no run
is possible at every rational point cannot meet both boxes. If it did, the $j$th
coordinate would take the intervening value. Openness would let us keep that
rational coordinate fixed and choose all the others rational too. The solver
would say no on a promised yes input.

The difficulty is getting **open** sets. A path alone could cross the wall only
at irrational inputs. Appendix A constructs open connected sets of possible no
runs meeting every box. It bounds their number by counting the equations for one
placement at a time. For $H=n+6q+6$ and a drawing dimension $d\leq 3+2\sqrt f$
it gives

$$
2^{(k-1)\ell}\leq 3^q H^{10f} 8^{64(n+q+fd)}.
$$

We may also take $d\leq2h+2$ when a cap $h$ applies. Balance $k-1$ and $\ell$ as
in §6.3 and take logarithms to obtain the result. The proof chooses small
drawings of permitted runs. The Observer never receives a dimension or a way to
select those drawings.

### 6.6 Deciding and checking on the same input

For each solver there is a no input on which **every one** of the specified
divisions can be checked in $O(n)$ work by §3, while some permitted decision run
requires $\Omega(n^{4/3})$ Similarity decisions. A solver that promises a bound
must cover that run. The ratio is at least of order $n^{1/3}$, even counting all
the checker's creations and imposed decisions. The same lower bound applies to
independently checking the report "no", by §13.2.

This result measures size by piece count. It uses rational inputs in whole
neighborhoods. The integer centers alone are the cheap constructions used later
in §13.4. We have no bound of that cost on the denominators needed inside a
neighborhood.

## 7. How do we find a division at a fixed size?

### 7.1 Compare two sums

We will need to compare even two disjoint groups of pieces that leave some
pieces unused. Put bases at 2 and $-2$ by reflecting A across B and the result
across A. Use §3.2 to accumulate the first group to the right. Accumulate the
second group to the left, again taking its runs in order from A toward B.

For the left side put H halfway between the current sum point and the **left**
endpoint of the next run. Reflect the **right** endpoint across H into the sum
individual. With the notation of §3.2 this gives

$$
H=\frac{-2-d+u}{2},\qquad Y=2H-v=-2-d-(v-u).
$$

Here $-1\leq H<-1/2$ and $-3\leq Y<-2$. Successive values of H increase by half
the gap between successive runs, which is positive. The sum point moves strictly
left. All four working positions are separate.

Ask which final sum point A favors, using the base for an empty group. A
compares 2 plus one total with 2 plus the other. The test works also when a
group contains the entire line.

### 7.2 Reuse all six helpers

We can start each comparison with the four working individuals at 4, 6, $-4$ and
$-5$. To place them, respectively, reflect

- the left base across B,
- the left base across the right base,
- A across the left base,
- B across the left base.

These positions are outside all the working intervals. Restore each used
individual after the comparison by the same instruction. The next comparison can
use entirely different groups. The six initial placements cost
$(R,F,C)=(0,12,6)$.

Let $m$ be the number of comparisons performed, $h$ the total number of runs of
pieces added in them and $e$ the total number of nonempty sides, counted
separately in each comparison. Including restoration,

$$
R=m,\quad F=12+4h+4e,\quad C=6,\quad U=2h+2e.
$$

Since the groups are disjoint, $h\leq nm$ and $e\leq2m$. Thus

$$
W\leq18+(4n+9)m,\qquad S=n+7.
$$

The two accumulations in a comparison can run independently. Successive
comparisons may depend on the previous answers.

### 7.3 Try every division

Test the $2^{n-1}-1$ divisions in any fixed order. Report the first tie, or
failure after the last test. This gives a direct finite prescription with
$O(n2^n)$ work and six extra individuals. An input from §6 makes it go through
the whole list. That is a fact about this procedure. The number of proposals by
itself gives no such lower bound on decision.

### 7.4 Can we do better at each size?

Yes. This step uses an existing mathematical result about the existence of
finite trees. Apply
[Kane, Lovett and Moran, Corollary 1.9](https://arxiv.org/pdf/1705.01720#page=7)
to the set $H=\{-1,1\}^n$. For integer vectors with coefficients bounded in
magnitude by $w$, their tree determines the signs of all $h\cdot x$ for $h\in H$
using $O(n\log(nw)\log |H|)$ successive comparisons. Here $w=1$ and $|H|=2^n$. A
zero sign is exactly a successful division, since the pieces have positive
lengths.

What would the Observer actually have to do at a node?

- A test of $h\cdot x$ compares the pieces with positive coefficients to those
  with negative coefficients.
- A comparison of $h\cdot x$ with $h'\cdot x$ uses the coefficients $(h-h')/2$.
  Each coefficient is $-1$, 0 or 1. Ignore the zero positions and compare the
  other two groups.

These are exactly the comparisons of §7.1. The roles at each node are fixed
before any lengths are supplied. At each terminal branch specify a division
whose sign there is zero, or the failure report if there is none. There is no
search through a list of signs at execution time. The tree argument supplies the
prescription. The Observer creates, imposes and reads according to that
prescription.

Combining the comparison bound with §7.2 gives, for both decision and search at
each fixed size,

$$
R=O(n^2\log n),\qquad F=O(n^3\log n),\qquad C=6.
$$

The depth is at most the work. The lower bound of §6.3 and this upper bound are
within a logarithmic factor for **reads** with these placement rules. There is a
larger gap for total work. A comparison can still require accumulating many
separate pieces.

### 7.5 What about NP?

With positive integers written in binary the classical decision problem is
PARTITION, which is weakly NP-complete
([MIT notes, §5.3.1](https://hardness.mit.edu/drafts/2025-01-29.pdf#page=139)).
The correspondence of answers is exact. Draw pieces proportional to the
integers. Conversely, clear denominators in the normalized rational lengths.
Scaling preserves every equality of shares.

There are two important distinctions about cost. The Observer starts with the
marks already placed. And §7.4 supplies a separate finite prescription for each
$n$. It gives no polynomial bound on the description of that prescription or on
the work of obtaining its next instruction from a varying problem size. A short
path through a tree can belong to a very large tree.

Thus these bounds do not give a uniform polynomial-time algorithm on binary
inputs. They tell us how many actions along a branch are sufficient once the
roles and prescription are fixed. The same distinction applies to the quadratic
lower bound, which concerns a particular class of geometric procedures.

## 8. Who placed the input marks?

### 8.1 A specified list of lengths

Start with two designated individuals A and E. Use AE as one unit. For this
construction the requested positive integer list is fixed in the prescription.
Write $N$ for its total, allowing a common factor here. Construct the successive
prefix lengths from A. The last endpoint will be B.

For a positive prefix length, begin with E for its leading binary one. For each
remaining digit reflect A across the current point to double the distance. For a
one, also take the midpoint of the doubled point and E and reflect A across that
midpoint. This adds one to the doubled distance. The doubled distance is at
least two so the midpoint operands are distinct.

Keep every mark. Whenever a target has already been made, use its existing role.
All these coincidences are determined by the specified list before the
construction begins. No test of identity or of vacancy is involved. Every mark
lies in the final closed segment AB. If there are $p$ fresh placements we obtain

$$
n-1\leq p\leq 3n\lfloor\log_2 N\rfloor,\qquad
(R,F,C)=(0,2p,p).
$$

The lower bound on creations follows just by counting the required individuals
starting from two. The upper bound is for this prescription. Even if only the
cut roles are passed to the solver, any additional individuals still present
count toward stock. Sections 3 and 7 work unchanged in their presence. A
combined run of this builder and §7.2 uses $2+p+6$ individuals.

### 8.2 Does preparing the input solve the problem?

If the prescription itself specifies the lengths, the answer could also be
specified in it. That experiment measures the cost of making a requested
configuration. It tells us little about discovering an answer on unfamiliar
data.

For a varying request, fix the number of binary positions for each of the $n$
positive integers, allowing leading zeros. Supply one flag per position as in
§4.4, now strictly inside AE, avoiding A and E. The two choices are strict
preferences for A or E. Read all $b$ flags. Each of the finitely many patterns
has a fixed continuation from §8.1. Ignore invalid requests under the positivity
promise. All constructed distances from A are at least one, so the flags are
safe. This particular preparation costs $b$ reads, $2p$ decisions and $p$
creations, with the flags included in initial stock.

A continuation allowed to keep that branch can already give the answer if we
prescribe the report there. This uses the same freedom to specify large finite
trees discussed in §7.5. An independent solver given just the ordered cut roles
must still work for every promised list. These are different experiments even
when their input drawings agree.

For example, the integer lists of §6.1 have $N=O((\ell+1)2^k)$ before reduction.
With $k-1$ and $\ell$ balanced, each can be constructed in $O(n^2)$ work from
two starting individuals. Yet for every fixed midpoint and reflection solver,
some member of that family forces $\Omega(n^2)$ reads if the solver must also
handle the intervening yes inputs. The lower bound uses the independent handoff.
A solver promised only the displayed family could answer no immediately.

## 9. One algorithm for every number of pieces

If we know how to compare two groups, what tells us which pieces to compare
next?

An instruction to go left on a tie and right otherwise is already a permitted
continuation of a paid read. We needn't pay anybody to invent that instruction.
But "use the next division" still needs an implementation. Here is one finite
rule for all $n$. We will count even the work of finding the next cut. We won't
need to know $n$ in advance.

### 9.1 How to find the next piece

Keep A and B and the given group of internal cuts. We can ignore the supplied
order. Here and below all numbers describing positions are in the drawing with A
at 0 and B at 1. Section 9.4 constructs the fixed marks.

Start at A. With the current endpoint at $x$, reflect the mark at 8 across that
endpoint into Q. In the drawing $Q=2x-8$.

For each internal cut Y, ask which of Q and the mark at 8 it favors. It favors 8
exactly when $y>x$. To test whether Y is the **first** such cut, for each other
internal cut Z ask both of the following.

1. Does Z favor 8 over Q?
2. Does A favor Z over Y?

Keep Y if it passed its own test and no Z answered yes to both questions. There
is at most one success, and none if we have passed all the internal cuts. This
is the
[finite group rule](../algorithm/the_cost_of_an_algorithm.md#26-procedure-and-run).
The second loop ranges over distinct slots of the original group. We never test
two references for identity. Even at the current cut the first question has
three distinct participants.

Let $m=n-1$. Asking every listed question, even when some could be skipped,
costs exactly

$$
B_m=m+2m(m-1)=2m^2-m
$$

reads per scan. All the tests refer to the same stationary positions. The
prescription uses only the successful role or the all-failed branch after the
scan. Moving Q to the next endpoint costs two imposed decisions.

### 9.2 How to remember choices with Change

Keep two stacks of choices. One records the pieces selected so far. The other
counts how many initial choices we are replacing. We give the implementation
because the cost of looking up those choices matters.

For a stack, take five fixed individuals at consecutive positions. Use the
middle one as a local origin, so the five are at $-2,-1,0,1,2$ in local units.
Put a working individual X midway between 0 and 1 for an empty stack. With the
first choice exposed, represent a stack by

$$
v(\varnothing)=1/2,\qquad v(bw)=(2-b-v(w))/2,\quad b\in\{0,1\}.
$$

Every value lies strictly between 0 and 1. Ask X which of 0 and 1 it favors. A
tie means empty. A preference for 0 means the exposed choice is **one**. A
preference for 1 means **zero**.

For either update, first reflect X across the local origin into a scratch
individual J. Then do one of the following.

- To put $b$ on top, place X midway between J and the fixed mark at $2-b$.
- To remove a known top choice $b$, reflect the fixed mark at $b-2$ across J
  into X.

The first instruction gives the displayed recurrence. The second sends $v$ to
$2-b-2v$, its inverse. The choice selects one of two fixed marks already
present. No arithmetic on positions occurs in the procedure.

J lies strictly between $-1$ and 0. Its first position comes from outside that
interval. Each update changes X, since repeated inspection and inversion
distinguish all distinct finite stacks. Hence the next reflection also changes
J. No other individual occupies either open interval. This implementation of a
stack needs one read to inspect, and two Changes with four imposed decisions to
put on or remove a known choice. Exact Similarity allows arbitrarily close
distinct positions.

### 9.3 Count through the divisions

Keep the last piece for Bob. Each other piece can go to Alice or Bob. The
exposed choice of the first stack is for the first piece, one for Alice and zero
for Bob. Missing choices at the far end mean zero. The empty stack therefore
starts with everything assigned to Bob.

Keep Y at 4 plus Alice's current total, initially 4. To give her a piece from L
to V, put H halfway between Y and V and reflect L across H into Y. To take a
piece back, exchange L and V in those instructions. In either case return H to
its starting place at $-4$. These three Changes use six decisions. The first two
are precisely the addition in §3.2 or its inverse. While working, H is strictly
between 2 and 3. On subtraction the old total includes the positive piece being
removed. Y remains in $[4,5)$ because Bob keeps the last piece.

Start each increment at A with Q at $-8$ and the second stack empty.

1. Find the next internal cut by §9.1. If none succeeds, report no. Otherwise
   the piece runs from the current endpoint to the successful cut. Move Q to use
   that cut as the next endpoint.
2. Inspect the first stack. Remove its exposed choice if present. On **one**,
   take this piece back from Alice, put a zero on the second stack and repeat
   step 1 from the new endpoint.
3. On **zero or empty**, give the piece to Alice and put a one on the first
   stack. Reset Q by reflecting 8 across A. Inspect the second stack,
   transferring a zero at a time to the first until a tie says the second is
   empty.
4. Ask A which it favors, Y or the individual at $-4.5$. A tie means Alice has
   exactly half. Report yes and retain the first stack if a witness is wanted.
   Otherwise start the next increment.

For example, with four pieces the successive choices, written in piece order and
showing missing zeros, begin

$$
000,\quad100,\quad010,\quad110,\quad001.
$$

Going from $110$ to $001$ takes back the first two pieces, gives Alice the third
and restores two zeros above the new one. In §1 the first success is $011$. The
last piece stays with Bob, so the names of the recipients are exchanged from the
table.

To prove the procedure, number the choices from the exposed end, starting at
zero. Give a one at place $i$ weight $2^i$ in the proof. If $j$ initial ones are
removed before the next zero, the decrease is $2^j-1$ and the increase is $2^j$.
Thus every completed increment advances by one. The only failed scan occurs on
carrying past all $m$ ones. Every nonempty subset of the first $m$ pieces occurs
once unless a tie stops the run earlier. Exactly one side of any successful
division omits the last piece. This proves termination and correctness on the
whole family.

The decision report uses two terminal branches. For search at variable size we
specify the output as the designated stack, with the above padding convention.
It can be read independently, inspecting and removing at most $m$ choices and
using the other stack to restore them if desired. The two endpoints and the cut
group still identify all the pieces. A request for a separate flag at each piece
would require a different output construction. The count of distinct terminal
reports in §5.1 concerns its original report convention.

### 9.4 Exactly what was created?

Make the following eight individuals in order. Each row uses two decisions in
addition to a creation.

| Role or position  | Placement             |
| ----------------- | --------------------- |
| 2                 | Reflect A across B    |
| Y, initially 4    | Reflect A across 2    |
| 8                 | Reflect A across Y    |
| $-2$              | Reflect 2 across A    |
| H, initially $-4$ | Reflect A across $-2$ |
| $-5$              | Reflect B across $-2$ |
| $-4.5$            | Bisect H and $-5$     |
| Q, initially $-8$ | Reflect 8 across A    |

Reflect $-5$ across 2 to make 9. Extend 8 and 9 by reflecting the earlier mark
across the later one, continuing up to 21. These thirteen placements are a fixed
instruction list. Use 12 and 18 as the two local origins of §9.2. Use the
individuals initially at 15 and 21 for the two scratch positions. Create the two
empty stacks by bisection.

This gives $C=23$ and $F=46$ before the first scan. The cursor stays in
$[-8,-6)$, the stacks work above 8 and all the active positions of H and Y are
clear of the landmarks and the input. No further creation is needed. Peak stock
is $n+24$.

### 9.5 Count all the actions

Let $a$ count additions to Alice's share, $l$ the removals and $p=a+l$ the
number of assignment changes, including any final carry. Write $z$ for zeros
transferred back from the second stack, $e$ for times the first stack was empty
at step 2 and $f$ for the indicator of a final failed scan. The costs on this
run are

$$
\begin{aligned}
R&=(p+f)B_m+p+z+2a,\\
U&=8p-2e+a+4z,\\
F&=46+2U,\qquad C=23.
\end{aligned}
$$

There are $p+f$ scans, $p$ first-stack inspections, $z+a$ second-stack
inspections including the empty ties, and $a$ tests of the total. Each changed
piece costs one cursor update, three updates of the sum and its helper, and two
updates for each stack operation. There is always one push and a pop except when
the first stack is empty. Each completed increment resets Q. Each transferred
zero requires a pop and a push.

## 10. How do the counter's costs relate to each other?

### 10.1 Which run costs the most?

Take $n-1$ pieces of length one and a last piece of length $n$. Even if Alice
gets every piece except the last, Bob still has more. The counter tries every
division and finishes with a carry past the last internal cut.

Every no input of this size follows the same counting sequence. On a yes input
the counter stops at the first successful test in that sequence. The successful
cut roles in a scan depend only on the order of the cuts, and every scan asks
all its questions. Thus **the same no input attains the worst case for all three
action counts**. This is why we can add the individual worst-case counts to get
the worst-case work here.

Write $m=n-1$, $a=2^m-1$ and $B_m=2m^2-m$ as in §9. The counter makes $a$
completed increments, each adding one piece to Alice's share. Every piece given
to Alice is eventually taken back, so $l=a$ and $p=2a$. The final failed scan
gives $f=1$. Two counts in §9.5 need more care.

- The first stack is empty at step 2 exactly when the carry reaches a previously
  unused position. This happens on reaching each of $1,2,4,\ldots,2^{m-1}$ for
  the first time. On the final carry all $m$ positions are present and the
  failed scan stops us before another inspection. Thus $e=m$.
- Each removal puts one zero on the second stack. The last carry removes all $m$
  ones without transferring those zeros back. All earlier zeros were
  transferred. Thus $z=a-m$.

Substituting into §9.5 gives the following exact costs on the bare input.

| Quantity              | Worst case             |
| --------------------- | ---------------------- |
| Similarity reads $R$  | $(2a+1)B_m+5a-m$       |
| Changes $U$           | $21a-6m$               |
| Imposed decisions $F$ | $46+42a-12m$           |
| Creations $C$         | $23$                   |
| Sequential work $W$   | $(2a+1)B_m+47a+69-13m$ |
| Peak stock $S$        | $n+24$                 |

For example, on lengths $1,1,1,4$ we have $m=3$, $a=7$ and $B_m=15$. The fifteen
scans take 225 reads. Another 32 reads inspect the stacks and test the total.
The counter makes 129 Changes. Including setup, it uses 257 reads, 304 imposed
decisions and 23 creations, for 584 actions with 28 individuals present at the
end.

### 10.2 How many reads go with the imposed decisions?

Isolate the number of completed increments in two ways.

$$
R-B_m+m=(2B_m+5)a,\qquad F-46+12m=42a.
$$

Eliminating $a$ gives an exact relationship between the worst-case costs of this
procedure.

$$
42(R-B_m+m)=(2B_m+5)(F-46+12m).
$$

As the number of pieces grows, $B_m=\Theta(n^2)$ and $a$ grows exponentially.
Consequently

$$
F=\Theta(2^n),\qquad R=\Theta(n^2 F),\qquad W=\Theta(n^2 2^n).
$$

Why does the ratio grow? Changing a piece's assignment takes a bounded number of
placements. Finding that piece by §9.1 tests each candidate against every other
candidate. That scan accounts for the quadratic factor. A different way of
selecting the pieces could change the equation.

### 10.3 How much work can proceed at once?

During a scan the cursor and every cut stay fixed. All $B_m$ reads can occupy
one layer. Even if we do every other action one at a time, this gives the
following upper bound on depth.

$$
D\leq (2a+1)+W-(2a+1)B_m=49a+70-13m.
$$

For a lower bound, follow Y. Each assignment change uses the preceding total to
place H and then uses H to change Y. On failure the $2a$ updates of Y form a
chain. So $D\geq 2a$. Together the bounds give

$$
D=\Theta(2^n),\qquad F=\Theta(D),\qquad W=\Theta(n^2 D).
$$

The **average parallelism** of this run is $W/D=\Theta(n^2)$ actions per layer.
The scan layers contain most of the work. A layer changing the total may have
very little work for other workers.

Suppose we supply $q\geq1$ workers, each able to perform one action per round.
Let $T_q$ be the fewest rounds needed to schedule this run. Both $D$ and $W/q$
are lower bounds. Doing a scan in $\lceil B_m/q\rceil$ rounds and every other
action sequentially gives

$$
T_q\leq (2a+1)\lceil B_m/q\rceil+W-(2a+1)B_m.
$$

Hence $T_q=\Theta(2^n(1+n^2/q))$. With $n^2$ workers the run takes $\Theta(2^n)$
rounds. Adding more workers cannot remove the successive updates of the total.

All these relationships describe the counter after the input has been supplied.
Its 23 helpers suffice because Change lets the Observer store a growing list of
choices by moving the same individuals. The model counts individuals and imposes
no minimum separation. The work of this one algorithm gives an upper bound for
the task. Whether every solver needs that much work is a separate question.

## 11. Can one procedure find the short tree?

Yes. We can even find a tree of minimum depth among the tests below. We pay
dearly for finding it. This construction is useful for separating two questions.
How many comparisons of the pieces are needed? How much work does the procedure
do altogether?

### 11.1 A finite list that suffices for all lengths

Allow the sign tests of §7.4 with coefficients in $\{-1,0,1\}$. They include the
tests for all proposed divisions. We want to find a tree correct for infinitely
many possible ratios.

It suffices to test the tree on the positive integer lists

$$
1\leq a_i\leq n!\qquad(1\leq i\leq n).
$$

Here is why. Take the signs of all the tests at any promised input. For each
zero sign require the corresponding linear form to be zero. For each strict sign
orient the form to be positive and require it to be at least 1. Include
$x_i\geq1$ for each piece. Scaling the input up sufficiently satisfies every
constraint.

Minimize $\sum_i x_i$ subject to these constraints. A minimum exists since we
can restrict the sum to be at most that of any feasible point, giving a closed
bounded set. Among the minimizers take one with the greatest number of
independent tight rows. There must be $n$ such rows. Otherwise there is a
nonzero direction that preserves all their equalities. Small movements in either
direction are possible, so the sum must stay constant along that direction. Move
until a new constraint becomes tight. This happens since the minimizers are
bounded. The new row is independent of the earlier tight rows, a contradiction.

The resulting square system has coefficients of magnitude at most one and right
sides zero or one. By Cramer's rule, multiplying the solution by the absolute
determinant gives positive integers, each bounded by $n!$ by expansion of its
numerator determinant. All signs persist. Thus every input has a representative
on the list with exactly the same answers to every permitted test, including
every possible witness test.

This argument supplies a stopping bound for a finite enumeration. The Observer
never solves a real optimization problem or recovers the integer lengths of the
actual input.

### 11.2 Choose the next comparison

Keep a record of which tests of the actual pieces we have made and the signs we
received. A row of the finite list survives if it agrees with every entry. Given
a remaining depth $d$, perform this search.

1. If a single report works for all surviving rows, return it. Try the failure
   report by checking that no row has any balanced proposal. Try each witness by
   checking it on every surviving row. An empty branch accepts any report.
2. Otherwise, if $d=0$, declare that this depth is insufficient.
3. Try each of the $3^n$ coefficient lists in a fixed order. For each possible
   sign append the test and that sign to the record, try the same search with
   depth $d-1$, then undo the append. If all three searches succeed, return this
   test. If no test works, declare the depth insufficient.

Induction on $d$ proves that success is equivalent to existence of a tree of
depth at most $d$. A common report gives a leaf. Otherwise a tree must start
with one of the tests, and all three continuations must fit. The representative
argument makes the same tree correct on the promised inputs.

Start at depth zero and increase the allowance until the search succeeds. Trying
every division guarantees termination independently of the sharper theorem in
§7.4. If a test is returned, perform it by §7.1, append its actual sign and
repeat the search with one less layer available. Only the chosen branch needs to
be recovered. The work of searching the other branches when selecting the test
has already been incurred.

### 11.3 What does that search use?

Count the cuts by §9.1, putting one tally on a stack per piece, including the
final piece ending at B. To execute a coefficient list, scan the input again in
order and remove one coefficient at a time from a working copy. A fixed
continuation remembers the current sign and the first endpoint of the current
run of equal nonzero coefficients. On a change of sign or reaching a zero,
finish the old run at the preceding endpoint by §7.1. Finish any last run at B.
Thus a list takes $O(n^3)$ work to apply, including the scans. Keep 8 and Q
alongside the six helpers of §7.2. The stack landmarks can start at 10, beyond
the six helpers and the cursor marks. Make 9 from $-5$ and 2 as before.

Here are details of the control work. Generate the rows one by one. A row
counter has $n$ fields each running from 1 through $n!$. For the test and
witness lists use fields with three and two values respectively. Advance the
last field, carrying on overflow. Rewind a list by transferring it to a second
stack. A saved search level needs the test under consideration, the next sign to
try and a return instruction from a fixed finite list. Keep those records on a
stack, removing the most recent one first. To check a row, scan the saved tests
against it, replacing the temporary copy of each field after use.

All integer fields can be written in binary, with separators distinguished by
fixed length codes. Addition and subtraction scan the digits with one carry or
borrow. A signed sum can instead accumulate the two nonnegative totals
separately and compare them. Multiplication for the factorial uses shifted
copies and addition, once per multiplier digit. The lengths of the integers are
$O(n\log n)$ since the largest totals are at most $n\cdot n!$. The search uses
polynomially many digits at any one time when $d$ is polynomial in $n$. Even
scanning all the saved digits for each field access costs only polynomial work
per row and test. Two stacks suffice to scan a string in both directions by
moving a choice from one to the other. A fixed number of such strings, with
records separated on them, suffices for the loops just given. Each inspection,
push and pop expands by §9.2. Additional stacks use disjoint copies of its fixed
six consecutive landmarks. The number of additional individuals is constant in
$n$ in this exact model.

### 11.4 What did we gain?

Let $d_*$ be the first sufficient depth. By
[the comparison tree theorem used in §7.4](https://arxiv.org/pdf/1705.01720#page=7),
$d_*=O(n^2\log n)$. A depth $d$ search visits at most
$\sum_{j=0}^d(3\cdot3^n)^j$ nodes. At each node, checking reports by enumeration
costs at most $(n!)^n 2^n$ times a polynomial in $n$ and $d+1$. Repeating the
search for successive depth limits and along the actual path adds only a
polynomial factor. Consequently this one procedure has the bounds

$$
\begin{aligned}
\text{comparisons of two groups of pieces}&=O(n^2\log n),\\
R+F+C&\leq 2^{O(n^3\log n)},\qquad C=O(1).
\end{aligned}
$$

The first line counts only the final comparisons of §7.1. It excludes even the
reads for finding the pieces. The second line includes all the searches, storage
operations and placements. On a no input, the last search returns the failure
report. To establish it, the enumeration in §11.3 must pass through all $(n!)^n$
rows, testing which ones survive. Even if the earlier searches stop at the first
available test, this last scan alone outgrows the work bound of §10. This
expense belongs to our method of finding the instructions. We have no proof that
every method incurs it.

## 12. What have we proved about the task?

### 12.1 A different algorithm can win at each cutoff

For decision, let $W_P(k)$ be the worst work of procedure P on all promised
inputs with between two and $k$ pieces. Use
[the definition in How to Find Bounds](../bounds/how_to_find_bounds.md#22-the-order-of-the-quantifiers),

$$
W^*(k)=\inf_{P\ \mathrm{correct\ at\ every\ size}} W_P(k).
$$

The procedure eligible at cutoff 20 must also work with 21 pieces. But the
procedure chosen to minimize the cost at cutoff 21 may be different. Section 7.4
alone did not meet the first requirement. We can now meet it.

Fix $k$. Write the finite trees of §7.4 for sizes 2 through $k$ into one
prescription. Include §9 as a continuation for larger sizes. To reach the right
instructions, first make 2, 4, 8 and Q as in §9.4. Scan for successive internal
cuts by §9.1, stopping at the first failed scan or on finding the $k$th internal
cut. At most $k$ successful cut roles need to be retained. Since $k$ is fixed,
give each one its own destination in the prescription. A success advances to the
next scan instruction. A failure after $j$ successes leads to the tree for $j+1$
pieces, with all the cut roles bound in order.

On finding a $k$th internal cut the size exceeds $k$. Reset Q, finish the setup
of §9.4 and run the counter. On the smaller branch use 4 as one of the parked
helpers of §7.2. Construct the left base and the other three parked helpers. The
unused marks at 8 and Q are clear of all those operations. In either case all
placements are midpoints and reflections. The larger branch uses at most 23
extra individuals and the smaller one uses eight.

On the measured inputs, dispatch costs $O(k^3)$ reads and $O(k)$ imposed
decisions, including setup. The fixed trees cost $O(k^2\log k)$ further reads
and $O(k^3\log k)$ further decisions. This proves a **task upper bound** with
simultaneous budgets

$$
R=O(k^3),\qquad F=O(k^3\log k),\qquad C\leq 8
$$

on the measured inputs. The same procedure is correct at all larger sizes. We
have used the convention that the finite prescription and its fixed roles are
not supplied as data to be read at execution time. Their description can grow
enormously with the chosen cutoff. All input-dependent selection of roles was
charged.

### 12.2 What is still missing?

Here are the proved bounds on the minimum worst-case decision work through $k$
pieces. The lower bounds are from §§5–6. The upper bound is from §12.1.

| Permitted procedures                                  | Lower bound          | Upper bound    |
| ----------------------------------------------------- | -------------------- | -------------- |
| All elementary procedures                             | $\Omega(k^{4/3})$    | $O(k^3\log k)$ |
| Bounded decisions per placement, at least two allowed | $\Omega(k^2/\log k)$ | $O(k^3\log k)$ |
| Procedures always working on the line                 | $\Omega(k^2/\log k)$ | $O(k^3\log k)$ |
| Midpoint and reflection placements                    | $\Omega(k^2)$        | $O(k^3\log k)$ |

Even the last row leaves a gap. Also, an upper bound on $W^*(k)$ needn't be
attained by one procedure at every cutoff. In §12.1 a different finite
prescription was allowed for each $k$. To prove that **one** algorithm has
polynomial work we would need a fixed P and constants $K,d$ with
$W_P(k)\leq K k^d$ for every $k\geq2$. Section 9 gives one algorithm with an
exponential bound. Section 11 finds short comparison trees and pays for finding
them. We have proved neither existence nor impossibility of a single
polynomial-work solver.

## 13. How much work can a cheap input leave?

### 13.1 Which cost are we measuring?

Suppose I tell you it took me at most $b$ actions to make the line. How much
work can I leave you by handing over just the cuts?

Use
[the three tasks](../relationships/the_costs_of_construction_execution_and_verification.md#21-three-tasks)
of the relationships paper. Here is the experiment for this section.

- **Construction.** Start with A and E one unit apart as in §8.1. A request $D$
  specifies positive integer lengths in that unit. Keep A and E fixed, use A as
  the first cut and extend toward E. Let $I(D)$ be the least work of a fixed
  prescription for that request using midpoints and reflections. Allow Change
  and additional individuals. Every fresh placement costs three actions and
  every update costs two.
- **Execution.** Give a new Observer just the designated cuts, with the promises
  of §2.1. Let $E(b)$ be the minimum worst-case decision work on the inputs
  arising from requests with $I(D)\leq b$.
- **Verification.** Give another Observer the same cuts and a proposed report.
  Let $V_{\mathrm{answer}}(b)$ measure checking a yes or no report. Let
  $V_{\mathrm{split}}(b)$ measure checking a specified division as in §3. We
  will also check the actual stack produced by §9 in §14.

These are separate experiments. All choices of scale that give the same input
ratios are indistinguishable at the handoff. Construction helpers are counted
where they exist. We are measuring the later stages on the cuts alone. Section
14 counts a continuous run on which the helpers remain present.

As in
[§2.3 of the relationships paper](../relationships/the_costs_of_construction_execution_and_verification.md#23-measuring-one-cost-against-another),
$b$ selects tests for the proof. The decision algorithm and the checker of a
binary report must be correct at **every** size and on inputs of any
construction cost. Neither receives the budget or the request. For
$V_{\mathrm{split}}$ we take the worst over specified assignments of the minimum
for each assignment, with correctness required on all lengths of that size. This
last convention prices the arithmetic of a given division. It supplies the
choice of roles in the prescription.

If $p$ placements are fresh and $u$ are updates, their cost is $3p+2u$ before
any reads. Even if E is a cut we need $n-1$ new individuals. Thus, writing $N$
for the requested total in units of AE, §8.1 gives

$$
3(n-1)\leq I(D)\leq 9n\lfloor\log_2 N\rfloor,\qquad
n\leq 1+\lfloor b/3\rfloor\quad\text{when }I(D)\leq b.
$$

The factor three in the lower bound uses the specified placement rules. With
arbitrary elementary construction the stock argument alone gives
$n-1\leq C_I\leq W_I$.

### 13.2 Two meanings of verification

If the proposal is the report "yes", checking it decides the problem. For "no",
exchange acceptance and rejection. Conversely a decision procedure can redirect
its terminal branches for either proposed report. Here the report selects one of
two specified entry branches. The checker must handle false reports as well.
Hence

$$
V_{\mathrm{answer}}(b)=E(b).
$$

In fact the feasible budgets agree for reads, imposed decisions, creations,
depth and peak stock, with the same restrictions on both tasks.

For a specified division, $t\leq n-1\leq b/3$ switches suffice to describe it.
Section 3 gives one read, at most $2+4\lceil b/6\rceil$ imposed decisions and at
most three creations. For the reverse bound make an even number of equal pieces
by extending the first unit with successive reflections. This costs exactly
$3(n-1)$. Assign the pieces alternately. Every one of the $n-1$ cuts is a switch
on this successful proposal, so §4.1 requires $3(R_V+F_V)\geq n-1$ even for
helpers off the line. Taking the largest even $n$ in budget proves

$$
V_{\mathrm{split}}(b)=\Theta(b).
$$

Thus the cost of checking the answer to "does a division exist?" can behave
differently from the cost of checking the division someone hands us.

### 13.3 A lower bound on execution without restricting the solver

We need a cheaply constructed input on which the solver has to work. The equal
pieces above have many solutions. Breaking the proposed one needn't break the
others.

Why not substitute $n=1+\lfloor b/3\rfloor$ into §6.5? The piece bound lets us
apply an **upper** bound to every input in budget. To use a lower bound we would
have to put its hard inputs inside the budget. Even for two pieces there are
infinitely many rational ratios, while at any fixed cost only finitely many
ratios can be forced by a sequence of midpoints and reflections from A and E.

Take $r\geq2$ pieces per person in §5.1 and alternate them. Use the lengths
$r,1$ repeated $r-1$ times, followed by $r,1+r(r-1)$. This forces the
alternating division up to exchange. The total is $2r^2$.

First extend the unit ruler to $r$. To add a known length $d$ to a prefix $x$,
bisect the individuals at $x$ and $d$ and reflect A across that midpoint. The
new position is $x+d$. As in §8.1, wire in an existing role whenever the
specified construction has already made a target. If $x=d$, use that mark itself
as the midpoint. Each addition costs at most two placements. Build the first
$2r-1$ prefixes this way. Also make the multiples of $r$ through $r^2$ by
repeated addition, and double $r^2$ for the last endpoint. At most

$$
(r-1)+2(2r-1)+2(r-1)+1\leq 7r
$$

fresh placements suffice. The construction costs at most $21r$. Yet §5.2 gives
$3(R_E+F_E)\geq2r-1$ on this very input. Choosing $r=\lfloor b/21\rfloor$ for
sufficiently large $b$ proves $E(b)=\Omega(b)$. It also gives a common example
where the decision and an independent check of its unique division both require
at least linear work in $b$.

### 13.4 Reuse the ruler to separate construction and decision

Can finding the answer require **more** work than constructing the input? For
solvers using midpoint and reflection placements, yes. We can improve the
construction bound in §8.2 by changing the proportions of the family in §6.

Choose $p\geq1$, put $\ell=2^p$ and take $k=p+1$ in §6.1. Then $G=4\ell$ and
each of the $\ell$ variable pieces can independently have any even length from 2
through $2\ell$. There are $\ell^\ell$ lists.

1. Construct the unit ruler through $2G-2=8\ell-2$. It contains the endpoints of
   the binary pieces and the next piece of length $G$. It also contains every
   length we might need to add.
2. For each specified variable piece use the two placements of §13.3 at most
   once each. The current endpoint is now $y=2G-2+V$, where $V$ is the sum of
   the variable lengths.
3. Reflect the ruler mark $2G-6$ across that endpoint. This finishes the segment
   because $2y-(2G-6)=y+(V+4)$.

Thus every list has a construction with

$$
R_I=0,\qquad C_I\leq(8\ell-3)+2\ell+1=10\ell-2,\qquad
F_I=2C_I,\qquad W_I\leq30\ell-6.
$$

We specified a different list of operands for each request. Reading a variable
request in binary would itself involve $p\ell$ choices for the variable pieces
using $p$ digits per piece. We are comparing the work of making a **specified**
arrangement with the work of discovering a property of an unfamiliar
arrangement.

All these instances have answer no. They still need distinct records by §6.3
because the solver must work on the intervening yes inputs. If $r_E$ bounds the
reads on these instances, then

$$
9^{r_E}\geq\ell^\ell,\qquad r_E\geq\ell\log_9\ell.
$$

Take the largest power of two $\ell\leq b/30$. Then $\ell>b/60$. For this class
of solvers, some input constructible in at most $b$ actions requires
$\Omega(b\log b)$ **reads alone**. On each of these inputs every specified
division can be checked in $O(b)$ work. None will pass. Checking the report that
none will pass is as hard as decision.

### 13.5 How can an unrestricted solver avoid all those reads?

We can force a trade-off **on exact requests**, even when helpers leave the
line. We will vary some individual cuts independently while keeping their
neighbors fixed. A read can narrow the possible positions. A construction can
use a still unknown cut as an operand and carry its position into later work.

Put $m=2^p$ for $p\geq1$. In §13.4 replace the variable pieces by $m$ pairs.
Give pair $j$ the lengths

$$
2x_j,\quad G-2x_j,\qquad G=4m,\qquad
x_j\in\{1,\ldots,m\}.
$$

Now $V=mG$ is fixed. Only the cut inside each pair varies. The rest of the
construction is unchanged. For each pair use at most two placements to add
$2x_j$ from the ruler. To reach the next pair boundary reflect the preceding
boundary across the current one, using $G-2$ as the first predecessor. Reuse any
already constructed position. Including the last reflection this gives

$$
C_I\leq(8m-3)+3m+1,\qquad R_I=0,\quad F_I=2C_I,\quad W_I\leq33m-6.
$$

Every list has answer no by parity. But replacing even one $x_j$ by $a+1/2$
between successive choices gives a yes input. Take the piece of length $G$, all
paired pieces except the first of pair $j$, and binary pieces totaling $2(a+1)$.
The excess in §6.1 is zero. The other cuts can stay exactly where they were.

For any correct solver there is a run on one of the no lists for which

$$
pm\leq 4R+F+pH,\qquad H\leq\min(m,2F).
$$

Here $H$ counts the distinct variable cuts actually mentioned by **imposed**
elementary decisions. We count the individual operands inside the half-distance
question. Other Collection procedures are expanded as in §2.3. $H$ is a property
of this run, with no additional action for inspecting it.

#### Keeping several inputs possible

For each parameter keep a consecutive block of $2^e$ integer choices, initially
$e=p$. Keep **all** real values between its extreme choices in the proof. We
require a common history at every rational tuple in this product, with all
helpers at the same positions throughout the product. Track the sum of the
exponents. It starts at $pm$. A halving keeps the first or last half of the
integer choices and all values between the new extremes. The discarded gap
between the halves lets us avoid a tie.

A free creation can be put outside the input, avoiding all occupied positions.
At a placement with imposed decisions, fix every variable cut mentioned in them
to one surviving integer choice. This loses at most $p$ per previously unfixed
cut. Each elementary decision mentions the placed individual and at most two
others. Take a permitted placement on a surviving integer tuple. All specified
answers persist as the other cuts vary. There is at most one possible collision
with a varying cut, since the pair interiors are disjoint. One halving avoids
it. A singleton cannot collide since the placement was feasible. If a Change
must alter a distance, that too persists. A change of either endpoint distance
is already a witness. If both are preserved, all distances to the input line are
preserved, so any witness must be another fixed helper. The history argument of
Appendix A now applies at every surviving rational tuple.

#### A read costs at most four halvings

In a drawing each elementary read compares two distances, one possibly halved.
Only the still varying cuts have variable positions. They move in disjoint
intervals on the line. Treat singletons as fixed.

If the subject varies, each varying alternative stays strictly to one side of
it. Its distance is strictly monotone in that alternative throughout the
product. If the subject is fixed, even off the line, its distance to a varying
alternative turns only at the subject's projection. Use at most one halving of
that alternative to stay on one side of the turn.

For a strictly monotone alternative, temporarily substitute a value in the gap
between its two halves. First make the answer at this value constant by treating
the remaining variables in the same way. Then keep the half that preserves a
strict answer, or either half if the temporary answer was a tie. This costs one
halving of that alternative. These substitutions are in the proof only.

Once the alternatives are fixed, a varying subject has a squared distance
difference of degree at most two, including the factor $1/4$ for a half-distance
question. If identically zero, keep everything. Otherwise at most two roots can
obstruct a constant strict sign. Of four disjoint quarter blocks at least one
avoids both roots. With fewer than four choices we can keep a singleton,
allowing its actual answer. Thus a varying subject costs at most two halvings
and its two alternatives at most one apiece. A fixed subject costs nothing and
its alternatives at most two apiece.

Follow the common answer. The process terminates since the surviving integer
tuples form nested nonempty subsets of a finite set. An infinite history would
be a permitted infinite run on one of them. At termination no block can contain
two integers. Otherwise the same no report would also apply to the intervening
yes input. The sum of the exponents has fallen to zero. Charging at most four
per read, one per constrained placement and $p$ per cut used in a specification
proves the inequality.

Take the largest power of two $m\leq b/33$. On this family, leaving any fixed
positive fraction of the variable cuts out of the specifications forces
$\Omega(b\log b)$ Similarity decisions in the worst case. In particular a solver
with $F=o(b)$ needs $\Omega(b\log b)$ reads. For total work $O(b)$ the run above
must use all but $O(b/\log b)$ of these cuts in imposed decisions. When it does,
the term $pH$ can pay the entire left side. We have not proved that carrying
those positions forward settles the question cheaply.

### 13.6 How much precision does construction force?

Here is an upper bound using the construction cost itself. Fix a cutoff $b\geq3$
for the proof, with the construction rules of §13.1. Use a finite prescription
with that cutoff built in. It must remain correct when the input costs more.

In the builder's drawing the greatest absolute position starts at one. A
midpoint cannot increase it. A reflection can at most triple it. Hence the
requested total $N$ is at most $3^b$. In the solver's drawing with AB normalized
to one, the difference of the two shares in any division is either zero or has
absolute value at least $1/N\geq3^{-b}$. This gives a minimum gap without
finding a common measure.

#### Reaching the ordered roles

Use the ordered roles of §2.1. Make 2, 4, 8 and Q as in §9.4. Starting at A, use
the first test of §9.1 on each internal cut to find out whether **any** is still
ahead. On success the next internal role exists. Use the supplied order. The
first success has a fixed continuation naming $P_1$, the second names $P_2$, and
so on through the $b$th. No instruction indexes a variable array. On finding $b$
internal cuts reset Q to $-8$ if needed and continue with §9. Otherwise take the
branch of the first failed scan, which specifies all the roles. Reset Q to $-8$
there too. Each advance uses the reflection in §9.1. This costs at most $b(n-1)$
reads and $O(b)$ placements. On the measured inputs $n-1\leq b/3$, so we always
reach the short branch. The order is important here. The slower scan in §12.1
also works without it.

#### Reading a cut at a fixed precision

Put $s=4b+5$. For each internal cut at $x$ obtain the first $s$ binary choices
of its position in AB. The following instructions explain exactly what this
means. Put a helper at $-x$ by reflection across A, then reflect it across 3 to
put Y at $6+x$. Alternate the following two steps, starting with the first.

| Y starts at | Ask A to compare Y with | Reflect across Y into its new position |
| ----------- | ----------------------- | -------------------------------------- |
| $6+z$       | $-6.5$                  | $e$                                    |
| $12+z$      | $-12.5$                 | $18+e$                                 |

Here $e=0$ if A favors Y, and $e=1$ otherwise, including a tie. To avoid using
the individual being changed as an operand, use **two** alternating individuals
for Y, one in each range. The new position is respectively $12+2z-e$ or
$6+2z-e$. Thus $0\leq2z-e<1$ and induction puts $x$ in a specified interval of
width $2^{-s}$. The answers select the continuation. There is no arithmetic
instruction on a supplied number.

Here are details ensuring that the placements are legal. Make 3 by reflecting B
across 2, then $-2,-3$ by reflection across A. Reflect A, $-2$ and $-3$ across 8
to make 16, 18 and 19. Reflect 8 across B and B across $-3$ to make $-6,-7$.
Reflect 16 across 2 and 19 across 3 to make $-12,-13$. Bisect each negative pair
for the two comparisons. The working ranges $[6,7)$ and $[12,13)$ are clear.
After using a source, park it at $-14$ or $-15$ by reflecting 2 or 3 across
$-6$. Thus even a periodic sequence of answers never requires a Change to the
same position. Park the last result too. Successive $-x$ positions are distinct
in $(-1,0)$. Every comparison costs one read. Every reflection or midpoint costs
two imposed decisions, including parking, plus a creation on first use.

#### Deciding from the answers

In the proof substitute the left endpoints of the intervals for the internal
cuts, keeping A and B exact. For each division the resulting signed difference
of shares is within $\epsilon=2n\,2^{-s}$ of the true one, since each piece
length changes by at most $2\,2^{-s}$. In the fixed finite tree label each
answer history as follows.

- If no division has estimated difference within $\epsilon$ of zero, report no.
- Otherwise select one such division in the prescription. Check it exactly by
  §3. If it succeeds, report yes. On failure check all remaining divisions by §3
  until one succeeds or all fail.

The labels are fixed before execution. There is no search of an uncharged table.
The exact checker can reuse 2 as its base. It uses $(1,2)$ and $(2,3)$ for its
two helpers because the chosen share is proper. Between checks park them at
$-16,-17$ by reflecting 2 and 3 across $-7$.

This procedure is correct even outside the budget. Inside the budget,
$2\epsilon<3^{-b}$ since $n\leq b+1\leq2^b$. Every selected division must
therefore balance exactly. We pay for at most one exact check there. With
$m=n-1$ there are $n$ scans, $s$ reads per cut and at most one final read. The
four initial placements, $m$ advances, reset and twelve further landmarks cost
$17+m$ placements. Each cut adds $2s+3$, including parking. If a check is
needed, choose the side omitting the last piece. It has at most
$\lceil m/2\rceil$ runs. Including its two parking moves, the simultaneous
budgets are

$$
\begin{aligned}
R_E&\leq m(n+s)+1,\\
F_E&\leq2(19+m(2s+4)+2\lceil m/2\rceil),\\
C_E&\leq 16+3+2=21.
\end{aligned}
$$

Thus $E(b)=O(b^2)$. The cutoff can change the finite prescription. This is a
bound on the task minimum through a budget, with the same convention as §12.1.

### 13.7 The bounds together

The table gives bounds on the minima through the construction budget with the
builder of §13.1. The quadratic upper bounds use §13.6.

| Stage and restrictions                                               | Lower bound       | Upper bound |
| -------------------------------------------------------------------- | ----------------- | ----------- |
| Check a specified division                                           | $\Omega(b)$       | $O(b)$      |
| Decide, or check a binary report, with arbitrary elementary actions  | $\Omega(b)$       | $O(b^2)$    |
| Decide, or check a binary report, placing by midpoint and reflection | $\Omega(b\log b)$ | $O(b^2)$    |

With arbitrary elementary **input construction** the lower-bound examples remain
available. The tripling argument need no longer apply. Substituting $n\leq b+1$
in §12.1 still gives $O(b^3\log b)$ for decision. Checking a specified division
still costs $O(b)$ by §3.

For the **particular counter** of §9 the work as a function of the construction
budget is much larger. Return to the original construction rules of §13.1. Put
$m=\lfloor b/3\rfloor\geq2$. Make $m$ consecutive units, then reflect E across
the last mark. The final piece has length $m-1$ and the whole length $2m-1$ is
odd. This is a no input with the largest permitted piece count, made in exactly
$3m$ actions. The worst counts of §10 increase with $m$. Substituting gives the
tight bounds

$$
R_E,W_E=\Theta(b^2 2^{b/3}),\qquad
F_E,D_E=\Theta(2^{b/3}),\qquad C_E=23.
$$

Here one algorithm is used for every budget. Section 12.1 allows a different one
to win at each cutoff.

## 14. Can we check what the counter actually supplied?

### 14.1 Leave the choices and clear the evidence

If the counter reports a division, its first stack records the pieces going to
Alice. Why not just inspect Y? A dishonest proposal could leave Y at $4.5$ and
change the choices. The verifier must establish the connection between the
choices and the length.

Use §8.1 or another builder that leaves all its individuals in the closed input
segment. Keep them and count them. The counter works unchanged because its scans
range only over the designated internal cuts and its placements are outside AB.
We will reuse its 23 helpers. The verifier receives the fixed landmarks and the
initial working positions of §9.4, except that the first stack may contain any
proposed word of length at most $m=n-1$. No promise of balance or of a correct
solver is passed along.

Here is how to arrange this handoff after a successful run. H is already parked,
Q is at $-8$ and the second stack is empty. Restore Y to 4 by reflecting A
across 2. Restore the first scratch individual to 15 by reflecting 13 across 14.
Restore the second one to 21 by reflecting 19 across 20 if the carry stack was
used. A fixed continuation distinguishes the first increment from later ones.
Only on a first-increment success has the second scratch individual never moved.
Thus the handoff costs two Changes then and three otherwise. The first stack is
untouched.

The reset positions are part of the conditions of the verification task. Someone
may replace the proposed word. We assume the other working positions are
supplied as specified. Checking an untrusted arrangement of the entire workspace
would be another task.

### 14.2 An independent stack verifier

Inspect the first stack. Reject an empty proposal. For a nonempty proposal at
$12+v$, reflect that point across 14 into the second scratch individual, then
reflect the result across 17 into the second stack X. The positions are

$$
16-v,\qquad 18+v.
$$

The first lies strictly between 15 and 16. The second differs from the previous
empty position because $v\neq1/2$. The next use of the scratch individual in
§9.2 takes it into $(17,18)$. Thus we can inspect and remove choices from the
copy while preserving the proposal.

Start at A. Inspect the copy. For each exposed choice find the next cut by §9.1,
advance Q and pop the choice. For a one, add this piece to Y by §9.3, including
the return of H. For a zero, leave Y alone. When the copy is empty the missing
choices and the last piece all belong to Bob. Ask A about Y and the mark at
$-4.5$. Accept exactly on a tie. By induction Y is 4 plus the sum of the
selected pieces already passed. This argument works even if the counter would
have reported another division or none at all.

Suppose the proposal contains $d>0$ choices of which $h$ are ones. The checker
uses

$$
\begin{aligned}
R_V&=d(B_m+1)+3,\\
U_V&=2+3d+3h,\qquad F_V=2U_V,\qquad C_V=0.
\end{aligned}
$$

There is one inspection of the original, $d+1$ of the copy, $d$ scans and one
last test. Copying takes two Changes. Each cursor advance and pop takes three
together. Each added piece takes three more. An empty proposal costs just one
read.

This single verifier uses $O(n^3)$ work even on false proposals. For $m$ unit
pieces followed by one piece of length $m$, only the all-ones word works. It is
the last word tried. The counter takes $\Theta(m^2 2^m)$ work, and the checker
takes $\Theta(m^3)$ on the result. In fact the final overflow on a no input
would add only $O(m^3)$ work to the counter. Both procedures see the same cuts.
The difference comes from how many times they have to find a piece. The fixed
proposal of §3 would have just one switch in this example. Its one-read shortcut
already knows which cut to use.

Here $I(D)=3m$ by successive unit reflections and one final reflection of A
across the last unit mark. Thus the worst work of **this stack verifier**
through construction budget $b$ is $\Theta(b^3)$, even on proposals actually
returned. We have not proved cubic work necessary for this representation.

### 14.3 How much of the search does the checker repeat?

On **any successful run**, let $a$ be the number of the first successful
increment. The proposal is the binary expansion of $a$ in piece order, starting
at the low end. Thus $d=1+\lfloor\log_2 a\rfloor$ and $h$ is the number of ones
in that expansion. The first stack grows by one place precisely when an
increment first reaches a new high position. So $e=d$ in §9.5. Of the $a$
additions, $h$ remain in the final share. All removals have had their zeros
transferred back. Hence $l=z=a-h$ and $p=2a-h$.

Substitution in §§9.5 and 14.2 gives

$$
\begin{aligned}
R_E&=(2a-h)B_m+5a-2h,\\
U_E&=21a-12h-2d,\\
W_E&=(2a-h)B_m+47a-26h-4d+69,\\
W_V&=d(B_m+7)+6h+7.
\end{aligned}
$$

The counter scans once for each of $2a-h$ assignment changes. The checker scans
just $d$ times. Since $1\leq h\leq d\leq a$ and $B_m\geq1$, the scans give
matching orders for the two work counts. In particular,

$$
\frac{W_V}{W_E}=\Theta\left(\frac{1+\log_2 a}{a}\right).
$$

When the first try succeeds, both procedures find one cut. When the last try
succeeds, the checker follows a list of just $m$ choices after the solver has
tried $2^m-1$ lists.

If the builder spends $W_I$ and the handoff of §14.1 takes $j$ Changes, the
whole run costs $W_I+W_E+2j+W_V$. The cost of handing over the proposal is
included even though the checker creates no individuals.

### 14.4 Check a binary report with the same individuals

Suppose the verifier gets just a yes or no report and the initialized workspace.
Restore both stacks to empty before handing it over.

- On success use §14.1 and also reset the first stack by bisecting 12 and 13.
  This takes three Changes in all on a first-increment success and four
  otherwise.
- On failure Y is back at 4 and the first stack is empty. Reset Q, restore the
  second stack by bisecting 18 and 19, and restore both scratch individuals.
  This takes four Changes.

Now execute §9 from its first scan. Compare the terminal answer with the
proposal by the fixed continuation for that proposal. The second run acts on the
same cut roles from the same initial positions, so it repeats exactly the first
run's reads and updates. It saves all 23 creations and 46 earlier setup
decisions.

Let $(R_I,F_I,C_I)$ be the builder's counts, $(R_E,F_E,23)$ the counter's counts
including setup and $j$ the number of reset Changes. For this procedure the
combined costs are

$$
\begin{aligned}
R&=R_I+2R_E,\\
F&=F_I+2F_E-46+2j,\\
C&=C_I+23,\\
W&=W_I+2W_E-69+2j.
\end{aligned}
$$

With two starting individuals this gives $S=2+C_I+23$. Relative to charging for
two complete setups, the saving is 63 actions when $j=3$ and 61 when $j=4$. The
verifier still discovers the answer independently. If the verifier may use the
solver's trusted terminal branch, it can judge either proposed binary report
directly. No reset or second run is then needed. The same branch alone cannot
tell us whether a different proposed division also works.

### 14.5 All three bills on the example

Return to the lengths $2,3,4,5$. Start at 0 and 1. Make 2, 3 and 4 by successive
reflections. Reflect 1 across 3 to get 5 and across 5 to get 9. Reflect 4 across
9 to get 14. The six creations and twelve decisions leave the five cut roles at
$0,2,5,9,14$. Keep all three bystanders.

The counter succeeds on increment six with $011$. In §9.5 we have $a=6$,
$l=z=4$, $e=3$, $f=0$ and $B_m=15$. The proposal has $d=3$ and $h=2$. Hand it to
the independent checker.

| Stage                                       | Reads | Imposed decisions | Creations | Work |
| ------------------------------------------- | ----- | ----------------- | --------- | ---- |
| Make the input                              | 0     | 12                | 6         | 18   |
| Find the division                           | 176   | 238               | 23        | 437  |
| Restore the workspace, keeping the proposal | 0     | 6                 | 0         | 6    |
| Verify the proposal                         | 51    | 34                | 0         | 85   |
| Total                                       | 227   | 290               | 29        | 546  |

The peak stock is 31 individuals. If we instead pass just the binary report and
check it independently by §14.4, the combined work is $18+2\cdot437-69+8=831$.
These are costs of particular procedures.

## 15. What is the least combined work?

### 15.1 When all three stages start afresh

Use the exact requests and test set of §13.1. Score the sum of the three
independent jobs on the **same** requested input. Only the cut configuration
passes to the solver. Only the cuts and a proposed binary report pass to the
checker. The checker has to handle either report but we measure it on the one
the solver actually gives. Each job starts with its own specified stock. This
measure adds work across separate experiments. The single-workspace experiment
was §14.

Let $J(b)$ be the least worst-case sum under these rules, allowing a fixed
constructor for each request as in §13. The solver and checker must each work on
the full family. Write $M(b)$ for the largest $I(D)$ through budget $b$. Section
13.2 gives $V_{\mathrm{answer}}(b)=E(b)$, and §13.7 gives finite budgets. Thus
the
[independent stage bounds](../relationships/the_costs_of_construction_execution_and_verification.md#33-what-does-a-binary-decision-cost-across-all-three-stages)
give

$$
\max\{M(b),E(b)\}\leq J(b)\leq M(b)+2E(b)\leq b+2E(b).
$$

Since $E(b)=\Omega(b)$ by §13.3, construction fits within a constant multiple of
decision work. Consequently

$$
J(b)=\Theta(E(b)).
$$

The same comparison holds within the midpoint and reflection class. It does not
give the exact sum of the three separate minima. Their worst cases could occur
on different inputs.

We can force both later jobs to be expensive **on the same input** in §13.4.
Write $L=\ell^\ell$. For either the solver or the independent checker of a no
report, at most $9^d$ of the $L$ inputs can have a record of at most $d$ reads.
Otherwise pad just those records and apply §6.3. Whenever $2\cdot9^d<L$, the two
sets of cheap inputs together miss some list. On that list the solver must say
no, and its correct report costs the checker more than $d$ reads too. The three
jobs together therefore cost at least $3(n-1)+2(d+1)$ on that list. This
argument needs the placement restriction for both later jobs.

### 15.2 Continue a specified construction

Allow the constructor for each exact request to specify the true binary report
at its terminal branch. Let the checker see that branch and either proposed
report. Reporting and checking now require no further actions. The minimum
combined work on that request is exactly $I(D)$ since we must still make the
cuts. Through budget $b\geq3$ the maximum of these minima is

$$
3\lfloor b/3\rfloor\ \leq\ M(b)=\max_{I(D)\leq b} I(D)\ \leq\ b.
$$

For the lower bound take $\lfloor b/3\rfloor+1$ unit pieces. Thus the order is
$\Theta(b)$. Compare this with the $\Omega(b\log b)$ lower bound for independent
jobs using midpoint and reflection placements. The per-request prescription
already specifies the lengths. We have yet to charge for learning a varying
request.

### 15.3 Exact minima for a request given as data

Here is a family where we can prove the exact saving without specifying the
answer separately for each request. Fix $m\geq2$. Supply A and E and one
protected flag strictly inside AE, off its midpoint. Both positions within a
half and the choice of half can vary. Make $m$ unit pieces followed by one more
piece.

| Flag favors | Last length | Total  | Answer |
| ----------- | ----------- | ------ | ------ |
| A           | $m$         | $2m$   | Yes    |
| E           | $m-1$       | $2m-1$ | No     |

The first case splits at the last internal cut. In the second, the total is odd
and all lengths are integers. All stages know this two-case promise. Only
construction gets the flag. Later stages receive the ordered cuts, including the
designated last internal mark. Use midpoint and reflection placements for
construction.

Extend the unit ruler through $m$. Read the flag once. Reflect the favored
endpoint across the mark at $m$. This gives exactly the requested endpoint. The
construction uses $(R_I,F_I,C_I)=(1,2m,m)$.

Why is every count necessary? The flag is strictly inside the first piece and
cannot serve as a cut. Starting with A and E we therefore need $m$ more
individuals and at least $2m$ imposed decisions. Before the first read every
constructed position is affine in the flag position, since both permitted
placements preserve affine dependence. With no read the designated endpoint
would be one affine function. Being constant throughout the left half would make
it constant on the right as well. This contradicts the two required endpoints.
Thus the first read is necessary on both cases.

A fresh solver asks whether the last internal cut favors A or B. A tie means
yes. A fresh checker uses that same question to judge either proposed report.
Each needs a read on both cases, since without a first read the report, or the
verdict for a fixed proposal, would be constant. The checker must reject a
substituted wrong report.

| What passes between stages                      | Minimum $(R,F,C)$ | Minimum work |
| ----------------------------------------------- | ----------------- | ------------ |
| Both later stages start afresh                  | $(3,2m,m)$        | $3m+3$       |
| Only one later stage must rediscover the answer | $(2,2m,m)$        | $3m+2$       |
| Both can use the construction branch            | $(1,2m,m)$        | $3m+1$       |

For the middle row, either the solver keeps the construction branch and the
checker starts afresh, or a fresh solver passes its trusted branch to the
checker. In the last row one procedure handles both requests. The very read that
chooses the last reflection also determines the answer. A proposed binary report
selects a fixed entry branch as in §13.2. If the proposal itself arrives as an
unread flag, its inspection is a further operation.

The flag remains present throughout. No helper creation is needed after
construction, so peak stock on this shared line is $m+3$. These exact minima use
the stated two-case promise. In the unrestricted problem, unequal lengths on the
two sides of the last cut say little about other possible divisions.

### 15.4 What is one retained answer worth to many readers?

I ask you to construct a line from a request I hand you. When you finish, a
hundred people will each have to decide whether it can be divided equally. How
much work could you save them by making one more mark?

There is a family on which we can prove that the saving grows with both the cost
of construction and the number of readers. We will pay for reading the request,
making the cuts, and writing and reading the extra mark. The readers can use
**all elementary placements**, including Change and placements off the line.

#### One request with many independent choices

Fix $m\geq1$. Supply A and E and $m$ distinct protected individuals strictly
inside AE. None ties between A and E. As in §15.3 only the constructor sees
these flags. Any pattern of preferences is possible. One prescription must
handle all patterns and every allowed position of the flags.

Use AE as the unit in the construction drawing. Make a first piece of length 2,
then $m$ pairs, then a last piece of length $4m$. For each pair its own flag
specifies which two lengths to make.

| Flag favors | First piece of pair | Second piece of pair |
| ----------- | ------------------: | -------------------: |
| A           |                   2 |                    2 |
| E           |                   1 |                    3 |

Each pair has the same total. Changing one flag moves just one internal cut. The
line has total $8m+2$, so each person needs $4m+1$. If every flag favors A then
all the pieces are even and no division works. If any flag favors E, give one
person the last piece and the length-one piece in that pair. This works however
many other pairs have changed.

For example, with three pairs the cuts can give us the following lengths.

| Request | First | Pairs               | Last | Answer |
| ------- | ----: | ------------------- | ---: | ------ |
| A, A, A |     2 | $(2,2),(2,2),(2,2)$ |   12 | No     |
| A, E, A |     2 | $(2,2),(1,3),(2,2)$ |   12 | Yes    |

All readers know this family and the roles of the cuts, including which piece is
last. They get no flags, unit, other helpers or branch history. Each starts
afresh at a fixed instruction and must independently report yes or no. We add
the work of $k\geq1$ readers on the **same** input. They can use different
procedures. No reader gets another's answer. This is total work even if all the
readings occur at once.

#### Paying for the extra mark

Read all $m$ flags. Reflect A across E to make 2. Extend by steps of two through
$4m+2$, reflecting the preceding point across the last one. This makes every
pair boundary and the ordinary middle of each pair. Where the flag favors E,
bisect the first half of that pair and designate this new cut instead. Keep and
count the old mark. Reflect 2 across $4m+2$ to make the last endpoint B.

If $h$ flags favor E, the builder has paid

$$
R_I=m,\qquad C_I=2m+2+h,\qquad F_I=2C_I,\qquad W_I\leq10m+6.
$$

The branch already determines the answer. To preserve it, create Z by reflecting
A across B for yes or the first internal cut across B for no. Both targets lie
beyond B. The extra bill is $(R,F,C)=(0,2,1)$. Supply the same designated role Z
in both cases. Each reader asks

$$
\sigma(A;B,(A,Z)).
$$

A tie means yes. In the construction drawing AZ is twice AB for yes and two
units shorter than twice AB for no. This is the elementary half-distance
question, so each reader pays exactly one read. Each must pay at least one
action since a fixed initial report cannot give both answers.

Without Z a reader can ask each middle cut whether it ties between its pair
boundaries. The first failure gives yes. All ties give no. This takes at most
$m$ ordinary reads and no placements.

#### Why every reader can be expensive on the same input

Take the all-A request. For each $j$ change just flag $j$ to favor E. The
resulting yes input differs from the no input at just the middle cut of pair
$j$. Its new position is $4j+3$ with $j$ starting at zero. These $m$ possible
new positions are distinct.

Fix any completed run of a correct reader on the no input. Try to repeat it on
each of the $m$ alternatives, keeping all helper positions, including their
successive positions after Changes. Cross an alternative off our list only when
we can no longer justify repeating the run.

1. For every read and every imposed decision cross off each pair whose middle
   cut occurs in the question. That costs at most three alternatives per
   elementary decision, including the operands of the half-distance question.
   Resolve compound questions as in §2.3.
2. For each new helper position cross off any alternative on which it would
   collide with the shifted cut. There is at most one.
3. For each Change keep a witness that some distance to a persisting individual
   changed. Such a witness exists for a nontrivial Change by the fixed scale and
   the representation theorem. If the witness is a variable middle cut, cross
   off its pair too.

On any remaining alternative the same read answers select the same instructions.
Each specified relationship still holds, positions are vacant, and each required
Change still changes a relationship. These drawings therefore give a permitted
run with the same no report. The reader would be wrong. The list must be empty.

Writing $U$ for the number of Changes on this run gives

$$
m\leq3(R+F)+(C+U)+U\leq5(R+F+C).
$$

Here $U\leq F$. We needed no bound on the dimension of a drawing or the number
of helpers. The argument applies to **every** run of **each** reader on this one
request. This lets us multiply the lower bound by $k$.

#### Minimum combined work

Let $J_0(m,k)$ and $J_1(m,k)$ be the least worst-case combined work with just
the cuts and with the trusted mark respectively. Construction alone needs at
least $m+1$ fresh individuals for the pair boundaries at $2,6,\ldots,4m+2$. None
is supplied. Thus

$$
\begin{aligned}
m+1+km/5 &\leq J_0(m,k) \leq 10m+6+km,\\
m+1+k &\leq J_1(m,k) \leq 10m+9+k.
\end{aligned}
$$

Let $b$ be the minimum worst-case work to construct the requested cuts from the
flags at this $m$. The construction bounds give $m+1\leq b\leq10m+6$. The same
order holds for the specified requests of §13.1 on this family, since specifying
the flags in advance can save the reads but cannot supply the missing
boundaries. Consequently

$$
J_0=\Theta(b+kb),\qquad J_1=\Theta(b+k).
$$

At $m=k=100$ the bare cuts require at least 2,101 actions including
construction. With the extra mark 1,109 suffice. The ratio of the minima has
order $\min(b,k)$. For one reader the order of the combined work stays linear in
$b$. Both $b$ and $k$ must grow for the factor to grow without bound.

#### What if the mark could be wrong?

The readers rely on a guarantee of the paid construction, just as in
[the preparation for repeated GCD checks](../gcd/the_cost_of_finding_the_gcd.md#103-can-we-prepare-once-for-many-independent-checks).
If someone can substitute either position of Z and each reader must still decide
correctly, keep the no mark fixed on every alternative in the proof. It lies
beyond the same endpoint B. The entire lower bound survives, **even on the
honest no case**. Ignoring Z recovers the upper bound.

The
[representation paper](../representation/the_cost_of_representation.md#7-when-does-conversion-pay)
asks when repeated readings pay for a conversion. Here the cuts are protected
and we pay for an extra individual. The saving depends on the construction
guarantee carried by that individual. We now drop the promise about the pairs.

### 15.5 Does the saving hold for general PARTITION?

Yes, for the varying binary requests of §8.2. We can let every piece vary
independently. The difficult part is the upper bound **without** the extra mark.
The test of the middle cut in each pair no longer solves the problem.

Fix a layout of $n\geq2$ fields of positive widths $w_1,\ldots,w_n$ and put
$s=\sum_i w_i$. The constructor receives $s$ protected flags as in §8.2. Field
$i$ requests any positive integer $a_i<2^{w_i}$. Repetitions and leading zeros
are allowed. The widths and the order of the roles are fixed in the
prescription. Only ordered cuts and, when promised, Z pass to a reader. As in
§2.2, a reader must decide PARTITION for **all** commensurable lengths of that
piece count, even if they cannot be represented in the chosen fields.

For each layout minimize the worst total work of one construction and $k\geq1$
independent decisions on the same request. Let $L_0(S,k)$ and $L_1(S,k)$ be the
maxima of these minima over layouts with $s\leq S$, respectively for bare cuts
and for cuts with the trusted Z of §15.4. Let $b_S$ be the corresponding maximum
for constructing just the cuts. Then

$$
\begin{aligned}
b_S &= \Theta(S),\\
L_0(S,k) &= \Theta(S+kS) = \Theta(b_S+kb_S),\\
L_1(S,k) &= \Theta(S+k) = \Theta(b_S+k).
\end{aligned}
$$

The constants are independent of $k$. Every list of at least two positive
integers occurs in this experiment. The lower bounds are worst cases over the
layouts and their contents. For example, with two pieces one read of the middle
cut always suffices however wide the fields are.

#### Making all the cuts in linear work

Read the $s$ flags. On each resulting branch build the **individual lengths**
from A before adding them to successive prefixes. This avoids writing the same
long prefix over and over again as in §8.1.

To add two known distances $u,v$ from A, reflect A across each endpoint to
obtain $2u,2v$, then take their midpoint. For equal distances the doubled
distance already gives the sum. Reuse all known positions as in §8.1. All new
positions are positive integers in the proof drawing, clear of the flags.

Starting from E, each further binary digit costs one doubling and at most one
addition of one. Allow four placements per digit and three per prefix. Thus
$p\leq4s+3n\leq7s$ fresh placements suffice. The bill is

$$
(R_I,F_I,C_I)=(s,2p,p),\qquad W_I\leq22s.
$$

At a leaf the requested list is fixed. Label it by whether any subset has half
its sum. For a trusted handoff designate the reflection of A or of $P_1$ across
B as in §15.4. If already present, use that individual. Otherwise make it for
three actions. Both choices lie beyond B and use the same role Z. The $k$
readers together pay $k$ reads. This proves $L_1(S,k)\leq22S+3+k$. All
request-dependent selection took place in the $s$ reads. The finite tree may
have exponentially many leaves.

#### How to recover the ratios from bare cuts

Imagine that the fields have widths 3, 5 and 2. The last piece could represent
1, 2 or 3. We have no way to tell which just by looking at that piece. But the
second piece divided by the last must have a denominator at most 3. This is
useful even when no one has supplied a unit.

Choose a field of least width $d$ as reference. Write $y$ for the actual length
of its piece. For a piece of length $x$ and width $w$, a possible ratio is $p/q$
with $0<p<2^w$ and $0<q<2^d$. Two different possible ratios differ by more than
$2^{-2d}$, since the absolute difference of their cross products is at least
one. We can therefore identify the ratio as follows.

1. Copy the two pieces to opposite sides as in §7.1. With AB drawn as one, this
   gives positions $2+x$ and $-2-y$.
2. Bisect toward 2 a total of $w$ times to obtain $2+x/2^w$. Keep this
   individual still.
3. Bisect the segment from $-2$ to $-2-y$. Ask A which it favors, the stationary
   individual or the new midpoint. Keep the half nearer $-2$ if A favors the
   stationary individual, and the farther half otherwise. Repeat for $w+2d$
   bisections in all.

On a fitting request $x/(2^w y)$ lies in $[0,1)$. The answers locate it in a
half-open interval of width $2^{-(w+2d)}$. Multiplying the interval by $2^w$ in
the proof gives width $2^{-2d}$ for $x/y$. At most one possible ratio lies
there. Each path has a fixed continuation for that ratio or for the absence of
one. Different fractions naming the same ratio are harmless.

#### What if the lengths do not fit?

The path could lead to a plausible but wrong ratio. Check each candidate $p/q$
by asking A to compare

$$
2+(q/2^w)x \qquad\text{and}\qquad -2-(p/2^w)y .
$$

Since $d\leq w$, both multipliers lie strictly between zero and one. Each
position takes at most $w$ bisections of the corresponding original segment,
with all choices fixed on this branch. A tie proves $qx=py$ exactly. If a
candidate is absent or fails, restore the workspace and use §7.1 to try all
divisions. This fallback never occurs on a fitting request.

After all checks succeed the branch determines every length divided by the same
positive $y$. Label it yes exactly when a subset of those ratios sums to half
the total. Rescaling shows that this answer is correct for the actual pieces. No
instruction asks for a number, computes a fraction or searches a table. The
choices and terminal reports are part of the finite prescription.

#### Paying for every bisection

Use the six helpers of §7.2. Before moving the one parked at 4, reflect A across
it to make 8. Reflect A, B, 2 and $-2$ across 8 to supply four more helpers
parked at 16, 15, 14 and 18. The same instructions restore them. Setup takes
eleven fresh placements.

Each bisection uses a parked helper. Keep the original copies of the pieces.
When an interior point ceases to be needed, park it again. At most two interior
endpoints and a new midpoint are needed on one side, and one retained point on
the other. Clear the first search before making the two exact multiples. The
interiors lie strictly in $(2,3)$ and $(-3,-2)$, clear of the original copies at
their respective outer ends, the input and the two copying midpoints. No Change
targets the individual's present position. The fallback has the six helpers of
§7.2 available with the other five parked out of its way.

Each piece costs four placements to copy both lengths and four to restore the
copying helpers. There are at most $w+(w+2d)+2w\leq6w$ further midpoint
placements and as many restorations. There are at most $w+2d+1\leq4w$ reads.
Thus for each reader on the measured requests

$$
R_E\leq4s,\qquad F_E\leq2(11+8n+12s),\qquad C_E\leq11.
$$

This gives $L_0(S,k)\leq22S+k(33+44S)$. Only midpoint and reflection placements
were needed for either upper bound.

#### Where the lower bounds come from

Use the layout with width 2 for the first piece and each of the next $2m$
pieces, and width $m+2$ for the last. It has $5m+4$ positions. All the requests
of §15.4 fit since $4m<2^{m+2}$. The prescription must also work for all the
other positive lists that fit.

Take $m=\lfloor(S-4)/5\rfloor\geq1$. On the single all-even request of §15.4 the
builder needs at least $m+1$ creations. Whatever the $k$ correct general readers
do, their restrictions to the pairs are correct readers of those inputs. The
replay argument applies to every run there. Consequently

$$
b_S\geq m+1,\qquad
L_0(S,k)\geq m+1+km/5,\qquad L_1(S,k)\geq m+1+k.
$$

This finishes the proof. Allowing arbitrary elementary placements cannot improve
these orders. If Z is subject to substitution as in §15.4, the bare lower bound
returns.

### 15.6 What if we know nothing about the request format?

Return to §13.1. No field widths or piece count are fixed for a reader. Each
algorithm must work at **every** size. Now $b$ bounds the least work $I(D)$ for
an exact request. The prescription for making the line can depend on that
request. Use the same midpoint and reflection construction rules in both cases,
including for the mark. Readers can use all elementary placements. Let
$T_0(b,k)$ and $T_1(b,k)$ be the least worst total work of construction and $k$
independent readers with the same two handoffs.

We still have a growing saving. For $m=\lfloor(b-6)/9\rfloor\geq1$,

$$
\begin{aligned}
M(b)+k &\leq T_1(b,k) \leq M(b)+3+k,\\
\max\{E(b)+k-1,\ m+1+km/5\} &\leq T_0(b,k) \leq M(b)+kE(b).
\end{aligned}
$$

For the first line use §15.2 and the same reflection for Z as in §15.5. Even if
a helper occupies its place, the exact prescription determines which individual
to designate. Dropping the designation leaves a valid construction of the cuts.
A reader starting at a fixed instruction has to do at least one action.

For the second line, one reader alone must pay at least $E(b)$ in the worst
case. The other $k-1$ must still act on that input. The specified constructions
of §15.4 cost at most $9m+6$ without the flag reads. This puts the common hard
input inside the budget. The upper bound uses a least-cost construction for each
request and repeats a best general solver for this cutoff.

It follows that $T_1=\Theta(b+k)$ and $T_0/T_1=\Omega(\min(b,k))$. The saving
therefore grows without bound when both parameters grow. The stronger statement
$T_0=\Theta(b+kb)$ for all $k$ is equivalent to $E(b)=O(b)$. Take $k=1$ for
necessity and use the displayed inequalities for sufficiency. Section 15.5 does
not settle this. For example, successive lengths $1,2,4,\ldots,2^{n-1}$ take
only linear work to construct by repeated doubling and prefix addition, but
their separate binary fields require quadratic total width.

### 15.7 Can we save work after the constructor has gone?

Suppose we already have just the cuts. We can pay to decide once and leave one
trusted flag. This works even if we have no construction history at all.

Let $H(b,k)$ be the minimum worst work of preparing such a flag from the cuts
and answering $k$ independent requests. Require the flag to favor A strictly for
yes and B strictly for no. Run a general solver once, then create a fresh
individual with that one preference. Each side has arbitrarily many available
positions even with all the solver's helpers present. Each reader asks the one
ordinary question. Conversely the preparation followed by that question is
itself a correct general solver. Thus

$$
E(b)+k-1 \leq H(b,k) \leq E(b)+2+k .
$$

If the same general solver is restarted independently $k$ times on bare cuts,
the optimal worst total is exactly $kE(b)$. The same expensive run can recur
each time. Different solvers need not attain their maxima together, which is why
§15.6 used a common hard input. For any one fixed algorithm, including the
counter, the same comparison holds with its own worst work in place of $E(b)$
for the repeated runs and the explicit upper bound. This last way of saving work
requires no list of answers prepared for a cutoff.

## 16. What does this tell us about task complexity?

### 16.1 Which question did we give the checker?

Suppose I hand you the cuts and say "yes". To catch me in a lie you have to
decide whether **any** division works. If I tell you which pieces to give Alice,
you can add just her runs and test the total. If that test fails you have
refuted my proposal. You may still have a yes input.

Keep the experiment of §13.1. Write $E_{\mathrm{mr}}$ for the least worst-case
decision work when the solver places individuals only by midpoints and
reflections. Sections 13.2 and 13.4 give

$$
V_{\mathrm{split}}(b)=\Theta(b),\qquad
\frac{E_{\mathrm{mr}}(b)}{V_{\mathrm{split}}(b)}=\Omega(\log b).
$$

The lower bound applies to **every** solver in this class, even if we choose a
different solver for each budget. The exponential work of the counter plays no
part in the proof. The linear bound for checking also holds within the class,
since §3 uses only these placements.

Here the proposed assignment selects the roles in the checking prescription. If
the choices arrive as marks that have to be read, those reads belong in the
bill. Section 14 gives $\Theta(b^3)$ for one procedure that checks a recorded
stack. We do not know the minimum for that task.

### 16.2 Can we see the difference on one line?

Yes. Fix a solver in this class and take the lists of §13.4 with $\ell=2^p$,
$p\geq1$. Choose a list on which that solver makes the most reads, say $r$.
Every list has answer no. Yet between two distinct lists there is a yes input,
and §6.3 forces distinct records. Hence

$$
2^{p\ell}=\ell^\ell\leq9^r\leq2^{4r}.
$$

On the chosen list let $i$ be the work of the ruler construction and $v$ the
work of checking **any one** specified division by §3.4. We have $i\leq30\ell$.
There are $\ell+p+3$ pieces, so the number of switches satisfies
$t\leq\ell+p+2\leq3\ell$. Thus

$$
v\leq6+4\lceil t/2\rceil\leq2t+8\leq10\ell,\qquad
p(i+v)\leq40p\ell\leq160r.
$$

Take the largest power of two $\ell\leq b/30$. Then $p=\Theta(\log b)$. On this
one line the solver spends at least $p/160$ times as much work on reads alone as
it takes to make the line and check a specified division together. The same line
works for every proposed division. All fail. This explains why the argument
gives no lower bound of this order for finding a division on inputs promised to
have one.

### 16.3 What survives the handoff?

With independent stages and a binary report, $J(b)=\Theta(E(b))$ even with
arbitrary elementary actions. We know this relationship while the order of
$E(b)$ itself remains open. With midpoint and reflection placements for both
later jobs, write the combined minimum as $J_{\mathrm{mr}}(b)$. By §§13.4 and
15,

$$
\frac{J_{\mathrm{mr}}(b)}{M(b)}
\ \geq\ \frac{E_{\mathrm{mr}}(b)}{M(b)}
\ =\ \Omega(\log b).
$$

The denominator is also the combined minimum when we can continue each specified
construction and trust its terminal branch. The saving depends on what the
constructor knew. It had a prescription for the exact list. For a varying
request the work of learning which list to make has to be counted, as the flag
example in §15.3 illustrates.

### 16.4 Do we need the placement restriction to separate the tasks?

With piece count as the measure, **no**. Sections 6.5–6.6 separate decision from
checking a specified division even if we let the solver force working
individuals off the line. Decision alone needs $\Omega(n^{4/3})$ elementary
Similarity decisions on some no inputs. Checking any specified division costs
$O(n)$ work there. This division of costs also holds for the search task that
must report failure on no inputs.

With the cost $b$ of constructing an exact input as the measure, we still have
only a linear lower bound for unrestricted decision. Section 13.5 shows what any
linear-work solver would have to do on the paired inputs. Almost every varying
cut would have to occur in its imposed decisions. Section 13.6 bounds the work
from above by $O(b^2)$ for the builder of §13.1. The neighborhoods of §6.5 can
contain rational inputs that take far more work to construct than their centers.
Proving that $E(b)/b$ tends to infinity would give a separation in this measure
too. Neither comparison settles the cost of finding a division on inputs
promised to have one.

### 16.5 How much did we write down?

A short path through a prescription can end in a report we worked out when
writing the prescription. How many such reports did we provide in §15.5?

#### What does the width measure?

For a positive integer $a$ the least binary field width is
$1+\lfloor\log_2 a\rfloor$. It is the least $w$ with $a<2^w$. Thus a request
$(a_1,\ldots,a_n)$ needs at least

$$
s_{\min}=\sum_{i=1}^n (1+\lfloor\log_2 a_i\rfloor)
$$

positions and fits in exactly that many when we choose the fields separately.
With a common field width $w$ the layout has $s=nw$ positions, including any
leading zeros. These counts omit separators because the layout itself is fixed
in advance. A varying layout supplied as data would require its own
representation and actions to read it.

In §15.5, $S$ is a **limit** on $s$ across layouts. It is separate from peak
stock. The orders $\Theta(S+kS)$ and $\Theta(S+k)$ are for the worst layout
through that limit. Substituting a particular list's $s_{\min}$ for $S$ does not
give the minimum cost of solving that list. Even choosing the widths after
seeing the list could give information to the reader.

#### A literal listing of the reader's reports

Choose the narrowest reference field as in §15.5 and let its width be $d$. Write
the two alternatives of each bisection question as left and right, with a tie
going right. For piece $i$ there are $w_i+2d$ such choices. Keep a separate
terminal report for every vector of these histories. Each exact check must
succeed to reach the report. A failed check or missing candidate leads to the
common fallback.

Here is one precise listing convention. Include a block with one binary position
per vector, in a fixed order. Use the candidate ratio for each history, putting
zero in place of a missing candidate when compiling unused positions. Write yes
exactly when a subset of these ratios has half their sum. A path that gets to
its report has already verified all the ratios, so its bit is correct even
outside the layout. The positions specify the terminal instructions on the
branches. There is no action that looks up a variable address in a supplied
table.

The number of positions in this block is exactly

$$
T=\prod_i 2^{w_i+2d}=2^{s+2nd},\qquad 2^s\leq T\leq2^{3s}.
$$

The last inequality uses $nd\leq s$. This counts just the reports. It omits the
instructions for the questions, placements, exact checks and fallback. It also
reserves positions for histories that cannot occur.

How much of this growth can we see on actual inputs? Use widths $1,v$ with
$v\geq1$ and give the reader pieces proportional to $1,a$ for every
$1\leq a<2^v$. The first piece serves as reference. The second ratio is exactly
$a$. The same history cannot recover two different ratios. Thus $2^v-1$
different histories actually reach their reports.

Yet only $a=1$ gives yes. With any two pieces we can just ask whether the
internal cut ties between A and B. Counting histories of a particular procedure
gives no lower bound on the description needed by a different one.

#### Which complexity question does this answer?

The counter of §9 has one fixed prescription. Section 10 gives its worst work
$\Theta(n^2 2^n)$ on bare cuts. The ratio reader has linear work in $s$ on
fitting inputs, with a prescription chosen for the layout. We have priced one
literal block in that prescription. We have no proof that all linear-work
readers need that many instructions.

The distinction matters for the classical problem in §7.5. Checking a specified
split, deciding from ordered cuts and deciding from a varying binary request
have different starting conditions. The split specifies the choices of pieces.
The cuts carry length relationships. The binary request must be read. A claim of
membership in P would require a single polynomial-time decision algorithm in the
classical input and cost model. Even a uniform bound on Observer actions would
require a cost comparison between the models to give that conclusion.

Within this paper we can ask a precise question using
[§6.7 of The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md#67-how-much-can-a-fixed-prescription-contain).
Keep the all-size task of §12.1 fixed. Are there constants $\ell,K,d$ such that
for every cutoff $N$ some correct procedure with description length at most
$\ell$ uses at most $K(n+1)^d$ work through **each** piece count $n\leq N$? A
positive answer would give one polynomial-work procedure for all piece counts.
Section 12.1 supplies no common description limit, and §15.5 fixes the layout.
Neither resolves this question.

## 17. What remains open?

1. Can we improve the unrestricted $\Omega(n^{4/3})$ lower bound of §6.5? Can a
   solver save work by using many imposed decisions in one placement?
2. Can a solver using midpoints and reflections reuse partial sums between
   comparisons well enough to approach quadratic **total work** with bounded
   additional stock? How does the answer depend on the stock cap?
3. Does the depth bound of §4.3 survive for arbitrary elementary constructions?
   What can be achieved with only one or two helpers?
4. Can one finite procedure achieve polynomial work at all sizes? Can we improve
   the bound of §10 without having to search for a short tree? How much does the
   minimum through a cutoff change if we also bound the length of the fixed
   prescription? In §16.5, how small can the description be while retaining
   linear work on every fitting input?
5. What does it cost to supply **exactly** the cut individuals with no
   additional stock left over? Which representations preserve the bounds when we
   charge for preparing them?
6. Does $E(b)/b$ tend to infinity with arbitrary elementary placements? Can we
   prove the separation even when the solver uses every varying cut of §13.5 in
   a placement? Can one finite procedure attain the linear cost of §15.5 across
   all layouts, including the work of discovering the layout?
7. Can a single verifier for the stack of §14 achieve linear work at every size?
   What combined minimum is possible when the verifier can reuse helpers but
   must check arbitrary proposals independently?

## Checks

The [Lean project](lean/README.md) checks the arithmetic of the walks, the
switch count given coverage, uniqueness of the forced division and the
separation and counting arguments of §6 given the geometric interpolation
condition. For the unrestricted bound it checks the rational slice, separation
of the boxes given open connected projections, dimension recurrence and finite
trade-off inequality given the component bound. The construction and count of
those projections are proved in Appendix A. Lean also checks the stack
equations, the counter's increments, overflow and total flips, the cost
identities of §10 and the logic of extending a procedure past a cutoff. The
[placement check](check_partition.py) exercises the two verifiers, comparisons
and lower-bound examples. The [counter and tree check](check_uniform.py)
executes §9 and checks the run and worst-case costs of §§9–10 against the
recorded actions. It also finds trees for two and three pieces by §11, follows
them on the line and tests the switch to the counter on four pieces. The
geometric history arguments, grid reduction and translation of the search into
Observer actions are given in the paper.

The [stage checks](check_stages.py) exercise the constructions of §13, the
precision bound and exact fallback of §13.6, the workspace reset, independent
decisions and stack verification on true and false proposals, and the two
requests of §15.3 and the flags, cuts and extra mark of §15.4. The Lean project
also checks the ruler arithmetic, read bounds given separation, stack copy, cost
identities and affine obstruction used in these sections, and the inequality of
§16.2. For §§13.5–13.6 Lean checks the loss in the sum of exponents given the
per-step bounds, the position and interval recurrences, and the precision and
selection inequalities. The geometric arguments giving the per-step bounds and
the implementation of the fixed continuations are in the text.

For §15.4 the [Lean proof](lean/README.md#repeated-decisions-on-the-same-cuts)
derives the partition criterion, constructs the inputs and both readers, and
replays runs on alternate inputs. It proves finite bounds on the least combined
budgets for the described builders, including the numerical separation with a
hundred readers. The lower bounds also apply to other builders by counting the
required fresh boundaries.

For §15.5 the [ratio proofs](lean/README.md#general-binary-requests) cover
identification of requests, construction of prefixes, separation of ratios,
correctness on successful paths and success on every fitting input. The
[execution checks](check_ratios.py) exercise the workspace, including parking,
and test the fallback on lengths outside the fields. The implementation of the
finite branches, transport of the pair lower bound to general readers and the
comparisons of minima in §§15.5–15.7 are in the text.

For §16.5 the [listing proof](lean/PartitionListing.lean) checks the minimum
field widths, constructs the literal report block, counts its positions and
verifies its reports. It proves that the two-piece requests reach distinct
histories and checks the simpler decision criterion.

## Appendix A. Counting runs that can leave the line

### A.1 What we must count

Use the $\ell$ parameters and open boxes of §6.5. Suppose every run at every
rational point in those boxes has $R+F\leq q$ and $F\leq f$. We can take
$f\leq q$. We need only **one** possible run near some point of each box.
Correctness on the intervening rational yes inputs is required even if their
cost is much greater.

Serialize independent actions as in
[the algorithm paper, §3.4](../algorithm/the_cost_of_an_algorithm.md#34-independent-actions).
Each placement specifies one new position. Keep a variable for it until that
individual changes, retaining the old variable for earlier questions. Use the
[history argument](../bounds/how_to_find_bounds.md#81-drawing-a-whole-history)
to draw all stages together. Place A at zero and the end of the first piece at 2
on the first axis. The remaining input positions are affine functions of the
parameters. This fixes the scale even as the last endpoint varies.

At a creation with no imposed decisions we may select a free place on the
negative half of this axis. Give successive such creations successive disjoint
open intervals there, for example $(-2j,-2j+1)$ for $j\geq1$. Finitely many
occupied places cannot exhaust an interval. Use one scalar variable for each. We
will remove unused variables before counting.

### A.2 How many directions can we need?

Start the drawing in dimension one. At a placement with $m\geq1$ imposed
decisions in current dimension $a$, add one direction if $a<2m+2$, and otherwise
keep the dimension. Embed earlier positions by appending zero when necessary.

Adding one direction always suffices for one new position. Align the unchanged
individuals and rotate the component of the new position perpendicular to their
affine span into the available space. For a Change the old position of the
changed individual need not be preserved as an operand of the new specification.
Whether the complete system changed can be witnessed by a changed distance to a
persisting individual, since the fixed endpoints pin the scale.

Why can we stay in the same dimension when $a\geq2m+2$? Each elementary decision
mentions at most two **other** individuals. Keep the projection of a feasible
new position on the linear span of these at most $2m$ vectors, and the length of
its perpendicular component. All specified comparisons survive. If that length
is zero we already have the position. Otherwise the possible perpendicular
components in our drawing form a sphere of dimension at least one. Avoid
finitely many collisions. If a Change has to alter a distance, keep one witness.
Equality to its old distance excludes at most a proper hyperplane section of
this sphere. Indeed the squared distance on the sphere is affine in the
perpendicular component. If it were constant at the old value on the whole
sphere, the witness would lie in the reference span and the original feasible
position could not change that distance either.

Call the final dimension $d$. After $u$ imposed decisions the invariant is
$a^2\leq4u+3a$. At an increase $2a+1\leq4m+3$, which proves the next inequality.
Hence $d\leq3+2\sqrt f$. Also $d\leq2h+2$ if each $m\leq h$. We can take the
largest dimension used among the selected runs. No limit on what the solver can
require has been imposed.

### A.3 Which equalities determine a placement?

Write $y$ for its position. Every imposed tie has the form

$$
\alpha\|y\|^2+b\cdot y+c=0
$$

with constant $\alpha$, $b$ linear in earlier positions and $c$ quadratic in
them. This follows by expanding squared distances, including the factor $1/4$
for the half-distance question. If some $\alpha$ is nonzero, normalize the first
such equation and subtract multiples of it from the others. There remains at
most one sphere equation $\|y-o\|^2=\rho$, with $o$ linear and $\rho$ quadratic,
together with linear equations in $y$.

Keep a maximal independent selection of the linear rows, written $By=g$. For now
work on a small open patch of earlier histories where this rank is constant and
the ties are consistent. The next section justifies that choice. There are three
descriptions.

1. With no sphere use $By=g$ alone.
2. If the sphere cuts the affine space in positive radius, use $By=g$ and the
   sphere equation. Their gradients in $y$ are independent since $y-o$ has a
   nonzero component along the kernel of $B$.
3. At zero radius the only possible point is the orthogonal projection of $o$
   onto that affine space. Use $By=g$ and $y=o+B^T\lambda$. These determine
   $y,\lambda$ uniquely since $BB^T$ is invertible. Keep the sphere equation
   aside for now.

The last case also handles a zero-dimensional affine space meeting the sphere.
Empty row lists are allowed. In every case the equations retained have full row
rank in the new variables. Remember full row rank for the matrix of gradients in
cases 1 and 2, and for $B$ in case 3, by adjoining a right inverse $Z$ with
equation $BZ=I$ or its gradient equivalent. For a matrix with $j$ rows this adds
at most $dj$ variables. These equations also have full row rank in the variables
of the inverse, because each column can be mapped onto an arbitrary column. The
inverse is a witness in the proof, never an operation supplied to the solver.

### A.4 Why can we count open sets?

Begin in one box with an open patch of input parameters. At every step maintain
a nonempty open patch in the solutions of the retained equations. All required
equalities hold on the patch. All strict conditions hold there too. The
projection to the input parameters is open. In particular, histories with
rational inputs are dense in this patch.

A read either has a strict answer somewhere, in which case shrink to a patch
with that answer, or it is tied throughout. For a free creation use A.1. For an
imposed placement choose a point of maximal linear row rank on the current
patch. A nonzero minor keeps that rank constant on a smaller open patch. Every
history over a rational input here has a feasible extension by the rules for a
procedure and A.2. The omitted linear rows are therefore consistent throughout
the patch by continuity. For example, evaluate them at the particular solution
$B^T(BB^T)^{-1}g$.

If there is a sphere, subtract the squared distance of its center to the affine
space from $\rho$. This continuous quantity is nonnegative by the same density
argument. Restrict to where it is positive if possible. Otherwise it vanishes
throughout. Take a feasible extension over a rational input in the resulting
patch. Retain the equations of A.3 at this extension. All omitted ties hold on
the resulting local family. Keep strict imposed answers, distinctness and any
required change of distance by shrinking the patch around the extension.

Here is the justification for openness at each step. By the real analytic
implicit function theorem the independent rows solve for some of the **new**
variables in terms of the preceding ones and the remaining new variables
locally. Thus projection to the preceding history is open. The rank witnesses
satisfy the same property. Induction gives the claim about projection to the
input. This process terminates. Each prefix is possible on a rational input in
the box, so it cannot exceed the decision budget. Between reads all instructions
are fixed, and an infinite sequence without a read or a stop would violate
termination on such an input.

We now have a local family ending at a no report. We must count families without
counting our arbitrary choices of neighborhoods. Use the retained equations
globally, with the same strict conditions, including positive parameters. **Drop
the box** and all auxiliary neighborhood restrictions. Take the connected
component containing a small connected part of the final patch. The successive
full rank conditions hold everywhere on it. Consequently it is a real analytic
manifold and its projection to the parameters is open. Every omitted equality,
including any read tie, holds throughout this component. Its polynomial vanishes
on a nonempty relatively open part, so the real analytic identity theorem
applies. Equivalently, the points where it vanishes on a neighborhood form an
open and closed set in the component. At a limit point all derivatives in local
coordinates vanish by continuity, and the convergent power series is zero.

The projected set is therefore open and connected. At every rational point in it
the recorded instructions still give a legal no run. Only at these rational
points do we use the correctness requirement. This proves exactly the property
used at the wall in §6.5.

### A.5 How do we count collisions without charging for unused stock?

A free creation whose initial position never enters any elementary question or
decision and is never changed can be omitted from the drawing. It can always be
restored in its assigned interval, avoiding the finitely many positions taken
over the whole history. Such a point on the input line is never essential as the
witness of a Change. Preserving distances to both fixed endpoints preserves
distances to every point on their line. Retain the old position whenever a free
individual changes, even if no earlier read used it. There are at most $3q+f$
retained free positions. Forgetting the others projects an open patch to an open
patch, since they were independent scalar variables subject only to strict
conditions. Their creations still count in $C$.

We need every pair of coexisting individuals to be distinct. Listing a separate
strict inequality per pair would be expensive in the proof. Project all position
versions onto one scalar using a linear functional whose first coefficient is
one. Choose it to separate every distinct pair of vectors in the chosen history.
This avoids only finitely many proper hyperplanes. The inputs and retained free
positions already have fixed relative order. Insert the at most $f$ imposed
positions one at a time in that order, allowing a position to join an equal
group when the versions never coexist.

Put a threshold strictly between successive groups. Require each projection to
be between the thresholds bounding its group, omitting the outside bound on each
end. We need no equality within a group. No coexisting positions are in the same
group. These strict conditions therefore suffice. The functional and thresholds
are additional variables with open choices. They preserve the patch and the
projection argument of A.4. For each required nontrivial Change also retain one
witness and the sign of its squared distance difference.

### A.6 The count

There are at most $3^q$ read records by the stopping argument of §6.3. Each
fixes the instructions, including the versions used in all questions. Put
$H=n+6q+6$. There are fewer than $H$ retained positions counting the inputs. For
each placement using $m$ decisions there are at most $2^m$ row selections and
three cases in A.3. Each insertion has at most $2H+1$ choices. A change witness
and its sign have at most $2H$ choices. Together these give at most $H^{10f}$
additional records. Choosing the coordinates of a projection or a right inverse
does not create another record.

For clarity, put $L=n+q+fd$. We use the following generous bounds on the numbers
of real variables.

| Variables                                         | Upper bound |
| ------------------------------------------------- | ----------- |
| Input parameters and retained free positions      | $4L$        |
| Imposed positions, multipliers and right inverses | $3L$        |
| Projection coefficients and thresholds            | $8L$        |
| One variable per strict condition                 | $40L$       |

For the second row the total numbers of linear multipliers and independent
gradient rows are each at most $f$. For the third row there are at most $n+1+5q$
position versions and $d$ projection coefficients, with $d=1$ if $f=0$. The last
row covers positivity, two interval bounds per free position, at most two
threshold tests per version, the strict elementary answers and one witness per
Change. The input order follows from positivity.

All retained equations have degree at most two. Encode each strict condition
$P>0$ of degree at most two by $Pz^2=1$ with its own variable $z$. The real zero
set projects onto the desired set, so it has at least as many connected
components. By
[Milnor's Theorem 2](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Milnor1.pdf)
a zero set of degree at most four in $M$ real variables has at most
$4\cdot7^{M-1}\leq8^M$ components. We can take $M\leq64L$. Multiplying by the
record count gives §6.5. All the added variables and signs are devices for
bounding the number of possible histories. The only Similarity decisions in the
count are those actually read or imposed.
