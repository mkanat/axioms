# What survives changing the evidence?

These are checks on [the second round](README.md). The [plan](plan.md) specified
varying overlap, frequent original groups and the selection order. The
[supply check](supply.md) specified a common confirmation set.
[report.py](report.py) gives those results. The remaining checks in
[checks.py](checks.py), including tracing the loss of individual positions, are
exploratory.

## More books for proposing positions

Freeze the 224 sets of new words. Increase D from 1,256 books to 6,066 and then
12,031 books, always starting just after B. Use **the same final 15,351 books**
for confirmation in each row. This leaves 1,279,512,108 tokens to check the
predictions. Every column on the right counts successes on the same positions
within a row. The row with the smallest D has fewer confirmation books than
[the main comparison](README.md).

| Direction |      D tokens | Groups offering | Offers | Proposed partners | Other assignments, mean | B neighbors | D neighbors |
| --------- | ------------: | --------------: | -----: | ----------------: | ----------------------: | ----------: | ----------: |
| Following |   100,056,395 |             120 |  1,156 |               111 |                    79.5 |          94 |          98 |
| Following |   500,090,908 |             205 |  3,380 |               148 |                     117 |         152 |         155 |
| Following | 1,000,028,742 |             212 |  3,892 |                94 |                      79 |          97 |          92 |
| Preceding |   100,056,395 |             136 |  1,512 |               142 |                     108 |         144 |         151 |
| Preceding |   500,090,908 |             215 |  3,924 |               162 |                   123.5 |         163 |         171 |
| Preceding | 1,000,028,742 |             221 |  4,248 |               109 |                      74 |         103 |         103 |

At the same three sizes, using every donor's own quota gave 234 against 188.5 of
3,013 followers, 176 against 140.5 of 4,157, then 101 against 85 of 4,324. For
preceding words the counts were 258 against 192 of 3,239, 180 against 129 of
4,319 and 117 against 76 of 4,414.

Why do confirmations fall as D grows? Trace each of the original equal-quota
offers into the billion-token D. Count a position with the proposed recipient as
already seen even if another recipient has it too.

| Fate of the original position             | Followers | Of these, confirmed in final books | Predecessors | Of these, confirmed in final books |
| ----------------------------------------- | --------: | ---------------------------------: | -----------: | ---------------------------------: |
| Already seen with the proposed recipient  |       171 |                                 83 |          228 |                                 98 |
| Seen with another recipient only          |       202 |                                 10 |          266 |                                 14 |
| Lost a place among the donor's first five |       422 |                                  9 |          528 |                                 18 |
| Lost a place under the equal quota        |         1 |                                  0 |            0 |                                  0 |
| Still proposed                            |       360 |                                  9 |          490 |                                 12 |
| Total                                     |     1,156 |                                111 |        1,512 |                                142 |

So 83 of the 111 following positions confirmed in the final books also occurred
earlier as we increased D. They cease to be new predictions. Fewer confirmations
per offer need not mean the pair got worse. Some of the best-supported uses now
fail the very condition for a trial.

## Reuse of the original groups

The 224 disjoint sets of new words use just 110 original groups. One occurs 46
times. Excluding it leaves 145 confirmed followers against 111.5 of 992.
Excluding the five most reused originals leaves 115 groups with 109 against 82.5
of 760 followers and 129 against 108.5 of 912 predecessors.

Repeating the disjoint selection in 100 more digest orders yielded 211 to 228
sets. The margin per offer against the other assignments for followers was
positive 86 times, zero once and negative 13 times. It ranged from −1.46 to 3.80
percentage points, with median 1.12. For predecessors all margins were positive,
from 1.01 to 5.28 points, with median 3.19. Using **all 551 overlapping sets**
gave 417 against 376 of 3,028 followers, and 590 against 471 of 4,312
predecessors. Direct B neighbor comparisons reached 438 and 605. These are
different uses of much the same evidence.

## Does the original pairing matter?

Keep the same 410 original groups. Choose different partners for their words.
First keep the same 224 sets of new words too. Each of the two original groups
now makes its own suggestion. Average the two numbers of confirmations, sharing
credit on ties. Then try reselecting the sets. Start from all 1,652 eligible
alignments, require two unique assignments in agreement, and repeat the disjoint
selection in the original digest order. Each rule gets its own pool of new words
for this second comparison.

