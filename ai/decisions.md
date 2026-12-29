# Which Decisions Matter?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

## Abstract

Suppose we know a million Similarity answers. Which ones tell us anything about
the question we're asking now? We can answer this for any finite consistent
record, even when the questions involve arbitrarily nested Collections. The
first step is to say what we want to explain. A decision can explain why one
answer is forbidden and still play no part in any minimal explanation of the
answer we infer. We give exact tests for both problems, including a graph
algorithm for individual Entities. For $n$ Entities every minimal explanation
uses at most $\binom n2-1$ decisions, even though there can be exponentially
many such explanations.

## 1. Can a decision matter if we can throw it away?

Is B more similar to A or C?

Let $M=(A,C)$ be the Collection of A and C. Suppose we have two decisions.

1. A is equally similar to B and M.
2. B is equally similar to M and $(B,M)$.

Which decision tells us something about B's answer?

In a drawing, M is halfway between A and C. The first decision says that
$AB=AC/2$. To go from A to C by way of B we have to travel at least as far as if
we went straight there. We've gone only half that far when we get to B. So $BC$
has to be at least as long as $AB$.

**The first decision rules out B favoring C.** To see what it leaves open, put A
at 0 and C at 6 on a ruler. We can put B at 3 or at $-3$. At 3, B is equally
similar to A and C. At $-3$, B favors A.

Now try the second decision alone. It says that B is just as far from M as from
the point halfway there. The only distance equal to half itself is zero. B has
to be at M. **The second decision forces B to be equally similar to A and C.**

| Decisions we keep | What B can answer |
| ----------------- | ----------------- |
| Neither           | A, Equal, or C    |
| 1                 | A or Equal        |
| 2                 | Equal             |
| Both              | Equal             |

If we want to explain why B can't favor C, either decision will do. If we want
to explain why B has to tie A and C, we can throw away decision 1 and we have to
keep decision 2.

So before asking which decisions matter, we have to finish the question. **Which
decisions matter to _which conclusion_?**

## 2. What counts as a conclusion?

We'll use the rules of
[Space From Reason Alone](../space/space_from_reason_alone.md). An Observer can
ask whether one participant is more similar to a second or a third, or equally
similar to both. A participant can be an individual Entity or a Collection of
two distinct participants. We allow any finite nesting.

