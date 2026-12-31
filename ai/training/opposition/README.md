# What can change places around the same Mass?

`dry` and `wet` have more flanking pairs in common, relative to the sizes of
their sets, than `dry` and `arid`. In WikiText, `dry` and `wet` also occur in
**both** orders around each of `and`, `or` and `to`. Does that tell us they
contrast? Can we use such reversals to construct new phrases?

[Similarity from Symbols](../../symbols.md) gives us signed positions,
Collections, and alignment by Mobility. This experiment extends them by tracking
whether the two ends of a Collection can **exchange positions** around the same
midpoint. Both orders must have witnesses with all three Masses in one row.
Separate matrix cells can agree even if the two ends have never appeared
together. The rows are case-folded paragraphs for WikiText and sentences for
Brown and the selected books.

## Using reversals to construct new phrases

Start with only the text. In Wiki training articles with IDs divisible by 10,
find every three consecutive, distinct alphabetic Masses. For each midpoint `m`,
collect unordered pairs `{u, v}` with both `u m v` and `v m u` attested. Now
align **midpoints** by how many of these mobile pairs they share. This second
alignment discovers `and` and `or` with 40 shared pairs, followed by `and` and
`to` with 21. Simply choosing the two midpoints with the most pairs individually
gives `and` (2,601) and `to` (275). No connecting words are specified in the
code.

Use all even-numbered Wiki training articles to construct phrases, then look for
each proposed phrase in odd-numbered articles. The discovery sample is a subset
of the even articles. Here is one example with observed counts.

| Midpoint | Original order          | Exchanged order            |
| -------- | ----------------------- | -------------------------- |
| `and`    | temples and shrines (8) | shrines and temples (3)    |
| `or`     | temples or shrines (4)  | **shrines or temples** (0) |

The proposed order did occur in the odd articles. For the full test, take every
`x m y` with no `y m x` in the even articles. Either discovered midpoint can be
`m`. Call the other one `k`. Require four distinct alphabetic Masses. The
exploratory run used pairs with at least one endpoint from the two opposition
lists below. Exclude all those endpoint Masses here. This checks transfer to
fresh endpoints on the same collection of articles.

| Orders observed around `k` | New `y m x` confirmed | Confirmation rate | With counts held fixed |
| -------------------------- | --------------------: | ----------------: | ---------------------: |
| Neither                    |      10,799 / 498,313 |             2.17% |                      — |
| Only `x k y`               |          636 / 12,994 |             4.89% |     36 / 1,239 (2.91%) |
| Only `y k x`               |           359 / 2,276 |            15.77% |       22 / 223 (9.87%) |
| Both                       |           337 / 1,927 |            17.49% |      34 / 307 (11.07%) |

The last column requires exactly one `x m y` and exactly two occurrences around
`k` in total. Seeing the **proposed order** elsewhere appears to do much of the
work. With these counts fixed and both orders observed around `k`, 17/64
proposed `and` phrases and 17/243 proposed `or` phrases appear. The two
individually broadest midpoints give 11/190 (5.79%) pooled under the same
restrictions. They generate a different set of proposals, so this is only a
comparison of yields. Word frequencies and senses can still differ.

Some Wiki training articles repeat under different IDs. Repeating the
count-matched test after counting identical case-folded paragraphs once within
each half gives 34/313 for both orders, 20/218 for only the proposed order and
35/1,227 for only the original order. The unrestricted results do not change. A
paragraph copied from even to odd articles cannot confirm a new phrase because
the phrase must be absent in all even articles.

This counts distinct exact phrases. Absence in one half of the text does not
establish invalidity. Unconfirmed constructions include `knife and sword` and
`sixth or fifth`. The latter illustrates a preference for a particular order
that the paired positions alone fail to capture. Even a confirmed exchange need
not preserve the meaning of a sentence that contains it.

## Does the exchange work in an actual sentence?

