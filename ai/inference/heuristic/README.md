# Choosing Which Similarity Questions to Ask

Is Alice's sense of humor more like Bob's or Carol's?

Suppose it's more like Bob's. Then we learn that Alice's sense of humor is more
like Carol's than David's. Do we need to ask whether Alice is more like Bob or
David?

We already know. It's Bob.

With 100 people, there are **485,100 questions** like that one. We'd like to
answer all of them. **Which ones should we actually ask?**

Imagine making a list for Alice. Rank the other 99 people from most to least
like her, allowing ties. Now we can answer any question about Alice's Similarity
to two other people just by looking up their positions.

We're done once we can do that for every person. We never have to put a number
on how funny anybody finds a joke.

Here are three ways to do it. As in
[Inference from Similarity](../../inference.md), we'll assume the answers are
consistent. We'll only ask about individual Entities. We can choose the
questions, but we don't control the answers.

## 1. Ask about differences that appear close in rank

Take the three people we've already ranked for Alice. Bob comes first, then
Carol, then David. Where does Eve belong?

We could compare Eve to Bob. But if Bob comes out ahead, Eve could still go
anywhere after him. What if we start with **Carol**, the person in the middle?

- If Eve comes ahead of Carol, she also comes ahead of David.
- If Eve comes after Carol, she also comes after Bob.
- If Eve and Carol tie, we know exactly where Eve belongs.

Whichever answer we get, we learn more than we asked. The **Closest Rank
Heuristic** is a way to look for promising questions like this one.

Write $AB$ for the difference between Alice and Bob. A smaller difference means
greater Similarity. So what we know so far is $AB < AC < AD$.

Give each difference one point for every difference we know is larger. Subtract
one point for every difference we know is smaller. Here's how that works for the
four differences involving Alice.

| Difference | Known to be larger | Known to be smaller | Score |
| ---------- | ------------------ | ------------------- | ----: |
| $AB$       | $AC$, $AD$         | None                |     2 |
| $AC$       | $AD$               | $AB$                |     0 |
| $AD$       | None               | $AB$, $AC$          |    −2 |
| $AE$       | None               | None                |     0 |

$AC$ and $AE$ both score zero, for different reasons. Carol is in the middle of
the list. We know nothing about Eve yet.

**Ask the unanswered question with the smallest gap between scores.** On Alice's
list that means comparing Carol to Eve. The equal scores tell us which question
to ask. They don't tell us the answer.

The algorithm looks for the smallest gap across everyone's lists. We can only
ask about differences that share an Entity, as $AC$ and $AE$ share Alice. After
each answer, we work out what else it tells us, update the scores, and choose
again.

How good is that guess? With four Entities, we tried every valid combination of
answers. Closest Rank always finished in ten questions or fewer, the best
possible guarantee. With five Entities, it sometimes needed 24 questions, while
a [different strategy](bounds.md) guarantees 21.

You can try [Closest Rank in Python](heuristic.py). The
[incremental Python](incremental.py) and [C++](closest_rank.cpp) versions choose
the same questions with less computation.

## 2. Sort one person's list at a time

Suppose we've finished Bob's and Carol's lists. We're just starting Alice's. Can
we use what we already know to answer the very first question in this article?

- Bob's list puts Alice ahead of Carol. So $AB < BC$.
- Carol's list puts Bob ahead of Alice. So $BC < AC$.

The difference between Bob and Carol appears in both answers. Put them together
and we get $AB < BC < AC$.

So Alice's sense of humor is more like Bob's. We answered Alice's question using
Bob's and Carol's lists.

The [sorting algorithm](local_sort.py) builds one list at a time using merge
sort. Before asking a question, it checks whether two finished lists already
give us the answer this way. Otherwise it asks. People who tie stay together as
the lists are merged.

With 100 people, this method stores 100 lists of 99 positions. Closest Rank
keeps a much bigger table comparing each of the 4,950 differences to every other
difference.

## 3. Ask many questions at once

Let's start Alice's list from scratch, this time with six other people. Pick
Carol as our reference. Is Alice more like Bob or Carol? What about Frank or
Carol? Ask the same question for Eve, David, and Grace.

We can ask all five questions at once. Let's say the answers divide Alice's list
into these three groups.

![Bob and Frank are more like Alice than Carol is. Eve ties Carol. David and Grace are less like Alice. In the second round Bob finishes ahead of Frank, and David ahead of Grace.](figures/parallel.svg)

Do we have to compare Frank to David? No. Frank is ahead of Carol, and David is
behind her. The same reasoning settles every comparison between people in
different groups.

That leaves just **two questions**. Is Alice more like Bob or Frank? Is she more
like David or Grace? We can ask those at the same time, too.

**Seven questions in two rounds settle all fifteen comparisons on Alice's
list.** We could have been working on everyone else's list at the same time.

This is parallel three-way quicksort. In each round we pick a reference at
random in every unfinished group. The reference and anyone who ties it are now
in their final positions. We repeat the process on either side.

If the differences come in only five sizes, **five rounds always suffice**. Each
round removes at least one size from every unfinished group. The number of
questions in a round can still be enormous.

The [PyTorch implementation](batched_rank.py) can run on a CPU or GPU. In one
CPU test with 1,000 Entities and no ties, it asked 10,978,366 questions in 28
rounds and settled all 498,501,000 answers.

## Which would you use?

We tried all three strategies on the same 100 Entities with no ties. We timed
the computation on a CPU using simulated answers. Each round is one batch of
questions. The first two implementations ask one question per round.

| Strategy                                | Questions asked | Rounds |       CPU time |
| --------------------------------------- | --------------: | -----: | -------------: |
| Closest Rank in C++                     |          40,368 | 40,368 |   0.85 seconds |
| Sorting with reuse in Python            |          50,336 | 50,336 |  0.021 seconds |
| Parallel three-way quicksort in PyTorch |          63,714 |     16 | 0.0053 seconds |

**If each answer is expensive, try Closest Rank.** In this example it spent
about 0.83 seconds of extra computation to save 9,968 questions compared with
sorting one list at a time. If each answer takes a millisecond and we wait for
each one, that's almost ten seconds of waiting saved.

**If memory is limited, sort one list at a time.** Doubling the number of
Entities roughly quadruples the storage for the lists. It multiplies the space
for Closest Rank's comparison tables by about sixteen.

**If you can get many answers simultaneously, try parallel quicksort.** The
PyTorch version can process each round on a CPU or GPU. In our test it asked the
most questions but only had to wait for answers 16 times. If an entire batch
takes a millisecond to answer, that's 16 milliseconds of waiting. If your source
can only answer one question at a time, that advantage disappears.

These measurements describe one experiment. We haven't measured GPU performance.
The [experiments and implementation notes](experiments.md) explain how to
reproduce the results, including tests with ties.

## Further questions about Closest Rank

- [How close is it to optimal?](bounds.md)
- [What if several questions look equally promising?](tiebreak.md)
- [Which questions can we safely ask at the same time?](batch_closest.md)
- [How much knowledge do we need to store?](memory.md)
- [When does one answer tell us the most?](gains.md)
