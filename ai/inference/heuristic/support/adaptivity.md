# How much does it help to choose the next question?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Suppose we have to send all our Similarity questions at once. Starting with no
knowledge, we must ask every one to be certain of recovering the answers. **One
opportunity to revise the plan changes that.** With two batches, the fraction we
need to ask approaches zero as the number of Entities grows, even for the least
helpful consistent answers.

There is still a price for stopping after two batches. If we want to keep the
question count within a constant factor of the best unrestricted guarantee, the
number of batches must grow logarithmically. That many batches also suffice.

## What we count

A **round** is a batch of questions chosen before we see any answers in that
batch. We can use all the answers from earlier rounds. We want to recover every
individual Similarity answer, allowing ties, as in
[Choosing Which Similarity Questions to Ask](../README.md).

Write $Q_r(n)$ for the fewest questions we must budget in total to guarantee
success with $n$ Entities in at most $r$ rounds. A strategy can finish early. We
count questions and rounds separately from the computation used to choose the
questions.

## Which results depend on which?

The arrows show which questions we need to answer first. The numbers refer to
the five research questions below.

```text
One-round rule
    ├──→ 1. Two rounds ───→ 2. General bounds ──┐
    ├──→ 2. Small cases ──→ 4. Optimal rounds ──┼──→ 5. Tradeoffs
    └──→ 3. Existing knowledge ─────────────────┘
```

The starting point is the [one-round rule](prior_knowledge.md). Merge the
differences already known to be equal. For every pair of groups that can be
compared directly and whose order is still unknown, we need exactly one
question. If we omit a pair, two consistent orderings can disagree on that pair
alone.

1. **[Can two rounds suffice?](two_rounds.md)** Yes, if the goal is to ask a
   vanishing fraction of all questions. The first batch can be fixed in advance.
   The answers tell us which questions the second batch must cover.
2. **How many questions do we need with a given round limit?** The
   [general bounds](rounds.md) study how the cost grows with the number of
   Entities. The [exact search](frontier.md) instead tries every useful batch
   for small universes. With four Entities, one, two, three and four rounds
   require 12, 12, 11 and 10 questions respectively.
3. **[When does prior knowledge matter?](prior_knowledge.md)** With three
   questions still open, we might need either two or three more answers. The
   relationships already known determine whether adaptivity helps.
4. **[When do we reach the unrestricted optimum?](frontier.md)** One round
   suffices with three Entities. With four Entities it takes four rounds. For
   larger universes, logarithmically many rounds are necessary and sufficient to
   achieve the optimal growth rate. The exact minimum remains open in general.
5. **[What does it cost to reduce the number of rounds?](tradeoff.md)** Placing
   one difference in a sorted list gives a case where we can calculate the
   entire tradeoff exactly.

## How should we choose the next batch?

The best choice depends on what we pay for asking a question, waiting for a
round and computing the next batch. Four experiments separate those costs.

- [Pricing a round](cost_policy.md) finds the exact worst-case tradeoff for
  three and four Entities, even when the strategy can adjust its round budget as
  answers arrive.
- [Matching differences](adaptive_batch.md) gives each difference one
  opportunity per round. On random inputs it often saved questions, but some
  structured inputs favored larger batches.
- [Choosing references from partial rankings](multipivot.md) uses what we know
  about Alice's position on Bob's list to decide whether to use Bob as a
  reference on Alice's list. It also tests when to use two references.
- [Finishing in one batch](last_round.md) gives a test for when we can safely
  ask everything that's left. It guarantees that the combined cost of questions
  and waiting won't increase. The test itself takes computation.

## Should we switch strategies as answers arrive?

We can also use the answers to change how we choose a batch. The cost of a round
matters because every list shares the same wait.

- [Switching between Closest Rank strategies](switching.md) tests when to let a
  difference appear in several questions in the same round.
- [Choosing how to finish quicksort](pivot_policy.md) compares the cost of a
  second pivot or a final batch with the price of waiting for another round.
- [Starting quicksort with a round of matching](handoff.md) tests whether
  sampling the frequency of ties pays for itself.
- [Bounds on switching](switch_bounds.md) gives conditions under which we can
  guarantee savings or choose an optimal shared round budget.
