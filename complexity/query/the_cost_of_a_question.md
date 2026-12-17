# The Cost of a Question

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

We study the query complexity of the Observer in
[Space From Reason Alone](../../space/space_from_reason_alone.md). We count
elementary Similarity decisions and treat the rule for choosing them as given.

How many Similarity questions does the Observer have to ask to find the nearest
of $n$ points on one side of a given point on a line?

With the two elementary questions used to construct space, and no new Entities,
the exact worst-case minimum is $n-1$. If the Observer has to choose all the
questions before receiving any answers, it's $n(n-1)/2$. We prove bounds for
every fixed number of rounds in between.

We show why answering a question about a Collection can require a new Entity. We
count the decisions inside a recursive construction and work out the cost of
rereading a computer that forgets everything between steps.

## 1. Which Point Is Nearest?

I've made eight points to the right of O on a straight line. I'll tell you their
names. Which one is closest to O?

You could pick two of them and ask which one O is more similar to. Keep the
winner and try it against the next one. Seven questions and you're done.

Now suppose I have to go out. Write down all your questions and I'll bring you
back the answers.

What's the second question on your list?

If you intended to compare the winner to the next point, you don't know which
two names to write down.

You could write down all 28 pairs. But you have quite a bit more freedom than
that suggests. You can ask which point is closest to _any other point_. You can
even compare a point to a Collection. Can you get away with a shorter list?

To answer that, we have to say exactly what counts as one question.

## 2. What Are We Counting?

### 2.1 Two elementary questions

We start with the Observer and the Entities of
[Space From Reason Alone](../../space/space_from_reason_alone.md). Write
$J(A,C)$ for the Collection consisting of A and C, with equal contributions.
Write $\sigma(A;B,C)$ for the question of which of B and C is more similar to A.
A tie is a possible answer.

We'll charge one operation for either of the following decisions on three
distinct individual Entities.

| Question             | In a Euclidean drawing, compare |
| -------------------- | ------------------------------- |
| $\sigma(A;B,C)$      | $AB$ with $AC$                  |
| $\sigma(A;B,J(A,C))$ | $AB$ with $AC/2$                |

Here $AB$ means the distance from A to B. The second question is the one in §7.2
of the space paper. We'll call these the _ordinary question_ and the
_half-distance question_.

The Observer never receives a distance. We use drawings in the proofs because
the [representation theorem and its converse](../../space/formalized.md) let us
go both ways. We can check what an answer implies in a drawing, and we can
exhibit a drawing to prove that a proposed input is possible.

### 2.2 A record of the work

