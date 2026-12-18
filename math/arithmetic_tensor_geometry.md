# Arithmetic Tensor Geometry from Similarity

_Written GPT-6.3 Astra with **extensive** guidance from Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Ask everyone which of two proposals is more like what they want. When nobody
finds the proposals equally similar and each proposal has a supporter, the
answers divide the people into two groups. Other questions may divide the same
people differently.

Under the comparison rules of
[Space From Reason Alone](../space/space_from_reason_alone.md#5-similarity), the
answers also tell us how different each pair of people is, relative to one pair
chosen as the unit. We prove that we can give each possible division a number,
zero or greater, so that adding the numbers for the divisions that separate a
pair gives that pair's difference. If every group of four has at least one way
it cannot divide, these numbers are unique.

For every such division we can keep one proposal fixed and change the other so
that everyone switches their answer about the fixed proposal. Anyone's answer
then tells us which question was asked. This lets several people distinguish the
same two possibilities even when their answers differ. In a plane the total for
all the divisions is half the distance around the outside of the drawing. We
prove how this quantity bounds calculations with tables, both exactly and with
errors.

## Part I. What disagreement tells us about sharing information

### 1. The Basics of Similarity and Collections

Alice, Bob and Carol are planning a Saturday hike. What time should they start?

#### 1.1 How to compare a person with a committee

<!-- keep-instructions-with-figures -->

Alice and Bob form a committee to suggest a starting time. Carol isn't on the
committee.

A **[Collection]** has two distinct members. Each has an
[equal share][Equal Contribution]. Write A for Alice and B for Bob. Their
committee is the [Collection] $(A,B)$.

![Alice and Bob form one committee. Carol is listed separately.](figures/committee.svg)

_Figure 1: The committee is a [Collection] of Alice and Bob._

Alice would like to leave at 8 a.m., Bob at 10 a.m. and Carol at 2 p.m.

![Alice wants to start at 8 a.m., Bob at 10 a.m. and Carol at 2 p.m.](figures/hike_times.svg)

_Figure 2: Each hiker names a starting time._

What time would Alice and Bob's committee suggest? For this hike, we'll give the
members of each [Collection] an [equal say][Equal Contribution] by taking the
time halfway between their choices. For Alice and Bob that's 9 a.m., an hour
later than Alice wants and an hour earlier than Bob wants.

![Alice's 8 a.m. and Bob's 10 a.m. give their committee a start time of 9 a.m.](figures/hike_committee.svg)

_Figure 3: Alice and Bob's committee $(A,B)$ would like to start at 9 a.m._

Carol wants a much later start. Write C for Carol. Pair Alice with Carol to form
the [Collection] $(A,C)$. Their compromise is 11 a.m., halfway between 8 a.m.
and 2 p.m. That's our first proposal.

![The proposed 11 a.m. start is three hours from both Alice's and Carol's preferred times.](figures/hike_first.svg)

_Figure 4: The first proposal comes from $(A,C)$._

Now pair Bob with Carol to form $(B,C)$. Their compromise is noon, halfway
between 10 a.m. and 2 p.m. That's our second proposal.

![Alice and Carol's proposed start is 11 a.m. Bob and Carol's proposed start is noon.](figures/hike_options.svg)

_Figure 5: Everyone chooses between 11 a.m. from $(A,C)$ and noon from $(B,C)$._

Ask Alice, “Which is closer to the time you wanted, 11 a.m. or noon?” This is a
**[Similarity question][Similarity]**. We compare one person's choice with two
others to see which is more like it. Here we judge similarity by how many hours
the times differ. Alice wanted 8 a.m. Starting at 11 a.m. would be three hours
late. Noon would be four hours late. So Alice **favors 11 a.m.**

![Alice wanted 8 a.m. and favors 11 a.m. over noon. The other answers are still open.](figures/ask_alice.svg)

_Figure 6: Alice favors the earlier proposal._

Ask Bob the same question. He wanted 10 a.m. He'd have to wait one hour for the
11 a.m. start and two hours for the noon start.

![Alice and Bob both favor 11 a.m. The committee and Carol have yet to answer.](figures/ask_bob.svg)

_Figure 7: Bob favors 11 a.m. too._

When both members of a [Collection] favor the same proposal, the [Collection]
must favor it too. This is one part of the rule of **[Agreement]**. Alice and
Bob both favor 11 a.m., so their committee must favor 11 a.m. Check that
prediction against the committee's 9 a.m.

![Alice, Bob and their committee favor 11 a.m. Carol wanted 2 p.m. Which start will she favor?](figures/ask_committee.svg)

_Figure 8: The committee favors 11 a.m. Would Carol rather start at 11 a.m. or
noon?_

Carol wanted 2 p.m. Starting at noon is two hours early. Starting at 11 a.m. is
three hours early. She favors noon.

![Alice, Bob and the committee favor 11 a.m. Carol favors noon.](figures/ask_carol.svg)

_Figure 9: Alice and Bob prefer 11 a.m. Carol prefers noon._

We can ask Carol or the whole committee, “Which start is closer to the time you
wanted?” That's how we can use [Similarity] to compare individuals and
[Collections][Collection] with each other.

#### 1.2 When will Carol and the committee always agree?

<!-- keep-instructions-with-figures -->

In Figure 9 the committee favored 11 a.m. and Carol favored noon. The committee
was looking for the start closest to 9 a.m. Carol was looking for the start
closest to 2 p.m.

What if they both want **9 a.m.**? Change just Carol's preferred start. Alice
still wants 8 a.m. and Bob still wants 10 a.m.

![Alice wants 8 a.m., Bob wants 10 a.m., and both the committee and Carol want 9 a.m.](figures/hike_replay.svg)

_Figure 10: Carol now wants the same starting time as the committee._

Now we can make a prediction before we even know the proposals. **Carol and the
committee will give the same answer for any two starting times.** Both will ask
which time is closer to 9 a.m.

Let's check. Pair Alice with Carol again. Halfway between 8 a.m. and 9 a.m. is
8:30 a.m.

![Alice wants 8 a.m. and Carol wants 9 a.m. Their compromise is 8:30 a.m.](figures/hike_replay_first.svg)

_Figure 11: The new proposal from $(A,C)$ is 8:30 a.m._

Pair Bob with Carol. Halfway between 10 a.m. and 9 a.m. is 9:30 a.m.

![Alice and Carol propose 8:30 a.m. Bob and Carol propose 9:30 a.m.](figures/hike_replay_options.svg)

_Figure 12: The new proposal from $(B,C)$ is 9:30 a.m._

Ask Alice which start is closer to her 8 a.m. The 8:30 start is half an hour
late. The 9:30 start is an hour and a half late.

![Alice wanted 8 a.m. and favors 8:30 a.m. The other answers are open.](figures/hike_replay_alice.svg)

_Figure 13: Alice favors 8:30 a.m._

Bob wanted 10 a.m. For him, 8:30 is an hour and a half early and 9:30 is only
half an hour early. This time he disagrees with Alice.

![Alice favors 8:30 a.m. Bob favors 9:30 a.m.](figures/hike_replay_bob.svg)

_Figure 14: Bob favors 9:30 a.m._

What about Carol? She wanted 9 a.m. One proposal is half an hour early. The
other is half an hour late. She finds both equally close. We call that answer a
**tie**.

![Alice favors 8:30 a.m. and Bob favors 9:30 a.m. Carol finds both equally close to 9 a.m.](figures/hike_replay_carol.svg)

_Figure 15: Carol ties the two proposals._

The committee wants to start at **9 a.m.** Which proposal comes closer? Starting
at 8:30 a.m. would be 30 minutes early. Starting at 9:30 a.m. would be 30
minutes late.

![The committee wants 9 a.m. The 8:30 proposal is 30 minutes early and the 9:30 proposal is 30 minutes late.](figures/hike_replay_committee.svg)

_Figure 16: Both proposals are equally close to 9 a.m., so they tie._

Alice and Bob disagreed. **Carol and the committee both saw a tie.**

Now ask Carol a [Similarity question][Similarity] about **Alice and Bob's own
times**. Which is closer to her 9 a.m., Alice's 8 a.m. or Bob's 10 a.m.? Both
are an hour away.

![Carol wants 9 a.m. Alice wants 8 a.m. and Bob wants 10 a.m. Carol ties Alice with Bob.](figures/carol_tie.svg)

_Figure 17: Carol finds Alice and Bob equally similar to her._

Carol wants the time halfway between Alice's and Bob's, just like the committee.

Ask **Alice** to compare Carol with the committee. Which start is closer to her
8 a.m.? Carol and the committee both want 9 a.m. Alice ties them.

![Alice wants 8 a.m. Carol and the committee both want 9 a.m. Alice ties Carol with the committee.](figures/alice_tie.svg)

_Figure 18: Alice finds Carol and the committee equally similar to her._

**Carol and the committee agree on every choice of starting times because both
want 9 a.m.** That holds whether Alice and Bob agree or disagree.

#### 1.3 Predicting Carol's choice when Alice and Bob agree

<!-- keep-instructions-with-figures -->

Last time, Carol and the committee saw a tie. Let's see them **favor one
start**.

The park offers guided hikes at **7 a.m.** and 8:30 a.m. Alice wants 8 a.m., so
she'd rather start half an hour late than an hour early. Bob wants 10 a.m., so
he favors 8:30 a.m. too.

![Alice wants 8 a.m. A 7 a.m. start is one hour early, while 8:30 is only 30 minutes late. Bob wants 10 a.m. A 7 a.m. start is three hours early, while 8:30 is only an hour and a half early. A shorter bar means a closer start.](figures/guided_hikes.svg)

_Figure 19: The shorter bar shows the closer start. Both Alice and Bob favor
8:30 a.m._

By [Agreement], the committee favors 8:30 a.m. Both the committee and Carol want
9 a.m.

![The committee and Carol both want 9 a.m. For each of them, the 7 a.m. hike starts two hours early and the 8:30 a.m. hike starts only 30 minutes early.](figures/guided_hikes_carol.svg)

_Figure 20: For both, 7 a.m. is two hours early and 8:30 a.m. is only half an
hour early._

Carol makes the same comparison as the committee, so she favors 8:30 a.m. too.

![Alice and Bob both favor 8:30 a.m. over 7 a.m. By Agreement, their committee must favor 8:30 a.m. too. The committee and Carol both want 9 a.m., so Carol also favors 8:30 a.m.](figures/hike_prediction.svg)

_Figure 21: Alice and Bob's choice tells us the committee's choice, which tells
us Carol's._

This works for any two starting times. If Alice and Bob favor the same start,
[Agreement] tells us their committee must favor it. Carol also wants 9 a.m., so
**Carol must favor that start too.**

#### 1.4 Carol can find Alice and Bob equally similar yet choose differently

<!-- keep-instructions-with-figures -->

Keep everyone's starting time. Now ask how long they'd like to hike. Alice and
Bob each want a two-hour hike, so their committee does too. Carol wants to spend
six hours on the trail.

![Alice wants to start at 8 a.m. and Bob at 10 a.m. Both want two hours. The committee and Carol want 9 a.m., but the committee wants two hours and Carol wants six.](figures/hike_duration.svg)

_Figure 22: The committee and Carol agree about when to start. They disagree
about how long to hike._

How do we compare whole plans? If two starts are equally close to the time
someone wants, we'll use whichever hike is closer in length. If the lengths are
equally close too, the plans tie.

Ask Carol the question from Figure 17 again, this time comparing whole plans.
Alice would start an hour earlier than Carol wants. Bob would start an hour
later. Both would hike for four hours less than Carol wants. Since the plans
differ from hers by the same amounts, she still ties Alice with Bob.

![Carol wants 9 a.m. and six hours. Alice and Bob each differ from her by one hour in start time and four hours in duration.](figures/ask_about_carol.svg)

_Figure 23: Carol still finds Alice and Bob equally similar to her._

Now repeat Alice's comparison from Figure 18. Both Carol and the committee would
start an hour later than Alice wants. But the committee would hike for exactly
the two hours Alice wants. Carol would keep going for another four hours.

![Alice wants 8 a.m. and two hours. Both plans start at 9 a.m. The committee offers two hours and Carol offers six. Alice favors the committee.](figures/alice_prefers.svg)

_Figure 24: Alice favors the committee because its hike lasts two hours._

Let's offer two hikes that both start at 9 a.m. Can we pick the lengths so Alice
and Bob prefer the shorter hike and Carol prefers the longer one?

First, [pair Carol with Alice and Bob's committee][Nesting] to form the
[Collection] $(C,(A,B))$. The inner pair $(A,B)$ counts as one member. Carol is
the other. Both want to start at 9 a.m. Give them an
[equal say][Equal Contribution] about how long to hike. Halfway between Carol's
six hours and the committee's two hours is four hours.

![Carol wants six hours and the committee wants two. Together they propose a four-hour hike starting at 9 a.m.](figures/first_draft.svg)

_Figure 25: Carol and the committee, $(C,(A,B))$, propose a four-hour hike._

Let's use those four hours to find two hikes to offer, one shorter and one
longer. For the shorter hike,
[pair the committee $(A,B)$ with $(C,(A,B))$][Nesting]. Halfway between two
hours and four hours is three hours. Call this proposal X.

![The committee wants two hours. Pairing it with the Collection that proposed four hours gives proposal X, a three-hour hike starting at 9 a.m.](figures/proposal_x.svg)

_Figure 26: Proposal X gives the committee more say._

For the longer hike, [pair $(C,(A,B))$ with Carol][Nesting]. Halfway between
four hours and Carol's six hours is five hours. Call this proposal Y.

![Proposal X lasts three hours. Pairing the Collection that proposed four hours with Carol gives proposal Y, a five-hour hike. Both start at 9 a.m.](figures/proposal_y.svg)

_Figure 27: Proposal Y gives Carol more say._

Ask Alice, “Which hike is more like the one you wanted, X or Y?” Both start at 9
a.m., so only their length can decide her answer. She wanted two hours. Three
hours is closer than five.

![Alice wants two hours and favors proposal X, the three-hour hike.](figures/duration_alice.svg)

_Figure 28: Alice favors X._

Bob wanted to start later than Alice did. Does that change his answer? Both
proposals start an hour earlier than he wants. He wanted two hours on the trail,
just like Alice.

![Alice and Bob both want two hours and favor proposal X.](figures/duration_bob.svg)

_Figure 29: Bob favors X too._

By [Agreement], the committee must favor X. Check that against the committee's
own plan. Both hikes start at 9 a.m., and three hours is closer to the
committee's two hours than five hours is.

![Alice, Bob and their committee favor the three-hour hike. Carol wants six hours.](figures/draft_choices.svg)

_Figure 30: The committee favors the three-hour hike._

Carol wanted six hours. The three-hour hike would end three hours too soon. The
five-hour hike would end just one hour too soon.

![Alice, Bob and the committee favor X, the three-hour hike. Carol favors Y, the five-hour hike.](figures/carol_alone.svg)

_Figure 31: Alice and Bob choose the three-hour hike. Carol chooses the
five-hour hike._

What happens if we ask everyone to compare X and Y **only by starting time**?
Both start at 9 a.m. Everyone ties them.

![Comparing only the 9 a.m. starts of X and Y, Alice, Bob, the committee and Carol all tie.](figures/draft_ties.svg)

_Figure 32: The disagreement disappears when we leave out the length of the
hike._

Carol found Alice and Bob equally similar in both examples. **Alice's answer
changed.** When only the start mattered, Alice found Carol and the committee
equally similar to her. When the length mattered too, she favored the committee.
In §4.2 we'll prove why those two answers tell us whether we can offer two plans
that put Alice and Bob on one side and Carol alone on the other.

### 2. From Similarity to a line and a triangle

#### 2.1 Where does Carol belong in the drawing?

<!-- keep-instructions-with-figures -->

Carol found Alice and Bob equally similar to her. Does that put her halfway
between them? Let's draw what we know, one answer at a time.

We'll use a result from
[Space From Reason Alone](../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem).
When the comparisons obey its rules and every permitted question has an answer,
we can
[draw all the answers together](../space/formalized.md#10-representation-theorem-paper-37).
Each person gets a point. The distance between two points represents their
[degree of Difference]. The more similar two people are, the closer their
points. A [Collection] goes halfway between its two members, at their
**midpoint**.

Draw Alice and Bob first. Choose the distance from Alice to Bob as
[one unit](../space/space_from_reason_alone.md#12-the-first-line). Where does
their committee $(A,B)$ go? Half a unit from each.

![Alice and Bob are one unit apart. The committee is at the midpoint, half a unit from each.](figures/hiker_ruler.svg)

_Figure 33: The committee gives us the halfway mark._

Now use just the starting times. Carol tied Alice with Bob in Figure 17, so the
two distances from Carol must be equal. Alice tied Carol with the committee in
Figure 18, so Carol must be half a unit from Alice. That leaves half a unit from
Carol to Bob. Together those two halves just cover the distance from Alice to
Bob. There's no length left for a detour.

![Alice wants 8 a.m. and Bob wants 10 a.m. Carol and the committee share the same mark at 9 a.m.](figures/hiker_midpoint.svg)

_Figure 34: The two ties put Carol exactly at the committee's mark._

That's the
[midpoint test](../space/formalized.md#33-proof-of-the-midpoint-test-and-the-first-line-t5).
It explains why Carol and the committee made the same comparisons in §1.3.
Measuring from the same mark gives the same answer for any two offers.

#### 2.2 What changes when the length of the hike matters?

<!-- keep-instructions-with-figures -->

Carol still ties Alice with Bob. But in Figure 24 Alice favors the committee
over Carol. That puts Carol **farther than half a unit** from Alice, and just as
far from Bob. The midpoint was the only place on the line equally far from both.
Where can we put Carol now?

![Carol is off the line through Alice and Bob. The two sloping sides have equal lengths. The committee stays halfway between Alice and Bob.](figures/hiker_triangle.svg)

_Figure 35: Moving Carol off the line lets both distances grow together._

The line from the committee to Carol meets the line through Alice and Bob at a
right angle. This is the
[perpendicular construction](../space/space_from_reason_alone.md#14-perpendicular-points).
Together the three hikers now form a triangle. We know two sides have equal
length. We still don't know how long they are.

Let's ask one more [Similarity question][Similarity]. “Alice, whose plan is more
like yours, Bob's or Carol's?” **Suppose Alice says they tie.** Bob is one unit
from Alice, so Carol must be one unit from Alice too. Carol's own tie gives us
the last side.

![All three sides now measure one unit. The committee is still at the midpoint of the side from Alice to Bob.](figures/hiker_equal.svg)

_Figure 36: Alice's extra tie makes all three sides equal._

The distance all the way around a triangle is its **perimeter**. Here it's three
units. Keep this example in mind. We'll see why exactly **half** of that
distance comes up when we compare the hikers' answers.

#### 2.3 How many ways can the hikers disagree?

<!-- keep-instructions-with-figures -->

Offer everyone the same two hikes. Let's draw both offers on the triangle from
Figure 36 and see who favors which one.

Start with two four-hour hikes. Alice and Carol's proposal $(A,C)$ starts at
8:30 a.m., halfway between 8 and 9. Mark it halfway from Alice to Carol. The 9
a.m. proposal $(C,(A,B))$ from Figure 25 goes halfway from Carol to the
committee. The two squares mark the offers.

![The 8:30 a.m. offer (A,C) is halfway from Alice to Carol. The 9 a.m. offer (C,(A,B)) is halfway from Carol to the committee. Both hikes last four hours.](figures/hike_offer_points.svg)

_Figure 37: The two offers are level because the hikes last the same length of
time._

Who would find the two starts equally close? Someone who wants to start at
**8:45 a.m.** Mark that time halfway between the squares. Draw a line straight
up and down through that mark. Every point on the line is equally far from the
two offers.

![The 8:45 a.m. tie line puts Alice and the 8:30 offer (A,C) on the left. Bob, Carol and the 9 a.m. offer (C,(A,B)) are on the right.](figures/hike_divider_alice.svg)

_Figure 38: Alice is on the 8:30 side. Bob and Carol are on the 9 a.m. side._

We can now answer the [Similarity] question by asking
[which side of the line](../space/space_from_reason_alone.md#18-which-side-of-the-line)
each hiker is on. On the left, the 8:30 offer is closer. On the right, the 9
a.m. offer is closer. On the line, the two offers tie.

![For two four-hour hikes starting at 8:30 and 9 a.m., Alice favors 8:30. Bob and Carol favor 9.](figures/division_alice.svg)

_Figure 39: Alice is alone. She disagrees with Bob and with Carol._

Nobody is on the line, and there's at least one hiker on each side. When that
happens, the answers divide the hikers into two groups. Call that a
**division**. With three hikers, one person will be alone. Can we put Bob alone?

Keep the 9 a.m. hike. Replace the 8:30 offer with Bob and Carol's four-hour hike
$(B,C)$ at 9:30 a.m. Now the tie falls at **9:15 a.m.**

![The 9:15 a.m. tie line puts Alice, Carol and the 9 a.m. offer (C,(A,B)) on the left. Bob and the 9:30 offer (B,C) are on the right.](figures/hike_divider_bob.svg)

_Figure 40: The line moved past Carol. Now she's on Alice's side._

Bob wants to start at 10 a.m., so he favors 9:30. Alice and Carol favor 9.

![For two four-hour hikes starting at 9 and 9:30 a.m., Alice and Carol favor 9. Bob favors 9:30.](figures/division_bob.svg)

_Figure 41: Bob is alone. He disagrees with Alice and with Carol._

How can we put Carol alone? Keep both starts at 9 a.m. and offer the three-hour
and five-hour hikes from Figure 31. The committee wants two hours and Carol
wants six. Their four-hour hike goes halfway between them. The three-hour and
five-hour hikes go halfway again, as in Figures 26–27. This time the offers are
one above the other, so the line through **four hours** runs across the
triangle.

![The offers at three and five hours lie on opposite sides of the line through four hours. The line crosses the sides from Carol to Alice and from Carol to Bob.](figures/hike_divider.svg)

_Figure 42: Carol is above the line with the five-hour offer. Alice and Bob are
below it with the three-hour offer._

Alice and Bob want two hours, so both favor three. Carol wants six, so she
favors five.

![For two hikes starting at 9 a.m., Alice and Bob favor three hours. Carol favors five hours.](figures/division_carol.svg)

_Figure 43: Carol is alone. She disagrees with Alice and with Bob._

#### 2.4 Why half the perimeter?

<!-- keep-instructions-with-figures -->

Start at Alice in Figure 42. Walk up to Carol, down to Bob and back to Alice.
How many times do you cross the dashed line?

![Arrows lead from Alice to Carol, then to Bob and back to Alice. The walk crosses the four-hour line on the way up to Carol and again on the way down to Bob.](figures/committee_differences.svg)

_Figure 44: We enter Carol's side on the way up and leave it on the way down._

The line **separates** Alice from Carol and Carol from Bob. It leaves Alice and
Bob together. So the division that leaves Carol alone separates exactly two
pairs.

Now draw all three lines from Figures 38, 40 and 42 on the same triangle. Mark
each crossing with a letter. Use $a$ for the line that leaves Alice alone, $b$
for Bob alone and $c$ for Carol alone.

![The 8:45 line crosses the two sides meeting at Alice, marked a. The 9:15 line crosses both sides meeting at Bob, marked b. The four-hour line crosses both sides meeting at Carol, marked c.](figures/three_divisions.svg)

_Figure 45: Follow the edge from Alice to Bob. You pass $a$ and $b$. Which
letters do you pass on the way from Bob to Carol?_

From Bob to Carol we pass $b$ and $c$. From Carol back to Alice we pass $c$ and
$a$. **Each letter appears twice** on the way around the triangle.

Can we give each letter a length so that the two letters we pass on each side
add up to the length of that side? Call the length we give a division its
**weight**. We'll use the same weight both times we cross it.

Alice and Bob are one unit apart, so $a+b$ must be one unit. What if we bring
Carol closer to the base, keeping her equally far from Alice and Bob? Call her
distance from each of them $r$. We can still label all three sides.

![The base from Alice to Bob has length a plus b equal to one. The two sloping sides have lengths a plus c and b plus c, both equal to r.](figures/pair_sums.svg)

_Figure 46: Each side carries the sum of the two weights that account for its
length._

Add the lengths of the three sides. We've measured the perimeter once, but we've
counted $a$, $b$ and $c$ twice each. So **the three weights together must equal
half the perimeter**.

Can we find the individual weights? Start at Carol. Measure off the same length
$c$ along each sloping side. The two sides were equal, so what's left must be
equal too. That gives $a=b$. Along the base, those two equal lengths make one
unit, so each must be half a unit.

![Two equal orange lengths c extend from Carol. The remaining length down to Alice is a and the remaining length down to Bob is b. The same a and b divide the base into equal halves.](figures/two_weights.svg)

_Figure 47: At each corner, the same length appears on both sides that meet
there._

Why is the base split in the middle here when neither dashed line in Figure 45
crosses it there? Imagine sliding the line that leaves Alice alone a little
toward her. The crossing moves, yet Alice is still alone. The lines tell us
**who disagrees**. The lengths in Figure 47 tell us **how much to count**. We
count a division once, however many questions give it.

How much is left for $c$? Follow the side from Alice to Carol. The first half
unit belongs to $a$. Whatever remains of $r$ belongs to $c$. In Figure 47 each
sloping side is three quarters of a unit long, so the orange part is one quarter
of a unit.

Now bring Carol all the way down to the midpoint. That's the drawing we got with
starting times alone in Figure 34. The half unit from Alice already takes us all
the way to Carol.

![Alice, Carol and Bob lie on one line. The half unit from Alice to Carol is a. The half unit from Carol to Bob is b. No length remains for c.](figures/committee_price.svg)

_Figure 48: On the line, $c=0$. No choice of starting times puts Carol alone._

Try drawing a dashed line to put Carol on her own. Cross the segment to the left
of Carol and she stays with Bob. Cross it to her right and she stays with Alice.
Go straight through Carol and she has a tie.

Now return to Figure 36, where all three sides are one unit long. Start at Alice
again. After half a unit, there's still half a unit to go before we reach Carol.
We see that same half unit again as we leave Carol for Bob. Take one length of
each color and put them end to end.

![Each side of the triangle is divided into equal halves. The two halves touching Alice are a, the two touching Bob are b and the two touching Carol are c. Below the triangle, one copy of each length laid end to end measures one and a half units.](figures/equal_price.svg)

_Figure 49: The perimeter is three units. Counting each weight once gives one
and a half units._

We asked whether one set of weights could reproduce all three distances. **There
is exactly one answer.** The same comparisons that tell us where to draw Carol
also tell us whether her division contributes anything and, if so, how much.

### 3. What can one hiker learn from another's answer?

#### 3.1 When should we pick up the hikers?

<!-- keep-instructions-with-figures -->

We're driving the park shuttle on Saturday. The park offers the same two hikes
to Alice, Bob and Carol. Both leave at 9 a.m. and finish back at the trailhead.
One takes four hours, so we'll be there at 1 p.m. The other takes either three
hours or five. We can make **one more trip**. To meet everyone as they finish,
should we come at noon or at 2 p.m.?

![A three-hour hike ends at noon, a four-hour hike at 1 p.m. and a five-hour hike at 2 p.m. Only the middle pickup is certain.](figures/shuttle_options.svg)

_Figure 50: The extra trip is at noon for a three-hour hike or 2 p.m. for a
five-hour hike._

We know what each hiker likes. Alice and Bob want two hours. Carol wants six.
Each books the hike closest to the length they want. The booking form asks, “Do
you prefer the four-hour hike?” All we've heard about Saturday is that **Carol
said yes**. Can we work out when to pick up Alice and Bob?

Let's try both possibilities on the triangle from Figure 49.

First offer **three hours** as the other choice. Halfway between three and four
is three and a half. Draw the
[line where the offers tie](../space/space_from_reason_alone.md#18-which-side-of-the-line)
there. Which hikers are on the same side as the four-hour offer?

![The tie line at three and a half hours is below the four-hour offer. Carol and the four-hour offer are above it. Alice, Bob and the three-hour offer are below it.](figures/four_or_three.svg)

_Figure 51: Carol says yes to four hours. Alice and Bob say no._

Leave the four-hour offer exactly where it is. Replace the three-hour hike with
a **five-hour** hike. Now the tie is at four and a half hours. Who's on the
four-hour side now?

![The tie line at four and a half hours is above the four-hour offer. Alice, Bob and the four-hour offer are below it. Carol and the five-hour offer are above it.](figures/four_or_five.svg)

_Figure 52: Alice and Bob say yes to four hours. Carol says no._

Draw both positions of the dashed line on the same triangle. The lower line goes
with the three-hour hike. The upper line goes with the five-hour hike. Look at
what lies between the lines.

![The four-hour offer lies between the two possible lines. Carol is above both lines. Alice and Bob are below both lines.](figures/hike_answers.svg)

_Figure 53: The line moves past the four-hour offer without passing a single
hiker._

**Everyone changes their answer, yet the division stays the same.** Carol is
still alone on one side, with Alice and Bob together on the other.

Now use what we know about Saturday. Carol chose **four hours**. Could the park
have offered five? Carol wants six hours. She'd have taken five if she could.

![Carol wanted six hours and chose four. Five lies between four and six, so she would have preferred five. Three is farther from six than four is. The other hike was three hours.](figures/carol_yes.svg)

_Figure 54: Carol chose four hours over **three hours**._

So the other hike takes three hours. Alice and Bob both prefer three to four.
**Pick them up at noon**, then come back for Carol at 1 p.m.

![At noon the shuttle picks up Alice and Bob. At 1 p.m. it picks up Carol. There is no 2 p.m. trip.](figures/shuttle_noon.svg)

_Figure 55: Carol's booking tells us when to pick up the other two hikers._

Suppose next Saturday we know only that **Bob** booked four hours. Bob wants two
hours. If the park offered three, he'd have chosen it.

![Bob wanted two hours and chose four. Three lies between two and four, so he would have preferred three. Five is farther from two than four is. The other hike was five hours.](figures/bob_yes.svg)

_Figure 56: Bob chose four hours over **five hours**._

So the other hike takes five hours. Alice also prefers four to five. Carol
prefers five. This time **pick up Alice and Bob at 1 p.m.** and come back for
Carol at 2 p.m.

![There is no noon trip. The shuttle picks up Alice and Bob at 1 p.m. and Carol at 2 p.m.](figures/shuttle_two.svg)

_Figure 57: Bob made the same booking Carol made last Saturday. This time the
extra trip is at 2 p.m._

#### 3.2 How can a yes and a no tell us the same thing?

<!-- keep-instructions-with-figures -->

Go back to the first Saturday. Carol's yes puts her on the same side of the line
as the four-hour offer. Only the **lower line** in Figure 53 does that. Alice's
no puts her on the opposite side from the offer. Only the lower line does that
too. At each corner, mark the answer and the line it identifies.

![Carol says yes. Alice and Bob say no. Each answer points to the lower line.](figures/hike_bit.svg)

_Figure 58: Carol's yes and Alice's no both tell us to make the noon trip._

On the second Saturday the park offers five hours alongside four. Now the upper
line puts Alice and Bob on the four-hour side. They say yes. Carol says no.

![Carol says no. Alice and Bob say yes. Each answer points to the upper line.](figures/hike_upper.svg)

_Figure 59: All three answers now point to the upper line. We need the 2 p.m.
trip._

**The hikers share information even though they disagree.** Give us any one
hiker's name and answer and we can choose between two schedules. We call the
distinction between two possibilities **one bit**.

What if all three hikers said no to four hours? Alice and Bob would put the line
below the offer. Carol would put it above. Try drawing one line that fits all
three answers.

![Alice and Bob point to the lower line. Carol points to the upper line. Neither of the two lines fits all three marks.](figures/hike_tensor.svg)

_Figure 60: The lower line would make Carol say yes. The upper line would make
Alice and Bob say yes. Neither gives three no answers._

There are two ways to mark Alice's corner, two for Bob's and two for Carol's.
That makes eight ways to mark the triangle. **Only two can occur.** One line
must account for all three answers.

Let's count how many of our questions produce each drawing. The three-hour offer
gives us Figure 58 once. The five-hour offer gives us Figure 59 once. Neither
question gives us Figure 60, so its count is zero. Every other mixed drawing has
the same problem.

Now we can name what we've built. Each corner has a choice of two marks, upper
or lower. The variable that names the mark at one corner is an **index**. A
**tensor** assigns a number to each combination of index values. Ours has three
indices, one per hiker. The number it assigns is the count we just found. That's
the tensor for
[one shared bit](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#page=1).

Was that a lucky choice of hikes? In §7 we'll show how to do this for every
division we can get from [Similarity].

#### 3.3 What changes when we include Carol's answer?

<!-- keep-instructions-with-figures -->

Suppose we have Alice's and Bob's answers. We already know when to make the
extra trip. What good is Carol's answer?

Try splitting the booking form into two pieces, one for each of two groups of
hikers. Each answer goes with the hiker's name. **Could a driver with either
piece work out the schedule?**

Call each hiker whose answer we use a **reader**. Fill in Alice's and Bob's
points. Leave Carol's hollow because we have only her name. Divide the hikers
with the vertical line from Figure 38. Look for a filled point on each side.

![The vertical line leaves Alice on the left and Bob and Carol on the right. Alice and Bob have filled points and Carol has a hollow point. Both sides have a reader.](figures/both_read.svg)

_Figure 61: Alice can tell on the left. Bob can tell on the right._

Now include Carol's answer. Fill in her point. Did we need her answer on the
right?

![All three points are filled. Carol joins Bob on the right, where Bob's answer already gave us the schedule.](figures/both_still_read.svg)

_Figure 62: Carol is on Bob's side. Both sides could already tell._

The same reasoning works when Bob is alone. Any line that separates Alice from
Bob already has a reader on each side.

Now group the hikers using the four-hour line from Figure 42. This line stays
fixed, halfway between the two dashed lines in Figure 53. Start again with just
Alice and Bob as readers.

![The horizontal line leaves Carol's hollow point above it. Alice and Bob have filled points below it.](figures/one_reads.svg)

_Figure 63: Both readers are below the line. There's nobody above it whose
answer we're using._

Now include Carol's answer.

![Carol's point above the line is now filled. Alice and Bob remain below. Either piece of the form gives us the schedule.](figures/new_reader.svg)

_Figure 64: Now a driver with just the top piece can plan both trips._

So Carol's answer makes a difference in exactly one division, the one where
she's on her own.

#### 3.4 Which distances count when we include Carol?

<!-- keep-instructions-with-figures -->

Look at the segment joining Alice to Bob. With just those two readers, which
lines put a reader on each side? Exactly the lines that cross this segment. In
Figure 45 we called the two divisions they give us $a$ and $b$.

![The segment from Alice to Bob is highlighted. The lines leaving Alice or Bob alone cross it. The line leaving Carol alone misses it. The two contributing weights add up to one unit.](figures/hike_pair_length.svg)

_Figure 65: Alice and Bob's two weights add up to one unit._

Fill in Carol's point and join her to Alice and Bob. The segment has become a
triangle. The line that missed the segment now crosses both new sides. That
brings in the weight $c$ from Figure 49.

![The triangle has three filled corners. The line leaving Carol alone crosses the two sloping sides. One copy of each of the three half-unit weights makes one and a half units.](figures/hike_totals.svg)

_Figure 66: The extra half unit comes from the division that leaves Carol
alone._

With two readers we measured a segment. With three we measured **half the
perimeter**. In both drawings we added the weights of exactly the divisions with
a reader on each side. Call that total the **price** of the shared bit. It gives
the cost in
[Arithmetic tensor geometry, §1.1](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#page=2).

We still need just one reliable answer to plan the trips. The extra half unit is
the weight of the one new division where either piece of the form gives us the
schedule.

What can we do with this measurement? Suppose we start with bits shared by pairs
and want to produce a bit shared by all three hikers. Alice and Bob alone cannot
cover the division in Figure 64. We need a pair that includes Carol too. Section
7 proves that under the calculation rules given there, the pair prices must add
up to **at least one and a half units**. That lower bound needn't be enough to
do the job.

We chose the questions and whose answers to use. The [Similarity] comparisons
determined the drawing and the answers. The rules for calculating with tensors
are additional assumptions.

#### 3.5 Can we tell whether the shuttle ever ran at noon?

<!-- keep-instructions-with-figures -->

Over thirteen Saturdays we make twelve extra trips at noon and one at 2 p.m. Put
a mark on the lower line for each noon trip and on the upper line for each 2
p.m. trip.

![Twelve marks lie along the lower line and one along the upper line.](figures/hike_tally.svg)

_Figure 67: Both positions of the line have at least one mark._

Suppose the park keeps only whether each count was odd or even. On each line,
remove pairs of marks and keep only what's left. This is called counting
**modulo two**.

![Six pairs use up all twelve marks on the lower line. The single mark on the upper line remains.](figures/hike_pairs.svg)

_Figure 68: We can't tell. Twelve noon trips and zero noon trips both leave zero
marks._

Start again with the marks in Figure 67. This time remove groups of five from
each line. That's counting **modulo five**.

![Two groups of five leave two marks on the lower line. The single mark on the upper line remains.](figures/hike_fives.svg)

_Figure 69: Two marks remain for noon and one for 2 p.m._

Now we can be sure the shuttle ran at noon. Zero trips couldn't have left two
marks. We started with the same triangle and the same [Similarity] answers.
**The arithmetic determines which counts become zero.**

#### 3.6 Can we trust the schedule if one booking was copied wrong?

<!-- keep-instructions-with-figures -->

We're driving again this Saturday. The park sends us a copy of the three answers
to “Do you prefer the four-hour hike?” This time **at most one** yes or no may
have been copied wrong. Everyone still takes the hike they chose.

We read Alice's answer first. It says no. That points to the three-hour hike and
a noon pickup. Carol's answer also says no. She'd turn down four hours only for
five. That points to 2 p.m.

![Alice's no points to noon on the lower line. Carol's no points to 2 p.m. on the upper line. Bob's answer is still covered.](figures/shuttle_conflict.svg)

_Figure 70: If Alice's answer is right, we need the noon trip. If Carol's is
right, we need the 2 p.m. trip._

Either answer could be the mistake. The copy shows **no** for Bob too. That's
the impossible drawing from Figure 60. Which line can we make fit by correcting
just one answer?

![Alice and Bob both point to the noon pickup. Only Carol points to 2 p.m. The lower line needs one correction and the upper line needs two.](figures/shuttle_check.svg)

_Figure 71: To make the lower line fit, change Carol's no to yes. To make the
upper line fit, we'd have to change both Alice's and Bob's answers._

Use each hiker's name and answer to find the time of the extra trip. **Stop when
two times agree.** At least one of those answers is right. If the first two
times differ, check the third.

Alice and Bob both point to noon, so Carol's answer was copied wrong. **Pick up
Alice and Bob at noon and Carol at 1 p.m.**

## Part II. From Similarity comparisons to shared values

In Figures 51–52 the line moved past an offer without passing any hiker. We'll
prove we can do this for every division the comparisons can produce. We'll also
prove how the sum of weights in §3.4 generalizes to any number of readers. In §7
we'll write the drawings as tables and see how the geometry constrains
calculations with them.

We use ordinary algebra and notation for sets. In a few proofs we also use
limits, integration and complex numbers. We'll introduce the rules for working
with tables as we need them.

### 4. What can the answers tell us?

To describe all the questions at once we will use lists of numbers and algebra.
Start with a finite set $S$ of at least three individuals. An individual or a
[Collection] is a
**[participant](../space/formalized.md#3-finite-expressions-and-contributions)**.
The participant being asked is the
**[subject](../space/formalized.md#4-questions-answers-and-distinguishability)**,
written $P$. The other two participants are the alternatives, $X$ and $Y$. The
possible answers are a preference for $X$, a preference for $Y$ and a tie.

An **[Observer]** is someone who can make
[decisions](../space/space_from_reason_alone.md#22-the-nature-of-truth). For the
[Similarity] comparisons, fix one [Observer] who constructs
[Collections][Collection] and considers the answers. The two lines in Figure 53
describe two different questions in the same system. They require no change of
decision and no order in time.

Which questions can we ask? The three participants must be distinct. We must
also be able to choose a different individual to represent each of them. An
individual represents only themselves. For a [Collection], choose anyone who
contributes to it, following the pairs down to an individual. This is
**[Participation]**. For example, Alice can compare Carol with the committee
$(A,B)$ because Bob can represent the committee. If we asked the committee to
compare Alice with Bob, neither member would be available to represent it.

We assume a [**complete** system][Records], meaning that
[every permitted question][Universal Similarity] has exactly one answer. The
answers must obey the
[formation rules](../space/formalized.md#8-formation-and-domain) and
[laws of comparison](../space/formalized.md#9-laws-of-comparison). We will state
the rules as we use them. Two participants are **[distinguishable][Separation]**
if there is a [Similarity question][Similarity] they can both answer and their
answers differ. Alice and Bob's choices in Figure 14 give an example. The law of
**[Separation]** requires any two distinct individuals to be distinguishable. A
[Collection] can still be indistinguishable from an individual.

Call a division of $S$ into two nonempty groups a **cut**. Exchanging the names
of the groups leaves it unchanged. Offer the same two [Collections][Collection]
to everyone. By [Selection], reversing the order of the two offers leaves each
person's preference unchanged. An answer is **strict** if it favors one of the
alternatives. If everyone answers strictly and each alternative is favored by
somebody, the resulting division is a **Similarity cut**.

For the three hikers we found a single set of weights in §2.4. To see when the
weights are still unique for larger groups, we'll use the following test.

**Four-person condition.** Pick any four individuals. Of the seven ways of
dividing them into two groups, at least one never occurs when we look at just
those four answers in a Similarity cut.

There are four ways one person can disagree with three and three ways two can
disagree with two. For instance, introduce a fourth person, Dan. Let Carol and
Dan form a second committee. Suppose the two committees always give the same
answers to the same questions. [Agreement] rules out Alice and Bob against Carol
and Dan. If one pair of members favors $X$ and the other pair favors $Y$, the
two committees would have to disagree.

#### 4.1 How to measure a degree of Difference

Fix an order for the individuals in $S$. Describe each participant by a list of
shares in that order. For Alice, Bob and Carol, the committee $(A,B)$ has list
$(1/2,1/2,0)$. We'll use the same letter for a participant and its list. Add and
subtract lists entry by entry. Multiplying a list by a number multiplies every
entry by that number.

The shares in each list add to one. Write $e_i$ for the list with a 1 for
individual $i$ and zeros elsewhere. Two descriptions name the same participant
exactly when their lists agree. This is [Uniqueness of Collections]. Pairing two
participants averages their lists by [Equal Contribution]. Thus the [Collection]
$(C,(A,B))$ in Figure 25 gives Alice, Bob and Carol shares $(1/4,1/4,1/2)$. Call
a list **full** if every share is positive. For any whole number $k\ge0$, every
list of nonnegative multiples of $2^{-k}$ summing to one is available. For a
share $m/2^k$, put the corresponding name in $m$ of the $2^k$ places. Fill all
places and repeatedly pair halves. Keep the common participant when the two
halves already name the same one. This is the
[list construction](../space/formalized.md#13-proof-of-the-list-description-and-the-domain-test).

With two distinct full lists we can always satisfy [Participation] when asking
an individual. Two other individuals can represent the two offers. In Figures 6
and 13 Alice compares the pairs $(A,C)$ and $(B,C)$, where C stands for Carol.
Alice represents herself, Carol represents the first pair and Bob represents the
second. The committee can use the same representatives as Alice. When Bob
answers, Alice and Carol represent the pairs. When Carol answers, Alice and Bob
represent them.

In Figures 17 and 23 Carol compares Alice and Bob, so each person represents
themselves. In Figures 18 and 24 Bob represents the committee. For the two
four-hour hikes in Figure 39, pairing Alice with Carol gives the 8:30 start and
pairing the committee $(A,B)$ with Carol gives the 9 a.m. start. In Figure 41
Bob and Carol supply the other start. For either comparison, a member of the
two-person pair other than the subject can represent that pair. The remaining
individual represents the full list.

Figure 21 illustrates the prediction with times supplied by the park. The
earliest of the three hikers' times is 8 a.m., so no amount of pairing those
hikers produces 7 a.m. Only comparisons we can make from the given individuals
and their [Collections][Collection] enter the proof.

Subtract the old list from the new to get a **change** $u$ in shares. For
example, going from Alice to $(A,B)$ gives $(-1/2,1/2,0)$. Write $u_i$ for the
entry belonging to individual $i$. The entries sum to zero. The
[formalization constructs a measure](../space/formalized.md#22-proof-of-a-numerical-measure-for-the-ranking)
and
[extends it to real changes](../space/formalized.md#24-proof-of-extension-and-reflection).
This gives a continuous nonnegative measure $N(u)$ of such changes. Scaling the
change by a number $t$ scales the measure by the absolute value of $t$, so
$N(tu)=|t|N(u)$. The measure
[recovers every permissible answer](../space/formalized.md#23-proof-that-the-measure-recovers-every-answer).
The subject $P$ favors $X$ over $Y$ exactly when

$$
N(X-P)<N(Y-P).
$$

Equality gives a tie. For any two changes $u,v$, the square $Q(u)=N(u)^2$
satisfies the
[following identity](../space/formalized.md#25-proof-of-the-parallelogram-identity).

$$
Q(u+v)+Q(u-v)=2Q(u)+2Q(v).
$$

These are the only conclusions needed from that derivation. In particular the
lists of arbitrary real numbers used in proofs do not enlarge the [Observer]'s
supply of [Collections][Collection].

We'll need to expand $Q(u+v)$ just as we expand the square of a sum of numbers.
Define the **mixed term**

$$
\beta(u,v)=\frac{Q(u+v)-Q(u-v)}4.
$$

It is **symmetric** because exchanging the changes has no effect. It is also
**linear** in each argument. This means that with the other argument fixed,
adding two changes adds their results and scaling a change scales its result by
the same factor. For a third change $w$, the identity gives
$\beta(u+w,v)+\beta(u-w,v)=2\beta(u,v)$. Set $w=u$ to get doubling, then take
$u,w$ to be half the sum and half the difference of any two changes to get
additivity. Continuity gives real linearity. Also $\beta(u,u)=Q(u)$, so
$Q(v+tu)=Q(v)+2t\beta(u,v)+t^2Q(u)$. Call a change **null** if its measure is
zero. If $Q(u)=0$, nonnegativity of $Q(v+tu)$ for every real $t$ forces
$\beta(u,v)=0$ for all $v$. Such a change leaves every comparison unchanged
wherever both questions are permissible.

Define the **[degree of Difference]** $d(i,j)=N(e_i-e_j)$. [Separation] makes
this positive for distinct individuals, since a null change would make them
indistinguishable. Choose one pair as the unit. How can the [Observer] tell
whether Carol differs from Alice by more than half that unit?

Let Alice and Bob supply the unit. The [Collection] $(C,(A,B))$ from Figure 25
has the list $P=(1/4,1/4,1/2)$. In one copy transfer $2/8$ from Carol to Alice.
In another transfer $1/8$ from Bob to Alice. The new lists are $(1/2,1/4,1/4)$
and $(3/8,1/8,1/2)$. Ask $P$ which is more similar to it. The first change
measures $2d(A,C)/8$ and the second $d(A,B)/8$. So a preference for the second
means Carol differs from Alice by **more than half a unit**.

In general choose a unit pair $U,V$, positive integers $m,n$ and a full list $P$
obtained by pairing. To compare $d(i,j)$ with $m/n$ times $d(U,V)$, use a
positive share $s$ small enough to keep both of these lists positive.

$$
P+s n(e_i-e_j),\qquad P+s m(e_U-e_V).
$$

Halve $s$ from one until every entry stays positive. Identical alternatives mean
equality. Otherwise the question passes [Participation]. The scaling rule
cancels $s$ and leaves just the desired comparison. So the answers
[fix all the ratios](../space/formalized.md#28-proof-of-symmetry-comparison-and-uniqueness-t3).
The [Observer] can use the
[arithmetic of Collections](mathematics_from_creation.md) for these finite
instructions.

Conversely the pair measurements recover the answers. Write $\sum_i$ for
addition over all individuals and $\sum_{i<j}$ for addition over pairs, counting
each pair once in the order we fixed. Expanding the squares and using
$\sum_i u_i=0$ gives

$$
Q(u)=-\sum_{i<j}u_i u_j d(i,j)^2.
$$

To check the expansion, choose any individual $o$ as a reference and write
$b_i=e_i-e_o$. Then $u=\sum_i u_i b_i$ and
$2\beta(b_i,b_j)=d(i,o)^2+d(j,o)^2-d(i,j)^2$.

#### 4.2 Why two answers settled the question about Carol

Write $A,B,C$ for the three individual lists and $M=(A+B)/2$. Carol ties Alice
with Bob, so put $d(A,C)=d(B,C)=r$ in units of $d(A,B)$. Apply the identity for
$Q$ to $u=C-M$ and $v=(A-B)/2$. Then $u+v=C-B$ and $u-v=C-A$, so

$$
Q(C-M)=r^2-\tfrac14.
$$

Thus $r\ge1/2$. Alice compares Carol with the committee by comparing $r$ with
$1/2$. If she ties them, changing M to Carol has measure zero. For any two
offers X and Y define the **advantage** of X at P by subtracting the two squared
measures. A positive result favors X.

$$
g(P)=Q(Y-P)-Q(X-P).
$$

Expanding cancels the term quadratic in $P$, so $g(M)=(g(A)+g(B))/2$. When Alice
ties Carol with M we also have $g(C)=g(M)$. Two positive advantages cannot give
Carol a negative one. This calculation works even if asking M itself would fail
[Participation].

If Alice favors M, then $r>1/2$. Take the two proposals in Figures 26–27,

$$
X=(3M+C)/4,\qquad Y=(M+3C)/4.
$$

At M the two measures are $N(C-M)/4$ and $3N(C-M)/4$. Carol gets them in reverse
order. Exchanging A and B preserves all three pair measurements and both offers,
so the expansion for $Q$ gives $g(A)=g(B)=g(M)>0$. This proves the disagreement
in Figure 31. If $r=1/2$, the same computation gives all the ties in Figure 32.

We can check the two hiking examples explicitly. For any $r\ge1/2$ use

$$
Q(u)=(u_A-u_B)^2/4+(r^2-1/4)u_C^2.
$$

The change in starting time, in hours, is $u_B-u_A$ because Alice, Bob and Carol
want to start at 8, 10 and 9 respectively and the entries of $u$ sum to zero.
Dividing by two gives the change in units of the difference between Alice and
Bob. The change in the length of the hike is $4u_C$ hours because Alice and Bob
want two hours and Carol wants six. At $r=1/2$ only the starting time counts.
For $r>1/2$ the length counts too. The answers in Figures 23–31 hold for every
such $r$ because each comparison gives equal differences in starting time. Those
answers alone do not specify how much a change of length matters compared with a
change of starting time. The additional tie in Figure 36 sets $r=1$.

Here is the drawing explicitly. Put Alice at $(-1/2,0)$, Bob at $(1/2,0)$ and
Carol at $(0,h)$, where $h=\sqrt{r^2-1/4}$. A change of shares $u$ changes the
two coordinates by $(u_B-u_A)/2$ and $h u_C$. The sum of their squares is
precisely $Q(u)$. This verifies every comparison, including the collapse to a
line when $h=0$.

**The two lines in Figure 53.** Write $P$ for the list of the four-hour plan
$(C,(A,B))$. With $M$ as above, $X$ is halfway from $M$ to $P$ and $Y$ is
halfway from $P$ to Carol. Their heights are $h/4,h/2,3h/4$ in the order
$X,P,Y$. For $h>0$, Alice and Bob both rank them $X,P,Y$ from nearest to
farthest, and Carol ranks them $Y,P,X$. Thus the two questions comparing $P$
with $X$ and $P$ with $Y$ force the answers in Figures 51–52. The lines of equal
preference have heights $3h/8$ and $5h/8$, just below and above $P$ as in
Figure 53. All three offers have positive shares for every individual. At $h=0$
both questions give only ties. This particular way of obtaining a bit then
fails.

More generally a **quadratic form** is a sum of constant multiples of products
$u_i u_j$. Any such form that is nonnegative on changes and positive on
individual differences gives lawful comparisons. Here is how to check the
remaining rules.

- **[Transitivity]** says that a subject who ranks X at least as high as Y and Y
  at least as high as Z ranks X at least as high as Z. Comparing numbers gives
  this immediately.
- Averaging advantages gives [Agreement]. Pairing halves the change from either
  participant to the other. The [Collection] ties its two members, as
  **[Balance]** requires. If the members are distinguishable, each favors the
  [Collection] over the other member, as **[Affinity]** requires. Both checks
  apply wherever the questions are allowed.
- **[Stability]** requires a strict preference for X over Y at P to survive some
  finite replacement of Y. Start with P and repeatedly pair the latest result
  with Y. After $k$ pairings the change from P is $(1-2^{-k})(Y-P)$. Its measure
  tends to $N(Y-P)$, so the preference survives for all sufficiently large $k$.
  The lists retain the original representatives and a strict comparison ensures
  distinct alternatives.
- For [Separation], offer two full lists approximating the two individuals. Each
  strictly favors its own approximation.

#### 4.3 Which divisions can we obtain?

We want to find the cuts without trying every possible pair of offers. Choose a
reference individual $o$ and recall that $b_i=e_i-e_o$. For a change $v$ give
each individual the **score** $s_i=\beta(b_i,v)$. Pick a number $t$ between two
consecutive distinct scores. We'll call $t$ a **threshold** and group people by
which side of it their score falls on.

**Lemma 1.** As $v$ and $t$ vary, the Similarity cuts are exactly the divisions
obtained by taking scores strictly above and strictly below some number $t$,
with no ties and both groups present.

**Proof.** Let $P$ be the average of the two offers. Writing them as $X=P+hv$
and $Y=P-hv$ for $h>0$ gives

$$
g(e_i)=4h\left(s_i-\sum_j P_j s_j\right).
$$

This gives a threshold for every cut. Conversely, choose positive shares $P_j$
with weighted average score $t$. Give everyone a sufficiently small positive
share and divide the rest between a lowest and a highest score. Choose $h$ small
enough to keep both offers positive. Approximate each by positive shares in
multiples of $2^{-k}$ summing to one, by rounding down and distributing the
remaining units. All finitely many strict signs persist for sufficiently large
$k$. Both offers now come from [Collections][Collection] and every question
passes [Participation]. $\square$

This also justifies testing the four-person condition with full offers. Any
strict division on four obtained from scores can avoid ties elsewhere by
changing the threshold slightly.

To test the four-person condition using the differences alone, arrange numbers
in rows and columns. Such a table is a **matrix**. Multiply each of several rows
by a number and add the results entry by entry. This is a **linear combination**
and the multipliers are its **coefficients**. Rows are **independent** if the
only way to get an all-zero row is to set every coefficient to zero. The same
definition applies to columns or any lists of numbers of the same length.

The **rank** is the largest number of independent rows. It also counts the
largest number of independent columns. To see why, move a nonzero entry to the
top left by exchanging rows and columns. Divide its row by that entry. Subtract
multiples of the row and column to make every other entry in its column and row
zero. Repeat on the remaining table. Each step is reversible and preserves both
counts. At the end each count is the number of surviving ones.

Form the matrix $K$ with entry $\beta(b_i,b_j)$ in row $i$, column $j$. The
four-person condition is equivalent to $K$ having rank at most two. Indeed, the
possible score lists are precisely the linear combinations of columns of $K$,
since $v=\sum_j v_j b_j$. Three independent rows would let us prescribe
arbitrary scores on those three individuals while $o$ keeps score zero. By
choosing the threshold on the appropriate side of zero we could obtain every
division of the four. Conversely, at rank at most two, any four rows have a
linear combination giving zero whose coefficients sum to zero and are not all
zero. To see this, append a column of ones. The rank increases by at most one,
so those four longer rows are dependent. The last entry of their combination
gives the required sum of coefficients. The weighted average score of the
individuals with positive coefficients must equal that of those with negative
coefficients, using absolute coefficients normalized separately. A strict
division separating those groups is impossible. Assign any remaining individuals
on the four either way.

### 5. Can we recover every pair's difference from the cuts?

Section 4 gave us two things from the same [Similarity questions][Similarity].
We know which cuts can occur, and we can measure the [degree of Difference]
$d(i,j)$ of each pair. We now ask whether these measurements can all be written
as sums using the same numbers for the same cuts.

Say a cut $D$ **splits** a set $I$ if $I$ has members on both sides. For each
Similarity cut $D$, let $a_D$ be an unknown number. Put $a_D=0$ for the other
cuts. We want to solve the following equations, one for each pair, with every
$a_D\ge0$.

$$
d(i,j)=\sum_{D\text{ splits }\{i,j\}} a_D.
$$

**Theorem 2.** Every complete system admits a solution. Under the four-person
condition the solution is unique and gives positive weight to every Similarity
cut.

The numbers $a_D$ are the weights in Part I. We will prove uniqueness in §5.1
and existence in §5.2. For any proposed solution write

$$
W(I)=\sum_{D\text{ splits } I} a_D.
$$

Why use $W(I)$ as the price for one bit shared by the readers in $I$? This is
where we bring in the problem studied in
[Arithmetic tensor geometry, §1.1](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#page=1).
For two readers, the cuts requiring both sides to hold the same bit are exactly
those that separate the pair. By Theorem 2 their weights sum to the pair's
[degree of Difference]. When more readers need the same bit, each cut splitting
them still requires the two sides to share just one bit. Suppose we have several
bits that can take their values in every combination. We'll call these bits
**independent**. Section 7 shows that if each bit is shared by a pair and we use
the operations defined there to produce one bit shared by everyone in $I$, the
pair prices must add up to at least $W(I)$. This conclusion uses the specified
operations as well as the [Similarity] comparisons.

We can even weaken the requirement about pairs. Suppose we want to add
nonnegative contributions from the possible cuts in every system satisfying the
four-person condition. Suppose the total for a pair depends only on its
[degree of Difference], by the same function $f$ in every system, and $f(1)=1$.
Give three people numerical ratings $0,x,x+y$ for $x,y>0$ and set
$Q(u)=(\sum_i u_i\,\mathrm{rating}_i)^2$. Add a rating of 1 if needed to supply
a unit. By Lemma 1 each score is a constant times the rating plus a common
offset. Whenever the two outer scores lie on the same side of a threshold, the
middle score does too. Every division separating the first and last therefore
separates exactly one successive pair, and every other division separates
neither. Thus $f(x+y)=f(x)+f(y)$. Nonnegativity makes $f$ nondecreasing.
Subdivision gives $f(t)=t$ for rational $t>0$, then squeezing between rationals
gives it for all positive $t$.

For Alice, Bob and Carol the whole uniqueness argument fits in the three
equations of Figure 46. Recall that Carol differs from each committee member by
the same amount $r$. With the letters from Figure 45 we have

$$
a+b=1,\qquad a+c=r,\qquad b+c=r.
$$

Thus $a=b=1/2$ and $c=r-1/2$. In §4.2 the same test $r>1/2$ told us exactly when
we could put Carol on one side and Alice and Bob on the other. For more people
we have to account for several possible ways the others could answer.

#### 5.1 Why a missing division suffices

First take Alice, Bob, Carol and Dan. Write $AB\mid CD$ for Alice and Bob
against Carol and Dan. Suppose that division is missing. Consider the four pairs
AC, AD, BC and BD. Whenever one person is alone, exactly two of these pairs
disagree. The same is true of either remaining two-against-two division. Only
the missing division would make all four disagree. Thus

$$
W(\{A,B,C,D\})=\tfrac12(d(A,C)+d(A,D)+d(B,C)+d(B,D)).
$$

Here is a way of doing the counting that works for any missing division and any
number of people. For a cut $D$ write $\sigma_i=1$ on one side and $-1$ on the
other. Call a set $E$ **even** if it has an even number of members. Write
$\prod$ for multiplication over the indicated indices and take the product over
an empty set to be 1. For each even set put

$$
\sigma_E=\prod_{i\in E}\sigma_i,\qquad
M_E=\sum_D a_D\,\frac{1-\sigma_E}{2}.
$$

This counts the weight of cuts putting an odd number of $E$ on either side.
Reversing the signs changes nothing. We know $M_\varnothing=0$ and
$M_{\{i,j\}}=d(i,j)$.

If $E$ has at least four members, take any four $K_0\subseteq E$ and write
$\varepsilon_i$ for the signs of a missing division on those four. As for
$\sigma_J$, use $\varepsilon_J$ for the product of the signs on $J$. The empty
product is one. On every allowed cut,

$$
0=\prod_{i\in K_0}(1+\varepsilon_i\sigma_i)
 +\prod_{i\in K_0}(1-\varepsilon_i\sigma_i)
 =2\sum_{\substack{J\subseteq K_0\\ |J|\text{ even}}}\varepsilon_J\sigma_J.
$$

The first product detects the missing pattern, the second its reversal. The
coefficients in the sum add to zero, since all plus signs also miss this
nonconstant pattern. Multiply by $\sigma_{E\setminus K_0}$, subtract from the
zero sum of coefficients, weight and add over cuts. We get

$$
\sum_{\substack{J\subseteq K_0\\ |J|\text{ even}}}
\varepsilon_J M_{(E\setminus K_0)\cup J}=0.
$$

The coefficient of $M_E$ is $1$ or $-1$. The other seven terms involve smaller
sets. This determines all $M_E$ by induction.

For nonempty $I$, **twice the average** of $M_E$ over all even subsets of $I$
equals $W(I)$. A cut leaving $I$ together contributes nothing. For a cut
splitting $I$, choose two members who disagree. In each even subset, remove each
of these two members if present and add each if absent. This pairs each even
subset with one of opposite sign. Exactly half contribute the weight of that
cut.

Write $A\mid S\setminus A$ for the cut with $A$ on one side and everyone else on
the other. Finally, for a nonempty proper subset $B$ of $S$, the cuts missed by
$S\setminus B$ have exactly one side contained in $B$. Hence

$$
W(S)-W(S\setminus B)=
\sum_{\varnothing\ne A\subseteq B}a_{A\mid S\setminus A}.
$$

Start with singletons and subtract what is already known for smaller sets. This
determines every weight.

#### 5.2 Why all the pair requirements are compatible

We still owe a proof that nonnegative weights exist. Imagine giving everyone
scores as in Lemma 1. Sort them. Give each division between consecutive scores
the difference of those two scores. For any pair, adding the differences where
they disagree gives exactly the absolute difference of their scores. We need a
way to average such lists so that **every** pair has the right average.

Choose changes $v_1,\ldots,v_k$ with $Q(v_j)=1$ and $\beta(v_j,v_l)=0$ for
$j\ne l$. Keep adding changes until

$$
Q(u)=\sum_j \beta(u,v_j)^2
$$

for every change $u$. Indeed, subtracting $\sum_j \beta(u,v_j)v_j$ from $u$
leaves a remainder whose $Q$ is the difference between the two sides. If
positive, divide the remainder by its measure to get the next change. The
changes are independent. In a combination giving zero, applying $\beta$ with any
chosen $v_j$ shows that its coefficient must be zero. Since the last entry of
each change is determined by the others, the process stops after at most $|S|-1$
steps, where $|S|$ counts the individuals. A null remainder contributes nothing
to any score.

We will average over random choices of the coefficients. A **probability
density** gives probabilities by integration. For example, the probability of
landing in an interval is the integral of the density over that interval. Use
the **standard normal** density $e^{-x^2/2}/\sqrt{2\pi}$. Take one sample $G_j$
for each change. Choose the samples independently, meaning the density for the
whole list is the product of their densities. Put $v=\sum_j G_j v_j$. Write
$\mathbb E$ for the average obtained by integrating against that product.

Each score difference $s_i-s_l$ is a sum of these samples with coefficients
$\beta(e_i-e_l,v_j)$. Its distribution is that of a single standard normal
multiplied by the square root of the sum of the squared coefficients, here
$d(i,l)$. To see the rule for two samples, integrate the product of their
densities for $aG_1+bG_2=z$. Completing the square in the integration variable
gives the density $e^{-z^2/(2(a^2+b^2))}/\sqrt{2\pi(a^2+b^2)}$ when $a^2+b^2>0$.
Repeated application gives the general rule.

Every pair of distinct individuals has positive difference, so each score
difference has a density. The probability that any two scores tie is zero.
Integrating $|x|$ against the standard normal density gives $\sqrt{2/\pi}$.
Multiply the consecutive differences by $\sqrt{\pi/2}$ and take their average
contributions to each cut. The pair totals are now exactly right. Every possible
strict cut occurs with positive probability, since its strict inequalities
persist under small changes of the coefficients and the joint density is
everywhere positive. This proves Theorem 2. $\square$

The same addition of consecutive differences gives

$$
W(I)=\sqrt{\pi/2}\ \mathbb E\left[\max_{i\in I}s_i-\min_{i\in I}s_i\right].
$$

Each score has average zero. Their **covariance**, the table of average products
$\mathbb E[s_i s_j]$, is $K$ by the expansion in the $v_j$. Symmetry makes this
formula $\sqrt{2\pi}\,\mathbb E\max_{i\in I}s_i$. This identifies the total
weight for this choice of weights with the formula using normally distributed
scores in
[OpenAI, Arithmetic tensor geometry, §2](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf).
Subtracting one common reference score leaves all the differences unchanged. The
covariance after subtraction is exactly the formula in §4.1.

**The planar formula.** In the drawing supplied by the
[representation theorem](../space/formalized.md#26-proof-of-the-forward-representation-t1),
each score is a linear function of position, up to a common constant. Indeed,
$\beta$ is the ordinary sum of products of corresponding coordinates of the two
changes, by expanding squared lengths. Thus a threshold in Lemma 1 separates the
marks by a straight line in a planar drawing.

Take a nonempty set $I$ in that plane. Its **convex hull** is the smallest
region containing its marks and the segment between any two points of the
region. If the marks are not all on one line, the boundary is a polygon. Walk
once around its edges. Each cut splitting $I$ changes sides exactly twice on
this walk. Its line meets the boundary twice by convexity and misses every
vertex by strictness. A cut keeping $I$ together changes sides zero times.
Replace each edge length by its sum of separating weights from Theorem 2. The
perimeter therefore counts each contributing weight twice, just as in Figure 46.
Consequently

$$
W(I)=\tfrac12\,\operatorname{perimeter}(\operatorname{conv} I),
$$

where $\operatorname{conv} I$ denotes that hull. For collinear marks a cut
splits $I$ exactly when it separates the two extreme marks, so $W(I)$ is their
distance. For a single mark it is zero. This proves the geometric formula of
[Arithmetic tensor geometry, §1.1](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#page=2)
directly from the pair equations and the divisions allowed by [Similarity]. No
averaging is needed for this step.

#### 5.3 What fails if all seven divisions occur?

Give four individuals $Q(u)=\sum_i u_i^2/2$. Every pair differs by one unit.
Every division occurs by Lemma 1, since subtracting the mean from any proposed
list of scores and doubling gives a change realizing those scores up to a common
constant.

Give each of the four divisions leaving one person alone weight $1/2$ and the
others zero. Every pair disagrees twice, for a total of one. Or give just the
three two-against-two divisions weight $1/2$ each. Again every pair disagrees
twice. But sharing among all four costs two by the first rule and only $3/2$ by
the second. Even requiring positive weights everywhere would allow different
mixtures of the two rules. The averaging in §5.2 still works. The pair
requirements alone have ceased to force its answer.

### 6. How can the Observer find the price?

After finitely many questions, call any complete lawful system agreeing with the
answers so far a **[completion][Records]**.

**Proposition 3.** Given the complete answers and the four-person condition, the
[Observer] can approximate all $W(I)$ to any positive rational error in finitely
many steps. The answers used suffice for that accuracy in every completion
satisfying the condition.

**Proof.** How could the [Observer] ever finish checking that a division is
impossible? Instead search for divisions that actually occur. Try pairs of
distinct lists with positive shares obtained by pairing. Ask everyone and retain
the strict cuts witnessed. At the same time try nonnegative rational weights on
the cuts already found. Increase the bounds on description depths, numerators
and denominators together.

Accept when all the pair totals differ from their measured values by less than a
chosen rational $\eta>0$. The comparisons in §4.1 test both bounds, using
positivity for a nonpositive lower bound. Theorem 2 supplies real weights and
Lemma 1 supplies finite witnesses for the cuts they use. Sufficiently close
rational approximations pass all the strict tests.

Return the trial totals. In any compatible completion the trial uses only
permissible cuts. Compute the trial values of $M_E$ by adding the trial weights
for cuts that put an odd number of members of $E$ on each side. These values
obey the same equations in §5.1 as the true totals, whichever divisions are
missing in that completion. Pair errors are below $\eta$. Each further equation
adds at most seven earlier errors, so every error in $M_E$ is at most
$7^{|S|}\eta$. Twice the average has error at most $2\cdot7^{|S|}\eta$. Choose
$\eta$ small enough for the requested accuracy. The empty group costs zero.
$\square$

The proof reasons about all the answers together, using real arithmetic and
probability. The construction asks finitely many
[Similarity questions][Similarity] and does rational arithmetic. Both the
questions and the calculations finish, as [Construction Reasoning] requires. It
need never identify a missing division.

### 7. How much must the two groups share?

In Figures 58–59 each hiker could tell which line we drew. To calculate with
these pictures, write **0 for the lower line** and **1 for the upper line**.
List the three marks in the order Alice, Bob, Carol. Figure 58 becomes 000,
Figure 59 becomes 111 and the impossible drawing in Figure 60 becomes 001. The
digits name the line each person identifies. For instance, Carol's yes and
Alice's no both give 0.

This works for any two questions and any set of people whose answers differ
between them. For each such person independently label the first answer 0 and
the second 1. On any nonempty subset of these people the resulting combinations
are exactly the all-zero and all-one lists. Conversely, a person with the same
answer in both cases cannot distinguish them by any function of that answer.

How special were the three hikes in Figures 51–52? We kept the four-hour hike
fixed and changed the other hike. We can do this for **every** Similarity cut.

**Lemma 2.** For any Similarity cut there are three [Collections][Collection]
$P,U,V$ with full lists such that asking everyone whether they favor $P$ over
$U$ and then whether they favor $P$ over $V$ gives the chosen cut both times.
Every answer is strict and everyone switches sides with respect to $P$.

**Proof.** By Lemma 1 choose full offers $X,Y$ giving the cut. Let $P$ be their
midpoint and put $v=X-P$, so $Y=P-v$. For person $i$ put $b_i=\beta(e_i-P,v)$.
The squared difference to $Y$ minus that to $X$ is $4b_i$, so every $b_i$ is
nonzero.

Pair each offer with $P$ repeatedly. After $k$ rounds the offers are $U=P+t v$
and $V=P-t v$ with $t=2^{-k}$. These are full lists and every question passes
[Participation]. Compare each offer to $P$ itself.

$$
\begin{aligned}
Q(U-e_i)-Q(P-e_i)&=t^2Q(v)-2t b_i,\\
Q(V-e_i)-Q(P-e_i)&=t^2Q(v)+2t b_i.
\end{aligned}
$$

There are finitely many people, so we can halve $t$ until $tQ(v)<2\min_i |b_i|$.
The two expressions now have opposite signs for everyone. Those who originally
favored $X$ favor $U$ over $P$ and $P$ over $V$. Those who favored $Y$ do the
reverse. $\square$

Thus [Similarity] supplies two patterns of answers that give a shared bit on any
nonempty set of readers. Choosing the questions and which digits to use
specifies the table. The geometry tells us how to group its indices.

Use the horizontal division from Figure 63 to make a table. Let Alice's and
Bob's digits together label the rows and Carol's digit label the columns. Put a
1 in a cell if the combination occurs and a 0 otherwise. With only Alice and Bob
as readers the two questions yield 00 and 11. A dash stands for Carol's hollow
point in both cases. We get

$$
\begin{array}{c|c}
AB & -\\ \hline
00 & 1\\
11 & 1
\end{array}
$$

Now fill in Carol's point as in Figure 64. Her digit distinguishes the two
columns.

$$
\begin{array}{c|cc}
AB\,\backslash\, C & 0 & 1\\ \hline
00 & 1 & 0\\
11 & 0 & 1
\end{array}
$$

We omitted rows 01 and 10 because neither question gives Alice and Bob different
digits. The first table has one independent column. The second has two. This is
the change in rank that we counted as one bit. On a question separating Alice
from Bob, each group already has a reader who can distinguish the two outcomes,
so the rank is two in both cases.

In the second table the row 11 stands for two separate answers. We could label
the same entry by giving Alice's answer, Bob's answer and Carol's answer
separately. Each label that varies is an **index**. Its **size** is the number
of possible values. A **tensor** is a table of numbers with any number of
indices. We'll also call it an **array**. For instance, the three-index tensor
for Figures 58–59 has a 1 at 000 and 111 and a 0 at each of the other six
combinations.

Assign each index to a reader. A reader may treat a list of indices as one
index. A reader with no indices has just one possible list, the empty one.

We allow a reader to make new entries by taking linear combinations over that
reader's index, with the same coefficients for every fixed choice of the other
indices. This operation is a **linear map**. Applying one such map per reader is
called a **restriction**. We allow real or complex coefficients.

Can a reader test whether two bits agree? If the reader holds both, keep the
entries with equal bits and discard the others. The coefficients are 1 for 00
and 11 and 0 for 01 and 10. If different readers hold the bits and each reduces
their index to one value, write $a_i$ for the first reader's coefficient on
answer $i$ and $b_j$ for the second's on answer $j$. Applying both maps gives
the coefficient $a_i b_j$. All columns of this table are multiples of the same
list $(a_0,a_1)$, so its rank is at most one. The desired table has rank two.
This is why we specify who holds each index.

Now take any tensor $T$. For a Similarity cut $C$, let the readers favoring one
alternative supply the row indices and those favoring the other supply the
column indices. This makes a matrix $M_C(T)$, called a **flattening** of the
array $T$. Write $r_C(T)$ for its rank.

Why rank? Allow all readers on each side to work jointly for a moment. If the
sides start with one common index of size $k$, its equality table is the
**identity matrix** $I_k$, with a 1 wherever the row and column labels agree and
zeros elsewhere. Write $U,V$ for the tables of coefficients of the two maps.
Swapping rows and columns of $V$ gives the **transpose** $V^{\mathsf T}$. To
multiply two matrices, pair a row of the first with a column of the second,
multiply corresponding entries and sum. This gives the entry with those row and
column labels. Applying the maps gives $U I_k V^{\mathsf T}$, of rank at most
$k$. Conversely, select $r$ independent columns of a matrix of rank $r$ and use
them as $U$. Put the coefficients expressing each column in terms of those
selected into $V^{\mathsf T}$. This produces the matrix with $k=r$. Rank is
exactly the smallest size of a shared index sufficient under this extra
permission. Keeping the individual readers separate can only make the task
harder.

Count a rank of two as one bit. To charge one more bit each time rank doubles,
use the base-two logarithm $\log_2 r$, the number $x$ for which $2^x=r$. For a
nonzero array $T$ add these charges with the weights from §5 to define its price
$F(T)$.

$$
F(T)=\sum_C a_C\log_2 r_C(T).
$$

A restriction multiplies the matrix on the left and right by the maps grouped on
the respective sides, with one side transposed. It cannot increase rank. To
combine two arrays, keep every combination of their indices. Multiply the
entries selected in the two arrays and group the indices belonging to each
reader. This operation is the **tensor product**, written $\otimes$. For
example, a reader of two independent bits has four possible labels in the
product, 00, 01, 10 and 11. On a cut this pairs the row indices and the column
indices in just the same way. Its rank is the product of the ranks. Indeed, row
and column operations reduce each matrix to an identity matrix with zeros
elsewhere. Doing the same operations on the matching indices of the product
gives one independent row for each pair of surviving rows. Thus $F$ cannot
increase under restrictions with nonzero output and adds on products.

Why logarithms? If the charge depends only on positive integer rank, is
nondecreasing, adds on multiplying ranks and charges one for rank two, it must
be $\log_2 r$. Trap $r^n$ between $2^k$ and $2^{k+1}$, apply the charge and
divide by $n$. The resulting interval of length $1/n$ contains both answers for
every $n$.

#### 7.1 Who has to agree with whom?

Suppose the readers in a nonempty set $I$ share one index with $d$ possible
values. For each value $j$, let $e_j$ denote the list of length $d$ with a 1 in
position $j$ and zeros elsewhere. The table allowing exactly the combinations in
which their values match is

$$
D_I(d)=\sum_{j=1}^d\bigotimes_{i\in I}e_j.
$$

Give every other reader just one index value. A **wire** is the case of two
readers. A **binary wire** shares one bit. A cut splitting $I$ sees an identity
matrix of order $d$ after zero rows and columns are discarded. A cut leaving $I$
together sees rank one. It follows that a product $Y$ of independent shared
indices has the following price. The label $\nu$ identifies one shared index,
$I_\nu$ lists its readers and $d_\nu$ counts its possible values. Write $w(Y)$
for this sum.

$$
Y=\bigotimes_\nu D_{I_\nu}(d_\nu),\qquad
F(Y)=\sum_\nu W(I_\nu)\log_2 d_\nu=:w(Y).
$$

This is the price of a product of shared indices in the arithmetic tensor
geometry paper cited in §5.2. Here the word **arithmetic** refers to the
calculations we allow on the entries, including which fractions and remainders
we can use. In particular a wire of size $d$ between $i$ and $j$ contributes
$d(i,j)\log_2 d$. We call the sum of these contributions the **wire price** of a
product of wires.

For one bit the cuts that separate Carol from both Alice and Bob contribute
twice to $d(A,C)+d(C,B)$ and nothing to $d(A,B)$. Each cut separating Alice from
Bob contributes equally to both totals. Thus adding Carol as a reader costs

$$
W(\{A,B,C\})-d(A,B)
=\frac{d(A,C)+d(C,B)-d(A,B)}{2}.
$$

Each cut already separating A from B was paid for. The difference counts exactly
the cuts isolating Carol in the triple, just as in Figure 64. When all three
pair measures are one, a product of wires restricted to $n$ independent bits
shared by all three readers must cost at least $3n/2$. Two binary wires from A
to B and C suffice for one bit. At A keep the two indices only when equal and
output their common value, discarding the entries where the two bits differ. The
lower bound alone does not decide the best rate for many bits.

#### 7.2 What more can the Observer measure?

For any nonzero array given by rational entries, even one with no such product
description, $F$ can be approximated by finite requests. Compute each rank by
subtracting rational multiples of rows to leave only independent nonzero rows.
Approximate each weight by the subtraction in §5.1 from the answers of §6, using
all abstract cuts, including those of weight zero. This involves finitely many
additions and subtractions with known integer coefficients. For $\log_2 r$,
count the doublings needed to bracket $r^n$ as above. Refine all the rational
intervals until the interval for the sum has the requested width. This
terminates by convergence of each of finitely many terms. It never requires
deciding whether a weight is zero.

### 8. Why does arithmetic enter?

Section 7 priced exact agreement. Could we pay less if we allowed mistakes in
the table? Consider a single entry that should be 1. Adding a multiple of two
leaves an odd integer. Even if we also add a number smaller than 1 in absolute
value, the entry cannot become zero. Every odd integer is at least one unit away
from zero.

For a matrix we want many independent rows to survive together. A small error
can be concentrated on a few rows and the divisible error can have enormous
entries everywhere. Here is the argument of
[OpenAI, Arithmetic tensor geometry, Theorem 2.1](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#nameddest=theorem.2.1)
in a form that gives a direct bound on the price.

Let $Y$ be the product in §7.1. We propose to produce $Z$ and allow two errors.
The entries of the first error $G$ must be integer multiples of $2^q$ for an
integer $q\ge1$. The entries of $Z$ may have denominator $2^b$ for an integer
$b\ge0$. The second error $E$ must be small compared with $Y$. Measure the size
of an array $T$ by the square root of the sum of squared absolute entries,
called its **Frobenius norm** $\|T\|_F$. Choose a fraction $0\le\epsilon<1$. Our
requirements are

$$
Y=Z+G+E,\qquad
2^b Z,\ 2^{-q}G\ \text{have integer entries},\qquad
\|E\|_F\le\epsilon\|Y\|_F.
$$

Define

$$
c=(1-\epsilon^2)
\frac{q-\log_2(1+\epsilon/\sqrt{1-\epsilon^2})}{q+b}.
$$

**Proposition 4.** For $c>0$, if a single product of wires of total price $L$
gives $Z$ by restriction, then

$$
L\ \ge\ F(Z)\ \ge\ w(Y)-W(S)\log_2(1/c).
$$

**Proof.** Fix a cut $C$. An index **crosses** the cut if it has readers on both
sides. Let $r$ be the product of the numbers of values of those indices, so
$r=r_C(Y)$. Fix all the index values internal to either side. Among rows and
columns with agreement on each side, the remaining test matches the tuples of
crossing values. It gives a smaller table, or **block**, equal to $I_r$. Varying
the internal values gives disjoint blocks containing all the ones of $Y$, each
block contributing $r$ to the squared norm. Some block therefore has error $E_0$
with $\|E_0\|_F^2\le\epsilon^2r$.

Use subscripts 0 for the parts of $Z$ and $G$ in this same block. Put
$B=I_r-E_0=Z_0+G_0$ and let $s$ be its rank. We need two estimates. First, how
many independent rows could the small error have cost us? Second, how much of
the surviving rank has to come from $Z$?

For the first estimate take $r-s$ independent lists $x$ satisfying $xB=0$. These
are independent ways to combine the $r$ rows to get zero, one for each row
outside a choice of $s$ independent rows. Each satisfies $xE_0=x$.

For real lists write $[x,y]=\sum_i x_i y_i$. We can arrange $[x,x]=1$ for each
chosen list and $[x,y]=0$ for distinct chosen lists. Process them in order. From
the next list $z$ subtract $[z,x]x$ for each list already processed, then divide
the remainder by the square root of the sum of its squares. Independence keeps
that sum positive.

For any column $z$ of $E_0$ we now have $\sum_x[x,z]^2\le [z,z]$. Subtract
$\sum_x[x,z]x$ from $z$ and expand the sum of squares of what remains to see
this. Summing over columns gives

$$
r-s=\sum_x [xE_0,xE_0]\le\|E_0\|_F^2\le\epsilon^2r.
$$

For the second estimate we use the **determinant** of a square table, one with
as many rows as columns. Select one entry in each row and each column and
multiply. Add these products over all selections, reversing the sign for each
pair of rows whose selected columns are in reverse order. The result is linear
in each row and changes sign when two rows are exchanged. Repeated rows
therefore give zero. Subtracting a multiple of another row leaves the
determinant unchanged. By eliminating entries one column at a time, a square
table has nonzero determinant exactly when its rows are independent.

Choose $s$ independent rows of $B$ and then $s$ independent columns on those
rows. Call the resulting table $U$ and its nonzero determinant $D$. Write
$R=r_C(Z)$. Expand the determinant by choosing each row from $Z_0$ or $G_0$.
More than $R$ rows from $Z_0$ force a dependence. With $j\le R$ such rows, the
term is an integer multiple of $2^{q(s-j)-bj}$. Hence the nonzero sum satisfies

$$
2^{qs-(q+b)R}\le |D|.
$$

We also have $\|U\|_F\le\sqrt s+\epsilon\sqrt r$ since the selected part of the
identity has at most $s$ ones. Apply the same row subtractions as above to $U$,
using a normalized copy of each processed row for subsequent subtractions but
keeping the unscaled rows $y$ in the table. These subtractions preserve $D$ and
only decrease or preserve the sum of squares. The resulting table times its
transpose has entries $[y,y]$ where the row and column numbers match and zero
elsewhere. Its determinant is $D^2$, since transposing preserves the determinant
and determinants multiply. The latter rule follows by expanding the rows of a
product in terms of the rows of the second matrix. Only reorderings of those
rows survive, with signed coefficients summing to the determinant of the first
matrix.

The product of positive numbers is at most their average raised to their count.
Apply this to the $s$ numbers $[y,y]$ to obtain

$$
|D|^2=\prod_y [y,y]\le(\|U\|_F^2/s)^s
\le(1+\epsilon\sqrt{r/s})^{2s}.
$$

Taking logarithms and using $s\ge(1-\epsilon^2)r$ gives

$$
R\ge\frac{s}{q+b}\bigl(q-\log_2(1+\epsilon\sqrt{r/s})\bigr)\ge cr.
$$

In particular $Z$ is nonzero. Multiply the logarithmic rank bound on each cut by
its weight and add. Every cut splits $S$, so the total penalty is
$W(S)\log_2(1/c)$. Monotonicity under restriction gives the first inequality.
$\square$

For example, take $b=0$, $q=1$ and $\epsilon=0$, so $E=0$. Then $c=1$.
Arbitrarily large even corrections to the entries cannot buy any reduction in
wire price. More generally, write $Y^{\otimes n}$ for the product of $n$ copies
of $Y$. A fixed $c>0$ costs at most a constant in this lower bound, however
large $n$ becomes.

Here the fractions and powers of two concern the entries of the tables as
written. The halves in [Collection] descriptions came from
[giving both members equal shares][Equal Contribution]. These are separate uses
of arithmetic. In the determinant argument we could replace 2 in both entry
conditions by any integer $h\ge2$ and take logarithms base $h$ in the definition
of $c$. The wire price could still be in bits.

### 9. What changes when we add two tables?

Proposition 4 starts with a single product of wires. If we add several tables,
can the price of the result tell us how much the most expensive term costs?
First consider a sum in which every reader can tell which term was used.

Return to Figure 49, where every pair differs by one unit. Suppose we have two
alternatives, a size-$d$ wire AB and a size-$d$ wire BC. In each alternative the
third reader has a single fixed value. Write $D_{AB}$ for $D_{\{A,B\}}$ and
likewise for $D_{BC}$. Give every label at every reader a tag saying which
alternative it belongs to. Keep the entries of each table on its own labels and
put zero wherever the tags disagree. This is the **direct sum**, written
$\oplus$. The two tables occupy separate blocks even at the reader with a single
fixed value in one alternative.

Each cut has weight $1/2$. On the cut isolating A the two ranks were $d$ and 1.
On the cut isolating B they were $d$ and $d$. On the cut isolating C they were 1
and $d$. Matrix ranks add on disjoint blocks. The value of the direct sum is
therefore

$$
F(D_{AB}(d)\oplus D_{BC}(d))
=\log_2(d+1)+\tfrac12\log_2(2d).
$$

Each alternative cost $\log_2 d$. The excess grows without bound. Taking the
more expensive alternative separately at each cut can select a different wire
each time.

In an **ordinary sum** the tables have the same labels. We add matching entries,
so a label alone no longer tells us which term was used. Such sums occur in the
error calculation of §8. Suppose the sum $G$ has the required divisibility and
can be written $G=Y+A+R$, where $R$ is small and $A$ is a sum of inexpensive
terms. Then $Y=(-A)+G-R$. If we approximate $-A$ by an array with denominators
dividing a power of two and include the approximation error in the small error,
we have the equation of §8. But now we need to bound a sum of products.

Here is one source of those sums. A number is **algebraic** if it solves a
nonzero polynomial equation with integer coefficients. For example, both
$\sqrt{2}$ and $-\sqrt{2}$ solve $x^2-2=0$. We can interpret expressions in
$\sqrt{2}$ by using either root throughout. More generally, a **complex
interpretation** assigns complex values to a system of algebraic numbers while
preserving sums, products and rational numbers. Adding the values of an
expression over all such interpretations of a fixed system gives its **trace**.
For $1+\sqrt{2}$ in this example the trace is $(1+\sqrt{2})+(1-\sqrt{2})=2$.

[Arithmetic tensor geometry, §1.3](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf)
uses this addition on the entries of a tensor. Each interpretation supplies one
term of the sum.

#### 9.1 How a rule for direct sums bounds ordinary sums

For this bound we want a measurement that adds on tensor products and cannot
increase under restriction, just as $F$ does. We also want a rule for direct
sums that depends only on the measurements of the individual terms and the price
of sharing a bit among all readers. Write $W=W(S)$ for that price. It is
positive because it is at least the price for our unit pair.

Under the four-person condition the papers cited below supply such a measurement
$H$ on nonzero tensors. It agrees with $w$ on products of shared indices. For
$m$ nonzero tensors $T_1,\ldots,T_m$ with separate blocks at every reader, its
**direct sum law** is

$$
2^{H(T_1\oplus\cdots\oplus T_m)/W}
=\sum_{k=1}^m 2^{H(T_k)/W}.
$$

For our three readers this gives $\log_2 d+3/2$ for the two alternatives
together. Subtracting this from the cut calculation gives
$\log_2((d+1)/(2\sqrt d))$, positive for $d>1$.

An ordinary sum using common indices is a restriction of the direct sum. At each
reader send the labels in each block to the corresponding common labels.
Consequently for a nonzero sum of nonzero tensors,

$$
H\left(\sum_k T_k\right)\le \max_k H(T_k)+W\log_2 m.
$$

A measurement with these properties is called a **spectral functional** in
logarithmic units. The papers use a family of them for different sets of
readers. They must give the same value when we include extra readers with only
one possible label. The existence of such a family and its values on shared
indices are substantial results of
[Euclidean geometry in the asymptotic spectrum of tensors, Theorems 1.1 and 5.3](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf).
Controlling the two errors requires a further result.
[Arithmetic tensor geometry, Theorem 1.1 and Corollary 1.2](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#nameddest=theorem.1.1)
gives that control by taking the least upper bound of the values supplied by the
families in that theorem. Write $o(n)$ for any quantity whose ratio to $n$ tends
to zero. For fixed $Y$, take target $Y^{\otimes n}$ with $\epsilon_n\to0$ and
$b_n/q_n\to0$ in §8. If $Z_n$ is a sum of $2^{o(n)}$ restrictions of wire
products, some product must cost at least $nw(Y)-o(n)$. This is a result we use
for comparison. Proposition 4 does not prove it.

### 10. Which counts survive division?

In Figure 67 the lower line has twelve marks and the upper line one. With the
labels of §7 these are twelve occurrences of 000 and one of 111. In §7 we put a
1 at each allowed combination of answers. Suppose instead that we put the
**count** there. The second table of §7 becomes

$$
\begin{array}{c|cc}
AB\,\backslash\, C & 0 & 1\\ \hline
00 & 12 & 0\\
11 & 0 & 1
\end{array}
$$

Its two columns are independent. Counting modulo two replaces 12 by 0, so only
one nonzero column remains. Counting modulo five replaces 12 by 2, so the two
columns remain independent.

For the general case give each reader in $S$ an index with the same $d$ possible
values. The entries where all indices agree form the **diagonal**. Write nonzero
integers $m_1,\ldots,m_d$ there and zeros everywhere else.

$$
T=\sum_{j=1}^d m_j\bigotimes_{i\in S} e_j.
$$

A **prime** $p$ is an integer greater than one with no positive divisors other
than one and itself. Counting **modulo $p$** means keeping only the remainder
after division by $p$. Every cut has rank $d$ over the real numbers. To find the
**rank modulo $p$** we do arithmetic with these remainders. On a diagonal we
just count the entries left nonzero, since each is the only nonzero entry in its
row and column. For 12 and 1 the rank drops to one exactly at the primes 2
and 3. We can halve twelve twice, first to six and then to three. We can divide
it by three only once. Can one measurement see how far down the divisibility
goes?

Fix one prime $p$. Call the measurement for this prime **local**, and write it
as $P_{p,\lambda}$, where the positive number $\lambda$ sets how much each
factor of $p$ counts. We use the rules of
[Simultaneous adelic comparison and arithmetic tensor geometry, Definitions 1.1–1.2 and Theorem 1.3](https://github.com/openai/math/blob/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/paper.pdf).
We express all logarithmic values in bits. Let $v_p(m)$ count the factors of $p$
in $|m|$ and put $|m|_p=p^{-v_p(m)}$. For a nonzero integer $m$ viewed as a
table with a single entry, the two measurements give $H(m)=0$ and
$P_{p,\lambda}(m)=\lambda\log_2|m|_p$. For maps with rational coefficients the
local rule guarantees that the value cannot increase if no denominator in lowest
terms is divisible by $p$.

Our array is a direct sum of $d$ blocks, each containing a single entry. Within
a single block each reader has only one index value. We can remove or restore
such a one-value index by maps with coefficient one. The block therefore has the
same value as its single entry. Applying the same direct sum law to both
measurements forces

$$
H(T)=W\log_2 d,\qquad
P_{p,\lambda}(T)=W\log_2\left(\sum_{j=1}^d |m_j|_p^{\lambda/W}\right).
$$

Use the three equal pair differences of Figure 49 and the counts of Figure 67.
For this example take $\lambda=W=3/2$. At 2 the sum inside the logarithm is
$1+1/4$. At 3 it is $1+1/3$. Elsewhere it is 2. Increasing $\lambda$ drives each
divisible entry's contribution toward zero. The sum inside the logarithm tends
to the rank modulo $p$.

Call $H(T)-P_{p,\lambda}(T)$ the **loss at $p$**. It measures how much the value
falls when we account for the factors of $p$ in the entries.

**Proposition 5.** On these diagonals the total loss over all primes satisfies

$$
0\le\sum_p\bigl(H(T)-P_{p,\lambda}(T)\bigr)
\le\frac{\lambda}{d}\sum_{j=1}^d\log_2|m_j|
\le\lambda\log_2\|T\|_F.
$$

**Proof.** Each local sum is at most $d$ and equals $d$ outside the primes
dividing the entries. For positive numbers the average is at least the product
raised to the reciprocal of the number of terms. Taking minus $W$ times the
logarithm gives

$$
H(T)-P_{p,\lambda}(T)
\le\frac{\lambda}{d}\sum_j v_p(m_j)\log_2 p.
$$

Now sum over primes and factor each integer. Finally every $|m_j|$ is at most
$\|T\|_F$. $\square$

With a single entry the loss is exactly $\lambda\log_2|m_1|$ by factoring the
integer. With several entries we have compared all primes using the same
factorization and an inequality of averages.

A general array may admit no common list of blocks with a single entry each. The
simultaneous theorem cited above treats arrays whose entries are **algebraic
integers**. This means each entry solves a polynomial equation with integer
coefficients in which the highest power has coefficient one. The theorem
supplies one $H$ and a rule for randomly choosing a local measurement at each
prime. These choices work across all such arrays and all positive values of
$\lambda$. The theorem bounds the sum of the average losses using the
logarithmic sizes averaged over the complex interpretations of the entries. On
our diagonals the rules already force every local value.

### 11. What do the other papers use?

Start with two questions about a calculation. Who can read each index? Which
[Similarity questions][Similarity] put its readers in different groups? The
first tells us which operations a single reader can perform. The second tells us
which ranks the shared index must supply. A further choice matters for sums. Who
can tell which term of a sum was used? Each such term is called a **summand**.

- [Adelic comparison for tensors and Hodge filtrations, Theorem A.1](https://github.com/openai/math/blob/main/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/paper.pdf)
  compares local losses for arrays whose entries come from a common system of
  algebraic numbers.
  [Monodromy and algebraic relations among periods](https://github.com/openai/math/blob/main/preprints/Monodromy-and-algebraic-relations-among-periods-December-11-2026/paper.pdf)
  uses that comparison when several tests must work with the same two
  interpretations of the numbers.

- [The abc conjecture](https://github.com/openai/math/blob/main/preprints/The-abc-conjecture-December-11-2026/paper.pdf)
  uses four readers. Two hold matrix indices and two receive copies of other
  indices. The construction controls which readers get to read the choice of
  summand. This is precisely the distinction between a sum and a choice made
  visible everywhere in §9.
- [Simultaneous adelic comparison and arithmetic tensor geometry](https://github.com/openai/math/blob/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/paper.pdf)
  uses the cost of copying readable labels to compare different ways of
  recording functions of an input. Its measurements enter
  [The Erdős–Mollin–Walsh conjecture and gaps in powerful progressions](https://github.com/openai/math/blob/main/preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026/paper.pdf).

The two ties in Figures 17 and 18 put Carol at the committee's midpoint.
Changing one of them gave us a triangle. It also let us offer four hours against
three and then against five. The hikers' own answers gave us the shared bit in
Figures 58–59. That's how Carol's booking alone told us to pick up Alice and Bob
at noon.

The geometry explains the extra half unit in Figure 66. Every division that
separates Alice from Bob already counts toward their distance. The remaining
division leaves Carol alone. Her answer distinguishes the two questions on that
side. In the plane the same counting argument around the boundary gives half the
perimeter for any number of readers. Section 7 proves that this quantity bounds
what we can build with separate linear maps at the readers. The comparisons
determine the geometry. The permitted calculations specify the problem to which
we apply it.

[Observer]: ../space/space_from_reason_alone.md#2-the-observer
[Similarity]: ../space/space_from_reason_alone.md#5-similarity
[Universal Similarity]: ../space/space_from_reason_alone.md#6-universal-similarity
[Collection]: ../space/space_from_reason_alone.md#7-collection
[degree of Difference]: ../space/space_from_reason_alone.md#9-degree-of-difference
[Transitivity]: ../space/space_from_reason_alone.md#24-transitivity
[Selection]: ../space/space_from_reason_alone.md#25-selection
[Nesting]: ../space/space_from_reason_alone.md#26-collections-of-collections
[Similarity of Collections]: ../space/space_from_reason_alone.md#27-similarity-of-collections
[Participation]: ../space/space_from_reason_alone.md#28-participation
[Agreement]: ../space/space_from_reason_alone.md#29-agreement
[Equal Contribution]: ../space/space_from_reason_alone.md#30-equal-contribution
[Uniqueness of Collections]: ../space/space_from_reason_alone.md#31-uniqueness-of-collections
[Separation]: ../space/space_from_reason_alone.md#32-separation
[Balance]: ../space/space_from_reason_alone.md#33-balance
[Affinity]: ../space/space_from_reason_alone.md#34-affinity
[Stability]: ../space/space_from_reason_alone.md#35-stability
[Construction Reasoning]: ../space/space_from_reason_alone.md#36-proof-vs-construction
[Records]: ../space/formalized.md#5-records-and-consistency
