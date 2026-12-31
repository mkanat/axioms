# Can a partner help choose among a word's own endings?

Take the prefix
[`totally thrown`](https://en.wiktionary.org/w/index.php?oldid=90118065#English).
Among the observations centered on `thrown`, both `in` and `by` had been seen at
+1, but neither with `totally` at −1. The book table recorded `thrown in` 2,799
times against 1,157 for `thrown by`. One partner of `thrown` from the earlier
[open position search](../../../../meaning/open_transfer.md) was `taken`. The
books supported `totally taken by`. Using that extra witness brought `by`, the
actual next word, into the first five choices.

At
[`overwhelming gratitude`](https://en.wiktionary.org/w/index.php?oldid=92014872#English)
the next word was `towards`. Both `towards` and `behind` had one observation in
this exact position. Ignoring `overwhelming`, `towards` had 613 against only
four for `behind`. But the earlier position search had linked `gratitude` with
`terror`. Using the additional witness at `overwhelming terror` promoted
`behind` and lost the answer.

These are two of [all ten changes](tables/trace.txt) in top-five recovery on the
main test. The examples were chosen for illustration after scoring. The snippets
are folded to lower case and credited to
[English Wiktionary contributors](../../../../corpus/entries/README.md) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The table links
each example to the entry or, where available, the exact revision.

## The test

[Substituting a different origin](../README.md) helped some continuations but
cost many more. Here a word x keeps **all its own candidate endings** from the
book observations. An ending qualifies if it was observed at +1 from x and is
alphabetic. The partner can change their order. Can it distinguish between
choices that are equally well supported at the two visible positions?

The [plan](plan.md) was fixed before the additional examples. We removed texts
overlapping the earlier example inventory, the books and the earlier training
corpora under the [joint screening procedure](../further.md). We used the same
[table of book observations](../table.sha256) without changes. We kept the two
tokens at the end of the visible prefix, including punctuation if present. No
endings, other portions of the examples, dictionary labels or spellings of the
entry heads were supplied separately.

- **Highlighted** means the final visible word x was itself a highlighted entry
  head. This is the primary test, with 1,025 prefixes and 796 distinct spellings
  of x.
- **Other** means a separate position in a new example. Neither x nor the
  requested next word is the highlighted occurrence. There are 8,713 prefixes
  with 2,401 spellings. This is a different population of words.
- Within the two panels together we test each ordered pair of visible tokens
  once, giving preference to a highlighted site. A single spelling can have at
  most sixteen prefixes in a panel. Use one site per new example.
  [Counts before and after](tables/questions.txt) give the discarded cases.

For each ending count its observations at +1 from x. Call this D. Count
observations with the actual predecessor at −1 too, giving J. The **literal**
rule prefers higher J, then higher D. The **partner** rule gives first
preference to J as well. Within a tie, count the distinct proposed partners with
the required predecessor and ending together, then use D if still tied. All
partners had been proposed from the Brown and Books positions. Nothing about the
new examples changed the lists.

## Did the additional observation help?

For each spelling, average its credits across prefixes, then give every spelling
equal weight. Each column reports the percentage of actual next words recovered
in one or five offers. Split credit over all ties at the cutoff. A missing offer
earns zero credit. Compare these [results](tables/results.txt) within each
panel.

| Evidence used in order                 | Highlighted, one | Highlighted, five | Other, one | Other, five |
| -------------------------------------- | ---------------: | ----------------: | ---------: | ----------: |
| Literal, then direct counts            |            17.25 |             34.32 |  **19.54** |   **40.12** |
| Add the proposed partners              |            17.31 |             34.63 |      19.40 |       39.80 |
| Use matched replacements               |            17.22 |             34.36 |      19.36 |       39.82 |
| Rotate each partner's following column |            17.29 |             34.57 |      19.40 |       39.70 |
| Count any other available origin       |            17.67 |             34.90 |      18.66 |       38.43 |

Partner support altered top-five credit distributions on 141 of the 1,025
highlighted prefixes. It recovered **six** endings and lost **four**, moving
from 343 to 345 correct across the 1,025. Rotating the partners' following
columns by one observation also gave 345. That preserves every marginal count
while often breaking the observation of both positions together. Counting all
other origins admitting the predecessor and ending gave 351.

On other sites, using partners changed the five leading choices on 1,217 of
8,713 prefixes. Giving each spelling one comparison, it did better than the
literal rule on **29**, tied on 2,309 and did worse on **63**. The more
conservative rule of asking the partner only after both J and D tied changed
none of the highlighted top fives and only six at other sites.

Of the requested endings, 898/1,025 and 7,843/8,713 could be offered at all. A
partner here cannot propose a completely unobserved continuation of x. Removing
even four consecutive alphabetic words covering x in common with training left
510 highlighted prefixes. The literal and partner rules recovered 98 and 99 of
them. Restricting to spellings absent as heads of every earlier
[question](../plan.md) left 675 highlighted prefixes. Each rule recovered 233.

## Separate book sets

The observations were divided at a book boundary after the first 14,195 retained
books, with 14,195 remaining. In one direction, only the first set can supply an
observation at x. Every partner must supply its evidence from the other set.
Then reverse the roles of the book sets. The numbers are top-five recoveries
with fractional credit across the same 1,025 and 8,713 prefixes, before
averaging by spelling.

| Observations for x | Highlighted, literal | Highlighted, partner | Other, literal | Other, partner |
| ------------------ | -------------------: | -------------------: | -------------: | -------------: |
| Both sets          |                  343 |                  345 |       3,549.55 |       3,513.50 |
| First set          |                  334 |                  340 |       3,518.08 |       3,500.75 |
| Second set         |                  341 |                  344 |       3,536.40 |       3,504.00 |

The small positive count on highlighted words survives the book split in both
directions. So does the decline elsewhere. The two settings use different words
and contexts. The controls leave little reason to expect a general benefit from
prioritizing these partners over direct counts.

## Reading the controls

In the full [table](tables/results.txt), phase 0 uses both sets of books. Phases
1 and 2 use the first and second set for x, respectively. `heads` counts
spellings and `prefixes` counts forecasts. `offers` counts nonempty candidate
sets and `eligible_answer` counts appearances of the actual answer anywhere in
the candidate list. `head_pct` averages percentages by spelling. `prefix_pct`
uses individual forecasts.

The [additional rules](plan.md) count support in the +1 column alone, partners
in the same two-place frame, partners after rotation, and all 4,344 available
origins apart from x. Product checks use counts of combinations of a direct
observation and a supporting origin. Frequency controls average over all five
sets of earlier replacements. `hold` uses J and D, then broad support, then the
number of partners supporting +1. `hold_partner` breaks remaining ties by joint
partner support.

Changes refer to a difference in the distribution of top-k credit among the
candidates. `wins` and `losses` compare each method to the literal rule after
averaging within each spelling. For `hold_partner` the comparison is with
`hold`. `repaired` gives total credit where the comparison received none.
`missed` reverses this. The columns beginning with `partner_` count wins and
losses for the main partner rule relative to each row.

See the [reproduction steps](../further.md) and
[independent checks](tables/audit.txt). The separate
[study of article prose](../../../../prose/partners/plan.md) suggested the
rotation and product controls. The present forecasts and test inventory are
separate.
