# The Cost of an Algorithm

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

Start with two Entities A and B and a group of $n$ others. Create one more
Entity for each member of the group that is more similar to A than to B. Keep
the original individuals fixed.

How many questions must the Observer ask? We prove that $n$ are necessary in the
worst case, even if a single question can involve arbitrary finite Collections.
All $n$ can be asked together. The goal determines exactly how many creations
are necessary on each input.

We use this problem to distinguish the cost of an algorithm from the cost
imposed by a task. We define both in terms of the Observer's actions, without
choosing a computer to carry them out. We keep reads, imposed decisions and
creations separate and ask how few of one suffice under limits on the other two.
In a second task we show how allowing Change can reduce the minimum number of
additional Entities from $n$ to zero. We also ask what it costs to construct the
input, execute the procedure and verify a proposed result. Sometimes
construction alone does all the work of solving the problem. An independent
check can still require additional questions.

## 1. What Does It Cost to Do Nothing?

Suppose I show you four Entities besides A and B. I ask you to create one new
Entity for each of the four that favors A over B.

You ask the first one. It favors B. You ask the second. It's equally similar to
both. The third and fourth favor B.

You're done. You haven't changed anything.

Well, I could have accomplished exactly the same thing by doing nothing at all.
What did I need you for?

The trouble with my procedure is that I would also have done nothing if all four
had favored A. I need a procedure that works whichever configuration I start
with.

Now we have two questions. How much work did **your procedure** do on this
configuration? How much work would **any correct procedure** have to do?

## 2. What Is an Algorithm?

### 2.1 Configuration

A configuration consists of the individual Entities that exist and the
Similarity relationships among the permitted participants. A participant may be
an individual or a Collection. We use the definitions of
[Space From Reason Alone](../../space/space_from_reason_alone.md).

Write $\sigma(X;A,B)$ for the question of which of A and B is more similar to X.
The possible answers are A, B and a tie. Write $A\succ_X B$ for the first answer
and $A\sim_X B$ for the tie.

Distinguish three things we can give the Observer.

1. We can designate individuals or a finite group of them. A and B are the two
   designated individuals in our example.
2. We can give information about them. For example, we could promise that no
   member of the group ties.
3. We can let the Observer ask questions. The answers can be determined by the
   configuration long before the Observer knows them.

The letters we use to refer to individuals give away no information about the
answers. Renaming everything consistently must leave the task unchanged.

A complete configuration supplies answers to all permissible questions. A finite
record states only some decisions. It is consistent if those decisions have a
common completion. An algorithm working from a promise has to succeed in every
permitted case. It can't assume an unasked question will happen to come out in
its favor.

### 2.2 Where is the geometry?

Consider three individuals X, A and B. We can specify $A\sim_X B$ without
drawing a triangle. We can even specify the task of creating such an X.

Under the full space axioms, every consistent finite record admits a Euclidean
drawing. This is a consequence of the
[representation theorem](../../space/formalized.md). A partial record may admit
many different drawings. The Observer never has to find one to ask the question.

There is a reason to keep the decisions themselves in our definition. Put A at 0
and C at 4. Put B at either $-1$ or $-3$. In both drawings $AB<AC<BC$. The whole
ordering of the three distances agrees. Yet A's preference between B and the
Collection $(A,C)$ reverses. The old ordering alone would throw away information
that can affect a run.

The Observer is never given a number of dimensions. If the proof puts A at 0 and
B at 1, it has chosen a scale for a drawing. That choice supplies no Similarity
answers, no marks along AB and no way to place another individual by giving its
coordinate. A promise that X lies between A and B describes relationships among
those three individuals. It says nothing about where a fourth will be.

To put H halfway between A and B when that place is vacant, create H and impose
both ties

$$
A\sim_H B,\qquad H\sim_A(A,B).
$$

