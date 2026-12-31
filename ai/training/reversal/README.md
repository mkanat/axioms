# When changing order also changes the words

Given `the voyages of Sir Francis Drake`, the program writes
**`Sir Francis Drake 's voyages`**. It found the two orders by aligning other
pairs of endpoints, without being given any of the connecting words. The first
phrase came from an article about crabs and the second turned up in a different
article. No paragraph in the discovery set contained both `voyages` and
`Sir Francis Drake`.

This is evidence about _possible positions_. To test whether a rewrite also
preserves _Meaning_, two AI readers per panel independently compared edits in
full sentences. Both readers accepted 15 of the first 48. A fresh pair accepted
64 of 144 in a later test. One failure illustrates the distinction. The phrase
`the town of Gatooma` became `Gatooma 's town`. That makes the town sound like
something belonging to Gatooma. The same exchange
[supplies next words](#can-the-exchange-supply-a-next-word) for prefixes such as
`Uncle Remus's`. On WikiText, choosing frequent words after `'s` did better than
using the exchange to rank unseen placements.

## Try it

After [preparing WikiText](../corpus/README.md), run from the repository root.
The first command learns the rule and runs the transfer study. On this machine
it took about 80 seconds and 1 GiB of memory. The rewrite command uses the saved
rule and the later check on two-word boundaries. Separate punctuation and `'s`
with spaces as in WikiText.

```sh
python3 -m ai.training.reversal.run
python3 -m ai.training.reversal.run --rewrite \
  "the voyages of Sir Francis Drake" "In Dunhill 's case" \
  "Major Tarver 's proposal" "the town of Gatooma"
python3 -m ai.training.reversal.panel
python3 -m ai.training.reversal.partners
python3 -m ai.training.reversal.edge
python3 -m ai.training.reversal.prefix
python3 -m ai.training.reversal.prefix --prompt "Uncle Remus's"
python3 -m unittest ai.training.reversal.test_run
```

The optional [PG-19](../corpus/README.md) check streams the prepared training
text in about two minutes. Add `--panel-only` to skip that pass. All scripts use
the standard library.

```sh
python3 -m ai.training.reversal.boundary
python3 -m ai.training.reversal.prefix --books
```

## Find the two orders

The [alignment experiment](discover.py) starts with Mass, signed positions and
Collections from [Similarity from Symbols](../../symbols.md). We supplied the
search for reversed endpoints at distance two, the case distinction and the
following counting rules.

Use WikiText training paragraphs, keeping only the first occurrence of each
case-folded paragraph. Assign whole articles by SHA-256 of the article ID modulo
three. A supplies the rule, B supplies the phrases to rewrite, and C checks
those rewrites. Repeated topics and near-duplicate text can remain.

1. Keep alphabetic Masses X and Y with one uppercase initial, that of Y. Exclude
   the 64 most frequent case-folded tokens, including punctuation, from these
   two positions. Preserve case for all comparisons.
2. Find every `X m Y` and `Y n X`. Each middle Mass must differ from both
   endpoints. Let each pair of endpoints vote once for each pair of middles it
   supports. Repetition adds no votes. In A, the top pairing is `of` with `'s`,
   ahead of comma with `'s` at 2,533. Picking the two individually broadest
   middles gives a period and a comma.
3. Take just those pairs supporting both orders for the winner. Count how many
   pairs exhibit each Mass in each of the four immediately exterior positions,
   again allowing one vote per pair per observation. The top observation is
   `the` on the left of `X of Y`, ahead of a comma on the right of `Y 's X`
   at 751. This suggests the exchange **`the X of Y` ↔ `Y 's X`**.

Running discovery independently on B and C after transfer gives the same
winners, with each set using its own 64 excluded tokens.

| Set |     Tokens | Supporting both orders | Also showing `the` before X |
| --- | ---------: | ---------------------: | --------------------------: |
| A   | 33,267,669 |                  2,768 |                       1,705 |
| B   | 32,354,413 |                  2,553 |                       1,528 |
| C   | 32,321,521 |                  2,634 |                       1,531 |

The discovery is sensitive to which Masses are eligible to move. In an
exploratory check on A, including _all_ possible endpoints put `the` and comma
first and the pairing above fifth. Excluding the 32 most frequent tokens put
period and `the` first. Excluding 128 or 256 tokens returned `of` and `'s` to
first place. To repeat the three-way discovery and these sensitivity checks, run
the following after preparing WikiText.

```sh
python3 -m ai.training.reversal.discover
python3 - <<'PY'
from ai.training.reversal.discover import SPLITS, centers, vocabulary
for size in (0, 32, 128, 256):
    centers(SPLITS[0], vocabulary(SPLITS[0], size))
PY
```

## Transfer to fresh pairs

In [the transfer](run.py), let a whole Collection fill Y. Use the maximal run of
alphabetic Masses with uppercase initials and skip runs longer than three.
Individual words in a multiword Y may be common. X is unchanged. Count distinct
pairs in B in each direction, 39,257 forward and 93,861 backward. Exclude a pair
if **any** of the three candidate outputs appeared anywhere in A or B, even
within a longer phrase.

- **Both** changes the order and the surrounding Masses.
- **Order** just exchanges X and Y.
- **Words** just changes the surrounding Masses. For instance,
  `the voyages of Sir Francis Drake` becomes `voyages 's Sir Francis Drake`.

Count exact output phrases found in C. An absence can mean the writers had no
occasion to use a perfectly reasonable phrase. The rows below each direction are
subsets and can overlap.

| Direction                                | Distinct pairs | Both | Order | Words |
| ---------------------------------------- | -------------: | ---: | ----: | ----: |
| Forward                                  |         37,306 |  405 |     1 |     7 |
| No paragraph in A with both endpoints    |         20,509 |   58 |     0 |     0 |
| Multiple Masses in Y                     |         13,527 |   85 |     0 |     0 |
| Both endpoints seen in target roles in A |         12,155 |  331 |     0 |     6 |
| Backward                                 |         91,540 |  561 |     5 |     2 |
| No paragraph in A with both endpoints    |         45,311 |   46 |     1 |     0 |
| Multiple Masses in Y                     |         18,524 |   71 |     1 |     1 |
| Both endpoints seen in target roles in A |         26,176 |  465 |     5 |     1 |

Novelty here is literal. A second scan found none of the 966 successful outputs
in A or B exactly. Ignoring case recovered 9 of 405 forward hits and 27 of 561
backward hits. Dropping the outer `the` from the backward output recovered 87 of
561 with case intact and 98 ignoring case. Some successful edits therefore
recreate relationships already expressed with a different boundary or spelling.

### Is sharing a topic enough?

Change just the middle of the source phrase to another member of the 64 common
tokens, with no literal source witness in B. Form the usual target and require
the same novelty checks. Match B paragraph counts for X, Y, and both together in
bands 1, 2–3, 4–7 and so on. For each original with at least one match, take the
fraction of its controls whose targets occurred in C. Sum these fractions for
the expected count. Cases can share controls.

| Condition                                                       | Matched forward | Observed / expected | Matched backward | Observed / expected |
| --------------------------------------------------------------- | --------------: | ------------------: | ---------------: | ------------------: |
| Paragraph counts                                                |          37,265 |        403 / 131.46 |           91,509 |         561 / 43.00 |
| Also same X, same Y width, alternative middle contains a letter |           5,862 |          52 / 40.39 |           31,559 |         238 / 42.30 |

The second comparison was a follow-up. Much of the apparent forward advantage
disappears on this narrower subset.

### Use the target positions to check the proposal

For `the X of Y`, did A contain `Z 's X` and `Y 's W` for _other_ partners Z and
W? For a backward exchange, ask the corresponding question with `the X of Z` and
`the W of Y`. This reapplies the new order as a Mobility check on each endpoint.

In a follow-up, match the original cases passing both checks to those passing
fewer. Require the same Y width and all three paragraph-count bands in **each**
of A and B, keeping zero separate. Among 8,307 comparable forward cases there
are 200 witnesses in C against 37.34 expected. Among 23,117 backward cases there
are 393 against 48.45. These comparisons describe associations. The samples
still differ in words, topics and possible senses.

## Does it preserve the assertion?

Take forward pairs with no candidate witnessed even in C. For each pair take the
first B sentence of 6–40 tokens ending in `.`, `?` or `!`, using these same
boundaries or paragraph start on the left. Of 17,574 eligible one-word and 9,888
multiword cases, take 24 of each by SHA-256 of X, a space and Y. The
[panel](panel.py) checks the exchange against retaining `the` and against moving
only the word nearest `of`.

| Y width      | Edit          | Natural / 24 | Assertion preserved / 24 |
| ------------ | ------------- | -----------: | -----------------------: |
| One          | Exchange      |           11 |                        5 |
| One          | Retain `the`  |            0 |                        0 |
| Two or three | Exchange      |           14 |                       10 |
| Two or three | Retain `the`  |            0 |                        0 |
| Two or three | Move one word |            0 |                        0 |

`the leadership of Jacob Spiegel` became `Jacob Spiegel 's leadership`. Moving
only the first name gave `Jacob 's leadership Spiegel`. A change in the _rest_
of the sentence can defeat even the whole-Collection version. The system moved
`Leo Johnson` in `the heel of Leo Johnson 's boot`, producing
`Leo Johnson 's heel 's boot`.

Only 1 of 10 passing the check on both target roles preserved the assertion,
compared with 14 of 38 others. These small counts came from inspecting the
judgments. The existence of a phrase somewhere else and the quality of a
particular rewrite are different tests.

The [follow-up](partners.py) asked whether a preference for one order helps. For
each X count distinct Y partners in each of the two constructions in A. Require
both counts positive and unequal. Compare two rewrites with the same Y, one
where X has more partners in the _target_ order and one with more in the
_source_ order. Match the band of the sum of the two counts and whether the
following token is alphabetic.

Use the same sentence eligibility as above, excluding all X and Y shown on the
first panel. Of 1,004 possible matches, prefer both target roles witnessed, then
identical next tokens, then hash order of the two Xs and Y. Retain 40 matches
with no reuse of X or Y across matches. All 40 have the same following token
within a match and both roles witnessed.

The two readers agreed on 79/80 [ratings](partners.tsv). They accepted 15/40
edits as natural in **each** group. Both edits preserved the assertion in 10
pairs, only the source-preferred edit in four, and neither in 26. Counting more
partners for X in the target order failed to identify the better edits. The word
immediately **after** Y was more revealing.

### Can we recognize where an edit can end?

In A, collect the first Mass R to the right of each complete construction,
including the paragraph boundary. Now compare actual instances of `the X of Y R`
and `Y 's X R`. With the maximal Y rule, 1,415 pairs support both orders. For 31
different R, at least one pair keeps the same R after the exchange. A comma
works for 125 pairs, a period for 100, `in` for 27. The learned middle `'s`
occurs as R with 3,917 pairs in the first order and 160 in the second, but none
in both.

After exploring several such tests on the two panels, fix the following
[checks](edge.py) and use the official WikiText test articles. Of 281 distinct
forward cases in eligible sentences, 190 have _both the source and all three
proposals_ absent throughout A, B and C. Take the first 144 in the same hash
ordering as before. They come from 33 articles, with up to 18 per article. Two
new readers agreed on 142/144 [labels](edge.tsv). Both accepted 88 edits as
natural.

| R required for a proposed exchange                                          | Retained | Preserving the assertion |
| --------------------------------------------------------------------------- | -------: | -----------------------: |
| No requirement                                                              |      144 |                       64 |
| Follows both orders with any partners                                       |      137 |                       63 |
| Follows both with at least one identical pair                               |      101 |                       54 |
| Among the top 31 by the smaller count of distinct pairs in each order       |      119 |                       57 |
| Among the top two by that count                                             |       63 |                       33 |
| Observed and at least as many pairs in the target order as the source order |      103 |                       59 |

Requiring the same pair removes 43 edits, including ten accepted ones. A simpler
comparison of the two counts retains five more good edits at similar coverage.
None of these checks can tell whether the same objects and relationships are
under discussion.

## Where does the moving Collection end?

On forward transfers, moving only the Mass closest to `of` gives **zero**
witnesses among the 13,527 multiple-word cases, compared with 85 for moving the
whole run. But among the 18,524 backward cases, moving only the nearest Mass
adds 23 witnesses, disjoint from the 71 for moving the whole run. Every one of
the 23 begins with a combination like `After Henry` or `During Charles`. A
sentence-initial capital can turn an adjacent word into part of an apparent
name.

This suggests changing the origin to the newly learned `the`. For the first Mass
of the run, count its positions at −1 relative to `the` in A. If at least a
tenth of all its occurrences occupy that position and there is at least one,
move only the final Mass. Otherwise move the whole run. We tried several
criteria on these WikiText cases, including any witness, over ten witnesses,
comparison to the original adjacent pair and comparison to the lowercase form.
The one-tenth rule switched 3,247 cases and recovered **all 94** witnesses. This
is exploratory. The initial novelty screen applied to the three original
proposals, so moving only part could also reuse an earlier phrase.

### A separate check on books

Fix the one-tenth rule and use the 59
[screened test books](../corpus/overlap.md). Whenever a longer token ends with
the learned `'s`, split off this Mass to match the discovery text. Use every
distinct backward case with _exactly two_ capital-initial Masses. The
[book experiment](boundary.py) chooses solely from WikiText evidence. For
`In Dunhill 's case`, `In` precedes `the` in 17,383 of 92,572 occurrences, so
the result is `In the case of Dunhill`. For `Major Tarver 's proposal` we get
`the proposal of Major Tarver`.

Count exact five-token predictions that occur in any PG-19 training paragraph.
The first comparison ignores case. The second requires the exact case of the
proposed tokens, even at a sentence boundary. The book results measure
cross-corpus transfer and impose no additional phrase novelty screen.

| Rule                                | Moved only the second Mass | Confirmed ignoring case / 935 | Confirmed with case / 935 |
| ----------------------------------- | -------------------------: | ----------------------------: | ------------------------: |
| Always move both                    |                          0 |                            57 |                        30 |
| Always move one                     |                        935 |                            14 |                         4 |
| First Mass more common in lowercase |                        415 |                            38 |                        25 |
| Test +1 relative to `the`           |                        117 |                            43 |                        17 |
| Test −1 relative to `the`           |                        141 |                            70 |                        34 |

**864 of the 935 cases had no witness under either choice** even ignoring case.
The single case where the rule missed the attested choice is instructive. The
corpus really does contain `the the commission of major` in `pg52347`. Its
doubled `the` would have rewarded the wrong boundary.

We also sampled short sentences from those same 935 cases by the earlier
procedure. Keep the first 24 of 108 eligible cases where the rule moved only the
second Mass, and the first 24 of 625 where it moved both. Compare the two edits
of each sentence.

| Rule's choice | Both readers accepted moving both | Both readers accepted moving one |
| ------------- | --------------------------------: | -------------------------------: |
| Move both     |                             15/24 |                             0/24 |
| Move one      |                              0/24 |                            19/24 |

Acceptance requires preserving the assertion. The groups were sampled equally on
purpose. Their combined rate cannot be applied to arbitrary prose. Correct
boundaries still leave other problems. Moving the whole name in
`Miss Trotter 's tact and intellect` leaves
`the tact of Miss Trotter and intellect`, where the other half of the phrase has
stayed behind.

## Can the exchange supply a next word?

In the rewrite experiments, the source phrase supplied both X and Y. This
[exploratory continuation test](prefix.py) hides X and everything to the right.
Use A and B as the only source of possible words. On C, stop at every `Y 's`
with Y chosen by the earlier capitalization rule. Count each occurrence, even
when the next Mass is not a possible X. Repeat with the screened PG-19 test
books, again splitting off the learned suffix and using only WikiText evidence.
These are follow-ups on texts already used for the rewrite studies.

For each method, count a proposed answer once per paragraph for each origin.
Keep the most frequently witnessed answer, splitting credit equally among ties.
An abstention scores zero. Score the next written token, including punctuation
or paragraph End. The only part of the prefix used here is `Y 's`, with original
case.

- **Direct** uses literal `Y 's X`, even if Y is the end of a longer capitalized
  run. It allows any X.
- **Exchange** uses `the X of Y` with the earlier restrictions on X. **Other**
  uses the same positions with any _other_ common middle containing a letter.
- **Marker** uses `'s` alone. Its sole winner is `first`, a common word excluded
  from Exchange.
- **Direct then exchange** takes Direct's winners and breaks ties by Exchange
  counts. If Direct abstains, try Exchange. The other-middle comparison uses
  Other in its place.
- **Marker for ties** ranks Direct's winners by how many training paragraphs
  contain `'s` followed by that word, regardless of Y. If Direct abstains, use
  Marker.

| Rule                                            | Wiki C / 159,298 | PG-19 / 9,527 |
| ----------------------------------------------- | ---------------: | ------------: |
| Direct                                          |        11,658.12 |        310.65 |
| Exchange                                        |           719.62 |         10.83 |
| Other                                           |           167.02 |          2.25 |
| Marker                                          |            2,670 |            40 |
| Direct then exchange                            |        11,721.99 |        310.84 |
| Direct then other                               |        11,674.00 |        310.32 |
| Direct, then Marker if unanswered               |        12,165.12 |        321.65 |
| Direct then exchange, then Marker if unanswered |        12,201.99 |        321.84 |
| Direct, Marker for ties and unanswered cases    |        12,293.33 |        320.00 |

The fallback comparisons followed the observation that `first` earned
substantial credit. On 36,637 tied Direct cases in C, Exchange added 27.12
credits. On the 1,981 where Exchange could answer and Direct could not, it
earned 36.75 against 27 for Marker. That gives Exchange a gain of **0.023
percentage points** over Direct with Marker fallback. A later check using Marker
for ties as well beat Exchange by 91.34 credits in C. On PG-19, Exchange led by
just 1.84 credits.

Can we deliberately construct a fresh placement? Remove every X previously
witnessed in `Y 's X` before choosing by Exchange. Among 105,727 distinct
Y-answer pairs in C with that placement unseen, this answered 52,713, earning
202.88 credits, including 144 unique correct winners. Among 6,760 such PG-19
pairs it answered 2,949 and earned 5.60 credits. These subsets are identified
after predicting.

Two further controls separate the choice of candidates from their ranking. Keep
the exact same answered cases and the same exclusion of words already witnessed
at this Y. First, rank Exchange's candidates by their Marker counts. Second,
consider every word witnessed after `'s` that meets the same written-form and
common-word restrictions on X. The most frequent is `death`. If it is already
known at this Y, take the next eligible word, again splitting ties.

| Candidates and ranking                     | Wiki C / 52,713 | PG-19 / 2,949 |
| ------------------------------------------ | --------------: | ------------: |
| Exchange candidates by Exchange counts     |          202.88 |          5.60 |
| Exchange candidates by Marker counts       |          259.00 |          5.00 |
| All eligible Marker words by Marker counts |          310.00 |          4.00 |

The written answer appeared anywhere among Exchange's candidates in only 642 of
these WikiText cases and 20 book cases. The larger pool contained it in 40,257
and 2,292 cases. Exchange can propose a word for a new position, but in WikiText
even the same candidates did better when ranked by how commonly they follow `'s`
overall. The book scores are too small to establish a reliable preference.

For `Uncle Remus 's` there was no direct evidence. `the stories of Uncle Remus`
supplied `stories`, matching the book. `the fox in Uncle Remus` gave the control
answer `fox`. Likewise `the work of Max Weber` supplied `work`. That answer fits
one test occurrence of `Max Weber 's`. Others continued with `bureaucratic`,
`article`, `concept` or `theory`. The exchange says little about which
occurrence we are completing.

## How the readings work

Each panel was read independently by two fresh AI assistants. They saw the
source and the edited sentence in hash order, with the methods and corpus counts
hidden. Score 2 for a natural edit preserving the assertion and participants, 1
for a natural edit changing those, 0 for newly awkward or incoherent text, and
`?` for uncertainty. Readers ignored token spacing, capitalization and problems
already present. Both must credit a property for it to count. Different readers
used the same model family and the edits themselves can reveal the method.

The recorded [WikiText](judgments.tsv) and [book](boundary.tsv) readings agree
on 119/120 and 95/96 labels respectively. Every file has one ID and two
judgments per line. Re-running the scripts checks each ID against the exact
display. All large files and the unlabelled comparison sheets stay under
`tmp/symbols/reversal/`.
