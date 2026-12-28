# Breaking ties in Closest Rank

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

**Five Entities can always be settled in 22 questions.** We can keep choosing a
question with the smallest score gap. All we have to change is how we choose
between questions with the same gap.

The original rule takes the alphabetically first question. To improve the worst
case, try that question first and check whether we can finish within budget for
**every** possible answer. If any answer makes that impossible, try the next
question with the same gap. Repeat this search recursively.

We found a tree that needs just 764 exceptions to alphabetical order among
11,420,441 decision points. The search can be done in advance. Each decision
depends only on the previous answers. Finding that tree is much more work than
following it.

The [count of strict answer sets](../../notes/notes.md) gives a lower bound
of 20. An [unrestricted strategy](bounds.md) guarantees 21. We don't know
whether Closest Rank can match it by changing only the tie-breaking rule.

## Can we do it by looking just one question ahead?

For each candidate, count how many previously unanswered questions each possible
answer would settle, including the question itself. The **minimum** rule picks
the largest guaranteed gain. An equal answer settles everything either strict
answer would settle, so we only need to check the two strict answers.

We also tried maximizing the sum of the two gains, using that sum to break
further ties after maximizing the minimum, and favoring differences that appear
in the most unanswered questions. All remaining ties are broken alphabetically.

| Rule                       | Mean questions | Most questions | Answer sets needing that many |
| -------------------------- | -------------: | -------------: | ----------------------------: |
| Alphabetical               |      17.258964 |             24 |                           114 |
| Minimum gain               |      17.241621 |             24 |                           114 |
| Sum of gains               |      17.274363 |             24 |                           258 |
| Minimum, then sum          |      17.258229 |             24 |                           246 |
| Most unanswered questions  |      17.218392 |             24 |                           282 |
| Search with a budget of 22 |      17.255762 |             22 |                        95,928 |

The minimum rule saved a little on average. The number of cases requiring 24
questions stayed the same. Favoring the most unanswered questions gave the
lowest average here, but more than doubled the number of worst cases.

## Checking the result

Run [tiebreak.cpp](../examples/tiebreak.cpp) from the examples directory.

```sh
g++ -O3 -march=native -std=c++20 tiebreak.cpp -o /tmp/tiebreak
/tmp/tiebreak
```

Each unanswered question compares two incomparable classes of differences.
Either strict answer or a tie can extend the current ordering. The program
follows all three branches and discards the counts from unsuccessful choices.
Each complete answer set follows exactly one path in the accepted tree. All
22,840,883 answer sets count equally in the mean. The program also checks all
3,147 answer sets for four Entities, where every rule tested finished within ten
questions.
