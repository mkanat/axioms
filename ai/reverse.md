# Reverse Inference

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
[Rule of Unforced Collection Answers](inference.md#the-rule-of-unforced-collection-answers)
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

## Part II: Reverse Inference from Forced Answers on Four or More Entities

The above covers what we can infer about two other Entities if there are only
three Entities in the whole universe. But what if there are more than three?
There's a lot to cover, so let's start off just talking about how this worked
for reverse inference on forced answers.

### A Single Forced Equality

Once again, let's say we know that $A \mathrel{-} B \mathrel{-} C$ is forced,
but now we have four Entities: A, B, C, and D.

With three Entities, we knew exactly which two equalities must have been
present.

With four Entities there are three possible ways that answer could have been
forced:

| First Similarity                | Second Similarity               | Third Similarity                |
| ------------------------------- | ------------------------------- | ------------------------------- |
| $B \mathrel{-} A \mathrel{-} C$ | $A \mathrel{-} C \mathrel{-} B$ | —                               |
| $A \mathrel{-} B \mathrel{-} D$ | $C \mathrel{-} B \mathrel{-} D$ | —                               |
| $B \mathrel{-} A \mathrel{-} D$ | $A \mathrel{-} D \mathrel{-} C$ | $B \mathrel{-} C \mathrel{-} D$ |

With five Entities, there end up being 7 possible ways the answer could have
been forced. As you climb up to more and more Entities, here's how many ways
there are to force a single equality:

| Entities | # of Ways |
| -------: | --------: |
|        3 |         1 |
|        4 |         3 |
|        5 |         7 |
|        6 |        19 |
|        7 |        69 |
|        8 |       331 |
|        9 |     1,963 |
|       10 |    13,707 |

If $n$ represents the number of Entities in the universe then the equation to
generate that table is:

$$
F(n) = n - 3 + \sum_{k=0}^{n-3} \frac{(n-3)!}{(n-3-k)!}
$$

for $n \ge 4$, that reduces to:

$$
F(n) = \left\lfloor e(n-3)! \right\rfloor + n - 3
$$

Thus, the number of ways to force a single equality grows factorially with the
number of Entities.

### Shortcuts vs Full Chains

At this point we need to make a small digression. The above tables and examples
make an assumption about what sort of decisions the Observer might make.

Imagine we knew:

- $B \mathrel{-} A \mathrel{-} D$
- $A \mathrel{-} D \mathrel{-} B$
- $C \mathrel{-} B \mathrel{-} D$

That would _also_ force $A \mathrel{-} B \mathrel{-} C$. The reason it does that
is that it gives us $AB = AD = BD = BC$. However, there's a shortcut. We can
replace both of the first two answers with just $A \mathrel{-} B \mathrel{-} D$,
which would give us $AB = BD = BC$.

The numbers above in A Single Forced Equality (and everywhere else in this
paper, unless stated otherwise) assume we _always_ use the "shortcut" chains
(the most reduced chains). If we didn't, the table would look like:

| Entities |                 # of Ways |
| -------: | ------------------------: |
|        3 |                         1 |
|        4 |                        25 |
|        5 |                     4,387 |
|        6 |                12,864,697 |
|        7 |           751,825,543,237 |
|        8 | 1,001,766,222,247,951,081 |

#### The Full Chain Equation via Differences

We can express an equation for that two ways. The first is if we consider
differences like $AB$, $BC$, etc:

$$
F_{\text{full}}(n) =
\sum_{k=1}^{\binom{n}{2}-2}
\ \sum_{\substack{X_1,\ldots,X_k \in \mathcal{D}_n \\
                  X_0,\ldots,X_{k+1}\ \text{all distinct}}}
\prod_{i=0}^{k} \lvert X_i \cap X_{i+1} \rvert
$$

Here, $\mathcal{D}_n$ is the set of all differences among the $n$ Entities,
$X_0 = AB$, and $X_{k+1} = BC$. We treat each difference as the set of its two
Entities, so $\lvert X_i \cap X_{i+1} \rvert$ counts how many Entities two
consecutive differences have in common.

If that's hard to understand, don't worry about it. The only interesting thing
that it tells us is that if you have any irreducible set of individual
Similarity answers that forces an equality, you can always arrange those answers
into a single continuous sequence of equalities.

For example, suppose we're thinking in differences instead of Similarities, and
we're forcing $AB = BC$ by:

- $CD = BC$
- $AB = AD$
- $AD = CD$

We can rearrange those into:

$AB = AD = CD = BC$

We can always do that with a single chain. More generally, there is never a need
for branching, loops, or multiple independent lines of reasoning to establish a
single equality. A single chain always suffices.

However, this is essentially already established by our
[General Rule of Forcing Particular Answers](inference.md#the-general-rule-of-forcing-particular-answers)
in Inference from Similarity. So in general, this method of reasoning is not
that helpful or useful. We covered it here just to demonstrate that it's not
that useful and explain why we aren't going to use it in the rest of the paper.

#### The Full Chain Equation via Similarities

For the sake of completeness, there is one other way to reason about the Full
Chain: if we consider just Similarity questions (not differences).

Let $Q$ be all individual Similarity equalities except the target equality $T$.
Then:

$$
F_{\text{full}}(n)=
\sum_{S\subseteq Q}
[S\Rightarrow T]
\prod_{s\in S}
[S\setminus\{s\}\not\Rightarrow T]
$$

Where the brackets evaluate to 1 when true and 0 otherwise.

That doesn't provide us any particular mathematical insight. It sort of just
says "the conditions that are necessary and sufficient for inference are to have
what's necessary and sufficient." So once again, sort of useless.

In general, it's more interesting to assume that the prior answers were all
shortcut chains than to try to reason about _every_ possibility, so that's what
the rest of the paper does.

### Shortcut Chains vs Shortest Paths

Note that "shortcut chains" and "shortest path to the answer" are not the same
thing. Remember our table from A Single Forced Equality:

| First Similarity                | Second Similarity               | Third Similarity                |
| ------------------------------- | ------------------------------- | ------------------------------- |
| $B \mathrel{-} A \mathrel{-} C$ | $A \mathrel{-} C \mathrel{-} B$ | —                               |
| $A \mathrel{-} B \mathrel{-} D$ | $C \mathrel{-} B \mathrel{-} D$ | —                               |
| $B \mathrel{-} A \mathrel{-} D$ | $A \mathrel{-} D \mathrel{-} C$ | $B \mathrel{-} C \mathrel{-} D$ |

That third row has no shortcuts available, but it's longer than the first two
rows.

If we look at just shortest _paths_ (meaning the minimum number of answers), we
do get some interesting data. Here's what the count table looks like if we only
consider the shortest paths:

| Entities | # of Shortest Paths |
| -------: | ------------------: |
|        3 |                   1 |
|        4 |                   2 |
|        5 |                   3 |
|        6 |                   4 |
|        7 |                   5 |

As you can see, it's just $n - 2$.

### A Single Forced Similarity

Okay, now back to what we actually care about. What if we have the same
situation as in A Single Forced Equality, but it's
$A \leftarrow B \mathrel{-} C$ that's forced, instead?

With three Entities, there were three possible ways that answer could have been
forced.

With four Entities there are thirteen possible ways that answer could have been
forced:

| First Similarity                | Second Similarity               | Third Similarity                |
| ------------------------------- | ------------------------------- | ------------------------------- |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} C \mathrel{-} B$ | —                               |
| $B \mathrel{-} A \mathrel{-} C$ | $A \leftarrow C \mathrel{-} B$  | —                               |
| $B \leftarrow A \mathrel{-} C$  | $A \leftarrow C \mathrel{-} B$  | —                               |
| $A \leftarrow B \mathrel{-} D$  | $C \mathrel{-} B \mathrel{-} D$ | —                               |
| $A \mathrel{-} B \mathrel{-} D$ | $C \mathrel{-} B \rightarrow D$ | —                               |
| $A \leftarrow B \mathrel{-} D$  | $C \mathrel{-} B \rightarrow D$ | —                               |
| $B \leftarrow A \mathrel{-} D$  | $A \mathrel{-} D \mathrel{-} C$ | $B \mathrel{-} C \mathrel{-} D$ |
| $B \mathrel{-} A \mathrel{-} D$ | $A \leftarrow D \mathrel{-} C$  | $B \mathrel{-} C \mathrel{-} D$ |
| $B \leftarrow A \mathrel{-} D$  | $A \leftarrow D \mathrel{-} C$  | $B \mathrel{-} C \mathrel{-} D$ |
| $B \mathrel{-} A \mathrel{-} D$ | $A \mathrel{-} D \mathrel{-} C$ | $B \mathrel{-} C \rightarrow D$ |
| $B \leftarrow A \mathrel{-} D$  | $A \mathrel{-} D \mathrel{-} C$ | $B \mathrel{-} C \rightarrow D$ |
| $B \mathrel{-} A \mathrel{-} D$ | $A \leftarrow D \mathrel{-} C$  | $B \mathrel{-} C \rightarrow D$ |
| $B \leftarrow A \mathrel{-} D$  | $A \leftarrow D \mathrel{-} C$  | $B \mathrel{-} C \rightarrow D$ |

As you climb up to more and more Entities, here's how many ways there are to
force a single Similarity:

| Entities | # of Ways |
| -------: | --------: |
|        3 |         3 |
|        4 |        13 |
|        5 |        53 |
|        6 |       309 |
|        7 |     2,479 |
|        8 |    25,013 |
|        9 |   301,953 |
|       10 | 4,240,813 |

Those numbers are significantly larger than for forcing a single equality.

If $n$ represents the number of Entities in the universe then the equation to
generate that table is:

$$
S(n) = 3(n-3) + \sum_{k=0}^{n-3} \frac{(n-3)!}{(n-3-k)!} \left(2^{k+2}-1\right)
$$

For $n \ge 3$, that reduces to:

$$
S(n) = \left\lfloor \left(2^{n-1}\sqrt{e} - e\right)(n-3)! \right\rfloor + 3(n-3)
$$

So that also grows factorially, but much faster.

The shortest-path count for a single forced similarity, on the other hand, grows
at $3(n-2)$.

### Multiple Forced Answers

What starts to happen if we have more than one forced answer? If we have two,
there are only three combinations we care about: two equalities, one equality
and one similarity, and two similarities.

However, there's another complication. The two different answers could be about
different sets of Entities or the same set of Entities. In other words, you
could have two answers about A, B, and C, or you could have two answers about A,
B, and D (or any other combination of four Entities). As you have more and more
Entities, your answers could be less and less overlapping, until you have two
completely disjoint answers: one for A, B, C, and another for D, E, F.

#### Two Forced Answers About the Same Entities

To start off with, let's just consider the options for four entities, where we
have two forced answers about the same three Entities.

| First forced answer             | Second forced answer            | Minimum prior answers | Shortcut Chains | Shortest Paths |
| ------------------------------- | ------------------------------- | --------------------: | --------------: | -------------: |
| $B \mathrel{-} A \mathrel{-} C$ | $A \mathrel{-} B \mathrel{-} C$ |                     3 |               4 |              2 |
| $B \mathrel{-} A \mathrel{-} C$ | $A \leftarrow B \mathrel{-} C$  |                     3 |               6 |              1 |
| $B \leftarrow A \mathrel{-} C$  | $A \leftarrow B \mathrel{-} C$  |                     3 |              89 |             12 |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} B \rightarrow C$ |                     4 |              23 |             23 |

