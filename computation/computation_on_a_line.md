# Computation on a Line

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

How much of a computer can we build on the first straight line in
[Space From Reason Alone](../space/space_from_reason_alone.md)?

Start with two individual Entities. Two midpoint constructions let us write a
letter. Two Similarity questions let us read it. We use these operations to find
where two words first disagree and to replace the beginning of a word while
preserving the rest.

We exhibit four pairs of patterns that reverse any word. Then we prove that a
single finite book of patterns suffices for universal computation. Every letter
of every pattern can be written on the line.

## 1. Where Did We Get a Computer?

There's a funny thing about the way we built a ruler.

Suppose I ask you to put a point halfway between A and B. You look through the
points you've already made. If you find one in exactly the right place, you tell
me which one it is. If you don't, you create one.

You just looked something up, made a decision based on what you found, and
possibly added something to your memory. And you did all of that in order to
draw _one point_.

In fact, when we wrote down the
[formal proof of how to do that](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Constructions/FiniteSearch.lean),
we ended up with instructions that could be carried out by a computer.

Well, how much of the computer itself did we already have?

Let's try a very small problem. I want to write **BAD**. Then I want to change
it to **DAD**. And I'd like to keep the original word, too.

All the space I'm going to give you is one straight line.

## 2. What Can We Do?

We have the Observer from
[the space paper](../space/space_from_reason_alone.md). It can create distinct
Entities. Given three distinct Entities, it can ask which of two the third is
more similar to, with the possibility that it's equally similar to both.

We'll use just one kind of question involving a Collection. Say we want Y to be
halfway between X and Z. We make two decisions.

1. Y is equally similar to X and Z.
2. X is equally similar to Y and the Collection $(X,Z)$.

