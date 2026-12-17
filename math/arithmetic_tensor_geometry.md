# Arithmetic Tensor Geometry from Similarity

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 17, 2026_

## Abstract

Give everyone the same two choices and ask which is more similar to them. The
answers to questions like this tell us who can disagree with whom and how
different any two people are. Can we use the possible disagreements to account
for all those differences at once?

We prove that we can. Once we choose a pair as the unit, each pair's difference
can be written as a sum of contributions from the divisions of opinion that
separate them. If every group of four has at least one way it cannot divide,
there is only one way to do this using nonnegative contributions.

We then apply this result to a question from arithmetic tensor geometry. If two
people need to know how a vote turned out, what changes when a third person
needs to know too? We show how to recover the measure of sharing used in that
work and what it tells us about the cost of sharing the same value among several
people even when errors are allowed.

## Part I. What disagreement tells us about sharing information

### 1.1 How to compare a person with a committee

<!-- keep-instructions-with-figures -->

Meet Alice, Bob and Carol. Alice and Bob form a committee. Carol is outside it.
Can Carol disagree with both members when they agree with each other?

A **[Collection]** has two distinct members. Each has an
[equal share][Equal Contribution]. Write A for Alice and B for Bob. Their
committee is the [Collection] $(A,B)$.

![Alice and Bob form one committee. Carol is listed separately.](figures/committee.svg)

_Figure 1: The committee is a [Collection] of Alice and Bob._

Suppose the three of them are planning a Saturday hike. What time should they
start? Alice would like to leave at 8 a.m., Bob at 10 a.m. and Carol at 2 p.m.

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
**[Similarity question][Similarity]**. Alice wanted 8 a.m. Starting at 11 a.m.
would be three hours late. Noon would be four hours late. So Alice **favors 11
a.m.**

![Alice wanted 8 a.m. and favors 11 a.m. over noon. The other answers are still open.](figures/ask_alice.svg)

_Figure 6: Alice favors the earlier proposal._

Ask Bob the same question. He wanted 10 a.m. He'd have to wait one hour for the
11 a.m. start and two hours for the noon start.

![Alice and Bob both favor 11 a.m. The committee and Carol have yet to answer.](figures/ask_bob.svg)

_Figure 7: Bob favors 11 a.m. too._

Alice and Bob both favor 11 a.m. By the rule of **[Agreement]**, their committee
must favor it too. Check that prediction. Which start is closer to the
committee's 9 a.m.?

![Alice, Bob and their committee favor 11 a.m. Carol wanted 2 p.m. Which start will she favor?](figures/ask_committee.svg)

_Figure 8: The committee favors 11 a.m. Can Carol disagree with both members?_

Carol wanted 2 p.m. Starting at noon is two hours early. Starting at 11 a.m. is
three hours early. She favors noon.

![Alice, Bob and the committee favor 11 a.m. Carol favors noon.](figures/ask_carol.svg)

_Figure 9: Carol disagrees with both members of the committee._

We can ask Carol or the whole committee, “Which start is closer to the time you
wanted?” That's how we can use [Similarity] to compare individuals and
[Collections][Collection] with each other.

### 1.2 When Carol must agree with the committee

<!-- keep-instructions-with-figures -->

Change just Carol's preferred start time from 2 p.m. to 9 a.m. Alice still wants
8 a.m. and Bob still wants 10 a.m. Their committee still wants 9 a.m.

![Alice wants 8 a.m., Bob wants 10 a.m., and both the committee and Carol want 9 a.m.](figures/hike_replay.svg)

_Figure 10: Carol now wants the same starting time as the committee._

What happens to the proposals? Pair Alice with Carol again. Halfway between 8
a.m. and 9 a.m. is 8:30 a.m.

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

Would Carol and the committee agree about any other starting times we offered
them? Yes. Both would always be comparing the choices with 9 a.m.

Now ask Carol about **Alice and Bob's own times**. Which is closer to her 9
a.m., Alice's 8 a.m. or Bob's 10 a.m.? Each differs by an hour.

![Carol wants 9 a.m. Alice wants 8 a.m. and Bob wants 10 a.m. Carol ties Alice with Bob.](figures/carol_tie.svg)

_Figure 17: Carol finds Alice and Bob equally similar to her._

Ask **Alice** to compare Carol with the committee. Which start is closer to her
8 a.m.? Carol and the committee both want 9 a.m. Alice ties them.

![Alice wants 8 a.m. Carol and the committee both want 9 a.m. Alice ties Carol with the committee.](figures/alice_tie.svg)

_Figure 18: Alice finds Carol and the committee equally similar to her._

Alice favored 8:30 a.m. and Bob favored 9:30 a.m. Can we get them both to favor
**8:30 a.m.**?

Keep 8:30 a.m. and replace 9:30 a.m. with **7 a.m.** Alice wants 8 a.m., so
she'd rather start half an hour late than a full hour early. Bob wants 10 a.m.,
so he favors the later start. Now they both favor 8:30 a.m.

Can we predict Carol's answer? Yes. By [Agreement], the committee must favor
8:30 a.m. Carol and the committee both want 9 a.m., so Carol must favor 8:30
a.m. too.

![Alice and Bob both favor 8:30 a.m. over 7 a.m. By Agreement, their committee must favor 8:30 a.m. too. The committee and Carol both want 9 a.m., so Carol also favors 8:30 a.m.](figures/hike_prediction.svg)

_Figure 19: Once Alice and Bob agree on 8:30 a.m., we can predict Carol's
choice._

The same reasoning works for **any two starting times**. Whenever Alice and Bob
favor the same one, their committee must favor it, and so must Carol.

### 1.3 Carol can find Alice and Bob equally similar yet disagree with both

<!-- keep-instructions-with-figures -->

Keep everyone's starting time. Now ask how long they'd like to hike. Alice and
Bob each want a two-hour hike, so their committee does too. Carol wants to spend
six hours on the trail.