As usual, some combinations give us more information than others. The second row
gives us the most information. If we know those two answers were forced, we know
the previous answers for a shortest path _must_ have been:

- $B \mathrel{-} A \mathrel{-} D$
- $C \mathrel{-} A \mathrel{-} D$
- $A \leftarrow C \mathrel{-} B$

The first row is also something we can illustrate in a brief table. The two ways
to achieve those forced answers are:

| First Similarity                | Second Similarity               | Third Similarity                |
| ------------------------------- | ------------------------------- | ------------------------------- |
| $B \mathrel{-} A \mathrel{-} D$ | $C \mathrel{-} A \mathrel{-} D$ | $A \mathrel{-} C \mathrel{-} B$ |
| $A \mathrel{-} B \mathrel{-} D$ | $C \mathrel{-} B \mathrel{-} D$ | $A \mathrel{-} C \mathrel{-} B$ |

#### Maximum Reverse Inference for Forced Answers on Three Entities

The fewer possible sets of minimum prior answers there are, the more information
we have recovered through Reverse Inference.

Considering that, what's the maximum possible reverse inference we can get from
forced answers about just three Entities, in a universe of $n$ Entities? That
is, what's the smallest set of possible prior answers we can determine, given
that we know some answers are forced?

We can't answer more than three questions about three Entities, so that limits
us in a way that we can at least usefully talk about this.

As usual, all of this depends on the mix of what types of answers we have.

Let $m=n-3$ be the number of Entities outside the three we're asking about. Here
are the general equations for what you can know based in how many forced answers
you have.

##### One Forced Answer

| Forced answer                   | Minimum prior answers | Shortcut Chains | Shortest Paths |
| ------------------------------- | --------------------: | --------------: | -------------: |
| $A \mathrel{-} B \mathrel{-} C$ |                     2 |          $F(n)$ |          $m+1$ |
| $A \leftarrow B \mathrel{-} C$  |                     2 |          $S(n)$ |       $3(m+1)$ |

##### Two Forced Answers

Our existing table generalizes quite nicely.

| First forced answer             | Second forced answer            | Minimum prior answers | Shortcut Chains | Shortest Paths |
| ------------------------------- | ------------------------------- | --------------------: | --------------: | -------------: |
| $B \mathrel{-} A \mathrel{-} C$ | $A \mathrel{-} B \mathrel{-} C$ |                     3 |            $4m$ |           $2m$ |
| $B \mathrel{-} A \mathrel{-} C$ | $A \leftarrow B \mathrel{-} C$  |                     3 |       $m+5P(m)$ |            $m$ |
| $B \leftarrow A \mathrel{-} C$  | $A \leftarrow B \mathrel{-} C$  |                     3 |          $U(n)$ |          $12m$ |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} B \rightarrow C$ |                     4 |          $V(n)$ |     $9m^2+14m$ |

Here $P(m) = \displaystyle\sum_{k=1}^{m}\frac{m!}{(m-k)!} = F(n)-m-1$. The sums
for $U(n)$ and $V(n)$ are given below.

If we care only about shortest paths, the second row remains the most
informative regardless of how many Entities there are in the universe, with the
first row close behind. In fact, for the second row, we know that the
shortest-path answers _must_ have been:

- $B \mathrel{-} A \mathrel{-} X$
- $C \mathrel{-} A \mathrel{-} X$
- $A \leftarrow C \mathrel{-} B$

The only thing we don't know is the identity of X.

However, if we only care about Shortcut Chains, the first row grows at the
smallest rate.

##### Three Forced Answers

| Forced answers                   | Minimum prior answers | Shortcut Chains | Shortest Paths |
| -------------------------------- | --------------------: | --------------: | -------------: |
| Three equalities                 |                     4 |       $3m^2+6m$ |      $3m^2+6m$ |
| One equality and two preferences |                     4 | $6m(m+1)+4P(m)$ |     $6m^2+10m$ |
| Three preferences                |                     4 |          $V(n)$ |     $9m^2+14m$ |

