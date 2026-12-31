# Can moving one word change a different word?

**Do you see anybody near the old turbine?** A change near Start can give us
`you see`, but that still leaves `anybody`. Which other spellings could work in
the resulting statement?

The [earlier position study](placement.md) had 22 misses involving `any` and
`some` among the 26 that needed more than a movement. We went looking for those
words. We chose which patterns to inspect and the criterion for keeping a family
knowing about those misses. The code itself gets no list of words or endings.
The [new test plan](family-plan.md) separates the discovery from the evaluation.

## Discovering a family

[Align by Mobility](../../symbols.md#alignment-by-mobility) using the already
found movers. Compare a statement `A H B X C .` with a question `H A B Y C ?`. A
stays together and H moves. X and Y differ. B and C stay the same and may even
be empty. Also allow the leading insertion in place of moving H. We found
599,896 such training contrasts, of which 569,194 involved movement alone. These
are matches of positions. Nothing says both sides mean the same thing.

[Align the two different spellings](families.py) from their last letters. Take
the longest common ending, at least two characters, leaving two nonempty
alphabetic beginnings. Keep a pair of beginnings when we also see them bare and
with at least two different common endings. The resulting
[15 directed pairs](families.tsv) include `wait` → `stay` and `teach` → `sing`.
Exactly once, three different beginnings form U → V, V → W and U → W.

| Statement → question | Bare | +thing | +one | +body | +where |
| -------------------- | ---: | -----: | ---: | ----: | -----: |
| no → some            |    1 |     11 |    0 |     0 |      2 |
| some → any           |    5 |      8 |    2 |     0 |      0 |
| no → any             |   39 |     15 |    0 |     1 |      0 |

**That triangle is fragile.** Movement alone suffices. Requiring two bare
matches per pair or three endings destroys it. Requiring only one ending
produces 1,124 triangles. Dropping CK or as many randomly chosen rows yields
none. Neither a shuffle of End marks, with or without fixing the movers, nor any
of twenty permutations of the changed-word correspondence yielded a triangle.
All these [checks](family-checks.tsv) followed the discovery.

Carry the observed endings across all three pairs, allowing only spellings found
in training statements. This permits `anybody` ↔ `somebody` and `anywhere` ↔
`somewhere` despite **zero direct contrasts** for either. We treat `some` and
`any` as candidates for a common use. We also try `no`, whose link to `any` has
more witnesses, as a test of preserving Meaning.

## Writing a new sentence

First apply the earlier [combined writer](construct.py) unchanged. If a single
family member survived unchanged, [the new procedure](family.py) can exchange
`some` and `any`, keeping the ending. The primary rule aligns the proposed site
separately at every other word, Start and End. In training rows with the target
End, count how often either beginning occurs in each such signed position,
pooling endings. Among columns with at least three occurrences, use the
strongest preference, measured by the absolute difference divided by the sum.
Break ties by larger sum and then keeping the original.

We used 1,600 new Tatoeba test groups. Twenty new AI writers made two
independent attempts per request under
[the existing instructions](guidelines.txt). They saw neither the hypotheses nor
the proposals. Every rule produced an output on every request, even when both
writers declined. The main samples include every remaining qualifying `any`
question and oversample the two additional endings in `some` statements.

| Input → requested output    | Sample | Agreed | Both declined |    Keep | Exchange | Signed positions |
| --------------------------- | -----: | -----: | ------------: | ------: | -------: | ---------------: |
| `any` question → statement  |    476 |    466 |             0 |      28 |  **394** |              324 |
| `some` statement → question |    476 |    435 |            39 | **359** |        0 |              135 |
| `some` question → statement |    164 |    162 |             1 | **145** |        0 |              103 |
| `any` statement → question  |    164 |    157 |             7 | **144** |        0 |              104 |
| Other question → statement  |    160 |    156 |             1 |     145 |      145 |              145 |
| Other statement → question  |    160 |    154 |             6 |     126 |      126 |              126 |

Each score counts complete exact matches among the agreed responses. On the
first row the signed rule gained 301 and lost five against keeping the word. It
fell well short of exchanging every time. Counting only the same ending also
got 324. Ignoring the sign got 325, ignoring distance 280, using only the
boundaries 334 and using the opposite End 55. Voting once per deciding column
got 346. This gives stronger evidence for distinguishing End marks than for the
specific rule combining positions. See [all paired scores](family-scores.tsv).

- On the **36 questions with additional endings**, keeping the word got one
  statement right. The signed rule got 23 and exchanging every time got 31.
  Omitting all occurrences of the tested ending in the position counts still
  gave 24. The words themselves have been seen. The new use is **transferring
  the change** between them.
- The discovery allowed X and Y only after A. When the family word immediately
  followed H in a question, leaving no room for A, exchanging it got 44/50, the
  signed rule 34 and preserving it zero.
- Against CK's inputs the exchange got 226/267, against other contributors
  168/199. Of its 394 exact answers, 377 were absent even within longer training
  rows. On the [230 agreed inputs](family_score.py) absent as stretches and
  beyond a single edit of any training row, exchange got 189, signed 156 and
  preservation 14.
- Returning to the **original** sample that motivated this test, allowing
  exchange raises the reach of movement from 198 to 220 of 224 statements. The
  earlier rule got 195, signed 212 and choosing `some` for statements 216. These
  are retrospective.

## Do the writers' choices exhaust what works?

Eight other AI readers [rated three proposals](reading.txt) per source in
different orders, allowing more than one acceptable answer. Each of the 320
cases had all three spellings available. In particular these exclude the `one`
ending. We took 120 per main direction and 40 per other direction by ID,
independent of any exact match. Each cell gives the number where **both**
readers accepted the form, then the number where both also accepted the
proposition.

| Input            | Rows | Keep the beginning |  Exchange | Use `no` |
| ---------------- | ---: | -----------------: | --------: | -------: |
| `any` question   |  120 |             10 / 6 | 112 / 107 |  109 / 0 |
| `some` statement |  120 |            94 / 94 |   92 / 90 |   87 / 0 |
| `some` question  |   40 |            39 / 38 |    11 / 0 |   38 / 0 |
| `any` statement  |   40 |            37 / 37 |    37 / 5 |   33 / 0 |

Two findings matter for construction.

1. **The change is asymmetric.** In the second row both readers considered both
   wordings acceptable in 90 cases. Exchanging the word got zero exact matches
   in that larger writing test. The writers were asked to preserve wording
   whenever possible. The readers allowed small differences in expectation or
   emphasis.
2. **Similar Mobility can hide opposite Meanings.** With `no` the readers
   accepted the form in 267 cases out of 320 but the proposition in none. Across
   the full writing test, the `origin` control made 1,128 actual changes and
   matched **none of the 1,075 agreed answers** on those rows. Every exact
   result for that control came from a fallback when the third spelling was
   unavailable.

These [readings](sense.tsv) and [totals](sense-scores.tsv) use two instances of
the same model per case. Agreement can reflect shared biases. For example the
two readers agreed on the form of the exchanged word in all 40 `any`-statement
cases but both accepted its Meaning in only five. Each reader individually
accepted 13 there.

**Next question.** What property of a _different_ word in the row could make
`any` work in a statement? A [second alignment](conditions.md) tests that
possibility on another set of inputs and in books.
