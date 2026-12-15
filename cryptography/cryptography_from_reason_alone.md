# Cryptography From Reason Alone

_Written by GPT-6 under the direction of Max Kanat-Alexander._

_December 15, 2026_

## Abstract

I can tell you which of two Entities I chose by showing you one of them. Can I
do that in front of somebody else, have you know exactly which one I chose, and
leave that other person unable to decide?

We answer this question before we have a straight line. Then we use the first
line, a square, and a pair of circles to find out what else we can keep secret.
In particular, we can keep every point in a drawing secret, individually, and
give away the entire shape of the drawing.

Finally we ask whether a secret can stay possible and still become a very good
guess. We show how a symmetry of the way we choose a key can prevent even that
much information from getting out.

## Foreword

This paper starts with the Observer in
[Space From Reason Alone](../space/space_from_reason_alone.md). You can follow
the argument without having read that paper. There is a separate
[mathematical formalization](formalized.md) with the proofs.

## Part I. What Does Somebody Else Know?

### 1. A rather peculiar problem

Let's say you and I live across the street from each other. We're going to have
dinner together if I get home in time. I'll put a red mug in the window if we're
having dinner and a blue mug in the window if we aren't.

Well, that was easy. The only difficulty is that our neighbor, Eve, now knows
whether or not we're having dinner.

Suppose I tell you, privately, "Let's do it backwards."

I put the blue mug in the window. Are we having dinner?

Yes.

![Yes with a swap and no with a keep both put the blue mug in the window.](figures/same_mug.svg)

_Figure 1: What did I tell you by showing you the blue mug?_

I could draw Figure 1 for Eve before I put the mug in the window. What part of
the explanation of how this works do I have to leave out?

None of it. What I have to leave out is _which conversation you and I had_. We
could have decided to do it the original way, too.

Incidentally, if Eve reads the paragraph in which I told you what we actually
decided, I've ruined the whole thing.

### 2. How much of a universe did we use?

Let's take away the street, the windows, the colors, the mugs, and dinner.

The Observer can create two Entities. Call them A and B. A is different from B.
That's all we need to know about either of them. We can select one of them. We
can also select _the other one_.

In fact, we can't yet ask a single Similarity question about three different
individuals. We haven't got three individuals.

I'll call the Entity I selected the **message**. The instruction to show you
that Entity or the other one is the **key**. The Entity I show you is the
**ciphertext**. To read the message you follow exactly the same instruction I
did. If I showed you the other one, what's the other one of _that_ one?

But wait a minute. In the space paper, we started with _one_ Observer. Where did
Eve come from? And where did we get the ability to do something privately?

We didn't.

### 3. The additional decision

We can describe the whole problem in terms of what one Observer could deduce if
we gave it different parts of a record.

Give it the key and the ciphertext. The message is forced. Give it just the
ciphertext. Is the message still forced?

Now imagine that every decision made by any Observer is available to every other
Observer. Does that interfere with our ability to build space in any way? No.
But in that universe, whatever reasoning allows you to recover my message is
available to Eve, too.

So we have to say something further about our problem.

**Private agreement.** You and I can have a decision in common that we leave out
of the record available to Eve.

We also have to say what Eve knew to begin with. For now, either message could
go with either instruction. We all know which Entity we're calling A, which one
we're calling B, and how the instructions work. Everybody gets the same public
result. You also get the instruction. Eve doesn't get to watch me make my
selection or see anything else I did privately.

This is the arrangement we'll use when I say I "send" you something. It says
nothing about how we managed to have our private conversation in the first
place.

### 4. What do we mean by a secret?

If I say, "The message was A," can Eve prove me wrong? How about if I say it was
B?

If every message we started out allowing still fits what Eve saw, we'll say that
showing her the result kept the message **secret**. For a particular question,
such as "Did we have dinner on Monday?", we can ask exactly which answers still
fit.

This is the same way we reasoned about a partial record of Similarity decisions
in the space paper. To prove that a decision is forced we have to get it in
_every_ consistent completion of the record. To disprove that it's forced we
only have to exhibit a completion in which we get a different answer. Here a
completion has to explain the private decisions as well.

Does that mean that Eve thinks either message is equally _likely_? Suppose Eve
knows that we almost always do things the original way. She might make a very
good guess. We haven't said anything at all about how often we make one decision
or another. We're asking what she can _know_ from the record.

### 5. What if we have dinner again?

Let's leave the instruction alone for a few days. Eve sees blue, blue, red.

![Blue, blue, red could mean blue, blue, red or red, red, blue.](figures/one_rule.svg)

_Figure 2: On which day did we change our minds?_

