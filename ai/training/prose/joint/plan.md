# When does an earlier Mass choose the next one?

If two Masses can both follow an ending, does their Mobility relative to an
earlier **Collection** help choose one? In the paper's
[construction example](../../../symbols.md#using-sentence-matrixes-to-construct-sentences)
a description fits several origins at once. The
[three-position check](../overlap/collections/plan.md) compares supplied
alternatives. Here there is no list. A writer can propose any Mass in training,
including End. Only the paragraph opening is given. Later experiments on the
same observations will be labelled separately.

## One earlier origin

Let the next position be zero. Write each visible Mass by its **distance**
before that opening. Thus `1` means signed position −1.

1. Take the longest continuous ending attested in any training paragraph. Let
   its width be W. The [One column comparison](../literal/plan.md) chooses from
   this observation. Also retain the independent Three column comparison, and
   the strongest literal next-position rule chosen on development.
2. Allow at least one unconstrained space outside this ending. Among origins at
   distances W+2 through 8, take the one with the fewest nonzero training
   occurrences, resolving ties toward the opening. Call its Mass X and its
   distance d. If there is none or the minimum exceeds 2,048, keep the literal
   reply. The limit bounds the work and the kind of origin studied. In
   particular longer literal matches never change and the meaning of a fixed
   limit can change with corpus size.
3. Put each training occurrence of X at −d. Read the Mass Y at zero unless a
   paragraph boundary intervenes. End at zero itself is a valid choice. Keep
   every position among the last eight where the visible and training Masses
   agree, including X. A match cannot cross the start of either paragraph.
   Repeated and unseen spellings retain their identities. No interpretation of a
   spelling is required.
4. A row with K matches gives a Collection of K observed positions before Y. Let
   F be the width of the uninterrupted match ending at −1. There must be a gap,
   so F ≤ W. Different occurrences can support the same Y.

## Decisions fixed after the small rehearsal

The main writer first keeps rows with the **most K**, then those with the
**largest F**. Take the most frequent Y among these rows, resolving ties by
earliest supporting training position. Use this answer only if **F ≥ 1 and K ≥
W+2**. Otherwise use One's first column. The writer can propose a Y that never
followed the whole ending. It receives no signal about whether an answer will
later be called new.

In the [small rehearsal](../files.md), using the most K and then the largest F
whenever at least one other position agreed lost 5,770 next words relative to
One. Keeping only rows meeting the stronger condition gained 542 and lost 339
over 4,313 openings among 75,452. These observations motivate the main
comparison. Requiring F first or requiring repeated support gave other useful
choices. We will inspect development before freezing any additional rule for the
unseen pages. The main comparison stays fixed.

Compare alternative decisions on exactly the same openings where the main rule
issues, including all disagreements. Also count each on its own opportunities
and preserve the literal fallback in all-cut counts. Require no external labels.

| Name       | Decision before counting                                                                                                        |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------- |
| anchor     | X in its observed position                                                                                                      |
| end_pair   | X and the Mass at −1 together                                                                                                   |
| cells      | For each Y count distinct other positions j with X, j and Y in one row, then count supporting rows                              |
| counts     | One vote for every such j in every row                                                                                          |
| together   | Highest K, with K ≥ 2                                                                                                           |
| nearest    | Longest uninterrupted F, with F ≥ 1                                                                                             |
| present    | Keep F ≥ 1, then highest K                                                                                                      |
| continuous | Highest F with F ≥ 1, then highest K                                                                                            |
| priority   | Highest K with K ≥ 2, then highest F                                                                                            |
| reversed   | Keep X and the final Mass fixed. Reverse the order of all other visible positions among the last eight before applying priority |

Every observation can inspect the same set of proposed Masses. The first four
tests distinguish the pair (X, Y), joint observations at the final visible
position, set membership and repeated support. Different j in the set test can
have witnesses on entirely different pages. The larger Collections require their
complete geometry at one occurrence. Reflection leaves the available X, Y and
nearest Mass exactly as they were. Preserve ties and missing replies.

## Outcomes

The main measurement is the number of exact **next positions**, including End,
among **all nonempty openings** in [the prose partition](../files.md). Count
gains and losses, article signs, one opportunity per article, alphabetic
targets, changes in the preference between broad and screened comparisons, and
whether the earlier answer was tied. Include articles contributing opposite
signs and report the concentration of gains. Check changes in which the
displayed last five and the next Mass form a six-position Collection absent from
training. Evaluate the writer's proposed combinations as well as the author's.
Separate the case where the proposed Y never followed the longest literal
ending.

A position can have a good alternative the author did not use. Matching the
author does not prove the same Meaning, and missing does not establish
impossibility. We will examine actual prose and offer independent checks on
examples and the recorded evidence. Reusing the winner as visible material in
further writing is a separate test from correct choices after a supplied prefix.
No right-hand text, article information or screening signal is an input to the
writer.
