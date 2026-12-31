# Development observations

These results guided later decisions. The first comparison, follow-up choices
and their timing are recorded in [the sequence of studies](studies.md). The
[complete tables](results/README.md) include failed conditions and paired gains
and losses.

The 71,624 development articles had 63,849 usable labels and 63,833 nonempty
pairs. All blank decisions were made, including on empty paragraphs. A paired
case here means the paragraph and the description were both present. Each paired
article gives one blank request and as many nonempty openings as the description
has Masses. All answers below are case-folded and include End.

## Can a paragraph supply a usable origin?

| Blank rule                                                                      | Exact first Mass | Exact whole description |
| ------------------------------------------------------------------------------- | ---------------: | ----------------------: |
| Most common short row anywhere                                                  |            3,754 |                   3,753 |
| Longest complete description visible in the paragraph, with the common fallback |           23,768 |                   7,969 |
| Highest-ranked single page                                                      |           36,049 |                  21,984 |
| Vote among pages with the longest agreement, `shared`                           |           36,447 |                  22,822 |
| Transfer a repeated interval on that single page                                |           38,309 |                  24,022 |
| Transfer after choosing the `shared` winner                                     |           38,560 |                  24,754 |
| Transfer before the vote, `repeated`                                            |           38,827 |                  25,002 |
| Require recovery in reverse                                                     |           38,793 |                  24,986 |
| Displace the chosen interval by one position where possible                     |           36,467 |                  22,667 |
| Include the next two shorter alignments without transfer                        |           37,030 |                  23,842 |
| Include those alignments with transfer, `wider`                                 |           39,943 |                  26,460 |
| [Selected broad rule](breadth/choices.tsv) without transfer                     |           38,791 |                  25,792 |
| Selected broad rule with transfer                                               |           42,771 |                  28,408 |

The original comparison changed whole recovery from 35.75% to 39.17%. It gained
2,316 and lost 136. For 53,644 answers absent even as a contiguous part of the
supplied paragraph, the change was from 18,750 to 20,467. Transferring after
choosing the earlier winner lost some of the benefit. Different prior
descriptions can become identical **after** the transfer, and this can alter
which answer wins.

The [strongest matched comparison](results/dev/breadth.blank.contrasts.tsv) on
development reached 40.41% and 44.50%. It gained 3,795 and lost 1,179. This uses
both the looser flank rule and a separate choice of source evidence. First keep
the candidates with the fewest missing repeated positions, then count one vote
per agreeing position in the paragraph alignment. The same criterion applies to
the transferred and unchanged alternatives. The unchanged comparison was also
the highest-scoring method restricted to whole unaltered short rows among the
alternatives we tested. Both choices used these same development outcomes.

## What happens on an individual transfer?

Keep each winning `repeated` donor fixed and undo its changes. In 8,893 cases
the spelling changes. Of those, 2,300 exactly match only after the exchange and
97 only before. Removing the ten most favorable
[description patterns](results/dev/concentration.tsv) still leaves a net gain of
1,778, with patterns identified by keeping the unchanged parts and the locations
of the changed intervals.

| [Changed cases](results/dev/moves.tsv)           | Opportunities | Only after | Only before |
| ------------------------------------------------ | ------------: | ---------: | ----------: |
| One exchange of equal widths                     |         5,783 |      1,968 |          31 |
| One longer incoming interval                     |         1,956 |        128 |          53 |
| One shorter incoming interval                    |           698 |        123 |          13 |
| Several disjoint exchanges                       |           456 |         81 |           0 |
| Incoming Masses all alphabetic                   |         4,752 |        934 |          77 |
| At least one previously unobserved incoming Mass |            59 |          4 |           0 |

The first four rows partition these cases. The last two overlap them. Exact
matches were much harder when the positions following an interval moved. The
[independent reconstruction](verify/returns.md) also explains why the reverse
procedure is a weak restriction here. Every accepted exchange has an admissible
inverse. Competing choices and extra disjoint exchanges can keep a particular
search from finding that inverse.

