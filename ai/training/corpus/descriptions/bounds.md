# How much can paragraph extraction ever recover?

Given the actual short row, we can ask which spans in the first paragraph could
have supplied it. The answer puts an upper bound on an exact writer that can
only copy the paragraph in pieces. The writer would still have to decide which
pieces to choose, in which order and when to stop. A faithful alternative
wording could receive no exact credit.

This use of [Collections](../../../symbols.md#alignment-of-collections) treats a
consecutive observed span as one piece. A span keeps its internal order.
Consider these invented rows, using one letter for each token position.

```text
long     a x b x c a b
short    a b c
```

Choosing consecutive spans in increasing order without overlap requires three
pieces. The only `c` is at position 5, counting from one. The only preceding `b`
is at 3 and the only eligible `a` is at 1. Allowing a Collection to move means
we can copy positions 6–7 together, then use position 5 for `c`. Two pieces
suffice.

## Count twice

[Both procedures](pieces.py) take whole token strings, including punctuation. We
compare case-folded text on complete pairs. Each short row receives credit at
most once. Repeating the same witness millions of times changes nothing about
the cost of that row.

**Freely repositioned spans with reuse.** At each step take the longest
remaining prefix of the target occurring in the paragraph. Break ties by
earliest position. If its first word is absent, copying the answer is
impossible. To see why the number of pieces is minimal, consider any optimal
partition. Extend its first piece to the longest attainable prefix. This can
consume several other pieces or leave a suffix of a piece. Every such suffix
still occurs in the paragraph. The remaining work can only decrease. Repeat on
the remaining target. This argument uses free choice of the next origin,
including origins used earlier.

**Increasing positions without reuse.** Choosing the earliest longest piece can
now fail. Keep every possible position of the current token, with the fewest
pieces needed to end there. The first token costs one at all its positions. For
each new position `i`, either extend directly from `i – 1` at no extra cost or
start a piece one cost above the cheapest earlier ending. A missing route leaves
the position unavailable. The least final cost gives the required number of
pieces.

The [exhaustive test](test_pieces.py) considers every paragraph up to five
positions and every description up to four over a two-symbol alphabet, including
empty rows. On each of 1,953 pairs it tries all assignments of matching
positions. Every nonconsecutive step starts a new piece. For the second count it
excludes assignments that go backwards or repeat a position. The two counts
agree with their respective direct searches throughout.

## What changes the answer

For each [complete pair](files.md), [the count program](quality.py) first asks
whether the entire target is the paragraph or a shorter consecutive run. A
further group can be written by deletion alone, keeping order. Among the rest,
it asks whether the paragraph contains enough copies of every target Mass. In
that case permuting different positions must be sufficient even if reducing the
number of pieces would require reuse. Another group requires reusing at least
one occurrence. Beyond these cases at least one target Mass does not occur, even
after folding case. Only that last group requires another source of Masses.

The reported counts distinguish a missing punctuation or number from a missing
alphabetic token. Both are obstacles to literal copying. An absent word can be
an inflection, a different rendering of the same name, a related concept or
information missing entirely. Position counts alone cannot distinguish these
explanations.
