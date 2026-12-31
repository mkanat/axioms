# Can separate positional witnesses support new writing?

[Similarity from Symbols](../../../../symbols.md#4-combining-the-matrices)
records the displacements of one Mass from another. Each required pair can come
from a different row. To see how much that changes, imagine three training rows.

```text
the fox sleeps
a fox runs fast
the dog runs
```

After **the fox**, one training row can supply **sleeps**. The matrix also
permits **runs**. That word occurs at +1 from **fox** in the second row and at
+2 from **the** in the third. Each displacement has a witness although the three
words together have none.

Now start after **the fox runs**. The longest literal ending is **fox runs**. It
can supply **fast**. The matrix lets us retain one more old position, **the**,
but never places **fast** at +3 from it. Demanding all observed displacements
from **every** retained Mass can thus lose an actual literal continuation. Drop
just **the** and **fast** becomes the only real choice.

The [limits of reusing the matrix](closure.md) give an exact test of when a
compatible continuation could become a literal one by adding rows that preserve
every displacement set. They also show how two collections can have identical
pair counts and require opposite next Masses.

If the original training rows are lost, [the matrix alone](worlds.md) can still
require some joint placements. The example **very very good** shows exactly how
one can know which word follows, and why recording End matters.

## The same growth limit and a different set of possibilities

Let `W` be the longest visible ending occurring together and `G` the longest
ending whose every pair has been observed at the specified signed distance.
Require a training occurrence even for a single Mass. Then `G ≥ W`. Removing a
prefix or suffix preserves the remaining displacements. Thus the
[projection argument](../argument.md) still works. After `h` real positions,

```text
G_after ≤ G_before + h.
```

A writer preserving all those old positions, checking each new Mass against
every earlier one, achieves equality on every step. Its words need no single
training witness. Yet it still cannot continue forever. The first and last
positions alone must have occurred that far apart in some training row. The
writer must run out of positions at or before the length of the longest row. It
can run out of choices before a suitable End.

Given a target continuation, three thresholds now have a precise interpretation.

| What we insist on                                | Condition with a positive starting width |
| ------------------------------------------------ | ---------------------------------------- |
| One witness for the entire alignment             | `W_after = W_before + h`                 |
| All displacements from those same positions      | `G_after ≥ W_before + h`                 |
| All displacements from the longest matrix ending | `G_after = G_before + h`                 |

The middle test admits anything accepted by either of the other two. The first
and third can each gain possibilities over the other. If the writer can shorten
the ending freely at **every single step**, the two types of witness instead
give identical possibilities. Both require exactly that the new adjacent pair
was seen somewhere. Keeping only the immediately preceding Mass suffices.

For a longer commitment, the greatest feasible preceding width is `G_after - h`.
A value below one prevents a continuation with any positive ending. A positive
value gives the first point at which the answer becomes possible while releasing
older positions. Thus `G_before + h - G_after` is the minimum release at this
decision.

## When the matrix actually forces the next Mass

Take the intersection of possible placements. If `q` is the visible input, the
real Masses permitted after its last `v` positions form

```text
C(v) = {x | +j belongs to M(x, q[-j]) for every j from 1 to v}.
```

Start at `v=G`. If the intersection is empty, remove the oldest requirement and
try again, always keeping at least one. At the first nonempty intersection,
write the sole Mass if there is just one. Stay silent on ties or when all
intersections are empty.

A direct check comes from knowing the author later. Suppose one starts with `G`
positions and removes one at a time until the author's next Mass becomes
possible. The writer succeeds **exactly when this intersection has no other
Mass**. A different candidate at any greater width would still be present at
that point. Conversely, if some alternative survives here, the writer will have
made an earlier choice or refused a tie. This equivalence makes the
[ambiguity test](plan.md) constructive for one real position.

If a real One vote differs from the forced choice then the forced ending must be
**longer** than One's. Otherwise the One vote itself would supply every required
displacement and the choice would not be unique.

The [implementation](cells.cpp) writes these decisions before comparing them
with any author or issued reply. It checks signed positions from the less
frequent endpoint when helpful. For alternatives at a slot inside a six, fixed
positions on its right constrain **negative** displacements. Every possible
substitute must be seen at the right displacement from even the rarest fixed
spelling. Trying common spellings first can make a count of at least eight
quicker. Any smaller count requires exhausting that column.

An important difference for **six** is that single-position replacements can
miss a competing continuation. For training rows `x a b c d e f` and
`x g h i j k l`, either reply after `x` fits every displacement. Changing one
position alone in either reply breaks at least one adjacency. The measured
absence of one-position changes can coexist with genuine ambiguity.

## Independent checks

[Direct enumeration](verify.py) of the same 560 small binary collections as the
[literal experiment](../reproduce.md) gives 107,800 pairs of nonempty binary
openings and replies of lengths one through three with a positive starting
width. In 7,996 the full literal and full matrix criteria both succeed. In 930
only the latter succeeds, in 190 only the former. In yet another 100 the matrix
at the shorter literal width can admit the answer when both maximal tests reject
it. A separate raw scan of pilot positions checks 25 openings including signed
substitutions and forced answers.

The [enlargement check](closure.py) visits all 908 choices of additional
compatible rows that change the available strings or leave the original ones in
place, across the 560 binary collections. Of 9,216 eligible continuations at the
original literal width, 8,186 were already witnessed. Another 958 could be
supplied at that same width. The remaining 72 are impossible for One under
**any** enlargement preserving those displacement sets. Of the 958, 28 would
fail the maximal matrix criterion. Adding all compatible rows at once can be
more restrictive than adding just the proposed one.
