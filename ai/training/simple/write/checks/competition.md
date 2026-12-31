# Which other position is the rival?

Development prompted this follow-up to [the first check](plan.md). Only 30 pairs
of edges qualified in training. They suggested eight handovers in 81,149
nonempty development openings. In five of those, both the right-edge position
and the most frequent training width led to the author's next two words. Copying
at the left edge did so once.

That scarcity might say something about the question. An author can continue in
many ways. An unrelated wording counts just as heavily against a proposed
omission as a decision to keep both words at the left. A different question is
**when one of these two positions supplies the continuation, which one supplies
it?** We can ask that in training and still score the answers on every proposal,
including unrelated continuations.

These alternatives are specified after the development counts above, before
running them on any of the real pairs. Use precisely the same pages, plain text,
alignments and earliest right edge as in [the replay](plan.md). The transfers
here address a different question from the recursive writer.

## Training exposures

For the first occurrence of an edge pair in each article, ask whether one, two
or three positions agree. In a short remainder, End must also agree. The
positive cases require the first word at `d` to differ from that at `u`. A
reversal requires agreement at `u` with the same distinction. These cases are
disjoint. Keep counts for the following tests, always requiring at least three
positives and at least two positive widths.

- `all` requires successes on more than half of all exposures. At depth two it
  must reproduce the original test.
- `rival` requires more successes than reversals. An unrelated answer, or a tie
  between the available first words, supplies no evidence for either option. At
  depth **two** this is the main follow-up.
- `stop` additionally counts an immediate End against the move. Use depth two.
  The candidate can only land on a real position.
- `same` repeats the `rival` test at depth two requiring the last **two**
  visible positions to agree with the source ending at `u`. Use the first
  exposure meeting this requirement in each training page. A separate `opening`
  test requires the whole supplied opening to equal the corresponding opening of
  the source. Apply the same restrictions to new questions.
- `plain` repeats `rival` at depth two, keeping only agreements on two real
  words. This avoids borrowing support from simultaneous Ends.

Report all of these comparisons as diagnostics, without selecting a winner to
replace the first test. Sort eligible keys by more positive pages, fewer total
exposures and nearest future landing. These are the same tie-breaks even where
the second count includes neutral cases.

## Replaying the proposals

Compare with copying at `u` on each attempted move and with staying at `u` where
there was no proposal. In particular the denominator of the headline contrast
includes proposals where neither place gives the right answer. Require two
actual positions. Also compare next-position, through-End and
punctuation-stripped six-position counts with the existing accounting. Report
the movement of gains and losses across pages and keys, including the first
issue per article, the effect of removing the most supported training key, and
widths absent from positive training examples.

The position checks keep the decision to move and intervene on where to land.
Use the most frequent width among the same supporters. Shift the selected right
edge one place each way. Move instead by the shortest interval ending in a token
of the same surface kind as that edge. The kinds for this control are letters
alone, spelling with any numeric character, punctuation alone and the remainder.
Also try the first other occurrence of the exact right edge after the selected
one within the width limit. When it is unavailable, retain the selected position
and report the changed cases separately.

Compare both ends with two simpler decisions on the same openings. For each left
edge, try the right edge of its single best supported pair. For each right edge,
count whether that spelling alone often precedes the next words. Use the first
exposure of each right edge per page, including the original range and
earliest-placement restrictions. Select among available right edges by the same
vote requirements and order, disregarding the left spelling. For either
alternative use `u` when the test fails.

These comparisons do not tell us the Meaning of either paragraph. Even a strong
effect of distance among proposals can have a negligible effect over all
positions.
