# One opening, two paths to three statements

The [demonstration](demo.py) uses a fictional example chosen after inspecting
the training patterns. It gets no indication of what a date is, which word is a
surname or whether a name belongs to a person. The spelling `vexley` occurs zero
times in the paired training introductions. For readability, conventional
spacing and capitalization have been restored here.

> Lorin Vexley (born 14 May 1982) is a writer who wrote three books.

The direct observations yield two very different proposals for where to split.
First require a single witness for the two sides when one exists. Then allow
different witnesses for them.

| Evidence | Output                                                                                           |
| -------- | ------------------------------------------------------------------------------------------------ |
| Joint    | Lorin Vexley (born 14 May 1982) is an American politician. He is a writer who wrote three books. |
| Across   | Lorin Vexley (born 14 May 1982) is a writer. He wrote three books.                               |

The first proposal introduces a nationality and an occupation with no support in
the supplied text. There really are two pages supporting both immediate
neighbors of the proposed interval. Their observations concern different
subjects. The second proposal has three pages supporting some earlier neighbor
and nine supporting some later neighbor. No single page supplies both. It makes
a new assumption about the pronoun.

## Recovering an occupant

One observed change replaces `who` with a period and one word. On eleven
different earlier spellings, the word that reappears after the new period was at
position −1 relative to the first `(`. In this input, the requested position is
occupied by `Vexley`. The use of the same interval with many different occupants
supplies more information about possible neighbors of `who`.

> Lorin Vexley (born 14 May 1982) is a writer. Vexley wrote three books.

A different observed change moves `14 May 1982` from the interior of the first
unit to the end of a second one.

> Lorin Vexley is a writer who wrote three books. Vexley was born on 14
> May 1982.

Here too, repeating the last word of the initial Collection is a placement that
occurred with other spellings in training.

## Why the origin matters

Write the original row as `A L B R C`. For the purpose of this movement `A` is
`Lorin Vexley`, `L` is `( born`, `B` is `14 May 1982`, `R` is `)` and `C` starts
with `is`. After the movement the first unit becomes `A C`. Its first two words
did not move relative to Start.

| Earlier occupant        | Relative to Start | Relative to the first `(` | Relative to the first `is` |
| ----------------------- | ----------------: | ------------------------: | -------------------------: |
| `Vexley` in `A L B R C` |                +2 |                        −1 |                         −7 |
| `Vexley` in `A C`       |                +2 |                    absent |                         −1 |

For any length of `A`, the first position after `A` is an origin from which its
final word has position −1. In training, `is` was invariant at the start of `C`
for the leading family. It can therefore take over this role from `(` in the
changed first unit. This is a consequence of retaining `A` intact. Seeing the
same relative position elsewhere would give a candidate to check. It would not
establish who the new word referred to.

## Applying both changes

Repeating the occupant first gives this order.

> Lorin Vexley is a writer. Vexley was born on 14 May 1982. Vexley wrote three
> books.

Moving the inner Collection first, then using the changed origin, gives another.

> Lorin Vexley is a writer. Vexley wrote three books. Vexley was born on 14
> May 1982.

Either output can be given back to the program with no record of the order of
operations or the original cuts. It considers both inverse orders. For each
input the only recovered opening is the original.

## A counterexample for Meaning

Add just one word to the source.

> Lorin Vexley (born 14 May 1982) is **not** a writer who wrote three books.

The immediate neighbors of `who` still qualify. The second order now produces

> Lorin Vexley is **not** a writer. Vexley wrote three books. Vexley was born on
> 14 May 1982.

Suppose Lorin is a writer who wrote two books. The new source can be true in
that situation. The first two assertions of the result would both be false. Both
orders can still be inverted exactly. Preserving the spelling of `not`, the
names and the quantities leaves open **which claim was denied**.

## Try it

After the [training step](reproduce.md), these commands reproduce the
illustration.

```sh
python3 -m ai.training.simple.shapes.demo
python3 -m ai.training.simple.shapes.demo \
  "Lorin Vexley is a writer. Vexley wrote three books. Vexley was born on 14 May 1982."
python3 -m ai.training.simple.shapes.demo \
  "Lorin Vexley (born 14 May 1982) is not a writer who wrote three books."
```