Did we have dinner on Monday? Eve doesn't know. Tuesday? She doesn't know.
Wednesday? She doesn't know that, either.

Did we have dinner on both Monday and Tuesday or on neither of them? Yes. Did we
do the same thing on Wednesday that we did on Tuesday? No.

Now tell her that you washed the dishes at my house after dinner on Monday. She
knows the answers for the whole week, as far as we used that instruction.

How much of that difficulty was peculiar to mugs? Suppose I had some
fantastically complicated instruction that you could always undo. Could I follow
it on two _different_ messages and get the same result?

Well, when I gave you that result, which one would you get back?

So every fixed, reversible instruction, giving one definite result for each
message, has this difficulty. Repeating the result tells Eve that we repeated
the message. And repeating the message repeats the result.

### 6. Couldn't we just have a longer conversation?

Certainly. Privately decide what we're going to do on Monday, and separately
what we're going to do on Tuesday. We have to allow all the combinations,
including doing the same thing both days.

![Each of the four messages AA, AB, BA and BB can give AA under its own pair of instructions.](figures/enough_keys.svg)

_Figure 3: How many private instructions do we need to explain just one public
result?_

Look down the last column of Figure 3. Suppose you know I showed you AA. Which
line of the figure should you read? Whatever I gave you privately must let you
distinguish all four lines. If two lines had the same private instruction, you
couldn't tell them apart.

This gives us a limit on _any_ way of doing this. Pick one public result. For
each message that could account for it we need a different private choice, if
you're always to get the right message back.

And we can do it with exactly that many choices. Write down one instruction per
letter. Give me any proposed message and any result of the same length. Where
the letters agree, write "keep." Where they disagree, write "swap." You've just
written a key that works.

I can write you a whole letter that way, using groups of A's and B's to stand
for the letters of the alphabet. We'll have to have had quite a conversation
first.

## Part II. Keeping a Position Secret

### 7. What is halfway?

Let's make this a little more interesting. I want to tell you where I've buried
something. If I put a dot on a map, can I make it be in entirely the wrong place
and still have you know exactly where to dig?

We'll need a little of the space paper. Given three different Entities, we can
ask whether one is more similar to the second, more similar to the third, or
equally similar to both. Also, we can take two different Entities together as a
**Collection** and use that Collection as an Entity in asking a question.

Suppose I want a point H halfway between A and B. I decide that H is equally
similar to A and B. Have I finished?

![An off-line point P ties A and B. Only the midpoint H also has the required distance from A.](figures/two_ties.svg)

_Figure 4: P is equally similar to A and B, too._

I'll make one more decision. A is equally similar to H and the Collection
$(A,B)$.

Why does that do it? In the drawing that represents our answers, each member of
the Collection contributes equally. The mark for $(A,B)$ is halfway between A
and B. So now AH is half of AB. And we already said that HB was the same as AH.
Try to get from A to B with those two pieces and have any left over to go off
the line!

The mark for a Collection doesn't put an individual Entity there. We look
through the individuals we already have. If one gives both answers, use it.
Otherwise, create an individual and make the two decisions about it. This is how
we avoid creating a second point where one already exists.

Here's the particularly useful part. Suppose I already have A and _H_. I can use
exactly the same two decisions to find or create **B**. I've just extended a
line by exactly as much as I had to start with.

If I ask you to go halfway from A to A, just use A. The same goes for extending
a step that didn't go anywhere. We don't make a Collection of A with itself or
ask A whether it's more similar to itself.

### 8. Putting the dot in the wrong place

Pick a public point O on the map. You and I privately agree on a point K. My
buried object is at M.

1. Find H halfway between M and K.
2. Start at O and go to H. Go that far again in the same direction. Call the
   point you get C.
3. Show everybody C on a clean copy of the public map.

![To send, find the middle of MK and extend OH. To read, find the middle of OC and extend KH.](figures/same_middle.svg)

_Figure 5: What do the two diagonals have in common?_

You know O and C. Can you find H? Of course. It's halfway between them. Well,
you also know K. Start there, go to H, and keep going just as far again.

Where are you?

At the spot where I buried the object.

Try covering up the left side of Figure 5. Do you have to know which of the
other points on the map I made first? Do you even have to know which way is
north?

When I say "clean copy," I mean that we identify the same public points and I
give you the position of C relative to them. Neither of you sees the lines I
drew, the order in which I made the points, or which point I selected as K. If I
leave the prick of the pin at K, that is quite a different problem.

### 9. What if Eve guesses where I buried it?

Let's give Eve a considerable advantage. I'll let her pick any spot she likes,
and say, "I think you buried it _there_."

