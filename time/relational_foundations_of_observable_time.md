# Relational Foundations of Observable Time: How Can We Tell Which Event Came First?

_Max Kanat-Alexander, with extensive assistance from Gemini 4 Neon, GPT-6.2
Astra, and Fable 5.2._

_December 14, 2026_

## Abstract

A clock hand comes back to the same place. How can that tell us that anything
has changed? We give the Observer of
[Space From Reason Alone](../space/space_from_reason_alone.md) a rule. Each time
the hand returns, create one Entity at the end of a line. The same two
Similarity decisions that make a straight line keep the marks equally spaced.
The Observer can then compare both the order of returns and the duration of
intervals by looking at what exists now.

How much time can a finite stock of points record? With $N$ points the Observer
can retain at most $N$ individually marked instants. Even using the whole
arrangement, only finitely many orderings of the point differences are possible,
however the points move. We prove the corresponding bound for readers using
Collections and give a three-point example showing exactly where that bound
ends.

## 1. What would you have to see?

Imagine opening your eyes just as the hand of a clock gets back to the top. You
close your eyes, then open them again. The hand is at the top. Did it move?

Now suppose that every time the hand comes back, a new mark appears at the end
of a row. When you first looked, the row ended at a mark you can still pick out.
This time there is a mark beyond it. You can settle the question even if you
have no idea how long your eyes were closed.

There are two jobs here. The hand gives us something that can happen again. The
row lets us tell one occurrence from another. We will build both on the very
first line in the space paper. Along the way we will ask whether we could save
ourselves the trouble of making new points by moving the old ones in some more
ingenious way.

## 2. What the Observer can do

### 2.1 A straight line from two decisions

We use
[Sections 2–9 of Space From Reason Alone](../space/space_from_reason_alone.md)
and its [laws of logical consistency](../space/formalized.md). The Observer can
create Entities, called points. The names we give them carry no dates, positions
or other attributes. At any stage only finitely many points exist. There is no
fixed limit on how many more can be made.

The Observer can ask whether one participant is more similar to a second or to a
third, or equally similar to both. In a drawing, the more similar one is closer.
We write $AB < AC$ when $A$ favors $B$ over $C$, and $AB = AC$ for a tie. We can
also compare differences with no common endpoint. These comparisons follow from
the laws of Similarity.

A participant can be a point or a **Collection** of two distinct participants.
The same point may contribute to both members. The participants in a question
must be distinct and we must be able to pick a different contributing point for
each of the three roles. A Collection gives us a way to ask a question without
creating another point.

Write $M(X,T,Y)$ for two decisions.

1. $T$ is equally similar to $X$ and $Y$.
2. $X$ is equally similar to $T$ and the Collection $(X,Y)$.

Why do we need the second decision? With only the first, we could draw an
isosceles triangle with $T$ at the top. The second makes the distance from $X$
to $T$ exactly half the base. The two equal sides must now lie along the base.
In every drawing, $T$ is exactly midway between $X$ and $Y$.

Here and below we use the
[representation and construction theorems T1, T3, T5 and T8](../space/formalized.md).
Every complete consistent system of answers has a Euclidean drawing. In it a
Collection acts at the mean of its members' positions, even when no point
occupies that position. Conversely, placing the individual points at distinct
positions gives a consistent system of answers. We will use drawings to prove
that our decisions are possible and to check what they force. The Observer makes
the decisions using the participants themselves.

<a id="22-variation-and-rule-governed-creation"></a>

### 2.2 Change and Rule-Governed Creation

If we can only add to the arrangement, how can the _same_ hand leave a stop and
come back? We need one more ability. We also need a rule connecting the return
of the hand to the creation of a mark.

<!-- DO NOT EDIT THE TWO AXIOMS BELOW without explicit authorization from the user approving specific wording changes. -->

- **Change.** The Observer can change the Similarity relationships of an
  existing Entity.

- **Rule-governed creation and change.** The Observer can set a rule for its own
  actions under which a specified change in a Similarity relationship
  automatically causes the Observer to create a new Entity or change the
  Similarity relationships of an existing Entity as the rule specifies.

<!-- END PROTECTED AXIOMS: Never edit the text of the two axioms above without explicit authorization from the user approving specific wording changes. -->

In one Change the individuals remain the same. The Observer specifies the new
relationships of one of them by finitely many decisions. Every question formed
entirely from the others keeps its answer. A question about a Collection
containing the hand can change even when the hand is nested several Collections
deep. All answers must satisfy the space paper's laws together at each stage.
Reversing one answer can force other answers to change too.

