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

If two people need to know how a vote turned out, what changes when a third
person needs to know too? Arithmetic tensor geometry studies this kind of
question by making a table of which answers can occur together. We show how the
same numbers that measure differences also measure the cost of sharing a result.
We then ask what happens when the table contains errors.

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
In §3.2 we'll prove why those two answers tell us whether we can offer two plans
that put Alice and Bob on one side and Carol alone on the other.

### 2. Similarity Comparisons for Shared Information

Alice and Bob favor three hours. Carol favors five. That puts Alice and Bob on
one side and Carol alone on the other. Why does that matter if all three need to
know how a vote turned out?

#### 2.1 When a new group needs to know the result of a vote

An **[Observer]** can make
[decisions](../space/space_from_reason_alone.md#22-the-nature-of-truth). For the
vote, think of Alice, Bob and Carol as separate Observers. Each makes their own
decisions. Those decisions coexist, with no location in space and no order in
time.

<!-- keep-instructions-with-figures -->

A club votes on a proposal, or **motion**, to change its meeting day. Ask Alice
and Bob, “Did the motion pass?” Use 1 for yes and 0 for no.

![Alice and Bob both answer 1 for passed. Carol is not asked.](figures/passed_two.svg)

_Figure 33: Alice and Bob both say the motion passed._

What if the motion failed? Both would answer 0.

![Alice and Bob both answer 0 for failed. Carol is not asked.](figures/failed_two.svg)

_Figure 34: Alice and Bob both say the motion failed._

Write Alice's answer first and Bob's second. Then 01 means Alice says the motion
failed and Bob says it passed. That's a disagreement.

A **bit** has two possible values, 0 and 1. For Alice and Bob to **share one
bit**, both values must be possible and their answers must match. That allows 00
and 11 and rules out 01 and 10. Call anyone who needs to know the value of the
bit a **reader**.

What if Carol is a reader too? If Alice and Bob say the motion failed, Carol
must say it failed too.

![Alice, Bob and Carol all answer 0 for failed.](figures/failed_three.svg)

_Figure 35: All three say the motion failed._

If the motion passed, all three must say it passed. Carol can say it passed even
if she voted against it.

![Alice, Bob and Carol all answer 1 for passed.](figures/passed_three.svg)

_Figure 36: All three say the motion passed._

The requirement that the answers match comes from arithmetic tensor geometry.
Where does [Similarity] come in? Ask the hikers to choose between two plans. If
nobody ties and each plan has a supporter, the answers divide the hikers into
two groups. We'll call this a **division**. We can now ask whether both groups
need to know the vote result.

Take the four-hour hike from Figure 25, starting at 9 a.m. Pair Alice with Carol
to make a second plan. Halfway between Alice's two hours and Carol's six is four
hours. Halfway between their starts of 8 a.m. and 9 a.m. is 8:30 a.m.

Both hikes last four hours, so compare just the starts. Alice wants 8 a.m., so
she favors 8:30. Bob wants 10 a.m. and Carol wants 9 a.m., so both favor 9.

Suppose the motion passed and only Alice and Bob need to know. Does each group
have a reader? Yes. Alice is in one group and Bob is in the other.

![Alice favors 8:30 a.m. Bob and Carol favor 9 a.m. Only Alice and Bob need the result.](figures/both_read.svg)

_Figure 37: Alice's group and Bob's group both need the result._

Include Carol as a reader. She favors 9 a.m., just like Bob. Her group already
had to distinguish passed from failed.

![Carol and Bob favor 9 a.m. and both need the same result as Alice.](figures/both_still_read.svg)

_Figure 38: The same two groups need the same one bit between them._

Compare that with the two hikes in Figure 31. Alice and Bob favor X, the
three-hour hike. Carol alone favors Y, the five-hour hike. If Alice and Bob are
the only readers, who in the Y group needs to know the result? Nobody.

![Alice and Bob favor X and need the result. Carol favors Y and is not asked.](figures/one_reads.svg)

_Figure 39: Only the group favoring X needs the result._

With Carol as a reader, someone in the Y group must be able to distinguish
passed from failed too. This is the only kind of division where including Carol
changes what the two groups have to share.

![Alice and Bob favor X and Carol favors Y. All three need the result.](figures/new_reader.svg)

_Figure 40: With Carol as a reader, the two groups must share the bit._

#### 2.2 How Alice's choice helps us measure a difference

<!-- keep-instructions-with-figures -->

We've found the division that matters when Carol becomes a reader. How much does
that division contribute to the cost of sharing the result? We'll need to
measure how different the three hikers are from each other.

Compare Alice's answers in Figures 18 and 24. She tied Carol with the committee
when we asked about starting times. She favored the committee when we included
the length of the hike. What did we learn about how different Alice and Carol
are?

We can express the same comparisons in terms of [degree of Difference]. When
Alice finds the committee more similar to her than Carol, Alice differs less
from the committee than from Carol. A tie means the two differences are equal.

Use the difference between Alice and Bob as one unit. Their committee gives
[each member half the say][Equal Contribution], so it differs from Alice by half
a unit. Section 3.1 shows how to make these measurements with
[Similarity questions][Similarity].

Carol found Alice and Bob equally similar. Write $r$ for the amount by which she
differs from each of them. Alice's comparison now tells us something about that
number. A tie means $r$ is half a unit. If Alice favors the committee, $r$ is
greater than half a unit.

![Alice differs from Bob by one unit and from the committee by half a unit. Carol differs from each member by the same amount r.](figures/committee_differences.svg)

_Figure 41: Does Alice find Carol as similar to her as the committee? If so, $r$
is half a unit._

#### 2.3 How disagreements account for differences between people

<!-- keep-instructions-with-figures -->

Say a division **separates** two people if they are in different groups. Could
we break each pair's difference into parts, one for each division that separates
the pair? When Alice is alone, she disagrees with Bob and with Carol. Can we use
the same number for Alice's part in both differences?

Call the size of a part its **weight**. Two questions that put the same people
together give the same division, so we count it once. If no question can produce
a division, give it weight zero. With three people there are only three
divisions to try. Use $a$ when Alice is alone, $b$ when Bob is alone and $c$
when Carol is alone. We have to find these numbers from the measurements in
Figure 41.

![Alice alone has weight a, Bob alone weight b and Carol alone weight c.](figures/three_divisions.svg)

_Figure 42: Count a division once, however many questions produce it. An
impossible division gets zero._

When do Alice and Bob disagree? When Alice is alone or Bob is alone. So $a+b$
has to give their one unit. When do Alice and Carol disagree? When Alice is
alone or Carol is alone. So $a+c$ has to give $r$. The same reasoning for Bob
and Carol gives $b+c=r$.

![Alice and Bob give a plus b equal to one. Alice and Carol give a plus c equal to r. Bob and Carol give b plus c equal to r.](figures/pair_sums.svg)

_Figure 43: Each division separates two pairs. Its letter appears in both sums._

The last two sums are equal. Take $c$ out of both. That leaves $a=b$. Two equal
parts make up Alice and Bob's one unit, so each is half a unit. That also tells
us what $c$ must be. It is whatever remains of $r$ after we take out half a
unit.

#### 2.4 When sharing a bit with Carol costs more

<!-- keep-instructions-with-figures -->

Go back to the vote. Only Alice and Bob need the result. Write their answers
side by side, Alice's first. We should see 00 if the motion failed and 11 if it
passed. The pairs 01 and 10 would mean they disagree.

Which divisions in Figure 42 put a reader on each side? Exactly the ones that
separate Alice from Bob. These are the divisions where the two sides must agree
on the result. They're also the very divisions whose weights add up to Alice and
Bob's [degree of Difference].

That gives us a way to express the pricing rule from
[Arithmetic tensor geometry, §§1.1 and 2](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#page=7)
using [Similarity]. For one shared bit, **count each division's weight once if
both sides need the result**. Even if several people on each side need the
result, the two sides still have just one result to agree on. Call the sum of
the weights the **price of sharing**. The space axioms let us measure
differences. Using those measurements to price a shared bit is an additional
choice.

For Alice and Bob, Figure 43 gives us $a+b$. We chose their difference as our
unit, so the two halves add up to one unit. We can leave $c$ open for now. The
division that leaves Carol alone keeps Alice and Bob together.

![Alice and Bob disagree on the first two divisions. Each weighs one half.](figures/two_weights.svg)

_Figure 44: Sharing the bit between Alice and Bob costs one unit._

Include Carol as a reader too. Only the division with Carol alone gains a reader
on a side that had none. So the price increases by exactly $c$. Even when $c$ is
zero, we still require Carol's answer to match Alice's and Bob's.

Recall Figure 18. When only the starting time mattered, Alice tied Carol with
the committee. So $r$ is half a unit. Take away half a unit and nothing remains.
That gives $c=0$. When Alice and Bob prefer the same start, Carol prefers it
too. No choice of starting times puts Carol alone on one side.

![The weights are one half, one half and zero. Their sum is one.](figures/committee_price.svg)

_Figure 45: All three can read the bit for a sharing price of one unit._

When the length of the hike mattered too, Alice favored the committee. That
tells us $r$ exceeds half a unit. To see how much Carol could add, suppose we
also learn that each person finds the other two equally similar. Then all three
pairs differ by one unit. Take half a unit out of Carol's one unit and half
remains. That is the contribution of the disagreement we found in Figure 31.

![All three divisions weigh one half. Their sum is one and a half.](figures/equal_price.svg)

_Figure 46: Carol's disagreement adds half a unit to the price._

#### 2.5 How counting in groups can hide a vote result

<!-- keep-instructions-with-figures -->

So far we could always tell a pass from a failure. What if the only thing we get
to see is what's left after counting the results in groups?

Suppose all three readers share the results of thirteen motions. One passed and
twelve failed. Write their answers in a row, Alice first, then Bob, then Carol.
A motion that passed gives 111. One that failed gives 000. Count how often each
row appears.

![The row 111 occurs once and the row 000 occurs twelve times.](figures/motion_tally.svg)

_Figure 47: Two different rows occur._

Remove pairs of identical rows and keep only the remainder. This is called
counting **modulo two**. All twelve failures disappear. The one motion that
passed survives.

![Six pairs use up the twelve failures. Only 111 has a nonzero remainder.](figures/motion_pairs.svg)

_Figure 48: Counting modulo two leaves one row with a nonzero count._

Start again with the original tally. Remove groups of five instead. This is
counting **modulo five**. Two failures remain, so we can still see both kinds of
row.

![Two groups of five leave two failures. One motion that passed and two that failed remain.](figures/motion_fives.svg)

_Figure 49: Counting modulo five preserves both kinds._

The questions that divide the readers stayed the same. What changed was whether
the arithmetic preserved two distinguishable results across a division. Part II
puts these two tests together.

## Part II. From Similarity comparisons to shared values

The hike gave us a way to divide people into groups. The vote gave us a separate
requirement about whose answers must match. We'll first show how to measure the
differences between people and use them to find the weights of the divisions.
Then we'll use tables of allowed answers to explain what those weights tell us
about sharing a value.

We use ordinary algebra and notation for sets. In a few proofs we also use
limits, integration and complex numbers. We'll introduce the rules for working
with tables as we need them.

### 3. What can the answers tell us?

To describe all the questions at once we will use lists of numbers and algebra.
Start with a finite set $S$ of at least three individuals. An individual or a
[Collection] is a
**[participant](../space/formalized.md#3-finite-expressions-and-contributions)**.
The participant being asked is the
**[subject](../space/formalized.md#4-questions-answers-and-distinguishability)**,
written $P$. The other two participants are the alternatives, $X$ and $Y$. The
possible answers are a preference for $X$, a preference for $Y$ and a tie.

For the [Similarity] comparisons, fix one [Observer] who constructs
[Collections][Collection] and asks the questions. In §2.1 we also considered
Alice, Bob and Carol as separate Observers deciding whether a motion passed. We
can vary their answers about the motion while keeping every answer about the
hike fixed.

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

For the three hikers we found a single set of weights in §2.3. To see when the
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

#### 3.1 How to measure a degree of Difference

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
four-hour hikes in Figure 37, pairing Alice with Carol gives the 8:30 start and
pairing the committee $(A,B)$ with Carol gives the 9 a.m. start.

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

#### 3.2 Why two answers settled the question about Carol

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
change of starting time.

More generally a **quadratic form** is a sum of constant multiples of products
$u_i u_j$. Any such form that is nonnegative on changes and positive on
individual differences gives lawful comparisons. Here is how to check the
remaining rules.

- **[Transitivity]** says that a subject who ranks X at least as high as Y and Y
  at least as high as Z ranks X at least as high as Z. Comparing numbers gives
  this immediately.
- Averaging advantages gives [Agreement]. Pairing halves the change from either
  participant to the other. This verifies the two clauses of **[Balance]**
  wherever the questions are allowed. The [Collection] ties its two members. If
  the members are distinguishable, each favors the [Collection] over the other
  member.
- **[Stability]** requires a strict preference for X over Y at P to survive some
  finite replacement of Y. Start with P and repeatedly pair the latest result
  with Y. After $k$ pairings the change from P is $(1-2^{-k})(Y-P)$. Its measure
  tends to $N(Y-P)$, so the preference survives for all sufficiently large $k$.
  The lists retain the original representatives and a strict comparison ensures
  distinct alternatives.
- For [Separation], offer two full lists approximating the two individuals. Each
  strictly favors its own approximation.

#### 3.3 Which divisions can we obtain?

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

### 4. Can we recover every pair's difference from the cuts?

Section 3 gave us two things from the same [Similarity questions][Similarity].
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

The numbers $a_D$ are the weights in Part I. We will prove uniqueness in §4.1
and existence in §4.2. For any proposed solution write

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
**independent**. Section 6 shows that if each bit is shared by a pair and we use
the operations defined there to produce one bit shared by everyone in $I$, the
pair prices must add up to at least $W(I)$. The laws of [Similarity] alone
prescribe no price.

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
equations of Figure 43. Recall that Carol differs from each committee member by
the same amount $r$. With the letters from Figure 42 we have

$$
a+b=1,\qquad a+c=r,\qquad b+c=r.
$$

Thus $a=b=1/2$ and $c=r-1/2$. In §3.2 the same test $r>1/2$ told us exactly when
we could put Carol on one side and Alice and Bob on the other. For more people
we have to account for several possible ways the others could answer.

#### 4.1 Why a missing division suffices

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

#### 4.2 Why all the pair requirements are compatible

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
formula $\sqrt{2\pi}\,\mathbb E\max_{i\in I}s_i$. This identifies our price with
the formula using normally distributed scores in
[OpenAI, Arithmetic tensor geometry, §2](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf).
Subtracting one common reference score leaves all the differences unchanged. The
covariance after subtraction is exactly the formula in §3.1. We use probability
only in the proof. Under the four-person condition, §5 shows how the [Observer]
can approximate the price by asking questions.

#### 4.3 What fails if all seven divisions occur?

Give four individuals $Q(u)=\sum_i u_i^2/2$. Every pair differs by one unit.
Every division occurs by Lemma 1, since subtracting the mean from any proposed
list of scores and doubling gives a change realizing those scores up to a common
constant.

Give each of the four divisions leaving one person alone weight $1/2$ and the
others zero. Every pair disagrees twice, for a total of one. Or give just the
three two-against-two divisions weight $1/2$ each. Again every pair disagrees
twice. But sharing among all four costs two by the first rule and only $3/2$ by
the second. Even requiring positive weights everywhere would allow different
mixtures of the two rules. The averaging in §4.2 still works. The pair
requirements alone have ceased to force its answer.

### 5. How can the Observer find the price?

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
chosen rational $\eta>0$. The comparisons in §3.1 test both bounds, using
positivity for a nonpositive lower bound. Theorem 2 supplies real weights and
Lemma 1 supplies finite witnesses for the cuts they use. Sufficiently close
rational approximations pass all the strict tests.

Return the trial totals. In any compatible completion the trial uses only
permissible cuts. Compute the trial values of $M_E$ by adding the trial weights
for cuts that put an odd number of members of $E$ on each side. These values
obey the same equations in §4.1 as the true totals, whichever divisions are
missing in that completion. Pair errors are below $\eta$. Each further equation
adds at most seven earlier errors, so every error in $M_E$ is at most
$7^{|S|}\eta$. Twice the average has error at most $2\cdot7^{|S|}\eta$. Choose
$\eta$ small enough for the requested accuracy. The empty group costs zero.
$\square$

The proof reasons about all the answers together, using real arithmetic and
probability. The construction asks finitely many
[Similarity questions][Similarity] and does rational arithmetic. Both the
questions and the calculations finish, as [Finite Reasoning] requires. It need
never identify a missing division.

### 6. How much must the two groups share?

Return to the question that left Carol alone in Figure 31. The answers to that
question tell us how to group the people. The requirement that the readers share
the vote result tells us which combinations of values to allow.

Give Alice and Bob the rows of a table and Carol the columns. Write 1 for
allowed and 0 for forbidden. In Figures 33–34 Alice and Bob must have matching
values, either 00 or 11. Carol has only one possible entry, a dash, whatever the
outcome. The table is

$$
\begin{array}{c|c}
AB & -\\ \hline
00 & 1\\
11 & 1
\end{array}
$$

Now require Carol's value to match theirs. In Figures 35–36 the table becomes

$$
\begin{array}{c|cc}
AB\,\backslash\, C & 0 & 1\\ \hline
00 & 1 & 0\\
11 & 0 & 1
\end{array}
$$

We omitted rows 01 and 10 because they violate the requirement that Alice's and
Bob's answers match. The first table has one independent column. The second has
two. This is the change in rank that we counted as one bit. On a question
separating Alice from Bob, each group already has a reader who can distinguish
the two outcomes, so the rank is two in both cases.

In the second table the row 11 stands for two separate answers. We could label
the same entry by giving Alice's answer, Bob's answer and Carol's answer
separately. Each label that varies is an **index**. Its **size** is the number
of possible values. A **tensor** is a table of numbers with any number of
indices. We'll also call it an **array**. For instance, the three-index tensor
for the shared vote has a 1 at 000 and 111 and a 0 at each of the other six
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
nonzero array $T$ add these charges with the weights from §4 to define its price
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

#### 6.1 Who has to agree with whom?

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
geometry paper cited in §4.2. Here the word **arithmetic** refers to the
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
the cuts isolating Carol in the triple, just as in Figure 40. When all three
pair measures are one, a product of wires restricted to $n$ independent bits
shared by all three readers must cost at least $3n/2$. Two binary wires from A
to B and C suffice for one bit. At A keep the two indices only when equal and
output their common value, discarding the entries where the two bits differ. The
lower bound alone does not decide the best rate for many bits.

#### 6.2 What more can the Observer measure?

For any nonzero array given by rational entries, even one with no such product
description, $F$ can be approximated by finite requests. Compute each rank by
subtracting rational multiples of rows to leave only independent nonzero rows.
Approximate each weight by the subtraction in §4.1 from the answers of §5, using
all abstract cuts, including those of weight zero. This involves finitely many
additions and subtractions with known integer coefficients. For $\log_2 r$,
count the doublings needed to bracket $r^n$ as above. Refine all the rational
intervals until the interval for the sum has the requested width. This
terminates by convergence of each of finitely many terms. It never requires
deciding whether a weight is zero.

### 7. Why does arithmetic enter?

Section 6 priced exact agreement. Could we pay less if we allowed mistakes in
the table? Consider a single entry that should be 1. Adding a multiple of two
leaves an odd integer. Even if we also add a number smaller than 1 in absolute
value, the entry cannot become zero. Every odd integer is at least one unit away
from zero.

For a matrix we want many independent rows to survive together. A small error
can be concentrated on a few rows and the divisible error can have enormous
entries everywhere. Here is the argument of
[OpenAI, Arithmetic tensor geometry, Theorem 2.1](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#nameddest=theorem.2.1)
in a form that gives a direct bound on the price.

Let $Y$ be the product in §6.1. We propose to produce $Z$ and allow two errors.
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

### 8. What changes when we add two tables?

Proposition 4 starts with a single product of wires. If we add several tables,
can the price of the result tell us how much the most expensive term costs?
First consider a sum in which every reader can tell which term was used.

Return to Figure 46, where every pair differs by one unit. Suppose we have two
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
error calculation of §7. Suppose the sum $G$ has the required divisibility and
can be written $G=Y+A+R$, where $R$ is small and $A$ is a sum of inexpensive
terms. Then $Y=(-A)+G-R$. If we approximate $-A$ by an array with denominators
dividing a power of two and include the approximation error in the small error,
we have the equation of §7. But now we need to bound a sum of products.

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

#### 8.1 How a rule for direct sums bounds ordinary sums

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
$b_n/q_n\to0$ in §7. If $Z_n$ is a sum of $2^{o(n)}$ restrictions of wire
products, some product must cost at least $nw(Y)-o(n)$. This is a result we use
for comparison. Proposition 4 does not prove it.

### 9. Which counts survive division?

In Figure 47 the three readers gave the answer 000 twelve times and 111 once. In
§6 we put a 1 at each allowed combination of answers. Suppose instead that we
put the **count** there. The second table of §6 becomes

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

Use the three equal pair differences of Figure 46 and the counts of Figure 47.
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

### 10. What do the other papers use?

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
  visible everywhere in §8.
- [Simultaneous adelic comparison and arithmetic tensor geometry](https://github.com/openai/math/blob/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/paper.pdf)
  uses the cost of copying readable labels to compare different ways of
  recording functions of an input. Its measurements enter
  [The Erdős–Mollin–Walsh conjecture and gaps in powerful progressions](https://github.com/openai/math/blob/main/preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026/paper.pdf).

What did the hike tell us about the vote? In Figure 21 Carol and the committee
both wanted 9 a.m. Whenever Alice and Bob agreed about starting times, Carol
agreed too. In Figure 31 Carol still found them equally similar, yet she favored
five hours while both favored three. That put Carol alone on one side of a
division.

When Carol becomes a reader, only divisions like that one gain a reader on a
side that had none. Their weights add up to the extra price of sharing the bit
with her. Under the four-person condition, Theorem 2 shows that the [Similarity]
comparisons determine those weights uniquely. Section 6 shows what the price
means for the calculation. Even if each reader can combine the values they hold
by any linear map, the wires used to produce the shared bit must cost at least
the sum of the weights of all divisions that put readers on both sides.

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
[Stability]: ../space/space_from_reason_alone.md#34-stability
[Finite Reasoning]: ../space/space_from_reason_alone.md#362-finite-reasoning
[Records]: ../space/formalized.md#5-records-and-consistency