![Alice wants to start at 8 a.m. and Bob at 10 a.m. Both want two hours. The committee and Carol want 9 a.m., but the committee wants two hours and Carol wants six.](figures/hike_duration.svg)

_Figure 20: The committee and Carol agree about when to start. They disagree
about how long to hike._

Ask Carol the question from Figure 17 again, this time comparing whole plans.
Alice would start an hour earlier than Carol wants. Bob would start an hour
later. Both would hike for four hours less than Carol wants. Since the plans
differ from hers by the same amounts, she still ties Alice with Bob.

![Carol wants 9 a.m. and six hours. Alice and Bob each differ from her by one hour in start time and four hours in duration.](figures/ask_about_carol.svg)

_Figure 21: Carol still finds Alice and Bob equally similar to her._

Now repeat Alice's comparison from Figure 18. Both Carol and the committee would
start an hour later than Alice wants. But the committee would hike for exactly
the two hours Alice wants. Carol would keep going for another four hours.

![Alice wants 8 a.m. and two hours. Both plans start at 9 a.m. The committee offers two hours and Carol offers six. Alice favors the committee.](figures/alice_prefers.svg)

_Figure 22: Alice can now [tell the committee and Carol apart][Separation]._

Can we get Alice and Bob to agree on a plan and Carol to disagree with both?
Let's have both hikes start at 9 a.m. and vary just their length.

Call the committee M. Start by [pairing M with Carol][Nesting] to make a draft.
The whole committee counts as one member of this new [Collection]. Carol is the
other. Both want 9 a.m. Give them an [equal say][Equal Contribution] about how
long to hike. Halfway between two hours and six hours is four hours.

![The committee wants two hours and Carol wants six. Their draft starts at 9 a.m. and lasts four hours.](figures/first_draft.svg)

_Figure 23: The draft calls for a four-hour hike starting at 9 a.m._

We'll use the draft to make two proposals, X and Y. For X,
[pair the committee with the draft][Nesting]. Halfway between two hours and four
hours is three hours.

![The committee's two hours and the draft's four hours give proposal X, a three-hour hike starting at 9 a.m.](figures/proposal_x.svg)

_Figure 24: Proposal X gives the committee more say._

For Y, [pair the draft with Carol][Nesting]. Halfway between four hours and six
hours is five hours.

![Proposal X lasts three hours. The draft's four hours and Carol's six hours give proposal Y, lasting five hours. Both start at 9 a.m.](figures/proposal_y.svg)

_Figure 25: Proposal Y gives Carol more say._

Ask Alice, “Which hike is more like the one you wanted, X or Y?” Both start at 9
a.m., so only their length can decide her answer. She wanted two hours. Three
hours is closer than five.

![Alice wants two hours and favors proposal X, the three-hour hike.](figures/duration_alice.svg)

_Figure 26: Alice favors X._

Bob wanted to start later than Alice did. Does that change his answer? Both
proposals start an hour earlier than he wants. He wanted two hours on the trail,
just like Alice.

![Alice and Bob both want two hours and favor proposal X.](figures/duration_bob.svg)

_Figure 27: Bob favors X too._

By [Agreement], the committee must favor X. Check that against the committee's
own plan. Both hikes start at 9 a.m., and three hours is closer to the
committee's two hours than five hours is.

![Alice, Bob and their committee favor the three-hour hike. Carol wants six hours.](figures/draft_choices.svg)

_Figure 28: The committee favors the three-hour hike._

Carol wanted six hours. The three-hour hike would end three hours too soon. The
five-hour hike would end just one hour too soon.

![Alice, Bob and the committee favor X, the three-hour hike. Carol favors Y, the five-hour hike.](figures/carol_alone.svg)

_Figure 29: Carol finds Alice and Bob equally similar to her and still disagrees
with both._

What happens if we ask everyone to compare X and Y **only by starting time**?
Both start at 9 a.m. Everyone ties them.

![Comparing only the 9 a.m. starts of X and Y, Alice, Bob, the committee and Carol all tie.](figures/draft_ties.svg)

_Figure 30: The disagreement disappears when we leave out the length of the
hike._

Carol found Alice and Bob equally similar in both examples. **Alice's answer
changed.** When only the start mattered, Alice found Carol and the committee
equally similar to her. When the length mattered too, she favored the committee.
In §2.2 we'll prove why Carol's and Alice's answers together settle whether
Carol can disagree with both members when they agree.

### 1.4 When a new group needs to know the result of a vote

The three hikers disagree about the hike. They can still agree about a vote.

