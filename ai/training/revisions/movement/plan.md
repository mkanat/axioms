# Can a Collection move here? Should it?

The [paper](../../../symbols.md#position-vs-mobility) distinguishes an observed
position from the positions a symbol can occupy. This study uses two versions of
a paragraph as two observations. Then it gives the writer **only an earlier
paragraph from a different page**. There is no supplied position, pair of words,
blank, number of changes, requested output length, or indication that anyone
changed anything.

We ask three questions in order.

1. Given only the old Masses, can repeated changes of signed position predict
   which local passage the later version contains?
2. Can one such change reproduce a complete paragraph, including a different
   number of words, more often than retaining that paragraph?
3. Can we reuse displaced Collections to locate related Masses elsewhere, then
   use those positions to resolve another displacement? See
   [Changing the origin](neighbor/plan.md).

A [separate extension](documents/plan.md) asks what changes when X and Y are
themselves entire paragraphs on the page.

## Scope and decisions made before test

This is a held-out protocol developed on earlier work, the shared development
pages and training. The [earlier reversal experiment](../../reversal/README.md)
discovers arrangements from repeated endpoints. The
[earlier movement search](../../discover_movements/README.md) works from nearly
matching inventories in Tatoeba. Here we allow two intact Collections to cross
even if all their intervening Masses change. The frame, support counts, cutoffs,
scoring windows and tie decisions below are experimental choices motivated by
the paper. They are open to failure. No supplied grammatical categories, edit
script, embeddings, labels or language model enter a proposal.

We use two unpooled comparisons of [2023](../../corpus/articles/README.md) and
[2026](../../corpus/links/README.md) English Wikipedia text.

- **Openings** are primary. For every shared page with text in both versions,
  compare first paragraphs even if they look unrelated. This is the least
  selective check.
- **Paired paragraphs** measure coverage farther into articles. They have
  already passed a test of shared material in both versions. The shared
  preparation requires at least three nonoverlapping, in-order literal triples
  unique in both articles, covering at least 60% on each side, with a lead of
  two triples over competing matches in both directions. This conditions on a
  future match. It favors stability and omits many large changes. Report
  non-opening source paragraphs separately. Never add the totals from the two
  comparisons.

Each comparison has its own training observations and rules. Page IDs assign the
same split across the releases. An internal rehearsal within development keeps
whole pages with nonzero SHA-256 of `movement/` plus decimal page ID, modulo
five, for learning. The remaining fifth are queries. After that rehearsal we use
all training pages for development, freeze the protocol, then evaluate all test
pages once. Source text retains the shared tokenization, punctuation and case.
No other test page can contribute evidence to a prediction. The paired text is
projected to plain old paragraphs before issuing decisions. Each writer sees
only the old file and training products. The decision ledgers precede any answer
checks.

A supplementary [scale comparison](scale.py) pairs the small and full training
decisions on the exact same internal fifth of development, checking both input
passages for equality. It reports offer counts, matches, fresh exchanges and
complete recoveries beside copy losses. The training sets are disjoint, so their
composition changes along with size. This comparison is exploratory and uses no
test passage.

The two corpora extract text differently. Identical page IDs need not imply
identical paragraph boundaries, timestamps, visible content or even a direct
edit between the supplied passages. Report a negative control where the revision
date in the newer source is before 1 October 2023. Keep October through December
2023 in a separate interval and report dates from 1 January 2024 separately. Use
dates only during evaluation. Recovery means agreement between snapshots. A
later revision ID alone cannot establish an intended paraphrase or factual
correction.

## Observe with two origins

Treat any exact adjacent pair that occurs once in each paragraph as an origin.
Use one on either side of an interval. At a paragraph edge, use the edge itself
or the edge together with the one shared token. Demand different first tokens in
the two interiors and different last tokens. Inspect all such intervals with 2
to 28 tokens on each side. Unchanged paragraphs need no search. Skip the search
when either row has fewer than 2 or more than 4,096 tokens. Keep these rows in
all exposure and prediction denominators.

Within each interval find a Mass that occurs exactly once on both sides and
contains an ASCII letter or digit. Expand that correspondence both ways for as
long as all neighboring tokens match exactly. Repeat for every distinctive Mass
and remove duplicate runs. Take two runs X and Y that are disjoint in both
interiors and reverse their order. Keep a unique pair with maximum total width,
requiring at most eight residual tokens in either interior. For overlapping
admissible intervals, take the shortest combined extent first, then earlier old
start, new start, old end, new end. Accept only intervals disjoint on both sides
from all those already taken.

Write the result as

```text
old   U   X   M   Y   V
new   P   Y   N   X   Q
```

X and Y retain their spelling and internal order. U, M, V, P, N, Q can each be
empty. With the start of Y as origin, X moved from `−(|X|+|M|)` to `+(|Y|+|N|)`.
A single example gives two observed positions. Multiple uses of the same
surrounding Masses provide evidence that this change can recur. This finds only
a particular class of movements. Similar words at opposite ends of two unrelated
changes can accidentally appear to have moved.

## Reuse positions by changing their occupants

Retain U, M, V, P, N, Q literally. Keep each of X and Y either literally or with
its positions open to another Mass of the same visible form. A run of ASCII
letters in one token gives `_U` or `_L` according to its initial case. An ASCII
decimal token gives `_D`. Other tokens remain literal. Require more than one
actual occupant for each Collection containing an open position. The width of a
particular frame remains fixed. Different frames can have different widths for
both input and output.

Take all combinations of zero, one and two exterior Masses on the left and right
of the old interval. Also try three or five on either side alone or both sides
equally. The paragraph boundaries count as literal positions when reached.
Require at least two literal old positions overall, including any within X, Y
and the intervening material. Retain only frames witnessed on at least three
training pages. Keep each page once per frame, even with several observations.
Also record the first source page, old row and start for inspection.

For each frame count **every** training page containing the old positions,
including completely unchanged paragraphs. A repeated source can offer several
changes. The numerator counts observed crossings of that frame. The denominator
counts pages with any old match to the frame, without testing the later
eligibility restrictions. It is a deliberately broad comparison of two sets of
pages. The ratio measures observed support across pages. Its interpretation for
any particular site is uncertain.

## Decide from one earlier paragraph

Align each retained frame on its literal old positions and verify all columns.
Substitute the real X and Y from the query. Require differing first and last
Masses, with a distinctively identifiable token in each mover as above. Take the
old text bounded by two tokens on each side, using Start or End where fewer are
available. Require this bounded original exactly once in the paragraph and the
bounded new version absent. These checks use only the original paragraph.

Prefer the largest fraction of source pages witnessing the movement, then more
witnessing pages, more literal old positions, a longer old interior, an earlier
position and earlier catalog order. Issue at most one change per paragraph.
Preserve all text outside it.

- **Majority** is the main policy. Change only when more than half the exposed
  training pages support the movement. Retain the original on all other rows.
- **Any** shows how often the same search can suggest something, regardless of
  support share. This tests the failure mode of treating every witnessed
  possibility as a reason to revise.
- **Whole** is a second policy added after early development revealed a gap
  between local and complete recovery. Rebuild the inventory using only
  observations for which this one movement recovers the full newer paragraph.
  Apply the same variation and three-page requirements. Among eligible proposals
  require more such pages than pages with any wholly unchanged matching row.
  Prefer the largest share of complete pages out of these two counts added
  together, then more complete pages, then the main rank. One page with two
  different paragraphs can contribute to both counts. Use this policy directly.
  Its additional majority-filtered output is a diagnostic.

On identical inputs compare additional searches under both majority and any.
Keep the same rank except where stated.

| Name      | Restriction or change                                                                                                                                                  |
| --------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `count`   | Prefer number of supporting pages before the share.                                                                                                                    |
| `literal` | Keep X and Y fixed in full.                                                                                                                                            |
| `slots`   | Require at least one open position.                                                                                                                                    |
| `roles`   | Require X and Y each to have moved on that side in another observation with the same six literal surroundings, possibly separately and with different partner lengths. |
| `single`  | Require one token apiece for X and Y.                                                                                                                                  |
| `bare`    | Remove all exterior constraints.                                                                                                                                       |
| `near`    | Permit at most one exterior position per side.                                                                                                                         |
| `ten`     | Require ten or more supporting pages.                                                                                                                                  |

## Score every issued and withheld change

The **primary local comparison** reports how often the newer row contains the
exact proposed interior with both old two-position flanks, versus the unchanged
bounded interior. A shifted absolute start is allowed. Record both, neither, and
wins and losses by page. The **complete comparison** counts a gain only when the
full proposed paragraph is byte-for-byte equal as tokenized, and a loss if the
unchanged paragraph was already right. Retaining the original elsewhere
contributes zero net gain. Report total eligible rows, pages, changed rows,
unchanged rows, offers and abstentions. Always give full-denominator effects as
well as results among proposals. Changed-only and independently detected
crossing subsets use future evidence strictly for diagnosis.

A supplemental check after development strips both exterior guards. Where the
old interior occurs once and the proposed interior is absent from the old row,
record either interior anywhere in the new paragraph. An extra neighboring
change can prevent strict recovery. This looser check can count unrelated
occurrences.

For each issued proposal assess the following same-site alternatives. No
alternative searches for a more favorable location.

| Form                  | Contents                                                                                                    |
| --------------------- | ----------------------------------------------------------------------------------------------------------- |
| Fixed positions       | `P X N Y Q` changes only the surrounding words.                                                             |
| Original surroundings | `U Y M X V` moves the Collections alone.                                                                    |
| Facing Masses         | Swap only X's last token and Y's first, leaving the other tokens in their old positions within `P X N Y Q`. |
| Retain                | Keep `U X M Y V` unchanged.                                                                                 |

Some controls coincide. For example, facing and full exchange are the same when
both movers have length one. Report a stricter subset where the four active
interventions all differ and each bounded output is absent in the old row.
Compare unpaired search variants across all rows by net full-paragraph gain with
retention on abstention, then compare local successes where both issued
proposals at different starts, with different old widths or with different
proposed interiors. Equal decisions are excluded from these paired counts.

Report longer and shorter changes, preserved token inventories, multi-token
movers, and changes with and without decimal tokens. A fresh exchange is an
ordered pair of movers never observed in that six-part surround. Distinguish
both movers individually witnessed, one only and neither. This does not imply
that their resulting words have never occurred together.

For the main policy and its unrestricted counterpart, search every paragraph of
**both training snapshots**, folding case in this check only. Search old and
proposed interiors, both bounded versions and a 32-token view with the interior
as close to centered as the edges allow. Give the extra token to the right when
the exterior size is odd. If the old paragraph has at most 32 tokens require the
full paragraph with both edges. Reuse exactly the same exterior after
replacement. Report exposure even without an observed movement, absence of the
proposed interior from both training snapshots, and absence of both full
windows. These checks do not exclude approximate copies or sources outside the
supplied training data.

Show the first proposal per page, signs of the summed changes per page, the
first occurrence of each exchange, bounded old source, old paragraph and
template. A template here retains the six surrounding strings and the exact
width and visible form of each mover. Remove the most frequently proposed
template and the first five by proposal volume, breaking ties in input order.
Also exclude any exchange with one of the three recurrent X beginnings from the
[opening study](neighbor/plan.md) anywhere in the old or proposed interior. This
tests whether results depend on a family that can span many templates. These
checks test concentration. They do not turn formulaic passages into independent
observations.

The [masked readings](reading.md) concern whether the output reads well and
preserves an assertion. They cannot validate facts and play no part in the
search. A plausible revision and an actually observed revision answer different
questions.
