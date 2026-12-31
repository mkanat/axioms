# What if the next unit is wrong?

The [shorter readings](../shorter/README.md) uncovered two failure modes. A part
of the next word can look like a shorter mover, and after discovering a mover we
can still have the wrong cuts beside it. This is a further test of
[aligning Collections and changing the origin](../../../symbols.md). We have
inspected earlier scores and failures, development boundary and writing results,
and the supply of new test inputs. An earlier example,
[`thatsaflatoutlie.`](https://tatoeba.org/en/sentences/show/9009578) by CM,
already gave `is that a flat out lie ?` with this revision in a manual trial. We
stripped spaces, case and punctuation and show a proposed modification under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). The additional
panel has no readings yet.

## Fixed choices

Keep the [same eligibility and training evidence](../shorter/plan.md). Use the
Nested training divisions for new observations. A denotes a known opening, H a
mover including the newly inferred candidate from the previous study, X a
shorter form of H, U the inferred unit after the opening. Use AX as a unit when
the previous procedure identified it, even if the earlier writer eventually
chose to keep it intact. For other inputs use Nested divisions.

1. **A XU.** Could X belong to U? Try X joined to the first one or two units
   after AX. Call the result W. Require W to appear as an independent unit more
   often than U in training and after two or more different A at Start. Choose W
   supported by the most different A, then highest total frequency, then fewer
   units. If found, divide as A W and let the earlier writer operate without the
   shorter reading.
2. **AX V W.** Otherwise, where the previous writer accepted a shorter reading,
   try cutting U into V and W. Also apply this step to openings with full H in
   either order, A H U before a period and H A U before a question mark. Require
   V and W each separately at least as frequent as U, and adjacent somewhere in
   training. Align on H where it follows an A at Start. Require more occurrences
   of V than U at +1, more different A before H V than before H U, and at least
   one W at +2. Prefer more adjacent V W witnesses, then the earliest cut.
3. For a shorter reading, try choosing H again using V as the next unit. Keep
   the previous retention decision. For the other inputs, give the revised units
   to the unchanged writer. Compare with the first choice of H and with taking
   just the extra cut in an unchanged tail **after** producing the output.

The first operation is `together`, the second `column`, their combination
`again`. For the first, try either requirement alone, try only U, or replace the
frequency condition by the absence of any paired U in the selected reading. For
the second, compare adjacency alone, seeing V at +1, requiring either or both of
the increases without checking +2, pooling movers and substituting the commonest
H by initial positions.

## What to measure

- Score all nonempty period-ending and question-ending rows. Count every changed
  cut including removals, complete words, word F1 and complete rows. Separate
  short forms, held forms, other statements beginning A H and questions
  beginning H A. On development, reassigning X added 168 correct cuts of 179 and
  removed 169 wrong ones of 180. Mass frequency alone did slightly better.
  Splitting U alone gave 2,361 correct of 3,038 additional cuts, with 1,490 new
  exact rows and 296 lost. Requiring both increases without +2 gained slightly
  more exact rows but made more wrong cuts. We tried several requirements on
  these development rows, including minimum lengths, the number of different A,
  frequency, adjacency, one or two positions and excluding U with a previous
  contrast.
- Replay every earlier writing panel. The original development panel gained
  three answers with spaces, none with letters. The output-only correction
  sufficed. Keep those comparisons and the supplied-space control. On statements
  the previous writer is Guard. On questions it is Nested.
- Use new statement groups only in the next comparison. Remove all
  [earlier groups](../shorter/plan.md), including the 1,600 new readings from
  that study. Also exclude components containing a short input spelling from the
  earlier linked expansion check. This leaves 126,229 candidates. Take the first
  applicable condition in this table. Use a new digest order within conditions.
  Select all cases of the first and fourth kinds.

| Condition                                   | Available | Selected |
| ------------------------------------------- | --------: | -------: |
| X reassigned to next letters                |       104 |      104 |
| Split after shorter form                    |       425 |      191 |
| Split after A H                             |     1,422 |      200 |
| Reassigning X rejected by frequency         |       145 |      145 |
| Additional split rejected despite adjacency |     3,013 |      160 |
| Other openings with no revision             |    37,313 |       80 |
| Other inputs                                |    83,807 |       80 |

Mix the 960 inputs and obtain two new readings per input under the
[same instructions](../../questions/guidelines.txt). Require full letter and
word matches, including End. Report every agreed response, offers on declines,
paired gains and losses against the old writer, and against the weaker condition
on the two groups where a proposed change was rejected. Show the effect of
reweighting each group by its available and selected counts before pooling.
