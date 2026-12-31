# What survives inside a matrix of matrices?

In [Similarity from Symbols](../../../symbols.md), one cell lists the positions
of A relative to B. Put **the original aligned rows** inside that cell and we
can ask about any number of other positions together. Put **counts of each third
symbol** inside it and we can still answer every joint question about three
positions. Four positions can already be ambiguous.

## Two meanings of an inner matrix

Give each nonempty row a number $r$ and each occurrence its zero-based position.
An occurrence is $(r,i)$, its Mass is $s_{ri}$, and distinct occurrences may
have the same Mass. Consider all ordered pairs within a row, including self
pairs. For $A=s_{ri}$ and $B=s_{rj}$ write $d=i-j$.

- **Rows inside $(A,B)$.** Give each witness $(r,j,d)$ a line. Mark A at $d$, B
  at zero, and show $s_{r,j+v}$ at every valid offset $v$. All lines can share
  the original row storage. Recover $(r,i,j)$ by $i=j+d$. Conversely, those
  triples and the occurrence table generate every line. Even just the lines with
  $d=0$ recover every occurrence. A span can point at the same row and its
  endpoints. A larger Collection can keep pointers to its members.
- **Distance layers.** Index the very same records by $d$ first, then $(A,B)$.
  This permutation changes access cost only. Counting lines gives $P(A,B,d)$.
  Keeping only the occupied layers gives the paper's $M(A,B)$. Exchanging A and
  B reverses the sign. Absolute distances alone make a row and its reversal
  indistinguishable, even `ab` and `ba`. A distinguished Start fixes direction
  by distance from Start for individual occurrences.
- **Third symbols inside $(A,B)$.** For each line and position $t$, count
  $C=s_{rt}$ in cell $(u,v)=(t-i,t-j)$. Write this as $T(A,B,C,u,v)$. The two
  offsets give $d=v-u$. Thus this matrix is exactly a histogram of each column
  of the lines grouped by $d$. Recover $P(A,B,d)$ by reading $T(A,B,B,-d,0)$,
  since $v=0$ selects the origin once. If third positions must be distinct,
  retain the pair layer separately. Short rows can vanish otherwise.

Each histogram cell has a joint witness. Two cells may have different witnesses.
For example, in `aabaa` even the counts for **all** pairs in `aaa` fit. Offsets
+1 and +2 from an `a` occur in the same row, but never together from one `a`. To
test conjunctions directly, intersect the sets of $(r,j)$ for each required
offset from a common origin. With a marked pair, intersect $(r,j,d)$ or fix $d$
beforehand. The row number alone is safe for this join when the chosen origin is
unique within that row.

## Can we decode a row before joining?

Yes, in several cases. Keep each row's statistics separate and include every
signed offset.

1. A unique Start lets us read every position from $M(A,\mathrm{Start})$. Any
   known unique origin works by shifting the leftmost position to zero. Without
   such a guarantee, `aababbaa` and `aabbabaa` have identical $M$ even within
   one row. No shorter binary rows collide.
2. Counts $P$ alone suffice. For $x\ge0$, sum $P(A,B,x)$ over all B. Each A at
   position $i\ge x$ contributes once, via $j=i-x$. Subtract the sum at $x+1$ to
   read whether position $x$ holds A.
3. Even the support of $T$ suffices. The largest $v-u$ forces the unique pair of
   endpoints. Read off C at each $v$ in that slice.

Thus dropping occurrence numbers need not lose the row. Decoding first is
different from treating two matches in that row as a joint match.

## How deep must the matrix go?

Assume each new level adds a Mass and its signed offset from the same origin,
with all levels witnessed in **one** original row under one placement. This also
covers a tree of submatrices if its recorded offsets determine the relative
positions of all leaves. Call the number of positions $k$, including the origin.
Count ordered placements, allowing slots to coincide. Lower orders are then
available by repeating a slot. A nested structure with witness pointers can
generate any such level on demand by extending the same placement.

If we pool across rows and keep only these relative counts, there is a sharp
limit. **The smallest collision at order $k\ge2$ needs maximum row length $k+1$
and $2^{k-1}$ rows on each side.** Both lower bounds are attained together. We
compare bags of nonempty rows, ignoring their names and order. The alphabet can
be binary.

| Counts kept | First bag             | Second bag            |
| ----------- | --------------------- | --------------------- |
| All pairs   | `aab bba`             | `abb baa`             |
| All triples | `aaab abbb baba bbaa` | `aabb abab baaa bbba` |

