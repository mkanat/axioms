# Can the paragraph assignment locate a word?

The [marker check](plan.md) identified many passages using only visible
Collections. In the development sample it also found that unordered Collections
and simple counts of distinctive words were strong controls. Can we now ask a
more precise question about position? This supplement was designed after that
check and before measuring word locations.

## Visible information

Use the same page sample and withheld case-folded families. Paragraph boundaries
and lengths are visible in both releases. Neither the spelling nor any
Collection touching a withheld position can help align a passage or project a
location. We tell the procedure **which earlier position** we want to follow.
The requested word might have disappeared entirely. Choose among all positions
in the selected later paragraph, without a list of eligible slots.

- The main questions concern **old occurrences**. Take every earlier paragraph
  having an alphabetic withheld token with exactly one occurrence of that
  case-sensitive spelling in that article. Select one of these spellings by the
  fixed marker priority. No examination of the new text is required to ask this
  question. Credit a prediction if the same exact spelling occurs at that
  specific later position. A spelling which has disappeared earns no credit,
  including on abstention. Report how many remain in the article and in the
  chosen paragraph.
- For comparison repeat on **shared occurrences**, selected as in the first
  audit. This restricted population allows a direct test of coordinate recovery
  when the same spelling occurs exactly once on each side. An exact hit is still
  only a statement about Mass.
- In both panels choose a later paragraph by the most disjoint matching visible
  triples in order, breaking ties by first position. Abstain if there is no such
  triple. Report separately the subset accepted by all the original coverage and
  margin rules after masking. Keep all failure counts and check a single
  question per article.

## Coordinate comparisons

Let the earlier position be `p`. Each observed origin `a` that appears at `b` in
the chosen later paragraph gives one possibility, `b + (p - a)`. Follow either
individual visible Masses unique in both articles, or the centers of visible
triples unique in both. No variable is estimated from desired answers.

1. Compare with keeping the coordinate from Start, keeping it from End, or using
   the relative position of the center of the token within the row.
2. Use the nearest origin. For a direction check reflect that distance around
   the later origin with the opposite sign. Try each direction separately using
   only the closest origin on the corresponding side of `p`.
3. Let each origin propose a position and choose the column with most support.
   Count every matching triple center or every matching individual word once.
   Both distance and vote ties favor the earlier occurrence among the nearest.
4. Demand agreement between the nearest left and right origins, or use the
   relative coordinate of `p` in the interval between them when the same order
   survives. For interval arithmetic the first coordinate is zero and halves
   round upward. Neither comparison receives a boundary origin to supply a
   missing side.
5. Repeat the nearest and agreement tests after withdrawing every origin with a
   member closer than ten positions to `p` in the earlier paragraph. This
   restriction applies to locating the marker within a paragraph. The initial
   paragraph assignment still uses all visible triples.

Out-of-range proposals abstain. Score the raw decision without substituting
another method. Compare directly to retaining the old coordinate within the
chosen new paragraph and to the nearest individual word. Show separately cases
where the unique surviving marker has changed distance from both boundaries.
This last check deliberately selects failures of the Start and End comparisons.
It is a diagnostic of displacement, not a general accuracy estimate.
