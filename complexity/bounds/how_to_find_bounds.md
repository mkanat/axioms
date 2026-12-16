# How to Find Bounds

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

An Observer can find the midpoint of a segment with two decisions about one new
Entity. Suppose we had a million possible input segments. Would the Observer
need a million ways of finding the midpoint?

One construction works on all of them. This is the difficulty with counting
answers to a geometric problem. Even a single course of action can produce
infinitely many different lengths.

We show how to bound the work, depth and stock of a construction and how to tell
whether another algorithm can do better. In one family, allowing one more
creation saves exactly one read until no reads remain. We prove both directions,
including against algorithms that ask about nested Collections.

We also show that every finite list of mutually incomparable triples of reads,
imposed decisions and creations occurs as the exact set of optimal choices for
some problem. Thus no equation among these three counts alone can rule out an
optimum across all problems. Some optimal choices are never cheapest under any
fixed positive prices.

For a family specified by one variable point we count the positions that short
runs can isolate. For runs whose points are all straight with the two endpoints
this gives joint bounds on reads, imposed decisions, creations and Changes. For
ordinary and half-distance questions we also bound the denominator a single run
can isolate. Starting with just the endpoints, we obtain a related bound on the
cost of constructing the input itself. We also bound work without any hypothesis
about the shape of a run. We apply the results to
[the greatest common divisor](../gcd/the_cost_of_finding_the_gcd.md).

## 1. Who has to do the work?

Give the Observer three individuals A, B and X. Tell it to finish with a fourth
individual if X favors A over B and to finish with three otherwise. Keep the
three fixed.

One question suffices. Why is even that one necessary?

Give the Observer the same three roles in two arrangements. In one X favors A,
and in the other it favors B. Until it asks something, the Observer has the same
instructions and the same roles in both. A creation would already spoil the
second case. Stopping would spoil the first.

We just analyzed every possible procedure up to its first question. We knew
nothing about its later instructions. Quite often the best place to start a
lower bound is the first point at which two runs _must_ differ.

## 2. The statement we want to prove

### 2.1 What is supplied?

We use [The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md).
Specify the initial individuals, their designated roles, the promises about
them, which ones must stay fixed, the permitted actions and the observable goal.
A single finite procedure must solve the whole family. Every permitted outcome
of a construction has to work. A failed attempt at an inconsistent placement
cannot be used as a test.

We start with the three elementary counts $(R,F,C)$. For the rest of the paper
$W$ uses unit prices wherever we want a single work estimate. We also track
Changes, depth and stock.

| Symbol | Count                                          |
| ------ | ---------------------------------------------- |
| $R$    | Similarity questions read                      |
| $F$    | Elementary Similarity decisions imposed        |
| $C$    | Fresh individuals created                      |
| $U$    | Applications of Change                         |
| $W$    | Unit work $R+F+C$                              |
| $D$    | Length of a longest chain of dependent actions |
| $S$    | Peak stock of individual Entities              |

Write $Q=R+F$ and $K=C+U$. A Change reuses an individual but gives it a new
position in the history. Thus $K$ can greatly exceed the extra stock $C$. Each
Change uses at least one imposed decision. We record the event in $U$ and charge
its decisions in $F$. Therefore $U\leq F$, $K\leq W$ and $Q\leq W$. Adding $K$
to $Q$ would charge for an update twice.

In the usual vocabulary we read or impose an ordinary comparison or the
half-distance comparison of §7.1 of
[Space From Reason Alone](../../space/space_from_reason_alone.md). Compound
procedures pay for all their actions. Except in §§7.4–7.5, the geometric
counting bounds even allow a fixed expression for any permissible finite
Collection in a single comparison. The expression and its operands have to be
determined by the instructions, the given roles and the answers so far. There is
no free selection of an expression based on hidden information.

### 2.2 The order of the quantifiers

Let $E_N$ be a set of inputs on which we measure the cost. For example, we might
include all inputs up to size $N$. For work, the quantity we seek is

$$
W^*(N)=\inf_{P}\ \sup_{e\in E_N}\ \sup_{h\text{ a run of }P\text{ on }e} W(h).
$$

The infimum ranges over algorithms correct on the **whole family**. A different
procedure can attain the infimum at a different $N$, provided each procedure
still solves the whole family. To prove a lower bound, take any such procedure
and find an expensive run. Different procedures may have different expensive
inputs.

For a lower bound we can give a competitor more freedom, provided all the old
procedures remain available at no greater cost. Restricting competitors to our
favorite construction goes the wrong way. Restricting the _test inputs_ to a
difficult subset is often useful.

### 2.3 Bounding the description