In the second line every triple count agrees, yet the only observed fill of
`a_ab` is `a` in the first bag and `b` in the second. Keeping a common Start and
End preserves the equalities.

**Why the examples work.** Adapt the
[earlier parity example](../../senses/README.md#why-keep-sentence-rows). On $k$
binary slots assign weight +1 to strings with an even number of b's and −1 to
the others. Append a fixed a to every string. Subtract the same weighted list
with a fixed a prepended instead. Terms with both endpoints a cancel. The
remaining strings have unlike endpoints, and their sign is the parity sign of
their first $k$ slots. Each sign has $2^{k-1}$ rows.

Any placement missing a variable slot sums to zero by flipping that slot. A
placement using all $k$ variable slots has a translated copy in the subtracted
list with identical relative offsets and opposite weight. This proves equality
of all order-$k$ counts, even with fixed exterior padding. Keeping the absolute
locations of all $k$ slots would distinguish these bags.

**Why fewer rows cannot work.** All absolute counts on at most $k-1$ positions
can be recovered. For a pattern at nonnegative positions $x_i$, sum over the
Mass of a free origin with offsets $x_i$ to the pattern. Subtract the same sum
at offsets $x_i+1$. Every translation starting after zero cancels, leaving
exactly the desired placements starting at zero. For mixed lengths, pad on the
right with an extra absent-position symbol. Counts involving this symbol follow
by subtraction from unrestricted counts. The number of rows itself is the total
pair count at offset zero minus the total at +1.

Cancel identical rows between bags. Two distinct bags agreeing through $h$
absolute positions must each have at least $2^h$ rows. At $h=0$ their sizes
agree and both are nonempty. Otherwise pick a position varying in the remaining
rows. Split by its value. At least two groups occur on both sides, each still
disjoint across sides and agreeing through $h-1$ other positions. Induction
gives the bound. Take $h=k-1$.

**Why shorter rows cannot work, and what happens at unlimited depth.** The
counts through order $k$ include every contiguous string count through length
$k$. If every row fits, a longest string can only be a whole row. Record its
multiplicity and subtract all contributions of those copies, including
overlapping substrings. Repeat in decreasing length. Thus counts up to maximum
row length recover the entire bag. They cannot recover source IDs or document
order unless those are separately represented.

With **support only**, unlimited depth instead recovers exactly the distinct
rows maximal under contiguous substring inclusion. All such strings occur in the
contiguous layers. Every placement in an included row already occurs inside a
maximal one, even at gapped offsets. For instance, adding `ba` to `aba` changes
no support. Unique boundary symbols at both ends recover all distinct rows,
still losing multiplicities.

These conclusions require access to joint evidence when building deeper levels.
Any deterministic recursion using only the pooled pair counts starts identically
on the two bags in the first line and stays identical by induction. The same
holds for triple counts in the second line. Looking back at occurrences breaks
that restriction. Exact recovery of observed uses alone says nothing about which
unseen uses are valid or what a Mass means.

## Finite check

[Plan](plan.md) · [Enumeration](run.py) · [Tests](test_run.py)

Run from the repository root with Python 3.12 or later.

```sh
python3 -m ai.training.allpairs.equivalence.run
python3 -m unittest ai.training.allpairs.equivalence.test_run
```

Each entry counts distinct signatures among **all** unordered bags of the
indicated number of equal-length binary rows, allowing duplicates. No boundary
symbols were added here. Each cell gets a bit for support or enough bits for the
maximum count so addition never carries into another cell.

| Length | Rows | Pair sets | Pair counts | Triple sets | Triple counts | Intact bags |
| -----: | ---: | --------: | ----------: | ----------: | ------------: | ----------: |
|      8 |    1 |       252 |         256 |         256 |           256 |         256 |
|      3 |    2 |        35 |          35 |          36 |            36 |          36 |
|      3 |    4 |        57 |         291 |         162 |           330 |         330 |
|      4 |    4 |       185 |       2,933 |       2,459 |         3,875 |       3,876 |
|      4 |    8 |       185 |     149,483 |      17,303 |       486,435 |     490,314 |

At length four with four rows, just **one** pair of bags shares a triple-count
signature. The tests also check the single-row inverses through length eight,
the shifted construction with boundaries for orders two through four, and
longest-first recovery on all three-row binary bags with lengths one to three.
These are information comparisons on finite strings, without language scores.
