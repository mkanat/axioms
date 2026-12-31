# Can one spelling reveal two readings?

Give four uses of the **same visible Mass** on four different pages. Two link to
one destination, two to another. Which uses belong together? For
[`sculpture`](examples.md), the distinction was between surface features of
mollusc shells and works of art.

In 1,014 questions each use supplied at least one qualifying cue and no two uses
shared a cue. **56.8%** of the inferred pairings matched the editors, against
**33.3%** by chance. Going from individual positions to paragraphs containing
the spelling raised this to **59.9%**. In the reverse direction, across all
1,566 questions, favoring likely next words that both inferred partners
supported reduced accuracy by **2.3 percentage points** from a prefix and **3.6
points** with both sides visible.

[Protocol](protocol.md) · [Worked examples](examples.md) ·
[Pairing results](assignments.tsv) · [Writing results](writing.tsv) ·
[Reproduction and table key](reproduce.md)

## From Mass to Mobility to a judgment about Meaning

[Symbols](../../symbols.md) aligns sentences at a shared Mass and compares sets
of positions. Call the shared spelling W. Each use of W retains the earlier
**occurrences of W** that can accommodate a neighbor of that use. Preserving
which cues can occur around the very same W is important. Knowing only how often
each occurs near W loses this relationship. A placement absent from these
observations contributes no evidence. It may still be possible.

For each use, take the six tokens on each side within a paragraph. A cue is a
neighboring alphabetic Mass other than W observed from once through a million
times in training. Remove any cue common to different supplied uses. Keep a
training position if one of the remaining cues occurs within six places of W
(`near`). A pair gets the fraction of their combined positions that both retain.
Sum the two pair scores for each of three possible pairings. Divide credit among
ties. For a separate relative comparison, take one use as the anchor. Does its
actual mate score higher than a different use? Average over all eight such
comparisons per spelling.

Removing common cues depends on which other uses were supplied. On the disjoint
questions this removes nothing. We also test a rule retaining all cues, so each
pair can be compared in isolation. The radius, cue filters and overlap score are
experimental choices for working with the paper's sets of positions.

Use [3.56 billion training tokens](../corpus/articles/README.md) of English
Wikipedia from 2023. The [2026 evaluation](../corpus/links/README.md) has
different source pages. Central spellings must agree exactly, including case.
Comparisons against the training corpus use its folded index. Only the
evaluation procedure sees link destinations. These give an editor's choice of
referent. Related concepts can have different pages and one page can cover
multiple senses.

Of 410,107 single-token test links, 258,884 had an exact destination on another
page, alphabetic spelling and six visible tokens on both sides. After selecting
one occurrence per spelling and source, 2,130 spellings could supply two
different destinations with two sources each. Forbidding source reuse and
duplicate folded spellings left **1,566 questions on 6,264 pages**. This
deliberately balances the two readings within each question. It cannot estimate
the prevalence of ambiguity in general prose.

## Did the distinction hold up?

The primary subset requires at least one cue per use and **no shared cue**
before removal. This happened in 1,014 questions (64.8%). Development used only
the A spelling group. The [freeze](before.sha256) preceded all test runs. B
contains central spellings set aside from development. Brackets show descriptive
bounds of 1.96 standard errors across spellings.

| Disjoint test questions         | Spellings |            Pairing | Relative |
| ------------------------------- | --------: | -----------------: | -------: |
| Chance                          |           |              33.3% |    50.0% |
| A, new pages                    |       666 | 56.1% [52.4, 59.8] |    62.9% |
| B, new pages and held spellings |       348 | 58.2% [53.1, 63.3] |    63.1% |
| Together                        |     1,014 | 56.8% [53.8, 59.8] |    63.0% |

The 701 development questions reached 61.2%. Two fresh draws of destinations and
sources within the test split reached 58.7% (969 questions) and 56.7% (997). The
draws can overlap. They check sensitivity and do not increase the sample size.