We use only questions that satisfy
[Participation](../space/space_from_reason_alone.md#28-participation). The
participants must be distinct and we must be able to pick a different individual
from each of the three. For instance, asking whether $(A,B)$ favors A or B would
give us only two individuals. We also count
[descriptions with identical contributions](../space/space_from_reason_alone.md#31-uniqueness-of-collections)
as the same participant.

The
[Euclidean Representation Theorem](../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem)
lets us work with drawings. Put distinct Entities at distinct points and each
Collection at the midpoint of its two members. Distinct participants can have
coincident marks, as B and M did in our example. A participant favors whichever
alternative is closer and ties them if the distances are equal. We can use as
many dimensions as we need. Lengths in this paper help us prove what follows
from the Observer's answers. Every question the Observer asks is a Similarity
question.

Take a finite list $R$ of decisions for which at least one drawing exists. Give
each entry a number so we can say exactly which decisions we used. Keep the same
Entities and the same question $q$ throughout, even when we set some decisions
aside.

For a subset $S$ of the entries, write $A(S)$ for the answers to $q$ that occur
in at least one drawing satisfying every decision in $S$. Removing decisions can
only give us more choices.

$$
S \subseteq T \subseteq R
\quad\Longrightarrow\quad
A(R) \subseteq A(T) \subseteq A(S).
$$

We will use two kinds of conclusion.

- **One forbidden answer.** For an answer $a$ outside $A(R)$, we want to
  establish that $a$ is impossible.
- **Everything we know about this answer.** We want to preserve exactly $A(R)$.
  This includes the case where we know only that one answer is forbidden.

Let $H$ be the answers we want to rule out. For the first goal take $H=\{a\}$.
For the second take every answer outside $A(R)$. In both cases $S$ is
**sufficient** exactly when

$$
A(S)\cap H=\varnothing.
$$

For the second goal this works because $S$ already allows every answer that $R$
allows. If all three answers remain possible, the empty set suffices. We might
still know how the answer depends on the answer to another question, as in the
[first example of Inference from Similarity](inference.md#a-first-example). Here
we're asking what we know about the answer to $q$ by itself.

### Why there are only two kinds of partial knowledge

If one drawing allows the first preference and another allows the second, we can
get a tie. Give the drawings perpendicular sets of directions. For each Entity
with positions $x$ and $y$ in the two drawings use the position

$$
\big(\sqrt{1-t}\,x,\sqrt{t}\,y\big), \qquad 0\le t\le 1.
$$

Taking midpoints works in each set of coordinates separately. By the Pythagorean
theorem every squared distance in the combined drawing is $1-t$ times the first
squared distance plus $t$ times the second. Distinct individuals stay distinct.
Every given preference and equality survives. The two squared distances we're
asking about change continuously and exchange places, so somewhere they are
equal.

Consequently, when exactly two answers are left they must be a preference and a
tie. We can know that the first preference is impossible or that the second is
impossible. We can never rule out just the tie.

There's a useful shortcut here. If the full record forces a preference, a subset
preserves the entire answer exactly when it excludes the tie. The subset already
allows the forced preference, so allowing the other preference would bring back
the tie too.

## 3. Five questions about the decisions we already have

Let's ask whether O favors A or F. Each row below records one answer by O.

| Decision | O favors | Over |
| -------: | -------- | ---- |
|        1 | A        | B    |
|        2 | B        | D    |
|        3 | D        | F    |
|        4 | B        | C    |
|        5 | C        | E    |
|        6 | E        | F    |

We also have decision 7. O is equally similar to B and G.

Here are two ways to prove that O favors A over F.

- Decisions 1, 2 and 3 take us from A through B and D to F.
- Decisions 1, 4, 5 and 6 take us from A through B, C and E to F.

We can't drop a step from either chain when we use it alone. We'll see in
Section 4 why these are the only two explanations with that property.

Call any sufficient set of decisions an **explanation**. It's **minimal** if
removing any one of its decisions makes it insufficient. It's **shortest** if no
explanation uses fewer decisions. Both chains are minimal. Only the first is
shortest.

A decision **matters** to a conclusion if it belongs to at least one minimal
explanation of it. Let $\mathcal E$ be the family of all such explanations for a
fixed conclusion. Here's what we can learn from it.

| Question                          | General answer                               | Example                          |
| --------------------------------- | -------------------------------------------- | -------------------------------- |
| Which decisions are irrelevant?   | Those in no member of $\mathcal E$           | 7                                |
| Which are necessary?              | Those in every member                        | 1                                |
| Which are useful but unnecessary? | Those in some members and absent from others | 2 through 6                      |
| Which groups suffice?             | Those containing at least one member         | Either chain, with any additions |
| How few decisions suffice?        | The size of a smallest member                | 3                                |

**Why does this work?** From any sufficient set, remove decisions as long as the
remainder suffices. The list is finite, so we reach a minimal explanation.
Conversely, adding decisions to an explanation preserves its conclusion. This
proves the fourth row. The other four follow by inspecting which entries occur
and how many there are.

In particular, deleting one decision from the full record tests whether it's
necessary. It doesn't tell us whether it's irrelevant. In our example, deleting
2 changes nothing. Deleting 7 also changes nothing. But once we set aside 4,
deleting 2 costs us the answer. There is no such circumstance in which deleting
7 costs us the answer.

### A test for one decision

**A decision matters to a conclusion if and only if there's some subset of the
other decisions that falls short of the conclusion but reaches it when we add
that one decision.**

To prove this, take a minimal explanation containing the decision and remove it.
The rest is the subset we want. Conversely, if adding the decision makes the
difference, shrink the resulting set to a minimal explanation. We can't lose the
decision, since even all the others together fell short.

For one forbidden answer this has a particularly simple meaning. We can draw a
universe giving that answer while keeping the chosen subset, and adding the
decision makes every such drawing impossible.

### How do we combine explanations?

If two answers are forbidden, choose a minimal explanation for excluding each
one. Take their union. Do this for all choices and discard duplicates and every
union that strictly contains another.

**The sets left are exactly the minimal explanations of the full conclusion.**
Each union suffices. Every sufficient set contains one explanation for each
exclusion, hence contains one of the unions. This proves both directions.

In Section 1 we can exclude C with $\{1\}$ or $\{2\}$. We can exclude A only by
keeping 2. The unions are $\{1,2\}$ and $\{2\}$. The second makes the first
superfluous. That's how a decision can matter to an exclusion and be irrelevant
to the full conclusion.

## 4. When all the questions concern individual Entities

There's a way to answer all five questions without trying all the subsets.

Make a graph with one vertex for each unordered pair of Entities we need,
including the two pairs in the question. If O favors A over B, draw an arrow
from $OA$ to $OB$. If O ties A and B, draw arrows in both directions. Label the
arrows with the number of the decision. The same pair can occur in answers from
different subjects.

A path with any strict step forces a preference. A path entirely of ties forces
equality. If there's no path either way, all three answers are possible. To see
this, group pairs joined by ties. The strict arrows between groups can't go
around in a circle. If there's no path between two groups, we can order them
either way or tie them without creating a circle. Each choice extends to a
complete Ordering by repeatedly taking a group with no incoming arrows. The
[realization theorem for Orderings](../space/formalized.md#30-proof-of-the-dimension-claim-about-point-orderings-t4)
gives a drawing for each choice. This is the
[path test](../proof/proof_from_reason_alone.md#3-how-little-of-the-book-do-we-need).

### Which paths count?

Suppose the answer is forced. Call the two vertices $s$ and $t$, starting at the
shorter difference for a preference. For a tie either direction works. Any
subset that loses this answer allows all three. So the same explanations work
for each forbidden answer and for the full conclusion.

**The minimal explanations are exactly the sets of decisions along paths from
$s$ to $t$ that visit no vertex twice.**

Every sufficient subset contains such a path. Take a path given by the test and
remove any loops. Conversely, the decisions on a path without repeated vertices
give just a chain if we consider them alone. Removing any step disconnects the
ends, even if some steps can be taken in both directions.

This explains decision 7. We can walk from $OA$ to $OB$, go over to $OG$, come
back to $OB$ and continue to $OF$. But any walk using 7 has to visit $OB$ twice.
That's why a test that merely looks for a way to get to 7 and then a way to get
to the destination would give the wrong answer.

We can now test sufficiency by reachability, necessity by deleting a decision
and testing again, and find a shortest explanation by breadth-first search. For
relevance there's a little extra work if we have ties.

### How to check relevance without listing the paths

First contract the groups of ties, remembering where each strict arrow
originally started and ended. In this graph a strict arrow matters exactly when
we can get from the starting group to its tail and from its head to the
finishing group. Joining these paths can't repeat a group, since that would give
a directed cycle. Inside each visited group we can join the entry to the exit by
a path of ties without repeating a vertex.

To test a particular tie, look inside its group. Make an undirected graph of the
ties there and add two temporary vertices, Start and Finish.

- Join Start to every possible entry. In the starting group the only entry is
  $s$. Elsewhere use the heads of incoming arrows whose tails are in groups
  reachable from the starting group.
- Join every possible exit to Finish. In the finishing group the only exit is
  $t$. Elsewhere use the tails of outgoing arrows whose heads can reach the
  finishing group.

The tie matters exactly when some path from Start to Finish without repeated
vertices uses that tie. Indeed, any qualifying path inside the group can be
extended on both sides. The two outside parts can't meet each other or revisit
this group because of the direction of the strict arrows.

Here's a small algorithm for that last test. Remove the tie $uv$. Can we draw
two paths sharing no vertex, one starting at $u$ and the other at $v$, ending
one at Start and one at Finish in either order? Cutting a path at the tie gives
these two paths. Joining them through the tie gives the converse.

We can check this by sending two units of flow. Split each vertex into an
entrance and an exit joined by a directed edge of capacity one. Replace every
undirected edge by both directions, from exits to entrances. Add a source with
unit edges to the entrances of $u,v$ and unit edges from the exits of Start and
Finish to a sink. Give every edge capacity one. An integral flow of two gives
the required paths after we drop cycles. The vertex capacities keep the paths
disjoint.

Starting at zero, search for a path to the sink using unused edges forward and
used edges backward. Reverse the use of each edge on the path. Each success adds
one unit. If a search fails, all edges leaving the reachable set are full and no
flow enters it, so no larger flow is possible.

With $v$ vertices and $m$ decisions the reachability searches take $O(v+m)$ work
each. Even doing a separate deletion test and, when needed, a two-unit flow test
for every decision takes only $O(m(v+m))$ work for $m\ge 1$, once the graph is
built.

Listing **all** the explanations can still take exponentially long. Give O two
separate ways to get from A to B in two steps, through X or Y. Repeat this
pattern $k$ times in series with fresh intermediate Entities. All the steps are
strict and agree with an ordering by stage. The $4k$ decisions give $2^k$
minimal explanations of O's preference for the first endpoint over the last.
Even the shortest explanations are that numerous.

## 5. When do Collection answers change what we know?

Let's return to B comparing A and C. Suppose we have a large record with some
Collection decisions. Do those decisions have anything to do with B's answer?

There's an exact test for whether we **need** any of them. Remove all the
Collection decisions together and recompute the allowed answers. If any answer
comes back, every explanation of the full conclusion uses at least one
Collection decision. Otherwise the individual answers already suffice. There
might still be other explanations that use Collections.

In particular, if exactly two answers remain for an individual Entity question,
**every explanation of that exclusion must use a Collection decision**. The path
test tells us that individual answers alone would leave either one answer or
three. Removing decisions can't bring the count down from two to one.

For any kind of question, if we want to know whether _any_ Collection decision
can contribute to the conclusion, we use the test in Section 3. Equivalently, we
look for a subset of individual decisions that falls short but succeeds when we
add all the Collection decisions. If we find one, add those decisions one at a
time. The step that first succeeds gives us a decision that matters. Conversely,
take a minimal explanation containing a Collection decision. Its individual
decisions alone fall short, and adding all the Collection decisions suffices.

### Sharing Entities

A question can mention every Entity we care about and still tell us nothing
about the answer.

Let $M=(A,C)$ again. We're still asking whether B favors A or C. Consider these
two decisions.

1. D ties B and M.
2. $(B,D)$ ties B and M.

Take any arrangement of A, B and C. To satisfy the first decision when B and M
have different marks, put D anywhere on their perpendicular bisector, avoiding
the three existing points. To satisfy the second decision alone, pick a point on
that bisector for the midpoint of B and D, then reflect B through the chosen
point to get D. We can use a fresh dimension to avoid collisions. If B and M
coincide, either decision holds automatically.

So either decision alone leaves every answer open. Together they force a tie. If
B and M had different marks, both D and the midpoint of B and D would lie on
their perpendicular bisector. The whole line through those two points would lie
on it, including B itself. That's impossible.

Both decisions matter and both are necessary. A procedure that discarded each
one because it accomplished nothing by itself would lose the proof.

### What can we discard safely?

With a consistent record we can discard any group involving only Entities that
occur nowhere in the question or the remaining decisions. We can translate a
drawing of that group away from a drawing of everything else.

Here is a stronger test, from
[Which Collection answers can matter?](inference/collections/independence.md).
For each participant write down its shares of the individual Entities. An Entity
gets one in its own position and zero elsewhere. At each Collection take the
average of its members' lists. For a question with subject P and alternatives X
and Y, write two rows by subtracting P's list from each of the other lists.

**Keep the question we're asking and any decisions we wish to retain. For every
nonempty group of $h$ decisions we propose to discard, check that its rows add
at least $h+1$ independent directions to the span of the kept rows.** If so, we
can discard the proposed decisions together. The
[proof](inference/collections/independence.md#why-the-test-works) shows that
every drawing of the kept questions extends to give the discarded questions any
prescribed answers while preserving the kept displacements.

This also certifies irrelevance in the sense of Section 3. The same test
continues to hold if we keep fewer premises or take fewer of the proposed
discards. So no discarded decision could make the difference even in a smaller
subset. Failure of the test leaves the question open.

For instance, keep questions involving just A, B and C. Suppose D compares
$(A,B)$ with E, and E compares $(B,C)$ with F. Either question on its own adds
two independent directions. Together they add at least three. We can see this by
looking just at the columns for D, E and F. We can discard both decisions
whatever the answers were.

## 6. A complete test with arbitrary Collections

We now need a way to test any proposed explanation, even if none of our
shortcuts apply.

Give $n$ individual Entities distinct positions in $n-1$ dimensions. This much
space suffices since after translating the first position to zero, the remaining
$n-1$ vectors span at most that many dimensions. Find each Collection's position
by averaging its members' positions.

For each of the three candidate answers to our question, try to satisfy that
answer and all decisions in the proposed explanation in a single drawing. A tie
gives an equality of squared distances, and a preference gives a strict
inequality. Require the squared distance between any two distinct individuals to
be positive. These are polynomial conditions in finitely many real coordinates
with rational coefficients, so real quantifier elimination decides feasibility.
The surviving candidates are exactly $A(S)$.

The
[finite record test](../space/formalized.md#29-proof-of-the-finite-record-test-t3)
also lets us do the calculation with a matrix of inner products. The
[research checker](inference/collections/decisions.md#running-the-checker) uses
both methods. A solver that gives up leaves the calculation unfinished. That
tells us nothing about which answers are possible.

### Finding explanations

With this test we can put Section 3 to work.

1. To find **one minimal explanation**, start with the full record. Try removing
   each decision in turn. Leave it out whenever the rest still suffices. One
   pass is enough. If removing it failed earlier, removing it from a smaller set
   will also fail.
2. To find **all necessary decisions**, test each deletion from the original
   full record. Start afresh each time.
3. To find **all minimal explanations**, start at the full record. If the
   current set is insufficient, stop that branch. Otherwise shrink it to one
   minimal explanation $E$ as in step 1 and report it. For each $e\in E$, search
   the current set with just $e$ removed, restoring everything else that step 1
   took out. Skip sets already searched and report each explanation once.

Why is the third search complete? Any different minimal explanation must omit
some member of $E$, or it would contain $E$ and wouldn't be minimal. So it
survives in at least one of the branches. Each step down a branch removes a
decision. This search can still visit exponentially many sets.

### How big can a minimal explanation be?

There is a second way to bound the search. Put $d=\binom n2$.

**Every minimal explanation contains at most $d-1$ decisions.** This includes
explanations that forbid just one answer and those that preserve all the
information about the question.

For a single exclusion, take a minimal explanation and add the forbidden answer
as a decision. We now have an inconsistent record. Deleting any entry makes it
consistent. By the
[inconsistency bound in Proof From Reason Alone](../proof/proof_from_reason_alone.md#43-a-sharp-bound)
there are at most $d$ entries in such a record. That leaves at most $d-1$
decisions in the explanation.

Here is why the bound works. Represent a drawing by the Gram matrix of the $n-1$
position vectors measured from the first Entity. There are $d$ independent
entries in a symmetric matrix this size. Rescale so its diagonal sums to one,
leaving dimension $d-1$. The allowable matrices form a convex set. They must be
positive semidefinite and keep distinct individuals apart. Each squared distance
between marks is linear in the matrix entries, so each decision cuts this set by
a hyperplane or an open half-space.

Take a smallest inconsistent sublist. For each entry choose a matrix satisfying
all the others. If there were more than $d$ entries, these matrices would be
affinely dependent. Moving the positive and negative parts of a dependence to
opposite sides and normalizing gives two convex combinations with the same value
and disjoint sets of indices. For any entry, one of the combinations uses only
matrices satisfying it. The common value satisfies every entry, a contradiction.

For the full conclusion, leaving two answers or forcing a preference requires
only a single exclusion, as we saw in Section 2. If all three are possible, the
empty set suffices. That leaves a forced tie.

If a set forces a tie, its equalities alone force it. Otherwise take a drawing
satisfying those equalities but breaking the tie. Mix a tiny amount of that
drawing into a drawing satisfying the whole set, as in Section 2. All given
equalities survive, and all given preferences survive if we take the amount
small enough. But the tie breaks, a contradiction. Therefore a minimal
explanation of a forced tie consists entirely of equalities. Their linear
equations on the Gram matrix must be independent, or we could drop one. All
vanish on a common nonzero matrix, so there can be at most $d-1$ of them.

Thus for $m$ decisions we can also try sets in increasing order of size,
skipping supersets of explanations already found. We need consider at most

$$
\sum_{j=0}^{\min(m,d-1)}\binom mj
$$

sets. This is polynomial in $m$ for fixed $n$, counting tests of sufficiency. It
can be the entire power set when $n$ grows. The cost of each geometric test also
matters.

### Finding a shortest explanation directly

We can often use a failed attempt to tell us what we have to include next.
Suppose a drawing gives an answer in $H$. Make a list of all entries of $R$ that
the drawing violates. Every sufficient explanation must contain at least one of
those entries, since otherwise the drawing would still be allowed.

1. Start with no lists.
2. Pick a smallest subset of the decisions meeting every list collected so far.
   Initially this is the empty set.
3. Look for a drawing that satisfies that subset and gives an answer in $H$. If
   there isn't one, return the subset. Otherwise add its list and repeat.

Every failed trial gives a list disjoint from the trial, so that trial can't
recur. No list can be empty since $R$ excludes $H$. At most $2^m$ different
trials are possible. At success, any shorter explanation would have missed a
list. This proves minimality in number of decisions.

This is the
[shortest description method](inference/collections/decisions.md#finding-a-shortest-description)
applied to the decisions we actually have. We don't need to know the one true
drawing of the universe. We need only the decisions each counterexample breaks.
If a feasibility test gives no coordinates, we can find such a list by choosing
one answer in $H$ still allowed by the trial and greedily adding decisions while
that answer remains attainable. The decisions left out must all fail in any
drawing of the final set giving that answer.

### Why choosing a smallest set can be difficult

Suppose we have $3k$ items and a list of triples of distinct items, with
$k\ge 1$. Can we cover every item exactly once with $k$ of the listed triples?
We can turn this into a question about the fewest Similarity decisions we need,
even if all the decisions are equalities.

For each item $i$ create three fresh Entities $A_i,B_i,C_i$. Let
$M_i=(B_i,C_i)$. We can require $A_i$ to lie at $M_i$ by one tie, using the
trick from Section 1. Include this decision for every item.

We can also use a single decision to require

$$
\sum_{i\in S}(A_i-M_i)=0
$$

for a whole triple $S$, where the letters in the sum stand for position vectors.
Pair the three $A_i$'s with a fourth, fresh Entity as the four leaves of a
balanced binary Collection. Do the same for the three $M_i$'s using the same
fourth Entity. Call these two participants X and Y. Ask X about Y and $(X,Y)$. A
tie makes X and Y coincide, giving precisely the equation above. Include one
such tie for every listed triple.

Use the same construction for the question we want to answer, taking all $3k$
items and padding both lists to the next power of two with the same fresh
Entities. All these questions satisfy Participation. In each, X and Y have
different contributions and their midpoint has a third list of contributions.
For an item $i$ in the group, pick $A_i$ from X, $B_i$ from Y and $C_i$ from
$(X,Y)$. All the decisions hold simultaneously if we put each $A_i$ halfway
between its own $B_i$ and $C_i$ and space the triples apart. The full record
forces the final tie.

An exact cover gives a proof with $k$ decisions by adding the $k$ equations.
Conversely, any sufficient set has to mention every item. Otherwise move just
the omitted $A_i$ a little. Every selected decision still holds and the final
tie breaks. Since each decision mentions at most three items, a proof using at
most $k$ decisions must use $k$ disjoint triples. They give an exact cover.

So an algorithm for finding a shortest explanation with arbitrary Collections
would also solve exact cover by triples, even on these consistent records. The
construction has size linear in the number of items and listed triples when we
count participant occurrences. It concerns the cost of finding a shortest
explanation. Testing whether one specific decision is necessary takes just one
deletion once we know the full conclusion.

## 7. Checking the first example

The following calculation reproduces the table in Section 1 using the
[checker](inference/collections/decisions.py). Run it from the repository root
with Python 3.12 or later and Z3 on the path. The checker writes the subject in
the middle of each question. The numbers $-1$, $0$ and $1$ mean the left
alternative, equality and the right alternative respectively.

```python
from itertools import combinations

from ai.inference.collections.decisions import possible

A, B, C = range(3)
M = (A, C)
q = (A, B, C)
facts = {1: ((B, A, M), 0), 2: ((M, B, (B, M)), 0)}

for size in range(3):
    for ids in combinations(facts, size):
        kept = tuple(facts[i] for i in ids)
        print(ids, sorted(possible(3, kept, q)))
```

```text
() [-1, 0, 1]
(1,) [-1, 0]
(2,) [0]
(1, 2) [0]
```

## 8. What should the Observer keep?

Suppose we have room to keep only the information needed for this one question.
We can keep a shortest explanation of the full set of allowed answers. This
guarantee is specific to the present question and the present record. Add a new
decision tomorrow and a fact we set aside today may become necessary. In Section
5, keeping just the first decision about D gave us no information about B's
answer until we learned the second one.

In the first example, ask why B can't favor C and we can use decision 1. Ask why
B has to tie A and C and we have to use decision 2. Even though we asked the
same Similarity question both times, we needed to explain two different things.
