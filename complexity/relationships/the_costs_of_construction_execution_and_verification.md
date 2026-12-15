# The Costs of Construction, Execution, and Verification

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

What can the cost of constructing an input tell us about finding and checking an
answer? For a task on $g$ groups of $d$ individuals, we prove exact minimum
worst-case costs for construction $I$, execution $E$ and verification $V$.

$$
I=2(E+V),\qquad E=(g-1)V,\qquad V=d.
$$

The factor $g-1$ is the largest possible for a read-only task with one correct
report among $g$ designated choices. We also prove that with sufficiently large
fixed stock limits, finding and verifying the greatest common divisor each take
worst-case work linear in the budget for constructing a specified input by
straight placements.

For a yes or no decision with three independent stages, the least combined
worst-case work has the order of the larger of construction and decision work.
We give a condition for decision alone to determine that order, even when the
optimal cost of deciding remains unknown.

## 1. Who has to ask the questions?

I give you A, B and four groups of three other individuals each. Every
individual in a group favors either A or B. In three of the groups exactly one
member favors B. In the remaining group everyone favors A.

Which group is it?

You could ask all three members of each of the first three groups. If you
haven't found the group by then, it must be the fourth. Nine questions suffice.

Now suppose I tell you it's the fourth group. You don't have to believe me. How
much work will you have to do to find out if I'm right?

Ask the three members of the fourth group. You're done.

Where did I get the twelve individuals? Suppose I created each one and specified
which of A and B it would favor. I spent twelve creations and twelve decisions.
I could already have told you which group to report.

| What are we asking for?                                      |         Work |
| ------------------------------------------------------------ | -----------: |
| Construct the specified input                                |           24 |
| Find the group given the input alone                         |            9 |
| Check a proposed group given the input and the proposal      |            3 |
| Report the group while still on the branch that specified it | 0 additional |

The first three are upper bounds so far. Could you beat nine by asking about a
Collection containing members of several groups? And if each bound is best
possible, could we still do all three jobs for less than 36?

## 2. What are we comparing?

### 2.1 Three tasks