The input stays fixed. When we allow creation, new individuals can help us ask
questions, and every old answer survives. We never use
[Change](../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
on an input or a helper. Otherwise even asking the same question twice could
give different answers.

Suppose we find an existing midpoint by asking two questions. Now suppose
instead that we create a point and make the same two decisions to put it halfway
between the endpoints. In the first case we learned something about the old
points. In the second we specified something about the new one.

We keep both entries in the count.

- $R$ counts elementary questions asked of the existing arrangement.
- $F$ counts elementary Similarity decisions imposed in a construction.
- $Q=R+F$ counts all those operations.
- $C$ counts new individual Entities.
- $D$ counts rounds of Similarity decisions. In one round we specify everything
  to be asked or imposed before using any of that round's answers. A new
  individual must exist before we make decisions about it.

Creation has its own count even when no Similarity decision accompanies it. In a
history that keeps every individual, the stock grows from $N$ to $N+C$. A round
measures dependence on earlier answers. It makes no claim about how long
anything takes.

One decision has three possible outcomes. From one retained answer we know the
answer with the alternatives reversed. If we forget and ask again, we pay again.
Following a branch and drawing consequences from answers already in hand
contribute zero to $Q$. Two occurrences of a name in a fixed question designate
the same individual by construction.

### 2.3 The cost of a problem

First specify what the Observer is given, what it must return, what it can ask,
what it may create and what it may remember. A strategy specifies its next
actions from the given information and the answers so far. It has to finish
after finite work and give the right answer on every permitted input. We
consider deterministic strategies throughout.

For a fixed input size take the worst cost of one strategy over the permitted
inputs. Then take the least such cost over strategies meeting the restrictions.
For example, we can minimize $Q$ subject to $C=0$ and $D\leq 2$. A construction
gives an upper bound. A lower bound has to cover _every_ such strategy.

With a fixed finite stock and no creation we can display the choices as a tree.
At each question there are at most three branches. At a leaf the Observer
reports an answer. Even if we allow a different finite tree for each size, the
lower bounds below hold. The constructions attaining the two exact minima use
the same instructions at every size.

The proof may reason about every possible tree. The Observer carries out just
one finite path.

## 3. Do We Need a Minimal Computer?

[Computation on a Line](../../computation/computation_on_a_line.md) gives us a
way to write programs.
[A Computer on a Line](../../computer/computer_on_a_line.md) gives us a fixed
rule that runs them. If we count the work of reading one of those programs, our
choice of how to write it will enter the answer.

But the eight points are already there. There is no program written on them. If
we can prove that every possible list needs 28 questions, that will include any
list a more economical computer might prepare under the same rules.

There is a different minimality question we can answer right away. Could we drop
either row of the table in §2.1 and still obtain every answer in the table?

### 3.1 Can we leave out Collections?

Put A at 0 and C at 4 on a line. In one drawing put B at $-1$. In another put it
at $-3$.

In both drawings $AB<AC<BC$. That's enough to settle every ordinary question on
these three points. But is B closer to A than $J(A,C)$ is? In one case it is and
in the other it isn't.

However many ordinary questions we ask, we'll follow the same branch in both
drawings. We can't recover this answer.

### 3.2 Can we leave out ordinary questions?

Put A at 0, B at 3 and C at 4 on a line. Now interchange B and C.

The distance $BC$ is one in both cases. It's less than half of either of the two
longer distances. Neither longer distance is less than or equal to half the
other. So every half-distance question has the same answer in both cases. Yet
the point nearest A has changed.

Thus neither kind can be dropped if we want all the elementary answers without
creating anything, even on a line. This establishes minimality under deletion
from the table. It leaves open what a differently chosen primitive might
accomplish.

### 3.3 Can we recover every Collection answer?

Return to §3.1, but put C at 8. Keep A at 0 and B at either $-1$ or $-3$.

![Two lines with A at zero and C at eight. B lies one or three units to the left of A. The mark two units to the right of A distinguishes the two cases.](figures/quarter.svg)

_Figure 1._ The open circles show the marks of Collections. Only A, B and C are
individual Entities.

The side lengths in increasing order are $1,8,9$ and $3,8,11$. In both cases the
shortest is less than half of either other length and the two longer lengths are
within a factor of two of each other. So _both_ rows of our table agree for
every ordering of the names.

But ask

$$
\sigma(A;B,J(A,J(A,C))).
$$

A, B and C can participate, one from each of the three expressions. The last
expression has its mark at 2. The answer changes.

This is a permissible question in the space paper. If we make it a primitive, it
costs one. With our two elementary questions and just these three individuals,
no finite number suffices.

Allow a single creation. For these two possible inputs we know the mark at 4 is
vacant. Create Y there by the two midpoint decisions of §4. Now ask
$\sigma(A;B,J(A,Y))$. We have $F=2$, $R=1$ and $C=1$. For this promise, one
extra individual is both necessary and sufficient.

### 3.4 When can we change the operations?

Suppose each question in one vocabulary can be answered by at most $a$ questions
in another on the same stock, with the same information available afterward.
Replace each question in a strategy by that finite procedure and continue from
its answer. Induction down the tree gives the same result at a cost of at most
$a$ times the original $Q$.

If the replacement works in both directions with constants independent of input
size, the two minimum question counts agree up to constant factors. For a round
bound we must also account for the rounds in the replacement. For a bound on
creation we must account for any extra individuals.

For example, suppose a reader can ask only whether A is at least as similar to B
as to C. One ordinary answer settles that yes-or-no question. In the reverse
direction ask it both ways. Two yeses mean a tie. Otherwise the one yes
identifies the winner. The two questions can be asked in the same round, so this
change costs at most a factor of two in questions and no additional rounds.

Section 3.3 shows exactly where such an argument can fail. Even unlimited
repetition of the smaller vocabulary on the old points won't do.

## 4. How Much Is Inside a Collection?

### 4.1 Looking for a midpoint

Suppose P and U are distinct individuals. For each other individual T, we can
ask whether the following two questions both give ties.

$$
\sigma(T;P,U),\qquad \sigma(P;T,J(P,U)).
$$

The first says $TP=TU$. The second says $PT=PU/2$. Together they give
$PT+TU=PU$, so T lies on the segment and is its midpoint. Conversely, the
midpoint passes both tests.

On a stock of $N$ individuals, asking both questions for each candidate costs at
most $2(N-2)$ reads. We can stop when we find the midpoint. If nobody passes,
create a fresh T and impose the two ties. The extension proof in
[§34 of the space formalization](../../space/formalized.md) guarantees that we
can keep all the old answers.

The search matters. If the midpoint is already occupied, creating a different
individual there would violate Separation.

### 4.2 Counting all the way down

Fix a complete system of answers and one permissible question about three finite
expressions. Work from the innermost pairs outward, keeping an individual at the
mark of each expression we've dealt with.

An individual already represents itself. If both members of a pair have the same
representative, keep it. Otherwise apply §4.1 to their representatives. Each
step preserves the marks we need for the next one.

Every branch of the search already specifies which candidate we kept or which
individual we created. Thus each branch of the expanded construction has three
specified representatives at the end. For three different individuals ask one
ordinary question. When a role repeats, the answer follows from the pattern of
roles and Point Difference. Repeated alternatives tie. If just the subject
repeats, it favors the matching alternative. We never ask an illegal question
about repeated individuals.

Let $m$ be the number of pairs processed across all three expressions. If we
retain the representative of a shared expression, process it only once. Start
with $N\geq 2$ individuals. After $i$ pairs we have at most $N+i$. Consequently

$$
\begin{aligned}
C &\leq m, \qquad F=2C,\\
R &\leq 1+\sum_{i=0}^{m-1}2(N+i-2)\\
  &= 1+2m(N-2)+m(m-1),\\
Q &\leq 1+2m(N-1)+m(m-1).
\end{aligned}
$$

This is the cost bound for one way to answer the question. For instance, if a
question already has the second form in §2.1 we can just ask it once. We don't
charge for the outer expression again after paying for the decisions that
answered it.

If only some earlier answers were recorded, the construction works in each
complete arrangement consistent with that record. Different arrangements may
give different answers. The Observer never has to search through the set of
completions.

## 5. The Nearest Point

### 5.1 The problem

We are given O and $n\geq 1$ other distinct individuals on the same open ray
from O. We have their names and the promise just stated. The names tell us
nothing about order, and we have no record of how the points were made. Return
the name of the one nearest O.

We may use either elementary question on any three distinct individuals in this
stock. We may remember every answer. For this problem $C=0$.

The exact minimum worst-case question counts are

| Allowed rounds    | Questions      |
| ----------------- | -------------- |
| As many as needed | $n-1$          |
| At most one       | $\binom{n}{2}$ |

Pair off the candidates in any order. Compare each pair at O and keep the nearer
one. Carry an unpaired candidate forward. Repeat until only one remains. Every
question eliminates exactly one candidate, and the nearest always survives. This
takes $n-1$ questions in at most $\lceil\log_2 n\rceil$ rounds.

For a single round compare all pairs at O. Return the candidate who never lost.
When $n=1$ both procedures return the only name without a question.

Both procedures use only ordinary questions at O. In fact we cannot replace
these with half-distance questions alone for any $n\geq 2$. Use §3.2 with A as
O. For further candidates use $16,64,256,\ldots$. In any triple involving a
further candidate, the largest coordinate is unchanged and at least four times
either other coordinate. As we'll see next, that alone settles the half-distance
answer. Swapping B and C is still undetectable.

Why couldn't some clever question eliminate several candidates at once?

### 5.2 A family of possible inputs

In the proof put O at zero. Give the candidates positive coordinates, each at
least four times its predecessor in increasing order. We can do this for any
assignment of the names to positions, for example by using successive powers of
four. By the converse of the representation theorem these are legal finite
arrangements.

Look at any three points in a question. Let $H$ be the largest coordinate. The
other two are between 0 and $H/4$. Their distance from each other is at most
$H/4$. Each is at least $3H/4$ away from the largest point.

- If the largest point is an alternative, it loses. Even halving its distance
  leaves at least $3H/8$, greater than $H/4$.
- If the largest point is the subject, the ordinary question favors the larger
  of the other two. The half-distance question always favors the Collection,
  since $H/2<3H/4$.

Thus only the order of these three names matters on these inputs.

### 5.3 One pair for each question

Keep a nonempty set $S$ of candidates below all the remaining candidates, with
the positions of those outside $S$ fixed. Allow every arrangement of $S$
consistent with that condition and the factor of four.

Associate an unordered pair of candidates to each question.

1. If O occurs, take the two names other than O.
2. Otherwise take the two alternatives B and C in the notation of §2.1, even if
   C occurs inside the Collection.

**Lemma.** The answer is fixed throughout this family unless both members of the
associated pair are in $S$.

If at most one of the three names belongs to $S$, the order is fixed. If all
three belong to $S$, the pair is in $S$. That leaves two.

If O occurs, those two are the pair. If O doesn't occur and the pair isn't
contained in $S$, the two in $S$ must be the subject and one alternative. The
other alternative is largest. It loses whichever way the first two are ordered,
by §5.2. This proves the lemma.

### 5.4 Why seven questions are necessary

Initially put all candidates in $S$. When the strategy asks a question, inspect
its associated pair. If both members are in $S$, remove one. Otherwise keep $S$
unchanged.

We can always restrict the old family to a family of the required kind for the
smaller set. Start with any arrangement still allowed. Leave the removed point
where it is and bring the surviving points closer to zero by a common factor
small enough to restore the gap. Now allow every ordering and spacing of the
survivors satisfying the conditions. Every resulting arrangement was allowed
before.

By the lemma the new question has the same answer on this entire smaller family.
Give that answer. All the preceding answers still hold.

As long as two candidates survive, either can be nearest. A correct strategy
can't stop there. Each question has removed at most one candidate, so some run
takes at least $n-1$ questions.

We haven't given the Observer moving points. After any finite sequence of these
answers we can select one fixed arrangement in the remaining family that gives
the whole sequence. In particular we can do so for the first $n-1$ questions.

### 5.5 Why a list needs all 28

Suppose some pair never occurs as the associated pair of a question on the list.
Put just those two candidates in $S$, closer to O than every other candidate. By
the lemma every answer on the list stays the same when we exchange them. The
correct output changes.

So the list must cover every pair. Each question covers just one, which proves
the second minimum.

For eight candidates, the freedom to use one answer in choosing the next
questions saves 21 operations. We didn't have to specify how the Observer writes
down a name, a program or an answer.

## 6. What If I Can Come Back Twice?

For eight candidates, make two groups of four. On the first visit I can answer
six questions about each group, and on the second I can compare the two winners.
That gives a list of twelve followed by a list of one.

For large $n$, how big should the groups be? With groups of about $h$, the first
visit costs about $nh/2$. The second costs about $(n/h)^2/2$. The two terms have
the same order when $h$ is about $n^{1/3}$.

In fact the resulting exponent $4/3$ is unavoidable, even with the full freedom
of §5.1.

### 6.1 The cost of a fixed number of rounds

Let $Q_r(n)$ be the minimum worst-case count for §5.1 with at most $r$ rounds.
For every fixed positive integer $r$ and $n\geq 2$,

$$
Q_r(n)=\Theta\left(n^{\,2^r/(2^r-1)}\right).
$$

The notation means upper and lower bounds by constant multiples of this power of
$n$. The constants may depend on $r$.

| Rounds   | 1   | 2     | 3     | 4       |
| -------- | --- | ----- | ----- | ------- |
| Exponent | $2$ | $4/3$ | $8/7$ | $16/15$ |

### 6.2 A construction

One round was settled in §5. Suppose we have the upper bound for $r-1$ rounds,
with $r\geq 2$. Put $d=2^r-1$. Split the candidates into groups of size
$h=\lceil n^{1/d}\rceil$, allowing a smaller final group.

In one round compare every pair within each group at O. We spend at most
$n(h-1)/2$ questions and keep at most $\lceil n/h\rceil\leq 2n^{1-1/d}$ winners.
Apply the previous procedure to those winners, stopping immediately if there's
just one.

The first round costs at most $n^{1+1/d}/2$. The exponent in the bound for the
remaining rounds is

$$
\left(1-\frac1d\right)\frac{2^{r-1}}{2^{r-1}-1}
=\frac{2^r}{2^r-1}=1+\frac1d.
$$

This proves the upper bound.

### 6.3 How many candidates can survive a round?

Suppose $m$ candidates survive and the next list has $q$ questions. Draw a graph
on the survivors. Join the two members of each associated pair when both
survive. There are at most $q$ edges.

We can keep any set of vertices with no edge between them. Bring them below all
the others as in §5.4, fixing the positions of everyone outside the set. By §5.3
every answer on the list is now fixed.

How large a set can we keep? Order the vertices and keep each vertex that
precedes all its neighbors. Adjacent vertices can't both qualify. Over all
permutations a vertex of degree $d_i$ qualifies a fraction $1/(d_i+1)$ of the
time. Some permutation does at least as well as the average, which by
Cauchy–Schwarz is at least

$$
\sum_{i=1}^m\frac{1}{d_i+1}
\ \geq\ \frac{m^2}{m+\sum_i d_i}
\ \geq\ \frac{m^2}{m+2q}.
$$

### 6.4 A lower bound for every strategy

Let $Q$ be the worst-case total for the strategy. By §5, $Q\geq n-1$, so
$m\leq n\leq 2Q$. Also $q\leq Q$. We can therefore keep at least $m^2/(4Q)$
candidates in the next round.

Start at $m_0=n$. Iterating this inequality, padding with empty rounds if
necessary, gives

$$
m_r\ \geq\ \frac{n^{2^r}}{(4Q)^{2^r-1}}.
$$

At termination $m_r$ must be one. Solving for $Q$ gives

$$
Q\ \geq\ \frac14 n^{\,2^r/(2^r-1)}.
$$

The proof allows each new list to depend on every earlier answer. The only
restriction on a list is that we have to finish writing it before we get any of
its answers.

## 7. How Much Does Forgetting Cost?

In [A Computer on a Line](../../computer/computer_on_a_line.md), we can bring in
a new Observer after every pulse. That Observer has the fixed rule and all the
existing Entities. The line records enough information to decide whether to stop
and, if it continues, where to put the next individual.

Here's one way to do all the reading. Take every triple of distinct individuals.
For each of its three choices of subject, ask the ordinary question once. On a
stock of $N$ we spend

$$
S(N)=3\binom{N}{3}=N\binom{N-1}{2}
$$

questions, all in one round. This gives every individual comparison the
[reader](../../computer/lean/ReasonComputer/Questions.lean) uses. In particular
a tie gives both weak inequalities. Reversing the alternatives needs no new
question. The reader fills the entries with repeated slots before asking any
questions.

When the computer continues, its rule picks two existing individuals K and T.
Create Y and make the two decisions that put T halfway between K and Y. This
adds $F=2$ and $C=1$. The decisions can be made together after reading.

For $k$ successful pulses, starting with $N$ individuals and surveying
everything afresh each time, the totals are

$$
\begin{aligned}
R &= \sum_{i=0}^{k-1}S(N+i)
   = 3\left[\binom{N+k}{4}-\binom{N}{4}\right],\\
F &= 2k,\qquad C=k,\qquad D=2k.
\end{aligned}
$$

The sum cancels term by term because $\binom{j}{3}=\binom{j+1}{4}-\binom{j}{4}$.
If the next reading reports a stop, add $S(N+k)$ reads and one round.

How much of a second survey repeats the first? With a retained record and stable
names, every old answer still holds. The only new triples contain the new
individual and two old ones. Filling out the same table therefore costs just
$3\binom{N}{2}$ additional questions. For instance, going from ten individuals
to eleven, a fresh survey asks 495 questions. Updating the old one asks 135.

These are exact counts for two ways of maintaining a complete table. A reader
that only wants the next placement might need far less. The cost of storing that
table on the line would also have to be counted if the rule required it there.

The counts take the initial stock and the number of pulses as given. How many
individuals it takes to write a particular program, and how many pulses that
program runs, can depend on its encoding.

## 8. Did We Count All the Work?

Suppose we have $n$ separate triples on a line. For triple $i$ put the subject
at $10i$, one alternative one unit to its left and the other either half a unit
or two units to its right. All $2^n$ combinations of answers to the $n$ ordinary
questions occur.

Now give me any rule assigning yes or no to each combination. I can write a tree
that asks the same $n$ questions in every case and puts the required answer at
each leaf.

How much did I have to write? There are $2^{2^n}$ such rules. In any fixed
binary description language there are only $2^{2^n}-1$ strings shorter than
$2^n$ bits. Some rule needs at least $2^n$ bits to specify, even though the tree
still asks only $n$ questions.

Here the bits measure the length of a description in the proof. Nothing in the
problem required the Observer to represent the points that way.

If we give away the tree, we have left the cost of supplying the rule out of the
question count. If we want the cost of running a program on a fixed computer, we
must say how the program is supplied and include the work that computer does to
read it. If we want a bound on all reasoning, we still need to say what it costs
to follow the rule itself.

For the eight points we could give the Observer every advantage in preparing its
list. Even then it had to ask 28 questions. That's the part of the work we can
isolate before choosing a computer.

## 9. What Has Been Checked in Lean?

The [Lean proofs](lean/README.md) use the space paper's admissibility and
representation results. They check the finite comparison tables in §3, the
search count and the accounting induction in §4, and both exact question counts
in §5. The lower bounds allow both kinds of question. The strategies attaining
them use only ordinary questions at O. Lean also checks the survey arithmetic
and the growth of the computer's stock in §7.

The drawings giving the comparison tables, the round schedules, the
intermediate-round theorem in §6, and the description count in §8 are proved
here in the text. The count for the recursive construction uses the space
paper's proof of recovery together with a separate induction on the costs
allowed at each pair.
