# A Computer on a Line

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

Suppose we replace the Observer every time it creates an Entity.

The new Observer gets the existing Entities and the same construction problem.
Nobody supplies the program, a table of instructions, the state of the
computation, a list in reading order, or even the direction in which to read the
line.

We show how Similarity comparisons identify the two individuals to use in the
next placement, or establish that the computation has stopped. We can replace
the Observer even partway through copying one word. A particular finite
arrangement of this kind suffices for universal computation.

## 1. Take Your Finger Off the Line

In [Computation on a Line](../computation/computation_on_a_line.md), we wrote
**BAD** on a line. Then we changed it to **DAD**. We were particularly pleased
that we could still read **BAD**.

That leaves us with a problem.

Take your finger off the line.

Which word did we mean?

You can find both words. You can check every decision about Similarity that went
into making them. You can even put one finger on **BAD** and another on **DAD**.
There's nothing in those decisions to tell you which finger I had on the line
when I left.

This matters even if we've agreed on the program. Suppose the program is "Give
me back the number I gave you." I can prepare a single line that holds both 3
and 7. With one choice of where to point, the correct answer is 3. With the
other, it's 7.

In the earlier paper I could specify the words by giving you the points for
them, just as I could give you the ends of a line to bisect. Now I'm going to
leave you alone with the points.

## 2. When Do We Have a Computer?

Here's the test we'll use in this paper.

I prepare the line and leave. You apply the construction in this paper. Either
you find that no page fits, or you identify two existing Entities, create one
more Entity and place it by two Similarity decisions. Then you leave, too.

The next person gets exactly what you got. Nobody hands over a number, a name, a
direction, a page of instructions or a finger pointing at anything.

We'll call one completed addition a _pulse_. We allow a change of Observer after
every pulse. Creating the Entity and making the decisions that place it are one
operation for this purpose.

A _computation_ is what happens as we carry out a procedure. Our _computer_ is
the arrangement of Entities together with the fixed rule for operating it. The
test asks where all the information that changes from one pulse to the next
resides.

### 2.1 Could the computer reuse a point?