## Does size replace the movement?

| Training pairs | Paragraph Masses | Vote without transfer | Vote with transfer |
| -------------: | ---------------: | --------------------: | -----------------: |
|         62,545 |        3,257,780 |                15,064 |             17,380 |
|        626,338 |       32,420,946 |                19,301 |             21,396 |
|      6,263,048 |      324,281,159 |                22,822 |             25,002 |

The [nested observations](size.md) use the same 63,833 paired prompts. More
observations helped both rules. The last tenfold increase gave the transferred
rule 6,038 new exact matches and lost 2,432 of its previous matches. Additional
evidence can redirect a search or a vote. Compare each adjacent pair of sizes in
[the scale table](results/dev/scale.tsv).

## Can a result supply the next alignment?

Changing both the donor paragraph and its description and then
[looking again](again/plan.md) gained 54 and lost 5 relative to `repeated`. Only
399 final choices changed. One additional round gained 54 and lost 4, so the
third and later rounds added no net benefit. Displacing the new origin in the
paragraph while retaining the first transfer in the description changed 74
answers and produced zero gains and zero losses. Excluding newly supplied
positions from the count of four agreed flanks had the same net result as
including them.

| [Successive choices](results/dev/again.tsv)                                   | Whole matches |
| ----------------------------------------------------------------------------- | ------------: |
| Direct four-position rule                                                     |        25,002 |
| One extra round                                                               |        25,052 |
| Repeat to stability                                                           |        25,051 |
| Repeat with a successful reverse required for any further change              |        25,048 |
| Also allow an intermediate exchange absent from the current short description |        25,323 |
| Directly admit the two immediate flanks alone                                 |        25,563 |

The intermediate exchange permits an unmentioned part of the paragraph to become
a new origin. It requires at least six matching positions around that part, then
the normal four around a transfer into the short row. This gained 310 and lost
38 against repeating to stability. The simpler relaxed rule remains a strong
explanation for much of the apparent advantage from extending the search.

## What changes when we write from the other end?

Each [direction](direction/plan.md) used exactly the same broad two-flank
candidates. All reported spellings are in reading order.

| Order or comparison                                      | Exact first | Exact last | Exact whole |
| -------------------------------------------------------- | ----------: | ---------: | ----------: |
| Start toward End                                         |      42,562 |     37,916 |      26,594 |
| End toward Start                                         |      39,507 |     39,937 |      25,966 |
| Left then right, alternating                             |      42,562 |     38,909 |      26,291 |
| Right then left, alternating                             |      41,299 |     39,937 |      26,044 |
| Fix inferred length, then write from Start               |      40,859 |     37,763 |      26,466 |
| Fix inferred length, then write from End                 |      39,624 |     38,486 |      26,452 |
| Re-estimate length after each word from Start            |      40,859 |     37,807 |      26,520 |
| Elect independently between both boundaries              |      40,859 |     38,486 |      26,491 |
| Admit supporters of just the preceding column from Start |      42,562 |     38,311 |      26,749 |
| Admit supporters of just the preceding column from End   |      40,366 |     39,937 |      26,244 |
| Elect an entire candidate                                |      40,913 |     37,843 |      27,172 |

Writing from End helped the last Mass. It gained 865 complete replies and lost
1,493 against writing from Start. The whole-answer difference fell from 628 to
14 when imposing the same inferred length at the outset. Changing that length
estimate after each written Mass from Start produced at least one revision on
4,062 articles and gained 332 while losing 278 against fixing it. Voting for a
complete witness still had the best whole accuracy in
[this comparison](results/dev/direction.tsv).

## Where is the missing information?

The [possibility diagnostic](support/plan.md) uses the actual target to check
each potential set of constraints **after** writing. It excludes the literal
fallback. These are opportunities for exact answers under a stated restriction.
Independently electing columns can still select the wrong length, the wrong
Mass, or both.

