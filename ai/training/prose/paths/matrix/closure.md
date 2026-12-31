# Can an unchanged matrix support a different continuation?

## What the matrix forgets

The [earlier ambiguity study](../../../senses/README.md#why-keep-sentence-rows)
gives a general limit. Here is its shortest nontrivial form, with three Masses
per row.

| Training collection A | Training collection B |
| --------------------- | --------------------- |
| a a a                 | a a b                 |
| a b b                 | a b a                 |
| b a b                 | b a a                 |
| b b a                 | b b b                 |

Choose any two different **absolute positions**. Every ordered pair occurs there
once in both collections. The one-position counts also agree. So every pair
count at every signed displacement agrees, even with additional fixed Start and
End positions. Summing those counts to count co-occurring position pairs while
ignoring their distance also gives agreement. A count of distinct rows
satisfying a condition can retain other information. For instance, one row in A
and three in B have two or more copies of **a**. After each possible two-Mass
opening, the unique observed continuation in one collection is the opposite of
that in the other. Recursing on the same pair counts cannot tell which
collection supplied them.

For the rest of this argument we preserve the paper's **sets** `M(A,B)` for real
positions. The [strict intersections](../../../mobility/README.md#rules) may
draw evidence from several rows. The
[same-row comparison](../../../joint/README.md#same-row-evidence-and-reciprocal-updates)
and [Collection placements](../../../collections/README.md#which-words) use
additional joint evidence. They answer different questions.

## Feeding compatible rows back

Call a row compatible if every signed displacement between all its positions,
including zero, occurs in the training matrix. These are exactly the rows we
could add without changing any set `M(A,B)`. Any missing pair would have to be
added. If none is missing, taking unions of the sets changes nothing. Even
adding **every** compatible row at once leaves the matrix unchanged. Doing that
twice gives the same row set as doing it once. Counts and observed joint
placements can change.

Let `q` be the visible opening, `W(q)` the longest ending witnessed together and
`G(q)` the longest compatible ending. With every compatible row added, the new
literal width of `q` is exactly `G(q)`. Adding just its last `w` positions can
realize **any** new literal width between `W(q)` and `G(q)`. With every row
added the maximal matrix check in the [comparison](README.md) gives exactly the
possible literal continuations.

But there is a complication when we add only some rows. A proposed continuation
can itself change the opening's width.

Take training rows **a a** and **a b a**. For opening **a a a**, `W=2` and
`G=3`. Writing **a** after the last two positions is compatible. Indeed we can
add **a a a** without changing the matrix. Doing so raises the opening width to
three. Having to keep those three positions now rules out writing **a**, since
displacement three has never been observed. **No enlargement preserving this
matrix lets One make that choice.**

## Exactly what could be changed?

Consider an opening with positive `W(q)` and proposed continuation `r` of length
`h`. We may keep the training collection as is or add arbitrary compatible rows.
For a desired literal opening width `w` two tests are necessary.

1. `W(q) ≤ w ≤ G(qr) - h`. Old matches remain available. The new match
   `s = q[-w:] + r` must itself be compatible.
2. If `w < length(q)`, the longer ending `q[-w-1:]` must occur **nowhere**
   inside `s`. Otherwise it would also be witnessed at the opening before
   writing anything, contradicting the choice of `w`.

Together these tests suffice. Add just `s`. It provides a joint witness for the
full continuation. It cannot give the opening a longer match without also
matching its last `w+1` positions. The second test forbids that. Any later
literal step along `r` is now possible by [projection](../argument.md).

One further simplification gives all permitted widths in a single interval. Set
`H` to the greatest number of positions shared at the end of `q` and `q + r[:j]`
for any `1 ≤ j ≤ h`. A longer match inside `s` must finish at one of those new
positions. Conversely any such agreement of length at least `w+1` places the
last `w+1` positions of `q` inside `s`, since the last `w` old positions suffice
for a match ending at any positive `j`. Thus

```text
max(W(q), H) ≤ w ≤ G(qr) - h.
```

An empty interval rules out the reply even after enlarging training. Otherwise a
single compatible row suffices. The argument allows a different enlargement for
each opening and uses the proposed continuation. It is a limit on what the
observed sets can distinguish.

## Checks planned before the full comparison

Enumerate **every subset** of additional compatible rows for each of the 560
small binary collections. A compatible row cannot exceed the longest training
row because its endpoints would require a larger displacement. Ignore rows
already witnessed together in training, as they change neither the matrix nor
any literal width. Recompute possibilities directly under every enlargement and
check the exact interval of widths for every opening and reply.

For the same one- and six-position author answers and generated sixes as the
[matrix comparison](plan.md), use positive One widths. Count those already
possible, those made possible by adding a compatible row without changing the
opening width, those needing a larger width and those impossible even after
enlargement despite compatibility at the original width. Include the clear
screen. These are calculations on saved openings and widths. No row is actually
added to training.