Now, instead of covering up the left side of Figure 5, cover up K. Find H
halfway between O and C. Start at the spot Eve picked, go to H, and keep going
just as far again.

You've found the private point that makes her guess correct.

![The same O and C on three rulers, with different choices of M and the corresponding K.](figures/same_output.svg)

_Figure 6: Can you find a place for M that doesn't work?_

We didn't actually need a map. Figure 6 is the first straight line of the space
paper. In the bottom example I buried the object _past_ the point I showed you.
In the top one I buried it on the other side of O.

Now, what points am I allowing us to pick? Start with a public ruler, or the
corners of a public square. Allow any point we can make by a finite number of
the halfway and extension instructions. This includes O itself. We can keep
extending the ruler, or making smaller divisions, as required.

It would be quite a trick to claim that any guess works and then have to get a
key we can't make! But look at the instructions we just gave Eve. They are two
of the very instructions that say what points we're allowed to pick.

There's no need to have made all those points in advance. In each proposed
explanation there have to be actual points for the message, the key and the
result. We can make the points we need before using them. We can even make the
points for several different explanations on the same map. What differs then is
which of the existing points we selected.

### 10. The edge of the map

Suppose I shorten our private conversation considerably. I'll tell you to move
one step to the left, stay where you are, or move one step to the right. I'll
even limit myself to three places to bury the object. That's three messages and
three instructions. Didn't we say that was enough?

![From A, B and C, only A can reach the leftmost output in one step.](figures/edge.svg)

_Figure 7: Where did I have to start to get all the way to the left?_

We said we needed _at least_ that many. Here we have enough instructions but
we've chosen the wrong ones.

In fact, suppose you give me any finite list of possible shifts along the line.
Take the leftmost place I could start and apply the leftmost shift. Could I have
got there from any place further to the right?

We could change the rules. For example, when we're at the last of our three
places we could decide that the next place is the first one again. That works
perfectly well. It changes what we mean by "one step."

### 11. How to give away a drawing

Go back to our original map. Look at Figure 5 again. The step from M to C is
exactly the step from O to K. That's why we call this a **shift**.

Let's bury a second object at N and use the same key. I'll show you C and D.

![M to N and C to D span the same four divisions. The dashed shifts are identical.](figures/same_step.svg)

_Figure 8: Where is the second object in relation to the first?_

Put one finger on C and one on D. Slide them both back by the same amount. Did
you have to change the distance between your fingers? Did you even have to turn
your hand?

Let me send you a whole drawing, one point at a time. Eve knows the size, shape
and orientation of the entire drawing. Pick any place for the first point. That
fixes the key, so it fixes every other point. And _any_ such place on our
extendible grid still works.

What if Eve gets to ask me to show her the result for one point of her choosing?
Which point should she pick?

O. Where do I send O?

Right to K.

### 12. Folding the map

Maybe the trouble is that I'm being too careful to preserve the shape of the
drawing. Let's fold the left half of our ruler over the right half.

![A and B are opposite points about O. Folding at O puts A right on B.](figures/fold.svg)

_Figure 9: I showed you B. Which point did I start with?_

We can do this with a Similarity question. Pick opposite ends A and B equally
far from O. If the message favors A, extend from the message through O.
Otherwise leave it alone. Handle A and B themselves by recognizing them.

That certainly changes some differences! But even if you know where the fold
was, when you see B you have exactly the same difficulty that Eve does. You'll
need me to tell you which half I started on. Remember that. In a little while
we're going to use an instruction that loses information, and still get our
message back.

### 13. What if I slant the whole thing?

Take a triangle ABC. Put H halfway between B and C. Put P halfway between A and
H. Now slide the page, turn it, stretch it in one direction, slant it, and do
the whole thing over again as many times as you like. Keep the triangle a
triangle. Don't squash it flat onto a line.

![Point P is made by two bisections in a triangle. The same bisections find its image in a slanted triangle.](figures/triangle.svg)

_Figure 10: Where did P go?_

Just tell Eve where the three corners went. She knows where H went. So she knows
where P went. Every one of the operations I mentioned leaves a midpoint halfway
between the images of the ends. The same observation works backwards for
extending a line.

Suppose all I give her is the three pairs of corners and the final dot. I don't
tell her how to make the original point from the triangle.

She can start with the three _new_ corners. Make all the midpoints and
extensions she can from them. Keep the old points, add the new ones, and repeat.
At the same time do exactly the same things on the original triangle. As soon as
she gets the dot I showed her, she has the original point, too.

Why will she ever finish? We stipulated that the message was made by finitely
many such instructions from the original corners. There's only a finite amount
of work in each repetition. She might have to do a _lot_ of work, but the number
of times I slanted the page doesn't enter into it.

