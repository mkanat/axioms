# Development observations

The writers and follow-up checks were chosen using this partition. Use these
counts to see how the questions arose.

## What makes a common answer useful?

Among **63,833 complete pairs**, the single most frequent training description
alone matches 3,753. Electing a label among training paragraphs of the same
visible length gives 4,858. Matching the first token, last alphabetic token and
length, with [fallbacks](protocol.md), gives 10,996. All of those rules must
return an intact earlier description.

The [selected whole writer](../write/breadth/plan.md) gets **28,408**, against
25,792 for its matched control using unchanged training descriptions. Changing
the short rows gains 3,795 exact answers and loses 1,179. This advantage does
not hold everywhere. On the 2,759 pairs without any shared alphabetic token, the
change gains 42 and loses 101.

Reassign each proposed answer to another article with the same visible paragraph
length, first word and last alphabetic word. This is possible for 3,521 pages.
Keeping the correct assignment recovers 2,276 labels. Reassignment recovers
1,279, including 1,267 successes common to both. These matched groups often
share wording already. Retaining only the first two tokens for matching gives a
different set of 10,745 pages, with 4,766 recoveries on the original assignments
and 665 on the changed ones.

## How much is familiar?

There are 39,851 distinct requested wordings. Giving each equal weight reduces
the selected writer's exact recovery rate from 44.50% per page to 24.45%. There
are 19,881 successes among 25,631 pages whose labels occur at least 100 times in
training, compared with 679 among 2,881 labels seen once.

What if the requested description is completely absent from all earlier
descriptions, the full 3.39-billion-token training prose and the present
paragraph, even as an internal interval? On 17,279 such pages the selected
writer reproduces **1,379**. Each correct wording is distinct. The writer makes
9,838 proposals meeting this absence test, so most of its new proposals miss the
publisher wording. The earlier `wider` rule reproduces 844 answers among 4,089
new proposals. More new successes went along with a lower fraction of exact
matches among proposals.

How many previously seen pieces would suffice, allowing any source and knowing
the correct label in advance?

| Minimum pieces             |  Pages | Correct from Start |
| -------------------------- | -----: | -----------------: |
| Two                        | 14,599 |              1,348 |
| Three or more              |  2,571 |                 31 |
| Missing at least one token |    109 |                  0 |

The large majority of new successes could therefore be assembled from two
earlier runs. Among those needing a previously unseen adjacent pair, 95 of 1,460
are recovered. Restricting the novel rows to untouched labels of at least three
wholly alphabetic tokens, with no punctuation or digits, and screening out
shared paragraphs or runs of 32, leaves 42 of 3,907. This motivated checking the
[alphabetic projections](protocol.md#do-the-words-still-form-a-new-sequence)
too.

## What if the reader starts the short row?

Across 330,112 requests with supplied beginnings, the separately selected `tail`
rule gets 250,685 next positions and 205,089 complete remainders right. Of those
successes, 56,200 are the decision to stop at a terminal opening. On 266,279
nonterminal requests the writer gets 148,889 complete remainders. Of 25,374
cases with at least two tokens remaining and no witness for that suffix, it gets
1,502 on 700 pages.

A correct response to a supplied opening need never arise from the writer's own
first words. Compare [re-reading](resume/) and [controlled movement](move/) for
the difference between reproducing a row, moving a new Mass into it and reaching
it by successive requests.
