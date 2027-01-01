Reverse Inference

Max Kanat-Alexander

January 2027

## What is Reverse Inference?

We have [Inference from Similarity](inference.md). What would be the reverse
operation? Let's look at that:

- **Inference from Similarity**: Given what I know about the Similarity
  relationships between Entities, what other Similarity relationships are
  possible?
- **Reverse Inference**: Knowing what Similarity relationships are possible,
  what can I know about the Similarity relationships between Entities?

Surprisingly, you can do Reverse Inference without even knowing the answers to
the inference.

## Part I: Reverse Inference with Three Entities

We have three Entities: A, B, and C. B has _some_ similarity relationship to A
and C, but instead of knowing exactly what that relationship is, we know one or
more of these facts:

- Which answers are possible.
- Which answers are forbidden.
- How many answers are possible.
- Which combinations of answers are possible.

### The Simplest Example: Forced Answers

The simplest example is that we know $A \mathrel{-} B \mathrel{-} C$ and we know
it was _forced_. (That additional piece of data is the extra thing we need here,
for Reverse Inference: that it was forced.) That means that we know what other
questions could have been asked and what their answers could have been:

- $B \mathrel{-} A \mathrel{-} C$
- $A \mathrel{-} C \mathrel{-} B$

If we only asked questions about these three individual Entities, those are the
questions we _must_ have asked and the answers we _must_ have gotten. By the
[Rule of Forced Equality](inference.md#the-rule-of-forced-equality), the
equalities we were given must have been enough to force B's answer.

### Three Possible Answers

Let's say once again we have three entities and we know only that all three
answers are possible for B's relationship to A and C. What possible answers
could there have been for A and C's relationships to the other three?

Of the nine combinations of A's and C's answers, only two leave all three
answers possible for B:

| A                               | C                               |
| ------------------------------- | ------------------------------- |
| $B \mathrel{-} A \rightarrow C$ | $A \leftarrow C \mathrel{-} B$  |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} C \rightarrow B$ |

### Two Possible Answers

If there are only two possible answers, then we know that:

