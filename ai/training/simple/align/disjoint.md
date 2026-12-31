# Can two learned origins meet without any shared words?

The [additive transfer](addition.md) still needs a literal anchor. Can the
system use two already learned relationships to align paragraphs whose visible
vocabularies are disjoint? This deliberately severe test makes the earlier
alignment evidence essential. I chose the test after the main recognition and
replacement trials on calibration and development. At this point I had seen the
numbers of learned relationships retained by the filters below and had not seen
any results with disjoint vocabularies.

## Remove every shared spelling before measuring position

1. Start from the first [unpaired exchange table](exchange.md). Keep a
   relationship X ↔ Y only if X never appears anywhere on the Simple side of the
   table and Y never appears anywhere on its ordinary side. This leaves **493**
   ordinary spellings paired with 493 different Simple spellings. All 986 are
   distinct.
2. In the [usual unpaired pools](direct.md) retain **only** the left spellings
   in ordinary English and **only** the right ones in Simple. No possible pair
   of visible documents now shares any spelling. Preserve every surviving
   position. Run the ordinary visible and hidden masks before this restriction.
   The earlier unpaired training texts were available with shared words.
3. Give a correspondence its own index, which lets us ask where the supposed
   counterparts first appear. Count each once per paragraph. An article
   containing a word from the wrong side of the table receives no evidence from
   that occurrence.
4. Compare to changing all the partners by [rotation](exchange.py) within the
   same restricted lists. Also repeat the original restriction after the second
   round, and with the supplied intervals. Run one additional control on the
   **265** first-round relationships whose first letters differ, and rotate
   these too. This last rotation can happen to pair words beginning with the
   same letter.

## Evidence from one or two correspondences

A shared correspondence index can propose a counterpart if it occurs on one
through 64 pages of each edition. Another origin consists of **two** distinct
correspondence indices whose first occurrences lie at most three original
positions apart. Count each such unordered pair on one through 64 pages of each
edition before examining direction and exact distance. Keep the same eligible
pair proposals for ordered and reflected comparisons. For each method below
require at least one contributing origin. A method which sees none abstains.

- `word` uses a single correspondence at a time.
- `unordered` uses two nearby correspondences without considering direction.
- `ordered` and `opposite` require the same order or opposite orders.
- `signed` and `reflected` require the same signed distance or its negative.
- `joint` counts both word agreements and signed agreements.

Prefer more distinct contributing origins, then a smaller total number of
supporting rows for the rarest of them, then more shared correspondence indices.
Keep the same tie rule as in the direct experiment. Calculate the reverse ballot
before opening the scoring key.

The first question asks how many actual counterparts can be selected by `signed`
in the full disjoint first-round table in the visible Simple→ordinary search.
Give both the rotated and reflected comparisons. Compare to the simpler
single-word and weaker-order alternatives. Include all questions in the
denominator and report proposals, ties, unique reciprocal choices and the number
of wins unavailable to the direct search. Report the reverse and hidden
experiments separately. Mark cases where even the two original introductions
shared no lexical words under the given projection. This additional subset is
determined **only for scoring**. A success on the disjoint projection does not
entail that the two writers themselves used different words throughout. Related
spellings, fixed expressions, repeated passages and facts peculiar to one entity
can all identify a page.