Take the count-matched cases where the proposed phrase was absent even in the
odd articles. Make the exchange in the original sentence. Two assistants
independently judged the edits without seeing the source counts, the groups or
one another's decisions. Each group contains 16 `and` and 16 `or` cases.

| Two observations around `k` | Both judges accepted | Both found it unnatural | Both saw a changed assertion | Disagreed |
| --------------------------- | -------------------: | ----------------------: | ---------------------------: | --------: |
| Twice in the original order |                    4 |                      27 |                            1 |         0 |
| Once in each order          |                   25 |                       5 |                            1 |         1 |

For example, both accepted exchanging `separation or divorce` for
`divorce or separation`. The controls often exchanged words belonging to larger
phrases, producing sequences like `the the or volcano volcano`. Even with both
orders supported, exchanging `island` and `shoreline` left
`an shoreline or island`. A more distant Mass can matter too. In a list followed
by `respectively`, reversing two names changed which name referred to which
entity. The local exchange evidence cannot by itself warrant a rewrite in
context.

For this check, take spans ending at `.`, `!` or `?` within the paragraph, 6–45
tokens including that mark, with at least one Mass before the triple. Select the
first 16 eligible triples per group and midpoint by SHA-256 of `x/m/y`. This
small sample leaves word frequencies and senses unmatched. The
[ratings](swaps.tsv) use `+` for a natural edit preserving the assertion, `!`
for a natural edit changing it, `-` for newly awkward or incoherent text, and
`?` for uncertainty. The only disagreement was `?+`. The ordinary construction
run regenerates the comparison sheet locally at
`tmp/symbols/opposition/rewrites.tsv`.

### A second reading with closer controls

The first sheet has two weaknesses. Fifteen of the 32 original-order controls
had an endpoint shorter than three letters. Seven edits created an adjacent
repetition. Neither happened in the other group. Also, the selection hash
determined the reading order. The eligible pools had different sizes, so
selecting the lowest 16 hashes per group left a clue. The first 11 rows were all
controls and the last 13 all exchanges supported in both orders. We cannot tell
whether the readers used that clue.

The [second panel](matched.py) adds the missing comparison. If we have already
seen the proposed order around `k`, does seeing the original order there too
help? We fixed the following procedure before two new assistants read any of
these edits.

- Retain the restrictions above, including absence of the proposed phrase from
  both halves. Exclude the first panel's source articles, endpoints shorter than
  three letters and edits producing an immediate repetition at either end.
- Count occurrences of each endpoint in the even articles. Match on midpoint `m`
  and the frequency band of **each endpoint separately**, in its original
  position. The bands are 1–3, 4–15, 16–63 and so on.
- In a fixed hash order keep one example per article. Within each combination of
  midpoint and bands, take equal numbers from all three groups, up to the size
  of the smallest group. This left **276 edits in 276 articles**.
- Use a different hash order for each reader, separate from selection. Each saw
  only a row number and the two versions of the sentence. They used the same
  four labels as before, ignoring shared tokenization artifacts. The main
  comparison counts edits both found natural and preserving the assertion.

| Two observations around `k` | Both accepted / 92 | Both unnatural | Both changed assertion | Both uncertain | Disagreed |
| --------------------------- | -----------------: | -------------: | ---------------------: | -------------: | --------: |
| Twice in original order     |                 51 |             27 |                     12 |              1 |         1 |
| Twice in proposed order     |                 76 |              8 |                      7 |              0 |         1 |
| Once in each order          |                 76 |             11 |                      5 |              0 |         0 |

The [readers](matched.tsv) agreed on 274 of 276 judgments. In table order they
both accepted 7, 10 and 12 out of 13 `and` edits and 44, 66 and 64 out of 79
`or` edits. Seeing the **proposed order** elsewhere distinguished a group with
more acceptable edits. Evidence for both orders yielded no additional
acceptances overall. The first panel's much larger separation shrank on this
sample. The readers, restrictions and order all changed, so we cannot isolate
which change mattered.