| Pairing at the first step             | Fixed followers /1,156 | Fixed predecessors /1,512 | Reselected sets | Reselected followers vs other two, mean | Reselected predecessors vs other two, mean |
| ------------------------------------- | ---------------------: | ------------------------: | --------------: | --------------------------------------: | -----------------------------------------: |
| Original narrow utterances as a share |                    162 |                       211 |             224 |                       162 vs 127 /1,156 |                        211 vs 170.5 /1,512 |
| Raw narrow utterance count            |                 161.25 |                       211 |             216 |                     159 vs 126.5 /1,144 |                          205 vs 174 /1,508 |
| Similar counts in A                   |                  146.5 |                       196 |             221 |                       152 vs 135 /1,136 |                        152 vs 146.5 /1,400 |
| Similar counts in B                   |                    141 |                     200.5 |             244 |                       167 vs 156 /1,304 |                        195 vs 197.5 /1,616 |
| Letters in order                      |                 144.17 |                    178.25 |             160 |                          121 vs 99 /960 |                        151 vs 138.5 /1,208 |
| Same signed neighbors in A            |                    155 |                     198.5 |             226 |                     159 vs 137.5 /1,172 |                        200 vs 189.5 /1,612 |
| Same signed neighbors in B            |                    158 |                       206 |             225 |                       155 vs 129 /1,176 |                        208 vs 166.5 /1,500 |
| Opposite signs in B                   |                  144.5 |                     179.5 |             224 |                       156 vs 142 /1,180 |                          177 vs 196 /1,628 |

Finally assign each original group one of the three pairings by digest, reusing
it consistently everywhere that group occurs. Reselect the sets for each of
1,000 such draws. Four reached the original advantage on followers of 3.03
percentage points. Five reached the original advantage on predecessors of 2.68
points. These checks condition on the original choice of the 410 groups, already
selected for their narrow utterances. The draws show sensitivity to altering
those particular links. They cannot identify the underlying cause or give a test
across independent samples of English.

## How direct could the evidence have been?

Allow **any** immediate left and right neighbors, including identical endpoints,
and pool A with B. No group survives a requirement of zero shared frames. Of 448
proposed pairs 444 share at least one frame, as do 882 of the 896 other pairs.
All six exchanges have this support in each of the three groups where readers
saw close concepts.

| Selection on the same 224 sets                          | Followers /1,156 | Predecessors /1,512 | Grammatical /448 | Close /448 |
| ------------------------------------------------------- | ---------------: | ------------------: | ---------------: | ---------: |
| Proposed pairings                                       |              162 |                 211 |              138 |          3 |
| Count shared frames, all widths                         |           135.33 |              200.17 |           150.33 |          2 |
| Shared frames divided by distinct frames of either word |              148 |                 208 |              137 |          2 |

The [original exclusion](plan.md) really does remove the two more restrictive
forms of evidence on all six exchanges. We cannot claim to have found relations
between words lacking all direct positional connections.

## Can we check the interpretation of Mobility?

Use the [readings](reading.md) solely as an after-the-fact comparison. Remove
any offered donor position visible in its own passage, four followers and two
predecessors. There is one proposed recipient per offer and two others. Pool the
two others here. A grammatical exchange means both readers said yes for both
swaps of the marked word forms.

| Recipient   | Exchange judged grammatical | Followers confirmed | Predecessors confirmed |
| ----------- | --------------------------- | ------------------: | ---------------------: |
| Proposed    | Yes                         |            74 / 348 |               80 / 453 |
| Proposed    | Other                       |            88 / 804 |            130 / 1,057 |
| Alternative | Yes                         |            63 / 445 |              108 / 690 |
| Alternative | Other                       |         188 / 1,859 |            233 / 2,330 |

As a separate diagnostic, choosing the assignment with the most grammatical
exchanges for the complete original offers would yield 162.33 and 216
confirmations. There is a unique choice in only 123 groups, a two-way tie in 28
and a three-way tie in 73. No such information went into the proposals.
Grammatical exchange in a single pair of passages is useful evidence for
occupying a later position. It says little here about shared concepts.

## Other possible sources of confirmation

- Requiring every new word's D frequency to be within a factor of two of the
  others leaves just **five** groups. Of 44 offers in each direction the
  proposed partners give eight against eight following, eight against five
  preceding. Equal quotas by themselves cannot rule out effects of unequal word
  frequencies.
- Require two books **and** two distinct windows around the confirmed position,
  taking up to four tokens on each side inside its paragraph. There are 160
  against 123.5 following and 204 against 163.5 preceding. Requiring
  confirmation in each half of E by book count gives 120 against 91 and 160
  against 118. Reprinted material can still occur in both halves.

## Independent recount

A separate agent reconstructed the source tokens and boundaries against the
indexes, including 14,632,040 tokens in A and 2,379,580,332 in the PG-19
training books. It recovered the 410 original groups from 365,909 utterance
frames, all 345,454 signed observations in B, the eligible assignments,
agreement and disagreement selections, and the narrow local inventories. It
recounted the 15,833 D offers across the 551 agreements, the larger D offers for
the 224 primary sets, and 57,933 and 145,057 distinct signed queries in the two
confirmation blocks for these checks. It also checked the primary comparison
rules, 894 displays and both readings of all 1,338 displayed pairs. The recounts
agreed. The independent scripts were temporary. The
[reproduction commands](README.md#trace-and-reproduce) use the study code and
the saved reader responses.
