# Can any earlier Collection come back?

The [paper](../../../symbols.md) distinguishes the positions a symbol has
occupied from the positions available to it. Two uses of Y in one paragraph are
observable. If an earlier X in a new paragraph stands in the same place as the
first Y, can a second X take the place of the second Y? How far does the
agreement extend beyond X? We give the writer a paragraph prefix. It must find
both the proposed Collection and a place for it. We give it no names, links,
roles or signs of a coming repetition.

## Which positions to align

Use [all nonempty openings](../files.md). Independent requests extend up to six
positions, stopping at any earlier End. Train on unlabelled paragraphs. Use the
longest continuous ending C with at least one training witness, or separately
with at least three training articles. One site means an exact occurrence of C
in a training paragraph. It has one vote even if several possible returns occur.
Keep the literal comparisons at every cut. For possible exchanges require C to
have at least three positions and at most 256 sites. This is a computational
restriction on our search for a return. A common, shorter ending can still
supply a literal continuation.

```text
    earlier                last visible   proposed
      X        G                 C      |  D X E
      Y        K                 C      |  D Y E
```

- X need not start the paragraph. Both X and Y are one to five positions long.
  Each begins and ends with an alphabetic Mass and contains an alphabetic Mass
  used fewer than once per 3,100 training positions. This is approximately the
  limit of the [earlier introduction study](../../recurrence/plan.md), scaled by
  corpus size. New spellings have zero training uses.
- Find every complete recurrence of Y in one training paragraph with the second
  Y beginning in the first six positions **after** C. The first Y ends
  **before** C. Extend the search beyond six if needed to verify the whole Y. X
  must be wholly visible before C in the new paragraph.
- The positions immediately left and right of X and Y must agree. Treat Start as
  a Mass for this comparison. Either both touch C, or neither does. In the
  latter case G and K can vary in length and contents. Extend left and right as
  far as exact matches allow, stopping on the right before C. A match of Start
  counts once.
- At a site with several choices, first prefer a match of the complete gaps G
  and K. Then prefer more matching positions in the two extensions. Break
  residual ties by earliest return, least total width being exchanged, shorter
  X, later X, later Y. Retain a flag when equal primary evidence leaves
  different placements or widths. This order is an experimental choice.
- If the selected X and Y differ, vote for the positions of X in place of the
  second Y. Later positions move by the width difference. Markers naming
  different **positions** of X remain distinct even if the words are the same.
  Otherwise keep this site's literal vote. A site without an alignment also
  keeps its literal vote.
- Take the most frequent complete proposal. Resolve ties by earliest site. Spell
  out any markers from their positions in the prompt. If the winning proposal
  has no markers, keep the original literal winner. For the next-position
  comparison choose by column, retaining only sites agreeing so far, and compare
  with the literal column answer. Do not change past choices or reveal the words
  to the right of the cut.

## Primary test and controls

The primary rule uses all the voters for **One** and the whole vote. Compare
against the corresponding literal choice on **all cuts with six actual tokens
ahead**. Hold fixed after development. This plan follows small-pilot checks, our
earlier 2023 results and a calibration on that study's **development** pages. On
2,798,816 six-position opportunities there, using every One site and making only
the changes above gained 4,798 and lost 987. Restricting the vote to sites with
the strongest alignment to X gained 5,658 and lost 5,767. The 2026 development
literal choices are still being written. No test results for these rules are
available.

Keep the following checks.

1. Compare transferring after the literal decision with inserting X before
   counting. Also keep each chosen site fixed and write its original words or
   copy a Collection one position later in the prompt. Change the placement by
   one and count the same opportunities. Shifting a word is an intentionally
   weak comparison.
2. Keep only the sites with the best match to X, including identity matches.
   Compare prioritizing complete intervening agreement, counting matching flanks
   alone, or stopping after the two immediate neighbors. Compare using only the
   first supporting site of the literal winner. These variations select their
   own cases. Always include the fallback.
3. Compare X at paragraph start vs inside. Distinguish a continuous match to
   Start on the left and agreement all the way to C on the right. Compare
   complete and partial transfers, unequal widths, ties, new spellings, the
   first switch per page and the first proposed return at each predicted site.
   Multiple adjacent openings can have almost the same answer.
4. Identify exact ones, twos, threes and sixes, paired gains and losses, and
   articles with a net gain or loss. Keep the shared screen excluding a complete
   paragraph match or a shared 32-position run. Count recovery where the author
   used a six absent from all training paragraphs. Examine both the author's
   answer and the writer's output separately. A fresh combination can still be a
   familiar pattern with one exchange.
5. Apply these checks separately to the three-article source of witnesses,
   retaining the One fallback. It is worthwhile to ask whether a cutoff or the
   distance between the two origins explains any advantage. Further rules
   suggested by development, including which writer to use in combination with
   other evidence, will be labelled separately.

We will check the positions against an independent search. Literal outputs are
already fixed when a pair is found. The proposed answers and ballot records are
separate from the scoring pass.
