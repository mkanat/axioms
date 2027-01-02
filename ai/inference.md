# Inference from Similarity

Max Kanat-Alexander

December 28, 2026

## Abstract

The axioms of [Space From Reason Alone](../space/space_from_reason_alone.md)
allow an Observer to infer certain facts about the universe without having to
know all of them in advance. Let's explore what the Observer can infer from what
starting information.

## Notation

Just as a reminder:

- $B \leftarrow A \mathrel{-} C$ means "A is more similar to B."
- $B \mathrel{-} A \rightarrow C$ means "A is more similar to C."
- $B \mathrel{-} A \mathrel{-} C$ means "A is equally similar to both."

For the rest of this article, whenever we refer to individual letters like A, B,
C, D, etc. we are referring to Entities.

We also sometimes say that B "favors" A if it is more similar to A than to C.

## Part I: Inferring Similarity Between Three Entities

We will start off talking about the simplest rules of inference: what you can
know when you have just three Entities.

### A First Example

Let's take the axioms from
[Space From Reason Alone](../space/space_from_reason_alone.md) and ask a simple
question: if we know that $A \mathrel{-} B \mathrel{-} C$, what answers are
still allowed for A's similarity to the two others and C's similarity to the two
others?

Well, only these possibilities are now allowed by the axioms:

| A                               | C                               | Resulting ordering |
| ------------------------------- | ------------------------------- | ------------------ |
| $B \mathrel{-} A \rightarrow C$ | $A \leftarrow C \mathrel{-} B$  | $AC < AB = BC$     |
| $B \mathrel{-} A \mathrel{-} C$ | $A \mathrel{-} C \mathrel{-} B$ | $AC = AB = BC$     |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} C \rightarrow B$ | $AB = BC < AC$     |

If we pick one of those answers for A, say $B \mathrel{-} A \mathrel{-} C$, then
as you can see in the table, C's answer becomes _forced_:
$A \mathrel{-} C \mathrel{-} B$.

So here, if we know two facts, we can automatically infer the third. This lets
us introduce some terminology:

- We say that a Similarity relationship is **forbidden** if previous Similarity
  decisions make it impossible per our axioms.
- We say that a Similarity relationship is **forced** if it is the only possible
  answer given our past decisions.
- We say that a Similarity relationship is **possible** if it is one of multiple
  choices that could be true.

### General Rule of Equality

Looking at the table above, you might notice certain patterns in how the arrows
look. These patterns let us state an interesting rule, which we call the General
Rule of Equality:

**If one Entity is equally similar to the other two, then the other two must
either favor each other, both favor the first Entity, or all three must be
equally similar to each other.**

There's also an interesting side effect of that rule:

**Among three Entities, there can be zero, one, or three equal Similarity
relationships, but never exactly two.**

#### Intuitive Example of the General Rule of Equality

Let's say we have three people Alice, Bob, and Carol, and we want to know how
similar their personalities are.

Let's start off saying that Alice's personality is equally similar to Bob's and
Carol's.

![Alice is equally similar to Bob and Carol. How would Bob and Carol answer?](figures/personality_question.svg)

That then gives us three possibilities:

First: Bob and Carol could be practically twins in personality. (They favor each
other.)

![Bob and Carol are much closer to each other than either is to Alice.](figures/personality_twins.svg)

Second: Bob could be extremely outgoing, Carol extremely shy, and Alice
somewhere in the middle. (Both are more like Alice than they are like each
other.)

![Alice is halfway between outgoing Bob and shy Carol. Both are more like Alice than like each other.](figures/personality_middle.svg)

Finally: All three could have equally different personalities.

![Alice, Bob and Carol form an equilateral triangle. Each is equally similar to the other two.](figures/personality_equal.svg)

#### Impossible Relationships

Let's look intuitively at why one of the forbidden relationships doesn't make
sense, logically. Alice's personality is equally similar to Bob's and Carol's.
Can these two statements both be true simultaneously?

- Bob is more similar to Alice than to Carol.
- Carol is more similar to Bob than to Alice.

What would that mean? Well, let's say that Alice is sort of mild mannered. Bob
and Carol are equally different from her, somehow.

![Mild-mannered Alice is equally different from Bob and Carol. The difference between Bob and Carol is unknown.](figures/personality_unknown.svg)

Okay, so let's say Bob's personality is more like that of mild-mannered Alice
than it is like Carol's. So we could say something like "Bob is more calm and
Carol is more aggressive."

![Calm Bob is closer to mild-mannered Alice than to aggressive Carol.](figures/personality_bob.svg)

But then we try to say Carol is more similar to Bob than she is to Alice. That
all seems _maybe_ fine---you just say that Carol is more aggressive, but closer
to Bob's calm than she is to Alice's mild mannered nature.

![On a separate line, Carol is closer to Bob than to Alice. Bob is between Alice and Carol.](figures/personality_carol.svg)

You can start to see the problem: it looks like Bob is in two different places
at once.

The problem becomes the most clear when you try to make all three statements
together.

![Both positions for Bob are as far from Alice as Carol is. On the longer dashed side, Bob is more like Alice than Carol. On the shorter solid side, Carol is more like Bob than Alice.](figures/personality_conflict.svg)

The logical statements are irrational, and they also can't be drawn as a real
triangle (as [Space From Reason Alone](../space/space_from_reason_alone.md)
proves).

### Unequal Relationships

Above we gave the simplest example, when you have at least one Similarity
relationship where something is equally similar to two other things. But what if
you start off only knowing $A \leftarrow B \mathrel{-} C$? That gives you this
table of possibilities:

| A                               | C                               | Resulting ordering |
| ------------------------------- | ------------------------------- | ------------------ |
| $B \mathrel{-} A \rightarrow C$ | $A \leftarrow C \mathrel{-} B$  | $AC < AB < BC$     |
| $B \mathrel{-} A \mathrel{-} C$ | $A \leftarrow C \mathrel{-} B$  | $AC = AB < BC$     |
| $B \leftarrow A \mathrel{-} C$  | $A \leftarrow C \mathrel{-} B$  | $AB < AC < BC$     |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} C \mathrel{-} B$ | $AB < AC = BC$     |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} C \rightarrow B$ | $AB < BC < AC$     |

