# Which positions follow a change?

These are interventions on the
[paper's observed positions](../../../../symbols.md#position-vs-mobility). The
writer sees only an altered paragraph. Its reply is compared to a description
with a specified alteration, including all the surrounding positions and End.
This tests the transport of written material. A copied replacement can be
misplaced, and even a correctly placed one can turn a statement false.

## Which origin?

Consider the [invented illustrator example](two.md). X names the illustrator, Z
names the organization. Let X and Z stand for their respective replacements
after the edit. The new X takes two words. Count from the first word of each
name and place End one step beyond the final word. Each cell below gives the
single observed difference in position,
[first minus second](../../../../symbols.md#4-combining-the-matrices).

| Row                   | Z from X | X from Z | Z from End |
| --------------------- | -------: | -------: | ---------: |
| Paragraph, original   |       −2 |       +2 |         −5 |
| Paragraph, changed    |       −2 |       +2 |         −6 |
| Description, original |       +3 |       −3 |         −1 |
| Description, changed  |       +4 |       −4 |         −1 |

The two names occur in opposite orders across the rows. Exchanging origins
reverses the sign within either row, as the paper predicts. After X grows, Z
keeps its distance from X only in the paragraph. Z keeps its distance from End
only in the description. A writer that puts Z at its old short position would be
one place early. The two-change test checks both placements in the generated
row, even when the paragraph alone gives the opposite order.

## Development

The [first intervention](plan.md) finds one word X used just once on each side
and a nearby word Z, of the same length, used once in the paragraph and absent
from the short row. Of 12,072 eligible pages a fixed hash selects 4,096. One
request per page is unchanged and the rest alter those positions. Reordering the
requests and changing their ordinals preserves the untouched responses on all
4,096 pages for each of 55 writers.

For a fresh word Q, copy its spelling into the long row at X or at Z. Also try
the same letters as two tokens. Count placement at the original short position
of X, even when another part of the answer is wrong.

| Writer              | Q at X | Q at Z | Two tokens at X | Two tokens at Z |
| ------------------- | -----: | -----: | --------------: | --------------: |
| Shared              |      0 |      0 |               0 |               0 |
| Repeated            |  1,413 |     11 |           1,325 |               8 |
| Wider               |  1,509 |      9 |           1,452 |               7 |
| Selected            |  2,008 |     22 |           1,943 |              19 |
| Matched raw control |      0 |      0 |               0 |               0 |

The selected writer gets all four questions right through End on 1,023 pages.
When the two original words trade places, exact recovery of the corresponding
change falls to 344 pages. In 896 cases the writer gives the original publisher
description without making the intended swap. On 245 pages the writer answers
**all six** questions as specified.

## Follow-up questions

- [Competition](competition.md) compares Q to an ordinary familiar word. Keep
  the old X visible in a new place, or replace it by a word of similar
  frequency. This separates two things that changed together in the original
  swap.
- [Two changes at once](two.md) requires two positions to move even when they
  occur in opposite orders in the long and short rows. Check whether two
  successes separately imply a success when both changes are present together.

In every case the initial selection uses positions in the actual description.
Only the writer is blind to them. These are conditional tests of position, with
no claim about the prevalence of such cases across all English.
