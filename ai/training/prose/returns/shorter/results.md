# What happened when we changed the origin?

[The writer and a worked example](README.md) ·
[Predictions before testing](freeze.md) · [Reading the tables](tables.md)

**The extra decisions helped at six positions.** Across the reserved articles
they gained 1,449 exact replies and lost 710 relative to the earlier support
rule. Most of the gain came from confirming a proposed return using different
articles. Searching again from a shorter ending added 345 wins and 278 losses
after those confirmations.

**When to ask again mattered.** Repeating the new decision every six positions
left a net gain of 36 at twelve and a loss of 237 at twenty-four. Requiring
agreement through three positions beyond the returned phrase and writing that
far gave 240 extra exact answers at twelve. Of those, 38 net came from the
timing change with the same agreement requirement. At twenty-four the net gain
was 20 and became a loss of 77 when the ten most improved articles were omitted.

Here `combined` means earlier support plus these two additions. The separate
[multi-rule comparison](../../combined/plan.md) uses its own fixed set of votes.
X denotes the expression found in the prompt, Y the corresponding expression in
the chosen training passage and Z the expression in another article. The letters
D and E stand for the stretches before and after the proposed return.
[The notation](README.md#what-the-writer-learns) gives the positions.

## What changed at six positions?

We used [English Wikipedia](../../../corpus/links/README.md), 3,391,170,214
training positions in 48,642,388 paragraphs. Each nonempty opening is a request.
Only the visible paragraph and training text are available to the writer. Links,
remaining lengths and later author text enter only after writing. Unless
indicated, scores require six **real** positions. We count exactly matching
case-folded continuations. Another wording could be good English and still score
zero.

In paired counts `+a / −b`, a is correct only with the change and b only without
it. A leading count before the dot gives the comparison size. On disagreements
the rest missed on both sides. The primary comparison adds both decisions to the
previous writer.

| Openings and exact replies                     |               Development |                      Test |
| ---------------------------------------------- | ------------------------: | ------------------------: |
| All openings                                   |                34,488,176 |                34,462,828 |
| Openings with six real positions left          |                31,573,483 |                31,567,164 |
| Literal One correct                            |                 1,889,376 |                 1,933,264 |
| All unrestricted One transfers against literal |         +13,672 / −20,424 |         +13,456 / −21,083 |
| Previous support against literal               |          +10,141 / −2,020 |           +9,932 / −2,433 |
| Both additions against previous support        |      +1,418 / −581 = +837 |      +1,449 / −710 = +739 |
| Combined writer against literal                | +11,559 / −2,601 = +8,958 | +11,381 / −3,143 = +8,238 |
| Combined writer correct                        |                 1,898,334 |                 1,941,502 |

| Additional transfers after the prior writer declined |            Development |                     Test |
| ---------------------------------------------------- | ---------------------: | -----------------------: |
| Issued on all cuts                                   |                 23,969 |                   25,120 |
| Changed the next Mass, including End                 | 10,147 · +2,599 / −908 | 10,535 · +2,607 / −1,002 |
| Changed up to six, including End                     | 23,676 · +1,513 / −639 |   24,876 · +1,567 / −764 |
| Changed when six real positions remained             | 22,236 · +1,418 / −581 |   23,408 · +1,449 / −710 |
| Six real positions left, both missed on a change     |                 20,237 |                   21,249 |
| Recipient articles with a net gain or loss at six    |              466 / 263 |                473 / 304 |
| Net after deleting ten most improved articles        |                    660 |                      574 |

Most openings never reach this procedure. An added transfer can even keep the
old six spellings, for example where replacing a Collection changes only the
part beyond the sixth position. For the two decisions considered independently,
a confirmation can overlap a new proposal, and they can disagree. Give
confirmation priority.

| Six real positions remaining                                      |            Development |                   Test |
| ----------------------------------------------------------------- | ---------------------: | ---------------------: |
| Confirming the longer proposal                                    | 17,937 · +1,012 / −393 | 19,078 · +1,104 / −432 |
| Of those, exactly one site at W                                   |    7,091 · +593 / −254 |    7,540 · +670 / −284 |
| Of those confirmations, exactly one vote for the winning transfer |   14,526 · +801 / −315 |   15,263 · +904 / −335 |
| Of those confirmations, accepted solely by counting opportunities |     2,382 · +124 / −55 |     2,599 · +177 / −75 |
| Choosing a new proposal after confirmations                       |    4,568 · +406 / −188 |    4,547 · +345 / −278 |
| Of those, no original marked winner                               |    4,036 · +368 / −177 |    3,996 · +302 / −264 |
| Choosing a new proposal without confirmations                     |    5,118 · +587 / −197 |    5,180 · +596 / −282 |

| Sensitivity to repeated text and reuse         |            Development |                   Test |
| ---------------------------------------------- | ---------------------: | ---------------------: |
| First changed six per recipient article        |    8,517 · +338 / −187 |    8,443 · +357 / −208 |
| First changed six per physical return position |   15,541 · +648 / −349 |   16,314 · +642 / −424 |
| First changed six per source article           |   13,654 · +541 / −316 |   14,023 · +545 / −370 |
| Outside first paragraphs                       |   19,309 · +984 / −501 | 20,323 · +1,058 / −606 |
| No shared paragraph or 32-position run         | 20,857 · +1,156 / −339 | 21,709 · +1,118 / −406 |
| Issued six absent from training                |   15,935 · +642 / −377 |   16,521 · +683 / −423 |
| Both previous conditions                       |   14,920 · +509 / −212 |   15,322 · +484 / −217 |
| X contains an unknown Mass                     |         158 · +34 / −0 |          106 · +6 / −0 |

An issued six is new if the complete sequence occurs nowhere within a training
paragraph. This can include familiar pieces. Conditioning on the **author's**
six being new would force the literal writer's number of exact matches to zero.
The output-based comparison above allows genuine losses. Even excluding
32-position runs leaves shorter patterns and other articles on the same topic.
These checks limit how much a single example can count. They do not establish
independence.

## How much evidence does a return give?

A return in one article answers whether a movement has been observed. It gives
no count of alternatives at the second position. The next comparisons begin with
the same unfiltered longer proposals that failed the previous writer's checks. A
proposal can enter several rows. For each proposal, count outside articles once
per condition. Multiple occurrences on one article can support both Z and Y.

| On longer proposals left unchanged by support       |              Development |                     Test |
| --------------------------------------------------- | -----------------------: | -----------------------: |
| Z returns at h after the same D                     | 80,434 · +1,408 / −2,322 | 82,673 · +1,489 / −2,192 |
| At most one article in ten returns Z there          |   55,533 · +231 / −1,382 |   55,777 · +209 / −1,293 |
| More than half return Z there                       |      6,100 · +630 / −219 |      6,810 · +732 / −234 |
| More than half, and none has Y there                |       3,323 · +440 / −51 |       3,667 · +529 / −70 |
| Majority at the earlier distance, with Z ahead of Y |       2,234 · +344 / −40 |       2,498 · +478 / −67 |
| Y at least as frequent as the return of Z           |     14,958 · +157 / −934 |     14,827 · +163 / −815 |
| Only the shifted origin had a witness               |  140,627 · +697 / −3,813 |  141,668 · +627 / −3,780 |
| Of those, the whole origin was proposed text        |   91,815 · +478 / −2,516 |   92,964 · +468 / −2,520 |

Does the difference survive holding some opportunities alike? Match the requests
on the
[visible alignment and vote characteristics](method.md#how-to-read-a-score). Use
different recipient articles, once per comparison. Compare a majority against
**at most half**, including returns seen more often than one in ten. Holding the
last three spellings identical as well leaves very little evidence.

| Matched recipient articles                    |       Development |              Test |
| --------------------------------------------- | ----------------: | ----------------: |
| Majority                                      | 1,090 · +85 / −13 | 1,109 · +89 / −20 |
| At most half                                  | 1,090 · +16 / −33 | 1,109 · +26 / −34 |
| Majority, also matching the last three Masses |      27 · +1 / −0 |      33 · +4 / −0 |
| At most half, also matching the last three    |      27 · +2 / −0 |      33 · +0 / −0 |

Shortening has another cost. The earlier position can be informative about a
recurrence, while the words around that recurrence come from the wrong
paragraph. Compare each alternative against literal One, then against the
unchanged training site it actually selected where indicated.

| After shortening to T, before any further checks        |                Development |                       Test |
| ------------------------------------------------------- | -------------------------: | -------------------------: |
| Choose placement first, with different Zs               | 183,888 · +1,398 / −22,488 | 186,417 · +1,447 / −22,645 |
| Same, compared with its own unchanged source            |    183,888 · +2,065 / −371 |    186,417 · +2,032 / −379 |
| Choose reply first, with different Zs at that placement | 112,609 · +1,460 / −13,588 | 112,925 · +1,515 / −13,362 |
| Require different Zs supporting that very reply         |   28,149 · +1,349 / −3,384 |   28,381 · +1,420 / −3,365 |

## Was it the proposed position?

Hold the earlier Collection fixed and look for it in the author's text. Keep
only cases with room for both widths and the two neighboring positions in the
hidden text. Count complete Collections even beyond position six. X and Y can
both match if one starts with the other.

| Same additions, complete Collections                            |         Development |                Test |
| --------------------------------------------------------------- | ------------------: | ------------------: |
| Enough room, h greater than zero                                |              13,965 |              14,650 |
| X one position earlier                                          |                 148 |                 136 |
| X at h                                                          |               2,594 |               2,701 |
| X one position later                                            |                 137 |                 166 |
| Y at h                                                          |                 782 |                 814 |
| X and Y at h                                                    |                  34 |                  31 |
| Y alone, over all additions with six real positions             |   1,257 · +0 / −366 |   1,329 · +1 / −419 |
| Neither complete X nor Y, all additions with six real positions | 17,006 · +14 / −169 | 17,912 · +14 / −248 |

Keep the selected proposals fixed. Here positive counts favor the added
substitution over the indicated control. Prepending and inserting are
deliberately weak controls for concatenation. The unchanged donor and especially
literal One are stronger tests.

| Changing one thing about the added transfers  |            Development |                   Test |
| --------------------------------------------- | ---------------------: | ---------------------: |
| Leave the original source words intact        | 22,505 · +1,512 / −385 | 23,625 · +1,513 / −432 |
| Prepend X to them                             |   22,505 · +1,560 / −0 |   23,625 · +1,576 / −0 |
| Insert X at h, retaining Y                    |   22,505 · +1,175 / −0 |   23,625 · +1,181 / −0 |
| Move X one position                           |   22,505 · +1,560 / −5 |   23,625 · +1,577 / −0 |
| Take X from one position later in the opening |   22,505 · +1,560 / −6 |   23,625 · +1,576 / −6 |
| Take X from the start of the opening          |   22,505 · +1,298 / −9 |  23,625 · +1,285 / −12 |

## How long did the advantage last?

Feed back the words actually written. Compare against the previous writer asking
again after six positions, except in the first row where both ask after one.
Each continuation starts at a paragraph cut and must be correct through the
whole stated length. Once a choice disagrees, the exact match has failed and
scoring can stop. The live writer can continue after mistakes.
[The continuation study](continue.md) describes the comparisons.

If the last words of the new opening now include X, an exact search may find
different sources. A possible way to resume is to reach three unchanged
positions of E first. For an addition that would change the original reply,
write through the larger of six and h + width(X) + 3. Require the actual source
and recorded witnesses to agree after the substitutions through that point. If
they do not, keep the previous writer. Compare this with merely requiring that
same agreement and asking again after six. An earlier agreed End always stops
the continuation.

| Net change in exact continuations                        | Development 6 / 12 / 18 / 24 |     Test 6 / 12 / 18 / 24 |
| -------------------------------------------------------- | ---------------------------: | ------------------------: |
| Ask after every position                                 |    −179 / −528 / −494 / −544 | −424 / −863 / −868 / −879 |
| Ask after every six                                      |      +837 / +56 / −80 / −170 |  +739 / +36 / −131 / −237 |
| Stay with the same paragraph                             |       +837 / +116 / −5 / −75 |    +739 / +161 / −9 / −98 |
| Also replace later Y occurrences                         |       +837 / +118 / +3 / −71 |   +739 / +180 / +29 / −84 |
| Commit through three positions after X                   |      +837 / +63 / −71 / −157 |  +739 / +60 / −110 / −222 |
| Require agreement through those positions, ask after six |     +633 / +233 / +130 / +81 |   +577 / +202 / +97 / +11 |
| Require agreement and commit through them                |     +633 / +253 / +148 / +99 |  +577 / +240 / +118 / +20 |
| Require agreement through twelve and commit twelve       |    +166 / +173 / +136 / +100 | +157 / +199 / +151 / +112 |

| Require agreement through three after X              | Development |        Test |
| ---------------------------------------------------- | ----------: | ----------: |
| Eligible openings at twelve                          |  28,781,457 |  28,790,146 |
| Against the prior writer at twelve                   | +376 / −123 | +433 / −193 |
| Against the same requirement and an earlier decision |    +27 / −7 |    +43 / −5 |
| Articles up and down at twelve                       |    104 / 53 |    124 / 72 |
| Net after dropping ten best articles at twelve       |         146 |         136 |
| No shared paragraph or 32-position run, twelve       |  +246 / −55 |  +229 / −56 |
| Against the prior writer at twenty-four              |  +140 / −41 | +169 / −149 |
| Articles up and down at twenty-four                  |     29 / 15 |     42 / 40 |
| Net after dropping ten best articles at twenty-four  |          −9 |         −77 |

## Do linked subjects follow the displacement?

Use [editorial references](links.md) only as outcomes. For an author's linked
display following X, ask whether the source link at the adjusted position points
to the same destination. If X is wider than Y by two, look two earlier in the
source. In D, no shift is warranted. For the 24-position test stay with the same
source regardless of how the live writer would continue. This tests positional
correspondence. Missing labels count as no match. A shared destination can be
useful evidence about Meaning, although editors can choose different targets or
no link at all.

Read each entry below as the number of eligible linked displays, followed by
destinations recovered at the proposed position and at the control position. For
E this compares displacement with no displacement. For D the proposed position
stays put. The first three tables use unequal widths. A dash indicates that the
source table has no such row.

After the return the advantage depended on direction. Through position six the
adjusted origin recovered 87 destinations against two for the control when X was
narrower than Y, and 41 against 60 when X was wider. Of the 128 matches over
both directions, 124 have the same displayed wording. A link can confirm that an
alignment reached the right subject without teaching us how to name that subject
in other words.

| Link starts in E6 |       Development |              Test |
| ----------------- | ----------------: | ----------------: |
| unrestricted      | 7,078 · 144 / 311 | 7,041 · 166 / 338 |
| declined          |  5,840 · 68 / 235 |  5,761 · 40 / 287 |
| support           |     950 · 70 / 74 |    974 · 110 / 51 |
| added             |       347 · 8 / 4 |     371 · 18 / 11 |
| confirmation      |       288 · 6 / 2 |      306 · 16 / 0 |
| proposal          |        59 · 2 / 2 |       65 · 2 / 11 |
| combined          |   1,297 · 78 / 78 |  1,345 · 128 / 62 |

| Link starts in E24 |             Development |                    Test |
| ------------------ | ----------------------: | ----------------------: |
| unrestricted       | 150,952 · 1,550 / 3,920 | 148,999 · 1,523 / 3,793 |
| declined           |   128,197 · 689 / 3,440 |   126,478 · 598 / 3,360 |
| support            |      18,512 · 778 / 423 |      17,844 · 782 / 359 |
| added              |        6,042 · 120 / 75 |       6,360 · 168 / 103 |
| confirmation       |         4,243 · 83 / 57 |        4,677 · 143 / 74 |
| proposal           |         1,799 · 37 / 18 |         1,683 · 25 / 29 |
| combined           |      24,554 · 898 / 498 |      24,204 · 950 / 462 |

| Link starts in D |         Development |                Test |
| ---------------- | ------------------: | ------------------: |
| unrestricted     | 15,085 · 1,357 / 28 | 14,820 · 1,337 / 25 |
| declined         |   13,810 · 999 / 22 |   13,470 · 952 / 14 |
| support          |     1,154 · 320 / 6 |     1,152 · 312 / 9 |
| added            |        198 · 61 / 1 |       274 · 100 / 3 |
| confirmation     |        121 · 38 / 0 |        198 · 73 / 2 |
| proposal         |         77 · 23 / 1 |         76 · 27 / 1 |
| combined         |     1,352 · 381 / 7 |    1,426 · 412 / 12 |

| From the combined writer on E6 |     Development |             Test |
| ------------------------------ | --------------: | ---------------: |
| unequal                        | 1,297 · 78 / 78 | 1,345 · 128 / 62 |
| wider                          |   810 · 30 / 74 |    819 · 41 / 60 |
| narrower                       |    487 · 48 / 4 |     526 · 87 / 2 |
| unequal_room                   | 1,193 · 78 / 78 | 1,257 · 128 / 62 |
| unequal_both_linked            |       6 · 0 / 6 |        6 · 0 / 3 |
| unequal_different              |   1,140 · 3 / 2 |    1,158 · 4 / 0 |
| unequal_different_linked       |               — |        3 · 0 / 0 |
| unequal_first                  | 1,008 · 45 / 37 |  1,026 · 66 / 30 |
| unequal_clear                  | 1,239 · 75 / 71 | 1,291 · 112 / 56 |
| unequal_confirmed              | 1,115 · 66 / 78 | 1,170 · 114 / 54 |

| From the combined writer on E24 |        Development |               Test |
| ------------------------------- | -----------------: | -----------------: |
| unequal                         | 24,554 · 898 / 498 | 24,204 · 950 / 462 |
| wider                           | 19,014 · 401 / 446 | 18,618 · 441 / 409 |
| narrower                        |   5,540 · 497 / 52 |   5,586 · 509 / 53 |
| unequal_room                    | 20,577 · 889 / 498 | 20,209 · 944 / 462 |
| unequal_both_linked             |       98 · 12 / 19 |      117 · 25 / 22 |
| unequal_different               |   23,153 · 26 / 29 |   22,806 · 28 / 15 |
| unequal_different_linked        |         68 · 0 / 2 |         65 · 0 / 0 |
| unequal_first                   | 16,008 · 262 / 147 | 15,772 · 271 / 147 |
| unequal_clear                   | 23,137 · 657 / 365 | 22,629 · 705 / 282 |
| unequal_confirmed               | 20,637 · 719 / 446 | 20,378 · 817 / 394 |

### Can the same written expression point to the right subject?

Restrict attention to cases with linked displays of equal Mass and other
training articles for comparison. The first three numbers give the available
cases, then matches on the aligned donor versus the first other article. The
last three use cases with a strict majority elsewhere and compare donor with
majority. These questions select only positions where both displays were linked.
The same display can recur in many overlapping cuts. The `first` comparison
keeps one use of a recipient position.

| Equal displays in six with varied destinations elsewhere |                                   Development |                                          Test |
| -------------------------------------------------------- | --------------------------------------------: | --------------------------------------------: |
| unrestricted                                             | 3,732 · 3,547 / 2,283 · 3,155 · 3,042 / 2,782 | 3,495 · 3,328 / 2,154 · 2,872 · 2,773 / 2,567 |
| declined                                                 |     1,326 · 1,243 / 853 · 1,108 · 1,056 / 928 |     1,363 · 1,276 / 918 · 1,114 · 1,054 / 966 |
| support                                                  | 2,321 · 2,230 / 1,383 · 1,977 · 1,920 / 1,801 | 2,012 · 1,932 / 1,173 · 1,648 · 1,609 / 1,502 |
| added                                                    |              163 · 144 / 77 · 133 · 129 / 115 |             204 · 199 / 110 · 173 · 173 / 161 |
| combined                                                 | 2,484 · 2,374 / 1,460 · 2,110 · 2,049 / 1,916 | 2,216 · 2,131 / 1,283 · 1,821 · 1,782 / 1,663 |

| Equal displays in all24 with varied destinations elsewhere |                                   Development |                                          Test |
| ---------------------------------------------------------- | --------------------------------------------: | --------------------------------------------: |
| unrestricted                                               | 9,216 · 8,817 / 5,513 · 7,681 · 7,448 / 6,797 | 8,683 · 8,330 / 5,340 · 7,188 · 6,982 / 6,440 |
| declined                                                   | 2,625 · 2,495 / 1,639 · 2,141 · 2,077 / 1,809 | 2,711 · 2,563 / 1,793 · 2,211 · 2,112 / 1,926 |
| support                                                    | 6,286 · 6,034 / 3,753 · 5,266 · 5,107 / 4,747 | 5,553 · 5,365 / 3,378 · 4,592 · 4,490 / 4,156 |
| added                                                      |             479 · 446 / 217 · 420 · 402 / 384 |             597 · 575 / 277 · 530 · 525 / 495 |
| combined                                                   | 6,765 · 6,480 / 3,970 · 5,686 · 5,509 / 5,131 | 6,150 · 5,940 / 3,655 · 5,122 · 5,015 / 4,651 |

| Equal displays in E6 with varied destinations elsewhere |                       Development |                              Test |
| ------------------------------------------------------- | --------------------------------: | --------------------------------: |
| unrestricted                                            | 959 · 913 / 657 · 850 · 819 / 756 | 863 · 840 / 599 · 774 · 756 / 697 |
| declined                                                | 215 · 203 / 129 · 177 · 172 / 139 | 245 · 235 / 180 · 220 · 210 / 193 |
| support                                                 | 718 · 687 / 512 · 649 · 626 / 600 | 582 · 569 / 392 · 519 · 511 / 472 |
| added                                                   |       34 · 30 / 18 · 30 · 27 / 23 |       55 · 55 / 35 · 50 · 50 / 46 |
| combined                                                | 752 · 717 / 530 · 679 · 653 / 623 | 637 · 624 / 427 · 569 · 561 / 518 |

| Equal displays in E24 with varied destinations elsewhere |                                   Development |                                          Test |
| -------------------------------------------------------- | --------------------------------------------: | --------------------------------------------: |
| unrestricted                                             | 6,443 · 6,183 / 3,887 · 5,376 · 5,225 / 4,771 | 6,051 · 5,842 / 3,785 · 5,090 · 4,965 / 4,570 |
| declined                                                 |   1,514 · 1,455 / 915 · 1,210 · 1,193 / 1,020 | 1,593 · 1,522 / 1,055 · 1,317 · 1,268 / 1,153 |
| support                                                  | 4,683 · 4,491 / 2,882 · 3,938 · 3,813 / 3,546 | 4,123 · 4,002 / 2,597 · 3,463 · 3,392 / 3,126 |
| added                                                    |             350 · 332 / 158 · 317 · 300 / 292 |             448 · 431 / 202 · 407 · 402 / 380 |
| combined                                                 | 5,033 · 4,823 / 3,040 · 4,255 · 4,113 / 3,838 | 4,571 · 4,433 / 2,799 · 3,870 · 3,794 / 3,506 |

| Same Mass through 24, combined writer |                                   Development |                                          Test |
| ------------------------------------- | --------------------------------------------: | --------------------------------------------: |
| all                                   | 8,080 · 7,795 / 5,282 · 7,001 · 6,824 / 6,443 | 7,356 · 7,146 / 4,852 · 6,328 · 6,221 / 5,848 |
| varied                                | 6,765 · 6,480 / 3,970 · 5,686 · 5,509 / 5,131 | 6,150 · 5,940 / 3,655 · 5,122 · 5,015 / 4,651 |
| varied_first                          | 2,261 · 2,156 / 1,366 · 1,896 · 1,836 / 1,734 | 2,084 · 2,009 / 1,309 · 1,756 · 1,715 / 1,609 |
| varied_clear                          | 5,036 · 4,820 / 2,980 · 4,320 · 4,174 / 3,949 | 4,470 · 4,309 / 2,682 · 3,777 · 3,685 / 3,459 |
| varied_confirmed                      | 5,337 · 5,168 / 3,432 · 4,600 · 4,508 / 4,263 | 4,938 · 4,785 / 3,173 · 4,206 · 4,150 / 3,872 |

The last table gives all requests, complete returns of X and those with a
matching link span, links at the position, shared destinations and the subset
with different displayed wording, then shared destinations one position earlier
and later. Evidence for an alternate name is very sparse.

| Alternate names and repeated displays |                                   Development |                                          Test |
| ------------------------------------- | --------------------------------------------: | --------------------------------------------: |
| all                                   | 118,302 · 27,767 / 72 · 7,975 · 1 / 1 · 0 / 0 | 120,164 · 27,218 / 55 · 7,711 · 1 / 1 · 2 / 1 |
| direct                                |          3,720 · 15 / 0 · 605 · 0 / 0 · 0 / 0 |          3,793 · 15 / 0 · 602 · 1 / 1 · 0 / 1 |
| direct_inside                         |          2,636 · 13 / 0 · 371 · 0 / 0 · 0 / 0 |           2,630 · 9 / 0 · 379 · 0 / 0 · 0 / 1 |
| elsewhere                             |         1,985 · 653 / 0 · 117 · 1 / 1 · 0 / 0 |          1,871 · 564 / 0 · 94 · 0 / 0 · 2 / 0 |
| elsewhere_inside                      |          1,422 · 487 / 0 · 79 · 0 / 0 · 0 / 0 |          1,325 · 400 / 0 · 56 · 0 / 0 · 2 / 0 |

## Repeating the study

Use the [commands](reproduce.md) to repeat the study, check the published counts
without the corpus, or build a writer on local text. For a prepared corpus try

```bash
python3 -m ai.training.prose.returns.shorter.handoff --through 3 --trace \
    --limit 24 'the 2018 brentwood borough council election took place on 3 may'
```

The writer gets no indication that a return is coming. It can copy, substitute,
finish a paragraph or abstain. See the [table guide](tables.md) for every
reported column and the [development checks](dev/checks.txt) and
[test checks](test/checks.txt) for the audits.

The [issued files](test/issued.sha256) were sealed before scoring. The
[development](dev/ledgers.sha256) and [test](test/ledgers.sha256) records
include the later exposure measurements. Replays checked 1,684 development
openings and 1,749 reserved openings, including 230 reserved continuation
checks. Running `python3 -m ai.training.prose.returns.shorter.verify test`
checks the published counts without the raw corpus.