| Comparison on the 1,014 questions            |   Pairing |  Relative |
| -------------------------------------------- | --------: | --------: |
| Match qualifying cues directly               |     33.3% |     50.0% |
| Match any literal neighbors, including marks |     43.8% |     55.3% |
| Match the frequency range at each position   |     40.8% |     53.7% |
| Predict overlap from occurrence counts alone |     37.5% |     50.0% |
| Align at exactly the reflected offset        |     36.5% |     51.2% |
| Align at exactly the supplied offset         |     44.4% |     55.1% |
| Allow positions on the opposite side         |     50.1% |     57.7% |
| Allow positions on the supplied side         |     54.6% |     61.4% |
| Allow either side of W within six            | **56.8%** | **63.0%** |

The supplied direction helped against its reflection. Exact offsets also left
49.9% of pairings tied, compared with 3.6% for the wider rule. Removing
direction here changes how much support is available.

The choice of cues matters. We chose the frequency limit during development. On
the same questions, lowering it to 100,000 occurrences left 58.6% of decisions
tied and scored 43.8%. Accepting all alphabetic neighbors unique to a use
eliminated ties but scored just 40.5%.

**How local is the evidence?** Rotate one use's retained positions by half the
list of W occurrences. Each use still has exactly as many supports, but accuracy
falls to 37.0%. Rotating by one occurrence leaves 53.6%. Neighboring mentions
can carry much of the same information.

| Unit of training evidence         | With W |                     Control |
| --------------------------------- | -----: | --------------------------: |
| Exact signed offsets              |  44.4% | 46.9% around any other Mass |
| Positions within six of an origin |  56.8% | 52.1% around any other Mass |
| Whole paragraph                   |  59.9% |   51.8% over all paragraphs |
| Whole article                     |  52.5% |     46.4% over all articles |

The effect of specifying W changed with the allowed positions. With exact
offsets the difference was −2.5 points [−5.8, 0.8] and the relative comparison
lost 3.5 points. Within six places the difference was +4.8 points [1.3, 8.3].
Requiring W in the paragraph helped by 8.1 points [4.7, 11.5]. Keeping the
entire W-bearing article lost 7.4 points [4.5, 10.3] against the paragraph. The
exact center was harder to isolate. In training paragraphs with just one W,
compare an equally wide, disjoint window 13 positions away. The advantage of
centering on W shrank from 7.8 points in development to 2.1 [−1.0, 5.2] on test
and reversed slightly in B. This leaves substantial room for subject matter
shared across a passage.

**Could copying suffice?** Reject questions with a centered seven-token training
copy, a flagged repeated source paragraph or a source pair agreeing at half the
surrounding slots. The remaining 613 disjoint questions scored 56.4%. Keeping
only the first W per training article scored 55.9% on all 1,014. Requiring six
distinct, unreused source and destination IDs left 939 at 58.0%. The 310
disjoint lowercase spellings scored 60.3%. The remaining 704 scored 55.3%.

A post-test title check found six questions with an identical source article
title under a different training page ID. Excluding these left 1,009 disjoint
questions at 56.9%.

Even punctuation and very frequent words can overlap outside the cue rule. Of
all 1,566 questions, 301 had entirely disjoint immediate neighbors, 97 entirely
disjoint neighbors out to two positions. Intersecting these with disjoint cues
left 238 at 59.7% and 80 at 62.9%, respectively.

**On the entire draw**, matching literal neighbors gave 53.5% with original case
and 54.0% after folding. Removing shared cues and comparing W sites gave 57.9%.
Keeping even shared cues when comparing those sites gave 62.9%. With only the
prefix visible, the latter fell to 51.0%, level with literal matching at 51.1%.
In a separate scoring diagnostic, matching by source page number alone reached
42.0%. This corpus has structure beyond the text. Source identifiers were
unavailable to the comparisons above.

## Does a similar reading help write the next Mass?

