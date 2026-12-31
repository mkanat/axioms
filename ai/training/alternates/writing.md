# Can a partner help complete a sentence?

## Compose a sequence absent from the full training text

One development example illustrates a success. The 64 observations of
`anthraquinone` included
[red anthraquinone](https://en.wikipedia.org/?curid=24613232) once and
[anthraquinone pigment](https://en.wikipedia.org/?curid=71416337) twice. A
partner found on separate pages supplied
[red carotenoid pigment](https://en.wikipedia.org/?curid=4337752). For
`red anthraquinone` this gave **pigment**, the actual continuation in
[Pyrenula rubroanomala](https://en.wikipedia.org/w/index.php?oldid=1341959218).
The three words together were absent from training even ignoring case. Using
just the right column of `carotenoid` gave `pigments`.

More generally, [find a partner](README.md) Y for X by comparing pairs of
neighbours on separate pages. From the 64 observations of X, take a word L to
its left and a word W to its right, such that `L X W` never occurred anywhere in
the 3.56 billion training tokens. Given `L X`, write the W seen on the most
sampled pages in `L Y W`. Require unique positive support. Score the very first
occurrence of each distinct prefix in fresh text.

A test example from
[Trillion-dollar coin](https://en.wikipedia.org/w/index.php?oldid=1345382015)
completed `Secretary Janet Yellen` with **said**. The sample contained
`Secretary Janet Yellen` on 14 pages and `Janet Yellen said` on two. It also
contained `Secretary Timothy Geithner said` on two. The writer used one name to
predict a position around the other without assuming they named the same person.

Out of 1,852,521 training prefixes, 254,105 appeared in test. A refusal counts
as a miss. The exchanged partner comes from another pair matched for word count,
capitalization and training exposure on both sides.

| Rank the same eligible words W by | Answers | Correct first | Also absent ignoring case |
| --------------------------------- | ------: | ------------: | ------------------------: |
| X W                               | 156,104 |         1,802 |                     1,566 |
| Y W                               | 141,842 |         1,658 |                     1,485 |
| L Y W                             |  10,278 |           183 |                       160 |
| W Y L                             |   3,056 |            36 |                        33 |
| L Y W with exchanged partner      |   3,513 |            43 |                        38 |

Matching both sides seems promising on the examples. Yet on the 1,845 prefixes
where both `L Y W` and `Y W` made different predictions the scores were only 28
and 26. Development gave 24 and 36. The examples alone would overstate the value
of the extra condition.

### Propose a previously unseen follower

A separate, less demanding check accepts **any** fresh appearance. For 103,178
spellings we tried writing a follower W seen after Y but never after X in all of
training. This yielded 165 successes against 120 for exchanged partners. Keeping
only the 25,104 cases where the two partners supply different words and each
supplies the same word to both recipients left 19 versus 14. Writing a second
position too gave 21 versus 9 across all recipients. Allowing `X W` to be
familiar and requiring the proposal `X W V` to be new gave 137 versus 56.
Restricting that comparison to the 81,136 cases where both methods answered gave
115 versus 54. Even with many articles these successes are rare.

## Return from a proposed Meaning to Mobility

Now use the partners observed **exchanging positions** in `X ( Y )` and
`Y ( X )`, each winning in both orders with at least two articles per order. Use
all eligible pairs regardless of editorial evidence. Match two pairs for an
exchange as above. Remove every article containing two members of the group of
four, both when gathering new training observations and when checking the
predictions. Sample 32 remaining training articles per spelling.

On test, 213 of 276 groups had fresh uses of all four spellings. Use the first
eligible occurrence per page, 75,232 uses altogether. Average within each
spelling and then give all spellings equal weight. Only alphabetic neighbours
outside the four spellings can score. We count every opportunity.

| Test                                         |    Own | Partner | Exchanged partner |
| -------------------------------------------- | -----: | ------: | ----------------: |
| Actual next word somewhere in right column   | 30.17% |  16.45% |            10.90% |
| Actual next word somewhere in left column    | 11.68% |  10.89% |            11.24% |
| In right column and absent from own sample   |      — |   3.29% |             2.26% |
| Both neighbours together in the right places | 10.04% |   3.10% |             1.17% |
| Write the most frequent next word            | 12.19% |   4.84% |             2.40% |
| Require the same preceding word too          |  6.03% |   1.85% |             0.53% |

The advantage over exchanged partners depended on direction. For the first row
140 groups favoured the partner, 21 tied and 52 favoured the exchange. The left
column gave 80, 39 and 94 respectively. All three writers gave answers on 78.99%
of opportunities in the fifth row.

For example, we found `national ( primary )` on 75 pages and
`primary ( national )` on ten. After excluding joint pages, the sample contained
`a primary school` three times. The sole `a national` continued with `program`.
In the exchanged sample, `a front` continued with `room`. The partner supplied
**school** for `a national`, correct in
[Katherine O'Doherty](https://en.wikipedia.org/w/index.php?oldid=1343489441) and
[Lettermullen](https://en.wikipedia.org/w/index.php?oldid=1346051582). A closer
look after scoring found 423 eligible uses of `a national` and 221 different
continuations. Those two successes were the only matches. `program` also matched
twice. This tests transfer beyond 32 observations, without requiring novelty in
the full articles.

Combining the two tables before writing dropped 12.19% to 10.81%. Trying a
partner only if the writer had no unique answer reached 12.73%, against 12.50%
with exchanged partners. More attempts can help either way. Trying both answers
with the preceding word first, then both without, gave 12.94% against 13.08% for
the writer alone. Development had given 13.84% against 13.73%. We have evidence
that some placements transfer. We still need a way to tell **which** use of a
spelling permits the transfer.

[What if the writer has seen only one order?](reversal/README.md)

[Protocol](protocol.md) · [Development](dev.txt) · [Test](test.txt) ·
[Wikipedia sources and attribution](../corpus/links/README.md)
