# Replacing one adjacency by two

The previous third-panel rows with joined first words all had identical first
and second predictions. Taking the next rows in the same ranking selected
precisely the rows which had passed through the disagreement screen. The earlier
result therefore tells us little about that comparison. For a fresh blind test,
[positions.py](positions.py) draws 240 statements with the same selection rule
beyond the **last** ranked statement used by the disagreement panel. It drops
all already used components and orders the remainder using a new ID hash.
Compare the original methods with `letters` and `pooled`.

The reverse study uses the same unfamiliar opening screen after the last
question used by the third panel. Omit first words associated with an added Mass
or a spelling change. The operation here is moving exactly one word from the
front. This isolates placement. Such rows could never have been chosen by the
earlier disagreement screen. Use 240 new questions.

We explored several return procedures on earlier questions and the controlled
pairs. The main new procedure `peak` divides the number of times a second word
is at +1 relative to the first by the greatest count seen for those two words at
any positive offset. For each possible return point, compare support for the two
resulting adjacencies minus support for the one lost. Compare with retaining
only losses or only gains, raw counts, presence alone, ignoring direction, and
using either direction for the peak. Break ties with the previous right-position
criterion, then earlier position. Use the same writers' instructions,
denominators and exact scoring as above. Treat these two new samples separately.

**Clarification after scoring.** The screening removed several known operations.
Some remaining questions still needed an additional wording change. The
[reachability audit](placement.md) quantifies this and keeps all agreed
responses in the primary denominator.
