# Decisions before the first development scores

The [study](plan.md) compares two closed rows of English that describe the same
page. Each row has its own Start and End. Here are the exact decisions,
including the search limits. These details were set after looking at the
examples in the plan, a few development pairs and the distribution of
description lengths and frequencies. No development writing scores were
available. The longest raw descriptions included CSS. We used the
[cleaned source](../../corpus/descriptions/files.md) for all trials.

## Find a Collection in both paragraphs

For each position in the supplied paragraph P, find the longest run of Masses
beginning there that also occurs consecutively in an eligible training paragraph
L. Keep the numbers of exact occurrences, including repetitions within a
paragraph. Stop extending at 48 positions. A match never crosses End. Case-fold
the original Masses. Existing punctuation tokens count as positions.

Suppose the maximum length across the positions is W. Keep the runs of length W.
As a secondary comparison, keep shorter ones of length at least three and at
least W − 2. Take up to 64 runs in descending order of length, preferring fewer
occurrences then earlier P positions. For each of the longest runs we check up
to 2,048 occurrences, for each shorter run up to 128. For N occurrences and K
checks, use positions ⌊j N/K⌋, j = 0, …, K − 1 in the sorted index. The index
orders sites by the next 48 Masses including the matched one, then by physical
position. End has ID zero and training assigns other IDs on first observation.
The [search](align.hpp) can miss good witnesses when a position has many
candidates.

Align on the start of this run in L and P. Count the other identical Masses at
equal signed positions up to sixteen to either side of the run. Add one each if
the start of the paragraph or the end is also at the same distance. Rank
occurrences by

1. run length,
2. this additional count,
3. earlier training page,
4. earlier P position,
5. earlier L position.

Retain the best alignment per page and then at most 256 pages in this order. The
standard pool uses **only** run length W. Each page contributes one description
D. Take the most frequent complete description, resolving ties by the first
contributor in rank order. `shared` uses D directly. `repeated` first makes the
changes below. This compares the two rules with identical sources and rank
order.

## Transfer a repeated Collection

Enumerate Collections Y of one through five positions occurring identically in L
and D. Consider a replacement X of one through five positions in P. The
positions just before X and Y in P and L must match and so must the positions
just after them. Start can match Start. End can match End. Both the first and
the last Mass of X must differ from the corresponding Mass of Y, so equal edges
count as flank positions instead. Require X absent from L and Y absent from P,
including other occurrences.

Extend the exact agreements on the left and right independently to their limits.
Count Start and End once when reached together. Retain at least four matching
flank positions in total. Choose greedily by

1. most matching positions,
2. more matches on the weaker flank,
3. smaller total width exchanged, then shorter X,
4. earlier D, L and P positions, in that order.

After each choice remove proposals whose changed positions overlap it in **any**
of the three rows. Multiple moves can result. Substitute the Xs into D at the
chosen Ys in D order. This can shift later positions. The primary test is
`repeated` versus `shared` for exact whole short descriptions. Alternative tie
rules, gates and controls are experimental and are reported alongside it.

## Other votes

The [writer](vote.hpp) and [literal controls](literal.hpp) expose all the
following comparisons. For a blank request, if a rule has no witnesses it uses
`literal`.

| Rule                            | Question                                                                                                                                                                                                                                                                                  |
| ------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `literal`                       | Which complete description is most frequent across training? Tie by earliest observation.                                                                                                                                                                                                 |
| `literal_column`                | Which Mass including End is most frequent at the next position? Retain its supporters and repeat until End.                                                                                                                                                                               |
| `longest`, `popular`            | Which complete training description occurs contiguously in P? Prefer length then frequency, or the other way around, then earliest observation.                                                                                                                                           |
| `closest`, `individual`         | What does the single highest-ranked paragraph supply, before and after transfer?                                                                                                                                                                                                          |
| `frequency`                     | Which of the supplied unmodified descriptions occurs most often across all training pairs?                                                                                                                                                                                                |
| `shared_column`, `moved_column` | Which description do sequential columns elect in the standard pool before and after transfer? Ties follow the pool order.                                                                                                                                                                 |
| `shared_extra`, `extra`         | What if we require the greatest extra agreement count, before or after transfer?                                                                                                                                                                                                          |
| `shared_wider`, `wider`         | What if we include shorter matches, before or after transfer?                                                                                                                                                                                                                             |
| `donor`                         | Keep the winning donor from `repeated` and write its original words.                                                                                                                                                                                                                      |
| `later`                         | Take the winning donor from `shared` then transfer.                                                                                                                                                                                                                                       |
| `shift`                         | Move the start of X one position to the right, or to the left at the right boundary, if possible. Leave all the chosen Y positions fixed before the vote.                                                                                                                                 |
| `less`, `more`                  | Require two or six matching positions in total.                                                                                                                                                                                                                                           |
| `both`, `equal`, `first`        | Require at least two positions matching on each side, require equal widths, or stop after one move.                                                                                                                                                                                       |
| `reciprocal`                    | Try swapping the two paragraphs and applying the same rule to the changed D. If the original D fails to return, submit the original D to the forward vote.                                                                                                                                |
| `confirmed`                     | Accept the `repeated` winner only if two distinct pages suggest X with the same P position, width and proposed D offset, with different prior Ys and the same resulting D. Otherwise keep `shared`.                                                                                       |
| `consistent`                    | For each Mass count training descriptions that contain it, and how many of their paragraphs also contain it. If the latter form a strict majority, expect the Mass in P when it occurs in the proposal. Keep proposals after transfer that meet all expectations. If none do, retain all. |
| `inverse`                       | Same check, requiring a strict majority among training paragraphs containing the Mass to have it also in the description.                                                                                                                                                                 |
| `reopen_raw`, `reopen`          | Elect a column, then let other rows in the same pool rejoin if they agree at the previous position relative to Start. Test before and after transfer. Stop at End or after 48 new tokens. Hitting the limit without End counts as a miss.                                                 |

## Nonempty description prefixes

For the literal controls prefer descriptions beginning with the entire prefix.
When none do, take the longest ending of the prefix occurring anywhere in a
description and let every matching site supply what follows to End. If even the
last Mass has no prior site, abstain. For `longest` and `popular` require that
the description begins with the supplied prefix. For `shared`, `repeated`,
`reciprocal`, `consistent`, `shared_column`, `moved_column` and `wider` first
build the proposals as for the blank request, then keep only those beginning
with the prefix before voting. Use `literal` for an empty pool, or
`literal_column` for the two column rules. `reopen` lets any pool member
agreeing at the last position from Start contribute, or uses `literal` if there
is none. Always remove the supplied prefix before reporting the continuation.
Record End separately.

## What changes after development?

Commit separately to the most successful direct comparison, the choice for
future use and any following experiments before issuing test replies. Keep the
primary comparison even if an alternative fares better. Independent checks
repeat the counts without the writer or its sorted positions.