Note that "two equalities and one preference" is impossible per the
[General Rule of Equality](inference.md#general-rule-of-equality).

##### Equations for $U(n)$ and $V(n)$

To calculate $V(n)$, let $m=n-3$ and define:

$$
T(d,r) = \sum_{j=0}^{d} \binom{d}{j} 2^j (r+j)!
$$

Then:

$$
\begin{aligned}
V(n) ={}& 9m^2 - 14m + 2 + (8m-6)T(m,0) \\
&+ 4 \sum_{\substack{0 \le r \le s \\ r+s \le m}}
\binom{s}{r} \frac{(-4)^s 8^r m!}{r!(m-s-r)!} T(m-s-r,r)^2
\end{aligned}
$$

We can express $U(n)$ in terms of $V(n)$ and our earlier equations for $S(n)$
and $F(n)$:

$$
U(n) = V(n) + 8S(n) - 2F(n) - 10n + 8
$$

Here's what those equations give us for four through ten Entities:

| Entities |          $U(n)$ |          $V(n)$ |
| -------: | --------------: | --------------: |
|        4 |              89 |              23 |
|        5 |             768 |             400 |
|        6 |           9,561 |           7,179 |
|        7 |         329,432 |         309,800 |
|        8 |      27,047,505 |      26,848,135 |
|        9 |   3,699,133,224 |   3,696,721,608 |
|       10 | 706,747,676,033 | 706,713,777,035 |

What's interesting here is that as the number of Entities increases, the
difference between $U(n)$ and $V(n)$ grows, but it becomes a smaller and smaller
percentage of $V(n)$. With four Entities, $U(n)$ is almost four times $V(n)$.
With ten Entities, $U(n)$ is less than $0.005\%$ larger than $V(n)$.

##### Lessons about Maximum Reverse Inference

A surprising result here is that _two_ forced answers can, in the best case,
provide more information than one.

In the worst case, two answers provide _just as little_ information as the
worst-case three-case answers (and those are the same situation: everything we
know is a preference). That's because the worst-case two preferences already
force the third preference. In other words, knowing that third answer gives us
no additional information about the minimum prior knowledge.

Overall, though, for _most_ of the equations above, we see that as the number of
Entities increases, reconstructing prior knowledge from a fixed number of forced
answers among just three Entities becomes increasingly underdetermined.

It _seems_ like there is some sort of reverse of the Law of Increasing Inference
here: as the universe grows, there are increasingly many possible explanations
for any particular conclusion.

However, so far we have only limited ourselves to providing answers about a
limited set of Entities. What if we allow more knowledge?

### Multiple Forced Answers About Different Sets of Entities

We covered forced answers about the same three Entities, above. But what if our
existing answers are about different sets of Entities? For example, suppose we
know that these two answers were forced:

- $B \mathrel{-} A \mathrel{-} C$
- $A \mathrel{-} D \mathrel{-} B$

Assuming minimum prior knowledge, we know that the original answers must have
been:

- $B \mathrel{-} A \mathrel{-} D$
- $C \mathrel{-} A \mathrel{-} D$
- $A \mathrel{-} B \mathrel{-} D$

There is exactly one minimum reconstruction.

Interestingly, _this_ remains true regardless of how many Entities exist in the
universe.

We can also construct an example with three forced answers about five Entities:

- $B \mathrel{-} A \mathrel{-} C$
- $C \mathrel{-} A \mathrel{-} D$
- $D \mathrel{-} A \mathrel{-} E$

Once again, there is exactly one minimum reconstruction:

- $B \mathrel{-} A \mathrel{-} D$
- $B \mathrel{-} A \mathrel{-} E$
- $C \mathrel{-} A \mathrel{-} E$

Once again, the size of the universe is irrelevant.

#### The Laws of Shortest Paths to Forced Answers

This pattern continues on as you have more Entities---there is always a pattern
of forced answers that uniquely determines a shortest path.

##### Given $n$ Entities, how many forced answers can have exactly one shortest path?

The general rule is:

With $n \geq 4$ Entities, we can have as many as

$$
\frac{n(n-1)(n-3)}{2} + 1
$$

forced individual Similarity answers with exactly one shortest path.

Notice that this is just the number of differences in the universe
($\frac{n(n-1)}{2}$) times $n-3$, plus one.

Every number of forced answers from two up to that maximum is also possible. For
example, with four Entities we can have two, three, four, five, six, or seven
forced answers with exactly one shortest path. Here's how this looks for various
numbers of Entities:

| Entities ($n$) | Largest set of forced answers with exactly one shortest path ($k$) |
| -------------: | -----------------------------------------------------------------: |
|              4 |                                                                  7 |
|              5 |                                                                 21 |
|              7 |                                                                 85 |
|              8 |                                                                141 |
|             13 |                                                                781 |
|             14 |                                                              1,002 |
|            127 |                                                            992,125 |
|            128 |                                                          1,016,001 |

##### What is the smallest universe in which $k$ forced answers can have exactly one shortest path?

Let $N(k)$ be the smallest number of Entities we need for some set of $k \geq 2$
forced answers to have exactly one shortest path.

Let $r = \left\lceil\sqrt[3]{2(k-1)}\right\rceil$. Then

$$
N(k) =
\begin{cases}
r+1 & \text{if } 2(k-1) \leq r(r+1)(r-2) \\
r+2 & \text{otherwise}
\end{cases}
$$

The cube root is a consequence of the ternary nature of Similarity. (You can
feed your favorite AI this paper and its [Lean proofs](lean/Reverse/) if you
want to understand that in depth.)

| Forced answers ($k$) | $r$ | Add | Minimum Entities ($N(k)$) |
| -------------------: | --: | --: | ------------------------: |
|                   10 |   3 |   2 |                         5 |
|                  100 |   6 |   2 |                         8 |
|                1,000 |  13 |   1 |                        14 |
|                1,002 |  13 |   1 |                        14 |
|                1,003 |  13 |   2 |                        15 |
|            1,000,000 | 126 |   2 |                       128 |

So our real problem with "inference power goes to zero as Entities approach
infinity" before was that we were limiting our answers to just three specific
Entities. In order to get sufficient reverse inference power, you must involve
more Entities in the universe.

## Part III: Possible Answers for Four or More Entities

_This Part was written by GPT-6.3 Astra and has not yet been edited._

In Part II we knew the answer and we knew it was forced. What if we know that
the Observer _couldn't_ force an answer?

For example, suppose all three answers are still possible for B's Similarity to
A and C. How much does that tell us about the Observer's other answers?

That depends on whether we know what the other _questions_ were. Let's start off
as we did in Part I and suppose we know that the Observer has the answers to
every other individual Similarity question. For now, there are no Collections
involved. We don't know any of those answers ourselves.

### Three Possible Answers for Four or More Entities

With four Entities, we know that the Observer has eleven other answers. We can
immediately narrow down four of them.

The two combinations of A's and C's answers from
[Three Possible Answers](#three-possible-answers) still apply. Here are the only
possible combinations of two of B's _other_ answers.

| B comparing A and D             | B comparing C and D             |
| ------------------------------- | ------------------------------- |
| $A \leftarrow B \mathrel{-} D$  | $C \leftarrow B \mathrel{-} D$  |
| $A \mathrel{-} B \rightarrow D$ | $C \mathrel{-} B \rightarrow D$ |

In other words, D has to come either before both A and C or after both of them
in B's Ordering. If $BD$ were anywhere between $AB$ and $BC$, including equality
with either, we would know B's answer.

So, for example, if we now find out that $A \leftarrow B \mathrel{-} D$, we
immediately know that $C \leftarrow B \mathrel{-} D$.

What if we have more Entities? For every additional Entity, we get another copy
of that table. With $n$ Entities we have $n-2$ differences we can compare
directly to both $AB$ and $BC$.

- $AC$
- $BX$ for each Entity X other than A, B, and C.

Each one has to be on the same side of $AB$ and $BC$. We can choose which side
independently for each one. For example, put $AB$ and $BC$ together in the
Ordering, and put each of the other differences either above or below them. We
can then separate $AB$ and $BC$ in either direction without changing any other
answer.

So out of the $9^{n-2}$ combinations we could write down for those $2(n-2)$
answers, exactly $2^{n-2}$ are possible.

| Entities | Answers we've narrowed down | Possible combinations |
| -------: | --------------------------: | --------------------: |
|        3 |                           2 |                     2 |
|        4 |                           4 |                     4 |
|        5 |                           6 |                     8 |
|        6 |                           8 |                    16 |
|       10 |                          16 |                   256 |

#### What About the Other Answers?

With four Entities, that still leaves seven answers we haven't talked about. Can
they force B's answer even if all four of the answers above fit our tables?

Yes. For example, suppose the differences are ordered like this.

$$
AC < AB < AD < CD < BC < BD
$$

Both $AC$ and $BD$ pass our test. But we have $AB < AD < CD < BC$, which forces
$A \leftarrow B \mathrel{-} C$.

So the general rule is that there can't be _any_ chain of the Observer's answers
from $AB$ to $BC$ or from $BC$ to $AB$ that goes in just one direction, allowing
equalities along the way. By the
[General Rule of Forcing Particular Answers](inference.md#the-general-rule-of-forcing-particular-answers)
and the
[Rule of Unforced Entity Answers](inference.md#the-rule-of-unforced-entity-answers),
that's also sufficient to leave all three answers possible.

#### How Many Combinations Leave All Three Answers Possible?

With four Entities, there are
[3,147 possible combinations](inference.md#the-math-of-four-entities) of all
twelve individual Similarity answers. Take B's answer out of each combination
and look at what we have left. Sometimes three different combinations now look
identical.

| What the eleven answers tell the Observer | Combinations of eleven answers | Combinations of twelve answers |
| ----------------------------------------- | -----------------------------: | -----------------------------: |
| $A \leftarrow B \mathrel{-} C$ is forced  |                          1,035 |                          1,035 |
| $A \mathrel{-} B \mathrel{-} C$ is forced |                            141 |                            141 |
| $A \mathrel{-} B \rightarrow C$ is forced |                          1,035 |                          1,035 |
| All three answers are possible            |                            312 |                            936 |
| Total                                     |                          2,523 |                          3,147 |

Every time we combine three rows into one, we lose two rows. So we can calculate
the number of combinations that leave all three answers possible just by
counting how many rows we lost and dividing by two.

Let $Q$ be the set of all individual Similarity questions, $q$ the question
about B, and $W(S)$ the number of possible combinations of answers to the
questions in $S$. Then the number we want is

$$
\frac{W(Q)-W(Q\setminus\{q\})}{2}.
$$

| Entities |     All questions |       All but one | All three answers possible for that one |
| -------: | ----------------: | ----------------: | --------------------------------------: |
|        3 |                13 |                 9 |                                       2 |
|        4 |             3,147 |             2,523 |                                     312 |
|        5 |        22,840,883 |        19,438,371 |                               1,701,256 |
|        6 | 6,704,272,281,333 | 5,904,522,729,989 |                         399,874,775,672 |

#### Calculating $W(S)$

Here's one way to do the count without generating every possible Ordering. Draw
a line between two differences for each question in $S$. For example, B's
question about A and C puts a line between $AB$ and $BC$.

Let $D$ be the set of differences in the drawing. Pick any nonempty subset $X$
of $D$ and look at just the lines within $X$. Let $c(X)$ be the number of
connected groups you get, counting an isolated difference as a group of one. Let
$S_X$ be the questions left after removing $X$ and every line touching it.

$$
W(\varnothing)=1,\qquad
W(S)=\sum_{\varnothing\ne X\subseteq D}(-1)^{c(X)+1}W(S_X)
\quad\text{for }S\ne\varnothing.
$$

Why does that work? Imagine that we picked the differences at the bottom of the
Ordering. All the lines within $X$ have to be equalities, and all the lines
going out of $X$ have to go up. That leaves just $S_X$ to decide.

There can be several groups of tied differences that could each go at the
bottom. If there are two, we counted the same answers twice, so we subtract the
case where we picked both. With three we have to add back the case where we
picked all three, and so on. That's the inclusion-exclusion in the equation.

### Knowing the Number of Forced Answers With Four or More Entities

We can now repeat the
[last experiment from Part I](#knowing-the-number-of-forced-answers). Take a
complete set of individual answers. Cover up one answer, see whether the others
force it, and put it back. Do that for every answer.

Here's what we get if we do that for all 3,147 combinations with four Entities.

| Forced | All three possible | Combinations |
| -----: | -----------------: | -----------: |
|      4 |                  8 |           18 |
|      5 |                  7 |            0 |
|      6 |                  6 |          168 |
|      7 |                  5 |          576 |
|      8 |                  4 |        1,116 |
|      9 |                  3 |          624 |
|     10 |                  2 |          276 |
|     11 |                  1 |          312 |
|     12 |                  0 |           57 |

With three Entities, if every answer was forced, we knew that every answer was
an equality. Now there are 57 combinations where every answer is forced. Here's
one of them.

$$
AB=AC=AD < BC=BD=CD
$$

We can recover any missing equality from the other two in its group. We can
recover any missing preference from another preference and the equalities.

But didn't we say in Part II that we could force at most seven answers with four
Entities? Here, when we cover up the second answer, we get to use the first one
again. In Part II we had to cover up all seven at once.

In general, we have $n\binom{n-1}{2}$ individual questions. By the
[Full Law of Minimum Decisions](inference.md#the-full-law-of-minimum-decisions),
we can pick at most $n(n-2)$ answers that force all the others. So at least

$$
n\binom{n-1}{2}-n(n-2)=\frac{n(n-2)(n-3)}{2}
$$

answers must be forced when we test them one at a time. The
[construction that attains the upper bound on necessary decisions](lean/Inference/Sharp.lean)
makes each of those $n(n-2)$ answers individually necessary, so we can actually
get this few forced answers. At the other extreme, making every difference equal
always forces every answer when tested individually.

### Two Possible Answers for Four or More Entities

Now let's allow simple Collections again and drop the assumption that the
Observer knows all the other individual answers. Suppose we know that the
Observer has narrowed B's answer down to exactly these two possibilities.

- $A \mathrel{-} B \mathrel{-} C$
- $A \leftarrow B \mathrel{-} C$

The three facts from [Part I](#two-possible-answers) still hold. There must be a
Collection involved, one of the possible answers must be equality, and at least
one of the decisions constraining the answer must be an equality.

With just three Entities we also knew that $B \mathrel{-} A \mathrel{-} (A,C)$.
With four Entities, do we still know that?

No. Suppose the Observer knows these two answers.

- $A \mathrel{-} D \mathrel{-} B$
- $D \mathrel{-} B \mathrel{-} (B,C)$

Then

$$
AD = BD = \frac{BC}{2}.
$$

By the triangle inequality,

$$
AB \leq AD + BD = BC.
$$

If D is the midpoint of A and B, we get equality. If we move A around D while
keeping $AD$ the same, we can get $AB < BC$. So both answers really are
possible.

In fact, we can start with _any_ triangle with $AB \leq BC$ and put D at
distance $BC/2$ from both A and B. So we can have any of the following six
combinations of A's and C's answers.

| A                               | C                               |
| ------------------------------- | ------------------------------- |
| $B \leftarrow A \mathrel{-} C$  | $A \leftarrow C \mathrel{-} B$  |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} C \mathrel{-} B$ |
| $B \leftarrow A \mathrel{-} C$  | $A \mathrel{-} C \rightarrow B$ |
| $B \mathrel{-} A \mathrel{-} C$ | $A \leftarrow C \mathrel{-} B$  |
| $B \mathrel{-} A \mathrel{-} C$ | $A \mathrel{-} C \mathrel{-} B$ |
| $B \mathrel{-} A \rightarrow C$ | $A \leftarrow C \mathrel{-} B$  |

With three Entities only the first three rows were possible. A single additional
Entity gives us all six. Adding more Entities can't give us any more rows.

#### What's the Shortest Path to Two Possible Answers?

One answer still suffices, namely $B \mathrel{-} A \mathrel{-} (A,C)$.
Interestingly, if we know that the Observer used just one answer, we can still
recover that answer exactly.

By the [Rule of Partial Knowledge](inference.md#the-rule-of-partial-knowledge),
a single answer that leaves exactly two possibilities has to be an equality.

How do we know that an additional Entity couldn't help us do this in one step?
Think of a simple Collection as the midpoint of its two Entities. Suppose the
one answer is that P is equally similar to Q and R, where any of the three can
be an Entity or a simple Collection.

Suppose D occurs in all three with the same weight. Then D cancels out. For
example, comparing $(D,A)$ and $(D,C)$ to $(D,B)$ just compares $AB/2$ and
$BC/2$. That would force an answer.

If D occurs with different weights, we can use D to satisfy the equality while
making $AB > BC$. Here's a way to see that. Give every Entity one extra
coordinate. We can choose the new coordinates of A, B, and C however we like.
Then choose D's coordinate so that in this coordinate alone either

$$
Q=R \quad\text{or}\quad 2P=Q+R.
$$

At least one of those equations has a nonzero coefficient for D. Either way,
we've added the same amount to the squared distances from P to Q and from P to
R. So the original equality still holds. But we can make the extra distance
between A and B as large as we like while giving B and C the same new
coordinate.

That leaves just A, B, and C. From Part I we know that $AB=AC/2$ must hold. To
see which question gives us that result, consider the case where $AB=BC$. Then B
is the midpoint of A and C. Put A, B, and C at $-2$, $0$, and $2$ on a line. The
three simple Collections are at $-1$, $0$, and $1$.

Of the equalities we can write down at those six marks, most either hold
regardless of where B is or force $AB=BC$. The two that leave just one
preference possible are $B \mathrel{-} A \mathrel{-} (A,C)$ and
$B \mathrel{-} C \mathrel{-} (A,C)$. Only the first allows $AB<BC$.

So if we know the Observer used the shortest path, adding Entities changes
nothing. If we allow even _one more prior answer_, every one of the $n-3$
additional Entities can take D's place in our example.

### Multiple Sets of Possible Answers

Suppose we know the possible answers to two questions, and we have no
information about which other questions the Observer has answered. All three
answers are possible for each of these questions.

- How similar is B to A and C?
- How similar is B to A and D?

How many combinations of the two answers are possible? You might think it's
nine. But suppose the Observer knows just $C \leftarrow B \mathrel{-} D$.

| B comparing A and C             | B comparing A and D             |
| ------------------------------- | ------------------------------- |
| $A \leftarrow B \mathrel{-} C$  | $A \leftarrow B \mathrel{-} D$  |
| $A \mathrel{-} B \mathrel{-} C$ | $A \leftarrow B \mathrel{-} D$  |
| $A \mathrel{-} B \rightarrow C$ | $A \leftarrow B \mathrel{-} D$  |
| $A \mathrel{-} B \rightarrow C$ | $A \mathrel{-} B \mathrel{-} D$ |
| $A \mathrel{-} B \rightarrow C$ | $A \mathrel{-} B \rightarrow D$ |

There are only five. Each column contains all three answers, but four of the
nine combinations have disappeared.

Now read the table backwards. What if all we knew was that those were exactly
the five possible combinations? We could recover $C \leftarrow B \mathrel{-} D$.
We can see this directly if the Observer used only individual answers. There is
no chain in either direction between $AB$ and either of the other two
differences. So we can put $AB$ anywhere relative to those two in the Ordering,
as long as we respect their relationship to each other. If we could have
$BD \leq BC$, we could put $AB$ equal to $BC$ and get a row missing from the
table.

#### How Much Can We Recover From the Combinations?

Let's stick to individual answers for a moment. We have $k$ other Entities, and
for each one of them we ask how similar B is to A and that Entity. All three
answers are possible for every question. Suppose the Observer knows the Ordering
of those $k$ Entities by their Similarity to B.

If there are no equalities among those $k$ Entities, we can put A in any of
$k+1$ positions, or tie A with any of the $k$ Entities. So we get $2k+1$
possible combinations. If there are equalities, count each group of equally
similar Entities as one position. With $g$ distinct positions we get $2g+1$
combinations. Without any prior answers, each of the $k$ comparisons can go any
of three ways independently, giving us $3^k$.

| Entities compared with A | All tied | All different | No prior comparisons |
| -----------------------: | -------: | ------------: | -------------------: |
|                        2 |        3 |             5 |                    9 |
|                        3 |        3 |             7 |                   27 |
|                        4 |        3 |             9 |                   81 |
|                        5 |        3 |            11 |                  243 |
|                        8 |        3 |            17 |                6,561 |

We can recover the _entire_ Ordering from the combinations. To find out how
similar B is to C and D, pick any row where $AB=BC$. B's comparison of A and D
in that row gives us B's comparison of C and D. Repeat that for every pair.

So from $k$ questions, every one of which has all three answers possible, we can
recover as many as $\binom{k}{2}$ answers to other questions.

Can we also recover the prior answers the Observer used? If all $k$ positions
are different and the Observer used a shortest path of individual answers, yes.
The $k-1$ comparisons between consecutive positions suffice. We need at least
that many just to connect the $k$ differences, and with that few comparisons
there's no room to go through an outside difference or to skip a consecutive
pair.

If all $k$ are tied, we still need $k-1$ answers. But now any set of equalities
that connects all $k$ differences with $k-1$ comparisons works. For example,
with three tied Entities there are three ways to pick the two prior equalities.

#### Multiple Questions With Two Possible Answers

Let's try the same thing with simple Collections. Suppose the Observer knows
both of these answers.

- $B \mathrel{-} A \mathrel{-} (A,C)$
- $B \mathrel{-} A \mathrel{-} (A,D)$

For each question, B can favor A or give an equality. But can we get both
equalities at once?

No. If $AB=BC$, then $AC=2AB$ puts B exactly halfway between A and C. If $AB=BD$
as well, B would also be halfway between A and D. That would put C and D in
exactly the same place.

| B comparing A and C             | B comparing A and D             |
| ------------------------------- | ------------------------------- |
| $A \leftarrow B \mathrel{-} C$  | $A \leftarrow B \mathrel{-} D$  |
| $A \leftarrow B \mathrel{-} C$  | $A \mathrel{-} B \mathrel{-} D$ |
| $A \mathrel{-} B \mathrel{-} C$ | $A \leftarrow B \mathrel{-} D$  |

In general, for $k$ different Entities X, suppose we know
$B \mathrel{-} A \mathrel{-} (A,X)$ for each X. All the X's are on a circle of
radius $2AB$ around A if we draw this in a plane. Only one place on that circle
gives us equality. We can put any one of the X's there, or leave that place
empty.

So we have just $k+1$ combinations out of the $2^k$ we might have expected.

### Maximum Reverse Inference from Possible Answers

How much does it matter whether we know which answers are possible _together_?

With $k$ questions and $p$ possible answers to each, we need at least $p$
combinations just to see all the answers to the first question. At the other
extreme we could have $p^k$ combinations. We can get both extremes for $p=2$ and
$p=3$.

- For the minimum, $k+2$ Entities suffice. Start with one question about B's
  Similarity to A and C. Give it two or three possible answers. Then add $k-1$
  Entities X and give the Observer $C \mathrel{-} B \mathrel{-} X$ for each one.
  Every comparison with A now has to give the same answer.
- For the maximum, $3k$ Entities suffice. Use a separate group of three Entities
  for each question. Give each group its own copy of the same prior knowledge.
  Every choice in one group can go with every choice in every other group.

Knowing that all three answers are possible for each question separately doesn't
require the Observer to know anything at all. Knowing the possible
_combinations_ of those same answers can tell us exactly which prior answers the
Observer used if they took a shortest path.

## Part IV: Forbidden Answers for Four or More Entities

_This Part was written by GPT-6.3 Astra and has not yet been edited._

Suppose somebody tells us that $A \mathrel{-} B \rightarrow C$ is impossible.

If they also tell us it's the _only_ impossible answer, we're back to
[Two Possible Answers](#two-possible-answers-for-four-or-more-entities). But
what if they don't tell us that? We might have two possible answers, or the
Observer might already know exactly what the answer has to be.

For now, let's allow simple Collections. We want to know which combinations of
individual Similarity answers we can eliminate in either case.

### A Single Forbidden Similarity

We know that $AB \leq BC$. What does that tell us about B's Similarity to D?

|                                 | $C \leftarrow B \mathrel{-} D$ | $C \mathrel{-} B \mathrel{-} D$ | $C \mathrel{-} B \rightarrow D$ |
| ------------------------------- | ------------------------------ | ------------------------------- | ------------------------------- |
| $A \leftarrow B \mathrel{-} D$  | Possible                       | Possible                        | Possible                        |
| $A \mathrel{-} B \mathrel{-} D$ | Forbidden                      | Possible                        | Possible                        |
| $A \mathrel{-} B \rightarrow D$ | Forbidden                      | Forbidden                       | Possible                        |

For example, if $C \mathrel{-} B \rightarrow D$, all three answers for A and D
are possible. But if $A \mathrel{-} B \rightarrow D$, we know
$C \mathrel{-} B \rightarrow D$.

Now suppose we have _two_ additional Entities, D and E. Can we just take the six
possible combinations for D and multiply them by the six for E?

No. Suppose D gives us $AB=BD=BC$. Then E can't give us $AB<BE<BC$. Both
combinations work individually, but we can't have them together.

#### How Many Combinations Are Left?

Once again, take the $n-2$ differences we can compare directly to both $AB$ and
$BC$. For each such difference $X$, these are the possibilities.

| Relationship        | Where $X$ can be in the Ordering                                      | Number of choices |
| ------------------- | --------------------------------------------------------------------- | ----------------: |
| $AB < BC$           | Below both, equal to $AB$, between them, equal to $BC$, or above both |                 5 |
| $AB = BC$           | Below both, equal to both, or above both                              |                 3 |
| Works in both cases | Below both or above both                                              |                 2 |

Within each row we can make the choices independently for every $X$. So we add
the first two counts and subtract the combinations we counted twice.

$$
5^{n-2} + 3^{n-2} - 2^{n-2}
$$

With four Entities, for example, we still have the six combinations from Part I
for A's and C's answers and the six combinations above for B's comparisons
involving D. But together we have only $25+9-4=30$ combinations instead of 36.

### A Single Forbidden Equality

If $A \mathrel{-} B \mathrel{-} C$ is forbidden, a preference must be forced, by
the
[Rule of Unforced Collection Answers](inference.md#the-rule-of-unforced-collection-answers).
We don't know which preference.

In Part I, A's and C's answers had to force that preference by themselves. Now
we could have $AB < BD < BC$ or $BC < BD < AB$ regardless of where $AC$ is in
the Ordering. That gives us two more possibilities for A and C.

|                                 | $A \leftarrow C \mathrel{-} B$ | $A \mathrel{-} C \mathrel{-} B$ | $A \mathrel{-} C \rightarrow B$ |
| ------------------------------- | ------------------------------ | ------------------------------- | ------------------------------- |
| $B \leftarrow A \mathrel{-} C$  | Possible                       | Possible                        | Possible                        |
| $B \mathrel{-} A \mathrel{-} C$ | Possible                       | Forbidden                       | Possible                        |
| $B \mathrel{-} A \rightarrow C$ | Possible                       | Possible                        | Possible                        |

The only combination we can eliminate is the one that would force the forbidden
equality.

What about all $n-2$ differences together? This time we have five choices if
$AB<BC$ and five if $BC<AB$. Once again there are two choices that work either
way. So the number of combinations is

$$
2 \cdot 5^{n-2} - 2^{n-2}.
$$

Even when every one of those differences is above or below both $AB$ and $BC$,
we can still force either preference through $AD$ and $CD$, as we saw in Part
III. That's why this count works starting at four Entities.

| Entities | One preference forbidden | Equality forbidden |
| -------: | -----------------------: | -----------------: |
|        4 |                       30 |                 46 |
|        5 |                      144 |                242 |
|        6 |                      690 |              1,234 |
|       10 |                  396,930 |            780,994 |

These counts cover just the $2(n-2)$ comparisons with the $n-2$ differences. We
can also count _all_ the other answers, as we did in Part III.

#### If We Know the Observer Has All the Other Individual Answers

With only individual answers available to the Observer, forbidding any answer
forces one of the other two. So we can use the same table of 2,523 combinations
we had in Part III.

- If $A \mathrel{-} B \rightarrow C$ is forbidden, we have $1{,}035+141=1{,}176$
  combinations left.
- If equality is forbidden, we have $1{,}035+1{,}035=2{,}070$ combinations left.

For any number of Entities, let $H$ be the number of combinations of all the
other answers. Let $L$ be the number that leave all three answers possible, and
$E$ the number that force equality. We can calculate $E$ by counting all the
complete combinations where $AB=BC$ and subtracting $L$. To count those complete
combinations, merge the two points for $AB$ and $BC$ in the drawing for $W$.
Erase the line between them and count any duplicate lines just once.

The two preferences occur equally often, since we can exchange A and C. So each
preference is forced in $(H-L-E)/2$ combinations.

| What we know                           | Combinations left |
| -------------------------------------- | ----------------: |
| One particular preference is forbidden |       $(H-L+E)/2$ |
| Equality is forbidden                  |           $H-L-E$ |
| Both preferences are forbidden         |               $E$ |

### Multiple Forbidden Answers

What if we know that B can't favor C over A and also can't favor D over C? Then
we have

$$
AB \leq BC \leq BD.
$$

So B can't favor D over A, either. We've discovered a third forbidden answer.

Now suppose we also know that B can't favor A over D. That gives us

$$
AB \leq BC \leq BD \leq AB.
$$

All three answers are forced equalities. We've gone from knowing just one
forbidden answer to each of three questions to knowing the exact answers to all
three.

In general, if we have $k$ differences in a row, each no greater than the next,
and the last no greater than the first, they all have to be equal. For $k$
differences involving B, that gives us $\binom{k}{2}$ equalities from $k$
forbidden preferences.

What if we forbid an equality somewhere along the way? Suppose we know that
$AB \leq BC \leq BD$ and that $AB=BD$ is forbidden. Now we know that $AB<BD$,
but we don't know which step was strict. Either of the two intermediate
equalities is still possible. They just can't both be true.

### Maximum Reverse Inference from Forbidden Answers

Now let's go back to the question we asked in Part II. Can we figure out exactly
which prior answers the Observer used, assuming they used a shortest path?

We'll use the same rules as in Part II. The prior answers are all about
individual Entities. We leave out every question we've been given a forbidden
answer for. We're looking for the fewest prior answers that would rule out
everything we were told was forbidden. We count a set of prior answers once
regardless of the order in which the Observer got them.

#### One Forbidden Answer

If $A \mathrel{-} B \rightarrow C$ is forbidden, the Observer must have forced
either $A \leftarrow B \mathrel{-} C$ or $A \mathrel{-} B \mathrel{-} C$. From
Part II we have $3(n-2)$ shortest paths to the first answer and $n-2$ to the
second. Each path takes two prior answers. No consistent set of prior answers
can force both, so we can just add the counts.

The same reasoning works if equality is forbidden. This time we have two
preferences to choose from.

| Forbidden answer                | Minimum prior answers | Shortcut Chains | Shortest Paths |
| ------------------------------- | --------------------: | --------------: | -------------: |
| $A \mathrel{-} B \rightarrow C$ |                     2 |     $S(n)+F(n)$ |       $4(n-2)$ |
| $A \mathrel{-} B \mathrel{-} C$ |                     2 |         $2S(n)$ |       $6(n-2)$ |

So with four Entities we have either eight or twelve shortest paths. Knowing
which answer is forbidden can never give us just one.

In fact, if all we ever find out is _which equalities_ are forbidden, we can
never recover a unique shortest path. Take any reconstruction and reverse the
entire Ordering. Every preference reverses, every equality stays the same, and
exactly the same equalities are forbidden. We must have used at least one
preference, so we have two different reconstructions of the same size.

#### Forbidden Answers About Disjoint Sets of Entities

Suppose we know that equality is forbidden for B comparing A and C, and also for
E comparing D and F. How much does knowing the second prohibition narrow down
the possible shortest paths to the first?

It doesn't narrow them down at all. We have $6(n-2)$ choices for each, and we
can combine any choice for the first with any choice for the second. For
example, both paths can go through $BE$.

$$
AB < BE < BC \qquad DE > BE > EF
$$

Sharing $BE$ doesn't save us a single prior answer. Each path still takes two
comparisons.

In general, suppose we have $k$ questions about disjoint groups of three
Entities, so $n \geq 3k$. If equality is forbidden for each question, we get

$$
\left(6(n-2)\right)^k
$$

shortest paths. If we know one particular preference is forbidden for each
question, we get $\left(4(n-2)\right)^k$ instead.

Why can we just multiply? There are $2k$ differences at the ends of our
questions. Every one of them must occur in a prior comparison. We can't compare
any two of them directly. Either they have no Entity in common or they're the
very question we're trying to infer. So we need at least $2k$ prior answers.

With exactly $2k$ answers, each of those differences occurs just once, and every
comparison connects one of them to an intermediate difference. So the two ends
of each question have to use the same intermediate difference. Even if two
questions share that intermediate difference, we can put their ends above,
below, or equal to it independently.

#### How Many Forbidden Answers Do We Need for Exactly One Shortest Path?

Three, in the best case, for any universe of four or more Entities. Here we're
counting each forbidden answer separately, so forbidding two answers to the same
question counts as two.

Let's start with four Entities. Suppose we know these answers are forbidden.

- $B \leftarrow A \mathrel{-} C$
- $A \mathrel{-} B \mathrel{-} C$
- $A \mathrel{-} B \rightarrow C$

That gives us $AC \leq AB < BC$. We don't know whether $AC=AB$ or $AC<AB$. But
look at the [table for two forced answers](#two-forced-answers) in Part II.

| What the Observer forced | Minimum prior answers | Shortest paths with four Entities |
| ------------------------ | --------------------: | --------------------------------: |
| $AC=AB<BC$               |                     3 |                                 1 |
| $AC<AB<BC$               |                     4 |                                23 |

If the Observer used the fewest possible answers to rule out those three
possibilities, we know which row we're in. We even know the three answers.

- $B \mathrel{-} A \mathrel{-} D$
- $C \mathrel{-} A \mathrel{-} D$
- $A \leftarrow C \mathrel{-} B$

With five or more Entities, we could substitute some other Entity for D. But now
we can do something even more interesting. We can forbid just _one_ answer to
each of three different questions.

Suppose B can't favor C over A, D over C, or E over D. Then

$$
AB \leq BC \leq BD \leq BE.
$$

We have to connect four differences, so we need at least three prior answers.
With just three, we can't go through any outside difference. And we can't use
any of the three questions we started with. That leaves exactly three questions
we can use.

| Prior question      | Answer                          |
| ------------------- | ------------------------------- |
| B comparing A and D | $A \mathrel{-} B \mathrel{-} D$ |
| B comparing A and E | $A \mathrel{-} B \mathrel{-} E$ |
| B comparing C and E | $C \mathrel{-} B \mathrel{-} E$ |

How do we know the answers have to be equalities? The only path that could
establish $AB \leq BC$ goes through $BE$. For $BD \leq BE$ we have to go through
$AB$. And for $BC \leq BD$ we have to go through both of them, in the opposite
direction.

$$
\begin{aligned}
AB &\leq BE \leq BC \\
BD &\leq AB \leq BE \\
BC &\leq BE \leq AB \leq BD
\end{aligned}
$$

So every step has to work in both directions. All four differences are equal.
Adding any number of Entities can't give us another shortest path.

#### Why Can't We Do It With Two?

If both forbidden answers are about the same question, we have one forced
answer. Even in the best case that gives us $n-2$ shortest paths.

If they're about different questions, draw a line for each prior comparison as
we did in Part III. We have to connect the ends of each of the two questions.
Pick the fewest lines that will do that, leaving out the two questions
themselves. There can't be a loop, since we could remove a line from a loop and
still have both connections.

That gives us two paths. They might overlap, but they can't be identical. And
each has at least two steps. Can we assign answers to those steps in more than
one way?

- **Two forbidden preferences.** Make every step an equality. Then pick a step
  that belongs to only one path. We can change it to a preference in the allowed
  direction and still satisfy both prohibitions.
- **One forbidden equality and one forbidden preference.** Make just one step on
  the first path a preference. If it's on both paths, point it the way the
  second path allows. Make every other step an equality. We have at least two
  choices of which step to use.
- **Two forbidden equalities.** Pick one step on each path and make it a
  preference. If the paths overlap, a single preference on a shared step
  suffices. Make the other steps equalities. Now reverse the Ordering.

We can always draw the two paths in the first place. Each question has at least
two ways to connect its ends in two steps, and leaving out the other question
can block at most one of them.

So two forbidden answers always leave us with more than one shortest path.

#### What's the Most We Can Forbid?

With individual questions, each forced answer rules out exactly two of the three
possibilities. We can reach twice the maximum in Part II by reporting both
forbidden answers for each question in a set with a unique shortest path. We
can't go any higher. The remaining questions have to connect all $\binom{n}{2}$
differences, so we have to leave at least $\binom{n}{2}-1$ questions available
for the prior answers.

$$
2\left(\frac{n(n-1)(n-3)}{2}+1\right) = n(n-1)(n-3)+2
$$

| Entities | Fewest forbidden answers for a unique shortest path | Most |
| -------: | --------------------------------------------------: | ---: |
|        4 |                                                   3 |   14 |
|        5 |                                                   3 |   42 |
|        6 |                                                   3 |   92 |
|       10 |                                                   3 |  632 |

The most surprising thing here is that the minimum stays at three. We can
recover the exact prior questions _and_ their answers in an arbitrarily large
universe even when nobody has told us a single answer that was actually given.

## Part V: Reverse Inference with Collections

_This Part was written by GPT-6.3 Astra and has not yet been edited._

Suppose we know that $A \mathrel{-} B \mathrel{-} C$ was forced. In Part II we
needed at least two prior answers to do that. What if the Observer could also
ask questions about Collections?

Now we can do it with one answer.

$$
(A,D) \mathrel{-} (B,D) \mathrel{-} (C,D)
$$

The
[difference between $(A,D)$ and $(B,D)$](inference.md#comparing-disjoint-differences)
is half of $AB$. The difference between $(B,D)$ and $(C,D)$ is half of $BC$. So
the Observer knows that $AB/2=BC/2$.

There's something odd about trying to work backwards from that. We know
_exactly_ what the Observer learned about A, B, and C. But how would we ever
figure out which Entity D was?

Let's start with $n \geq 4$ Entities and simple Collections, where each
Collection contains exactly two different Entities. As before, we leave out the
individual questions whose answers we're trying to force. We count a question
once, regardless of which alternative we write on the left or which member of a
Collection we write first.

### How Many Questions Give Us Exactly the Same Information?

We didn't even need D. Here are six different questions that we can ask with
just A, B, and C. In each row the first alternative is at a distance of $AB/2$
from the Entity or Collection in the middle, and the second is at a distance of
$BC/2$.

| First alternative | Who's comparing them? | Second alternative |
| ----------------- | --------------------- | ------------------ |
| $(A,B)$           | B                     | $(B,C)$            |
| A                 | $(A,B)$               | $(A,C)$            |
| B                 | $(A,B)$               | $(A,C)$            |
| $(B,C)$           | $(A,C)$               | $(A,B)$            |
| $(A,C)$           | $(B,C)$               | B                  |
| $(A,C)$           | $(B,C)$               | C                  |

For each of the other $n-3$ Entities we get one more question, the one at the
beginning of this Part. Altogether that gives us

$$
6+(n-3)=n+3
$$

other ways to ask the original question. This works for all three answers.

So what happened to our examples in Part II where we could recover the exact
prior answers, even in an arbitrarily large universe?

Suppose one of the prior answers in a shortest path is an individual Similarity
answer. We can replace it with any of the $n+3$ corresponding Collection answers
and force exactly the same conclusions. None of those answers could already be
in the shortest path. If it were, we could have left out the individual answer
entirely.

So **if even one answer in a shortest path is an individual Similarity answer,
that shortest path can't be unique** when we allow simple Collections in the
prior questions and the forced answers are about individual Entities.

In fact, if there are $k$ individual answers in that shortest path, we have at
least $(n+4)^k$ shortest paths. For each answer we can keep it or use any of the
$n+3$ replacements.

### A Single Forced Equality or Preference

What if we want to know what the Observer learned, and we don't care which of
those equivalent questions they asked?

For a single forced equality, if the Observer used just one prior answer, we're
done. The $n+3$ answers above are the only possibilities. They all tell us
exactly the same thing.

For a preference, something different happens. Suppose
$A \leftarrow B \mathrel{-} C$ is forced. The Observer could have learned
$AB/2 < BC/2$. But they could also have learned

$$
A \mathrel{-} B \mathrel{-} (B,C).
$$

That tells us $AB=BC/2$. We can recover the preference from the prior equality,
but we can't recover the equality from the preference.

How many other ways can we do this with one answer?

| Forced answer                   | Shortest paths with individuals alone | Shortest paths allowing simple Collections |
| ------------------------------- | ------------------------------------: | -----------------------------------------: |
| $A \mathrel{-} B \mathrel{-} C$ |                                 $n-2$ |                                      $n+3$ |
| $A \leftarrow B \mathrel{-} C$  |                              $3(n-2)$ |                                     $n+20$ |

The paths in the first column of counts take two answers. The ones in the second
take only one.

#### Where Do the Extra 17 Answers Come From?

Let's write $x=AB^2$, $y=BC^2$, and $z=AC^2$. We want to force $x<y$. Here are
all the ways a single answer can do that in addition to the $n+3$ ways of just
comparing $x$ to $y$.

| What we compare | Questions | Prior answers that force $x<y$ |
| --------------- | --------: | -----------------------------: |
| $4x$ to $z$     |         1 |                              1 |
| $4x$ to $y$     |         1 |                              2 |
| $2x+z$ to $2y$  |         1 |                              2 |
| $x+z$ to $y$    |         2 |                              4 |
| $2x+z$ to $y$   |         2 |                              4 |
| $x+2z$ to $y$   |         2 |                              4 |
| Total           |         9 |                             17 |

In the first row, we need $4x<z$. That's $B \leftarrow A \mathrel{-} (A,C)$. We
already saw in [Inference from Similarity](inference.md#inferring-preferences)
that this forces $A \leftarrow B \mathrel{-} C$. Equality in that row leaves two
possible answers, as we saw in Part III.

In every other row, making the left side less than or equal to the right side
forces $x<y$. For example, in the second row we could have either $AB<BC/2$ or
$AB=BC/2$.

How do we end up asking about sums of squares? Take the question where B
compares A and $(A,C)$. The squared distance from B to the midpoint of A and C
is

$$
\frac{2x+2y-z}{4}.
$$

So comparing $x$ to that squared distance is the same as comparing $2x+z$ to
$2y$. That's the third row.

Here are the actual questions for all six rows. Each question compares the
alternative on the left to the alternative on the right from the point of view
of the participant in the middle.

| Comparison     | First alternative | Who's comparing them? | Second alternative |
| -------------- | ----------------- | --------------------- | ------------------ |
| $4x$ to $z$    | B                 | A                     | $(A,C)$            |
| $4x$ to $y$    | A                 | B                     | $(B,C)$            |
| $2x+z$ to $2y$ | A                 | B                     | $(A,C)$            |
| $x+z$ to $y$   | A                 | $(B,C)$               | B                  |
| $x+z$ to $y$   | A                 | $(B,C)$               | C                  |
| $2x+z$ to $y$  | $(B,C)$           | A                     | $(A,C)$            |
| $2x+z$ to $y$  | A                 | $(B,C)$               | $(A,B)$            |
| $x+2z$ to $y$  | $(B,C)$           | A                     | $(A,B)$            |
| $x+2z$ to $y$  | A                 | $(B,C)$               | $(A,C)$            |

So how many different things could the Observer have learned? Each of the last
three pairs of questions tells us the same thing either way. That leaves one
preference in the first row of the table of 17, and a preference or an equality
in each of the other five rows. Counting $x<y$ itself, we have just
$1+1+2(5)=12$ possibilities, however many Entities there are.

What if we leave out every question that just restates the original question?
For a preference we still have 17 shortest paths, each taking one answer. For an
equality we're back to needing two answers. We can still use the other two
equalities from Part I.

#### How Do We Know We Got All of Them?

First, what if some other Entity D is involved? We can use the
[extra coordinate from Part III](#whats-the-shortest-path-to-two-possible-answers).
If D occurs with different weights in the three participants, we can add the
same amount to both squared distances in the prior question while making either
$AB$ or $BC$ as large as we like. This preserves a prior preference just as well
as it preserves a prior equality.

So D has to occur with the same weight in all three participants. With simple
Collections that leaves just $(A,D)$, $(B,D)$, and $(C,D)$, with $(B,D)$ doing
the comparison. Any other choice of who does the comparison would answer a
different individual question.

Now we only have six participants left to check.

$$
A,\quad B,\quad C,\quad (A,B),\quad (A,C),\quad (B,C)
$$

We can choose any one of the six to compare two of the other five. That gives us
$6\binom{5}{2}=60$ questions. Nine involve only two different Entities, like A
comparing B and $(A,B)$, so we leave those out. That leaves 51 questions with
three answers each.

Here's a small finite check you can do to verify the tables. Try every
combination of integers from 1 through 9 for $x$, $y$, and $z$ that satisfies

$$
(x+y-z)^2 \leq 4xy.
$$

That's just the triangle inequality for the three lengths, including triangles
that lie on a line. For each of the 51 questions, keep track of which of B's
answers occur with each answer to that question.

| What we saw for B                    | Prior answers |
| ------------------------------------ | ------------: |
| All three possibilities              |            96 |
| Equality and one preference          |             2 |
| Just equality                        |             7 |
| Just $A \leftarrow B \mathrel{-} C$  |            24 |
| Just $A \mathrel{-} B \rightarrow C$ |            24 |
| Total                                |           153 |

Why is it enough to try such small numbers? All we need from the examples is to
_eliminate_ candidates. For example, for 129 of the 153 answers we found an
actual triangle where the answer holds but $AB<BC$ doesn't. The other 24 are the
original preference itself, the six equivalent answers, and the 17 we just
showed always work. For equality, 146 answers have a counterexample, leaving
just the original equality and its six equivalents. The same triangles also
distinguish all 12 possibilities for what the Observer learned in the case of a
preference.

### Two Forced Answers with Simple Collections

Let's go back to two preferences about the same three Entities. In Part II the
best we could do was three prior answers. Now we can sometimes do it with just
one.

Suppose we know that both of these answers were forced.

- $B \leftarrow A \mathrel{-} C$
- $A \leftarrow B \mathrel{-} C$

In other words, $AB$ is the smallest of the three differences. Of all the
one-answer paths to the second preference, just two force the first one too.

| Prior answer                       | What it tells us |
| ---------------------------------- | ---------------- |
| $B \leftarrow A \mathrel{-} (A,C)$ | $AB < AC/2$      |
| $A \leftarrow B \mathrel{-} (B,C)$ | $AB < BC/2$      |

For example, if $AB < AC/2$, then $BC \geq AC-AB > AB$. The second row works the
same way with A and B exchanged.

These really are two different possibilities. Suppose $AB=2$, $AC=5$, and
$BC=4$. The first answer is true and the second one isn't.

What if instead we know that $BC$ is the largest difference? Now we have
_twelve_ one-answer paths. The last three rows of the table of 17 each force
both $x<y$ and $z<y$. We can eliminate the other candidates in both examples by
the same triangle check.

| What the two answers tell us    | Minimum prior answers |     Shortest paths |
| ------------------------------- | --------------------: | -----------------: |
| $AB$ is the smallest difference |                     1 |                  2 |
| $BC$ is the largest difference  |                     1 |                 12 |
| $AB<AC<BC$                      |                     2 | At least $(n+3)^2$ |
| One equality and one preference |                     2 | At least $(n+3)^2$ |
| Two equalities                  |                     2 | At least $(n+3)^2$ |

The other cases take two answers. A single answer forcing an equality would just
tell us that equality, and knowing it doesn't settle either of the other two
questions. A single answer forcing $AB<AC<BC$ would have to force all three
preferences. None of our one-answer paths do that.

What if the two forced answers are about different sets of three Entities? Now
one prior answer can't do it either. We saw that any Entity outside the first
three would have to cancel out of the prior comparison, leaving us with no
information about that Entity.

Two prior answers always suffice. We can ask one equivalent Collection question
for each of the two individual questions. That gives us at least $(n+3)^2$
shortest paths whenever the minimum is two.

### Which Entities Were in the Collection?

Suppose we know the Observer got one answer of this form, where X is an unknown
simple Collection.

$$
A \leftarrow B \mathrel{-} X
$$

All we know about the result is that it forced $A \leftarrow B \mathrel{-} C$.
What can we recover about X?

No outside Entity can occur in X, since it would occur only on one side of the
comparison. Consider the three pairs we can form from A, B, and C.

| X       | Could this have been the Collection?                                                    |
| ------- | --------------------------------------------------------------------------------------- |
| $(A,B)$ | No. This only involves two Entities, and B would be closer to $(A,B)$ than to A anyway. |
| $(A,C)$ | Yes. This is the comparison of $2x+z$ to $2y$.                                          |
| $(B,C)$ | Yes. This is the comparison of $4x$ to $y$.                                             |

So we already know one member of the Collection. It has to contain C.

What if we now learn that the same answer also forced
$B \leftarrow A \mathrel{-} C$? Of the two ways to force both preferences, only
one has B doing the comparison. We've recovered the entire Collection.

$$
X=(B,C)
$$

We could also have the opposite problem. Suppose we know the Observer compared
$(A,D)$ and $(C,D)$ to $(B,D)$, but we don't know who D was. Even if we know
_every_ individual answer that follows from this comparison, all $n-3$ choices
of D still work. D disappears from the calculation.

### Can We Tell That a Collection Was Used?

Sometimes we can tell just from the number of prior answers. For example,
suppose we know the Observer used exactly one answer to force a different
individual answer. We know immediately that a Collection was involved. With only
individual answers, we would have needed at least two.

More generally, if we know which answers were forced, we can work out the
minimum number of individual answers required to force them, as in Part II. If
the Observer used fewer, at least one question must have involved a Collection.

We can even do this without knowing _how many_ prior answers there were if we
know that exactly two answers remain possible. That's the
[Rule of Unforced Entity Answers](inference.md#the-rule-of-unforced-entity-answers)
working backwards.

On the other hand, if all we know is a set of forced individual answers that
could have been forced by individual questions alone, we'll never know from
those conclusions alone whether the Observer used Collections. We can replace
every one of those prior questions with an equivalent Collection question.

### Can There Be Exactly One Shortest Path?

With one or two forced individual answers, we've just seen that we always have
several shortest paths. But look what happens if we find out that the Observer
_couldn't_ force an answer. Suppose the Observer used the fewest prior answers
that would give us the reported result.

| What we find out                          | Shortest paths with simple Collections |
| ----------------------------------------- | -------------------------------------: |
| $A \leftarrow B \mathrel{-} C$ is forced  |                                 $n+20$ |
| $A \mathrel{-} B \mathrel{-} C$ is forced |                                  $n+3$ |
| Exactly those two answers are possible    |                                      1 |

In the last row, [Part III](#whats-the-shortest-path-to-two-possible-answers)
tells us exactly what the Observer knew.

$$
B \mathrel{-} A \mathrel{-} (A,C)
$$

But what if we're only told that $A \mathrel{-} B \rightarrow C$ is forbidden?
Now any of those three rows would work. Each takes one prior answer and the
three lists are disjoint. So we have

$$
(n+20)+(n+3)+1=2n+24
$$

shortest paths. With four Entities that's 32. Finding out that _neither_ of the
other two answers is forced eliminates 31 of them.

If equality is forbidden instead, one of the two preferences has to be forced.
That gives us $2(n+20)$ shortest paths.

### What About Nested Collections?

If we can put Collections inside other Collections, we can do the same thing we
did at the beginning of this Part to _any_ prior answer.

For example, start with our one remaining answer from the last section. Pair
each participant with D.

$$
(B,D) \mathrel{-} (A,D) \mathrel{-} ((A,C),D)
$$

We still know exactly the same thing. And we can do it again, halving both
distances every time. We can make this substitution for any one of the prior
answers without changing the number of answers or what they force.

So with arbitrary nesting, even in a universe of just four Entities, every
nonempty shortest path to individual answers has infinitely many versions. We
can sometimes recover exactly what the Observer learned while having infinitely
many possibilities for which questions they asked.

## Part VI: Practical Uses

Does this whole system have any practical use? When would we actually be faced
with a situation where we know the possible answers but not the questions that
got us there?

### Designing AI Evaluations

Suppose you're training an AI to judge the similarity of source code. You have
three functions:

- A recursive implementation of factorial.
- An iterative implementation of factorial.
- An iterative implementation of Fibonacci.

You withhold the question of whether the two factorial implementations are more
similar to each other than the iterative implementations are, and the AI gets
the answer right

Did it learn to recognize the purpose of the code, or could it have deduced the
answer entirely from other judgments in its training data?

Reverse Inference lets you work backward from the correct answer and enumerate
the combinations of training examples that would have forced it.

You could then use that information to design an evaluation set whose answers
cannot be logically deduced from the training set using the rules of Similarity.

### Reconstructing Unknown Training Data

Suppose we train a simple AI to recognize spelling similarity among four words:
cat, bat, car, and hat. It learns exclusively from individual Similarity
judgments.

We hide its training data. All we know is that it was trained on three examples
and that it inferred these two conclusions:

- cat is equally similar to bat and car.
- hat is equally similar to cat and bat.

Using Reverse Inference, we can reconstruct its entire training dataset:

- cat is equally similar to bat and hat.
- cat is equally similar to car and hat.
- bat is equally similar to cat and hat.

Out of all 3,620 consistent training datasets containing up to three prior
answers, that is the only possible training set that produces those conclusions.

This is the result from Multiple Forced Answers About Different Sets of
Entities, applied to a working, albeit deliberately simple, learning system.

### Correcting an AI's Knowledge

Suppose you want an AI to stop reaching a particular conclusion. Removing one
training example might accomplish nothing if there are hundreds of independent
ways to reach that conclusion.

Reverse Inference could identify which combinations of prior judgments must be
changed or removed to make that conclusion no longer inevitable. Here we'll ask
for something stronger: we want the corrected data to _force_ the correct
conclusion.

For example, suppose our spelling Similarity system from above incorrectly
concludes that cat is more similar to bat than to car. We intended it to judge
similarity by the number of differing letters, so those should be equally
similar.

Reverse Inference identifies two independent chains in its training data that
produce the incorrect conclusion:

| # | Training example                       | Actually correct? |
| - | -------------------------------------- | ----------------- |
| 1 | cat is equally similar to bat and hat  | Yes               |
| 2 | cat is more similar to hat than to car | No                |
| 3 | bat is more similar to cat than to car | Yes               |
| 4 | car is equally similar to cat and bat  | No                |

Examples 1 and 2 force the incorrect conclusion. Independently, examples 3 and 4
force the same incorrect conclusion.

We tested what happens when we correct the training data:

| Correction      | Result                    |
| --------------- | ------------------------- |
| Neither         | Incorrect conclusion      |
| Example 4 alone | Same incorrect conclusion |
| Example 2 alone | Contradictory knowledge   |
| Both            | Correct conclusion        |

No single training example can be changed to produce the correct conclusion
consistently. We must analyze reverse inference to know what _set_ of items to
correct.

What's particularly useful here is that we can identify the minimum number of
training examples that must change without knowing which examples are actually
wrong.

#### Necessary Changes Are Not Correct Changes

Note that this system doesn't tell us which ones would be most _correct_ to fix
or delete. We actually had three ways to change two answers so that the data
forces the correct conclusion:

- Change 1 and 3.
- Change 2 and 3.
- Change 2 and 4.

Only one of those would have made _logical_ sense (change 2 and 4) but any of
them would have produced the _outcome_ we desired.

However, what if we also knew that 2 and 4 were illogical? Like what if we had a
_set_ of illogical answers and we wanted to root out the common training data
that was producing them? If we had identified enough correct and incorrect
decisions made by the model, we could work backward to more and more
specifically identify the exact training data that was causing the logical
and/or illogical conclusions.

In our above example, if we just knew confidently that row 3 was _correct_, that
actually would have fully narrowed down our necessary change to just "change 2
and 4." There would have been no other options left.

## Appendix: Related Work

_This section was originally written by Claude Opus 5.6, based on its own search
of the literature. "We did not find" means just that. It isn't proof that nobody
has done it before._

### The General Idea

Working backward from a conclusion to the smallest sets of facts that would
force it is a well-established problem with many names. Our tables of ways to
force an answer are all examples of it.

- In description logic it's called
  [axiom pinpointing](https://arxiv.org/abs/2003.08298), and each minimal set is
  a "justification."
- In artificial intelligence, de Kleer's
  [assumption-based truth maintenance system](https://dekleer.org/Publications/An%20Assumption-Based%20TMS.pdf)
  labels each conclusion with the minimal sets of assumptions that support it.
- In databases, Buneman, Khanna and Tan call them
  [minimal witnesses](https://homepages.inf.ed.ac.uk/opb/papers/ICDT2001.pdf).

The closest version we found in subject matter is by
[Kadziński, Corrente, Greco and Słowiński](https://doi.org/10.1007/s00291-014-0361-z).
They find the minimal sets of a person's pairwise comparisons that force a
particular preference.

In all of those, we already have the facts and want to know which ones mattered.
Here we don't have the facts. We ask what they could have been, across every
possible set of prior answers, and when there is only one possibility. We did
not find anyone asking that about Similarity judgments.

The name "reverse inference" is also used in neuroscience for something
unrelated:
[inferring a mental process](https://brainmapping.org/NITP/PNA/Readings/Poldrack2006.pdf)
from which part of the brain is active.

### Inferring Answers from What Is Forced

In Part I we discovered an actual Similarity relationship just by knowing which
answers were forced. The same effect is known in database privacy. Kenthapadi,
Mishra and Nissim show that
[refusing to answer a question](http://theory.stanford.edu/~nmishra/Papers/denialsLeakInformation.pdf)
because the answer would reveal too much can itself reveal the answer. We did
not find our tables for Similarity.

### Chains and Counting Them

As in [Inference from Similarity](inference.md#four-or-more-entities), we can
treat each difference as a point in the
[Johnson graph](https://mathworld.wolfram.com/JohnsonGraph.html) $J(n,2)$ and
each individual Similarity question as an edge. Most of our results about a
single forced answer are then known facts about paths in a graph.

- **A single chain always suffices**: this is standard. In axiom pinpointing,
  the justifications for a conclusion that comes from a chain are the
  [simple paths](https://arxiv.org/abs/2003.08298). Those are our full chains.
- **Shortcut chains** are paths with no chords other than the question we're
  asking about. Bryant and Velev use the same restriction when
  [reasoning about equalities](https://arxiv.org/abs/cs/0008001). Note that most
  of the work above counts every full chain as minimal, so our "shortcut chains"
  are a stricter idea than the usual "minimal explanation."
- **$F(n)$** is the [number of paths](https://oeis.org/A000522) between two
  points of a complete graph, plus $n-3$. The formula with $e$ is also known.
  The closest published count we found is the number of
  [chordless cycles in $J(n,2)$](https://oeis.org/A297670).
- **$S(n)$** is similarly a combination of two [known](https://oeis.org/A000522)
  [sequences](https://oeis.org/A010844) and a multiple of $n-3$.
- **The $n-2$ shortest paths** are the common neighbors of two adjacent points
  in the [Johnson graph](https://aeb.win.tue.nl/graphs/Johnson.html).

We did not find anyone using those numbers to count the ways to force an answer.
We also did not find $U(n)$ or $V(n)$, or the sequence of full chain counts.

### Forcing Many Answers at Once

The maximum number of answers we can force at once, $\frac{n(n-1)(n-3)}{2}+1$,
is the [circuit rank](https://mathworld.wolfram.com/CircuitRank.html) of
$J(n,2)$. It's an example of
[matroid duality](https://jeffe.cs.illinois.edu/teaching/algorithms/notes/E-matroids.pdf#page=2).
The smallest sets of questions that determine everything are the spanning trees,
so the largest sets we can skip are whatever the spanning trees leave out. It
also follows quickly that we can have exactly one shortest path at that maximum.
$N(k)$ is the same formula solved for $n$.

What we did not find is the rest of the law: that _every_ number of forced
answers from two up to that maximum can have exactly one shortest path. There
are similar questions about other objects:

- Gima and others study which choices must be ruled out to leave a
  [unique minimum spanning tree or shortest path](https://arxiv.org/abs/2509.24309).
- Hellmuth and Seemann show that minimal sets of
  [three-way relationships in evolutionary trees](https://arxiv.org/abs/1707.01667)
  form a matroid.
- Li, Long, Liu, Duckham and Both show when a set of
  [spatial relationships](https://arxiv.org/abs/1403.0613) has a unique version
  with nothing redundant.

In the last two, the minimal set is chosen from relationships we already have.
In ours, the forced answers themselves can't be used.

### Possible and Forbidden Answers

Reasoning about which of "less," "equal," and "greater" remain possible is the
subject of the **point algebra**, introduced by
[Vilain and Kautz](https://cdn.aaai.org/AAAI/1986/AAAI86-063.pdf) for reasoning
about time. Our tables of possible and forbidden combinations for individual
answers are its rules read backward. The results in
[Multiple Forbidden Answers](#multiple-forbidden-answers) are direct
applications of it. Van Beek and Cohen work out
[when simple chaining finds every possible answer](https://cs.uwaterloo.ca/~vanbeek/Publications/ci90.pdf)
and when it doesn't.

It's also well known that answers can be possible separately but not together.
See, for example, Gottlob on
[minimal constraint networks](https://arxiv.org/abs/1103.1604).

Recovering the Ordering from the possible combinations is closely related to the
classical fact that a partial ordering is
[exactly what all of its possible complete orderings agree on](https://arxiv.org/abs/2505.04013).
When there are no ties, using the comparisons between consecutive positions to
pin down an Ordering is also known. Goldman, Rivest and Schapire
[describe it](https://people.csail.mit.edu/rivest/pubs/GRS93.pdf) as the way a
teacher would specify an ordering to a student.

We did not find these results:

- Three forbidden answers can be enough for exactly one shortest path in any
  universe of four or more Entities, and two never are.
- The maximum of $n(n-1)(n-3)+2$ forbidden answers with exactly one shortest
  path, although it's just twice the maximum for forced answers.
- The formulas for how many combinations are left, such as
  $5^{n-2}+3^{n-2}-2^{n-2}$. They take only elementary counting.

### Counting All the Combinations

$W(S)$ counts the faces of a well-studied geometric object called a
[graphical zonotope](https://arxiv.org/abs/1604.06931), and Grujić gives a
general formula for it. Our way of calculating it follows from work by
[Humpert and Martin](https://arxiv.org/abs/1012.4786), though we did not find it
written in this form. Our method of covering up one answer and comparing the
counts is a version with ties of a
[known argument](https://arxiv.org/abs/1412.3685) about reversing one edge of a
graph.

[Counting how many answers are forced](#knowing-the-number-of-forced-answers-with-four-or-more-entities)
when we cover them up one at a time has also been studied when there are no
ties. Graph theorists call a forced answer a "dependent arc." Lai and Lih
[note](https://arxiv.org/abs/1202.5718) that the graph we get from four Entities
always has 4, 6, or 7 of them. So the surprising zero in our table for five
forced answers was already known, except for the combinations with equalities.
We did not find the full table, or the specific counts for four to six Entities.

### Collections

We did not find anyone else using comparisons with a Collection to narrow an
answer down to two possibilities, or working backward from those two
possibilities to the comparison. That includes the result that exactly one
single answer could have done it, and the $k+1$ combinations for $k$ such
questions. The geometry behind them is elementary.

### Practical Uses

The methods in Part VI are mostly known. What we did not find is anyone applying
them to Similarity judgments.

- **Designing AI evaluations**: Elazar and others
  [remove test questions](https://aclanthology.org/P19-1388.pdf) about the sizes
  of objects when a chain of training examples already implies the answer.
  Subramanian and Chakrabarti [do the same](https://arxiv.org/abs/1805.04690)
  for "is a kind of" relationships. Forward inference is enough to find those
  questions. Reverse Inference adds the list of training examples responsible.
- **Reconstructing training data**: this has been done by other means, such as
  from the [parameters of a neural network](https://arxiv.org/abs/2206.07758) or
  from
  [noisy answers about a database](https://crypto.stanford.edu/seclab/sem-03-04/psd.pdf).
  We did not find anyone recovering a complete set of training data purely from
  which conclusions it forces.
- **Correcting an AI's knowledge**: finding every chain that leads to a bad
  conclusion, and then the smallest set of facts that breaks all of them, is
  Reiter's
  [theory of diagnosis](https://cse.sc.edu/~mgv/csce580f11/gradPres/reiter-diagnosis.pdf)
  from 1987. Wu and others apply the same idea to
  [making language models forget facts](https://arxiv.org/abs/2410.15153). If we
  only want to delete answers, we don't even need to list the chains, because
  the smallest number of deletions is a
  [minimum cut](https://arxiv.org/abs/2607.16443). Using an answer we know is
  correct to eliminate possible corrections is also an
  [established technique](https://arxiv.org/abs/1605.05950). We change answers
  instead of deleting them. Yang, Xu and Yu ask a similar question about the
  [fewest training labels to change](https://arxiv.org/abs/2305.12809), and
  answer it approximately.

### What Appears to Be New

We did not find these results in any earlier work:

- The equations for $U(n)$ and $V(n)$.
- Every number of forced answers from two up to the maximum can have exactly one
  shortest path.
- Three is the smallest number of forbidden answers that can have exactly one
  shortest path, no matter how many Entities there are.
- Which single Collection answer leaves exactly two possibilities, and how those
  possibilities combine across several questions.

More broadly, we did not find anyone treating the reverse direction as a subject
of its own for Similarity: starting with only what is forced, possible, or
forbidden, and asking how much of the original knowledge we can recover.

We could not get some older sources that might contain parts of this, including
Zaslavsky's _Facing Up to Arrangements_ for the counts and the original paper by
Aho, Garey and Ullman on transitive reduction for the unique shortest paths.