Even two-way support can put words from different Collections together. Both
readers judged that exchanging `Cameron` and `Angela` in
`David Cameron or Angela Merkel` changed the assertion. The experiment still
uses the same corpus, coarse frequency bands and AI readers with a shared
background. Agreement between them gives no independent human assessment.

## Can we tell which end of a contrast a word belongs to?

For each word `x`, let `F(x)` be its set of immediately flanking pairs,
including edges and punctuation. Prefer the alternative `y` with the greater
`|F(x) ∩ F(y)| / (|F(x)| + |F(y)|)`. For the contrast hypothesis first prefer
**fewer** distinct alphabetic midpoints admitting both `x m y` and `y m x`,
breaking ties by flanks. For example, this changes the answer for `dry` from
`wet` to `arid`. It also changes the answer for `brave` from `bold` to
`fearful`, because `brave` and `bold` can exchange places around `and`.

I explored displacement, count and midpoint variants on the 32
[opposite quartets](../meaning/probes.txt). I fixed the above comparison before
scoring [64 more quartets](replication.txt), written by another assistant
without corpus access or results. The 256 new words are distinct and share no
exact Mass with the original 128. Derivatives, polysemy, transparent prefixes
and approximate judgments remain. Only an unordered list of Masses is needed to
limit the index. None of the pairings enter training.

For `a b c d`, `a` and `b` have one intended sense in common, and `c` and `d`
the contrasting one. Each word's partner competes against each of the other two.
Direct comparisons oppose `a` to `c` and `b` to `d`. Crossed ones oppose `a` to
`d` and `b` to `c`. The eight decisions are related. Give ties half credit and
tie the entire quartet if any word is absent.

| Wiki training evidence                                |             Exploratory, 256 |             Replication, 512 |
| ----------------------------------------------------- | ---------------------------: | ---------------------------: |
| Flanks alone                                          |                  145 (56.6%) |                  324 (63.3%) |
| Fewer midpoints seen in either order, then flanks     |                  130 (50.8%) |                  290 (56.6%) |
| Fewer seen in two articles, either order, then flanks |                  169 (66.0%) |                  327 (63.9%) |
| Reversals alone                                       | 66 wins, 16 losses, 174 ties | 61 wins, 49 losses, 402 ties |
| Fewer reversals, then flanks                          |                  182 (71.1%) |                  330 (64.5%) |

Requiring the two orders to come from different article IDs gives the same
overall scores, even after dropping repeated paragraphs. On the replication, 19
quartets improved, 12 worsened and 33 tied the flanks-only result. Direct
decisions improved from 141 to 163 correct out of 256. Crossed ones fell from
183 to 167. On the smaller Brown and books training texts, reversals alone left
510/512 tied. Using flanks to resolve ties gave 231 wins, 174 losses and 107
ties, two more wins than flanks alone.

**The polarity interpretation is fragile.** Treating reversal as evidence
against similarity also collapses the [same-kind test](../meaning/README.md) on
WikiText from 227 to 69 correct out of 256. `dog` and `cat` can exchange
positions around both `and` and `or`. That is good evidence for constructing a
phrase containing both. It tells us little about whether one negates the other.

## Looking inside the endpoint Masses

A more specific contrast emerges if we align the **letters** of the endpoint
Masses as well. Keep the discovered midpoints and split from the phrase
experiment. Align the endpoints on their rightmost letters. Require the shorter
Mass, at least three letters, to match the entire end of the longer one. Call it
the base. Group these pairs by the letters added at the beginning.

The leading addition with the most distinct bases is `un`. In even articles 115
bases participated. The base came first for 107, second for six, and occurred in
both positions for two. In odd articles, among 68 **new** pairings with this
addition, 62 placed the base first. A control group with other two-letter
additions gave 59 shorter-first, eight longer-first and one both. The order
preference extends beyond the particular addition.

