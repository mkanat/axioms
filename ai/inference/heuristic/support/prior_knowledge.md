# When does prior knowledge make adaptivity useful?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Suppose we already know some Similarity answers. We have three questions left.
Can we guarantee that asking two of them will settle the third?

It depends on how the three questions are related. Even when we know exactly
which questions are open, **being able to infer an answer sometimes** and
**being able to count on saving a question** are different things.

## Two examples with four Entities

Use the same two known equalities in both examples. They leave four groups of
differences.

$$
X = AB = AC, \qquad Y = BC = BD, \qquad Z = AD, \qquad W = CD.
$$

We can compare any two groups by choosing differences that share an Entity. For
instance, we can compare $X$ with $W$ by comparing $AC$ with $CD$.

**Suppose we also know $X < Y < Z$.** Where does $W$ belong? If we have to ask
all our questions at once, we need to compare $W$ to all three groups. If we can
ask one question first, compare $W$ to $Y$. A tie settles everything. If
$W < Y$, only the comparison with $X$ remains. If $W > Y$, only the comparison
with $Z$ remains. Two questions always suffice.

**Suppose instead we know $W < X$, $W < Y$ and $W < Z$.** Now we have to order
$X$, $Y$ and $Z$. Even if all three are distinct, there are six possible orders.
On those inputs each question has two possible answers. Two questions can
distinguish at most four orders, so we need three in the worst case.

In the second example we might learn $X < Y$ and $Y < Z$ and get $X < Z$ for
free. We can't guarantee that we will.

## Exactly how many questions do we need in one round?

Let $K$ be any consistent starting knowledge. As in the
[strategy guide](../README.md), assume all orderings of differences consistent
with $K$ are possible, including ties. We ask only about individual Entities.

1. Combine differences known to be equal into classes.
2. Put the classes in the partial order implied by the known strict comparisons
   and transitivity.
3. List each unordered pair of classes whose order is still unknown and for
   which some two representatives share an Entity. Call this set $E(K)$.

Let $Q_r(K)$ be the fewest additional questions sufficient in the worst case
when we have at most $r$ rounds. A round means choosing a batch before seeing
any of its answers. Then

$$
\boxed{Q_1(K) = |E(K)|.}
$$

One question per pair suffices. All questions comparing the same two classes
give the same information.

To prove necessity, pick any pair $X,Y$ in $E(K)$. Put all classes known to be
smaller than either $X$ or $Y$ first, respecting their known order. Then put $X$
and $Y$ next to each other, followed by the remaining classes in any order
consistent with $K$. This is possible because neither $X$ nor $Y$ is known to
precede the other, and the initial group already includes every predecessor of
every class in it.

Swapping $X$ and $Y$ gives two possible universes. Every answer outside that
class pair is identical in both. A fixed batch that omits this pair therefore
cannot guarantee success. The argument applies to every pair in $E(K)$.

### How much do known ties save?

For four Entities, $AB = BC$ leaves eleven of the original twelve questions
unanswered. But comparing $AC$ to $AB$ tells us how $AC$ compares to $BC$, too.
The same goes for $BD$. These two duplications leave nine questions to ask in
one round.

| Starting knowledge   | One round | As many rounds as needed | Questions saved by adapting |
| -------------------- | --------: | -----------------------: | --------------------------: |
| None                 |        12 |                       10 |                           2 |
| $AB < BC$            |        11 |                        9 |                           2 |
| $AB = BC$            |         9 |                        7 |                           2 |
| $AB = BC$, $AD = CD$ |         5 |                        5 |                           0 |
| $AB = BC = AD = CD$  |         2 |                        2 |                           0 |

The last two rows illustrate how prior knowledge can eliminate the advantage of
adapting. The [four-Entity calculations](../../notes/notes.md) give the
unrestricted costs.

## An exact test for whether adapting can save a question

We can decide this without computing the optimum number of questions for every
branch. Think of someone trying to make us ask every remaining question.

**It is possible to force us to ask all $|E(K)|$ questions exactly when the
following recursive test succeeds.**

1. If $E(K)$ is empty, succeed.
2. For each possible first question in $E(K)$, try the two strict answers. For
   each answer, update the order and recompute the open pairs.
3. For that question, at least one answer must remove just the pair we asked
   about and leave a state where the test succeeds. If any question has no such
   answer, fail. Otherwise succeed.

The test ends because each step removes at least one pair. If it succeeds,
whatever we ask, someone can give a consistent answer that leaves us needing
every other question. If it fails, we can choose a question for which every
answer either settles an extra pair immediately or guarantees a saving later.
The search may still be expensive.

### Why are two strict answers enough?

Keep the classes already tied in $K$ together. Consider a strategy that works
whenever those classes have distinct ranks. If we encounter **new** ties, break
them consistently by a fixed ordering of the class labels for the purpose of
following that strategy. Keep the real answers as well. This simulates a
possible strict ordering of the classes and uses the same number of rounds.

At the end, every required comparison must be ordered by a path of known or
asked comparisons in the simulated order. Otherwise the adjacent swap above
would give two strict completions with different required answers. Along the
path, the real differences are nondecreasing. The endpoints tie if and only if
every step was a real tie. So the same strategy recovers all real answers.

This applies to any round budget. In particular, the recursive test can focus on
strict answers even when $K$ contains equalities.

## When is a shortcut available?

Two sufficient tests can save a search.

- If there are more than $2^{|E(K)|-1}$ distinct strict answer sets on the
  remaining class pairs, every strategy needs $|E(K)|$ questions in the worst
  case. This is the counting argument from the second example.
- If one open question would settle at least one other pair under **both**
  strict answers, ask it first. A tie gives at least the same inferences. A
  second round can finish everything while saving at least one question.

Sometimes a saving needs more than two rounds. With four Entities and no prior
knowledge, [the exact calculation](frontier.md) gives 12 questions in one round,
12 in two and 11 in three. The [cost of limiting rounds](tradeoff.md) can also
be calculated exactly when the unknown comparisons amount to placing one
difference in a sorted list, as in our first example.