We know that these options are **forbidden**:

| A                               | C                               |
| ------------------------------- | ------------------------------- |
| $B \mathrel{-} A \rightarrow C$ | $A \mathrel{-} C \mathrel{-} B$ |
| $B \mathrel{-} A \rightarrow C$ | $A \mathrel{-} C \rightarrow B$ |
| $B \mathrel{-} A \mathrel{-} C$ | $A \mathrel{-} C \mathrel{-} B$ |
| $B \mathrel{-} A \mathrel{-} C$ | $A \mathrel{-} C \rightarrow B$ |

### General Rule of Favor

Looking at the above table lets us lay out our second general rule:

**Whenever one Entity favors another, either the favor is mutual, the third
Entity also favors the favored Entity, or both.**

In other words, given $A \leftarrow B \mathrel{-} C$, these are the three
options:

- $B \leftarrow A \mathrel{-} C$
- $A \leftarrow C \mathrel{-} B$
- Both $B \leftarrow A \mathrel{-} C$ and $A \leftarrow C \mathrel{-} B$

#### Intuitively Using the General Rule of Favor

Let's go back to Alice, Bob, and Carol. This time all we care about is their
sense of humor. Bob's sense of humor is more like Alice's than it is like
Carol's.

![Bob’s sense of humor is more like Alice’s than Carol’s. Alice’s and Carol’s comparisons are still unknown.](figures/humor_question.svg)

Let's say Bob loves dry humor. Somebody says something ridiculous with a
perfectly straight face and Bob cracks up. Carol loves slapstick. She starts
laughing when the guy falls out of his chair.

What makes Alice laugh? Let's put the three of them on a line, with dry humor on
the left and slapstick on the right.

Well, maybe Alice likes her humor even drier than Bob does. Every once in a
while Bob laughs when the guy falls out of his chair, too. Alice just wonders if
he's okay.

![Alice and Bob are close together at the dry end of the scale. Carol is closer to Bob than to Alice.](figures/humor_mutual.svg)

So Alice and Bob are the most like each other. **The favor is mutual.** But Bob
is a little more like Carol than Alice is.

Now suppose Alice laughs at both jokes, but the guy falling out of his chair
makes her laugh harder.

![Alice is between Bob and Carol, a little closer to Carol.](figures/humor_both_favor_alice.svg)

You can see the whole set of relationships most clearly as a triangle:

![Bob and Carol are farthest apart. Both are closer to Alice, who is a little closer to Carol than to Bob.](figures/humor_favor_triangle.svg)

Bob and Carol are both more similar to Alice than they are to each other.

#### Can Alice Change Her Mind?

What if we change just one thing? Alice still laughs at both jokes, but now it's
the one delivered with a straight face that makes her laugh harder.

![Alice is still between Bob and Carol, but now she is closer to Bob.](figures/humor_both.svg)

That gives us this triangle, also perfectly valid:

![Alice is now closer to Bob than to Carol. Bob and Carol are still farthest apart, so both still favor Alice.](figures/humor_both_triangle.svg)

Carol and Bob are still both more similar to Alice than to each other. Alice can
change her mind, but Bob and Carol's relationship to each other doesn't change.

#### Violations of the General Rule of Favor

Let's go back to when Alice laughed harder at the guy falling out of his chair.
What did we know then?

- Bob is more like Alice.
- Alice is more like Carol.

![Bob is closer to Alice than to Carol. Alice is closer to Carol than to Bob. Who is Carol closer to?](figures/humor_carol_question.svg)

Now here are two things that _can't_ be true:

- Carol is more like Bob
- Carol is equally similar to Bob and Alice

![The top line from Carol toward Bob is shorter than the distance from Carol to Alice. The bottom line equals that distance. Both leave a gap.](figures/humor_impossible.svg)

As you can see, those relationships are both illogical and impossible to draw.

#### Inferring Using the General Rule of Favor

Let's see how we can use this rule to make an inference. Suppose we already
know:

- $A \leftarrow B \mathrel{-} C$
- $B \mathrel{-} A \mathrel{-} C$

Per the rule, our options are:

- **The favor is mutual**: already ruled out ($A \leftarrow B$ in the first item
  and $B \mathrel{-} A$ in the second)
- **The third Entity also favors the favored Entity**: this is the only
  possibility, so $A \leftarrow C \mathrel{-} B$ is forced.

#### When There Are No Equal Answers

Another interesting pattern arises when there are no equal similarities:

| A favors | B favors | C favors | Mutual favor |
| -------- | -------- | -------- | ------------ |
| C        | A        | A        | A and C      |
| B        | A        | A        | A and B      |
| B        | A        | B        | A and B      |

Whenever three Entities each favor one of the other two, _exactly_ one pair must
favor each other.

#### Circular Similarity Is Impossible

We can never have all three of these simultaneously:

- A favors B.
- B favors C.
- C favors A.

### Our Two Rules Are Complete

The General Rule of Equality and the General Rule of Favor are all we need to
tell whether any combination of Similarity answers among three individual
Entities is valid.

### Knowing What We Do and Don't Know

One of the most interesting things about this system is that we can know when we
_don't_ know something, and also know what data would be required to find out.
Any time we have only **possible** answers, we know that we don't know the
answer. However, we also can clearly say which answers would have to be filled
in to force an answer.

For example, let's say we know $A \mathrel{-} B \mathrel{-} C$ and we want to
know what C's Similarity relationship is to A and B. We know a few things:

1. We know what's missing: we need to know A's relationship to B and C.
2. We know there are only three possibilities for A's relationship.
3. We know all of the relationships that C _can't_ have to A and B.

### A Simple Inference

Let's say that we know two facts:

- A cat is more like a dog than a human.
- A human is equally different from a dog and a cat.

This then forces the statement: "a dog is more like a cat than a human."

Here, one can start to see how an AI might use this Similarity system to infer
information that it does not know.

## Part II: Similarity on Four or More Entities

What happens when you have more than three Entities?