The first alone also permits an equilateral triangle. Together they force the
midpoint by
[§12 of the space paper](../../space/space_from_reason_alone.md#12-the-first-line).
This constructs a first equal step on either side of H. An algorithm that needs
more marks must account for them too. An algorithm can also work directly with
the given individuals without first constructing a ruler.

### 2.3 Goal and task

A goal states what has to be true when we finish. It must be possible to
determine whether it holds by finite inspection of the resulting configuration
with the roles and parameters of the task. We call this being **statically
observable**.

For example, "there are exactly eight individuals" is observable. "At some point
the Observer asked a particular question" is a condition on a run. If we want
the latter to be observable at the end, we have to require a record of it.

A **task** gives a starting configuration and a goal. A **family of tasks**
describes the cases to be handled by the same procedure. The description
includes what is given to the Observer, which actions are available and which
individuals must stay fixed. In §1 the original group remains designated even
after we create more individuals.

The goal can require a particular arrangement, a designated answer or simply a
number of individuals. To count seven individuals we needn't care how far apart
they are.

### 2.4 Actions

Here are the actions we'll count. We keep separate entries because a task can
require one kind of action while allowing us to avoid another.

| Count | One action                                                            |
| ----- | --------------------------------------------------------------------- |
| $R$   | Read the answer to one elementary Similarity question.                |
| $C$   | Create one fresh individual.                                          |
| $F$   | Make one elementary Similarity decision in specifying a construction. |

Different individuals are already distinct. A copied role still designates the
selected individual. Neither fact requires a test. When an algorithm needs to
recognize a point from the data, it must give the questions that do so. For
example, the
[stack reader](../../computation/computation_on_a_line.md#4-how-can-we-read-it)
recognizes the empty word by a tie between its endpoints. A task cannot supply
two opaque references and silently grant the procedure a branch on whether they
coincide.

We can create an individual without asking anything about it. If we want to put
it somewhere in particular, we have to specify the relationships that accomplish
that. Charge each decision. Creation cannot supply an answer about the old
individuals as a side effect.

Creation preserves earlier answers. Before making a decision about a new
individual we must create it. Every prescribed step has to be consistent. We
can't try an inconsistent construction and branch on its failure.

For the elementary vocabulary we'll use ordinary questions on three distinct
individuals and the question of §7.2 of the space paper,

$$
\sigma(A;B,(A,C)).
$$

A compound construction costs all the actions used to carry it out, recursively.
If we retain a result, we needn't pay for finding it again. The cost of
resolving a nested Collection question can include creating individuals, as
shown in [The Cost of a Question](../query/the_cost_of_a_question.md). The
number of parentheses by itself tells us little about that cost.

A task may specify a different vocabulary. We must state it when giving a
minimum. In §6 we'll even allow a competitor to treat every permissible
Similarity question as elementary.

### 2.5 Change

The
[time paper](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
adds an ability to those we used to construct space. The Observer can change the
Similarity relationships of an existing Entity.

A Change keeps the same individuals. Choose one, X. Specify the new
relationships by finitely many decisions. Every answer about participants formed
without X must stay the same. An answer involving X, even inside a Collection,
can change. The resulting answers must be jointly consistent. If the decisions
leave several possibilities, the procedure must work for all of them. The
Observer gets no report of the other answers that changed.

Count one $F$ for each elementary decision specifying the Change. Record the
number of Changes as $U$. A Change in this model specifies at least one
relationship of the chosen individual. An empty instruction leaves everything
alone. Thus $U\leq F$. The cost of a Change is the work of its specification.
There is no additional action or layer for applying it. Its decisions take
effect together once all are ready. A later read must wait for them. We never
charge for the other answers that follow from them.

For example, placing a fresh point at a vacant midpoint by two ties costs one
creation and two imposed decisions. Putting an existing helper there costs just
the two decisions. In the second case $U=1$ and $F=2$.

A result remembered from before a Change is still a fact about that earlier
configuration. To use it as a current answer we need a reason why it survived.
The same applies to the information used to check a goal. If an input must
remain available for inspection, keep it fixed or specify what must record it.

Sections 4.1–4.3 use only the operations of the space paper. Section 4.4
compares the two sets of operations. In §§5–6 we allow Change on helpers but
keep the original individuals fixed throughout.

### 2.6 Procedure and run

A procedure is a fixed finite prescription for using the actions. It may name
the next action for each answer, repeat an earlier part, undertake independent
actions together and stop. A run is one actual execution of that prescription.

For example, "if X favors A, create an individual" uses one read and, on that
branch, one creation. The answer selects a continuation already specified in the
procedure. We count the question once.

There are limits on what can be hidden in that sentence.

- A reference must come from the input, a creation or the result of a specified
  construction. "Use the closest point" requires a procedure for finding it.
- A fixed continuation can use the roles already at hand in a different order.
  It can't evaluate an arbitrary function of the input to choose the next
  action.
- A rule for each member of a given finite group stands for one instance per
  member. The instances have no inherent order. If we have to find the group
  first, include that work. If we need to choose a member by testing a property,
  include the tests. A rule may use the sole successful member when it
  establishes uniqueness.
- An unbounded sequence of past answers, a list of addresses or a table of
  instructions is never implicit in a branch. If the procedure needs such data,
  specify how they are supplied or constructed and accessed.

A fixed instruction to go back to an earlier question describes which question
occurs next. It doesn't ask a second question. In the sequential case a finite
chain of such transfers between actions can be replaced by its destination. With
finitely many roles, even fixed rearrangements of the roles can be composed in
advance. A cycle of transfers with no exit can't occur on a terminating run.

These conventions measure the actions of the construction. They allow no extra
step of unspecified reasoning between actions. If the procedure itself is
supplied as data to another procedure, finding out what it says is a task of its
own. We study that task in
[The Cost of Running a Program on a Computer](../computer/the_cost_of_running_a_program_on_a_computer.md).

### 2.7 Algorithm

An **algorithm** is one procedure that reaches the goal for every task in a
family. Each required run must finish after finite work, including the work of
choosing the actions. There needn't be a common bound on the lengths of runs
across the family.

It matters that it is one procedure. We could solve each instance of §1 with a
separate instruction saying exactly how many individuals to create. Who worked
out which instruction to supply?

## 3. From a Run to Its Cost

### 3.1 Cost functions

For a run $h$ of algorithm $P$ on configuration $K$, start with the three counts
together,

$$
(R_P(K,h),F_P(K,h),C_P(K,h)).
$$

For example, placing a fresh midpoint by two ties has costs $(0,2,1)$. Placing
an existing helper there has costs $(0,2,0)$. The two procedures ask the same
number of questions and specify the same number of relationships. They differ in
the number of individuals that must exist afterward.

These counts are the cost functions of the algorithm. We suppress $h$ when the
counts are determined or a worst case has been specified. A deterministic
procedure can still have several permitted runs if a construction leaves some
answers open. We record the number of Changes $U$ separately.

The stock starts with the set $E$ of individuals. Every creation adds one and no
action removes one, so the peak stock is $S=|E|+C$. Forgetting how to refer to
an individual doesn't undo its creation. Several roles can name the same Entity.
If the number of simultaneous roles or the size of the fixed description
matters, record those separately.

### 3.2 When should we add the costs?

If we want the number of Similarity decisions, count $Q=R+F$. If we want the
number of elementary actions on one thread, count $W=R+F+C$. We call the latter
**unit work**. More generally a choice of prices gives

$$
W_{x,y,z}=xR+yF+zC.
$$

The axioms assign no prices. All uses of $W$ without subscripts in this paper
give each action one unit. Neither this sum nor any of the three counts measures
physical time.

A relationship between the counts answers a different question. Suppose the goal
forces $C=k$ on a particular input. Regardless of prices, it is impossible to
replace one of those creations by a thousand reads. In §5 we will see exactly
this situation. Other goals let one kind of action replace another. We need to
keep the counts separate to discover which case we have.

### 3.3 How to find the counts

Follow the branches of the procedure. For an action that occurs at most once,
its contribution is $[P]$, one when the condition $P$ for reaching it holds and
zero otherwise. For a loop count every visit. Add these contributions separately
for each kind of action.

There is no charge for verifying the goal unless the procedure actually does it
or the task requires it. The proof that the algorithm succeeds on all inputs is
never a loop the Observer has to execute.

### 3.4 Independent actions

Two parts of a construction can proceed independently when neither needs a
result of the other and both can be carried out together consistently. For
example, two requests to create different individuals at the very same midpoint
would fail the second condition. A read whose answer a Change can alter must be
ordered with respect to that Change. Two updates can run together only if both
orders give the required results and neither depends on the other.

Give each action one layer after its prerequisites. The depth $D$ is the length
of the longest chain of dependent actions for this execution. Independent parts
add their work and take the greater of their depths. Successive parts that must
wait for one another add both work and depth.

The number of actions in each layer gives the available parallel work. The sum
of these numbers is $W$. On a single thread the same actions can be carried out
in dependency order. On several threads the amount assigned to each also depends
on the schedule. The axioms specify no number of workers or price for supplying
them.

### 3.5 What does it cost to supply the input?

Where did the four individuals in §1 come from? If we were given them, we can
start by asking questions. If we were given only A and B, we have a different
task. Before we count a single action we have to say which four individuals we
are supposed to supply and how we learn what was requested.

There are three costs we can ask for separately.

| Task               | What is supplied?                        | What must the Observer do?          |
| ------------------ | ---------------------------------------- | ----------------------------------- |
| Input construction | Starting configuration and request       | Construct the requested input.      |
| Execution          | An input meeting the specification       | Reach the goal.                     |
| Verification       | The input evidence and a proposed result | Accept exactly when the goal holds. |

For each we can analyze a particular procedure or ask what every correct
procedure must spend. Each has its own reads, imposed decisions, creations,
Changes, depth and peak stock. We can also ask for a **combined** run. For
example, require the Observer to construct the input and then reach the goal.

The first problem is itself an algorithm problem. We can ask how much it costs
to construct one particular arrangement by a fixed prescription. We can also
supply a request as data and ask for one procedure that handles every request.
In the second case we must give the representation of the request and count the
actions that read it. Choosing a different prescription for every arrangement
doesn't give us that procedure.

Specify exactly what passes from construction to solution. Every helper still
exists. Which individuals have designated roles? Which must stay fixed? Can the
procedure continue on the branch that constructed the input, or must it start
again with just the stated roles and promises? The restrictions of §2.6 on
remembering answers still apply.

Write $a(h)=(R(h),F(h),C(h))$. For one construction run $p$ followed by one
permitted continuation $q$, starting with $e$ individuals,

$$
\begin{aligned}
a(pq)&=a(p)+a(q),\\
U(pq)&=U(p)+U(q),\\
S(pq)&=e+C(p)+C(q).
\end{aligned}
$$

The solution starts with $e+C(p)$ individuals. Adding the two peak stocks would
count these individuals twice. If all solution actions must wait for
construction to finish, the depths add. If some can start earlier, use the
actual dependencies of §3.4.

### 3.6 When can construction do all the work?

Suppose we are to put X three eighths of the way from A to B on a line. Bisect
AB, then its left half, then the interval from one quarter to one half. Keep the
left endpoint Y of that last interval. Each bisection uses the two decisions of
§2.2. With A and B supplied, the total is three creations and six imposed
decisions. Starting from no individuals would add two creations for A and B.

Now produce the greatest common measure of AX and XB. One eighth of AB fits
three times in AX and five times in XB. Since three and five are coprime, that
eighth is the answer. We can report Y and X immediately. Every action in this
run was an action of input construction. If we had been given just A, X and B,
no pair would have had the required separation.

Even if the answer exists, finding which individuals to report can take work.
For example, if we know only that one side is the greatest common measure, we
can ask X which endpoint it favors. A procedure that already knows which side to
report can omit that read.

Each task has its own feasible budgets as in §6.6. To test a combined
construction and execution budget $b$, one procedure has to fit every
construction run $p$ within $b$ and every continuation of that run within
$b-a(p)$, component by component. The procedure can use only the information
passed to it.
[How to Find Bounds](../bounds/how_to_find_bounds.md#34-when-do-stage-bounds-add)
shows when this gives equality of minimum costs. The
[GCD paper](../gcd/the_cost_of_finding_the_gcd.md#8-constructing-the-input)
proves that nine actions are optimal among procedures that create one point at a
time, force it straight with A and B before proceeding, and use the elementary
questions of §2.4 without Change.

### 3.7 What does it cost to verify the goal?

Suppose I hand you three individuals A, H and B and claim that H is halfway
between A and B. I tell you nothing about how I obtained them. Do you believe
me?

Ask the two questions in §2.2. Accept if both answers are ties and reject
otherwise. With the elementary questions of §2.4 the worst-case cost is exactly
two actions. We can ask both at once, so the minimum depth is one.

Why can't one action suffice? Only a read could distinguish the cases. A strict
answer at a true midpoint persists under a small displacement of H. The only
ordinary tie there compares A and B at H. It also holds in an equilateral
triangle. The only half-distance ties say that AH or BH is half of AB. Each
separately allows H to move around a circle. Whichever single question we ask, a
wrong answer to the midpoint problem can look right.

A **verifier** is a fixed procedure that terminates on every admissible
proposal. Every permitted run must accept when the proposal satisfies the goal
and reject when it doesn't. These are two specified stopping branches. If a
record of the verdict is required, count its construction. The input promises
remain in force. The truth of the proposed answer is never a promise.

Specify what the verifier receives. For a goal about the final configuration,
the verdict concerns that configuration as supplied. Helpers created during
verification cannot count toward meeting the original goal. For a goal relating
input to output, preserve the relevant inputs or state what record of them is
available. Fix which individuals the verifier may change and which extra
evidence the proposer may supply. An additional claim offered as evidence must
itself be checked unless independently trusted. If the available evidence is
identical in a correct and an incorrect case, no procedure using it alone can
distinguish them.

Static observability in §2.3 says what can be determined by finite inspection.
To give an upper bound for verification we must exhibit the procedure and price
its actions. Include false proposals in the worst case. Specify how the size of
the proposal is bounded, if at all. Even for one fixed input a verifier might
face proposals of unbounded complexity.

For example, let $E_N$ be the set of admissible input and proposal pairs under
the stated size limits. For a verifier $V$ and a run $h$ on a pair $e$, write
$W_V(e,h)$ for its unit work. Then

$$
W_{\mathrm{verify}}^*(N)=
\inf_V\ \sup_{e\in E_N}\ \sup_{h\text{ a run of }V\text{ on }e} W_V(e,h).
$$

Each verifier must be correct on the whole family. We can also bound accepting
and rejecting runs separately, or apply the budgets of §6.6 to all runs of the
same verifier. Minimizing each count with a different verifier can give a
combination that no single procedure attains.

### 3.8 When should we charge for verification?

The Observer that made H by imposing both ties can already guarantee the
midpoint. The proof of this fact costs it no further actions. A second Observer
receiving only A, H and B still has to ask the questions. If we require that
independent check after constructing H, the two reads belong in the combined
cost. If the procedure itself already performed the required checks, count each
action once.

For a construction run $p$, execution $q$ and check $v$ actually performed in
sequence, §3.5 gives

$$
\begin{aligned}
a(pqv)&=a(p)+a(q)+a(v),\\
S(pqv)&=e+C(p)+C(q)+C(v).
\end{aligned}
$$

The depths add when each stage must await the previous one. Use the same rule
for $U$ as for the action counts. If the check is independent, the verifier must
still reject incorrect proposals even when the particular solver we use never
produces one. Its most costly rejection may never occur in the combined run. We
cannot simply add three independently minimized worst-case costs.

[Verifying the GCD](../gcd/the_cost_of_finding_the_gcd.md#9-verifying-the-gcd)
gives a case where accepting correct proposals alone forces unbounded work
because the verifier must also reject nearby incorrect ones.

## 4. Local Analysis

### 4.1 How much depends on the input?

Begin with three different individuals A, B and C. The goal is to finish with
four individuals if none of the three ordinary questions ties, and three
otherwise.

1. Ask $\sigma(A;B,C)$. Stop on a tie.
2. Ask $\sigma(B;C,A)$. Stop on a tie.
3. Ask $\sigma(C;A,B)$. Stop on a tie.
4. Create one individual and stop.

Call the three tie conditions $a,b,c$. Then

$$
\begin{aligned}
R &= 1+[\neg a]+[\neg a\land\neg b],\\
C &= [\neg a\land\neg b\land\neg c],\\
F &= U=0,\qquad S=3+C.
\end{aligned}
$$

| First tie | Reads | Creations | Peak stock |
| --------- | ----: | --------: | ---------: |
| At A      |     1 |         0 |          3 |
| At B      |     2 |         0 |          3 |
| At C      |     3 |         0 |          3 |
| No tie    |     3 |         1 |          4 |

Another procedure asks all three questions together. It always pays for three
reads. If a creation is needed it can follow in the second layer. Neither
procedure needs a way to compare two arbitrary distances.

### 4.2 A loop whose cost depends on the configuration

Begin with O, X and R. We are promised that X lies strictly between O and R and
that repeatedly bisecting the interval from O to R, keeping the half at O, would
eventually put a midpoint at X. No number of bisections is given.

The goal is that some individual Y makes X the midpoint of O and Y. An existing
individual will do. Extra individuals are allowed.

Keep R as the current endpoint. Ask whether X is equally similar to O and the
current endpoint. If it is, stop. Otherwise bisect the current interval, use its
midpoint as the new endpoint and repeat.

A bisection of P and U creates T and imposes two ties,

$$
P\sim_T U,\qquad T\sim_P(P,U).
$$

By the [midpoint theorem](../../space/formalized.md), these decisions put T
halfway between P and U. Both decisions can be made together after creation. On
the promised inputs a negative test guarantees that the new midpoint is vacant.
Each earlier endpoint is farther from O.

For the proof normalize O and R to 0 and 1. The promise says that X is at
$2^{-m}$ for some integer $m\geq1$. The test succeeds on visit $m$. Thus

$$
R_P=m,\quad C_P=m-1,\quad F_P=2(m-1),\quad S_P=m+2.
$$

The starting count was always three. Even on inputs of that one cardinality, the
cost of this procedure has no finite upper bound.

### 4.3 What if we change the procedure?

Ask the same first question. If there is a tie, stop. Otherwise extend O through
X by creating Y and imposing

$$
O\sim_X Y,\qquad X\sim_O(O,Y).
$$

These are the very same midpoint decisions with a different role filled by the
new individual. The required mark $2^{1-m}$ lies strictly between X and R when
$m>1$, so it is vacant. We have

$$
R_{P'}=1,\quad C_{P'}=[m>1],\quad F_{P'}=2[m>1],
\quad S_{P'}=3+[m>1].
$$

When $m>1$ none of the existing individuals can fill the role of Y. At least one
creation is necessary. The second procedure therefore minimizes creations on
every input in the family. The long search was a property of the first
procedure.

### 4.4 What is the value of Change?

Give the Observer two fixed individuals A and B and $n$ others. Each of the
others favors B. The goal is to have at least $n$ individuals other than the
anchors favoring A. The goal doesn't say which ones.

Without Change, every one of the original $n$ will still favor B when we finish.
All $n$ witnesses must be new. We can create one per original member and make
each favor A. The minimum peak stock is $2n+2$.

With Change, make each original member favor A. This uses $n$ updates and $n$
imposed decisions. No creations are needed. The minimum peak stock is $n+2$,
since we start with that many. In fact, with A and B fixed, each creation or
Change can contribute at most one new witness. For a Change to X, every other
member's question about A and B keeps its answer. Thus $C+U\geq n$ even if we
mix the two methods.

Why can we always make the requested decision? In a proof drawing extend the
line from B through A. Every position beyond A is closer to A than to B. There
are only finitely many occupied positions, so we can choose a vacant one. Leave
all other points in place. The converse of the representation theorem supplies a
consistent arrangement. The Observer only specifies which anchor the individual
favors. It never has to find the vacant position in the drawing.

Here are the costs of the two procedures, assigning one instance to each
original member. For $n>0$ the first procedure has two layers. The second has
one. The decisions at different individuals can be made together, since we can
choose distinct vacant positions beyond A for all of them.

| Procedure            | $C$ | $U$ | $F$ | $W$  | Peak stock |
| -------------------- | --- | --- | --- | ---- | ---------- |
| Create, then specify | $n$ | $0$ | $n$ | $2n$ | $2n+2$     |
| Change in place      | $0$ | $n$ | $n$ | $n$  | $n+2$      |

Since $C+U\geq n$ and $U\leq F$, we have $W\geq n$. Changing in place therefore
minimizes work as well as stock.

We can also use these same $n$ individuals as memory. Give each one either
preference. Read a designated individual by asking which anchor it favors. To
write a supplied choice, read it first and change it only if necessary. A write
to X preserves every other member's answer, even if it changes some questions
about Collections containing X. Over $t$ successive writes with $r$ reversals
this procedure has $R=t$, $U=F=r$, $W=t+r$ and peak stock $n+2$. Reading a
_designated_ individual leaves open the cost of finding that individual from an
address.

## 5. From a Goal to an Algorithm

### 5.1 The family of tasks

Return to the problem in §1. The initial set is $E=\{A,B\}\cup X$, where A and B
are distinct and neither belongs to the given finite group $X$. These are all
the individuals initially present. They must remain fixed. This ensures that the
goal can be checked against the original preferences. We make no promise about
their Similarity relationships beyond consistency.

Let

$$
n=|X|,\qquad k(K)=|\{x\in X:A\succ_x B\}|.
$$

The goal is that the final number of individuals be exactly

$$
n+2+k(K).
$$

This is statically observable. In the final configuration we can still ask every
original member of $X$ about A and B. All their old answers are preserved. We
can compare the number favoring A with the number of individuals outside the
original group and the two anchors.

The goal says nothing about which new individual belongs to which old one. It
doesn't even require the Observer to find the number $k$ and write it down.

### 5.2 A procedure

For each $x$ in the original group, ask $\sigma(x;A,B)$. If the answer is A,
create one individual. Stop when all instances have finished.

The construction is finite. It refers only to the original members, so creating
a new individual never adds another test. We specify no further relationships
for the new individuals. The extension theorem of the space paper guarantees
that the creations are possible.

For example, put A at 0, B at 10 and C, D, E and F at 1, 5, 3 and 8 on a line. C
and E favor A, D ties and F favors B. We can carry out the procedure from the
answers alone.

![Four independent questions. The answers at C and E each lead to a creation. The other two branches end after their questions.](figures/actions.svg)

_Figure 1._ Six actions in two layers. The two new individuals need no
prescribed positions.

### 5.3 The cost functions

There is one read per member. The creation count is the sum of the conditions
for reaching each creation,

$$
C_P(K)=\sum_{x\in X}[A\succ_x B]=k(K).
$$

The remaining costs follow directly.

$$
\begin{aligned}
R_P(K)&=n,\qquad F_P(K)=U_P(K)=0,\\
W_P(K)&=n+k(K),\\
S_P(K)&=n+2+k(K),\\
D_P(K)&=[n>0]+[k(K)>0].
\end{aligned}
$$

For Figure 1 these give six units of work, peak stock eight and depth two. One
thread can do all six actions. With one thread per member the loads are
$2,1,2,1$. With two threads, assigning C and D to one and E and F to the other
gives loads $3,3$. These are costs of assignments of the very same actions.

## 6. Global Analysis

### 6.1 What does the goal force?

Fix a family, including the information supplied to the Observer and the
permitted actions. To prove sufficiency, exhibit an algorithm and bound its
costs. To prove necessity, show that every algorithm meeting those conditions
must pay the claimed cost.

For example the minimum worst-case number of reads at group size $n$ is

$$
R^*(n)=\min_{P}\ \sup_{K:\,|X|=n} R_P(K),
$$

where $P$ must solve the whole family. The supremum allows a procedure with no
finite worst-case bound at a particular size, as in §4.2. When some finite bound
is achievable there is a least integer bound. Separate minima needn't be
attained by the same procedure.

We can also put a restriction on one resource before minimizing another. This
gives questions such as "how few decisions suffice if we forbid all helper
individuals?" We need no prices to compare two procedures when one is at least
as good on every count.

For §5 every correct run has exactly $k(K)$ creations. Each creation adds one,
none can be undone and the final count is specified. Thus the peak stock is
forced too, on **each** input. Even a temporary helper would have to fit into
the required final count.

For $n>0$ a single layer cannot suffice in the worst case. Any creation chosen
before receiving an answer would also take place when every member ties. That
would violate the goal. Some input requires a creation, so a read and a
dependent creation are necessary. Section 5 attains two layers.

How many reads are necessary? Our algorithm asks each member separately. Could
one question about a Collection settle the matter for several members at once?

### 6.2 A configuration where no creation is allowed

**Theorem.** For every $n$, the minimum worst-case number of reads in §5 is $n$.
This holds even if we let a competitor ask any permissible question about finite
Collections for one read.

For $n=0$ the empty procedure suffices. For $n>0$ we'll give a single input
where every correct procedure needs at least $n$ reads. It is an input on which
the procedure must do nothing to the configuration.

In a proof drawing take $n+1$ mutually perpendicular unit vectors
$e_0,e_1,\ldots,e_n$. Put the members of $X$ at $e_1,\ldots,e_n$. Place A at
$e_0$ and B at $-e_0$. Everybody ties. No creation is allowed. All existing
individuals are protected inputs. Even if we allow Change on new individuals,
there can be no first Change on this run.

Now let A be any unit vector $u$ with positive component along $e_0$ and put B
at $-u$. The individuals are still distinct. The converse of the representation
theorem guarantees a legal configuration for each such choice. The difference of
the squared distances from $e_i$ to A and B is

$$
\|e_i-u\|^2-\|e_i+u\|^2=-4\langle e_i,u\rangle.
$$

Thus $e_i$ favors A exactly when the $i$th component of $u$ is positive.

### 6.3 How much can a Collection question see?

For any fixed expression the mark in our drawings has the form

$$
v+c u,
$$

where $v$ is in the span of $e_1,\ldots,e_n$ and $c$ is a scalar. This is true
for the individuals. Taking the mean of the marks of two members preserves the
form, so it holds at every finite nesting depth.

Subtract two such marks. Their difference has the same form. Its squared length
is

$$
\|v+c u\|^2=\|v\|^2+c^2+2c\langle v,u\rangle.
$$

Here we used $\|u\|=1$. Subtract the two squared lengths compared by a question.
We obtain a constant plus a single linear expression,

$$
b+\langle w,u\rangle,
$$

with $w$ in the span of $e_1,\ldots,e_n$. The sign determines the answer. At
$u=e_0$ the expression is just $b$.

### 6.4 Why fewer questions fail

Run any proposed correct procedure on the all-tie input of §6.2. Suppose it asks
$q<n$ Similarity questions. Take the vectors $w_1,\ldots,w_q$ of the questions
it actually asked, including questions chosen in response to earlier answers.

In an $n$-dimensional space there is a nonzero vector $d$ perpendicular to all
$q$ vectors. Indeed the linear map taking the $q$ inner products has rank at
most $q$. Choose the sign of $d$ so that at least one component is positive. Put

$$
u=\frac{e_0+d}{\|e_0+d\|}.
$$

Every one of those $q$ questions has precisely the same difference of squared
lengths as before. By induction the procedure follows the same branches and
stops without creating anything. For parallel questions apply the same argument
one layer at a time.

Yet at least one member now favors A. The procedure fails on that input, a
contradiction. Section 5 gives the matching upper bound.

The proof did not assume that the procedure examines members one at a time. Even
giving away the work of preparing each Collection cannot beat the bound. And
although every member ties in our first drawing, questions about other triples
or Collections needn't give ties. We preserved their answers too.

### 6.5 What did we minimize?

For the whole family the simple procedure attains the exact worst-case minimum
of reads and of depth, and the exact creation and peak stock requirements on
every configuration with the original individuals fixed. For unit work, $n$
reads are sometimes necessary and $2n$ actions always suffice. This proves order
of growth $\Theta(n)$ for worst-case work. We haven't added the separate
worst-case lower bounds to claim an exact minimum of $2n$. The input used to
force $n$ reads requires zero creations.

The drawing in the proof can have dimension $n+1$. Restricting all inputs to one
line would give a different family. A lower bound for this family does not
automatically transfer to that one.

### 6.6 What is the complexity of the problem?

For a test set of size parameter $n$, call $(r,f,c)$ **feasible** if there
exists one algorithm correct on the whole family for which every run on every
test input satisfies

$$
R\leq r,\qquad F\leq f,\qquad C\leq c.
$$

These are limits on what we may spend. For example, if five reads suffice, a
budget of six also suffices. A feasible triple is **Pareto optimal** when no
other feasible triple reduces a count without increasing another. The collection
of these minimal triples is the Pareto frontier.

We can state the same question three ways. Let $R_{\min}(n;f,c)$ be the least
read budget compatible with the other two limits. Define the corresponding
functions for imposed decisions and creations in the same way. Use infinity if
no finite budget suffices. Then the following tests are equivalent.

$$
\begin{aligned}
(r,f,c)\text{ is feasible}
&\iff r\geq R_{\min}(n;f,c)\\
&\iff f\geq F_{\min}(n;r,c)\\
&\iff c\geq C_{\min}(n;r,f).
\end{aligned}
$$

This follows just by increasing a budget. Each minimum is nonincreasing in the
two budgets supplied to it. Any one of the three functions specifies the entire
set of feasible triples.

For §5, at group size $n$ the answer is particularly simple. The all-tie input
forces at least $n$ reads and the all-favorable input forces $n$ creations. Our
procedure meets both bounds with no imposed decisions. Hence a budget is
feasible exactly when $r\geq n$ and $c\geq n$. The unique minimal triple is
$(n,0,n)$. We still cannot infer a single run of work $2n$ for every algorithm.
The definition of feasibility bounds **all** runs separately in each count.

If depth, peak stock or the use of Change is restricted, impose the same
restriction on every competitor before finding these minima. To minimize a price
instead, take the price on each run before taking the worst case.
[How to Find Bounds](../bounds/how_to_find_bounds.md#45-what-if-all-three-costs-can-vary)
gives an example with several optimal triples and proves why some may escape
every choice of positive prices.

### 6.7 How much can a fixed prescription contain?

Suppose a procedure asks ten questions. One way to write it is to give the next
instruction separately for every history of answers. Another is to give a loop.
How much did we have to write down to obtain the work bound?

First fix a way of listing a procedure. For example, list its instructions, the
roles they use and where each answer leads. Include all literal choices,
including terminal reports. Give each kind of instruction a fixed code and
include lengths before variable fields. A loop can refer back to an earlier
instruction. A fixed rule for a group as in §2.6 can be listed once. The meaning
of a listing stays fixed as the input changes.

Write $L(P)$ for the least number of binary positions describing procedure P in
this convention. We can also measure a particular listing without claiming it is
shortest. The space axioms choose no encoding. A bound on $L$ must say which
descriptions it allows.

This count belongs to the prescription. A run still has the three action counts
of §3.1. If the Observer has to **construct** a listing from a request, that is
a construction task with its own $R,F,C$. If the listing arrives as data,
finding and reading instructions costs actions as in
[the computer paper](../computer/the_cost_of_running_a_program_on_a_computer.md#24-what-is-supplied).
Following a fixed branch, building a table of branches and consulting a supplied
table are three different things we can ask the Observer to do.

#### One budget at a time

Let $W_P(n)$ be the worst work of P on the tests through size $n$. As in §6.1,
every competitor must be correct on the whole family. Write

$$
W^*(n,\ell)=\inf_{P:\,L(P)\leq\ell} W_P(n),
$$

using infinity if no procedure qualifies. We can impose the same description
limit on the competitors of §6.6. In particular we needn't add description
length to the work of every run.

#### One procedure for all sizes

Fix a description budget $\ell$ and a proposed work bound $f$. Can we prove that
one procedure meets the bound at **every** size by examining finite ranges of
sizes?

**Theorem.** The following two requirements are equivalent.

1. For every cutoff $N$ there is a correct P with $L(P)\leq\ell$ such that
   $W_P(n)\leq f(n)$ for **each** $n\leq N$.
2. There is a single correct P with $L(P)\leq\ell$ such that $W_P(n)\leq f(n)$
   for every $n$.

The second gives the first by using the same procedure each time. For the
converse there are only $2^{\ell+1}-1$ binary listings of length at most $\ell$,
including the empty listing. Discard invalid listings and those that fail to
solve the whole family. If every remaining candidate fails the work bound
somewhere, take one failing size for each. A cutoff covering all these sizes
contradicts the first requirement. If there are no candidates the first
requirement already fails.

The argument works for any specified test of a procedure at each size. For
example, use the three budgets of §6.6 together, or put $f(n)=K(n+1)^d$ with the
**same** $K,d$ throughout. This is an existence proof. It supplies no procedure
for recognizing correct listings.

#### Why must we check smaller sizes too?

The inequality $W^*(N,\ell)\leq f(N)$ for every $N$ lets the winner spend the
entire budget $f(N)$ even on the smallest input. In the theorem it must meet the
smaller budget there too. A winner at a later cutoff could fail an earlier test.
[How to Find Bounds](../bounds/how_to_find_bounds.md#23-bounding-the-description)
gives a counterexample to that inference using just two numerical sequences.

The
[PARTITION example](../partition/the_cost_of_dividing_a_line.md#165-how-much-did-we-write-down)
shows how a short run can use a large fixed prescription. To prove a necessary
trade-off we would have to bound **every** listing permitted by the description
budget.

### 6.8 What does it cost to find an algorithm?

There are three different tasks even after fixing the original family of inputs
and the actions available to every competitor.

1. **Execution.** Given an instance, produce an answer.
2. **Feasibility.** Given cost limits, decide whether one correct procedure
   meets them on all the specified inputs.
3. **Finding a procedure.** Produce instructions that meet the limits, or
   optimize a specified cost subject to the other limits. State how to report
   impossibility.

In the second and third tasks the limits themselves are data. For the third, the
output includes the prescription. A proof that a prescription exists can settle
a mathematical question without giving an Observer a procedure for producing
that output from those data.

For example, the
[GCD search](../gcd/the_cost_of_finding_the_gcd.md#1014-what-does-it-cost-to-evaluate-the-recurrence)
can try several possible first questions. A solver it produces asks just the one
selected. The work of trying the others belongs to the search. To give the
search itself $R,F,C$ costs, specify how its input, intermediate records and
output are represented and how the Observer performs its tests. A count of
candidate instructions alone leaves those costs open.

[Sections 10.15–10.17 of the GCD paper](../gcd/the_cost_of_finding_the_gcd.md#1015-can-we-actually-decide-the-geometric-tests)
carry out this analysis for a list of individual budgets. Even finding a solver
when we know one exists can force work. Two lists admitting solutions can force
different first instructions.

### 6.9 What does it cost to determine the optimum?

Give the investigator a single cutoff $N$. Ask for the integer $W^*(N)$, the
least worst-case work through that cutoff among procedures correct on the entire
family. The investigator has to return a number. It can discard any prescription
it finds.

Suppose we can decide whether some correct procedure spends at most $w$ on
**each run** through $N$. Then we can find any finite optimum by testing
$w=0,1,2,\ldots$ to the first success. We need no separately supplied upper
bound. If a construction gives an upper bound $U(N)$, the tests stop by $U(N)$.
We can also search by bisection since success persists as the allowance
increases. Charge the tests, handling the cutoff and writing the answer.

In a search through instructions with unit work, subtract the cost of the chosen
instruction from the remaining allowance. A read costs one. A placement with $f$
imposed decisions costs $f$ for a Change and $f+1$ for a creation. Give each
possible answer the same remaining allowance. Thus every branch still subject to
the limit has at most $w$ instructions. A search also has to justify how it will
finish on the other branches.

Giving all three counts the separate ceiling $w$ would permit work up to $3w$.
Conversely, summing three separate worst cases can overcharge a procedure whose
expensive reads and expensive placements occur on different branches. Taking the
sum along each path before testing its limit avoids both errors.

For
[GCD](../gcd/the_cost_of_finding_the_gcd.md#1018-what-if-we-are-given-only-the-cutoff)
we can decide these tests and bound the work of the investigator. A lower bound
for the investigator requires a separate argument. A method that takes a cutoff
may never construct the list of individual budgets one could have supplied
instead.

## 7. How Much of Space Did We Need?

### 7.1 Counting and consistency

The possibility of Change in §4.4 is an additional axiom. We use the space
theorems in both directions to check a write. Draw the current configuration,
vary a single position in the drawing, then recover a consistent system of
answers. The permission to go from the first system to the second comes from
Change.

We could count the actions in §5 if the only answers available were the
individual choices between A and B. We used the space theory to show that the
alternatives in the lower-bound proof are genuine and to handle arbitrary
Collection questions. The proof uses the direction from drawings to possible
answers. It doesn't need to start with an unknown configuration and recover a
drawing.

The loop in §4 is different. It relies on the two prescribed ties forcing a
midpoint. The proof there invokes the stronger geometric consequences of the
space axioms.

Even the statement that a rule uses only ordinary Similarity questions says
little about which laws are needed to prove it correct. Take three individuals.
Let A favor B over C, B favor C over A and C favor A over B. Each subject
separately has a consistent strict preference. A Euclidean drawing would require

$$
AB<AC<BC<AB.
$$

Thus dropping laws can change which configurations are possible. A proof under
weaker rules must say what it requires of the remaining relationships.

### 7.2 Can we express arbitrary algorithms this way?

For numerical computation take the usual precise scope of partial recursive
functions. For each such function there is a finite procedure of the kind
described in §2. Only the input varies.

Here is how to use the result of
[Computation on a Line](../../computation/formalized.md) directly. Its
translation gives a finite list of cases for the chosen function. Each case
tests finitely many initial symbols in fixed roles and prescribes finitely many
removals and additions. Expand the literal tests into branches in their
specified order. On failure continue with the next case using the original
roles. On success carry out the specified changes and go back to the first test.
Return when all cases fail.

The list is finite and fixed for that function. The earlier construction
supplies the individual decisions for each test and change. Every occurrence is
charged. The [proof guide](lean/README.md) also gives an implementation using
only individual comparisons and creation in a weaker system of finite records.

This establishes expressive power. It gives no reason to implement the algorithm
of §5 by translating it into those cases. We already have its actions.

For a partial function, every defined input reaches its answer after finite
work. Undefined inputs have no required terminating construction. The
correspondence does not put a price on a function independently of its input and
output conventions.

## 8. What Does the Cost Belong To?

In §§4.2–4.3 two algorithms reached the same observable goal. One used
arbitrarily more creations than the other. In §4.4 the price of keeping every
original answer was $n$ extra individuals. In §5 there was no freedom at all in
the number of creations. The goal had already fixed it.

That is why we start by specifying the family of tasks. We can then count the
actions of any proposed solution and ask which of those actions a different
solution could avoid.

The [Lean proofs](lean/README.md) check the action counts including a sequential
verification stage, the conditions on accepting and rejecting runs, the
configuration family and the argument that fewer than $n$ questions cannot
suffice. They also verify that an individual can be made to favor either anchor
while preserving all answers independent of it, the lower bound on creations
plus updates and the specialization to one fixed procedure for each partial
recursive function. The guide distinguishes the checked statements from the
arguments given in the text.

## 9. Open Problems

### 9.1 When does changing the representation preserve the cost?

Suppose we represent the same inputs and answers by two different arrangements
of Entities. Match the cases being tested in both representations. Under what
conditions do the minimum worst-case work, parallel depth and peak stock agree
up to constant factors and additive constants?

For example, encoding each letter by a fixed block preserves the order of the
work for the
[stack operations on a line](../computer/the_cost_of_running_a_program_on_a_computer.md#61-changing-the-representation).
What properties of a representation let us prove such a result for every
algorithm solving a given problem? Converting the entire input first could
already cost more than answering a question about one part of it.

For read-only reports on strict preferences,
[The Cost of Representation](../representation/the_cost_of_representation.md#4-exactly-when-do-two-representations-preserve-work)
gives an exact test. It suffices to bound the cost of recovering each individual
preference in either representation from the other.

### 9.2 What does it cost to translate an algorithm?

Section 7.2 gives a procedure for each partial recursive function. Suppose
instead we start with a particular algorithm and its costs in another model.
Which algorithms can we translate into the actions of §2 with bounded overhead
in work, depth and stock? What overhead is unavoidable in the reverse direction?

Fix the operations charged in the other model and the input and output
conventions. Account for any conversion those conventions require. To compare
minima across algorithms, we also need to know which bounds hold uniformly over
the competing procedures. The
[interpreter in the computer paper](../computer/the_cost_of_running_a_program_on_a_computer.md#62-a-single-reader-for-different-procedures)
gives a work bound for a restricted class whose factor depends on the program.

### 9.3 How much work does reducing the depth require?

For a fixed task family and stock cap, what is the least worst-case work
achievable with at most $d$ layers? When can one algorithm attain both the
minimum work and the minimum depth? Section 3.4 tells us how to compute the
depth of a proposed execution. The harder question is which dependencies every
solution must retain. The
[GCD problem](../gcd/the_cost_of_finding_the_gcd.md#114-how-few-layers-suffice)
gives a concrete test.

### 9.4 Does the task of §5 require $2n$ actions?

Our procedure uses exactly $2n$ actions when all $n$ members favor A. Can any
correct algorithm use fewer than $2n$ in the worst case? Section 6 forces $n$
reads when everyone ties and $n$ creations when everyone favors A. The first
input requires no creations. To prove the proposed minimum we would have to
force at least $2n$ actions on a single run of each algorithm, allowing it to
use individuals it has already created in later questions.