With
[Change](../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
a computer could overwrite a choice by changing which of two anchors an Entity
favors. A new Observer would need to recover the anchors and the Entity from the
resulting arrangement. Simply telling each Observer which point to change would
fail our test.

Here we'll use a different way of leaving the next Observer a message. We keep
every previous placement and add one point. This lets us prove the restart
property without assuming Change.

## 3. Writing at the End

We need just one way of putting a new Entity on the line. Given two old Entities
K and T, make T the midpoint of K and the new Entity Y.

As in
[Section 12 of Space From Reason Alone](../space/space_from_reason_alone.md#12-the-first-line),
we do that with two decisions.

1. T is equally similar to K and Y.
2. K is equally similar to T and the Collection $(K,Y)$.

Call this $M(K,T,Y)$. In a drawing in which K is at $k$ and T is at $t$, Y has
to be at $2t-k$.

Start with two Entities. Call their places 0 and 1 in the drawing. Extend 0
through 1 to get 2, extend 1 through 2 to get 3, and keep going until we have 5.
Extend 0 through 5 to get 10, and 0 through 10 to get 20.

The first six Entities are our _keys_. In order, they stand for A, B, C, D, `|`
and `!`. The last Entity is the _tip_.

To write a symbol, take its key for K and the tip for T. Make Y by the two
decisions above. Y is the new tip.

![A seal written at 35 followed by A at 70, with the two equal distances shown for each placement.](figures/write.svg)

_Figure 1._ The orange key and the old tip determine the green point. We've
changed the scale of the second drawing so the whole line will fit.

For example, to write `!` we extend 5 through 20. The new point is at 35. If we
now write A, we extend 0 through 35 and get 70.

Every key is behind the tip. So the new point is beyond everything we've ever
written. We never have to erase, move, or reuse a point.

## 4. Which End Is the Beginning?

I've just told you where 0 is. That's cheating a little. I won't be there to
tell the next Observer.

Ask of each Entity whether there's some Entity to which it's at least as
dissimilar as every other point is. In other words, can it be farthest from
somebody? On a line with finitely many points exactly the two endpoints pass
that test.

Now try something at each end. Go to the nearest other Entity, and ask whether
the endpoint you came from is one of _its_ nearest neighbors.

At 0 you go to 1. From 1, both 0 and 2 are nearest. So 0 passes.

At 20 you go to 10. From 10, you can get to 5 more quickly than you can get back
to 20. So 20 fails.

Does this keep working after we've written a million letters?

Suppose the old tip was at $t$ and the key was at $k$. The distance from the new
tip back to the old one is $t-k$. From the old tip you can get to 10 in $t-10$.
Every key is at or before 5. So the old tip always has somewhere closer to go
than back to the new one.

That's how we find 0. From there we can read every Entity in order of increasing
distance. The first six are the keys. Skip the next two. Every Entity after that
is a symbol.

To read one, ask which key is as far from the preceding Entity as this Entity
is. Exactly one key ties. That's the key we used to write it.

All these questions are about individual Entities. We only need the Collection
when we write. Even if someone turns the whole drawing around, changes its
scale, and gives every Entity a new name, we'll read the same thing.

## 5. Put the Program on the Line

Let's build the computer that reverses **BAD**.

The
[computation paper](../computation/computation_on_a_line.md#7-moving-a-letter-from-one-word-to-another)
gave us four pages. On the B page, if the first word begins with B, remove it
and put B in front of the second word. Leave every other word as it was.

Here's how to write that entire page on the line.

```
B|||||||B|||||!
```

That might be easier to read with some spaces in it.

```
B|  |  |  |  |  |      |  B|  |  |  |  |      !
```

Each `|` ends one word. The first six words are the beginnings to look for. The
next six are what to put in their places. The `!` ends the page. We'll call it a
_seal_.

The first beginning is B. The second is empty, so any second word will do. The
first replacement is empty. The second is B. In the remaining four columns both
the beginning and its replacement are empty. There is nothing to remove and
nothing to add.

Here's the entire computer after we prepare it. The line breaks are for us. Only
the six symbols are written.

```
A|||||||A|||||!
B|||||||B|||||!
C|||||||C|||||!
D|||||||D|||||!
!
BAD||||||!
```

That seal on a line by itself ends the book. After it, every complete row has
six words and a seal. The last complete row tells us what we have to work on. At
the moment that's **BAD** and five empty words.

Every symbol in the example, right down to the last seal, was made by the two
decisions of Section 3.

## 6. Leave in the Middle of the Job

Suppose you arrive a little later. The same book is there. After the book you
find

```
BAD||||||!AD|
```

What do you add?

### 6.1 Find the page

The last complete row starts with B. How do we know?

Take the seal that ended the book. Which key is it just as similar to as it is
to the first Entity of the row? The second key. That's B.

Do the same thing with the first symbol on each page. Only one of them selects
that very same key. All the other beginnings on that page are empty. So we have
a match.

If a beginning had been longer we'd have paired the next two symbols and asked
whether they selected the same key, continuing to the end of the beginning. If
several pages fit, we use the earliest in the order we recovered from the line.
If none fits, we stop.

### 6.2 Find the letter

Here's where the symbols of the next row come from.

| What to use                                      | What we find    |
| ------------------------------------------------ | --------------- |
| First replacement on the page                    | Empty           |
| First old word after the matched B               | AD              |
| End of the first word                            | One delimiter   |
| Second replacement on the page                   | B               |
| Second old word                                  | Empty           |
| End of the second word and four more empty words | Five delimiters |

Now look at the unfinished part. The A, the D and the first `|` are already
there. The next symbol comes from the second replacement on the page. It's B.
Extend the B key through the tip and leave.

We didn't have to work out a whole new row somewhere else. Pair the symbols
already written with the places we would copy from. The first place left over
supplies the next key. When there are no places left over, use the seal key.

This is also how we find the next symbol if we happen to walk in during a
replacement a million letters long. The two ends of each pair are existing
Entities. No counter tells us how far we've gone.

### 6.3 Find out when to stop

The next five people each add `|` and the following person adds `!`. Look at the
completed rows as they accumulate.

```
BAD||||||!
AD|B|||||!
D|AB|||||!
|DAB|||||!
```

Now the first symbol of the last complete row is the key for `|`. The first word
is empty. Every page requires a letter there. We stop.

Each new row took ten points. We could have changed the Observer thirty times.
The [Lean example](lean/ReasonComputer/Example.lean) checks the actual sequence
of placements from the initial line to the stopped line.

## 7. Where Was the Instruction?

Suppose we had written C in place of the second B on the B page. When you came
in and found `AD|` after the seal, you would have extended the C key through the
tip. Everything you did to find out which key to use would have been exactly the
same.

That's the difference between the book and the construction. The book contains
the particular changes to make. The construction tells us how to find an
existing Entity to copy from.

### 7.1 What does the Observer have to know?

Try covering up every letter in this paper. We still have all the individuals.
We can distinguish the ends by Similarity. We can tell which of two points comes
first by asking which is more similar to the origin. We can recognize two
occurrences of the same symbol because the same key ties in both questions.

The words "beginning," "replacement" and "unfinished" describe places we can
identify by those tests. For instance, to pair two stretches of the line, pair
their first places and then their respective immediate successors. There is an
immediate successor exactly when some point is farther from the origin and no
other point lies between it and the given point. Each pair advances within
finite stretches. The [formalization](formalized.md) expands these tests and the
stopping cases.

Here's a way to check that we haven't slipped in some other kind of question.
Take a line with $N$ Entities. There are at most $N^3$ ways to choose a subject
and two alternatives from it. Take only triples of different Entities. When a
formula uses the same place twice, its weak comparison is already fixed by that
pattern. We can expand the whole decision into a finite tree of just those
questions. At the end of each branch there's either a pair of old Entities or a
stop.

The [proof of this bound](lean/ReasonComputer/Questions.lean) also checks that
taking the branch indicated by each actual answer gives the same pair as the
copying construction. There's no question of the form "What does this program
do?" anywhere in the tree.

### 7.2 Where did the rule itself come from?

Where did "put B halfway between A and C" come from in the space paper? That was
the construction we chose to investigate. The axioms told us what decisions were
available and what followed from them.

Here we've chosen a more elaborate construction. Given an arrangement prepared
as above, find two old individuals by the specified Similarity tests. Create a
third and make the two midpoint decisions. If no page fits, make no addition.
The axioms allow other constructions on the very same Entities. They don't
oblige the Observer to choose ours.

## 8. One Computer for All Programs

We can write any finite book by exactly the method we used for those four pages.
How much will that buy us?

First take an arbitrary book and starting row. For every matching page the next
row is determined. Every replacement word is already on the page. Every
remaining piece is already in the old row. Each pulse copies one more symbol,
until the only thing left to write is the seal.

Writing the seal does two jobs. It finishes the row and makes that row the one
to use next. Nobody has to remember to change the current row.

It follows that every application of a page takes a finite number of pulses.
Conversely, if we read only the completed rows, every one after the first came
from exactly one application of the book's rule. Stopping is the same in the two
descriptions.

Now we can use a theorem we already proved. In
[Computation on a Line](../computation/computation_on_a_line.md#8-how-much-can-we-compute)
there is a particular finite book that can interpret every partial recursive
program. Put that book on the line once. Put the description of a program and
its input in the first working row.

The book now serves as the interpreter. The program being interpreted is part of
the starting data. Both are made of the very same kind of Entity. The book is
distinguished by where it ends, and the current state by where the last complete
row ends.

### 8.1 The restart theorem

Starting with two Entities, we can prepare a computer with a single fixed book
such that for every partial recursive function there is a program which, on
input $n$, stops with $m$ exactly when the function has value $m$ at $n$.

After any finite number of pulses we may replace the Observer and rename every
Entity while preserving the comparison answers. The set of eventual answers
stays the same. This includes the case where the set is empty.

When the function is undefined we can carry out any prescribed finite number of
pulses. We never have to complete an infinite construction. Every pulse uses one
fresh Entity. With room for only a hundred more Entities we can carry out at
most a hundred more pulses. This bound counts additions by this computer. It
puts no such limit on how often another computer could change a point.

## 9. Who Does the Computing?

If everybody goes home, what happens to the line?

As far as the axioms are concerned, it stays just as we left it. Someone still
has to make decisions. What we've established is that a new Observer can make
the next decision by examining what exists. Even the information that
distinguished the B page of one program from the B page of another is there to
be found.

We can take every finger off the line.

The [mathematical formalization](formalized.md) gives the proofs. The
[Lean development](lean/README.md) includes the reader that selects the two
individuals for the next placement.
