# Discovering formulas for several rank sequences

A single formula for the whole list can be hard to find even when many pieces
have a common rule. Three published methods suggest how to search for such a
rule. The application to blocks of ranks below is a proposal.

## Choosing a family of expressions

In
[Symbolic Regression with a Learned Concept Library](https://arxiv.org/abs/2409.09359),
Grayeli and colleagues use the best expressions found so far to develop
descriptions in ordinary language that guide further searches.

Suppose a search on separate blocks of ranks often finds a good formula for
every other entry. We could record the observation as “the even and odd
positions each follow a straight line.” From this we can generate a whole family
of candidates. For each position $i$ starting at zero, let $q$ be the quotient
and $r$ the remainder when we divide $i$ by two. Try

$$
f(i) = a + bq + cr + dqr.
$$

The even positions give $a+bq$. The odd positions give $(a+c)+(b+d)q$. The two
lines can have different starting values and different slopes. The same idea
works with three or more interleaved sequences.

## Computing the constants

In
[Discovery of Exact Equations for Integer Sequences](https://doi.org/10.3390/math12233745),
Gec, Džeroski and Todorovski introduce Diofantos. It adds products of variables
to its candidate terms and solves linear equations for integer coefficients.

For our example, try to reproduce this block.

| Position | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| -------- | - | - | - | - | - | - | - | - |
| Rank     | 1 | 5 | 3 | 6 | 5 | 7 | 7 | 8 |

The first four entries give us four equations.

$$
a=1,\qquad a+c=5,\qquad a+b=3,\qquad a+b+c+d=6.
$$

Solving them gives $f(i)=1+2q+4r-qr$. The remaining entries check the formula.
If an entry disagrees, we have ruled out an exact fit for this entire family on
this block, since the first four equations determine all four constants.

## Testing a formula against other blocks

In [Alien Coding](https://arxiv.org/abs/2301.11479), Gauthier, Olšák and Urban
check a candidate program against many integer sequences at once by organizing
them into a tree.

We could apply this to blocks of the same length. Start all blocks at the root.
Group them by their first rank. Within each group, divide them again by their
second rank. Continue through the last rank. A candidate that depends only on
position follows one path through this tree. If it produces 1, 5, 3, 6, for
example, only the blocks starting with those four ranks are still possible exact
matches. If a branch is absent, the exact search for this candidate ends.

For the particular family above, we can go further. Group blocks by their first
four ranks and derive just one formula per group. Check its remaining outputs
once against the tree. The first four ranks also suffice to store its constants.
With four bits per rank, this costs two bytes instead of four for our example,
before counting any instruction identifying the formula.

## Testing whether the search saves space

Compare the result with a dictionary of repeated blocks. If every occurrence of
a block uses the same formula, a dictionary can also share that block. Measure
how much we save by storing each distinct block as a formula. Include the
instructions, the block references and any corrections. For approximate matches,
keep searching after a mismatch if the corrections might still cost less than
storing the block directly.

## Exact fits in the two rank lists

We tested the proposed family directly on every 32-entry window of the
[two completed lists](../#input-files), including overlapping windows. We
allowed from one to eight interleaved lines with different coefficients in each
window. **Every exact fit was a constant window.** There were 4,697,605 such
windows in the graph list and 132 in the word-vector list out of 18,717,990 in
each.

For a stride $p$, positions $j$, $j+p$ and $j+2p$ must lie on the same line. The
sum of the outside ranks must equal twice the middle rank. Conversely, if every
such triple passes, each subsequence has a constant first difference, so a line
reproduces it exactly. We used this test in place of explicit formula generation
and tree construction.

Here is the full test using Python and NumPy from the repository root. The
stored ranks have one subtracted, which preserves the test. Cumulative counts
let us check a window by subtracting the counts at its endpoints.

```python
import numpy as np


def all_true(mask, width):
    counts = np.empty(len(mask) + 1, np.int32)
    counts[0] = 0
    np.cumsum(mask, out=counts[1:])
    return counts[width:] - counts[:-width] == width


for name in ("word", "semantic"):
    data = np.fromfile(f"tmp/{name}-ranks/ranks.bin", np.uint8, offset=10)
    x = np.column_stack((data % 16, data // 16)).ravel()[:-1].astype(np.int16)
    constant = all_true(x[1:] == x[:-1], 31)
    print(name, len(constant), constant.sum())
    for p in range(1, 9):
        triples = x[2 * p :] + x[: -2 * p] == 2 * x[p:-p]
        ok = all_true(triples, 32 - 2 * p)
        assert np.array_equal(ok, constant)
```

This rules out exact nonconstant fits of this kind on any longer contiguous
block too. Every adjacent pair in a longer block belongs to a 32-entry window.
The result leaves open shorter blocks, other orders of the entries and functions
that use corrections.