### The Math of Four Entities

Now we have four entities: A, B, C, and D. Some basic math about those:

- There are 12 total Similarity questions you can ask between four entities.
- Before applying our axioms, there are $3^{12}$ (531,441) possible combinations
  of those Similarity questions.
- After applying our axioms, there are only 3,147 valid combinations.

Let's say I know the answer to just one Similarity question. In this case, let's
say it's $A \mathrel{-} B \mathrel{-} C$, like we started off with when
analyzing three entities. That leaves us with:

- 11 remaining Similarity questions
- 453 possible combinations of answers to those 11 questions after applying our
  axioms

Okay. What if I know two? Let's say I also know $A \mathrel{-} D \mathrel{-} C$.
Then there are:

- 10 remaining Similarity questions
- 59 possible combinations of answers to those 10 questions (obeying our axioms)

These numbers keep getting smaller and smaller. However, there's an important
thing to understand: they get smaller in different ways depending on _what_
knowledge we have. I happened to pick the two relationships that narrow down the
choices the fastest. If I had started with something like
$A \leftarrow B \mathrel{-} C$ I would have had a lot more options to choose
from for the remaining relationships.

So things get a lot more complex with four Entities. Let's start to see what
rules we _can_ figure out about four Entities.

### Minimum Knowledge With Four Entities

So, the first question we want to ask is: how much do we have to know before we
know everything? We can think of this in two ways:

1. How many Similarity questions have to be answered before we can force _every_
   answer?
2. How many Similarity questions have to be answered in order to give us one
   _particular_ answer?

### Forcing Every Answer

Let's start off with the first one: forcing every answer. However, remember
something from the section above: different starting knowledge reduces our
possibilities in different ways. If we start with
$A \leftarrow B \mathrel{-} C$, we actually might need to answer _more_
Similarity questions about the universe than if we started with
$A \mathrel{-} B \mathrel{-} C$.

It turns out there are two different questions you can ask here:

1. **We Control the Answers**: What is the fewest additional decisions that
   _could_ force every answer, if we get to choose every answer along the way?
   Like what is the shortest _possible_ path to having a universe with forced
   answers?
2. **We Don't Control The Answers**: What is the smallest set of additional
   questions we must be prepared to ask to _guarantee_ that we know everything?
   Like assume we can't control the answers---what's the maximum number of
   questions we might _have_ to ask to force all the other answers in the
   universe?

### We Control the Answers

I'll just give you the headline up front: it is impossible to completely
determine the twelve individual Similarity relationships among four Entities
with fewer than five decisions.

Why five? Because four Entities have six differences ($AB$, $AC$, $AD$, $BC$,
$BD$, and $CD$), and every Similarity decision connects two of those
differences. It takes at least five such connections to connect all six
differences.

This continues to be the rule as you have more and more entities. The general
rule is:

**Law of Minimum Decisions**: The minimum number of decisions required to force
every Similarity answer in a universe is exactly one less than the number of
differences in that universe.

Here's what that looks like as you climb up the number of entities:

| Entities | Differences | Similarity questions | Minimum decisions |
| -------: | ----------: | -------------------: | ----------------: |
|        2 |           1 |                    0 |                 0 |
|        3 |           3 |                    3 |                 2 |
|        4 |           6 |                   12 |                 5 |
|        5 |          10 |                   30 |                 9 |
|        6 |          15 |                   60 |                14 |
|        7 |          21 |                  105 |                20 |
|        8 |          28 |                  168 |                27 |
|       10 |          45 |                  360 |                44 |
|      100 |       4,950 |              485,100 |             4,949 |

Look at the table. Did you notice anything?

**Law of Increasing Inference**: As the number of Entities increases, the
proportion of knowledge we have to explicitly provide can approach zero.

It can also be phrased: As the number of Entities in a universe increases, the
proportion of all individual Similarity relationships that can be inferred from
a minimum set of decisions approaches 100%.

The mathematics is particularly elegant.

For $n$ Entities, the proportion of answers we must explicitly provide in the
best case is:

$$
\frac{\frac{n(n-1)}{2}-1}{\frac{n(n-1)(n-2)}{2}}
= \frac{n+1}{n(n-1)}
$$

### We Don't Control the Answers

Well, that all seems very convenient, but all of that is just about the case
where we control the answers. In a real universe, things just _have_ Similarity
relationships, we don't get to choose them.

I'll once again give you the headline up front, for four entities: we can always
determine all twelve Similarity relationships by asking at most **ten
questions**, provided we choose our questions intelligently.

In general there's a range of how many questions we might need to ask. Here's an
example table that demonstrates this.

|                                                                                Starting knowledge | Fewest additional decisions we could need | Maximum additional questions we must be prepared to ask |
| ------------------------------------------------------------------------------------------------: | :---------------------------------------- | :------------------------------------------------------ |
|                                                                                           Nothing | 5                                         | 10                                                      |
|                                                                   $A \mathrel{-} B \mathrel{-} C$ | 4                                         | 7                                                       |
|                                                                    $A \leftarrow B \mathrel{-} C$ | 4                                         | 9                                                       |
|                                  $A \mathrel{-} B \mathrel{-} C$, $A \mathrel{-} D \mathrel{-} C$ | 3                                         | 5                                                       |
| $A \mathrel{-} B \mathrel{-} C$, $A \mathrel{-} D \mathrel{-} C$, $B \mathrel{-} A \mathrel{-} D$ | 2                                         | 2                                                       |

The next interesting fact is: _which_ question we ask matters quite a bit.

Suppose we already know $A \leftarrow B \mathrel{-} C$. That leaves us with
1,347 possible combinations of Similarity answers. We can guarantee completion
with nine additional questions.

Now consider two possible next questions:

| Question                     | Possible answers | Maximum questions still needed afterward |
| ---------------------------- | ---------------- | ---------------------------------------: |
| Is A more similar to B or C? | B / Equal / C    |                                8 / 6 / 7 |
| Is A more similar to B or D? | B / Equal / D    |                                9 / 6 / 7 |

So, two weird facts there:

1. There's a chance that asking that second question won't reduce the required
   knowledge at all.
