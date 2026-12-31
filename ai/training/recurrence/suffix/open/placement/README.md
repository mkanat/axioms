# A correct position inside a wrong completion

On 24,529 test predictions outside the original screen, the initial Collection X
reappeared in exactly the proposed place 1,629 times. Only 631 of those matched
the complete continuation. **998 placed X correctly but missed something else.**

For instance, after
`Maryland Route 316 ( MD 316 ) is a state highway in the U . S` on
[this development page](https://en.wikipedia.org/?curid=4140861), the
[Own writer](../README.md) supplies `. state of maryland . the`. The reference
ends these six with `known`. Maryland is in the right place. An exact six-token
score gives no credit for that.

## Move the proposed position

The [test](plan.md) uses Own's already written answers. Take only those where a
returned X won the complete vote with at least two supporters. A single initial
X can be proposed at the same place as each new word becomes visible. Keep the
first such proposal per lead, absolute start and width. Then require six real
tokens ahead and that the entire proposed X fits in the six. **Outside K** takes
only the openings unavailable to the
[original two-anchor experiment](../../../README.md).

Count full spelling matches to X at the proposed start. Also try moving just
that start one place later, cycling to the beginning if X would extend past the
end of the six. Finally count any occurrence of X in the six. The reference can
contain X more than once.

| Sample                               | Proposals | Predicted start | Cycled start | Anywhere | Entire reply right |
| ------------------------------------ | --------: | --------------: | -----------: | -------: | -----------------: |
| Development outside K                |    25,435 |           1,731 |          312 |    2,998 |                681 |
| Test outside K                       |    24,529 |           1,629 |          331 |    2,900 |                631 |
| Test outside K, overlap screen       |    23,673 |           1,510 |          317 |    2,737 |                551 |
| All test                             |    30,565 |           2,794 |          439 |    4,595 |              1,175 |
| All test, overlap screen             |    29,439 |           2,595 |          424 |    4,331 |              1,048 |
| Test outside K, retain repeated cuts |    30,739 |           3,367 |          445 |    4,985 |              1,734 |
| All test, retain repeated cuts       |    44,164 |           7,989 |          736 |   10,714 |              3,966 |

Outside K on test, 6.64% of placements match compared with 1.35% after cycling.
The proposed position wins on 1,445 pages and loses on 242, counting each page
by net matches. Conditional on X actually occurring anywhere in the six, the
proposed start is correct 56.2% of the time. Fifty of the 2,900 references
containing X have multiple possible starts.

Longer Xs have fewer alternative positions. Check each width on its own across
all alternative starts, retaining one prediction per proposed return as above.

| X width outside K on test | Proposals | Predicted start right | Other starts right | Other starts checked |
| ------------------------- | --------: | --------------------: | -----------------: | -------------------: |
| 1                         |    14,193 |                 1,362 |              1,149 |               70,965 |
| 2                         |     6,463 |                   218 |                153 |               25,852 |
| 3                         |     1,982 |                    33 |                 17 |                5,946 |
| 4                         |       913 |                    13 |                  1 |                1,826 |
| 5                         |       978 |                     3 |                  1 |                  978 |

There is little evidence about five-token Xs. On the 1,146 proposals where the
first Mass was unseen in training leads, 68 placements matched and 18 matched
after cycling. Thirty-five got the entire reply right.

## Keep the position, change the spelling

Take the first training witness that voted for each winner. Require that its own
X has the same width as the visible X but differs in spelling. Reinsert the
training X at the proposed position. Doing so must reproduce the donor's
original literal continuation. This comparison preserves the surrounding words,
their positions and a spelling actually used there.

| First prediction per site and width | Comparable | Visible X right | Training X right | Visible full six | Training full six |
| ----------------------------------- | ---------: | --------------: | ---------------: | ---------------: | ----------------: |
| Development outside K               |     13,733 |             993 |               36 |              351 |                13 |
| Test outside K                      |     13,207 |             948 |               41 |              319 |                14 |
| Test outside K, overlap screen      |     12,815 |             909 |               38 |              302 |                13 |
| All test                            |     17,343 |           1,908 |               47 |              791 |                19 |

## How many actual returns can this find?

Independently enumerate the complete returns of **every** permitted opening X.
Count the return if some cut leaves at least one intervening token after the
opening X, six real tokens ahead and the whole later X in those six. An event
outside K needs at least one such cut outside K. This broad denominator includes
places with no supported suffix in training.

Multiple widths can be right at one position. For instance a return of
`oak tree` also contains a return of `oak`. **Events** distinguish these widths.
**Sites** combine them. Count a page once if any of its events qualifies. A
clipped first proposal can miss an event that a later complete proposal
recovers.

| Test sample                         | Events |  Sites |  Pages |
| ----------------------------------- | -----: | -----: | -----: |
| Possible outside K                  | 22,179 | 16,070 | 10,818 |
| Found by first prediction outside K |  1,629 |  1,622 |  1,526 |
| Found by any prediction outside K   |  1,695 |  1,687 |  1,578 |
| Possible across all openings        | 23,820 | 17,159 | 11,580 |
| Found by first prediction overall   |  2,794 |  2,777 |  2,582 |
| Found by any prediction overall     |  2,966 |  2,948 |  2,726 |

Even allowing every prediction, the writer finds only 10.5% of possible sites
outside K and 17.2% overall. The observed alignment gives evidence about where a
spelling can return. It leaves most possible returns unidentified, and the same
spelling can express different Meanings.

## Reproduce

Run the [unrestricted writer](../README.md) first. The scorer uses no new
writing rules. The tests compare the enumeration of real return opportunities to
a search from every cut in all length-ten binary rows.

```sh
python3 -m unittest ai.training.recurrence.suffix.open.placement.test_placement
sha256sum -c ai/training/recurrence/suffix/open/placement/before.sha256
out=tmp/symbols/recurrence/suffix/open/placement
mkdir -p "$out"
for split in dev test
do
    python3 -m ai.training.recurrence.suffix.open.placement.score "$split" > "$out/$split.score"
done
sha256sum -c ai/training/recurrence/suffix/open/placement/results.sha256
```