For this example, consider Alice, Bob and Carol as three separate
[Observers][Observer]. Each makes their own
[decisions](../space/space_from_reason_alone.md#22-the-nature-of-truth). Their
decisions coexist, with no location in space and no order in time.

<!-- keep-instructions-with-figures -->

A club votes on a proposal, or **motion**, to change its meeting day. Ask Alice
and Bob, “Did the motion pass?” Use 1 for yes and 0 for no.

![Alice and Bob both answer 1 for passed. Carol is not asked.](figures/passed_two.svg)

_Figure 31: Alice and Bob both say the motion passed._

Here's the other pair we'll allow. Both say the motion failed.

![Alice and Bob both answer 0 for failed. Carol is not asked.](figures/failed_two.svg)

_Figure 32: Alice and Bob both say the motion failed._

Alice and Bob could also give different answers. Why leave those cases out? A
**bit** has two possible values, 0 and 1. For Alice and Bob to **share one
bit**, they must agree either way. We allow 00 and 11 and exclude 01 and 10.
Call anyone who needs to know the value of the bit a **reader**.

What if Carol is a reader too? If Alice and Bob say the motion failed, Carol
must say it failed too.

![Alice, Bob and Carol all answer 0 for failed.](figures/failed_three.svg)

_Figure 33: All three say the motion failed._

If the motion passed, all three must say it passed. Carol can say it passed even
if she voted against it.

![Alice, Bob and Carol all answer 1 for passed.](figures/passed_three.svg)

_Figure 34: All three say the motion passed._

The requirement that the answers match comes from arithmetic tensor geometry.
The [Similarity question][Similarity] about the hike does a different job. It
tells us who is on each side. Alice and Bob favor the three-hour hike. Carol
favors the five-hour hike. With just Alice and Bob as readers, only one side
needs the result. With Carol too, both sides need it.

Does including Carol always make that difference? Let's try another
[Similarity question][Similarity]. Call the two choices X and Y. Consider only
questions where nobody ties and each choice has at least one supporter. That
gives us two groups.

Suppose Alice favors X, while Bob and Carol favor Y. If Alice and Bob are the
only readers, which groups need the result? Both. Alice needs it and so does
Bob.

![Alice favors X. Bob and Carol favor Y. Only Alice and Bob need the result.](figures/both_read.svg)

_Figure 35: Alice's group and Bob's group both need the result._

Include Carol as a reader. She favors Y, just like Bob. Her group already had to
distinguish passed from failed.

![Carol and Bob favor Y and both need the same result as Alice.](figures/both_still_read.svg)

_Figure 36: The same two groups need the same one bit between them._

Compare that with the hike in Figure 29. Alice and Bob favor X, the three-hour
hike. Carol alone favors Y, the five-hour hike. If Alice and Bob are the only
readers, who in the Y group needs to know the result? Nobody.

![Alice and Bob favor X and need the result. Carol favors Y and is not asked.](figures/one_reads.svg)

_Figure 37: Only the group favoring X needs the result._

With Carol as a reader, someone in the Y group must be able to distinguish
passed from failed too. This is the only kind of division where including Carol
changes what the two groups have to share.

![Alice and Bob favor X and Carol favors Y. All three need the result.](figures/new_reader.svg)

_Figure 38: With Carol as a reader, the two groups must share the bit._

### 1.5 How Alice's choice helps us measure a difference

<!-- keep-instructions-with-figures -->

Compare Alice's answers in Figures 18 and 22. She tied Carol with the committee
when we asked about starting times. She favored the committee when we included
the length of the hike. What did we learn about how different Alice and Carol
are?

The [degree of Difference] between two people measures how unlike they are. Use
the difference between Alice and Bob as one unit. Their committee gives
[each member half the say][Equal Contribution], so it differs from Alice by half
a unit. Section 2.1 shows how to make these measurements with
[Similarity questions][Similarity].

Carol found Alice and Bob equally similar. Write $r$ for the amount by which she
differs from each of them. Alice's comparison now tells us something about that
number. A tie means $r$ is half a unit. If Alice favors the committee, $r$ is
greater than half a unit.

![Alice differs from Bob by one unit and from the committee by half a unit. Carol differs from each member by the same amount r.](figures/committee_differences.svg)

_Figure 39: Does Alice find Carol as similar to her as the committee? If so, $r$
is half a unit._

### 1.6 How disagreements account for differences between people

<!-- keep-instructions-with-figures -->

Here is a new question. Could we break each pair's difference into parts, one
for each division that separates the pair? When Alice is alone, she disagrees
with Bob and with Carol. Can we use the same number for Alice's part in both
differences?

Call the size of a part its **weight**. With three people there are only three
divisions to try. Use $a$ when Alice is alone, $b$ when Bob is alone and $c$
when Carol is alone. We have to find these numbers from the measurements in
Figure 39.

![Alice alone has weight a, Bob alone weight b and Carol alone weight c.](figures/three_divisions.svg)

_Figure 40: Count a division once, however many questions produce it. An
impossible division gets zero._

When do Alice and Bob disagree? When Alice is alone or Bob is alone. So $a+b$
has to give their one unit. When do Alice and Carol disagree? When Alice is
alone or Carol is alone. So $a+c$ has to give $r$. The same reasoning for Bob
and Carol gives $b+c=r$.

![Alice and Bob give a plus b equal to one. Alice and Carol give a plus c equal to r. Bob and Carol give b plus c equal to r.](figures/pair_sums.svg)

_Figure 41: Each division separates two pairs. Its letter appears in both sums._

The last two sums are equal. Take $c$ out of both. That leaves $a=b$. Two equal
parts make up Alice and Bob's one unit, so each is half a unit. That also tells
us what $c$ must be. It is whatever remains of $r$ after we take out half a
unit.

### 1.7 When sharing a bit with Carol costs more

<!-- keep-instructions-with-figures -->

Go back to the vote. Only Alice and Bob need the result. Write their answers
side by side, Alice's first. We should see 00 if the motion failed and 11 if it
passed. The pairs 01 and 10 would mean they disagree.

Which divisions in Figure 40 put a reader on each side? Exactly the ones that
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

For Alice and Bob, Figure 41 gives us $a+b$. We chose their difference as our
unit, so the two halves add up to one unit.

![Alice and Bob disagree on the first two divisions. Each weighs one half.](figures/two_weights.svg)

_Figure 42: Sharing the bit between Alice and Bob costs one unit._

Include Carol as a reader too. Only the division with Carol alone gains a reader
on a side that had none. So the price increases by exactly $c$. Even when $c$ is
zero, we still require Carol's answer to match Alice's and Bob's.

Recall Figure 18. When only the starting time mattered, Alice tied Carol with
the committee. So $r$ is half a unit. Take away half a unit and nothing remains.
That gives $c=0$, just as we would expect since Carol can never disagree with
both Alice and Bob when they agree.

![The weights are one half, one half and zero. Their sum is one.](figures/committee_price.svg)

_Figure 43: All three can read the bit for a sharing price of one unit._

When the length of the hike mattered too, Alice favored the committee. That
tells us $r$ exceeds half a unit. To see how much Carol could add, suppose we
also learn that each person finds the other two equally similar. Then all three
pairs differ by one unit. Take half a unit out of Carol's one unit and half
remains. That is the contribution of the disagreement we found in Figure 29.

![All three divisions weigh one half. Their sum is one and a half.](figures/equal_price.svg)

_Figure 44: Carol's disagreement adds half a unit to the price._

### 1.8 How counting in groups can hide a vote result

<!-- keep-instructions-with-figures -->

Suppose all three readers share the results of thirteen motions. One passed and
twelve failed. Write their answers in a row, Alice first, then Bob, then Carol.
A motion that passed gives 111. One that failed gives 000. Count how often each
row appears.

![The row 111 occurs once and the row 000 occurs twelve times.](figures/motion_tally.svg)

_Figure 45: Two different rows occur._

Remove pairs of identical rows and keep only the remainder. This is called
counting **modulo two**. All twelve failures disappear. The one motion that
passed survives.

![Six pairs use up the twelve failures. Only 111 has a nonzero remainder.](figures/motion_pairs.svg)

_Figure 46: Counting modulo two leaves one row with a nonzero count._

Start again with the original tally. Remove groups of five instead. This is
counting **modulo five**. Two failures remain, so we can still see both kinds of
row.

![Two groups of five leave two failures. One motion that passed and two that failed remain.](figures/motion_fives.svg)

_Figure 47: Counting modulo five preserves both kinds._

The questions that divide the readers stayed the same. What changed was whether
the arithmetic preserved two distinguishable results across a division. Part II
puts these two tests together.

## Part II. From Similarity comparisons to shared values

### 2. What can the answers tell us?

To describe all the questions at once we will use lists of numbers and algebra.
Start with a finite set $S$ of at least three individuals. An individual or a
[Collection] is a
**[participant](../space/formalized.md#3-finite-expressions-and-contributions)**.
We call the participant being asked the
**[subject](../space/formalized.md#4-questions-answers-and-distinguishability)**.
For the [Similarity] comparisons, fix one [Observer] who constructs
[Collections][Collection] and asks the questions. In §1.4 we also considered
Alice, Bob and Carol as separate Observers deciding whether a motion passed. We
can vary their answers about the motion while keeping every answer about the
hike fixed.

We assume a [**complete** system][Records], meaning that
[every permitted question][Universal Similarity] has exactly one answer. The
answers must obey the
[formation rules](../space/formalized.md#8-formation-and-domain) and
[laws of comparison](../space/formalized.md#9-laws-of-comparison). We will state
the rules as we use them. Two participants are **[distinguishable][Separation]**
if substituting one for the other in some role changes an answer when both
questions are permitted. The law of **[Separation]** requires any two distinct
individuals to be distinguishable. A [Collection] can still be indistinguishable
from an individual.

Call a division of $S$ into two nonempty groups a **cut**. Exchanging the names
of the groups leaves it unchanged. Offer the same two [Collections][Collection]
to everyone. By [Selection], reversing the order of the two offers leaves each
person's preference unchanged. An answer is **strict** if it favors one of the
alternatives. If everyone answers strictly and each alternative is favored by
somebody, the resulting division is a **Similarity cut**.

Here is the only restriction we will need on the variety of disagreements.

**Four-person condition.** Pick any four individuals. Of the seven ways of
dividing them into two groups, at least one never occurs when we look at just
those four answers in a Similarity cut.

There are four ways one person can disagree with three and three ways two can
disagree with two. For instance, introduce a fourth person, Dan. Let Carol and
Dan form a second committee. Suppose the two committees always give the same
answers to the same questions. [Agreement] rules out Alice and Bob against Carol
and Dan. We will see why even one missing answer suffices.

#### 2.1 How to measure a degree of Difference

Describe each participant by a list of shares, one for each individual. The
entries add to one. Write $e_i$ for the list with a 1 for individual $i$ and
zeros elsewhere. Two descriptions name the same participant exactly when their
lists agree. This is [Uniqueness of Collections]. Pairing two participants
averages their lists by [Equal Contribution]. Thus the draft in Figure 23 gives
Alice, Bob and Carol shares $(1/4,1/4,1/2)$. Call a list **full** if every share
is positive. For any whole number $k\ge0$, every list of nonnegative multiples
of $2^{-k}$ summing to one is available. For a share $m/2^k$, put the
corresponding name in $m$ of the $2^k$ places. Fill all places and repeatedly
pair halves. Keep the common participant when the two halves already name the
same one. This is the
[list construction](../space/formalized.md#13-proof-of-the-list-description-and-the-domain-test).

A question must have three distinct participants and we must be able to choose
three different individuals, one contributing to each participant. This is
**[Participation]**. In particular any two distinct lists giving everyone
positive shares can be offered to any individual. In §§1.1–1.2 Alice compares
the pairs $(A,C)$ and $(B,C)$, where C stands for Carol. Alice represents
herself, Carol represents the first pair and Bob represents the second. The
committee can use the same representatives as Alice. When Bob answers, Alice and
Carol represent the pairs. When Carol answers, Alice and Bob represent them.

In Figures 17 and 21 Carol compares Alice and Bob, so each person represents
themselves. In Figures 18 and 22 Alice represents herself, Carol represents
herself and Bob represents the committee. By contrast, asking $(A,B)$ to compare
A with B would leave nobody to represent the committee.

Subtract the old list from the new to get a **change** $u$ in shares. Its
entries sum to zero. The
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

Equality gives a tie. The square $Q(u)=N(u)^2$ satisfies the
[following identity](../space/formalized.md#25-proof-of-the-parallelogram-identity).

$$
Q(u+v)+Q(u-v)=2Q(u)+2Q(v).
$$

These are the only conclusions needed from that derivation. In particular the
real lists used in proofs do not enlarge the [Observer]'s supply of
[Collections][Collection].

To separate the contribution of each change from the effect of combining them,
define a **mixed term** by taking a quarter of the difference of the following
squares. The resulting function $\beta(u,v)=(Q(u+v)-Q(u-v))/4$ is symmetric and
linear in each argument. This means exchanging the changes has no effect and
each argument can be added and scaled separately. Indeed, the identity gives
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

Use C for Carol and let Alice and Bob supply the unit. Start with any list $P$
of positive shares obtained by pairing. Make two copies. On one transfer two
small equal shares from Carol to Alice. On the other transfer one such share
from Bob to Alice. Ask $P$ which copy is more similar to it. The first wins
exactly when $2d(A,C)<d(A,B)$.

In general, to compare $d(i,j)$ with $m/n$ times the unit $d(U,V)$, offer $P$
the lists

$$
P+s n(e_i-e_j),\qquad P+s m(e_U-e_V).
$$

Here $m,n$ are positive integers. Halve $s$ from one until every entry stays
positive. Identical alternatives mean equality. Otherwise the question passes
[Participation]. The scaling rule cancels $s$ and leaves just the desired
comparison. So the answers
[fix all the ratios](../space/formalized.md#28-proof-of-symmetry-comparison-and-uniqueness-t3).
The [Observer] can use the
[arithmetic of Collections](mathematics_from_creation.md) for these finite
instructions.

Conversely the pair measurements recover the answers. Expanding the squares and
using $\sum_i u_i=0$ gives

$$
Q(u)=-\sum_{i<j}u_i u_j d(i,j)^2.
$$

To check the expansion, choose any $o$ and write $b_i=e_i-e_o$. Then
$u=\sum_i u_i b_i$ and $2\beta(b_i,b_j)=d(i,o)^2+d(j,o)^2-d(i,j)^2$.

#### 2.2 Why two answers settled the question about Carol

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

If Alice favors M, then $r>1/2$. Take the two proposals in Figures 24–25,

$$
X=(3M+C)/4,\qquad Y=(M+3C)/4.
$$

At M the two measures are $N(C-M)/4$ and $3N(C-M)/4$. Carol gets them in reverse
order. Exchanging A and B preserves all three pair measurements and both offers,
so the expansion for $Q$ gives $g(A)=g(B)=g(M)>0$. This proves the disagreement
in Figure 29. If $r=1/2$, the same computation gives all the ties in Figure 30.

We can check the two hiking examples explicitly. For any $r\ge1/2$ use

$$
Q(u)=(u_A-u_B)^2/4+(r^2-1/4)u_C^2.
$$

The change in starting time, in hours, is $u_B-u_A$ because Alice, Bob and Carol
want to start at 8, 10 and 9 respectively and the entries of $u$ sum to zero.
Dividing by two gives the change in units of the difference between Alice and
Bob. The change in the length of the hike is $4u_C$ hours because Alice and Bob
want two hours and Carol wants six. At $r=1/2$ only the starting time counts.
For $r>1/2$ the length counts too. The answers in Figures 21–29 hold for every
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

#### 2.3 Which divisions can we obtain?

**Lemma 1.** Choose a reference individual $o$. For a change $v$ give each
individual the score $s_i=\beta(b_i,v)$. The Similarity cuts are exactly the
divisions obtained by taking scores strictly above and strictly below some
number $t$, with no ties and both groups present.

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

We can express the four-person condition in terms of a table of numbers. A
rectangular table of numbers is a **matrix**. A **linear combination** of rows
multiplies each by a number and adds the results. Rows are **independent** if
only all-zero multipliers produce a zero row. The largest number of independent
rows is the **rank**. It is also the largest number of independent columns, as
one sees by eliminating successive nonzero entries from the other rows and
columns.

Form the matrix $K$ with entry $\beta(b_i,b_j)$ in row $i$, column $j$. The
four-person condition is equivalent to $K$ having rank at most two. Indeed, the
possible score lists are precisely the linear combinations of columns of $K$,
since $v=\sum_j v_j b_j$. Three independent rows would let us prescribe
arbitrary scores on those three individuals while $o$ keeps score zero. By
choosing the threshold on the appropriate side of zero we could obtain every
division of the four. Conversely, at rank at most two, any four rows have a
nonzero relation with coefficients summing to zero. The weighted average score
of the individuals with positive coefficients must equal that of those with
negative coefficients, using absolute coefficients normalized separately. A
strict division separating those groups is impossible. Assign any remaining
individuals on the four either way.

### 3. Can we recover every pair's difference from the cuts?

Section 2 gave us two things from the same [Similarity questions][Similarity].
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

The numbers $a_D$ are the weights in Part I. We will prove uniqueness in §3.1
and existence in §3.2. For any proposed solution write

$$
W(I)=\sum_{D\text{ splits } I} a_D.
$$

Why use $W(I)$ as the price for one bit shared by the readers in $I$? This is
where we bring in the problem studied in
[Arithmetic tensor geometry, §1.1](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#page=1).
For two readers, the cuts requiring both sides to hold the same bit are exactly
those that separate the pair. By Theorem 2 their weights sum to the pair's
[degree of Difference]. When more readers need the same bit, each cut splitting
them still requires the two sides to share just one bit. Section 5 proves that
if we start with independent bits, each shared by a pair, and use the operations
defined there to produce one bit shared by everyone in $I$, those bits must cost
at least $W(I)$ in total. The laws of [Similarity] alone prescribe no price.

We can even weaken the requirement about pairs. Suppose we want to add
nonnegative contributions from the possible cuts in every system satisfying the
four-person condition. Suppose the total for a pair depends only on its
[degree of Difference], by the same function $f$ in every system, and $f(1)=1$.
Give three people numerical ratings $0,x,x+y$ for $x,y>0$ and set
$Q(u)=(\sum_i u_i\,\mathrm{rating}_i)^2$. Add a rating of 1 if needed to supply
a unit. By Lemma 1 each score is a constant times the rating plus a common
offset, so the middle rating cannot disagree with both others when they agree.
Every division separating the first and last therefore separates exactly one
successive pair, and every other division separates neither. Thus
$f(x+y)=f(x)+f(y)$. Nonnegativity makes $f$ nondecreasing. Subdivision gives
$f(t)=t$ for rational $t>0$, then squeezing between rationals gives it for all
positive $t$.

For Alice, Bob and Carol the whole uniqueness argument fits in the three
equations of Figure 41. Recall that Carol differs from each committee member by
the same amount $r$. With the letters from Figure 40 we have

$$
a+b=1,\qquad a+c=r,\qquad b+c=r.
$$

Thus $a=b=1/2$ and $c=r-1/2$. In §2.2 the same test $r>1/2$ told us exactly when
Carol could disagree with both. For more people we have to account for several
possible ways the others could answer.

#### 3.1 Why a missing division suffices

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
other. Call a set $E$ **even** if it has an even number of members. For each
even set put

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

#### 3.2 Why all the pair requirements are compatible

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
changes are linearly independent, so this ends after at most $|S|-1$ steps. A
null remainder contributes nothing to any score.

We will average over random choices of the coefficients. Use the **standard
normal** distribution, which assigns a number $x$ the probability density
$e^{-x^2/2}/\sqrt{2\pi}$. Take independent samples $G_j$, one for each change,
and put $v=\sum_j G_j v_j$. Independence means their joint density is the
product of the individual densities. Write $\mathbb E$ for the average obtained
by integrating against this density.

Each score difference $s_i-s_l$ is a sum of these samples with coefficients
$\beta(e_i-e_l,v_j)$. Its distribution is that of a single standard normal
multiplied by the square root of the sum of the squared coefficients, here
$d(i,l)$. To see the rule for two samples, integrate the product of their
densities for $aG_1+bG_2=z$. Completing the square in the integration variable
gives the density $e^{-z^2/(2(a^2+b^2))}/\sqrt{2\pi(a^2+b^2)}$ when $a^2+b^2>0$.
Repeated application gives the general rule.

Ties have probability zero. Integrating $|x|$ against the standard normal
density gives $\sqrt{2/\pi}$. Multiply the consecutive differences by
$\sqrt{\pi/2}$ and take their average contributions to each cut. The pair totals
are now exactly right. Every possible strict cut occurs with positive
probability, since its strict inequalities persist under small changes of the
coefficients and the joint density is everywhere positive. This proves
Theorem 2. $\square$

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
covariance after subtraction is exactly the formula in §2.1. We use probability
only in the proof. The [Observer] can calculate the price by asking questions.

#### 3.3 What fails if all seven divisions occur?

Give four individuals $Q(u)=\sum_i u_i^2/2$. Every pair differs by one unit.
Every division occurs by Lemma 1, since subtracting the mean from any proposed
list of scores and doubling gives a change realizing those scores up to a common
constant.

Give each of the four divisions leaving one person alone weight $1/2$ and the
others zero. Every pair disagrees twice, for a total of one. Or give just the
three two-against-two divisions weight $1/2$ each. Again every pair disagrees
twice. But sharing among all four costs two by the first rule and only $3/2$ by
the second. Even requiring positive weights everywhere would allow different
mixtures of the two rules. The averaging in §3.2 still works. The pair
requirements alone have ceased to force its answer.

### 4. How can the Observer find the price?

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
chosen rational $\eta>0$. The comparisons in §2.1 test both bounds, using
positivity for a nonpositive lower bound. Theorem 2 supplies real weights and
Lemma 1 supplies finite witnesses for the cuts they use. Sufficiently close
rational approximations pass all the strict tests.

Return the trial totals. In any compatible completion the trial uses only
permissible cuts. Its odd-count totals obey the same equations in §3.1 as the
true totals, whichever divisions are missing in that completion. Pair errors are
below $\eta$. Each further equation adds at most seven earlier errors, so every
error in $M_E$ is at most $7^{|S|}\eta$. Twice the average has error at most
$2\cdot7^{|S|}\eta$. Choose $\eta$ small enough for the requested accuracy. The
empty group costs zero. $\square$

The proof reasons about all the answers together, using real arithmetic and
probability. The construction asks finitely many
[Similarity questions][Similarity] and does rational arithmetic. Both the
questions and the calculations finish, as [Finite Reasoning] requires. It need
never identify a missing division.

### 5. How much must the two groups share?

Return to the question that left Carol alone in Figure 29. The answers to that
question tell us how to group the people. The requirement that the readers share
the vote result tells us which combinations of values to allow.

Give Alice and Bob the rows of a table and Carol the columns. Write 1 for
allowed and 0 for forbidden. In Figures 31–32 Alice and Bob must have matching
values, either 00 or 11. Carol has only one possible entry, a dash, whatever the
outcome. The table is

$$
\begin{array}{c|c}
AB & -\\ \hline
00 & 1\\
11 & 1
\end{array}
$$

Now require Carol's value to match theirs. In Figures 33–34 the table becomes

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

To specify an entry in a table we give its row and column labels. Each such
label is an **index**. Allow any number of indices. The resulting finite array
of numbers is a **tensor**. Assign each index to a reader. A reader may treat a
list of indices as one index. A reader with no indices has just one possible
list, the empty one.

We allow a reader to make new entries by taking linear combinations over that
reader's index, with the same coefficients for every fixed choice of the other
indices. This operation is a **linear map**. Applying one such map per reader is
called a **restriction**. We allow real or complex coefficients.

Can a reader test whether two bits agree? If the reader holds both, keep the
entries with equal bits and discard the others. The coefficients are 1 for 00
and 11 and 0 for 01 and 10. If different readers hold the bits and each reduces
their index to one value, their coefficients multiply to $a_i b_j$. All columns
of this table are multiples of the same list $(a_0,a_1)$, so its rank is at most
one. The desired table has rank two. This is why we specify who holds each
index.

For a Similarity cut $C$, let the readers favoring one alternative supply the
row indices and those favoring the other supply the column indices. This makes a
matrix $M_C(T)$, called a **flattening** of the array $T$. Write $r_C(T)$ for
its rank.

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
nonzero array $T$ add these charges with the weights from §3 to define its price
$F(T)$.

$$
F(T)=\sum_C a_C\log_2 r_C(T).
$$

A restriction multiplies the matrix on the left and right by the maps grouped on
the respective sides, with one side transposed. It cannot increase rank. For
independent arrays take their **tensor product**, pairing the indices at each
reader and multiplying corresponding entries from the two arrays. On a cut this
pairs the row indices and the column indices in just the same way. Its rank is
the product of the ranks. Indeed, row and column operations reduce each matrix
to an identity matrix with zeros elsewhere. Doing the same operations on the
matching indices of the product gives one independent row for each pair of
surviving rows. Thus $F$ cannot increase under restrictions with nonzero output
and adds on products.

Why logarithms? If the charge depends only on positive integer rank, is
nondecreasing, adds on multiplying ranks and charges one for rank two, it must
be $\log_2 r$. Trap $r^n$ between $2^k$ and $2^{k+1}$, apply the charge and
divide by $n$. The resulting interval of length $1/n$ contains both answers for
every $n$.

#### 5.1 Who has to agree with whom?

Write $\otimes$ for the tensor product. Suppose the readers in a nonempty set
$I$ share one index with $d$ possible values. For each value $j$, let $e_j$
denote the list of length $d$ with a 1 in position $j$ and zeros elsewhere. The
table allowing exactly the combinations in which their values match is

$$
D_I(d)=\sum_{j=1}^d\bigotimes_{i\in I}e_j.
$$

Give every other reader just one index value. A **wire** is the case of two
readers. A cut splitting $I$ sees an identity matrix of order $d$ after zero
rows and columns are discarded. A cut leaving $I$ together sees rank one. It
follows that a product $Y$ of independent shared indices has the following
price. The label $\nu$ identifies one shared index, $I_\nu$ lists its readers
and $d_\nu$ counts its possible values. Write $w(Y)$ for this sum.

$$
Y=\bigotimes_\nu D_{I_\nu}(d_\nu),\qquad
F(Y)=\sum_\nu W(I_\nu)\log_2 d_\nu=:w(Y).
$$

This is the price of a product of shared indices in the arithmetic tensor
geometry paper cited in §3.2. Here the word **arithmetic** refers to the
calculations we allow on the entries, including which fractions and remainders
we can use. In particular a wire of size $d$ between $i$ and $j$ contributes
$d(i,j)\log_2 d$. We call the sum of these contributions the **wire price** of a
product of wires.

For one bit, adding C to A and B costs

$$
W(\{A,B,C\})-d(A,B)
=\frac{d(A,C)+d(C,B)-d(A,B)}{2}.
$$

Each cut already separating A from B was paid for. The difference counts exactly
the cuts isolating Carol in the triple, just as in Figure 38. When all three
pair measures are one, a product of wires restricted to $n$ independent bits
shared by all three readers must cost at least $3n/2$. Two binary wires from A
to B and C suffice for one bit. At A keep the two indices only when equal and
output their common value, discarding the entries where the two bits differ. The
lower bound alone does not decide the best rate for many bits.

#### 5.2 What more can the Observer measure?

For any nonzero array given by rational entries, even one with no such product
description, $F$ can be approximated by finite requests. Compute each rank by
subtracting rational multiples of rows to leave only independent nonzero rows.
Approximate each weight by the subtraction in §3.1 from the answers of §4, using
all abstract cuts, including those of weight zero. This involves finitely many
additions and subtractions with known integer coefficients. For $\log_2 r$,
count the doublings needed to bracket $r^n$ as above. Refine all the rational
intervals until the interval for the sum has the requested width. This
terminates by convergence of each of finitely many terms. It never requires
deciding whether a weight is zero.

### 6. Why does arithmetic enter?

Suppose an integer differs from 1 by a multiple of $2^q$ with $q\ge1$. It cannot
be zero. Suppose instead that it differs by less than 1 in absolute value. Again
it cannot be zero. Even adding the two kinds of error together cannot turn 1
into 0, since every odd integer has absolute value at least 1.

For a matrix we want many independent rows to survive together. A small error
can be concentrated on a few rows and the divisible error can have enormous
entries everywhere. Here is the argument of
[OpenAI, Arithmetic tensor geometry, Theorem 2.1](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#nameddest=theorem.2.1)
in a form that gives a direct bound on the price.

Let $Y$ be the product in §5.1. We propose to produce $Z$ and allow two errors.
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

For example, take $b=0$, $q=1$ and $E=0$. Then $c=1$. Arbitrarily large even
corrections to the entries cannot buy any reduction in wire price. More
generally, write $Y^{\otimes n}$ for the product of $n$ copies of $Y$. A fixed
$c>0$ costs at most a constant in this lower bound, however large $n$ becomes.

The fractions and powers of two here concern coefficients in a specified basis.
The halves in [Collection] descriptions came from
[giving both members equal shares][Equal Contribution]. These are separate uses
of arithmetic. In the determinant argument we could replace 2 in both entry
conditions by any integer $h\ge2$ and take logarithms base $h$ in the definition
of $c$. The wire price could still be in bits.

### 7. Why one product matters

Return to Figure 44, where every pair differs by one unit. Suppose we have two
alternatives, a size-$d$ wire AB and a size-$d$ wire BC. In each alternative the
third reader has a single fixed value. Put the alternatives in disjoint blocks
at every reader, including the third reader. This is the **direct sum**, written
$\oplus$. Every reader can now read which alternative occurred.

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

Why would we need sums? An arithmetic argument may produce several tables using
the same indices and add their entries. Suppose the sum $G$ has the required
divisibility and can be written $G=Y+A+R$, where $R$ is small and $A$ is a sum
of inexpensive terms. Then $Y=(-A)+G-R$. If we approximate $-A$ by an array with
denominators dividing a power of two and include the approximation error in the
small error, we have the equation of §6. But now we need to bound a sum of
products.

This is the situation in the
[trace argument of §1.3](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf).
There each complex interpretation of the same algebraic numbers contributes a
term. Adding the values over those interpretations is called taking the
**trace**.

#### 7.1 The additional law

We need a measurement $H$ with an additional rule for direct sums. The cited
papers call such measurements **spectral functionals**. Under the four-person
condition it agrees with $w$ on products of shared indices, adds on products and
cannot increase under restriction. It also obeys, for disjoint blocks at all of
$S$ and $W=W(S)>0$,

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

The existence of compatible functionals and their shared-index values are
substantial results of
[Euclidean geometry in the asymptotic spectrum of tensors, Theorems 1.1 and 5.3](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf).
Controlling the two errors requires a further result.
[Arithmetic tensor geometry, Theorem 1.1 and Corollary 1.2](https://github.com/openai/math/blob/main/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf#nameddest=theorem.1.1)
gives that control using a supremum over compatible systems. Write $o(n)$ for
any quantity whose ratio to $n$ tends to zero. For fixed $Y$, take target
$Y^{\otimes n}$ with $\epsilon_n\to0$ and $b_n/q_n\to0$ in §6. If $Z_n$ is a sum
of $2^{o(n)}$ restrictions of wire products, some product must cost at least
$nw(Y)-o(n)$. This is a result we use for comparison. Proposition 4 does not
prove it.

### 8. Which counts survive division?

In Figure 45 the two allowed rows have different counts. Keep one shared index
for everyone in $S$. The entries where all indices agree form the **diagonal**.
Write nonzero integers $m_1,\ldots,m_d$ there and zeros everywhere else.

$$
T=\sum_{j=1}^d m_j\bigotimes_{i\in S} e_j.
$$

A **prime** $p$ is an integer greater than one with no positive divisors other
than one and itself. Every cut still has rank $d$ over the real numbers. Yet a
reader keeping only remainders modulo $p$ loses every entry divisible by $p$.
For the question on which Carol alone favors Y, the second table of §5 now has
entries 12 for 000 and 1 for 111. Its determinant is 12. The same two counts
appear on every other cut. The rank drops to one at 2 and 3. We can halve twelve
twice, first to six and then to three. We can divide it by three only once. Can
one measurement see how far down the divisibility goes?

Fix one prime $p$. Call the measurement for this prime **local**, and write it
as $P_{p,\lambda}$, where the positive number $\lambda$ sets how much each
factor of $p$ counts. We use the rules of
[Simultaneous adelic comparison and arithmetic tensor geometry, Definitions 1.1–1.2 and Theorem 1.3](https://github.com/openai/math/blob/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/paper.pdf).
We express all logarithmic values in bits. Let $v_p(m)$ count the factors of $p$
in $|m|$ and put $|m|_p=p^{-v_p(m)}$. For a single nonzero number, also called a
**scalar**, $H$ has value zero. Its value at $p$ is $\lambda\log_2|m|_p$. For
maps with rational coefficients the local rule guarantees that the value cannot
increase if no denominator in lowest terms is divisible by $p$.

Our array is a direct sum of $d$ one-dimensional blocks at every reader. Within
a single block each reader has only one index value. We can remove or restore
such a one-value index by maps with coefficient one. The block therefore has the
same value as its single entry. Applying the same direct sum law to both
measurements forces

$$
H(T)=W\log_2 d,\qquad
P_{p,\lambda}(T)=W\log_2\left(\sum_{j=1}^d |m_j|_p^{\lambda/W}\right).
$$

For the three readers in Figure 44 with counts 1 and 12, take $\lambda=W=3/2$.
At 2 the sum inside the logarithm is $1+1/4$. At 3 it is $1+1/3$. Elsewhere it
is 2. Increasing $\lambda$ drives each divisible entry's contribution toward
zero. The sum inside the logarithm tends to the rank modulo $p$.

**Proposition 5.** On these diagonals the total loss satisfies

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
simultaneous theorem cited above supplies one $H$ and a rule for randomly
choosing a local measurement at each prime. These choices work across all scales
and arrays whose entries solve polynomial equations with integer coefficients
and leading coefficient one. Such entries are called **algebraic integers**. The
theorem bounds the sum of the average losses using the logarithmic sizes
averaged over the complex interpretations of the entries. On our diagonals the
rules already force every local value.

### 9. What do the other papers use?

Start with two questions about a calculation. Who can read each index? Which
[Similarity questions][Similarity] put its readers in different groups? The
first tells us which operations a single reader can perform. The second tells us
which ranks the shared index must supply. A further choice matters for sums. Who
can tell which summand was used?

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
  visible everywhere in §7.
- [Simultaneous adelic comparison and arithmetic tensor geometry](https://github.com/openai/math/blob/main/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/paper.pdf)
  uses the cost of copying readable labels to compare different ways of
  recording functions of an input. Its measurements enter
  [The Erdős–Mollin–Walsh conjecture and gaps in powerful progressions](https://github.com/openai/math/blob/main/preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026/paper.pdf).

The [Similarity questions][Similarity] determine the differences between pairs
and the possible disagreements. Under the four-person condition, Theorem 2 gives
a unique way to express those differences as sums over the disagreements.
Arithmetic tensor geometry supplies the application. We take each pair's
difference as the price of one bit shared by that pair. Once we specify what
each reader can do, the same sums give a lower bound on the total price of the
bits needed to produce a shared value. The arithmetic argument shows what
survives errors. The stronger results on sums and simultaneous comparisons come
from the cited papers.

In Figure 19 Carol and the committee both wanted to start at 9 a.m. They would
give the same answer to any choice of starting times. In Figure 29 Carol wanted
a longer hike than the committee did. Even though she still found Alice and Bob
equally similar to her, she favored the five-hour hike while both favored the
three-hour hike. Exactly those divisions where Carol disagrees with both
contribute to the extra price of sharing the bit with her.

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
[Separation]: ../space/space_from_reason_alone.md#32-how-can-you-tell-two-entities-apart
[Balance]: ../space/space_from_reason_alone.md#33-balance
[Stability]: ../space/space_from_reason_alone.md#34-stability
[Finite Reasoning]: ../space/space_from_reason_alone.md#362-finite-reasoning
[Records]: ../space/formalized.md#5-records-and-consistency