- At least one relevant question involves a Collection.
- One of the two possible answers must be equality.
- At least one constraining decision must be an equality, by the
  [Rule of Partial Knowledge](inference.md#the-rule-of-partial-knowledge).

We know those facts just by knowing there are only two answers, without even
knowing what the answers are.

Now, let's say we know that only these two specific answers are possible:

- $A \mathrel{-} B \mathrel{-} C$
- $A \leftarrow B \mathrel{-} C$

What do we know about the questions? Well, if we only consider simple
Collections (ones that directly contain exactly two Entities) then
$B \mathrel{-} A \mathrel{-} (A,C)$ must be true.

What about A and C? With just these three Entities and simple Collections, only
three combinations of A's and C's answers are possible:

| A                              | C                               |
| ------------------------------ | ------------------------------- |
| $B \leftarrow A \mathrel{-} C$ | $A \leftarrow C \mathrel{-} B$  |
| $B \leftarrow A \mathrel{-} C$ | $A \mathrel{-} C \mathrel{-} B$ |
| $B \leftarrow A \mathrel{-} C$ | $A \mathrel{-} C \rightarrow B$ |

### Forbidden Similarities

Above we have covered all the possibilities for answers for three Entities. But
what if we only know that one of the answers is _forbidden_? Then what do we
know? This is only interesting for a single answer---knowing that two answers
are forbidden means we know an answer is forced.

There are two ways to know an answer is forbidden: knowing that _exactly one_
answer is forbidden (so there are only two left) or knowing that one answer is
forbidden but not knowing if a second one is or not.

If _exactly one_ is forbidden and it's either $A \mathrel{-} B \rightarrow C$ or
$A \leftarrow B \mathrel{-} C$, then you're in exactly the same situation as Two
Possible Answers, above.

If we know that $A \mathrel{-} B \rightarrow C$ is forbidden but we don't know
anything else, then the following states are possible:

| A                                   | C                               | Possible answers for B                                            |
| ----------------------------------- | ------------------------------- | ----------------------------------------------------------------- |
| $B \mathrel{-} A \mathrel{-} C$     | $A \leftarrow C \mathrel{-} B$  | $A \leftarrow B \mathrel{-} C$                                    |
| $B \leftarrow A \mathrel{-} C$      | $A \leftarrow C \mathrel{-} B$  | $A \leftarrow B \mathrel{-} C$                                    |
| $B \leftarrow A \mathrel{-} C$      | $A \mathrel{-} C \mathrel{-} B$ | $A \leftarrow B \mathrel{-} C$                                    |
| $B \mathrel{-} A \mathrel{-} C$     | $A \mathrel{-} C \mathrel{-} B$ | $A \mathrel{-} B \mathrel{-} C$                                   |
| $B \mathrel{-} A \mathrel{-} (A,C)$ | Not needed                      | $A \leftarrow B \mathrel{-} C$ or $A \mathrel{-} B \mathrel{-} C$ |

That doesn't tell us a _whole_ lot, but it does eliminate some possible
_combinations_ of earlier answers:

|                                 | $A \leftarrow C \mathrel{-} B$ | $A \mathrel{-} C \mathrel{-} B$ | $A \mathrel{-} C \rightarrow B$ |
| ------------------------------- | ------------------------------ | ------------------------------- | ------------------------------- |
| $B \leftarrow A \mathrel{-} C$  | Possible                       | Possible                        | Possible                        |
| $B \mathrel{-} A \mathrel{-} C$ | Possible                       | Possible                        | Forbidden                       |
| $B \mathrel{-} A \rightarrow C$ | Possible                       | Forbidden                       | Forbidden                       |

### Forbidden Equalities

The
[Rule of Unforced Collection Answers](ai/inference.md#the-rule-of-unforced-collection-answers)
means that if $A \mathrel{-} B \mathrel{-} C$ is forbidden, the answer _must be
forced_.

This means that only prior answers that _either_ force
$A \leftarrow B \mathrel{-} C$ or $A \mathrel{-} B \rightarrow C$ are possible:

| A                               | C                               | B (forced by A and C alone)     |
| ------------------------------- | ------------------------------- | ------------------------------- |
| $B \mathrel{-} A \mathrel{-} C$ | $A \leftarrow C \mathrel{-} B$  | $A \leftarrow B \mathrel{-} C$  |
| $B \leftarrow A \mathrel{-} C$  | $A \leftarrow C \mathrel{-} B$  | $A \leftarrow B \mathrel{-} C$  |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} C \mathrel{-} B$ | $A \leftarrow B \mathrel{-} C$  |
| $B \mathrel{-} A \mathrel{-} C$ | $A \mathrel{-} C \rightarrow B$ | $A \mathrel{-} B \rightarrow C$ |
| $B \mathrel{-} A \rightarrow C$ | $A \mathrel{-} C \rightarrow B$ | $A \mathrel{-} B \rightarrow C$ |
| $B \mathrel{-} A \rightarrow C$ | $A \mathrel{-} C \mathrel{-} B$ | $A \mathrel{-} B \rightarrow C$ |

So we know, for example, that the other two relationships _can't_ both be equal.

### Knowing the Number of Forced Answers

There's another interesting thing we can know. What if we don't know _any_ of
the three Similarity answers, but we only know how many answers are forced in
the set of Similarity answers? Without Collections, that gives us:

| Number of forced answers | What we know                       |
| -----------------------: | ---------------------------------- |
|                        0 | Impossible                         |
|                        1 | All three differences are unequal. |
|                        2 | Exactly two differences are equal. |
|                        3 | All three differences are equal.   |

And we can get more specific. If A's and C's answers are forced but B's isn't,
then we know:

$A \mathrel{-} B \mathrel{-} C$

So that's pretty wild. We discovered an actual Similarity relationship without
knowing anything but which answers are forced.
