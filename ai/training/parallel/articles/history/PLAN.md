# Does agreement among earlier paragraphs help?

## Decision made on development articles

Use the same selected openings as the surrounding article study. Before looking
at any outcomes on the test articles for this comparison, fix the following
question. Does a set of earlier paragraphs improve exact continuation over
taking the best single paragraph, **after** removing the requirement that the
chosen paragraph repeat a changed word?

We tried several rankings on development articles. They included ordering by
recency, signed matches, suffix length and ordered overlap, ranking by agreement
on part or all of the proposed ending, limiting the number of supporting rows,
and different combinations of the earlier interval projections. Letting all rows
with a common three-position ending compete produced a large development gain on
its own. A longer common suffix followed by cross-row agreement did well both
overall and on openings with six remaining positions. Credit for different
original endings added little on development. We retain that tie rule to test
the idea that two different old endings are more informative than one repeated
twice. Report its effect separately.

## Observations used

Use [the visible prompts](../origins.py), preserving case and punctuation. Among
the previous 16 paragraphs on that page, consider each earlier cut at positions
4 through 64, inclusive, with the same final three visible Masses. The paragraph
may end right at the cut. Align equal Masses in order before the final three
positions, then align the final three exactly. Keep one cut per paragraph by
maximizing, in order, the fraction of the longer opening matched, match count,
number of agreements at equal signed distances from the cut, recency and
preference for a shorter opening. Call this order the original rank. No target
length or later text enters any of these choices. Supplying earlier rows from
the same article is part of the prompt.

Each earlier paragraph supports up to four continuations from
[the shared interval methods](../propose.py), in this order.

1. Transfer whole changed intervals from the opening to their repeats after the
   cut.
2. Copy the original ending.
3. Transfer a repeated part of a changed interval at the same distance from its
   left edge.
4. Do the same from its right edge.

The last two methods take disjoint recurrences in the first six positions of the
earlier ending that include a missing alphabetic spelling. Each uses the
corresponding part of the new interval when present. For every proposal, keep
the first six positions with End included once if it falls within the window. A
paragraph supports each distinct proposal once.

Among pairs of an earlier paragraph and one of its proposals, maximize the
following in order.

1. Length of uninterrupted exact suffix match before the cut.
2. Count of all earlier candidate paragraphs supporting this proposal, including
   supporters with shorter matches.
3. Count of distinct original endings among those supporters, using the same
   six-position horizon.
4. Original rank.
5. Preference for the earlier proposal in the four-item order.

This rule is called **agreement**. The selected donor must have the longest
suffix. A shorter suffix can still contribute support. With a single candidate
paragraph, the rule reduces to whole-interval transfer.

## Comparisons

- **origin** uses the original selected paragraph, cut and whole-interval
  transfer including the original recurrence requirement.
- **ordered** takes the first unrestricted donor by original rank with
  whole-interval transfer.
- **single** takes longest suffix, breaking ties by original rank and
  transferring whole intervals. This is the primary comparator.
- **copy** copies from that same single paragraph.
- **literal**, **transfer** and **both** use the agreement rule with only
  copying, only whole-interval transfer, or both respectively.
- **count** omits the distinct-original-endings tie rule. **twice** also caps
  the number of supporters at two.
- **rotate** preserves each donor's ending and original rank including its
  suffix score. It pairs that ending with the next donor opening in
  chronological order, wrapping around. The new pairing changes the inferred
  intervals. Copying is still available. This checks the importance of observing
  a recurrence on the correct row.

## Scoring and scope

The primary outcome is exact agreement with the authored six positions or
through End if earlier, case and punctuation included. Report the raw count and
paired wins and losses against **single**. The primary set excludes openings
whose paragraph, original donor, or any competing donor has an exact
whole-paragraph match or a contiguous match of at least 32 case-folded positions
to training. Apply exclusion after prediction. Report all openings and exclusion
of only the target and original donor for comparability. Exclusions limit
repeated material in this shared evaluation even though the rule here reads no
training articles.

Show how many pages improve or worsen and the mean change when each page
receives equal weight. Remove the largest one and ten pages by number of cuts on
each panel, and separately remove the single page with the greatest gain. Break
ties by first appearance. Also check the first selected cut per paragraph when
that cut survives the exclusion. Different cuts from one article are dependent
observations.

Additional diagnostics include exact next one, three and six positions when
available, six text positions with no End, case-folded agreement, openings with
multiple candidate paragraphs, openings with at least 12 lowercase alphabetic
tokens and at least two thirds alphabetic tokens, and endings with at least two
alphabetic words. For the latter, check whether that run of words is absent from
each preceding paragraph within the sixteen and from the current visible prefix
after case folding and dropping nonalphabetic tokens. This is novelty within the
prompt. It says nothing about absence from training. Inspect the subset of
outputs supported by two or more paragraphs and by distinct old endings. These
last subsets describe predictions, so their accuracy cannot establish the causal
benefit of support. Report coverage by any available proposal and by those
eligible under the longest suffix.

Several investigations share the held-out articles. This study uses their test
split only after fixing the rules above. Development results guided the design.
The test comparison concerns a selected minority of possible openings and makes
no estimate of general English continuation ability.