We use the actions and procedures of
[The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md#24-actions).
The Observer can read an elementary Similarity decision, impose one in a
construction, or create an individual. Count these by $R,F,C$ respectively. A
[Change](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
costs the decisions specifying it. If $U$ counts Changes, $U\leq F$. When each
elementary action costs one, work is $W=R+F+C$.

Use ordinary questions and the half-distance question $\sigma(A;B,(A,C))$ as
elementary. Pay for the operations needed to resolve compound questions. In
proving some lower bounds we will give a competitor the stronger ability to ask
about arbitrary finite Collections in one read.

A **request** says which input to construct from a given starting configuration.
A request can leave many relationships unspecified. An **input** is an actual
configuration satisfying a request, with the roles and promises supplied to the
algorithm. A **proposal** is a possible result offered for inspection. An
incorrect proposal is just as much a test of a verifier as a correct one.

For a specified family use the following minima of worst-case work.

- $I$ measures constructing the requested input. Every allowed outcome of the
  prescription must satisfy the request.
- $E$ measures achieving the goal on the supplied input. One procedure must
  succeed on every permitted input.
- $V$ measures deciding whether a supplied proposal satisfies the goal. One
  procedure must accept every correct proposal and reject every incorrect one on
  the promised inputs.

In the examples we measure $I$ for a particular request by the cheapest fixed
prescription for it, then take the worst over requests when appropriate. If a
single constructor has to read varying requests, we must specify their
representation and include the cost of reading them. Choosing a prescription
separately for each request gives no such algorithm.

We give the solver no construction history and the verifier no execution history
unless stated. Each may use only the supplied roles, promises and results of its
own actions. We say which individuals must stay fixed and what additional stock
is allowed. The verifier must have enough evidence to ask about the original
goal, particularly if execution can Change the input.

### 2.2 What can we add?

For one actual sequence of construction, execution and verification runs
$p,q,v$, write $a=(R,F,C)$. Starting with $e$ individuals,

$$
\begin{aligned}
a(pqv)&=a(p)+a(q)+a(v),\\
W(pqv)&=W(p)+W(q)+W(v),\\
S(pqv)&=e+C(p)+C(q)+C(v).
\end{aligned}
$$

Stock $S$ counts each individual once. With a required wait for each stage to
finish, the depths add. Otherwise trace the dependencies of the actions.

Taking worst cases changes the question. A verifier might take its longest time
rejecting a proposal no correct solver would ever make. And a constructor might
leave a helper exactly where a solver needs one.
[How to Find Bounds](../bounds/how_to_find_bounds.md#34-when-do-stage-bounds-add)
gives conditions under which stage bounds add.

For instance, with total budget $b$, a construction costing $i$ leaves $b-i$ for
the last two stages together. The same solver has to work on all inputs it
cannot distinguish at entry. A fresh verifier has to work with the evidence it
actually receives. In §5 we prove a combined lower bound by following both
procedures on compatible inputs.

### 2.3 Measuring one cost against another

Let $I(D)$ be the construction cost of request $D$. Form the test set

$$
T_b=\bigcup_{D:\ I(D)\leq b}\{\text{inputs permitted by }D\}.
$$

Use the declared input roles in making this comparison. For example, if a
request specifies the position of X, we can test a solver supplied with just the
two endpoints and X. A solver continuing the construction would still have all
the helpers.

Write $E(b)$ for the least worst-case execution work on $T_b$ among procedures
correct on the entire family. Define $V(b)$ the same way, testing every
admissible proposal for each input in $T_b$. Allow infinite worst-case cost. The
budget selects tests in the proof. The Observer doesn't receive $b$, the
request, or a promise that the input is cheap to construct.

Both functions are nondecreasing. Every procedure faces at least as many tests
as the budget increases. We can do the same thing with three budgets by
including a request when a single construction fits all three limits on $R,F,C$.
We needn't choose prices to make the comparison.

### 2.4 How can we prove a relationship?

For an upper bound, find a quantity $n$ associated with an input which is
bounded by $f(b)$ on every input in $T_b$. Suppose a solver and a verifier have
work bounds $e(n)$ and $v(n)$, both nondecreasing. The verifier's bound must
cover all proposals. By substitution,

$$
E(b)\leq e(f(b)),\qquad V(b)\leq v(f(b)).
$$

For a lower bound, go in the other direction. Exhibit $K(b)$ distinct cases by
giving constructions within budget. For each solver correct on the entire
family, count the cases on which every run finishes within $w$ work. Prove a
common upper bound $H_E(w)$ on that count. For verification choose a proposal
for each case and obtain the corresponding bound $H_V(w)$. Whenever the minima
are finite,

$$
K(b)\leq H_E(E(b)),\qquad K(b)\leq H_V(V(b)).
$$

The important step is proving the limits on how many cases one procedure can
handle cheaply. Many inputs can have the same answer. And even when every answer
differs, one instruction might report the right pair on every input. Section 7
shows how to prove both limits for a geometric goal.

## 3. Finding an answer by checking answers

Suppose exactly one of $g\geq2$ reports is right on each input. The reports are
a fixed finite list of designated choices. A proposal selects which choice we
are asked to check. Reporting a choice means ending at its specified branch. We
need no test of identity. If the proposal were encoded among the individuals, we
would have to count the actions used to read that encoding.

Keep the input fixed and allow only reads. Let $v_i$ be the minimum worst-case
reads to check choice $i$. A verifier can have a separate continuation for each
of the finitely many proposed choices. Thus $V=\max_i v_i$.

### 3.1 A bound in each direction

For finite costs,

$$
V\leq E\leq \sum_{i=1}^{g}v_i-\max_i v_i\leq (g-1)V.
$$

To check choice $i$, run a solver. Redirect its terminal branches to accept on
report $i$ and reject on all the others. Uniqueness makes every rejection
correct.

Conversely, reserve a most expensive choice for last. Check each other choice in
a fixed order. Stop at the first acceptance. If all reject, the reserved choice
must be right. Every test starts with the required input because the preceding
tests only read it. Adding their individual bounds gives the middle inequality.
The last follows by bounding each of the $g-1$ terms by $V$.

Each conversion preserves correctness on the whole family even when we measure
work only on $T_b$. Thus for the same fixed list of reports,

$$
V(b)\leq E(b)\leq(g-1)V(b).
$$

For two choices, **finding and checking cost exactly the same**. Even with
helpers and Change, this conclusion holds if the same operations, stock and
preservation rules apply to both tasks. Either conversion calls just one
procedure and redirects its answers.

### 3.2 Work and depth

For the read-only task, all $g-1$ checks can start together. Fix the
continuation for each pattern of results in advance. With unique correct reports
there can be at most one acceptance. Consequently the minimum worst-case
parallel depths of finding and checking are equal. One direction uses the solver
as before. The other runs depth-optimal checks together. These checks may spend
more work than the work-optimal ones.

These are finite prescriptions for each fixed list. They do not include a free
operation to scan a variable list, evaluate an arbitrary program or interpret a
stored table. A procedure given such data has to access them. If a check can
change the input or consume scarce stock, even running two checks successively
may require a separate construction.

### 3.3 What does a binary decision cost across all three stages?

Suppose the solver reports yes or no. We pay for making the input, deciding the
answer and checking the report independently. Could the third job change the
order of the total work?

Use the budget test of §2.3. Consider exact requests, each specifying the input
up to the relationships visible to the later stages. Put

$$
M(b)=\max_{D:\ I(D)\leq b} I(D).
$$

This is the largest minimum construction cost actually reached through budget
$b$. It can be smaller than $b$. We consider nonempty test sets with finite
stage budgets.

Let $J(b)$ be the least worst-case **sum on the same request** under the
following rules.

1. We may use a fixed construction for each specified request. The solver and
   checker must each work on the whole family, including inputs outside the
   measured set.
2. Each job starts afresh. The solver receives the input alone. The checker
   receives the input and a proposed report as in §3.1. Its verdict must be
   correct even if someone substitutes a false report. We charge it on the
   report the solver actually makes.
3. All three procedures can be chosen independently. They have their own working
   stock. Making the input a different way cannot narrow the set of cases tested
   at either later stage. The solver and checker have the same allowed actions
   and restrictions.

Then

$$
\max\{M(b),E(b)\}\leq J(b)\leq M(b)+2E(b)\leq b+2E(b).
$$

Take any combined budget. Dropping the last two jobs leaves enough to construct
every measured request. Dropping the first and last leaves a solver whose budget
holds on the entire test set. This proves both lower bounds. Adding them would
require a reason why both jobs must be expensive on the same case.

For the upper bound take a cheapest construction for each request, a solver
attaining $E(b)$ and a checker attaining $V(b)$. These choices are possible
since finite work budgets are integers. The checker fits its budget on either
report, so it also fits on the correct one. The sum is at most $M(b)+E(b)+V(b)$.
Now apply $V(b)=E(b)$ from §3.1. This last step only needs equality of the two
minimum work budgets.

The upper bound is at most three times the lower bound. Consequently

$$
J(b)=\Theta(\max\{M(b),E(b)\}).
$$

In particular,

$$
J(b)=\Theta(E(b))\quad\Longleftrightarrow\quad M(b)=O(E(b)).
$$

Necessity follows from $M(b)\leq J(b)$. For sufficiency, if $M(b)\leq cE(b)$
eventually, the combined budget is between $E(b)$ and $(c+2)E(b)$ there. **A
linear lower bound $E(b)=\Omega(b)$ suffices**, since $M(b)\leq b$. We can
therefore determine the relationship even before finding matching upper and
lower bounds on decision.

For example,
[dividing a line](../partition/the_cost_of_dividing_a_line.md#151-when-all-three-stages-start-afresh)
has this linear lower bound. The same task illustrates two ways the experiment
can change. Giving the checker a proposed division lets it test that division
directly. Letting the solver keep the construction branch can give it the answer
before it asks a single question. Neither experiment has the three independent
jobs just priced.

## 4. How much can one question reveal?

Number the $n$ individuals other than A and B for use in the proof. Give each
one a sign, positive for favoring A and negative for favoring B. We want all
$2^n$ patterns available.

A question about a Collection can certainly depend on many of its members. We
need a statement about the worst case for a given procedure.

### 4.1 One family of drawings for a finite list of questions

**Lemma.** Fix any finite list of permissible Similarity questions about these
individuals, including nested Collections. There is a drawing for every sign
pattern such that, throughout this family, the answer to each listed question is
constant or depends on just one sign. The choice of that sign may depend on the
question.

Use the drawings of
[§6 of The Cost of an Algorithm](../algorithm/the_cost_of_an_algorithm.md#62-a-configuration-where-no-creation-is-allowed).
Take orthonormal vectors $e_0,\ldots,e_n$. Draw individual $i$ at $e_i$ for
$i\geq1$, A at a unit vector $u$ and B at $-u$. Take the component of $u$ along
$e_0$ positive. All individuals are distinct. The difference of squared
distances from $e_i$ to A and B is $-4\langle e_i,u\rangle$.

Each Collection position has the form $a+c u$, with $a$ in the span of
$e_1,\ldots,e_n$. This follows by taking the averages at each step. On expanding
the two squared distances in a question and using $\lVert u\rVert^2=1$, their
difference therefore has the form

$$
b+\sum_{i=1}^n f_i\langle e_i,u\rangle.
$$

The coefficients are fixed by the question. For signs $x_i=\pm1$ put

$$
z=t e_0+\sum_{i=1}^n x_i w_i e_i,\qquad u=z/\lVert z\rVert.
$$

Choose positive weights $w_n,w_{n-1},\ldots,w_1$ in that order. At step $i$ make
$|f_i|w_i$ larger than $\sum_{j>i}|f_j|w_j$ for every listed question with
$f_i\ne0$. There are only finitely many demands. Now take $t>0$ large enough
that $|b|t>\sum_i|f_i|w_i$ for every question with $b\ne0$.

Since $\lVert z\rVert\geq t$, all questions with $b\ne0$ have fixed answers. If
$b=0$, the first nonzero coefficient determines which single sign controls the
answer. With no such coefficient the question always ties. The same weights work
for every pattern. The
[converse representation result](../../space/formalized.md) makes these drawings
legal examples. The Observer is given no axes, weights or dimensions.

### 4.2 What if the questions depend on the answers?

To prove a lower bound of $k$ reads, list all questions a fixed procedure can
ask through its first $k$ reads, on all branches. There are only three answers
per read. Independent simultaneous reads can be put in a fixed order for
counting work. We can include several procedures and every proposal in a fixed
finite list. This argument needs no bound on the rest of a run.

Apply the lemma once to that whole list. For the purposes of a lower bound we
can even tell the procedure which sign each question depends on and give it that
sign. A constant question reveals nothing. Thus we can prove necessity by
counting the individual signs that must be examined. We will use only ordinary
questions for the matching procedures.

## 5. An exact relationship among all three costs

### 5.1 Constructing the groups

Take $g\geq2$ designated groups of $d\geq1$ individuals each. The groups are
disjoint. Everyone in one group favors A. In each other group exactly one member
favors B and the rest favor A.

Start with A and B. A request prescribes the preference of each of the $gd$
named members subject to this rule. It leaves every other relationship open.
Supply one fresh member at a time, finishing its placement before proceeding.
Keep the earlier individuals fixed. The finished stock must consist of just
these members and the two anchors.

Create each individual and impose the requested strict preference. In a drawing
of any arrangement so far, either strict preference permits infinitely many
vacant positions. The prescription is consistent at every step. Conversely, any
drawing satisfying the request can be obtained by taking its successive
restrictions as the placements are made.

Every construction in this class needs $gd$ creations. If a placement makes no
imposed decision, a vacant position equally far from A and B is possible. For
instance, extend a drawing in a new perpendicular direction at the midpoint.
Reading answers cannot exclude this outcome. No later placement can repair the
tie. Consequently the minimum counts are attained together,

$$
(R_I,F_I,C_I)=(0,gd,gd),\qquad I=2gd.
$$

This is a minimum for the stated rule of finishing each fresh placement. It
assumes neither a charge for every fact that follows from one decision nor an
ability to make several unfinished placements at once.

### 5.2 Finding the group

Give the solver the group designations and the promise, with all $2+gd$
individuals fixed and no extra stock. Ask for the group whose members all favor
A. Asking everyone in $g-1$ groups suffices.

For the lower bound use §4. Whenever the solver examines a previously unexamined
member of a group, answer A until it examines the last member. At that point
answer B, eliminating that group. Keep answers to repeated questions consistent.
Stop this rule as soon as $g-1$ groups have been eliminated.

As long as two groups remain unfinished, either can be the winner. Put one B in
an unexamined position of each other unfinished group. These completions give
the same answers so far and require different reports. A correct solver cannot
stop. Eliminating $g-1$ groups takes at least $(g-1)d$ reads. Complete the last
group with all A. Thus

$$
E=(g-1)d.
$$

### 5.3 Checking a proposed group

The verifier receives the same input and a proposed group. It has the same
restrictions as the solver. Ask the $d$ members of the proposed group. Accept
exactly when all favor A.

For necessity, leave this group and one rival undecided. Fix a B in each other
group. Give A for every member examined in the two undecided groups. With fewer
than $d$ reads, both have an unexamined member. We can put the one remaining B
in either group without affecting the answers. The two required verdicts differ.
This works for every proposal, so

$$
v_i=V=d,\qquad E=(g-1)V,\qquad I=2(E+V).
$$

All the execution and verification work consists of reads. Each job separately
takes just one layer if enough reads can proceed in parallel. Zero layers would
give a fixed answer, which fails on some permitted input. For $g=4$ and $d=3$
these results prove all three separate minima of §1.

### 5.4 Does doing all three jobs require all that work?

Use the direct construction of §5.1, with every completion permitted. Start the
solver afresh and pass its report to a fresh verifier. No answers pass between
stages. In particular, the verifier must be correct even if someone substitutes
a wrong report. Measure combined work on the proposals actually made by a
correct solver.

The least worst-case combined work under these rules is

$$
2gd+(g-1)d+d=3gd.
$$

The upper bound follows by running the three procedures. The lower bound
requires a single case on which the solver and verifier together spend at least
$gd$ reads.

Apply §4 once to both procedures, including all possible proposed groups,
through $gd$ reads each. Follow §5.2 until $g-2$ groups have been eliminated. In
the two remaining groups keep answering A until the solver finishes examining
one whole group. Up to that moment both are still possible winners. The group
just finished now wins. Call it H. Call the other group J.

Continue the solver, keeping the B in J unexamined as long as possible. If it
examines everyone in J, place the B last. The solver alone has now spent at
least $gd$ reads. Otherwise, when the solver reports H, let $k>0$ be the number
of members of J whose signs it has never examined. It has spent at least

$$
(g-2)d+d+(d-k)=gd-k
$$

reads. We can still place the B at any of those $k$ positions.

Give the verifier A in H. In J keep the B among the $k$ positions until the last
of them is examined. Fewer than $k$ reads leave room for that B and also leave
some member of H unexamined by the verifier, since $k\leq d$. If we moved the B
to that member of H, the verifier would have received the same answers and would
have to reject. This alternative need only agree with the **verifier's**
observations. It needn't have led the solver to propose H.

Consequently the verifier must spend at least $k$ reads. Finish with the B in J.
We have a single allowed result of direct construction on which the solver
reports correctly and the independent verifier spends the required additional
work. This proves the sum.

If the verifier may trust the promise that a correct solver made the proposal,
it can accept immediately. If the solver may follow the prescription that
selected the preferences, it can report the group immediately. If the
constructor can restrict the other relationships to signal the winner, the list
of possible drawings must be reconsidered. Each change affects which
alternatives have to be distinguished.

## 6. What does the construction cost fail to tell us?

### 6.1 Keep the entire input family fixed

Prescribe a strict preference for each of $n\geq1$ individuals, this time
allowing all patterns. Use exactly the construction and stock rules of §5. Every
request costs $2n$. Consider three different goals on these same inputs.

| Permitted reports                                              |  $I$ | $E$ | $V$ |
| -------------------------------------------------------------- | ---: | --: | --: |
| Report the first individual's preference                       | $2n$ | $1$ | $1$ |
| Report whether everyone favors A                               | $2n$ | $n$ | $n$ |
| Report the first preference, or report unanimity for A if true | $2n$ | $1$ | $n$ |

In the first row a single read suffices and neither possible answer is always
right. In the second row examine the all-A case of §4. Leaving any one sign
unexamined allows it to reverse, changing the answer. Both questions have unique
reports, so §3 applies.

In the third row the solver can always give the first preference. No fixed
report works on every input. The verifier must also be able to check a claim of
unanimity, which takes $n$ reads in the worst case. Running a solver and
rejecting every different report would reject some correct proposals.

Thus verification can cost arbitrarily more than execution when there are
several right answers. Section 5 shows the opposite disparity with just one
right answer. Even knowing exactly which input requests we paid for doesn't tell
us which of these relationships to expect.

### 6.2 Can a bounded construction cost leave unbounded work?

Start with A and B. Construct their midpoint X by a creation and two ties.
Create Y without specifying any further relationships. This request costs at
most four actions. Keep these individuals fixed, allow fresh helpers and ask a
yes-or-no question.

Is AY a common measure of AX and XB?

This question has an algorithm on every allowed input. Starting with A and Y,
extend along AY in equal steps by reflecting the preceding point across the last
one. Compare the distance reached from A with AX after each step, starting with
AY. Accept on equality and reject on overshooting. Before placing a new
individual, test for an occupant among the supplied roles by the two midpoint
questions. Reuse an occupant when present. Earlier steps lie behind the new one.
If the current role is already X, equality is known. Each step has positive
length, so the procedure terminates. There is no need for a promise about the
direction of AY.

Draw A, X and B at 0, 1 and 2. Restrict attention to Y between A and X.
Acceptance is required exactly at $1/j$ for integers $j\geq2$. By
[§9.5 of the GCD paper](../gcd/the_cost_of_finding_the_gcd.md#95-is-it-easier-to-check-just-that-a-length-fits-both-arms),
a work bound $w$ on accepting runs permits at most $3^w5^{1+(w+3)w}$ such
positions. Each accepting position is isolated from the others, and the
equations for all bounded runs can isolate only finitely many. There are
infinitely many required positions.

Consequently $E(4)=V(4)=\infty$ for this binary task. The statement about $V$
concerns checking a proposed yes or no, by §3.1. All individual executions
finish. A cheap request left the decisive relationship open. This argument would
fail if the request had to specify the exact position of Y.

## 7. Measuring GCD by the cost of constructing the input

### 7.1 An exact request

Now require the constructor to put X at a **specified** fraction $t=p/n$ of the
segment AB, with $0<p<n$ and the fraction reduced. Start with A and B. Use
elementary questions and keep every placement straight with the endpoints. Allow
helpers and Change. These are the construction rules of
[§8.5 of The Cost of Finding the Greatest Common Divisor](../gcd/the_cost_of_finding_the_gcd.md#85-how-does-the-cost-of-construction-bound-the-cost-of-solving).

A solver gets A, X and B with the promise that AX and XB are commensurable. It
must produce a pair separated by their greatest common measure. The independent
verifier gets these three roles and a proposed pair among at most $m$ designated
individuals, for fixed $m\geq5$. It must check the proposed length wherever the
endpoints lie. All supplied individuals stay fixed. The solver and verifier may
create and Change helpers. Neither has to keep its helpers straight.

Take the test set of §2.3 with $I(t)\leq b$. Under a fixed solver stock cap of
at least nine and a fixed verifier stock cap of at least $m+9$, we have

$$
E(b)=\Theta(b),\qquad V(b)=\Theta(b).
$$

The first result is proved in the GCD paper. We give the comparison for both
tasks because the accepted proposals used in that paper to bound verification as
a function of $n$ require some care here.

### 7.2 One upper bound for both tasks

On any qualifying construction run let

$$
q=R_I+F_I,\qquad h=C_I+U_I.
$$

The
[construction bound](../gcd/the_cost_of_finding_the_gcd.md#81-where-did-x-come-from)
gives $n\leq3^{\min(q,h)}$. The GCD paper gives a
[solver](../gcd/the_cost_of_finding_the_gcd.md#6-how-much-work-did-that-take)
and a
[verifier](../gcd/the_cost_of_finding_the_gcd.md#93-what-does-verification-cost)
each using $O(\log n)$ work, including on incorrect proposals for the verifier.
Consequently their respective work on this input satisfies

$$
W_E,\ W_V=O\bigl(\min(R_I+F_I,C_I+U_I)\bigr).
$$

Both arguments of the minimum are at most $W_I$, since $U_I\leq F_I$. Choosing a
construction within budget proves the upper bounds. This comparison uses no
assumption that the verifier knows how a proposed segment was made.

### 7.3 One proposal for exponentially many inputs

Put $k=\lfloor b/3\rfloor$ for $b\geq3$. Each odd $p$ with $0<p<2^k$ gives an
input $p/2^k$ constructible by $k$ bisections, costing $3k$. Thus we have
$2^{k-1}$ distinct inputs within budget.

If we offer AX itself, only $p=1$ gives a correct proposal on this list. Instead
draw A and B at 0 and 1. Supply Y at $-1/2^k$ and propose **AY** on every input.
This is a legal four-individual test. Y stays distinct from the other three.
Every proposal on the list must be accepted. We are testing a verifier supplied
with a candidate, so we have included Y in its stock. We charge no action to the
verifier for making the proposal.

Fix an accepting record on the list. Keep Y fixed while varying X. Any
sufficiently close rational position of X with reduced denominator larger than
$2^k$ makes the same proposal wrong. Such positions occur in every interval. A
realization of this record therefore has to isolate the position of X by the
[argument of §3 of the GCD paper](../gcd/the_cost_of_finding_the_gcd.md#33-what-holds-for-every-algorithm).
More explicitly, on a small neighborhood the strict conditions persist. If X
varied on a connected piece of the tie equations there, its positions would
contain an interval and the same acceptance would occur at a wrong proposal. The
verifier must work on those nearby inputs even if their construction costs
exceed $b$.

Y contributes a fixed coefficient to those equations. X is still the only
varying input coordinate. With work bound $w$ and stock cap $s$ the count of
isolated positions therefore gives

$$
2^{k-1}\leq3^w5^{1+(s-1)w}.
$$

The same inequality holds for the solver by the GCD paper. Taking logarithms
proves both linear lower bounds. Crucially, the verifier had to do this much
work even on **accepted** proposals.

We can compare the elementary counts directly. Let $r,f,c$ bound reads, imposed
decisions and creations together on these tests for the indicated stage. There
are at most $c+f$ placements. The solver starts with three individuals and the
verifier in this test starts with four. Thus we need at most $2+c$ and $3+c$
dimensions respectively to draw any stage. The same count gives

$$
\begin{aligned}
2^{k-1}&\leq3^r5^{1+(2+c)(c+f)} &&\text{for execution},\\
2^{k-1}&\leq3^r5^{1+(3+c)(c+f)} &&\text{for verification}.
\end{aligned}
$$

Each inequality restricts what one procedure can do with three simultaneous
budgets. The budgets of the two procedures can differ.

### 7.4 What if we continue the construction?

In the bisections above, keep the two endpoints of the interval about to be
bisected for the last time. Its length is $2/2^k$ in units of AB. On placing X
at its midpoint we already have an endpoint and X separated by $1/2^k$. Since
$p$ is odd, that is the greatest common measure. The constructor can report the
pair with no additional action.

This works on the very family used to prove the lower bounds. A solver given
only A, X and B lacks the designated endpoint of that last interval in general.
An independent verifier is required to handle arbitrary proposals, including
false ones. The counts for continuing one construction and for starting the
other two tasks afresh answer different questions.

## 8. Which relationship should we look for?

Three questions decide which comparison we can make.

1. Which inputs does the construction budget permit? In §6 a fixed budget
   allowed infinitely many isolated cases. In §7 it bounded the denominator.
2. Which reports satisfy the goal? Allowing one more correct report in §6 made
   checking arbitrarily more expensive than finding.
3. What passes to the next stage? The verifier in §5 had to check even a correct
   report independently. In §7 the constructor could name the answer as soon as
   it finished placing X.

The [Lean checks](lean/README.md) cover the finite report conversions, the
independent budget bounds of §3.3, the Collection lemma and the separate group
lower bounds. The combined group lower bound and GCD application are proved in
the text.

## 9. Open problems

What changes when one stage can leave the next stage a useful individual, a
record of earlier decisions or an obstacle to a placement?

### 9.1 How does writing affect the cost of finding and checking?

For one correct report among $g$ designated choices, §3 proves
$V\leq E\leq(g-1)V$ with reads alone. For two choices the equality survives
creation and Change under the same rules for both tasks. For $g>2$, what upper
bound on $E$ in terms of $V$ survives when the checks need helpers or Change?

Even a failed check can leave individuals in places the next check needs. Under
a common stock cap, what work is necessary to prepare for the next check? More
generally, what bounds apply when the solver must construct the proposed result
itself, as in §7?

### 9.2 How much work can construction and execution share?

When does a cheapest construction minimize the combined work of construction and
execution? How much can we save overall by spending more on construction?

In §7.4 the last bisection supplies the answer. In §5.4 the solver starts
afresh. For a specified set of roles and facts passed to the solver, can we
determine the least remaining work for each construction budget? Include the
cost of making any extra record the solver needs.

[The Cost of Representation](../representation/the_cost_of_representation.md#64-the-exact-cost-of-saving-reads)
solves one instance starting with an existing input. It finds the minimum cost
of rearranging preferences for each limit on a fresh reader's work.

[How Much Work Can a Longer Prescription Save?](../description/how_much_can_a_prescription_save.md#54-what-if-we-change-the-first-question-too)
studies a related case where only the choice of continuation passes between two
read-only jobs. It gives the exact cost of recovering every preference after an
arbitrary first report, as a function of which preferences the continuation
determines. The cost of preserving physical helpers remains a separate question.

### 9.3 What is it worth to preserve evidence?

Could retaining selected midpoints make a proposed GCD cheaper to check? How
much extra work or stock must we spend preserving evidence to bring independent
verification within a given budget?

If the input doesn't guarantee that a claimed midpoint really is one, charge the
verifier for establishing that fact before relying on it.

### 9.4 Which combinations of all three stage costs are possible?

Fix the requests, goal and rules for passing results. A budget $(i,e,v)$ is
feasible if compatible procedures guarantee construction within $i$, execution
within $e$ and verification of every proposal, right or wrong, within $v$.

With independent choices of procedure and fixed input ranges, the three minima
suffice together. What are the minimal feasible triples when earlier choices
affect the roles, relationships or evidence available later?

[How to Find Bounds](../bounds/how_to_find_bounds.md#47-which-lists-of-optimal-choices-are-possible)
shows that any nonempty finite list of mutually incomparable triples can be the
full list of optimal budgets for reads, imposed decisions and creations. Can
every such list occur for the three stages, or does the obligation to construct,
solve and check the same task restrict the possibilities?
