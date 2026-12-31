# Before scoring the game years

Can the two requests pick out different positions in an article even when
neither event word occurs there?

- The Major League Baseball debut of X was in
- The final Major League Baseball game of X was in

Use the [9,174 names](../baseball/README.md) as supplied, with the subject
delimited, and supply the answer shape of a four-digit decimal token. Use
[exact folded headings](../run.py) and the
[2023 training articles](../../corpus/articles/README.md). Keep missing pages
and namesakes. The calculation uses spelling equality and position, with no list
of possible years or numerical ordering of years.

## Discovery

Use [the exclusion list](../transfer/discover.py) of 10,096 folded names and the
shared three-word topic in the opening paragraph. We explored aggregate counts
on discovery pages, including nearby phrases, punctuation, numbers inside
parentheses and words before numbers. Requiring whole tokens instead of
substrings reduced the discovery sample from 15,323 to 15,006 pages and changed
the leading origin from `baseball` to `league`. We have seen the discovery
counts and the panel sizes published with the reference. We have not inspected
individual test articles, game labels or predictions.

1. Align on each nondecimal token's first occurrence in the opening. Take the
   first and last four-digit spellings to its right up to the paragraph end.
   Require distinct spellings here. Where one repeats in a later paragraph,
   record the words unique to either request within twelve tokens on either
   side, stopping at a paragraph break or `. ! ?`. Count each opening origin,
   cue and position once per page.
2. Pair one cue from each request. Require opposite preferences with a count
   excess of at least 50 pages apiece. Prefer the largest product of the two
   excesses, then lexical origin and cue order. Retain all qualifying origins
   for that cue pair and direction in ranked order. As a check, repeat after
   giving each opening the next page's later observations, wrapping around.
3. Realign on the top origin. Where exactly two different four-digit tokens
   follow and have a single token between them, keep their two immediate
   predecessors. The first predecessor can be the origin itself. Count pages
   where at least one endpoint repeats near its expected cue, and separately
   near the opposite cue. Keep predecessor pairs with an excess of at least ten
   supporting pages.

## Prediction and comparisons

Use the first of up to five paragraphs with a retained origin followed by a
four-digit token. Choose the strongest such origin and take the two outer years
after its first occurrence, allowing a single year for both. Prefer the earliest
observed four-token form from step 3 within that span, starting as early as the
origin. Assign the two positions in the discovered direction. This is `both`.
Abstain if no proposal exists.

Remove the interval preference (`basic`), restrict to the opening (`lead`), or
keep the winning origin alone (`one`). Compare with the opening's outer years,
the most frequent year in the whole page, and the nearest year to each cue
anywhere under the same twelve-token limits. For ties use the earliest
occurrence, searching left before right around each cue. Give three comparisons
the intended first-to-last order by hand. Use the first paragraph with any
remaining years after skipping two years of the opening, after the first `)`, or
after the shared three-word topic. Stop after five paragraphs in all three. Also
swap the two proposed answers and circulate whole pairs among matched pages in
token-count then ID order.

## Outcome

Hash the plan, code and discovery table before prediction, then the full output
before reading the checksummed reference. Use only columns six and seven for
answers. Primary outcome is both years exactly right and different, out of all
9,174 people. Compare gains and losses, including against the hand-given order.
Report individual results, abstentions, both-year results for 6,032 distinct and
3,142 same-year records separately, source availability and matched articles
with neither selected cue. A shared year cannot demonstrate a successful change
of role. Take examples in player ID order, starting with the first success
without cues, shared-year success, interval gain, interval loss and miss despite
both years being in the first five paragraphs.
