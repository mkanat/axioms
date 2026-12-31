# When two votes tie, can they constrain each other?

The [fallback experiment](../resolve/README.md) compared two ways to write after
the same opening. One uses a continuous suffix. The other aligns two separate
regions and can repeat the visible opening. Often both have several possible
continuations tied for first place. Here we compare their sets of proposals as
[Collections](../../../../../symbols.md#alignment-of-collections).

## Two votes can come from the same observation

Suppose a training paragraph proposes a continuation through both methods.
Agreement between the methods in this case can have just **one** source. The
[small live example](../live/README.md) shows the problem even when the matching
words come from **different paragraphs on one document**.

- A contains all leading complete replies in the literal vote. Use every
  occurrence at the maximum suffix width.
- G contains all leading symbolic alignment offers. Now spell out positions of
  the opening X. Two different symbolic offers can give the same words.
- D keeps only members of A with a supporter on a training article outside
  **every** retained alignment article, including the articles supporting
  lower-ranked replies.

**Common** requires a complete spelling in both G and D, through six positions
or an earlier End. Among those offers in G use [Tie](../README.md) to choose.
Without any such agreement keep Tie's earlier answer. Elsewhere preserve the
[Both Tie](../resolve/README.md) rule. Also try the reciprocal choice from D,
taking the earliest outside supporter of a matching offer and otherwise leaving
One unchanged.

This [plan](plan.md) followed development of the fallback. It limits direct
reuse of an observation. Related pages, copied facts and recurring phrases can
still support an apparently independent answer.

## Development

There were **128,540 double ties**. Recounting the 43,565,004 literal sites gave
1,728,246 leading proposals in A, of which 1,517,362 had an outside supporter. G
had 1,556,771 leading proposals. Complete agreement with A was possible on
42,052 requests. Requiring D left only **4,652**.

| Author's six real positions available in | Cuts out of 119,846 |
| ---------------------------------------- | ------------------: |
| A, literal co-leaders                    |               1,250 |
| D, with outside support                  |                 603 |
| G, alignment co-leaders                  |               1,310 |
| Both G and A                             |                 733 |
| Both G and D                             |                  91 |

This gives the ceiling **when requiring agreement**. The writer still uses the
original decision when none exists. Of 4,139 cuts with such agreement and six
left, Common recovered 77 sixes and Tie 53. In the other cases their answers
were identical.

| Choice at all double ties                            | First including End, of 128,540 | Exact six, of 119,846 |
| ---------------------------------------------------- | ------------------------------: | --------------------: |
| One                                                  |                          29,727 |                   374 |
| Earliest outside literal, or One                     |                          29,519 |                   370 |
| Require agreement, choose from D or keep One         |                          29,903 |                   387 |
| Edge                                                 |                          30,977 |                   435 |
| Require agreement, choose earliest in G or keep Edge |                          31,153 |                   482 |
| Tie                                                  |                          31,931 |                   574 |
| Require agreement with A, choose in G                |                          31,933 |                   583 |
| **Common**, require agreement with D                 |                          32,001 |               **598** |
| Prefer the longest shared prefix with D              |                      **36,593** |                   567 |
| Count shared Masses with D, ignoring position        |                          34,608 |                   586 |
| Reverse D while comparing prefixes                   |                          32,478 |                   566 |

Compared to Tie, Common gained 34 exact sixes and lost ten. It improved 22
articles and hurt nine. Taking the first double tie per article before checking
remaining length gave nine gains and three losses. The shared-text screen left
33 gains and ten losses. Among 34,597 opportunities with agreement possible only
inside the alignment articles, accepting that agreement gained 22 and lost 37.
The full Common procedure recovered **1,895,003** exact sixes on all 31,573,483
development cuts with six ordinary positions remaining.

A complete match with D can never itself write a six absent from training. On
the 88,853 double ties with an unobserved author six, Tie and Common each
got 58. Allowing agreement with A reduced this to 29. The distinction between
reconstructing known wording and supplying newly combined wording matters.

## Shorter agreements

Allowing partial agreement with D gained 7,672 correct first positions and lost
3,010 against Tie, but lost a net seven exact sixes. This motivates
[comparing each successive column](columns/README.md) and
[reopening when shared support runs out](../live/rollout/README.md). A matching
first word can be common to many incompatible continuations.

See the [full report](dev-report.txt), [independent replay](dev-audit.txt) and
[reproduction details](reproduce.md).
