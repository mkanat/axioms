# Computation on a Line

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

How much of a computer can we build on the first straight line in
[Space From Reason Alone](../space/space_from_reason_alone.md)?

We start with two individual Entities. We give the Observer a finite set of
instructions for making decisions about Similarity. We show how to write a
letter by creating at most two more Entities, how to read it, and how to get
back the entire message that was there before we wrote the letter.

With four places to point on the same line, we can run one fixed set of
instructions that takes a description of a program and its input and carries out
any partial recursive computation. Every point used for memory actually exists.
Every step finishes. Whether the program ever asks us to stop is a different
question.

## 1. Where Did We Get a Computer?

There's a funny thing about the way we built a ruler.

Suppose I ask you to put a point halfway between A and B. You look through the
points you've already made. If you find one in exactly the right place, you tell
me which one it is. If you don't, you create one.

You just looked something up, made a decision based on what you found, and
possibly added something to your memory. And you did all of that in order to
draw _one point_.

In fact, when we wrote down the
[formal proof of how to do that](../space/lean/ReasonSpace/ReasonSpace/FiniteSearch.lean),
we ended up with instructions that could be carried out by a computer.

Well, how much of the computer itself did we already have?

Let's try a very small problem. I want to write **BAD**. Then I want to change
it to **DAD**. And I'd like to keep the original word, too.

All the space I'm going to give you is one straight line.

## 2. What Can We Do?

We have the Observer from
[the space paper](../space/space_from_reason_alone.md). It can create distinct
Entities. It can tell whether two names refer to the same Entity. Given three
distinct Entities, it can ask which of two the third is more similar to, with
the possibility that it's equally similar to both.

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

I also have to tell you what I mean by giving the Observer instructions. Suppose
I say, "If you get a tie, stop. Otherwise, do that again." I'm counting on the
Observer to follow that rule, to know which instruction it's on, and to keep
track of a fixed number of points I ask it to point to. I'll call each of those
places to point a **register**.

You can think of a register as a finger. I can ask you to put two fingers on the
same point. I can ask you to move one finger and leave the other where it is.
The points themselves never have to move.

We have to be quite careful here. If I say, "Remember everything I've told you
so far," I've handed you a computer's memory for free. We'll specify what the
Observer has to keep track of, and build the rest.

## 3. Writing One Letter

Start with two distinct points A and B. Extend the line from A through B to C.
Do it once more from B through C to D. Finally, put E halfway between A and B.

We now have five individual Entities. A, B, C and D will also be the four
letters we can write. Point a register at E. That means we haven't written
anything yet.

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
point the register points to. Can you tell which letter I wrote last?

If I'm pointing to E, there's nothing to read. Otherwise, ask the point I'm
pointing to two questions.

- Are you more similar to A or B?
- If you chose A, are you more similar to A or E? If you chose B, are you more
  similar to E or B?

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
quarters, including E. Neither of our two questions will ever give us a tie.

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

Try that again, with one little change. Just before the pop, point a second
register at the point for BAD. Finish the last two rows with the first register.
Now one register points to DAD and the other still points to BAD. Pop both of
them. Where are they?

On the _same individual Entity_ for AD.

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

## 6. Getting It to Do Something

Here's a little program. Give me two stacks. Put a word on the first and leave
the second empty.

1. If the first stack is empty, stop.
2. Pop the first stack and push the letter you got onto the second.
3. Go back to instruction 1.

Try it on BAD.

| First stack | Second stack |
| ----------- | ------------ |
| BAD         | Empty        |
| AD          | B            |
| D           | AB           |
| Empty       | DAB          |

We reversed a word. The instructions are exactly the same however long the word
is. We had to remember at most one letter while transferring it, and which
instruction to do next. We didn't even have to know how long the word was.

What if we make a mistake and go back to instruction 1 without ever removing
anything from the first stack? With a nonempty first stack, we'll keep doing
that forever.