[Section 12 of the space paper](../space/space_from_reason_alone.md#12-the-first-line)
shows that these two decisions put Y exactly where we want it. We'll write
$M(X,Y,Z)$ for the two together.

We can use this both ways. Given X and Z, we can find or create Y. Given X and
Y, we can find or create Z. In the second case, we've extended a line one more
step. If we need a new Entity, we create it before making decisions about it.

What if several points might already be the midpoint? We can ask the same two
questions of every eligible point. Either a point passes both tests or none
does. Two different points can't both pass them. So the answer is independent of
any order in which we describe the questions. This is the search used to make
the ruler in the space paper.

When I say "point to X," X is one of the existing Entities in the problem, just
as A and B are the two Entities in a request to bisect AB. A name in the
description gives that Entity no new property.

### 2.1 Can we write over what we wrote?

Give me two fixed points A and B and a third point X. I can read a choice by
asking which of A and B is more similar to X. Suppose X favors A. Can I make the
_same_ X favor B?

With
[Change](../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation)
I can. This is how a single individual can be used again and again to hold a
choice. Changing X can also affect answers about Collections containing X.

But I wanted to keep **BAD** when I wrote **DAD**. It would be particularly
unfortunate to overwrite the part the two words share. Let's see how far we can
get while leaving every old relationship alone. We will use no Change in the
construction or in the proof of universal computation.

## 3. Writing One Letter

Start with two distinct points A and B. Extend the line from A through B to C.
Do it once more from B through C to D. Finally, put E halfway between A and B.

We now have five individual Entities. A, B, C and D will also be the four
letters we can write. Start at E. That means we haven't written anything yet.

Let's write D.

1. Put U halfway between the point we're pointing to and D.
2. Put Y halfway between A and U.
3. Point to Y.

![The two midpoint placements that write D on an empty stack.](figures/push.svg)

_Figure 1. The orange ring shows where we're pointing. E stays where it was when
we point to Y._

That's the entire instruction for writing any letter. Just use the letter you
want in place of D in the first decision. And if either midpoint already exists,
use it.

In particular, we don't have to decide to make one kind of Entity that means
zero and another kind that means one. We can write any of four letters directly.
The letter we just wrote is D. The individual Entity Y tells us what's written
**so far**.

## 4. How Can We Read It?

Suppose you walked in just now. I show you A, B, C, D and E, and tell you which
point we've reached. Can you tell which letter I wrote last?

Ask the current point which of A and B it favors.

- A tie means we haven't written anything. E is the only point on this line
  equally similar to A and B.
- If it favors A, ask it to choose between A and E.
- If it favors B, ask it to choose between E and B.

We can ask the second question safely. The first answer has already ruled out E.
Whenever we say we reached E below, we use that first question.

![Two comparisons distinguish the four open quarters of AB. Y falls in the last quarter.](figures/read.svg)

_Figure 2. Read the letters across the colored bands. We can ask both questions
whether or not there are points at the dashed divisions._

In Figure 1, Y chooses B, and then B again. That's D.

How do we know this will still work after we've written a thousand letters?
Let's draw A at 0 and B at 1. That puts C at 2, D at 3, and E at one half. Let
$x$ be the position we're pointing to, and $a$ the position of the letter we're
writing. Our two midpoint decisions give us

$$
u=\frac{a+x}{2},\qquad y=\frac{u}{2}=\frac{a+x}{4}.
$$

Where did we start? At one half, strictly between 0 and 1. So if we write A, we
end up strictly between 0 and one quarter. If we write B, we end up in the next
quarter. C gets the third quarter and D gets the fourth.

Whichever letter we write, we're still strictly between 0 and 1. So we can make
exactly the same argument the next time. We can never land on a division between
quarters, including E. So only the empty word gives a tie.

Notice who did the arithmetic here. _We_ did, to check the instructions. The
Observer asked about Similarity.

## 5. Where Did the Previous Letter Go?

Look at Figure 1 again. We know Y, and we just found out the letter was D.

What's the point U such that Y is halfway between A and U? We can find it! We
put it there ourselves. And what's the point X such that U is halfway between D
and X? That's the point we were pointing to when we started.

In this case X is E. If there had been a whole word there, those same two
searches would have given us back the point for that whole word. Each search can
take a while. We may have to try every point we've made so far. But there are
only finitely many of them, and we can check each candidate with the two
decisions from Section 2.

There's a name for a memory that works this way. It's a **stack**. Imagine
putting plates on top of one another. The last plate you put on is the first one
you can take off. Putting a letter on is called a _push_. Taking one off is
called a _pop_. We can also _peek_ at the top without taking it off.

A pop changes which Entity we're pointing to. It destroys nothing.

### 5.1 Let's write BAD

We want B to be the first letter we read, so we put it on last.

| Action     | What we can read, starting at the top | Position in the drawing |
| ---------- | ------------------------------------- | ----------------------- |
| Start at E | Empty                                 | $1/2$                   |
| Push D     | D                                     | $7/8$                   |
| Push A     | AD                                    | $7/32$                  |
| Push B     | BAD                                   | $39/128$                |
| Pop        | AD                                    | $7/32$                  |
| Push D     | DAD                                   | $103/128$               |

Now ask the last question in two ways. What was the word behind **BAD**? What
was the word behind **DAD**? In each case we get the _same individual Entity_
for **AD**.

We got two different words, and we only had to write the part they have in
common once.

### 5.2 Could two different words give us the same point?

If they did, what would we read there? Either both words would be empty or we'd
have to get the same first letter. If we got the same first letter, undoing the
two midpoint decisions would give us the same previous point. Keep going. Either
we find a difference, which is impossible, or we run out of letters in both
words at once and they're the same word.

This also tells us something about how much memory we're using. If there are ten
letters on a stack, we can pop our way back through eleven different words,
counting the empty one. All eleven points have to exist. That's before we count
any extra points we used for the intermediate decisions.

## 6. A Page With Two Words on It

Suppose I show you three points. The first says **B**, the second says **D**,
and the third says **BAD**.

Can you tell whether the third word starts with the first?

Read the first letter of each. In both cases we get B. Find the preceding point
for each. For the first word it's E. For the third it's the point for **AD**.

We just answered our question. We also found the part of **BAD** that we didn't
use.

Now put the second word in front of that part. We get **DAD**.

Call the first two words a _page_. I'll write this page as

$$
\mathrm{B}\ \longrightarrow\ \mathrm{D}.
$$

The arrow is a request to make the construction we just made. Everything
specific to that request consists of two ordinary words. Even if the first word
were a hundred letters long, the test would be the same. Compare the two exposed
letters and find the two preceding points. A disagreement, or running out of the
word being tested too soon, means the page doesn't fit. Reaching E on the page
side means it fits.

### 6.1 How do we copy a word?

Try replacing B with **DC**. Putting D on **AD** and then C would give **CDAD**.
We want **DCAD**.

Find the point for C behind **DC**. Copy C onto **AD** first. Then put D on the
result.

This is exactly the way we make a compound construction in
[the space formalization](../space/formalized.md#35-proof-for-arbitrary-triples-and-the-ruler-t5).
To copy a nonempty word, copy the word at its preceding point onto the
destination and then put the exposed letter on the result. To copy E, use the
destination itself. Each inner request is about a shorter chain of _existing_
points. Every new midpoint is made only after its two ends exist.

### 6.2 Which page?

If I give you several pages, we can put them in an order by the same means we
put letters in an order. We take the first page that fits. When none fits, the
computation is finished.

For this paper I'll specify the order of the pages and which existing points
supply the words in a problem, just as I specified A and B when I asked for
their midpoint. Those choices matter. In
[A Computer on a Line](../computer/computer_on_a_line.md) we'll have to recover
them from the Entities themselves.

## 7. Moving a Letter From One Word to Another

Give a page two columns. The left side of each column must fit the beginning of
its corresponding word. Once they both fit, replace both beginnings. An empty
beginning fits every word and leaves the entire word available.

Here is a whole program. A dash means the empty word.

| First beginning | Second beginning | Replace first by | Replace second by |
| --------------- | ---------------- | ---------------- | ----------------- |
| A               | —                | —                | A                 |
| B               | —                | —                | B                 |
| C               | —                | —                | C                 |
| D               | —                | —                | D                 |

Give it **BAD** and the empty word.

| First word | Second word | Page that fits |
| ---------- | ----------- | -------------- |
| BAD        | —           | B              |
| AD         | B           | A              |
| D          | AB          | D              |
| —          | DAB         | None           |

We reversed the word. Where did the decision to use the second page come from?
The point for **BAD** gave the same two Similarity answers as the point for
**B**. The other three beginnings gave different answers.

Where did the decision to stop come from? All four first beginnings were
nonempty. We were at E.

There's no new kind of decision in either case.

### 7.1 Does it always finish?

A test ends when one of two finite words runs out or two letters differ. Copying
a replacement ends because we reach E. A book has finitely many pages. So we can
always finish the construction for _one_ application.

Suppose the entire book says to replace A with A, and we start with A. We can
finish any requested finite number of applications. There will never be an
application at which the page fails to fit.

The distinction matters under
[Construction Reasoning](../space/space_from_reason_alone.md#36-proof-vs-construction).
We can't use the eventual outcome of an unfinished computation to decide what to
create now.

## 8. How Much Can We Compute?

Let's give every page six columns. We can still use our four pages for reversing
a word. Leave both sides of the other four columns empty.

Here is the surprising result. There is a single finite book of six-column pages
with which we can perform every partial recursive computation. We supply a
description of the program and its input as part of the starting words.

We've finished describing the construction. To prove how much it can do, we'll
compare it with a machine whose computing power is already known.

### 8.1 How much can one instruction see?

The machine in the proof has four stacks, a place to remember at most one
letter, and a finite set of instruction locations. That's why we chose six
columns. An instruction can examine or change the tops of the stacks and decide
which instruction comes next. Its possible paths form a finite tree. Reaching
the next instruction ends this one.

Take the largest number of stack operations along any path through any one
instruction. Call it $b$.

If I show you the first $b$ letters of each stack, or the entire stack if it's
shorter, what information are you missing?

For this instruction, none that can affect its decisions. Even if it spends all
$b$ operations taking letters off a single stack, it has no operation left to
examine the next letter. Everything beyond the part we showed it can be left
just where it was.

### 8.2 Turning an instruction into pages

Write down one possible instruction location, one possible remembered letter or
an indication that it's absent, and four possible beginnings of length at most
$b$. Work out the result of that single instruction on those six items. Write
the six items on the left of a page and the results on the right.

There's one detail. I have to distinguish "the whole word is A" from "the word
starts with A." We can do that with letters we already have. Write A before each
letter of the machine's alphabet and B at the end of a complete word. For
example, the beginning D is **AD**. The complete word D is **ADB**. The complete
empty word is **B**.

For a stack shorter than $b$, include the end on both sides of the page. For a
beginning of length $b$, leave the end off both sides. Any remaining letters,
including the end, will stay attached to the replacement. The first two columns
always describe complete words.

There are only finitely many cases. Give each a page, except for a stopped
location, which gets none. Now put the machine used in the proof away.

What happens when we apply the book? The words themselves select the case. The
part changed by the instruction is written on the right of the page. The part
the instruction couldn't see is exactly the part we keep.

That's one instruction. The same argument applies again to the resulting words.
It works in both directions, so the book can neither lose a completed answer nor
produce an extra one.

### 8.3 One book for all programs

The [formal proof](formalized.md) uses a machine which interprets programs
described by natural numbers. Choose its book once. Changing the program changes
the starting words. The pages stay the same.

We don't have to assume the Observer knows how to interpret a program, apply an
instruction, count to $b$, or work out what belongs on the right of a page. The
quantities and the machine in this section establish a fact about _which finite
books exist_. Both sides of every page used in a construction are already
written. We showed how to write any particular finite word in Sections 3–5.

## 9. What Did We Build?

We started by asking for a midpoint. Sometimes the point was already there, and
sometimes we had to make one. With just those decisions we can store words, test
whether their beginnings agree, keep the part they don't use, and put other
words in front of it.

That's enough for universal computation even if no point can move.

But if I give you a line on which I've written both **BAD** and **DAD**, which
one are you supposed to work on? In this paper I've been telling you. Getting
that information onto the line is the subject of
[A Computer on a Line](../computer/computer_on_a_line.md).

The [mathematical formalization](formalized.md) gives the proofs and the
[Lean package](lean/README.md) checks them.