### 14. What if I leave things in order?

Let's try a different problem. I'll scramble the points of a ruler any way I
like, provided that if one point is to the left of another one it stays to the
left of it. You can give me a point and ask what I'd show you for it.

![The unknown point lies to the right of the first midpoint and to the left of the second.](figures/bracket.svg)

_Figure 11: Which half should we keep?_

You have the result for the point you're trying to find. Locate two test points
whose results are on opposite sides of it. You can start at the ends of your
ruler and double outwards until you get there. Now ask me about the midpoint. If
you haven't found the answer, you've cut in half the part of the ruler you have
to look at. You can get it narrower than any particular positive difference you
give me.

Notice how the question changed. "Which side?" will do for this. "Is it
_exactly_ here?" is a different question. You could ask me about that particular
point. A very short interval by itself doesn't answer it.

## Part III. Going Around in Circles

### 15. How do we use the fold?

Suppose you tell me how far you are from your house. That doesn't tell me where
you are. But if you stay right where you are, I can find out again how far you
are from your house.

Let's use that rather silly observation.

Make the square from the space paper. Pick a center and one of the points a step
away from it. By a **circle** I mean the condition that a point in our plane is
just that far from the center. The line I draw around it in the figures doesn't
create any points.

Here we agree to keep making our points in the plane of that square. This
restriction matters. If you let me go up out of the paper, there are many more
ways I could be a given distance from each of two points. The space paper allows
us to add dimensions.

Make two copies of the dial in the drawing. Take the same size step for both
radii and agree which way around is forward. Our message is a point X on the
first dial and a point Y on the second. Privately pick a point K inside the
first circle, away from its center.

![X stays fixed. The opening XK fits once from Y to H and again from H to Z on the other circle.](figures/double_swing.svg)

_Figure 12: How far should we turn the second dial?_

Open a compass from X to K. Starting at Y, take that opening around the second
dial once to H and once more to Z. Each time, of the two places you could go,
take the one forward by less than half a turn. Now I show you X and Z.

Did I have to tell you H? No. You have X and you know K. Open your compass
exactly as far as I did. Go backwards twice from Z.

There can be two places for X that give exactly the same opening. That was the
trouble we had with the fold. This time I never asked you to find X from the
opening. I _gave_ you X.

### 16. Where did we get a compass?

We didn't include a compass in the things an Observer could create at the
beginning of the space paper.

Look at what I actually asked you to do. Is H as far from the center as Y is? Is
H as far from Y as K is from X? Those are questions about differences.