Didn't
[Appendix A.14](../space/space_from_reason_alone.md#a14-how-many-of-these-questions-did-we-have-to-ask)
say a construction always has to finish?

Yes. Suppose I ask you to carry out the next instruction. You can finish that
construction. Suppose I ask you to carry out the next hundred instructions,
stopping early if the program stops. You can finish that construction, too. If I
ask you to give me the result when the mistaken program stops, I've asked for
something you can never give me.

We have to keep that distinction even for a perfectly good program. Imagine a
clock that stopped after it had told you the time once.

## 7. One Set of Instructions for All Programs

By now we can make up any number of programs. But there's a very big difference
between my giving you a new set of instructions every time I want a different
job done, and my handing you a different _word_.

Suppose I write down instructions for reversing a word in an agreed-upon
language. I can write those instructions as a word, too. Could I put both the
instructions and the word BAD on the line, and have the Observer figure out what
to do with them?

That's the idea behind a
[universal machine](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf).
We want one fixed set of instructions that knows how to read a description of
another program and carry it out.

We can use an existing proof. The
[mathlib computer](https://github.com/leanprover-community/mathlib4/blob/v4.36.0/Mathlib/Computability/TuringMachine/ToPartrec.lean)
in our [mathematical formalization](formalized.md) has four stacks. Each stack
has exactly four possible letters. That's why I picked four letters back in
Section 3.

The proof lets us choose a job for that computer. We'll give it this one job
forever. Given two numbers, read the first as the description of a program and
run that program on the second number. There's a precise rule for numbering
programs, and mathlib proves that the job of interpreting those numbers is
itself one of the computations the computer can do.

Here's everything we have to imitate.

- Put a letter on a particular stack, look at its top, or take a letter off.
- Remember a letter or the fact that there wasn't one.
- Choose what to do based on that little bit of information.
- Go to a specified instruction, or stop.

The first item is what we just built. For the remaining items there's a finite
table of instructions. Each row says what to do for each possible answer. You
could print a separate copy of a row for each of the four letters and one more
for "no letter." Then remembering a letter just means knowing which row you're
on.

And what do our four letters mean to _this_ program? Two are punctuation. The
other two are the digits of a binary numeral. So we do encounter bits inside a
particular way of writing numbers. The instructions for putting a letter on the
line and reading it back work just as well for punctuation.

We point four registers at E. We load the program and the input onto the first
stack, as one message, by the method we used to write BAD. The other three
registers still point to E. Each time the computer we're imitating would change
a stack, we carry out the corresponding construction on the line. The next time
it would read that stack, we get exactly the letter it would have gotten. So it
chooses exactly the same next instruction.

How far does this argument go? Pick any finite number of instructions. We agree
at the start. If we agree before any one instruction, we agree after it. So we
agree all the way up to the number you picked. And if either computer stops at
any point along the way, the other stops there with the same answer.

**Theorem.** There is one finite table of instructions for the Observer such
that, for every partial recursive function of a natural number, we can supply a
program for it on the line. For every input on which the function has a value,
the machine stops with that value. On all other inputs it can keep taking steps
and never produces a finished answer.

The term _partial_ lets us say exactly what we mean about programs that don't
stop. The [Lean proof](lean/README.md) verifies this statement, including the
order in which we choose the table, the program, and the input.

## 8. What Did We Have to Assume?

Did we sneak in infinitely much information when we said a point could be
anywhere along a line?

Try telling the Observer to start with a point whose position contains the
answers to all the questions you'll ever ask. How would you tell it where to put
that point?

We started with just A and B. All the other points we need can be made by
extending a line and taking midpoints a finite number of times. Each has a
position we could write as a whole number divided by a power of two. Each
comparison we need could even be checked by arithmetic on finite integers. As we
keep writing, we may need larger integers.

We _do_ rely on the space paper's exact answers to Similarity questions. Some
distinctions get very small. Change a letter far down a stack and every letter
above it reduces the difference between the two drawings by a factor of four. We
haven't proved that an instrument of some fixed accuracy could read every word.

And who runs the computer? The Observer does. There is no axiom saying that when
three points are in a certain relationship, a fourth point mysteriously appears.
We gave the Observer a rule for what to do next. The rule stays the same. What
changes is which individual Entities the Observer has created and which ones
it's pointing to.

How much space did we end up using? We needed room to keep creating points, but
we never even had to extend the original ruler past D.