| Could the candidates support the target?             | All 63,833 pairs | 17,279 unseen targets | 2,571 needing at least three observed pieces |
| ---------------------------------------------------- | ---------------: | --------------------: | -------------------------------------------: |
| Every Mass anywhere                                  |           46,609 |                 7,549 |                                          471 |
| Every column from Start, including End               |           40,472 |                 4,660 |                                          130 |
| Every column from End, including Start               |           39,950 |                 4,595 |                                          138 |
| Both of the previous conditions separately           |           38,398 |                 3,818 |                                           87 |
| Both origins at once for each Mass                   |           37,572 |                 3,488 |                                           66 |
| Start and the previous column for each Mass and End  |           37,838 |                 3,598 |                                           71 |
| Each Mass and the previous one at both origins       |           36,828 |                 3,175 |                                           62 |
| A single whole candidate                             |           35,838 |                 2,506 |                                           51 |
| **Actual whole-candidate vote**                      |       **27,172** |             **1,181** |                                       **28** |
| **Actual vote reopening from the previous position** |       **26,749** |             **1,405** |                                       **28** |

These results use `broad`. Across all pairs, a whole correct candidate lost by
tie order 1,747 times and by number of votes 6,919 times. Among the unseen
answers, the real handoff between pages wrote 82 correct replies that were
absent even from the set of transferred candidates. Much of its gain comes from
selecting an existing candidate differently. Also try giving it only the
**unchanged** rows. There can be no unseen whole candidate then, yet 109 new
targets were written exactly by going from one supporter to another. See
[the six sets of opportunities](results/dev/support.tsv) and
[the witness checks](direction/handoffs.md).

The term **unseen** here requires absence as a consecutive interval from all
training descriptions, all training prose and the supplied paragraph, after
case-folding. It says nothing about whether the underlying subject, facts or
phrasing pattern are familiar. For the original `repeated` rule the
[independent inventory](../checks/) found 810 exact replies among 5,239 unseen
proposals. The selected blank rule reached 1,379 among 9,838. That improves
recovery of unseen targets from 4.69% to 7.98%. The share correct among such
proposals went **down** from 15.46% to 14.02%.

## Can we continue a description?

The first paragraph stays visible. Each supplied opening is an independent
request. There are 330,112 paired requests including 63,833 at which immediate
End is correct. A single article can have many cuts.

| Rule                                           | Exact next including End | Exact remainder through End | Correct immediate End | Premature End |
| ---------------------------------------------- | -----------------------: | --------------------------: | --------------------: | ------------: |
| Literal opening or its longest observed ending |                  203,321 |                     154,807 |                60,304 |        19,646 |
| `shared`                                       |                  228,693 |                     181,909 |                59,155 |        15,792 |
| `repeated`                                     |                  235,049 |                     190,232 |                58,889 |        14,804 |
| `wider`                                        |                  242,517 |                     196,490 |                58,830 |        13,693 |
| Selected tail rule on unchanged candidates     |                  237,346 |                     189,443 |                57,202 |        12,824 |
| Selected tail rule on changed candidates       |                  250,685 |                     205,089 |                56,200 |        11,466 |

The selected changed rule recovered 75.94% of next positions and 62.13% of whole
remainders. The latter gained 22,485 and lost 6,839 compared with the unchanged
version. On the 266,279 nonfinal openings the change in exact remainders was
from 132,241 to 148,889 (49.66% to 55.91%). At the final position, the change
**cost** 1,002 correct stops. The net gain came with fewer stops.

Of all paired requests, 211,262 still had a transferred candidate beginning
exactly as supplied. Another 78,264 permitted changing the origin to the longest
ending of the supplied words appearing somewhere in a candidate. That group gave
38,085 complete matches. The remaining 40,586 fell back to the literal rule. The
[matched comparisons](results/dev/breadth.prefix.contrasts.tsv) also include
each earlier alternative, separately for the final and nonfinal positions.
