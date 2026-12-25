# Inference from Similarity

Max Kanat-Alexander

December 2026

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
