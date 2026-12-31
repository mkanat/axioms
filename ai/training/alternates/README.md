# When two spellings fit the same positions

[`eggplant ( aubergine )`](https://en.wikipedia.org/?curid=4557814) appeared in
18 training articles. The
[opposite order](https://en.wikipedia.org/?curid=8806816) appeared in nine. In
each direction the word in parentheses won on the number of distinct articles.
Editors linked `eggplant` in
[Macrobiotic diet](https://en.wikipedia.org/w/index.php?oldid=1335735326) and
`aubergine` in
[Bariba people](https://en.wikipedia.org/w/index.php?oldid=1345763398) to the
same destination. The writer had no dictionary or links.

The [paper](../../symbols.md) proposes learning Mobility from Mass, then Meaning
from Mobility and back again. We tried two ways through this loop. **Seeing two
spellings actually exchange places was much stronger evidence of a shared
reference than seeing both fit similar surroundings.** Both kinds of evidence
helped identify possible continuations. Picking a single next word proved much
harder.

## Find an arrangement from Mass

We used the
[2023 English Wikipedia training articles](../corpus/articles/README.md) by
Wikipedia contributors. They contained 3,559,279,376 tokens on 6,249,159 pages.
Keep alphabetic words of two or more letters and Collections of two or three
alphabetic words with capitalized ends, each seen on 128 or more pages,
preserving case. This gave 212,828 single words and 193,453 Collections.

As in the [initials study](../initials/README.md), compare first letters of
successive words to a single printed word. We supplied the letter rule. We
searched over both orders, gaps from one to eight positions and the two
positions surrounding the second spelling. Of 15,083 different equalities
observed, 7,639 occurred in the winning arrangement `X ( Y )` with X the longer
Collection. The opposite order gave 1,648. Count any one equality only once per
arrangement.

Now allow words and Collections in either role and **forbid** the initials
match, even across case. Can we find two other spellings naming the same thing?
In the strict search both must have at least four letters and share neither a
word nor a three-letter run, even after folding case and removing spaces. This
also rules out exact two- and three-letter initials automatically. Longer
abbreviations and similar spellings can survive.

### Check the choices against editorial links

Use separate [2026 English Wikipedia pages](../corpus/links/README.md) only for
evaluation. A pair is checkable when all links for each spelling in a split
resolve to one destination apiece, with witnesses on different articles after
removing repeated paragraphs. Count an agreement when those two destinations
match. Participation is selective. Links can send related meanings to one page
and similar meanings to different pages. The test uses fresh pages from the same
encyclopedia and the **same frozen predictions** as development. Choose the
partner seen on the most pages, abstaining on ties or no evidence. The first row
simply reads the initials and checks that the spelling exists. All rows exclude
shared words.

| Choose the second spelling               |  Offers | Development agreements / checkable | Test agreements / checkable |
| ---------------------------------------- | ------: | ---------------------------------: | --------------------------: |
| First letters only                       | 157,575 |                        142 / 7,309 |                 162 / 7,526 |
| First letters in the winning arrangement |   7,603 |                          142 / 615 |                   160 / 666 |
| Arrangement alone, no shared word        | 162,442 |                        426 / 6,718 |                 481 / 7,470 |
| Strict, forbid initials                  | 140,199 |                        139 / 5,604 |                 147 / 6,433 |
| Strict, reverse the punctuation          |   8,730 |                            0 / 425 |                     1 / 485 |
| Strict, each wins in both written orders |   1,354 |                           37 / 156 |                    38 / 147 |
| Also require two articles per order      |   1,106 |                           35 / 126 |                    35 / 119 |
| Also require five articles per order     |     517 |                            23 / 49 |                     19 / 45 |

The last three rows count each pair once and require separate articles
witnessing the two orders. The 38 agreements covered 38 destinations. Among the
147 checked pairs, 89 were checkable for the first time and 27 of those agreed.
Only 11 pairs had neither destination among eligible development links, five
agreeing. The strongest by support in the less common order was `Sakha Republic`
and `Yakutia` (121 and 61 articles). The strongest disagreement was
`German Air Force` and `Luftwaffe` (85 and 31).

Even `Count` and `Graf` agreed, with no letter in common. Only seven such pairs
were checkable, three agreeing. Among pairs sharing no **two-letter run**, 23 of
106 agreed. Requiring two or more held-out articles for each spelling reduced
the full 38/147 to 7/48. Nine of 58 rechecked pairs changed at least one
destination since development.

Looking up X from Y in the same observations of `X ( Y )` is different from
seeing `Y ( X )`. Where both searches of the same observations chose each other
but the printed order never changed, only 20 of 1,108 checks agreed. Even among
directed guesses with at least ten supporting page counts across the two orders,
agreement was 12/464 for just one order and 63/240 for both. The latter can
count a page once per order. These are different populations and do not
establish that exchanging the words caused the difference.

## Find partners on separate pages

Treat each spelling as one position. Read two places left and two right on 64
different pages per spelling. Count a pair of alphabetic neighbours shared with
the same two positions, once per pair. Retain pairs shared by 2 to 16 spellings.
Exclude shared words in the candidate spellings and any overlap between the two
sets of 64 pages. Offer a partner only for a unique highest positive count.

On test this yielded 87 agreements in 8,315 checks of 123,572 guesses. Under the
strict spelling rule just **2 of 7,829** checks agreed, from 114,115 guesses
among 394,778 eligible spellings. Even with perfect information about the links,
only 976 eligible spellings had any possible corroborated answer. Among the
2,246 checked guesses whose two spellings never appeared together on _any_
training page there were zero agreements.

The two agreements illustrate the limit of this check. `Ordzhonikidze` and
`Vladikavkaz` both pointed to the page for Vladikavkaz. `Diliman` and `Cubao`
both pointed to Quezon City. Each of their two matching neighbour pairs
contained `Quezon` at +2. Sharing a destination can mean sharing a larger
context. Neither agreement had two distinct witness articles per spelling.

Ten different pairs supported `Leo Varadkar` and `Brian Cowen`, including
`Irish Taoiseach ___` and `Taoiseach ___ said`. All ten contained `Taoiseach`.
Their development references differed. In 87,771 of 109,101 strict guesses with
multiple supporting pairs, removing one word erased all support. Repeated
evidence for one role can look like many independent reasons.

### What if we supply two rivals?

Which of two spellings linked to different destinations in **one paragraph**
shares a destination with a spelling from another article? There were 3,416
strict test choices with disjoint samples on the two possible assignments.
Matching neighbour pairs gave 109 wins, 3,299 ties and 8 losses, or 51.48% with
half credit per tie. On observations with both windows complete, the near four
positions gave 51.33% and those seven and eight places away gave 50.66%. Simply
choosing the rival seen on more training pages gave 67.13%. Choosing the one
sharing more training articles with the query gave 79.80%.

Repeat the comparison **removing every training article containing two of the
three spellings**. Start afresh from all choices, require 32 surviving
observations per spelling and lift the ceiling of 16 occupants. For each pair of
neighbours require both in one observation. The 4,088 strict test choices
concern 438 different query destinations.

| Count shared neighbours                 |    Dev |   Test | Test, equal weight per destination |
| --------------------------------------- | -----: | -----: | ---------------------------------: |
| Pairs at identical positions            | 61.63% | 62.17% |                             59.70% |
| Pairs ignoring positions                | 62.29% | 62.44% |                             60.50% |
| Pairs in reflected positions            | 50.13% | 50.50% |                             50.37% |
| Individual words at identical positions | 64.52% | 64.95% |                             62.23% |
| Individual words ignoring positions     | 65.64% | 67.71% |                             65.00% |

Match the rivals on capitalization, word count and similar lengths and
exposures. Among 477 remaining choices the first three scores were 57.34%,
57.44% and 52.20%. Shared neighbourhoods help. Exact positions gave no
consistent gain over simply finding the same words nearby. There were only 28
choices sharing no letters with either rival and 24 with neither destination
seen among eligible development links. When assigning **two** queries to the
same two rivals, a preference for more frequent spellings cancels. Aligned pairs
gave 48.63% on 256 development cases and 70.51% on 78 test cases. Giving equal
weight to each pair of destinations changed these to 62.23% and 70.83%.

## Can the writer use a partner?

[Try the continuations](writing.md). On fresh pages, a partner found in both
written orders had already shown the next word in its right column 16.45% of the
time. An exchanged partner matched for exposure gave 10.90%. The left column
showed no such advantage. Simply combining the partner's observations with the
writer's own reduced exact next-word success from 12.19% to 10.81%.

[Write the missing order](reversal/README.md). After seeing `kaiju ( monster )`
the writer completed `monster (` with `kaiju )`. In an additional 451.6 million
tokens on different pages it supplied 358 exact full replies absent from
training, even after folding case. This took 773,366 attempts.
[Inspect all 263 successful prefixes](reversal/replies.tsv) and their sources.

[Original design](design.md) · [Evaluation protocol](protocol.md) ·
[Reproduction](reproduce.md) · [Development](dev.txt) · [Test](test.txt)

The [first forecasts](positions.sha256) preceded the development links. The
arrangement and further writing comparisons followed development. We
[froze the protocol, code and development scores](before.sha256) before opening
test for this study. Many choices share terms, pages and destinations. Treat the
counts as descriptive. Examples illustrate the outcomes and were selected after
scoring.