A Change by itself says nothing about duration. **Motion** is change over time.
To operate the clock we need only distinguish departure from return. Once we
have a clock we can say how the position of an Entity varies from one reading to
another.

Creation has a different requirement. When the hand returns and the rule creates
a point, the new answers must extend the answers **with the hand back at its
stop**. This includes every old Collection question, however deeply nested. We
can check the movement and the extension separately even though the creation is
the automatic effect of the return.

This already assumes that one change can cause another. What we still have to
explain is how the Observer can recover an order and compare durations without
being given a time, a rate, or a count of changes.

## 3. How many returns can a clock show?

### 3.1 An oscillator with three points

Create two anchors $C,A$ and a hand $H$. Set its home position by $M(C,H,A)$.
For the other stop adapt
[the construction of thirds](../space/space_from_reason_alone.md#appendix-a-how-do-i-get-thirds-in-a-single-dimension).
Require

$$
M(C,H,(H,A)).
$$

Read that literally. The hand is halfway from $C$ to the Collection $(H,A)$. The
second decision compares $H$ with $(C,(H,A))$ at $C$. Both questions are
allowed. The three roles can use $C,H,A$ as separate representatives. The
occurrence of $H$ inside a Collection causes no difficulty.

Where does this put the hand? Draw the anchors at 0 and 6. Home is at 3. If $h$
is the other stop, then $h=(h+6)/4$, so $h=2$. The same equation along the line
works for any choice of the anchors. Both stops are unique and clear of every
mark we will put beyond $A$.

The Observer can move the same hand to the other stop and back. We call this a
cycle. At home $HC=HA$. At the other stop $HC < HA$. Thus a single Similarity
question detects the change we want. A **return** is entry into the tie from the
other stop. Starting in the tie, staying there, and leaving it all produce zero
returns. We need only the two stops and the changes between them. No points
along a continuous path have to be supplied.

### 3.2 Finite points give finite observable time

First suppose we want to be able to point to any two completed returns **now**
and tell which came first. Call the point kept for an instant its mark.
Different instants must be strictly ordered by the reader when presented with
their marks. The reader can use the entire present universe to do this.

**Theorem 1 (retained instants).** With $N$ points there can be at most $N$ such
instants, including setup if it too has a mark. This holds for every motion,
every creation rule and every method of comparing marks, even one using
arbitrarily complicated Collections.

**Proof.** Give the reader the marks of two different instants in each order. If
they are the same point, the two inputs are identical. No comparison can put the
first input earlier in one case and the second input earlier in the other. Thus
the assignment of instants to points is injective. The same proof allows at most
$N^2$ instants if each is identified by an ordered pair, and at most $N^k$ for
any fixed number $k$ of points per instant. A separate label telling us which
occurrence of a reused mark we mean would itself be part of the record.
$\square$

Can a clock do better if we only ask it to display the current reading? For
instance the entire arrangement of its points could serve as the face of the
clock. Give a reader all the identities now visible and **every** comparison of
differences between pairs of these points, including pairs that share no
endpoint. The same reader applies on every visit. It may choose its next
question in light of the answers so far on this visit. Any memory carried over
from a previous visit must be included in the visible record.

**Theorem 2 (last creation).** On a stock of $N$ points this reader can
distinguish at most $2^N 3^{N^4}$ readings. If a run from a finite start keeps
giving different readings at every return, there can be no last creation.

**Proof.** There are at most $2^N$ visible subsets. On each there are at most
$N^4$ ordered choices of four endpoints to compare two differences. Each
comparison has at most three outcomes. This deliberately overcounts. For
example, reversing both pairs cannot change the result.

Once a subset and its table recur, the first question receives the same answer.
Inductively the reader follows the same branch at every question and gives the
same reading. Even a function of the entire table cannot separate the two
visits. A list of distinct readings therefore fits into the stated finite set.
If creation stops, apply this argument to the stock at that stage and any
sufficiently long continuation. $\square$

![Two returns give the same visible subset and the same table of point comparisons.](figures/finite_table_pigeonhole.svg)

_Figure 1._ A reader can follow different branches on different inputs. On the
two visits shown in red, even its choice of branch must agree.

The proof takes no account of how the clock works. There can be any number of
dimensions, arbitrary branching, hidden instructions, pauses, and motion over
any distance. The bound already applies to each finite run. If every reachable
state allows another return, take one more reading than the bound permits. Some
two must agree. A hidden history helps only to the extent that it changes what
the reader can inspect.

[Lean proofs of the finite bounds and the last creation theorem](lean/RelationalTime/Models/FiniteReadings.lean)

### 3.3 What if the reader uses Collections?

Does it help to take two points together and treat them as a single participant?
On $N$ points there are only finitely many Collections of depth at most one. If
there are at most $b$ participants up to some depth, there are at most $b+b^2$
at the next depth. Thus **at every fixed finite depth** the whole table of
permissible Similarity questions is still finite. This proves the same last
creation result even if the reader uses any fixed depth it likes. More generally
an advancing reader must eventually use a participant outside every fixed finite
stock of participants.

There is a second way to see the limit. Let the reader build Collections as deep
as it likes but give it at most $q$ Similarity questions per visit. For each
visible subset, a reader can follow at most $3^q$ different paths. Its first
question has three possible answers. Each answer selects the next question,
which again has three possible answers. If a path ends early, we can pad its
list of answers to length $q$ in the proof. No longer path can have the stopped
path as a prefix, since the same answers would have caused the reader to stop.
Even here, $2^N 3^q$ bounds the number of readings.

What if neither depth nor the number of questions has a uniform bound?
[Section 25 of the space paper](../space/space_from_reason_alone.md#25-collections-of-collections)
allows the depth to grow. Here is a way to see exactly what that changes. Keep
two points $O$ and $B$ fixed. Form the following participants as needed.

$$
X_0=B,\qquad X_{k+1}=(X_k,O).
$$

In a drawing with $O$ at 0 and $B$ at 1, the mark of $X_k$ is $2^{-k}$. Every
member we pair with $O$ still has a positive contribution from $B$. Take one
more point $W$. Consider snapshots in which $W$ is at $1/4,1/8,1/16,\ldots$ in
turn. At every one, $OW < WB < OB$. Even the whole ordering of the point
differences stays the same.

Now ask $O$ to compare $W$ with $X_1$, then $X_2$, and so on until a tie. The
representatives $O,W,B$ make every question legal. In snapshot $n$, starting at
$n=0$, the tie occurs exactly at $X_{n+2}$. This is a single procedure. It
finishes at every one of these snapshots. It needs neither a fourth point nor an
infinite expression.

So there really are arbitrarily many distinguishable complete systems on three
points. The reader has built an ever finer reference out of Collections. It can
recover an index this way. Both the nesting depth and the number of questions
grow without bound. It still cannot show us all those instants as distinct
individual points. This explains the separate roles of the two theorems. The
first allows unrestricted questions. The second allows an arbitrary output from
the specified observations. Dropping both restrictions would give a false
statement.

[Lean proof of the three-point example](lean/RelationalTime/Models/Observability.lean)

### 3.4 An Automatic Creation Rule for Readable Returns

Now let the oscillator make its own record. At setup the entire line of fixed
points consists of $C,A$. The reading is $A$. Give the Observer one rule.

> When the hand returns, take the last two fixed points of the line in order,
> $P,T$. Create a fresh Entity $F$. Make $T$ the midpoint of $P$ and $F$ by the
> two decisions $M(P,T,F)$.

How does the Observer find those two points? Set the hand aside. Use $C$ as the
start of the line. Among the other points retain the one farthest from $C$,
comparing two candidates at a time. That is $T$. Do it again with $T$ set aside
to get $P$, taking $C$ itself when no candidate remains. At setup the choices
are $P=C$ and $T=A$. The first return makes $A$ the midpoint of $C$ and the
first new point. On the next return $A$ plays the role of $P$.

![At setup and after departure the row ends at A. Each return extends the fixed row by one equal step.](figures/oscillator_stops.svg)

_Figure 2._ Follow the hand $H$ between its two stops. Only the change back to a
tie creates a point. The blue points stay fixed throughout.

**Theorem 3 (one mark per return).** Starting with these three Entities, the
same rule works for any finite number of cycles. Each return adds exactly one
new point, leaves every previous mark in place and extends the line by exactly
$CA$.

**Proof.** Call $A$ by the additional name $m_0$. For the proof only, draw $C$
at 0 and $A$ at 6 as before. We claim that after $n$ returns the complete list
of fixed points following $C$ is $m_0,m_1,\ldots,m_n$, with $m_i$ at $6(i+1)$.

This holds at setup. If it holds after $n$ returns, the hand can still use
either stop, since both lie strictly inside $CA$. The two farthest fixed points,
including $C$ when necessary, are at $6n$ and $6(n+1)$. The two midpoint
decisions force the new point to lie at

$$
2\cdot 6(n+1)-6n=6(n+2).
$$

This position is beyond every point in the drawing. It is therefore free. The
extension theorem gives a consistent creation preserving every old answer, and
the midpoint test verifies the requested decisions. Conversely those decisions
force this very extension in any drawing with the old points fixed. This proves
the claim by induction. $\square$

The check that the position is free is essential. If we had included an
unrelated point at the intended position, the Observer could never put a second
individual Entity there. We have specified the whole apparatus so that each step
is possible. The rule never consults an uncreated point. It picks $P,T$ first,
introduces $F$ and then makes decisions involving $F$.

[Lean oscillator and extension proof](lean/RelationalTime/Models/Clock.lean) ·
[Lean reader and marking rule](lean/RelationalTime/Models/ReturnMarkers.lean)

### 3.5 Which mark is now?

Take two distinct marks from the row, including $A$ if desired. Ask $C$ which it
favors. The closer one came first. The proof above shows that this test still
works after any number of further returns. Thus the same search used to place
the next mark also gives an arriving reader the present one.

**Theorem 4 (the present).** Suppose the reading must be one of the marks
available now, beginning at setup, and it must move strictly farther from $C$ on
every return. Then it must always be the newest mark.

**Proof.** The only choice at setup is $A$. If we have just picked the last
mark, every retained mark is at most that far from $C$. Only the new one can
advance the reading. Conversely the new one always does. $\square$

Starting at setup matters. A reader who starts at the first return could choose
$A$ then and stay one step behind forever. And a rule watching the difference
between any two fixed old points will never detect the next tick. The mark that
shows the present changes even though every previous mark remains where it was.

## 4. How much time passed?

Consider a stretch beginning at $m_i$ and ending at $m_j$, with $i\le j$. What
can we compare with another such stretch? Both endpoints still exist. From the
construction, in the units of the drawing,

$$
m_i m_j = 6(j-i).
$$

When the endpoints coincide we take the gap to be zero by identity. Thus
comparing gaps gives exactly the order of the numbers of completed returns,
including equal durations. The Observer need never do the subtraction.

![The gaps from the first to third and second to fourth marks tie. The gap from the first to fourth is longer.](figures/elapsed_intervals_track.svg)

_Figure 3._ The intervals can overlap. Both blue and green span two returns. The
red interval spans three.

For example, how do we compare $m_1m_3$ with $m_2m_4$ using just Similarity?
Take $(m_1,m_2)$ as the subject. Give it $(m_3,m_2)$ and $(m_1,m_4)$ as
alternatives. The two differences from the subject are exactly half the two gaps
we wanted to compare, so a tie answers the question. For a shared endpoint we
simply use that point as subject.

[Lean proof for arbitrary retained intervals](lean/RelationalTime/Models/ReturnMarkers.lean)

An outside event needs an association with a mark before we can date it. Two
events in the same swing can have the same date. If the hand pauses at the other
stop while a second clock goes through ten cycles, the first clock still adds
only one mark when its hand comes home. Equal gaps mean equal numbers of returns
of the clock whose line we are reading.

### 4.1 Motion

Consider an outside apparatus with its own fixed anchors P and Q and a movable
Entity X. At the first mark of our clock X is equally similar to P and Q. At the
third it favors P. We have observed a change in X over an interval of two
returns. To keep that observation we must retain the earlier answer and its
association with the first mark. The present arrangement of X, P and Q alone
gives only the current answer.

If both observations give a tie, can we conclude that X stayed still? Our own
clock hand gives a counterexample. The stops tell us neither the intervening
path nor the speed. For finer observations we need further readings.

## 5. What has been constructed?

Change lets the same hand occupy both stops. The oscillator supplies recurrence.
Creation supplies a record that can be read in a single present configuration.
The straight line does two more things for us. Its direction from $C$ orders the
record, and its repeated unit lets us compare durations. All four properties
follow using one line and the same two Similarity decisions.

At every stage the time recorded by points is finite, whatever moves and
whatever questions the Observer asks. Yet there is no last possible tick. These
statements fit together for precisely the reason the space paper can extend a
finite ruler. Each time the Observer needs the next point it can create one,
while keeping the ones it already has.

[Computer-checked proofs and correspondence with the paper](lean/PROOF_PLAN.md)