Two other assistants independently judged the 68 new pairs and 68 controls
without seeing any corpus evidence or predictions. They saw each pair in
isolation in a mixed, shuffled list. The controls are the first 68 of 85 new
pairs with other two-letter additions observed on some base in training, sorted
by the SHA-256 of `base/longer`. The [judgments](judgments.tsv) list the shorter
and longer Masses followed by two ratings. A `+` means opposing states, actions
undoing each other or exclusion of an attribute. A `-` means no such contrast
and `?` means uncertain.

Both judges marked **68/68** `un` pairs as contrasts, including
`licensed/unlicensed` and `fairness/unfairness`. They marked 27/68 and 28/68
controls that way, agreeing on 134 of all 136 decisions. For example,
`activated/deactivated` was also a contrast and `assembled/reassembled` wasn't.
These are judgments from assistants with the same background, and the spelling
itself is visible. The system discovered the recurring transformation. The
judges supplied its English interpretation. This exploratory test was prompted
by inspecting initial additions in WikiText.

## Constructing a longer partner

Suppose we know the shorter Mass and that the writer used a longer partner with
exactly the alignment above. Can we construct it? In the even articles there are
343 observed additions. Try **all** of them with the given base. The 588
held-out base/addition pairs include all pairs observed around either discovered
midpoint in odd articles and absent around both in even articles. One base can
have multiple answers. Count each distinct pair once.

I compared rules on the 284 pairs with even SHA-256 of the base, then scored the
chosen rules on the remaining 304. This reserves bases for the construction
comparison within the same text used to inspect initial additions. Earlier
observations of the longer word can be very informative, even when the **pair**
is new.

- **Support** counts the distinct bases seen with the addition.
- **Known** gives priority to the longer Mass having occurred anywhere in the
  even articles.
- **Letters** prefers the longest uninterrupted match at the start or end
  between this base and any different base seen with the addition.
- **Flanks** prefers the largest flanking-pair overlap with any such base, using
  the same comparison as above. The closest base can be different for Letters
  and Flanks.

Each ordering uses earlier criteria first, with support last. Exact ties split
credit. An answer with an unseen addition gets zero. Only 200 of the 304
reserved pairs had an addition available to construct them.

| Priority before support | Design, 284 | Reserved, 304 | Reserved with unseen longer Mass, 75 |
| ----------------------- | ----------: | ------------: | -----------------------------------: |
| None                    |          34 |            34 |                                    8 |
| Known                   |        89.5 |            98 |                                    5 |
| Known, letters          |          93 |           108 |                                    6 |
| Known, flanks           |        96.5 |           101 |                                    3 |
| Known, letters, flanks  |          99 |           110 |                                    6 |
| Letters, flanks         |          48 |          50.5 |                                   11 |

The combination recovered unseen `reinsurers` and `subharmonics` from `insurers`
and `harmonics`. It generated `asymmetry` where the text used `antisymmetry`.
Prior sight of the longer Mass explains much of the total score and can steer
construction away from novel forms. The last column is a diagnostic. At
construction time we cannot know which target is unseen.

## Reproduce

Prepare both [corpus downloads](../corpus/README.md), including WikiText. Run
from the repository root. Pass `--distinct-rows` to either experiment for the
sensitivity check. The construction run counts a paragraph once per half in that
check. The sets used for letter alignment already ignore repetition.

```sh
python3 -m ai.training.opposition.run
python3 -m ai.training.opposition.construct
python3 -m ai.training.opposition.matched
python3 -m unittest ai.training.opposition.test_opposition
```

The third command reconstructs and scores the second reading. Its
[rating file](matched.tsv) identifies the exact pair of sentences by the first
16 hexadecimal digits of SHA-256 of the original, one tab and the edit, encoded
in UTF-8. The next two fields give the two decisions. To regenerate the reading
sheets locally under `tmp/symbols/opposition/`, run
`python3 -m ai.training.opposition.matched --sheets`.
