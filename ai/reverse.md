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

## Part IV: Practical Uses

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

Out of all 3,676 possible training datasets containing up to three prior
answers, that is the only possible training set that produces those conclusions.

This is the result from Multiple Forced Answers About Different Sets of
Entities, applied to a working, albeit deliberately simple, learning system.

### Correcting an AI's Knowledge

Suppose you want an AI to stop reaching a particular conclusion. Removing one
training example might accomplish nothing if there are hundreds of independent
ways to reach that conclusion.

Reverse Inference could identify which combinations of prior judgments must be
changed or removed to make that conclusion no longer inevitable.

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

Note that this system doesn't tell us which ones would be most _correct_ to
correct or delete. We actually had three ways to correct the data:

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