2. Sometimes the answers reduce the required knowledge even more.

That's a particularly interesting result for AI. Some questions are more useful
than others, even when none of their answers are already known.

### The Upper Bound for Necessary Questions

Our axiom of Transitivity starts to give us insight into the maximum number of
questions we could have to ask, for any number of Entities.

Suppose we have 100 Entities. Pick one Entity, A. There are 99 other Entities
that A can compare itself to, which could require 4,851 possible Similarity
questions. But we don't have to ask all of those: we just have to sort the other
99 Entities in order of their Similarity to A, allowing ties. Transitivity gives
us every remaining answer. We just have to ask enough Similarity questions to
establish the ordering of every difference involving A.

For example, suppose we know:

- $B \leftarrow A \mathrel{-} C$
- $C \leftarrow A \mathrel{-} D$

That gives us $AB < AC < AD$, which forces $B \leftarrow A \mathrel{-} D$ by
Transitivity.

We can then repeat that for every other Entity.

| Entities | Total questions | At most this many questions needed | At least this much inferred |
| -------: | --------------: | ---------------------------------: | --------------------------: |
|       10 |             360 |                                210 |                      41.67% |
|      100 |         485,100 |                             56,600 |                      88.33% |
|    1,000 |     498,501,000 |                          8,967,000 |                      98.20% |

So this gives us our _worst case_ of how many questions we have to ask to force
every Similarity answer in the universe.

It seems that the Law of Increasing Inference applies _even when we have no
control over the answers_.

The math here is actually quite simple.

#### 1. How many questions are there?

For $n$ Entities, each Entity can compare itself to every pair of the other
$n-1$ Entities.

That gives us:

$$
\frac{n(n-1)(n-2)}{2}
$$

total Similarity questions.

#### 2. How many questions do we have to ask?

By Transitivity, we only need to sort the other $n-1$ Entities by their
Similarity to each Entity.

A standard merge sort can sort $n-1$ items using at most
$(n-1)\lceil\log_2(n-1)\rceil$ comparisons.

Since we have to do this for all $n$ Entities, we need at most
$n(n-1)\lceil\log_2(n-1)\rceil$ Similarity questions.

#### 3. What proportion of questions must we ask?

Divide the second expression by the first:

$$
\frac{n(n-1)\lceil\log_2(n-1)\rceil}
{\frac{n(n-1)(n-2)}{2}}
$$

Which simplifies to:

$$
\frac{2\lceil\log_2(n-1)\rceil}{n-2}
$$

As $n$ increases, this approaches zero.

|  Entities | Maximum proportion explicitly asked | Minimum proportion inferred |
| --------: | ----------------------------------: | --------------------------: |
|        10 |                                100% |                          0% |
|       100 |                              14.29% |                      85.71% |
|     1,000 |                              2.004% |                     97.996% |
|    10,000 |                             0.2801% |                    99.7199% |
|   100,000 |                             0.0340% |                    99.9660% |
| 1,000,000 |                             0.0040% |                    99.9960% |

### Our Two Equations so Far

So now we have a lower bound and an upper bound for the Law of Increasing
Inference:

| Situation                    | Proportion of questions explicitly answered                                  |
| ---------------------------- | ---------------------------------------------------------------------------- |
| We control the answers       | $\displaystyle\frac{n+1}{n(n-1)}$ (exact minimum)                            |
| We don't control the answers | $\displaystyle\frac{2\lceil\log_2(n-1)\rceil}{n-2}$ (guaranteed upper bound) |

In fact, the general law is this:

Let $Q(n)$ be the minimum number of questions we must be prepared to ask to
guarantee complete knowledge of all individual Similarity relationships among
$n$ Entities.

Then:

$$
\boxed{Q(n) = \Theta(n^2 \log n)}
$$

And we can get more precise than that for different situations:

| Situation                            | Growth of necessary decisions |
| ------------------------------------ | ----------------------------- |
| We control the answers               | $\Theta(n^2)$                 |
| We don't control the answers         | $\Theta(n^2 \log n)$          |
| Total available Similarity knowledge | $\Theta(n^3)$                 |

Therefore, the proportion of knowledge we must explicitly acquire grows as
follows:

| Situation                    | Proportion explicitly acquired |
| ---------------------------- | ------------------------------ |
| We control the answers       | $\Theta(\frac{1}{n})$          |
| We don't control the answers | $\Theta(\frac{\log n}{n})$     |

### The Optimal Strategy for Inference

Here's the exact recursive formula you can use to derive the above bounds:

Let K represent everything we currently know.

If every Similarity answer is already forced, then $Q(K)=0$.

Otherwise, $Q(K)=1+\min_q\max_a Q(K\cup\{q=a\})$.

In plain English:

1. Consider each question whose answer we don't know.
2. Consider every possible answer to that question.
3. Determine how many additional questions would be required in each case.
4. Assume we receive the least helpful answer.
5. Choose the question whose least helpful answer leaves us with the least work.

This gives us the exact optimal strategy, including when we start with
particular knowledge.

### The Efficient Strategy for Inference

The problem with the recursive formula above is that _calculating_ the strategy
becomes computationally expensive as the universe grows. There are alternative
heuristic approaches in
[Choosing Which Similarity Questions to Ask](inference/heuristic/README.md).

You can read that paper to see the full algorithms. One particularly interesting
outcome from that research is that we can put an upper bound on how many other
Similarity questions can be settled by answering one question. In a universe of
$n$ Entities, one new answer can force at most

$$
n\left\lfloor\frac{(n-1)^2}{4}\right\rfloor - 1
$$

_other_ Similarity answers. We subtract one because we supplied the first answer
ourselves.

### The Full Law of Minimum Decisions

We can also slightly expand our Law of Minimum Decisions now that we have
established all of the above facts.

Let $M(U)$ be the minimum number of Similarity decisions necessary to completely
describe a particular universe $U$ containing $n$ Entities.

For $n \geq 4$:

$$
\boxed{\frac{n(n-1)}{2}-1 \leq M(U) \leq n(n-2)}
$$

Both bounds are attainable.