Hide +1 in all four windows. In the prefix condition hide all subsequent words
too. In the gap condition supply +2 through +6. Rank every observed successor of
W within a training paragraph, with no supplied answer choices. We know a
following token exists, so stopping is outside this test. The table shows exact
folded recovery of the author's next token across 6,264 positions, including
punctuation. For the main paired methods, select the companion with the masked
`near` rule. Those pairings scored 45.3% from prefixes (44.3% tied) and 55.8% in
gaps (7.3% tied).

| Training evidence                             | Prefix first | Prefix top ten |  Gap first | Gap top ten |
| --------------------------------------------- | -----------: | -------------: | ---------: | ----------: |
| All W sites                                   |       19.72% |         63.41% |     19.72% |      63.41% |
| Sites matching this use's cues                |       26.44% |         70.37% |     28.62% |      73.66% |
| Reward support from both inferred partners    |       24.16% |         68.51% |     25.03% |      70.33% |
| Longest continuous matching surroundings      |   **37.05%** |         75.03% | **50.77%** |      81.45% |
| Within that length, favor this use's cues     |       36.96% |     **75.49%** |     50.62% |  **82.01%** |
| Within that length, favor both partners' cues |       36.88% |         75.48% |     50.34% |      81.90% |

Restricting the score to 3,530 alphabetic successors across 1,466 spellings, the
longest continuous match gave 27.76% from prefixes and 41.83% in gaps. All
candidate types remained available.

The reciprocal rule ranks candidates by the smaller count of training positions
supporting them in the two uses, then by own cues. It beat the same rule with a
uniformly selected companion by 0.71 points for prefixes and 1.12 for gaps.
Relative to own cues alone, the difference was −2.28 points [−2.97, −1.59] for
the prefix and −3.60 [−4.40, −2.79] for the gap. Both spelling groups lost
accuracy.

Within the longest continuous matches, favoring sites with both partners' cues
changed first-choice accuracy by −0.08 points [−0.26, 0.10] from prefixes and
−0.29 [−0.54, −0.04] in gaps. The prefix difference was zero in B. Using a
partner only to settle ties changed fewer than 0.3% of first proposals.

At scoring time we can also inspect the lists already saved for the correct and
swapped partners. The true mate beat the swapped mates by 1.78 points for a
prefix and 2.12 for a gap, with the same direction in A and B, yet both fell
below own cues. Only 18.71% of true pairs shared the actual next token, versus
11.10% of swapped pairs. [The two examples](examples.md) show why transferring a
successor can fail even when the distinction is clear.

As a check, take the same spellings on **6,116 other pages**, ignoring all links
and allowing any readings. There were four fresh uses for 1,529 spellings. Own
cues within a continuous match scored 38.67% from a prefix and 50.57% in a gap.
Favoring the closest companion as well gave 38.42% and 50.33%. For immediate
construction, the local sequence carried the most useful evidence in these
comparisons. This test stops at one token.

**Writing was sensitive to copying.** In a retrospective check, exclude any
quartet with a seven-token centered copy in training. For the 847 remaining
linked questions the longest continuous match fell to 28.04% for a prefix and
41.17% for a gap. The own-cue rule still beat reciprocal ranking (22.37% versus
21.45% for prefixes, 25.41% versus 23.01% for gaps). On the 784 remaining fresh
prose questions, continuous matching gave 28.06% and 38.42%. Identifying copies
requires looking at the hidden words, so this is a scoring diagnostic. It
changes both the availability of long matches and the mix of questions.

## How well do the references represent Meaning?

Eight fresh instances of the same language model provided a blinded external
check. Two agents per question saw independently shuffled excerpts of 192
randomly selected questions. Neither received links or system decisions. The
[ratings](ratings.tsv) never entered inference.

At least one reader abstained on 53 questions. Both attempted the other 139,
agreeing with each other on all 139 and with the editors on 136. Both were
confident on 94, all matching the editors. On those 94, literal matching scored
60.5%, W-site overlap 70.9% and W-bearing paragraphs 75.9%. These are selected,
relatively clear cases. The agreement measures consistency among runs of one
model. Human judgments and a wider range of prose remain untested.