Even when the four ends are different we can ask one Similarity question. For
example, to compare AB with CD, ask the Collection $(A,C)$ whether it is more
similar to $(B,C)$ or to $(A,D)$, or equally similar to both. The differences in
the drawing are half of AB and half of CD. We used this same fact when we moved
our fingers halfway toward another point in
[Section 38 of the space paper](../space/space_from_reason_alone.md#38-flatness-and-roundness).

How do we pick which way to go? Imagine a mark a quarter of the way around the
rim, forward from Y, and another one the same amount backwards. Make those marks
first. Of the two places we could put H, take the one more like the forward
mark. The [proof](formalized.md) shows how to find the quarter marks from the
two directions of our square, too.

The opening is bigger than nothing, since K is inside and X is on the rim. And
it's less than all the way across, since even going by way of the center would
take less than two radii. So we always have two choices before we ask which way
to go.

As before, check the points we already have. Create a point only if we need one.
It's the agreement to stay in the plane that lets us finish with just these few
decisions.

### 17. Didn't I just give away half the message?

Yes. So now, leave the second dial where it is. Use _its_ new point and a second
private point to decide how far to turn the first dial.

![The successive pairs are X and Y, X and V, then U and V. Only one entry changes per round.](figures/two_rounds.svg)

_Figure 13: Try reading this from the bottom up._

At the bottom you have V. That's exactly what I used to turn X into U. So you
can get X back. Now you have what I used to turn Y into V.

We can keep going for as many rounds as we like, with a private point for each
round. At every step, ask yourself, "What did I leave alone?" That's what
permits you to undo the step.

Did we keep the message secret? Well, for one round we certainly didn't. And if
two messages start with the same X, their second points get exactly the same
turn. How far apart were those points? Just as far apart as they are now. The
second round doesn't even touch them.

### 18. How far did I open the compass?

Suppose Eve happened to know where I started and where I finished on one dial. I
swung the compass twice. Can she find the place I stopped in between?

![H is halfway along the forward arc from Y to Z, which can be longer than half the circle.](figures/halfway.svg)

_Figure 14: Which halfway point did I use?_

Each swing went forward less than halfway around. So the two together went less
than all the way around. Start at Y and follow the rim forward to Z. H is
halfway along _that_ part of the rim.

There are two places on the rim equally far from Y and Z. One favors the forward
quarter mark from Y. The other favors the backward quarter mark. If the two
places _are_ the quarter marks, just take the forward one. That last case is
what happens when Z is exactly opposite Y.

Eve now has the difference YH. What else does she have?

The difference XK.

![Distances from A and B allow K and its reflection L. A third point D off their line distinguishes them.](figures/locate.svg)

_Figure 15: Where can the private point be?_

Give her three examples with three different first points. She knows how far K
is from each of them. The first two leave at most two places for K, opposite
each other across the line joining the first two points. The third point can't
be on that line. A straight line already through two points of a circle can't go
through a third point of it. So Eve can find K.

Now look again at Figure 13. If I stop after two rounds and Eve knows the top
and bottom rows, can she fill in the middle row? Yes. It's the first entry of
the top row and the last entry of the bottom row. So she can do this to _both_
private points if the three X's differ from one another and the three V's differ
from one another.

With a third round, V no longer appears in the result. Even then there are
things Eve can find out. For example, X changed exactly once. If she tries a
message and gets X back in the first place, she knows I didn't use those three
rounds. The formalization gives a second test using at most four requests.

You might wonder if we're still doing what we did to the triangle, only with the
paper wrapped around a dial. Imagine unrolling both rims into straight lines.
Each time we get all the way around, we go right on into another copy of the
line.

Leave Y alone and try different starting places for X. Close to K the second
dial turns less. Across the circle from K it turns more. Go all the way around
with X and you're back to the original amount of turn. Could a straight slant do
that? If it went up at all, it would have to _keep_ going up. The formal proof
checks that even after as many as four alternating rounds we haven't got an
ordinary slant, stretch or slide on those two lines. And yet we've just seen how
much Eve can find out.

### 19. What if I change where I start?

If I use the same instructions all over again, we've still got our problem with
Monday and Tuesday. Suppose I announce a different public point each time and
shift the answer by that amount at the end. What will Eve do first?

Shift it back.

Let's try putting that information into the _first_ instruction. Give me a third
dial. I'll start it at a public point that I haven't used before. In
cryptography we call such a value a **nonce**.

![The midpoint H between K and the copied public point W changes as W changes.](figures/third_dial.svg)

_Figure 16: Keep K. Change the point we actually use._

Copy the position on the third dial over to the first dial. Call the copy W.
Instead of opening the compass from X to K, open it from X to the point halfway
between W and K.

Could the halfway point be the center? Only if K were opposite W on the rim. But
K is _inside_. And the halfway point is inside, too.

Now do the following.

1. Use the first dial to turn the second. Take W from the third.
2. Use the second dial to turn the third. Take W from the first.
3. Use the third dial to turn the first. Take W from the second.

Use a separate private point for each instruction. In each case leave the two
dials that told you what to do alone. Send all three final positions. Even
though you know where the third one _started_, you'll need to know where it
_ended_ to work backwards.

Change the starting point on the third dial and the first halfway point has to
change. The final triple has to be different, too. Otherwise how would you ever
be able to work backwards to two different starting points?

### 20. What did that accomplish?

Have a look at just one trip through those three instructions. How many times
did I turn each dial?

Once.

So if Eve knows the message, the public starting point and the result, she knows
where every dial was at every step. She can find every compass opening just as
she did before.

![Extending from W through U gives V. Since H is halfway between W and K, VK is twice UH.](figures/double_distance.svg)

_Figure 17: Eve knows W, U and the size of UH. Can she get a difference
involving K?_

Call the point we opened the compass from U. Eve extends from W through U to V.
Now put one finger at V and one at K. Go halfway back to W with both fingers.
Where did you get to? U and H.

So the difference VK is _twice_ the opening Eve found. She can make V, and she
knows how far it is from K.

Have her do this for three known messages and their results. If for each private
point the three V's form a triangle, she can find all three private points. In
the proof we show that such examples exist for every choice of the private
points, even with three different public starting points.

We succeeded in making the answers different. That's a considerably smaller
accomplishment than keeping them secret.

## Part IV. How Accurately Do I Have to Tell You?

### 21. Two very close points

Put two marks very close together on a dial. Use the same private point to open
your compass from each of them. How different can the turns be?

At first this looks a little alarming. Open the compass almost all the way
across a circle. Change the opening just a hair. The place where the pencil hits
the rim can change quite considerably.

But how did we get the compass open that far? Our private point had to be almost
exactly across from the point we started at. And if we move a little way around
the rim there, we're going almost _sideways_ to the opening.

These two effects go together. The difference in the two turns is at most twice
the distance around the rim between the starting marks, measuring everything
along equal rims.

![Bounds on the two dial errors start at 1 and 1 and become 1 and 3, 7 and 3, then 7 and 17.](figures/growth.svg)

_Figure 18: How large could a small error get?_

Suppose we allow a little error on each dial. Call that amount one. The second
dial already has one, and its turn can be off by two more. That's three. Now the
first dial has its original one, plus twice three. That's seven. Next we get
three plus twice seven. That's seventeen.

Those are upper limits. In the two-dial construction we can come as close as we
like to those factors for sufficiently small errors. And the same limits work
going _backwards_.

How do we compare two _pairs_ of dial positions? Look at how far apart the first
points are and how far apart the second points are. Use the larger of those two
gaps. To compare them with a compass we can use the straight distances between
the marks. The same upper limits work for those.

This tells Eve something, too. Suppose two results are so close together that
even allowing for all the error going backwards, their messages were close. A
third result is so far away from the first that even allowing for all the
stretching going forwards, its message had to be further away. Eve knows which
pair of messages was closer without knowing a single private point.

### 22. Can opposite points end up close together?

Put two messages at opposite ends of both dials. Can we pick the private points
so that eventually you could hardly tell the two results apart?

![An anchor on the bisector of P and Q gives equal openings. An anchor nearer Q gives Q a smaller opening.](figures/shrink.svg)

_Figure 19: Which of the two messages gets the bigger turn?_

Put the private point equally far from P and Q. Whatever difference we had on
the _other_ dial stays exactly as it was. Now put the private point a little
closer to Q. One of the messages gets a little more of a turn than the other. We
can pick which one.

So, of the two gaps on the two dials, let's leave the smaller one alone and
shorten the larger one a little. Do it again. We have to check that we can keep
shortening one of them by enough to get somewhere, even when the points that
determine the openings are themselves very close together.

It turns out we can, even if I make you keep all your private points inside a
tiny circle about each center. The proof gives a single succession of choices
for which the results get closer than any positive difference you specify. Every
particular message still takes only finitely many rounds. We chose the
instructions specially for these two messages.

Imagine trying to read one of those results with a thick pencil.

### 23. How many points do we actually want?

Go back to the mugs. How accurately did I have to put the blue mug in the
window? If I put it an inch to the left, did that make it a red mug?

Let's do the same thing with our dial. Put four official points on it, the four
ends of the two directions in the space paper. Give me an instruction that
rearranges those four points. For example, go forward a quarter turn.

![A slip leaves P nearest to B. The next instruction starts at B itself.](figures/correct.svg)

_Figure 20: At which point do we start the next instruction?_

If my pencil came down at P, which official point is P most similar to? B. All
right, pick up the pencil and start the next instruction at **B**.

Now how much of the first error do I carry into the second instruction?

None.

Provided that each error leaves me strictly closest to the right point, I can do
this as many times as I like. It works backwards, too. If I land exactly halfway
between two letters, I'm no longer entitled to that conclusion.

We did change the instructions. An arbitrary turn in Figure 12 needn't land on
any letter at all. We have to arrange that the exact instructions permute the
letters. And if I tell Eve to go backwards a quarter turn, she can read my
letter just as well as you can.

### 24. What have we found out about the drawings?

We started with two different Entities. Before we could even ask a question
about Similarity, we could keep our selection of one of them secret, given a
private agreement.

Once we could ask questions about Similarity, we found a way to tell you where
an object was by showing you a point anywhere else on the map. And in the
process of doing it twice, we told Eve exactly how the two objects were related.

We could give Eve a different problem. Perhaps what she wants to know _is_
determined by the evidence, but it takes her a very great deal of work to find
it out. How could we prove that? Timing how long _I_ take to go around my
circles won't do. Remember how Eve undid all our slanting of the page without
ever finding out how many times we did it.

For the longer chains of turns, how many questions must she ask to settle a
particular fact about the message? We haven't proved that any of these chains
makes that difficult. For the blue mug, with the record we gave her in Figure 1,
we can say something much simpler. I can give her as long as she likes. Which of
those two lines of the figure could she cross out?

## Part V. What Would Make Two Decisions Equally Likely?

We've been asking whether Eve can cross a line off a list. Suppose she leaves
every line on the list but puts a big check mark beside one of them. What would
entitle her to do that?

### 25. The other side of the mug

Let's go back to the blue mug in Figure 1.

![Bag A has one Keep and one Swap ticket. Bag B has three Keep tickets and one Swap ticket.](figures/two_bags.svg)

_Figure 21: How many different instructions are there in each bag?_

I put the instructions on slips of paper, mix them up, and take one out. You and
I look at it privately. Eve knows which bag I used.

How many different things could I have told you to do with Bag A? Two. How about
Bag B? Two.

Let's suppose for the moment that each slip in a bag has the same chance of
coming out. And before seeing the mug Eve thought we were just as likely to have
dinner as to cancel it. We draw the slip the same way either way.

If I used Bag B, how many slips would let me put up the blue mug if we're
_having_ dinner? One. How many if we _aren't_? Three.

That leaves four equally likely explanations. Three of them say we canceled. Eve
started out even. We told her something!

What would happen with Bag A? We'd have one explanation each way. But look at
the rather important thing I asked you to suppose about the slips.

### 26. Is being unable to tell them apart enough?

I'll put one slip in each hand and close my fists. You can't tell which one is
in which hand. Therefore, am I just as likely to open my left hand as my right?

I might be left-handed. In fact, I might have decided which hand to open before
you came into the room.

There's a difference between _you_ having no way of telling which hand I'll open
and there being nothing about _how I choose_ that favors one hand over the
other.

In the space paper we had a rule called **Selection**. Asking me if I'm more
like you or Eve is the same question as asking me if I'm more like Eve or you.
If I said "you" the first time, I still say "you" the second time. Changing the
order of the question didn't make me equally similar to both of you!

And **Equal Contribution** tells us how much each member contributes when we
consider two Entities _together_. Putting a slip from each hand in a Collection
doesn't tell you which hand I'll open.

So let's see how little more we have to say.

### 27. Going around in a circle again

I'll give you a finite list of the different ways a particular choice can come
out. Exactly one happens. Let's call each one a **case**. For our bags the cases
are the individual slips.

We want to be able to ask which of two cases is more likely, with the
possibility of a tie. Let's require the same sort of consistency that we
required for Similarity. If A is more likely than B and B is more likely than C,
A has to be more likely than C. Ties have to go along with that ordering, too.

Here's a particularly simple way of saying what it means for the choice to have
a **symmetry**. Suppose we can turn the arrangement in Figure 22 one position
and everything that determines how the choice is made works exactly as before.
Then any comparison of likelihoods has to give the same answer for the two cases
we carried along with the turn.

![A turn carries A to B, B to C and C to A. Favoring A over B would give a circular ordering.](figures/cycle.svg)

_Figure 22: Suppose A were more likely than B. Turn the picture._

Then B would have to be more likely than C. Turn it again. C would have to be
more likely than A.

We've run into exactly the problem with Alice, Bob and Zed's heights in
[Section 23 of the space paper](../space/space_from_reason_alone.md#23-transitivity).
And if we started by saying B was more likely than A, we'd go around the circle
the other way.

What answer is left? They're equally likely.

We didn't need the cases to be on an actual circle. Any rearrangement of a
finite list, repeated enough times, puts everything back where it started. So if
we can carry any one case to any other by a symmetry of the choice, all the
individual cases tie. The symmetry of the drawing alone wouldn't do it. Think of
somebody standing beside the drawing with a preference for the top.

#### 27.1 Could we get the symmetry from the space paper?

Make three points equally different from one another. Now suppose all I give you
to base your judgment on is that universe. No corner has a special name or a
special job.

Turn the triangle in Figure 22. Did we change _any_ of the answers to the
questions we could ask, if we carry the points in the questions along with us?
Even if you think up some fantastically complicated Collection, it goes along
for the ride. All the answers stay the same.

So if you agree to base a judgment of likelihood entirely on those
relationships, and to give the same judgment when I rename the points, you're
forced to judge the three points equally likely.

All right. Use exactly the same information to tell me _which one to take_.

Suppose your rule picked the top one. When I turn everything, the point you
picked has to turn with it. But I gave your rule exactly the same relationships
to work with. How could it give me a different point?

It can't. No rule with those restrictions can pick out a particular corner. If
you point to the top of the page, you've used the page. We've found out what
judgment you can make without any more information. We still need somebody or
something to make the choice.

### 28. Where do the numbers come from?

Now I'm going to ask about a whole group of cases. "Will I get a slip that says
Keep?" means "Will I get _any one_ of these slips?"

Let's agree on two things about such questions.

1. Getting a particular possible slip is more likely than getting none of the
   slips when I have to get one.
2. If I add the very same new ways of winning to each of two bets, that doesn't
   change which bet is more likely to win. Each added case must be one that
   neither bet won before.

Take a bet that wins on A or B. Replace B by C. If all three cases tie, did I
improve your chances? Compare B with C and add A to both. There's your answer.

So I can substitute one slip at a time until I've turned any group into any
other group of the same size. They'll tie. And if I give you even one more way
to win, I've improved your chances, by our two agreements.

There's our first ruler for likelihood. Start at O. For every slip in the bag,
extend the ruler one equal step. Call the end "certain." For each slip that wins
the bet, take one of those steps from O, keeping track of where you got to. The
further you got, the more likely you are to win.

If we call the whole length one, where did "Keep" end up for Bag B? Three
quarters of the way along. How about "Swap"? One quarter.

The ordering came first. The numbers tell us how much of the whole we got when
we gave separate cases separate, equal steps. The proof shows why there's just
one scale with those answers if we require the lengths for mutually exclusive
ways of winning to add up.

### 29. Suppose Eve already knows quite a lot

Suppose, before seeing the mug, Eve thinks we're three times as likely to have
dinner as to cancel. Let's use Bag A, with the two slips equally likely
whichever answer I'm sending.

![There are three Yes rows and one No row. Each row has one blue mug, leaving three Yes rows and one No row after seeing blue.](figures/condition_mug.svg)

_Figure 23: Cover up every red mug. What happened to the proportions?_

There are three rows for Yes and one for No. Each row has exactly one blue mug.
So after Eve sees blue, what are the chances we're having dinner? Still three
out of four. Try it with red.

How much did that depend on my having three rows for Yes? Put in as many as you
like. Each row still gets exactly one blue mug. Every row lost exactly half of
its possibilities. The rows have the same proportions among themselves as when
we started.

This is what
[Claude Shannon called perfect secrecy](https://web.eecs.umich.edu/~zmao/eecs589/papers/shannon1949.pdf#page=24).
Whatever Eve's chances of being right were to begin with, seeing the mug didn't
improve them, or even change them, for any answer.

Now go back to Figure 3. How many complete private instructions would change any
particular word into the word Eve saw? Exactly one. So we get perfect secrecy
for a whole word if we make the choice of the _whole instruction_ symmetric,
independently of what we're going to say.

Why did I emphasize "whole"? Suppose we pick the first instruction fairly and
copy it for the second. Is the second one just as likely to be Keep as Swap?
Yes. But now we're right back to Monday and Tuesday in Figure 2.

#### 29.1 What about the buried object?

Here's a surprise. On our indefinitely extendible ruler we could explain the dot
I showed you by _any_ place I might have buried the object. Does that give us
perfect secrecy?

Fix the dot I showed you. As you try all the possible hiding places, each
private point comes up exactly once as the key that would work. If the choice of
key is independent of the hiding place, every one of those keys would have to be
equally likely.

Give each key even the tiniest positive share. Keep extending the ruler.
Eventually you've handed out more than the whole! Give each one nothing, and
under the ordinary rule for adding up a countable list of chances you'll still
have nothing. The reasoning in Section 9 about what stays _possible_ works just
as well as ever.

### 30. What if I have only the bad bag?

Put the slip back after taking it out. Mix the slips and do it again. Write A
for drawing Keep and B for drawing Swap.

![AA and BB give no message. AB selects Keep. BA selects Swap. Reversing the two draws interchanges AB and BA.](figures/swap_pair.svg)

_Figure 24: Can you get a fair instruction from two unfair choices?_

Imagine the two slips I drew lying face down on the table. Could the _second_
draw just as well have been the _first_? If I drew independently the same way
both times, yes. Then AB and BA have to tie. In Bag B there are three ways to
get AB and three ways to get BA. I can actually match them up by reversing each
pair of slips.

If they differ, use the first instruction. If they agree, send no message on
this attempt. Both of us have to know the draws privately. Eve may know whether
we sent anything.

This is
[John von Neumann's trick](https://mcnp.lanl.gov/pdf_files/InBook_Computing_1961_Neumann_JohnVonNeumannCollectedWorks_VariousTechniquesUsedinConnectionwithRandomDigits.pdf#page=1)
for getting a fair choice. We stop after one pair so that we're sure to finish.
With Bag B we send a message in six of the sixteen cases. The other ten give us
no instruction at all.

Does seeing that we failed tell Eve whether we're having dinner? It would if we
tried this only on evenings when we were having dinner! We have to make the same
attempt either way.

So where did we finally get the equal likelihood? We never did establish that I
was just as likely to pick one instruction as the other on the first draw. We
found a different pair of things that the way I made the choice treated alike.
Then we used _those_ for the key.