The lower bound is our existing Law of Minimum Decisions.

The upper bound follows because each Entity has $n-1$ other Entities ranked by
Similarity. To describe that ranking, we only need to specify the $n-2$
relationships between consecutive members of the ranking. Transitivity gives us
everything else. Repeat that for all $n$ Entities.

Here's some sample values showing the minimum and maximum decisions that would
be _necessary_ to force all answers in the universe:

| Entities | Minimum | Maximum |
| -------: | ------: | ------: |
|        4 |       5 |       8 |
|        5 |       9 |      15 |
|       10 |      44 |      80 |
|      100 |   4,949 |   9,800 |
|    1,000 | 499,499 | 998,000 |

What's particularly interesting is that no universe requires even twice as many
decisions to describe as the simplest possible universe of the same size.

This also gives us a stronger formulation of the Law of Increasing Inference.
Since

$$
\frac{n(n-2)}{\frac{n(n-1)(n-2)}{2}}
=\frac{2}{n-1},
$$

regardless of what the Similarity relationships in a universe actually are, the
proportion of knowledge necessary to describe them approaches zero as the number
of Entities increases.

### Discovering a Particular Answer

What if we don't want to force every answer in the universe, we just want to
provide enough information to force _one_ Similarity question?

If we control the answers, then it requires just two answers, regardless of the
size of the universe---basically our original rules about three entities.

If we don't control the answers, we run into a problem: the question we are
trying to force _could_ be a question whose answer we must supply in order to
fully describe the universe. (That is, the answer might not _be_ inferrable in
that universe---it might be required to infer other things, instead.)

This gives us two types of Similarity answers for a universe:

- **Necessary**: Its answer cannot be inferred even if we know every other
  answer.
- **Inferrable**: Its answer can be forced by some combination of other answers.

#### The General Rule of Forcing Particular Answers

In general, the rule would be:

**General Rule of Forcing Particular Answers**: The minimum number of Similarity
answers required to force a particular answer is the length of the shortest
chain of inference connecting the two differences we are asking about.

For example, suppose we want to know whether $AB < AC$. If we know:

$AB < BC < AC$

then we only needed two answers to force the answer we wanted. However, suppose
the shortest available chain was:

$AB < BD < CD < AC$

Then we would need three answers.

If no such chain exists, then the answer is Necessary.

## Part III: Collections

The above covered the math, logic, and algorithms of pure Similarity comparisons
between Entities. However, we get much more power once we start to consider
Collections as well.

### Orderings vs Similarity

Now, there's one thing we didn't go over in the Similarity equations above. When
you have four entities and 12 total Similarity questions, you have 3,147 valid
combinations of Similarity questions per our axioms. However, that actually
allows for 4,683 potential Orderings of differences in the universe.

Once you have four or more entities in the universe, the number of available
Orderings and the number of possible combinations of Similarity questions are
not the same. That didn't happen at three entities---there were 13 valid
combinations of Similarity answers and 13 valid Orderings that could result.

To understand how this can happen, let's look at an example where we know all 12
Similarity answers but still don't know the Ordering of differences in the
universe.

- A's answers: $B \mathrel{-} A \rightarrow C$, $B \mathrel{-} A \mathrel{-} D$,
  $C \leftarrow A \mathrel{-} D$
- B's answers: $A \mathrel{-} B \mathrel{-} C$, $A \mathrel{-} B \rightarrow D$,
  $C \mathrel{-} B \rightarrow D$
- C's answers: $A \leftarrow C \mathrel{-} B$, $A \leftarrow C \mathrel{-} D$,
  $B \mathrel{-} C \mathrel{-} D$
- D's answers: $A \mathrel{-} D \rightarrow B$, $A \mathrel{-} D \mathrel{-} C$,
  $B \leftarrow D \mathrel{-} C$

Interestingly, knowing that, there are still multiple possible Orderings:

- $AC < BD < AB = BC = AD = CD$
- $AC = BD < AB = BC = AD = CD$
- $BD < AC < AB = BC = AD = CD$

This is because of a principle that the Space paper notes: you can't fix the
geometry of a universe purely through Similarity questions on individual
Entities. You must use Collections to get to a single fixed Ordering.

Here are the Collection decisions that would fix each of the above Orderings:

| Collection decision                         | Ordering                      |
| ------------------------------------------- | ----------------------------- |
| $(B,C) \leftarrow (A,B) \mathrel{-} (A,D)$  | $AC < BD < AB = BC = AD = CD$ |
| $(B,C) \mathrel{-} (A,B) \mathrel{-} (A,D)$ | $AC = BD < AB = BC = AD = CD$ |
| $(B,C) \mathrel{-} (A,B) \rightarrow (A,D)$ | $BD < AC < AB = BC = AD = CD$ |

### Minimum Decisions with Collections

We can revisit the minimum decisions required to fix every Similarity question
in a universe, with Collections. Here is the minimum set of questions required
to fix all answers in a universe if we just ask Entity Similarity questions vs
if we _just_ ask Collection Similarity questions.

| Entities | Entity Similarity | Collection Similarity |
| -------: | ----------------: | --------------------: |
|        3 |                 2 |                     2 |
|        4 |                 5 |                     3 |
|        5 |                 9 |                     4 |
|        6 |                14 |                     5 |
|       10 |                44 |                     9 |

Let's look at this for an example of four entities. What are the three
Collection decisions we have to make to fix the whole universe for four
entities?

- $B \mathrel{-} A \mathrel{-} (A,C)$
- $C \mathrel{-} B \mathrel{-} (B,D)$
- $(B,C) \mathrel{-} (A,C) \mathrel{-} (A,D)$

Together, these three decisions force B to be the midpoint of A and C, and C to
be the midpoint of B and D. Those three decisions then force every Entity
relationship in the universe.

However, that is "cheating" a little bit: it forces A, B, C, and D onto a single
line. (That is, our "minimum answers" only work for a one-dimensional universe).

With $n - 1$ simple Collection decisions, we can always put $n$ Entities at
equal intervals on a single line.

You can also see (in the table) that the Law of Increasing Inference could
theoretically become even more powerful with Collections.