How much of the answer could already be in the instructions? To limit this,
choose a listing convention and allow at most $\ell$ binary positions as in
[§6.7 of The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md#67-how-much-can-a-fixed-prescription-contain).
Include the roles, the branches, and every choice made in advance. For an upper
bound give a listing that fits and count the actions on its paths. For a lower
bound allow every listing that fits, including those sharing instructions or
using loops.

Suppose we want one procedure to meet a proposed bound $f(n)$ at all sizes. With
a fixed description budget we can disprove this by finding a cutoff $N$ by which
each candidate has failed **some** test $W_P(n)\leq f(n)$ with $n\leq N$. The
failing size can depend on the candidate. The theorem in the algorithm paper
guarantees such a finite obstruction whenever every candidate fails. It gives no
advance estimate of $N$.

#### Can we just test the last budget?

Here is the difficulty with that argument even for two numerical profiles. Start
at $t_0=1$ and set

$$
t_{i+1}=(i+2)(t_i+1)^{i+1}.
$$

Give both profiles cost one at ordinary sizes. At $t_i$ give the first profile
cost $t_{i+1}$ if $i$ is even and the second that cost if $i$ is odd. Leave the
other cost at one. Take the worst so far for each profile when testing a cutoff.

At every cutoff $N$ at least one profile costs at most $N+1$ on **all** sizes
through $N$. The special sizes increase strictly. Only the most recent one can
have raised a cost beyond $N+1$, and it raised only one of the costs.

Yet neither profile satisfies any polynomial bound $K(n+1)^d$ at all sizes.
Choose an index $i$ of its parity with $i+2>K$ and $i+1\geq d$. Its cost at
$t_i$ exceeds $K(t_i+1)^d$.

These sequences test the inference from separate minima. They make no claim
about the optimal algorithms for any particular task. The
[Lean proofs](../algorithm/lean/ReasonAlgorithm/Description.lean) construct both
sequences and check the two assertions as well as the finite obstruction.

## 3. How to find an upper bound

### 3.1 Start with a way to finish

Suppose all we know how to do is try every candidate. Write down that procedure.
It may give us a good upper bound on one cost even when it gives a poor one on
another. For each instruction ask how the Observer obtained the operands. If the
instruction says "take the nearest one," that search belongs in the bound.

In §1 ask X about A and B. Only on a preference for A, create one individual.
Every possible creation works, since the goal concerns only the number of
individuals. The answer on the first branch costs two actions, the other answers
one. The worst case is exactly two. The lower bound of §1 forces a question
before a creation on the very input that requires the creation.

Now give the Observer a group of $m$ such individuals and require one creation
per favorable answer. Take one instance of the instruction per member, with the
original group fixed. If $j$ favor A, the following bounds all hold together.

$$
R=m,\qquad F=U=0,\qquad C=j,\qquad W=m+j,\qquad S=m+2+j.
$$

We didn't have to determine $j$ and then carry out a loop that many times. The
successful branches themselves perform the creations.

### 3.2 Find the dependencies

An answer can affect a later instruction by choosing it, supplying an operand or
changing what that instruction would observe. Keep all three kinds of
dependence. To execute several actions together also prove that they are jointly
possible and preserve what the others require. Two instructions to create an
individual at the same vacant midpoint could each work in isolation and fail
together.

In §3.1 the questions involve only the original individuals. Each creation
depends on one answer. All the new individuals can exist together, so the
questions occupy one layer and any creations a second. With one worker per
member the loads are one or two actions each. With $b>0$ workers, scheduling the
layers separately takes at most

$$
\lceil m/b\rceil+\lceil j/b\rceil
$$

rounds. This particular schedule uses a barrier between the layers. For any
schedule taking $T$ rounds, $T\geq D$ and $bT\geq W$. A bound on work alone
doesn't establish a long chain of dependencies.

### 3.3 Bound a loop without running it

A useful way to design a faster procedure is to find a quantity that measures
the remaining problem. Prove that each pass preserves the answer and leaves the
operands of the next pass available. Then bound both the number of passes and
their costs. The quantity used in the proof can be completely unknown to the
Observer.

For example, if a positive integer starts at most $N$ and falls by a factor of
at least two every two passes until termination, there are at most
$2(1+\lfloor\log_2 N\rfloor)$ passes. Multiplying by the cost of the most
expensive pass can overestimate the total. Suppose pass $i$ starts with size
$b_i$, ends at $b_{i+1}\geq 1$ and costs at most $a+c\log_2(b_i/b_{i+1})$. Over
$l$ passes we pay at most

$$
al+c\log_2(b_1/b_{l+1}).
$$

Every intermediate size cancels. The
[GCD construction](../gcd/the_cost_of_finding_the_gcd.md#63-total-work) uses
this argument. There the last pass uses its shorter arm as the last size.

For stock, count every creation, even on a pass whose temporary results are
never used again. To replace creations with Changes, show where each surviving
answer lives while the next one is made. Check vacancy, protect inputs and
include the decisions that return any helpers to positions needed for reuse.
Only then does counting a fixed set of helpers prove a constant stock bound.

### 3.4 When do stage bounds add?

Suppose the Observer must construct the input and then solve the problem, as in
[§3.5 of The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md#35-what-does-it-cost-to-supply-the-input).
Start with the required intermediate configuration. Include the helpers, the
roles available to the solver and the information the rules allow it to keep.

For an upper bound, show that the construction always reaches such a
configuration. Give a continuation that works on every case it can actually
receive. On each run subtract the construction counts from the proposed budgets.
The continuation must fit what remains. If these remaining amounts differ on two
runs the solver cannot distinguish, it still has to follow the same instructions
until it can distinguish them.

Adding separate worst cases gives an upper bound for compatible procedures. It
can overestimate even their actual cost. Take §1 as the first stage. In the
second stage require exactly four individuals in all. On the branch that created
a fourth, stop. On the other branch create one. The worst creation count in each
stage is one. The worst total is also one. It is optimal since the initial stock
is three.

For a lower bound on the combined task, stop any candidate at the required
intermediate configuration. This gives a construction. Thus **every feasible
combined budget is a feasible construction budget**. If every feasible
construction budget admits a construction that also designates the answer within
that budget, the reverse inclusion holds. The two problems then have exactly the
same minimal triples.

For equality of minimum unit work we can use a weaker condition. It suffices to
find **one** construction attaining the minimum unit work for construction alone
that also supplies the answer at no extra cost. The construction gives the
combined upper bound and stopping at the intermediate configuration gives the
matching lower bound.

To add lower bounds we need them on the same run. For example, suppose every
construction run costs at least $a$ creations and every candidate has some
reachable continuation needing at least $b$ more. Then $a+b$ are necessary in
the worst case. A lower bound for a solver starting afresh on the whole input
family needn't provide that continuation. Its hard case might never be reached,
or the construction may already have discovered the answer.

## 4. Which costs can we trade?

### 4.1 Bound several costs at once

In the
[algorithm paper](../algorithm/the_cost_of_an_algorithm.md#66-what-is-the-complexity-of-the-problem)
a budget $(r,f,c)$ is feasible when **one** correct procedure keeps all three
counts within those limits on every measured run. The minimal feasible triples
form the Pareto frontier. An upper bound exhibits a procedure that fits the
budgets. A lower bound excludes budgets. To prove an exact trade-off, match the
two.

We can also constrain depth, stock or Changes, or apply a price to the actions
on each run. Keep any additional restrictions fixed when comparing algorithms.
The results below about unrestricted triples allow Change.

For example, fix the creation budget $c$ and minimize the worst number of reads.
If no algorithm respects $c$, call the minimum infinite. A claim about the
optimal order as $N$ grows should say whether a single procedure attains it. The
bound of §2.2 alone permits a different choice at each $N$.

Two cautions matter. First, two separate worst cases can be different runs. To
add lower bounds for different actions we need a reason that both costs occur
together. Second, even on one run the quantities can overlap. For instance $Q$
and $K$ both count work involved in a Change. A joint restriction can be
valuable even when adding the two counts would be wrong.

### 4.2 An exact exchange between reads and creations

Fix A and B. Give the Observer $m$ disjoint triples of other individuals, all
fixed. Each triple has three designated roles. Exactly one member is closer to A
than B is. The other two lie equally far from A and farther away than B. Call
the unique closer member the winner of its triple. The goal is to **designate**
$m$ distinct individuals other than A and B closer to A than B is. Newly created
individuals qualify too. We allow the plane.

For a concrete example, let there be ten triples and let the Observer create
three individuals. Can it always finish with six questions?

In any triple ask A to compare the first two members. A strict answer selects
the winner. A tie selects the third. Or skip the question, create a fresh
individual Y and make A favor Y over B. This decision is always feasible. Only
finitely many positions of the open disk are occupied. Repeating the
construction preserves every earlier answer.

For $0\leq c\leq m$ mark $c$ triples in advance to skip. The partition is fixed
independently of the winners. For fixed $m,c$ this is a choice of operands in
the prescription. For a uniform family the triples can be supplied in the two
designated groups. This gives

$$
R=m-c,\quad C=F=c,\quad U=0,\quad W=m+c,\quad S=3m+2+c.
$$

The questions and creations can occupy the first layer and the imposed decisions
a second. With one worker per triple the loads are one action for each triple
read and two for each triple skipped.

### 4.3 Can a different question do better?

All $3^m$ patterns of winners occur. With AB of length one, choose different
points on the circle of radius $1/2$ about A for the winners and on the circle
of radius two for the other members. Assign the roles independently in each
triple.

Fix a complete history of read answers. The prescription fixes which individuals
it reports, naming fresh ones by their creation in this proof. With at most $c$
creations, at least $m-c$ reports must be original individuals. They must be
winners from different triples. This fixes at least $m-c$ of the choices, so at
most $3^c$ patterns can share the history. Changing helpers cannot change the
original winners.

A stopping history cannot be a proper prefix of another. Pad histories to length
$r$ if every run uses at most $r$ reads. There are at most $3^r$ of them, even
if the procedure asks about several triples in a single Collection question.
Choose one run per pattern. It follows that

$$
3^m\leq 3^r3^c,\qquad r+c\geq m.
$$

The answer for ten triples and three creations is seven questions. In general
the minimum worst-case reads under a creation cap $c$ are exactly $\max(0,m-c)$.
Every point on this two-coordinate frontier is attainable. The construction
keeps $R+F=m$ as it moves along the frontier. We have not proved that all
algorithms must keep that sum fixed.

### 4.4 A bound on one run

We can also avoid combining maxima. Write $r_h,c_h$ for the reads and creations
on a stopping history $h$. The sum of $3^{-r_h}$ over a finite set of such
histories is at most one. To see this, extend each history in all possible ways
to the maximum length. The sets of extensions are disjoint.

If $r_h+c_h<m$ on every selected history, then

$$
3^m\leq\sum_h 3^{c_h}<3^m\sum_h 3^{-r_h}\leq 3^m,
$$

a contradiction. Some **single run** therefore has $R+C\geq m$. This proves
$W\geq m$ on that run. Reading every triple attains worst-case work $m$. The
same counting argument will let us combine reads and Changes on a line.

### 4.5 What if all three costs can vary?

Suppose we need ten available places. We can find some among existing
individuals, make others available by Change, or create new ones. How many
questions must we ask if we can afford three creations and two imposed
decisions?

Here is a precise version. Keep the $m$ fixed triples and the two fixed anchors
of §4.2. Add $s$ designated, mutable individuals called spares. Each starts
farther from A than B is. Report $m$ distinct individuals other than A and B. A
reported member of the original stock must finish closer to A than B is. A fresh
individual is available wherever it was created. This last condition differs
from §4.2, where even a new individual had to be placed inside the disk.

Let $r,f,c$ be budgets for reads, imposed decisions and creations. We claim that
an algorithm can meet all three budgets exactly when

$$
r+\min(f,s)+c\geq m.
$$

For sufficiency, read as many triples as needed up to $r$, using the single
question of §4.2 on each. For the remaining places, use up to $\min(f,s)$
spares. For each such spare Z make A favor Z over B. One imposed decision
suffices, and there are always enough vacant positions in the disk. Fill the
remaining demand with fresh individuals. The inequality guarantees we can
finish. The groups and roles used in this construction can be fixed in advance
as in §4.2.

For necessity, each reported spare must have undergone a Change. Changing
another individual preserves A's comparison of that spare with B. Thus at most
$\min(f,s)$ reports can be spares. At most $c$ can be new. A stopping history
has to supply winners from at least $m-\min(f,s)-c$ different triples. In §4.3
put the spares at distinct points on a third circle of radius three. All $3^m$
patterns are still possible. Each history can now cover at most
$3^{\min(f,s)+c}$ patterns. The result follows by counting histories.

With ten triples and two spares the answer to the opening question is five
reads. Another creation saves a read. Another imposed decision saves none, since
both spares are already in use. For the same problem we can solve for any of the
three costs.

$$
\begin{aligned}
R_{\min}(f,c)&=\max(0,m-\min(f,s)-c),\\
C_{\min}(r,f)&=\max(0,m-r-\min(f,s)),\\
F_{\min}(r,c)&=
\begin{cases}
\max(0,m-r-c) & \text{if }r+c+s\geq m,\\
\infty & \text{otherwise}.
\end{cases}
\end{aligned}
$$

The minimal triples have $r+f+c=m$ and $f\leq s$. The equality comes from the
goal and the proof of necessity. We never assigned prices to the actions.

### 4.6 Is there an equation for all problems?

Take any three nonnegative integers $a,b,d$. Can we make all three costs
necessary in precisely these amounts?

Supply $a$ fixed triples as in §4.2 and $b$ mutable spares as in §4.5. Require
all three of the following results.

1. Designate the winner of each triple.
2. Have every spare closer to A than B is.
3. Have at least $d$ more individuals than at the beginning.

The first result requires at least $a$ reads in the worst case by §4.3. The
second requires at least $b$ imposed decisions on every run. The third requires
at least $d$ creations on every run. One read per triple, one decision per spare
and $d$ unrestricted creations suffice together. Thus **any triple can be the
unique minimum**. Even when we consider only optimal costs, no inequality in
$R,F,C$ alone can exclude a triple for all problems in this model.

This conclusion allows the inputs and the goal to vary. It leaves open
relationships that depend on other measurements, such as the number of initial
individuals, and relationships for restricted families of tasks.

### 4.7 Which lists of optimal choices are possible?

We can go further. Write $(a,b,d)\leq(r,f,c)$ when all three inequalities hold
separately. Start with any nonempty finite list of triples. We will construct
one problem for which

$$
(r,f,c)\text{ is feasible}
\quad\Longleftrightarrow\quad
\text{some listed }(a,b,d)\leq(r,f,c).
$$

If two entries are comparable we can discard the larger. The ones left are
exactly the Pareto frontier.

Take as many triples as the largest first entry, say $M$, and as many spares as
the largest second entry. Give each a fixed role in the problem. The numbers of
the roles serve to specify nested groups. They give no order to the Entities
themselves.

For each triple the Observer reports one of its three designated members. Accept
the result if **any one row** $(a,b,d)$ meets the following requirements.

- The first $a$ reports are correct.
- The first $b$ spares are closer to A than B is.
- The final stock has grown by at least $d$.

These conditions can be inspected on the final configuration. No part of the
goal asks about the cost or the history. To realize a row use §4.6 on the
required groups. Fill any remaining reports with the first designated member of
each remaining triple. This proves sufficiency.

Suppose an algorithm works with budgets $(r,f,c)$. Discard every row with $b>f$
or $d>c$. Such a row cannot be met on any run. If none remain, the algorithm
fails. Let $a_0$ be the smallest first entry remaining. Every acceptable output
must give the first $a_0$ winners correctly, even if the algorithm satisfies
different rows on different inputs. Hold the other triples fixed and vary those
winners independently. Distinct patterns require distinct histories, so
$3^r\geq 3^{a_0}$. The row with first entry $a_0$ fits all three budgets. This
proves necessity.

In fact some single run meets or exceeds all three costs of a listed row. Choose
one run per pattern. At a stopping history $h$ discard rows using its actual
$F_h,C_h$ in place of the budgets above. If the least surviving prefix length is
$a_h$, the history covers at most $3^{M-a_h}$ patterns. If $R_h<a_h$ everywhere
then $3^M\leq\sum_h 3^{M-a_h}<3^M\sum_h 3^{-R_h}\leq3^M$ by §4.4. Thus some
history has $R_h\geq a_h$, as required.

The nesting of the required groups matters. If a row could accept any one
correct guess out of many, two different inputs could agree on a report for
different reasons. Here every surviving row requires a common set of answers.

### 4.8 Why every frontier is finite at a fixed size

Every feasible budget has a minimal one below it. There are only finitely many
nonnegative integer triples below that budget, so take a feasible one of
smallest coordinate sum among them. There can only be finitely many different
minimal triples in total. Otherwise list infinitely many distinct ones. Every
infinite sequence of natural numbers has an infinite nondecreasing subsequence.
Either one value occurs infinitely often or every bounded set of values occurs
only finitely often. In the latter case we can keep picking a larger value
farther along.

Apply this observation successively to the first, second and third coordinates,
each time retaining an infinite subsequence. Now the first two retained triples
are comparable, contradicting minimality. This is the three-coordinate case of
Dickson's lemma.

Thus, for a fixed test set with a finite feasible budget, closure under
increasing the budgets is the only restriction on the set of feasible triples
across problems. Section 4.7 realizes every such set by its finite list of
minimal triples. The proof gives no algorithm for finding that list from a
problem description. It also makes no claim that an arbitrary sequence of such
lists across input sizes can be realized by one finite prescription.

### 4.9 Can prices find all the optimal choices?

Take the problem of §4.7 for the following list.

| Reads | Imposed decisions | Creations |
| ----: | ----------------: | --------: |
|     3 |                 0 |         0 |
|     2 |                 0 |         2 |
|     0 |                 0 |         3 |

All three choices are minimal. With at most two creations and zero imposed
decisions, two reads are necessary and sufficient. Yet the middle construction
can never be cheapest under fixed positive prices. If a read costs $x$ and a
creation costs $z$, its price is $2x+2z$. The cheaper of the two outer
constructions costs $3\min(x,z)$, strictly less.

Nor can a different algorithm meeting the middle budget lower its worst-case
price. The single-run result of §4.7 forces a run at least as expensive as a
listed row, and only the middle row fits that budget.

Here each displayed construction uses its listed counts on every input. In
general, adding separately maximized costs can already lose information about
which actions occur together. Even in this simple example, where the counts are
constant, trying every positive price misses an optimal choice.

## 5. Four places to look for a lower bound

### 5.1 Count what the goal requires

Suppose the goal needs $n$ individuals favoring A, the anchors are fixed and
there are none initially. One creation or Change can add at most one such
individual. A Change to X leaves every other individual's comparison with A and
B alone. Hence $C+U\geq n$. If Change is unavailable, $C\geq n$.

This argument from
[§4.4 of the algorithm paper](../algorithm/the_cost_of_an_algorithm.md#44-what-is-the-value-of-change)
counts the increase of a quantity between the initial and final configurations.
The quantity needn't increase at every step. It suffices to bound how much one
step can help.

### 5.2 Keep a second input possible

In §1 we needed two inputs. A stronger form lets the second input depend on what
the procedure actually asked. Run it on the first. Find a second configuration
in which every answer along that run agrees, every construction on it remains
possible and the result fails.

For instance, in
[§6 of the algorithm paper](../algorithm/the_cost_of_an_algorithm.md#6-global-analysis)
no creation is possible on the all-tie input. Each question along that run
constrains one linear expression on a particular family of drawings. Too few
questions leave a direction in which we can change the drawing and force a
creation. This works for adaptive questions because we preserve the answers to
the ones actually asked.

### 5.3 Bound what one more layer can reach

If a point starts at an integer on a line and every placement is a midpoint or
an extension through another point, then after $h$ layers of placements from
integer inputs, every coordinate is an integer divided by $2^h$. To force a
point at $1/2^n$ requires at least $n$ such layers. A million simultaneous
bisections cannot supply the missing factor of two.

The qualification on placements matters. With other imposed comparisons one can
even construct thirds. Also, the same point could occupy many successive
positions if we allow Change. A chain of $n$ placements needn't require $n$ new
individuals.
[The Cost of Running a Program on a Computer](../computer/the_cost_of_running_a_program_on_a_computer.md#7-the-cost-of-reading-the-last-choice)
gives an example in which the storage bound changes and the depth bound
survives.

### 5.4 Count distinguishable cases

With $r$ three-way questions, at most $3^r$ different answer histories can end
at a stop. If the goal requires $L$ mutually exclusive choices of an _input
label_, and one fixed history can report only one of them, then $3^r\geq L$.
Copying a designated role follows the same instruction on every input with that
history.

What if the result is a new segment? One fixed history can make a midpoint on
every input. Its output length can vary even though no branch has changed. We
need a reason why the same history cannot work over an interval.

## 6. When must the input be isolated?

### 6.1 A test using nearby inputs

Take three fixed individuals on a line. For the proof draw A at 0, B at 1 and X
at $t$ with $0<t<1$. The promised inputs may be just some of the values of $t$.
The Observer gets the three roles and the promise. It never gets $t$.
Straightness here is a relationship among the supplied individuals. The Observer
receives no axes, ruler or dimension. A new point can have any relationships
consistent with the decisions made so far and the axioms.

Suppose the output must include a segment of positive length. At a promised
input $t_0$, assume that arbitrarily close to it there are promised inputs on
which **every** correct output segment is arbitrarily short. More precisely, for
every open interval about $t_0$ and every $\epsilon>0$, there is a promised
input on **each** side of $t_0$ in that interval with every correct output
length below $\epsilon$.

![A fixed construction can vary continuously across inputs. A positive segment at a given input cannot stay correct along an interval requiring arbitrarily short segments.](figures/nearby.svg)

_Figure 1._ On the left a single construction suffices. On the right the
specified values approach zero arbitrarily near the highlighted input. The dots
illustrate selected inputs.

Record one terminating run. Keep every instruction, comparison result, imposed
decision and output role fixed. Allow the input and the positions used in the
run to vary continuously, subject to those same instructions. For this
mathematical test we include unpromised inputs too. At a promised input every
legal realization of the record is a possible run and must succeed.

Near the recorded realization the displayed length stays above half its original
value. If the input coordinate ranges over an interval in this neighborhood,
starting at $t_0$, we get a contradiction. On one of the promised inputs in that
interval the length has to be smaller.

We will use two precise versions of this argument. On a line we can interpolate
directly. In higher dimensions we will count values that are locally constant on
a set of equations. Appendix A explains why the neighborhood argument applies
even at a singular point of that set.

### 6.2 What must be true of the output?

The same proof works with any continuous real quantity of the reported roles
that is positive on the run and forced arbitrarily close to zero nearby. The
reported roles are fixed by the record. A freely supplied procedure that decodes
an arrangement into an arbitrary number would invalidate this step.

We can also use the counting theorems below without the short-segment test. It
suffices to establish the stated isolation property by any argument.

## 7. Bounds on the line

Call a run **straight** if all individuals at each completed placement are
straight with A and B. This is a property of the resulting relationships. When a
proof below selects such a run, the algorithm must still work on every other
permitted run. In particular it cannot force a midpoint just by imposing equal
distances to two endpoints. The construction needs the second decision of
[§12 of the space paper](../../space/space_from_reason_alone.md#12-the-first-line).

We can use these bounds if the procedure forces straightness, or if we can
exhibit a straight run on each test input. The input alone gives no such
guarantee. Sections 8–9 handle the general case.

### 7.1 Counting pairs of signs

**Theorem 1.** Consider $L$ distinct values of $t$ satisfying the two-sided test
in §6. Suppose there is a terminating run on the line at each of them with
$Q\leq q$. Then

$$
L\leq 9^q.
$$

Here and through §7.4 all runs are of one algorithm, and all three supplied
individuals stay fixed. The only outcomes that can depend on the drawings are
comparison answers. Fixed role changes, loop control and the ordering of
independent work convey no information about the input. The existence of even
one short run at each input suffices for the hypothesis. A lower bound on the
worst run follows immediately.

**Proof.** Choose a fixed order for independent actions. Once earlier answers
are fixed, the prescription fixes the next comparison and its participants. A
fresh label is distinct from all earlier ones and changing its position never
changes which individual a role designates. We order fresh labels by their
creation in this proof, without giving the Observer an ordering.

A Collection's position is a linear combination of individual positions with
fixed coefficients. Write $a$ and $b$ for the two directed differences from the
subject. The sign of the squared distance gap is the sign of

$$
a^2-b^2=(a-b)(a+b).
$$

Record the signs of both factors, even on an imposed decision. There are at most
nine pairs of signs. They determine the ordinary answer. The extra signs are for
the proof. They need never be read by the procedure.

Each creation or Change supplies a variable for the resulting position. Retain
previous positions in the proof wherever earlier questions used them. Two runs
with the same refined record satisfy the same linear equalities and strict
linear inequalities. Interpolating all corresponding variables preserves these
conditions. Every pair of coexisting individuals is distinct at the start of the
interpolation. Finitely many strict conditions keep them distinct for a
sufficiently short initial part. The same is true of a required nontrivial
change of position.

If the two input coordinates differed, the initial part would cover an interval
on one side of the first input. Section 6 rules this out. Thus the two inputs
agree. The tree of terminating refined records of length at most $q$ has at most
$9^q$ leaves, since a stopping record cannot be the prefix of another. This
proves the claim.

The argument bounds **reads plus imposed decisions**. An algorithm may
substitute one for the other. We haven't proved that it must make this many
reads alone.

### 7.2 Counting the choices left by a history

We can sometimes say how many reads are needed even when the number of imposed
decisions is unrestricted. Use the same hypotheses as Theorem 1. Suppose each
selected run uses at most $r$ reads and at most $k$ creations and Changes
together. Then

$$
L\leq 3^r 2^{k+1}.
$$

Fix a stopping history of read answers. All imposed decisions are now fixed.
Write $K$ for the number of placements on that history. Work with the $K+1$ real
variables consisting of $t$ and one coordinate per placement. Use the same
coordinate for a position for as long as it persists. Section 8.1 justifies this
choice across Changes.

Each tie requires $a-b=0$ or $a+b=0$. Start with the whole affine space of
variables and take the ties in order. On any current affine subspace, if either
equation already holds everywhere, continue on that subspace. Otherwise
intersect it with each of the two hyperplanes and discard empty intersections.
The dimension drops by at least one on every surviving branch. There are at most
two children. Thus at most $2^{K+1}$ affine pieces remain, even if the procedure
imposed a million ties. A constant nonzero factor simply gives an empty
intersection.

The strict answers, distinctness of coexisting individuals and any requirement
of an actual change of position are open conditions. Near a realization on one
piece they persist. If $t$ varied on that piece we could move a little along it
and obtain an interval of inputs, contrary to §6. Thus a piece used by a
selected run contributes at most one input value. This argument works even if
strict conditions cut that piece into disconnected parts.

Multiply by the number of stopping histories to get the bound. Applying the
disjoint-extension argument of §4.4 to the capacities $2^{K+1}$ also proves that
some single run satisfies

$$
3^R 2^{C+U+1}\geq L.
$$

If $2^{K+1}\geq L$, this inequality gives only the trivial lower bound of zero
reads. One additional placement relaxes the inequality. Only a construction can
show whether it saves a question.

### 7.3 Counting reads and imposed decisions separately

There is another way to count the same choices. In a proof tree, give a read
four outgoing edges. The two strict results have one edge each and the tie has
one for each linear factor. An imposed decision has at most two edges because
its sign is prescribed. Neither a creation nor the application of a Change
supplies an answer. Retain one choice of factor for each tie in a run.

On a terminal path the selected equations define one affine subspace. As in
§7.2, it contributes at most one input. Starting with weight one, pass a quarter
of the incoming weight down each read edge and half down each imposed edge. Pass
the whole weight through a step with no question. The selected terminal paths
have total weight at most one, by induction on their finite tree. Thus

$$
\sum_{h=1}^L 4^{-R_h}2^{-F_h}\leq 1.
$$

On at least one run $2R+F\geq\log_2 L$. In particular $W\geq\tfrac12\log_2 L$
there. This improves the numerical bound of Theorem 1. It applies even to
arbitrary finite Collection expressions. The two counts in §§7.2 and 7.3 can
pick different runs.

### 7.4 What can one input force?

Restrict the vocabulary now to the ordinary and half-distance questions of §2.1,
for both reads and imposed decisions. Suppose the normalized input $t=p/n$ is in
lowest terms and meets the test of §6. Let $T$ count all ties read or imposed on
**this run**. We claim

$$
n\leq 3^{\min(T,\,1+C+U)}.
$$

At the actual realization choose a vanishing factor of each tie. An ordinary tie
between distances from $a$ to distinct $b,c$ gives $2a=b+c$. A half-distance tie
gives $2|a-b|=|a-c|$, hence either $2b=a+c$ or $3a=2b+c$. In each case the row
is a sum of at most three differences of coordinate vectors. For instance
$3a-2b-c$ is $(a-b)+(a-b)+(a-c)$. Moving the pinned coordinates 0 and 1 to the
right leaves an integer system.

By §7.2 these equations fix $t$, even if they leave some helpers free. Take a
maximal independent set of rows, of size $j$. Then $j\leq T$ and $j\leq 1+C+U$.
Choose $j$ pivot columns. The column of $t$ must be among them, since otherwise
we could choose $t$ freely. Set the nonpivot variables to zero to solve these
equations. This algebraic solution needn't be a legal drawing. Its $t$ is still
the same. By Cramer's rule the reduced denominator $n$ divides the absolute
determinant of the pivot matrix.

Expand that determinant by linearity in each row. There are at most $3^j$ terms.
In a term, each row is a single coordinate difference restricted to the pivot
columns. Its determinant has magnitude at most one. A zero row gives zero.
Expand along any row with just one nonzero entry, which is $1$ or $-1$, and
induct on the size, with empty determinant one. If every row has two entries,
each row sums to zero and the matrix is singular. This proves the claim.

A tie contributes both a decision and a possible equation. A Change contributes
a position and uses at least one decision. Thus, with $h=\lceil\log_3 n\rceil$,

$$
R+F\geq T\geq h,\qquad C+U\geq h-1,\qquad W\geq h+C.
$$

These are simultaneous constraints on a single run. Without Change they imply
$W\geq 2h-1$. With Change the last inference would count some of the same
decisions twice. The coefficient bound also explains why we restricted the
vocabulary. Deeply nested Collections can introduce large denominators into one
row if their comparisons are given unit cost.

### 7.5 What does it cost to construct the input?

Start with just two fixed individuals A and B on a line. Require the Observer to
designate X at one specified fraction $p/n$ of AB, in lowest terms, strictly
between the endpoints. The fraction describes the goal. The Observer has no
ruler or operation that places a point by its coordinate. Allow helpers and
Change and use the vocabulary of §7.4. Requiring X between A and B at the end
leaves the procedure free to use helpers that form triangles.

On every straight run of a correct construction, with $T$ ties read or imposed
during construction,

$$
n\leq 3^{\min(T,\,C+U)}.
$$

**Proof.** Pin A and B at 0 and 1. Give each creation and each Change one
coordinate, keeping earlier positions for earlier stages as in §8.1. This time
the final position of X is one of those $C+U$ coordinates. In §7.4 we had an
additional coordinate because X was supplied.

Choose one vanishing linear factor for each tie at the actual drawing. The
resulting equations must fix the final position of X. Otherwise take a solution
with a different value and move a sufficiently small fraction of the way toward
it. The equations still hold. All strict answers and distinctness conditions
still hold because there are only finitely many and each is open. The same
instructions can therefore designate X at a different fraction, contrary to the
required goal. Here exact construction itself forces isolation. We need no
hypothesis about outputs on nearby inputs.

The pivot argument of §7.4 now has rank at most $\min(T,C+U)$. This proves the
bound. In terms of the construction counts alone, put $h=\lceil\log_3 n\rceil$.
Then

$$
R+F\geq h,\qquad C+U\geq h,\qquad F\geq\max(0,h-R,h-C).
$$

The last inequality uses $U\leq F$. It lets the same decision contribute to both
requirements.

If a record uses only ordinary ties, each equation $2a=b+c$ uses just two
differences. For such a record the determinant estimate improves to $2^j$. This
algebraic observation does not establish that the Observer could force the
target using only ordinary comparisons. In fact §7.6 rules that out.

These are necessary conditions. They give a way to use a construction budget as
a size limit. For instance, with at most $s$ decisions and $k$ placements the
denominators reachable on straight runs are at most $3^{\min(s,k)}$. We have
neither assumed that every smaller denominator is reachable under those limits
nor charged any of this work to an algorithm given X.

### 7.6 Can ordinary comparisons alone force straightness?

Start with A and B alone. Even allowing helpers and Change, no procedure using
only comparisons of three individuals can force a third individual strictly
between them.

Suppose one could. Draw a completed history as in §8.1. For each individual $i$
append a different unit coordinate vector $e_i$ to its position, using the same
vector at each appearance of that individual. Between any two distinct
individuals the squared distance increases by exactly two. Thus every ordinary
preference and tie survives. The same roles follow the same instructions.

The two initial individuals still give the same input. We can rescale and align
the whole drawing to put the endpoints back where they were. At each stage the
drawing supplies a complete consistent system. Unchanged individuals retain all
their mutual answers, including Collection answers. A Change that altered a pair
distance still alters it. Yet no three individuals are straight, since their
projections onto the added coordinates are three distinct unit coordinate
vectors. The resulting run fails the goal.

There is no need for the Observer to perform this construction of a second
drawing. Its existence proves that ordinary comparisons leave a possibility
open. A Collection comparison can exclude it.

## 8. What if the algorithm leaves the line?

### 8.1 Drawing a whole history

We use
[T1 and T3 of the space formalization](../../space/formalized.md#10-representation-theorem-paper-34).
A complete system of answers has a Euclidean drawing. Drawings for the same
answers agree up to similarity. The converse lets us certify a complete system
from any injective drawing.

Pin A and B to the origin and the first unit vector. Use $t$ times that vector
for X. Let $d$ bound the dimension needed to draw any stage of the chosen run.
This number describes the proof drawing. It supplies no operation or restriction
on the Observer. The whole run can be drawn successively in the same $d$
dimensions. At a creation, align the new drawing on all old individuals. At a
Change, align it on the individuals other than the one being changed. All
comparisons on that common part agree, including those involving Collections.
The pinned pair fixes the scale. An isometry between the two common spans
extends to an ambient isometry by completing orthonormal bases. We can therefore
keep the coordinates of each unchanged individual exactly as they were.

The converse is equally important. Assign a vector to each new position. Keep
the same vector wherever a position persists. If coexisting individuals are
distinct and all the recorded comparisons hold, the drawings give legal stages
with exactly the required preservation. Thus there is no separate variable for
every old point at every step.

In particular a bound on the size of a drawing can follow from a bound on stock
or from the actual decisions of the algorithm. We may also select a small
drawing among several possible outcomes when proving a lower bound. Discarding
the other possibilities when giving a construction would be invalid.

### 8.2 The equations for a record

Suppose there are $k$ creations and updates in the record. We have at most

$$
m=1+dk
$$

real variables. The first is $t$. Each remaining block gives a new position. A
question about marks $P,Y,Z$ has squared distance gap

$$
\|P-Y\|^2-\|P-Z\|^2.
$$

This is a polynomial of degree at most two, including for nested Collections.
Put an equation in the record for each tie. Strict answers, distinctness of
individuals and $0<t<1$ are open conditions. Any requirement that a Change alter
some answer is also open here. With A and B pinned, a different system of
answers on the same individuals is equivalent by T3 to a difference in at least
one pairwise distance.

Let $V$ be the real zero set of the tie equations, initially ignoring the open
conditions. In a neighborhood of the recorded run _inside_ $V$ every open
condition still holds. By §6 and Appendix A, $t$ is locally constant on $V$ at
that run. This step saves us from introducing a new variable for each possible
collision.

### 8.3 Counting locally constant values

**Lemma.** On a real zero set of finitely many polynomials of degree at most two
in $m\geq1$ variables, the first coordinate can be locally constant at points
having at most $5^m$ distinct first coordinates.

The lemma counts _values_. One value can occur in many disconnected pieces. We
prove it in Appendix B.

**Theorem 2.** Under the test in §6, suppose the $L$ inputs each admit a run
with at most $r$ reads, at most $k$ creations and updates together and a drawing
in at most $d$ dimensions. Then

$$
L\leq 3^r 5^{1+dk}.
$$

**Proof.** There are at most $3^r$ stopping records of read answers. Imposed
decisions are prescribed on each record. Apply the lemma once per record and add
the bounds. Shorter records use no more variables.

In particular, if the work on the chosen runs is at most $w$, then
$L\leq 3^w5^{1+dw}$. When a common constant $d$ suffices the work grows at least
logarithmically in $L$. With peak stock bounded by $s$, we can take $d=s-1$ by
T1. Thus the product of the work bound and the stock bound must grow at least
logarithmically as well.

## 9. Bounding the drawing from the work

### 9.1 How much of the drawing did the run use?

For a run of work $w$, dimension $w+2$ suffices since we start with three
individuals. Using just this estimate in Theorem 2 gives a square root of a
logarithm as a lower bound on work. We can do better.

A comparison uses only one difference of squared distances. Keep its exact value
for every read and every imposed decision in the history. We can often change
the drawing substantially without altering any of these values.

**Lemma.** A record of work $w$ on the three fixed inputs can be realized at the
same $t$ in dimension at most

$$
d_w=2+\lfloor\sqrt{4w}\rfloor.
$$

The lemma selects one realization of the record. It gives no instruction for a
procedure to find it.

**Proof.** Work in a drawing of the whole history as in §8.1. Reserve the input
axis. Also reserve one perpendicular direction so that projection onto the
reserved space separates every pair of distinct coexisting points. To see why
one more direction suffices, consider the finitely many nonzero differences
projecting to zero on the input axis. Avoid the hyperplane perpendicular to each
of those differences. Finitely many proper hyperplanes cannot cover a real
vector space. If the input axis already suffices, no second direction is needed.

Write each position as a reserved part and a residual vector. Keep the reserved
parts fixed. On the residual span, of dimension $j$, replace the ordinary
squared length of $v$ by $v^T H v$ for a symmetric positive semidefinite matrix
$H$. The identity is feasible. Each recorded gap imposes one linear equation on
the entries of $H$, since even a Collection uses a fixed linear combination of
residual vectors.

If a Change must actually alter the complete system, keep one nonzero difference
of squared pair distances between its two stages. This costs at most one further
equation per update. Thus the number of equations is at most
$Q+U\leq R+2F\leq 2w$.

If $j(j+1)/2>2w$, there is a nonzero symmetric matrix $B'$ in the kernel of
these linear equations on perturbations. Reverse its sign if necessary so its
largest eigenvalue $\lambda$ is positive. Then

$$
H=I-B'/\lambda
$$

is positive semidefinite and singular and satisfies all the equations. Apply its
positive semidefinite square root to every residual vector, including old
versions of changed positions. The residual span has decreased in dimension. The
reserved projection prevents every collision. Repeat in the smaller span until
$j(j+1)/2\leq 2w$. This gives the asserted bound.

The new drawing may change answers the algorithm never used. It keeps each
unchanged individual fixed between successive stages, so even those unasked
answers obey the preservation rules. The output must still be correct because
the algorithm must work for every permitted realization.

### 9.2 A dimension-free work bound

**Theorem 3.** If each of the $L$ inputs in §6 admits a run of work at most $w$,
with no assumption about the shape of these runs, then

$$
L\leq 3^w 5^{1+w(2+\lfloor\sqrt{4w}\rfloor)}.
$$

Compress each chosen run by §9.1 and apply Theorem 2. In particular,
$\log L=O(1+w^{3/2})$, giving a lower bound of order $(\log L)^{2/3}$ for
growing $L$.

The smaller exponent leaves open whether any procedure can actually improve on
the work of the best constructions that force straightness.

### 9.3 What if the answer is a number written in a word?

A procedure might have to report an integer, with different integers represented
by different positions of a mark in a frame. An arbitrarily large integer can
put the mark close to the mark for a small integer. The small-output test of §6
needn't apply to that distance.

Here is another way to isolate inputs. Take one varying position $x$ on a
protected input axis, with the other supplied positions fixed on that axis.
Suppose the following hold on an open interval of $x$.

1. For each fixed answer, every open subinterval contains a promised input on
   which that answer is wrong.
2. For a fixed stopping history and answer we can impose that output by a
   bounded number of quadratic equations and open conditions in the same drawing
   variables. For dimension reduction these tests must be preserved by keeping a
   bounded number of squared distance combinations as in §9.1.

For example, let the designated output mark have to lie at relative position $v$
between two designated endpoints. Its position must equal the first endpoint
plus $v$ times the endpoint difference. Set the squared norm of the discrepancy
to zero. This is one quadratic equation. A linear map of the drawing preserves
the vector equality.

Suppose $L$ distinct test positions admit runs with at most $r$ reads, $k$
placements and drawing dimension $d$, reporting among $H$ answers. Then

$$
L\le H\,3^r5^{1+dk}.
$$

**Proof.** Group the runs by stopping history and answer. Add the output
equations for that answer to the tie equations of §8.2. The open conditions
still hold in a neighborhood of the chosen drawing. If the input coordinate
varied there arbitrarily close to this drawing, Appendix A would give an
interval of positions realizing this history with this very answer. That
contradicts condition 1. The lemma of §8.3 therefore applies once per group. A
binary word can have many digits, but its specified position costs just one
equation in this proof.

When work is bounded by $w$, §9.1 gives $d=O(1+\sqrt w)$ by keeping the
additional bounded number of combinations. For a mark at a specified position
the original dimension bound works unchanged. At fixed stock we may instead take
$d$ constant. For instance, if $H$ is polynomial in $\log L$, the extra factor
leaves the orders of the lower bounds in §§8–9 unchanged.

In
[the GCD application](../gcd/the_cost_of_finding_the_gcd.md#1020-how-much-work-is-unavoidable)
the input encodes a cutoff. The answer is the exact optimal work through that
cutoff. Many cutoffs may share the same answer, yet every interval of input
positions contains a cutoff too large to allow it.

## 10. What does the proof depend on?

The argument counts finite prescriptions with fixed continuations for answers.
Independent actions can be put in a consistent order for measuring work. If
independent actions can finish together, this count needn't be a lower bound on
depth. A limit of $b$ actions per layer gives $W\leq bD$.

The three pinned roles, one free input parameter and absence of additional
geometric information are hypotheses of the supplied-input bounds in §§6–9.
Section 7.5 starts with two pinned individuals and no free parameter. Other
families may require different parameter counts or different ways of aligning
their stages. When a task supplies an arbitrary table of answers or a second
measuring device, we must include it in the input.

The proof uses real coordinates, limits and matrix operations. None is a
primitive action of the Observer. The separation between proof and construction
is the one in
[Appendix A of the space paper](../../space/space_from_reason_alone.md).

The [Lean checks](lean/README.md) cover the allocation bounds given the omission
count, the realization of all nonempty upward closed sets in the finite
reporting problem of §§4.7–4.8, and the price comparison. The geometric
implementation of the reports is in the text. The checks also cover the
connected-set argument, the comparison factors, interpolation of marks, the cost
of the triple construction and the counting steps given their respective
certificates. They also verify the determinant bound and the reduced-denominator
argument for both supplied and constructed inputs given the integer pivot
system. The geometric and polynomial arguments that supply those certificates
are proved here.

## Appendix A. Why the projection contains an interval

Choose a closed ball about the recorded realization, small enough that the open
conditions hold throughout it and the reported length stays greater than half
its original value. The portion of $V$ in this ball has finitely many connected
components. To see this, add one variable $u$ and the equation

$$
\|z-z^*\|^2+u^2=r^2,
$$

where $z^*$ and $r$ are the center and radius. Projecting away $u$ gives exactly
that portion. By
[Milnor's Theorem 2](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Milnor1.pdf)
the zero set upstairs has finitely many connected components. The continuous
image of each is connected, so there are only finitely many downstairs.

These components are compact. Those missing the center stay a positive distance
away from it. Thus if $t$ is not locally constant at the center, its component
contains another value. The projection of a connected set onto a line is an
interval. That interval contains a promised input on which every correct output
is smaller than the retained lower bound, contradicting §6.

Imposing a rational input restriction _before_ taking the projection could
destroy every interval. We use the equations on real variables first and apply
correctness only at the promised inputs.

## Appendix B. Counting values without counting collisions

Let $V$ be given by the equations $g_i(z)=0$ in $m$ variables and put
$F(z)=\sum_i g_i(z)^2$. Thus $F$ is nonnegative, has degree at most four and
vanishes precisely on $V$. For an arbitrary center $c$ and a positive parameter
$e$ minimize

$$
F(z)+e\|z-c\|^2+e^2\sum_{i=1}^m z_i^6.
$$

A minimum exists because the function tends to infinity with the norm. We will
extract one polynomial that every possible first coordinate of a minimizer must
satisfy.

### B.1 A polynomial shared by all minima

At a stationary point, for every $i$,

$$
6e^2 z_i^5=-\partial_i F(z)-2e(z_i-c_i).
$$

The right side has degree at most three in $z$. Consequently we can reduce any
monomial having an exponent at least five by replacing that fifth power using
this equation. Every substitution lowers total degree. Fix an order of
substitution. The coefficients produced are polynomials in the center and
integer powers of $e$, including negative powers.

List the $5^m$ monomials having all exponents below five as a column $v(z)$,
including the constant 1. Reduce each entry of $z_1v(z)$ as just described. This
gives a square matrix $M(e,c)$ with

$$
z_1 v(z)=M(e,c)v(z)
$$

at every stationary point. Since $v(z)$ is nonzero, $\det(TI-M(e,c))$ vanishes
at $T=z_1$. It is monic in $T$ of degree $5^m$. Collect its terms by powers of
$e$ and divide by the lowest power having a nonzero polynomial coefficient. We
obtain a polynomial $P(e,c,T)$ with $P(0,c,T)$ not identically zero and degree
in $T$ at most $5^m$. The division preserves every root for positive $e$.

### B.2 Passing to a locally constant value

Suppose $z^*\in V$ and the first coordinate is constant, say $t^*$, on the part
of $V$ in a ball of radius $r>0$ about $z^*$. Fix $c$ within $r/4$ of $z^*$.
Comparing a minimizer $z_e$ with $z^*$ gives

$$
F(z_e)+e\|z_e-c\|^2
\leq e\|z^*-c\|^2+e^2\sum_i (z_i^*)^6.
$$

As $e$ tends to zero the minimizers stay bounded and every limit point is in $V$
within $r/2$ of $z^*$. Its first coordinate is $t^*$. Take a convergent
subsequence in the polynomial equation. It follows that $P(0,c,t^*)=0$ for every
$c$ in an open ball. A polynomial vanishing on an open ball vanishes
identically. Hence _every_ coefficient of $P(0,c,T)$ considered as a polynomial
in $c$ vanishes at $T=t^*$.

Choose any nonzero coefficient, once for the entire system of equations. It has
degree at most $5^m$ and has every locally constant value as a root. This proves
the lemma.

### B.3 Relation to earlier methods

The idea of bounding computation by the geometry of the possible inputs appears
in Michael Ben-Or's
[Lower Bounds for Algebraic Computation Trees](https://ic.unicamp.br/~rezende/ensino/mo619/Ben-Or%2CAlgebraicComputationTrees1983.pdf).
His component argument uses John Milnor's
[On the Betti Numbers of Real Varieties](https://www.math.ucdavis.edu/~deloera/MISC/LA-BIBLIO/trunk/Milnor1.pdf).
Here we count locally constant values of one coordinate so that open
noncollision conditions need no additional variables. The symmetric perturbation
in §9 is a rank argument of the kind used by Gábor Pataki in
[On the Rank of Extreme Matrices in Semidefinite Programs and the Multiplicity of Optimal Eigenvalues](https://www.convexoptimization.com/TOOLS/Pataki.pdf).
We reserve directions to keep the input and the distinct individuals intact.