### Generalized Law of Minimum Collection Decisions

Let $M_C(U)$ be the minimum number of Collection decisions necessary to
determine every individual Similarity answer in a particular universe $U$.

If we only allow Collections of two individual Entities, our bounds for
$3 \leq n \leq 10$ are:

$$
\boxed{n-1 \leq M_C(U) \leq \frac{n(n-1)}{2}-1}
$$

For $n \geq 11$, the same upper bound holds. The minimum is
[either $n-2$ or $n-1$](inference/collections/support/README.md#how-many-answers-do-simple-collections-save).
We can achieve $n-1$, but we don't know whether we can save one more decision.

| Entities | Individual minimum | Individual maximum | Collection minimum | Collection maximum |
| -------: | -----------------: | -----------------: | -----------------: | -----------------: |
|        4 |                  5 |                  8 |                  3 |                  5 |
|        5 |                  9 |                 15 |                  4 |                  9 |
|        6 |                 14 |                 24 |                  5 |                 14 |
|       10 |                 44 |                 80 |                  9 |                 44 |

Wildly, the Collection _maximum_ is the individual Entity _minimum_.

If we allow arbitrarily nested Collections, we can achieve the lower bound of
$n-2$ for every $n \geq 3$:

$$
\boxed{n-2 \leq M_C(U) \leq \frac{n(n-1)}{2}-1}
$$

Given the complexity of arbitrary nesting, I would imagine that most of the time
trying to use arbitrary nesting wouldn't be worth it, but perhaps there are
practical applications that make it useful.

### Generalized Law of Increasing Inference for Collections

Since both the "simple Collections" (two Entities) and "nested Collections" Law
of Minimum Decisions have the same upper bound, the generalized version of the
Law of Increasing Inference is the same no matter how you structure your
Collections.

Since

$$
\frac{\frac{n(n-1)}{2}-1}{\frac{n(n-1)(n-2)}{2}}
=\frac{n+1}{n(n-1)},
$$

regardless of what the Similarity relationships in a universe actually are, the
proportion of knowledge necessary to describe them using Collection decisions
approaches zero as the number of Entities increases.

What's interesting is the comparison. For simple Collections, the best-case
figures in both tables use the $n-1$ decisions we know suffice.

| Decisions allowed   | Worst-case proportion required | Best-case proportion required |
| ------------------- | -----------------------------: | ----------------------------: |
| Individual Entities |                $\frac{2}{n-1}$ |          $\frac{n+1}{n(n-1)}$ |
| Simple Collections  |           $\frac{n+1}{n(n-1)}$ |            $\frac{2}{n(n-2)}$ |

Here is what that looks like as a table with actual numbers:

| Entities | Individual Similarity questions | Individual minimum | Individual maximum | Collection minimum | Collection maximum |
| -------: | ------------------------------: | -----------------: | -----------------: | -----------------: | -----------------: |
|        4 |                              12 |                  5 |                  8 |                  3 |                  5 |
|       10 |                             360 |                 44 |                 80 |                  9 |                 44 |
|      100 |                         485,100 |              4,949 |              9,800 |                 99 |              4,949 |
|    1,000 |                     498,501,000 |            499,499 |            998,000 |                999 |            499,499 |
|   10,000 |                 499,850,010,000 |         49,994,999 |         99,980,000 |              9,999 |         49,994,999 |

Once again, the worst case with Collections is the best case with individual
Entities.

And in the best case, Collections make the proportion of explicitly supplied
knowledge approach zero quadratically rather than linearly.

### Inference from Collection Answers

How much can we infer from one Collection answer, two answers, etc.?

Starting with no prior knowledge, a single Collection answer can force **at most
two** individual Entity Similarity answers, regardless of how many Entities
exist in the universe.

For example, suppose we know $B \leftarrow A \mathrel{-} (A,C)$ (A is more
similar to B than to the midpoint of AC). We immediately know two other things:

- $B \leftarrow A \mathrel{-} C$
- $A \leftarrow B \mathrel{-} C$

However, once we have _two_ Collection decisions, we can force _nine_ individual
Entity answers, in the best case. (The worst case remains zero, just like with
Entities---some answers don't tell us anything new.)

### Maximum Inference Power of Collection Answers

If you allow arbitrarily nested Collections, you can determine at most

$$
\boxed{\frac{k(k+1)(k+2)}{2}}
$$

individual Entity Similarity answers, assuming at least $k+2$ Entities are
available. That looks like this:

| Decisions | Maximum Answers |
| --------: | --------------: |
|         1 |               3 |
|         2 |              12 |
|         3 |              30 |
|         4 |              60 |
|         5 |             105 |
|        10 |             660 |

To achieve this maximum, start with $(A,C) \mathrel{-} B \mathrel{-} (B,(A,C))$.
This says that B is just as far from $(A,C)$ as it is from the point halfway
there. So B must be the midpoint of A and C. Repeat the same pattern to make C
the midpoint of B and D, and so on. After $k$ decisions, all $k+2$ Entities are
equally spaced on a line.

#### With Simple Collections

What if we only allow two-Entity Collections?

Let $F(k)$ be the maximum number of individual Similarity answers forced by $k$
simple Collection decisions, starting with no prior knowledge and at least $k+2$
Entities available.

Let $N(k)$ be the total number of individual Similarity questions among $k+2$
Entities.

$$
N(k)=\frac{k(k+1)(k+2)}{2}
$$

Then for $k\geq 1$,

$$
\boxed{N(k)-\min\{2k-1,5+\lceil k/2\rceil,10\} \leq F(k) \leq N(k)}
$$

Here are the bounds we know can be achieved:

| Decisions | Achievable |
| --------: | ---------: |
|         1 |          2 |
|         2 |          9 |
|         3 |         25 |
|         4 |         53 |
|         5 |         97 |
|         6 |        160 |
|         7 |        243 |
|         8 |        351 |
|         9 |        485 |
|        10 |        650 |

We do not yet know the exact formula for what is achievable with simple
Collections, but the general scale is similar to arbitrary Collections.

### General Uses of Collections in Inference

There are a lot of different ways you can use Collections during inference.

#### Fixing Positions

You can force B to be the midpoint of A and C via Collections. This also means
that B can stand in for $(A,C)$ in all Similarity questions, giving it the
inference power of Collections.

#### Inferring Preferences

If $B \leftarrow A \mathrel{-} (A,C)$, then $A \leftarrow B \mathrel{-} C$.

| A's answer                          | Possible preferences of B |
| ----------------------------------- | ------------------------- |
| $B \leftarrow A \mathrel{-} (A,C)$  | A only                    |
| $B \mathrel{-} A \mathrel{-} (A,C)$ | A or equally similar      |
| $B \mathrel{-} A \rightarrow (A,C)$ | All three possibilities   |

#### Eliminating Possibilities

If $B \mathrel{-} A \mathrel{-} (A,C)$, then these are allowed:

- $A \leftarrow B \mathrel{-} C$
- $A \mathrel{-} B \mathrel{-} C$

But this is not: $A \mathrel{-} B \rightarrow C$.

Notice that $B \mathrel{-} A \mathrel{-} (A,C)$ also tells us that
$B \leftarrow A \mathrel{-} C$, because $AB = \frac{AC}{2}$. That eliminates
$A \mathrel{-} B \rightarrow C$.

If _all_ we knew were $B \leftarrow A \mathrel{-} C$, the General Rule of Favor
would have still allowed $A \mathrel{-} B \rightarrow C$.

#### Reverse Agreement

We can apply the Space paper's
[Agreement axiom](../space/space_from_reason_alone.md#29-agreement) backwards.

Suppose we know A's Similarity to D and E, and we also know the Collection
$(A,C)$'s Similarity to D and E. What can we infer about C's Similarity to D and
E?

| A favors | (A,C) favors | C can favor |
| -------- | ------------ | ----------- |
| D        | D            | Anything    |
| D        | Neither      | E           |
| D        | E            | E           |
| Neither  | D            | D           |
| Neither  | Neither      | Neither     |
| Neither  | E            | E           |
| E        | D            | D           |
| E        | Neither      | D           |
| E        | E            | Anything    |

In seven of the nine cases, C's answer is forced.

#### Comparing Disjoint Differences

How can we determine whether $AB < CD$, $AB = CD$, or $AB > CD$? Since $AB$ and
$CD$ have no Entity in common, we can't compare them directly with a single
Similarity question about individual Entities.

But we can ask whether $(A,C)$ is more similar to $(B,C)$ or to $(A,D)$.

| Similarity answer                           | What we know |
| ------------------------------------------- | ------------ |
| $(B,C) \leftarrow (A,C) \mathrel{-} (A,D)$  | $AB < CD$    |
| $(B,C) \mathrel{-} (A,C) \mathrel{-} (A,D)$ | $AB = CD$    |
| $(B,C) \mathrel{-} (A,C) \rightarrow (A,D)$ | $AB > CD$    |

This works because the two differences we are comparing are exactly half of $AB$
and half of $CD$, respectively.

### Simple Inference Examples with Collections

#### A Trip to the Zoo

Suppose we know two things:

- A penguin is more like a duck than a seal.

  ![The line from the penguin to the duck is shorter than the dotted line to the seal.](figures/zoo_penguin.svg)

- Taken together, a penguin and an otter are equally similar to a duck and a
  seal.

  ![The penguin and otter together are equally far from the duck and the seal.](figures/zoo_pair.svg)

Which is the otter more like? It has to be the seal. If the otter were more like
the duck, or even equally similar to both, the pair would be more like the duck.

![The midpoint between the penguin and otter is equally far from the duck and the seal. The penguin is closer to the duck, so the otter is closer to the seal.](figures/zoo_otter.svg)

#### A Walk Down Main Street

Let's say we know three things about the buildings in a town:

- The library is exactly halfway between the school and the bakery.

  ![Two equal stretches of Main Street connect the school to the library and the library to the bakery.](figures/street_midpoint.svg)

- The library is equally far from the bank and the post office.

  ![Two equal lines connect the library to the bank and the post office.](figures/street_library.svg)

- The school is closer to the bank than to the post office.

  ![The solid line from the school to the bank is shorter than the dotted line to the post office.](figures/street_school.svg)

Which is closer to the bakery? The post office!

![The library sits at the midpoint just like the pair at the zoo. The school is closer to the bank, and the bakery is closer to the post office.](figures/street_bakery.svg)

How do we know? The library can stand in for the Collection of the school and
the bakery. So we can make exactly the same inference we made at the zoo.

#### Changing a Sandwich

Suppose we're making a ham and Swiss sandwich. Let's consider just the two
fillings as a Collection. We can change either the meat or the cheese.

![The original ham and Swiss sandwich is in the middle. On the left, turkey replaces ham. On the right, blue cheese replaces Swiss.](figures/sandwich_choices.svg)

Let's say that, as far as taste goes, ham and Swiss together are more like
turkey and Swiss than ham and blue cheese.

![The shorter line shows the smaller change in taste when we replace the ham. The longer line shows the larger change when we replace the Swiss.](figures/sandwich_taste.svg)

What does that tell us about the ingredients? Ham and turkey taste more alike
than Swiss and blue cheese do.

![Each ingredient difference is twice the corresponding sandwich difference. The line from ham to turkey is shorter than the line from Swiss to blue cheese.](figures/sandwich_ingredients.svg)

## Part IV: Consequences

Now we understand the core principles of using Similarity and Collections. Given
these rules, there are some interesting consequences that can be useful
mathematically in different circumstances.

### The Rule of Unforced Entity Answers

All questions that involve only Entities (no Collections) either have one forced
answer or three possible answers. There are no questions that have _two_
possible answers. More specifically:

**The Rule of Unforced Entity Answers**: As long as both the questions we've
answered and the question we're asking are about individual Entities, either
there is one forced answer, or all answers are possible.

This is clear if you look back at the tables in Part I. Either there is one
forced answer or all three possibilities remain.

What's perhaps more interesting is that this is true of any question on Entities
in any universe, no matter how many Entities there are and how many answers we
already have. Either those answers force one answer, or we know _nothing_ about
that question. Forcing is the only way to learn anything.

### The Rule of Unforced Collection Answers

Okay, so what if we allow Collection questions, does that change what we know
about unforced answers? It does, it turns out.

**The Rule of Unforced Collection Answers**: If a question involves a
Collection, or if any of the decisions that constrain its answer involve
Collections, then an unforced question can have two or three possible answers.
However, if there are exactly two, one must be equality.

You might be wondering, "how do I know which previous decisions constrain an
answer?" The answer to that is fairly complex, so there is a whole separate
paper about it: [Which Decisions Matter?](decisions.md).

### The Rule of Forced Equality

Here's a surprising fact:

**The Rule of Forced Equality**: Whenever an equality is forced, the equalities
we were given are enough to force it, alone.

In other words, if an equality is forced, it was _only_ other equalities that
forced it.

### The Rule of Partial Knowledge

When you look at both the Rule of Unforced Collection Answers and the Rule of
Forced Equality, you discover an interesting fact:

**The Rule of Partial Knowledge**: Only equalities can provide _partial_
knowledge.

A preference (B favoring A or C) can only teach us something when it forces an
answer.

Of course, this only applies when Collections are involved, because that's the
only time you get partial knowledge.

## Part V: Conclusion

The above gives us some examples of how to use Similarity and Collections to
infer facts about a universe. It may or may not be clear yet exactly how these
principles could be applied to create more advanced AI systems. That is the
subject of future papers.

## Appendix: Related Work

_This section was originally written by Claude Opus 5.6, based on its own search
of the literature. "We did not find" means just that. It isn't proof that nobody
has done it before._

### Three Entities

The two general rules in Part I are already known, including the fact that they
are complete. Victor, Aguilar and Waraich give an equivalent condition in
Proposition 2.1 of
[Ordinal Characterization of Similarity Judgments](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10593068/).
They also show that checking every group of three is not enough once there are
four Entities.

Inferring new comparisons by chaining together known ones is also established.
See, for example, McFee and Lanckriet's
[Learning Multi-modal Similarity](https://jmlr.org/papers/volume12/mcfee11a/mcfee11a.pdf).

### Four or More Entities

The graph of all individual Similarity questions is the
[Johnson graph](https://mathworld.wolfram.com/JohnsonGraph.html) $J(n,2)$, also
called the line graph of the complete graph $K_n$. Each vertex is a difference
between two Entities. Two vertices are connected by an edge exactly when the
differences share an Entity. For example, the edge between $AB$ and $BC$
represents B's question about A and C.

Darling, Grilliette and Logan use this line graph construction for comparisons
without ties in [Rank-based linkage I](https://arxiv.org/abs/2302.02200), which
builds on [earlier work by Baron and Darling](https://arxiv.org/abs/1908.07645).

Several results in Part II are known or follow quickly from known results:

- **Sorting each Entity's list**: Jamieson and Nowak describe this method in
  [Low-Dimensional Embedding using Adaptively Selected Ordinal Data](https://nowak.ece.wisc.edu/activeMDS.pdf).
- **The $\Theta(n^2 \log n)$ growth of necessary questions**: the upper bound
  comes from that sorting method. The lower bound follows from a count of
  possible orderings by
  [Chatziafratis and Indyk](https://arxiv.org/abs/2312.13490).
- **The Law of Minimum Decisions** follows from the spanning trees of $J(n,2)$.
  When we control the answers, we can choose any spanning tree and answer every
  question on it with an equality. That makes all the differences equal. Fewer
  questions leave disconnected groups of differences whose relative order we can
  change without changing any supplied answer. In the terminology of
  [graphic matroids](https://jeffe.cs.illinois.edu/teaching/algorithms/notes/E-matroids.pdf#page=2),
  the spanning trees are the bases, and the minimum number of decisions is the
  rank, $\binom{n}{2}-1$. The upper bound of $n(n-2)$ in the Full Law follows by
  comparing consecutive alternatives in each Entity's ordering.
- **The worst case of ten questions for four Entities**: we did not find this
  number. Without ties, finding it is a case of the "acyclic orientation game"
  described by [Pikhurko](https://arxiv.org/abs/0904.1229). We could not get the
  1995 paper by Aigner, Triesch and Tuza that Pikhurko's work builds on, which
  may contain it.

We also did not find the count of 3,147 valid combinations, or the limit on how
many other answers one answer can force. Both can be derived with standard
counting methods.

How much can we learn if we know every individual Similarity answer? For
finitely many Entities, those answers generally leave several possible shapes.
Lassas, Laurikainen and Pankka [show](https://arxiv.org/abs/2612.14901) that if
we know which pairs are closest in every triple of points on a complete,
connected Riemannian manifold, we can recover all distances up to scale.

### Collections

The Agreement axiom has the same form as the Combination axiom in Gilboa and
Schmeidler's
[Inductive Inference: An Axiomatic Approach](http://www.dklevine.com/archive/refs4391749000000000544.pdf).
Their axiom combines bodies of evidence rather than Entities. Reverse Agreement
follows directly from an axiom of that form, but we did not find anyone using it
this way to infer Similarity.

Comparing $AB$ with $CD$ through Collections relies on a classical fact: the
line between the midpoints of two sides of a triangle is half as long as the
third side. We did not find anyone using this to turn a comparison of two
disjoint differences into a single Similarity question. However, we could not
check _Foundations of Measurement_ by Krantz, Luce, Suppes and Tversky, which is
a likely place to find it.

### What Appears to Be New

We did not find these results in any earlier work:

- The minimum number of decisions needed to force every individual Similarity
  answer is $n-2$ with arbitrary nesting for $n \geq 3$. With simple
  Collections, we have established a minimum of $n-1$ for $3 \leq n \leq 10$.
  Whether that minimum holds for larger universes remains open.
- With arbitrary nesting and at least $k+2$ Entities, $k$ decisions can force at
  most $\frac{k(k+1)(k+2)}{2}$ individual Similarity answers, and we can achieve
  that maximum. For simple Collections, Part III gives bounds on $F(k)$.
