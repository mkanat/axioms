# Can agreement on one more exchange identify a related word?

Take `befallen`. Which has the closer Meaning in a new passage, `arise` or
`resort`? In 1,635,630 English utterances and the first 1,218 training books of
PG-19, `befallen` and `arise` never once had the **same two immediate
neighbors**. Could changes of origin connect them anyway?

In Tatoeba, `this` can take the place of `that`, `you` of `they`, and `your` of
`any`. Those are all proposed by the [first experiment](../../README.md) using
the positions of the original words. See the
[original utterances and contributors](sources.md). Now look in the first 1,218
books at what went **just before** each of these words.

| Original change | First word    | Books | Proposed partner | Books | Alternative | Books |
| --------------- | ------------- | ----: | ---------------- | ----: | ----------- | ----: |
| this → that     | befallen this |     4 | arise that       |    13 | resort that |     4 |
| you → they      | befallen you  |    13 | arise they       |     2 | resort they |     2 |
| your → any      | befallen your |     5 | arise any        |     2 | resort much |     2 |

Both candidates have exactly the same opportunities. Both qualify under the
first two changes. The third decides the comparison. The original group
contained `any`, `enough`, `much` and `your`. Its proposed partner for `your`
was `any`. That gives us **arise**.

Two readers saw new passages about what sorrow “had befallen him” (`pg49426`)
and what happens if “the emergency does arise” (`pg10586`). Both judged the
concepts close in these uses. Neither accepted the grammatical exchange of these
exact spellings. Two other readers rejected a close relation to `resort` in “one
of frequent resort” (`pg43340`).

**This was the only close proposal among 399 comparisons.** Spelling, higher
frequency in B and shared signed neighbors each picked it too. `Befallen` and
`arise` shared 14 individual predecessors and 25 followers in the early books,
even though they never shared both in the same frame.

## What the comparison holds constant

[Similarity from Symbols](../../../../symbols.md) proposes a loop in which
observed positions suggest Mobility, similar Mobility suggests similar Meaning
and these Meanings become new origins. The [previous pass](../README.md)
required two groups of four words to align the same four new words. Here we look
at **all** the available changes between two words. This lets us compare three
or more changes, typically holding two specific changes fixed and varying the
third.

We used the same four collections as the previous pass. A is Tatoeba training
English. B comprises the first 1,218 PG-19 training books, D the next 1,256
books and E the last 26,126. The [plan](plan.md) records the rules after
exploring supply and examples in A and B. These collections are familiar from
earlier studies. We fixed [the comparisons](groups.sha256) before collecting
their D uses, [the proposals](offers.sha256) before checking E and
[the displays](reading.sha256) before asking for readings.

1. Start with 410 original groups of four from A and the
   [same signed B observations](../plan.md#what-counts-as-new) as before. For a
   given group and sign, an eligible word occurred one place before or after
   **just one** member in B, in at least two books, and with none in A at this
   sign. Use new words with at least 20 B occurrences, alphabetic ASCII
   spellings of at least three letters, outside all 1,640 originals. This gives
   345,454 observations involving 45,313 new words.
2. For an anchor `x` and candidate `y`, list every group and sign where both
   have eligible observations. Require different original members at every one.
   Reject a second sign of the same group. Require that A proposed a pairing of
   their two original members at **every** opportunity.
3. Find a rival `z` with **exactly that same list** of groups and signs with
   `x`, using different members from `x` everywhere too. In the primary test
   require three or more opportunities and at least one change on which `z`
   disagrees. In a second test require exactly two opportunities and
   disagreement on both. No proposed change gets entered as an observation.
4. Hold the B frequencies of `y` and `z` within a factor of two and do the same
   with their total numbers of signed observations. Reject any triple where any
   two words already share a complete utterance frame in the
   [A inventory](../../frames.py) or a narrow immediate frame in A or B. A
   complete frame here keeps at least three other letter-initial tokens. A
   narrow frame has distinct endpoints and at most five occupants, including
   punctuation. Require a different B book for every position used, nine books
   for a triple with three opportunities.
5. Select disjoint triples within each panel in order of more opportunities,
   then by digest of sorted words. The same original groups can recur. In
   separate stricter selections remove even a single shared immediate frame of
   **any** width or endpoints across pooled A and B, between the anchor and
   either candidate.

| Selection                   | Eligible triples | Disjoint triples |
| --------------------------- | ---------------: | ---------------: |
| Three or more opportunities |            1,851 |              399 |
| Two opportunities           |           21,202 |              890 |
| Three or more, strict       |              110 |               12 |
| Two, strict                 |            1,344 |               58 |

Among the 399, **364** agree on two original exchanges and have exactly one
other exchange to decide between them. Another 31 have three opportunities with
more than one disagreement. The final four have four opportunities. These are
selective comparisons. The [checks](controls.md) show which original changes
matter, where frequency matters and how easy it is to lose all opportunities for
a fair comparison.

## Evidence for Meaning and Mobility

In D we found 3,442 of 3,454 distinct requested uses, from 1,018 books. Avoid
all other words in the triple and all original words involved, including those
from other triples using the same word. We use the same passage for a word
wherever it appears. Two fresh sessions read each pair in opposite orders,
without the method, ID of the group or assignment. Each of 96 readers saw at
most one choice from a given triple. These are agent judgments with possible
correlated errors. See the [criteria](../reading.md) and
[saved grades](ratings.tsv).

Of 2,578 possible comparisons, 2,561 had both passages. Concept codes agreed
2,557 times, including 2,552 in the broad remainder category. Grammar codes
agreed 2,479 times. Require acceptance by **both** readers. Count missing uses
as zero. As a separate check, count pairs sharing a new narrow immediate frame
in D. The last column chooses between the very same candidates by
[comparing their neighbors](controls.md#could-simpler-choices-have-done-as-well)
to the anchor's, keeping left and right separate.

| Panel         | Test                  | Pairs per choice | Proposed | Rival | B signed neighbors |
| ------------- | --------------------- | ---------------: | -------: | ----: | -----------------: |
| Three or more | Same or close concept |              399 |        1 |     0 |                  1 |
| Three or more | Grammatical both ways |              399 |       56 |    58 |                 70 |
| Three or more | New narrow frame      |              399 |        0 |     2 |                  1 |
| Two           | Same or close concept |              890 |        0 |     2 |                  1 |
| Two           | Grammatical both ways |              890 |      234 |   187 |                291 |
| Two           | New narrow frame      |              890 |        3 |     2 |                  4 |

No pair received two judgments of the same concept. The two close rivals were
`briefly` with `momentary` (`pg34525`, `pg46697`) and the names `Wanderer` and
`Yarmouth` (`pg26439`, `pg33905`). Only the former and the opening example
survive requiring both marked uses to start in lowercase. Among the two-origin
choices the grammatical difference stems from 156 comparisons favoring the
proposal and 109 favoring the rival. Among those with more opportunities the
corresponding counts were 37 and 39.

## From a new relation to a new position

Try another three changes. The new words now follow the originals.

| Change         | Anchor in B | Books | Proposal in B     | Books | Rival in B  | Books |
| -------------- | ----------- | ----: | ----------------- | ----: | ----------- | ----: |
| him → her      | him freed   |     2 | her repressed     |     3 | her waning  |     3 |
| soon → quickly | soon freed  |     3 | quickly repressed |     2 | fast waning |     2 |
| for → with     | for freed   |     2 | with repressed    |     4 | with waning |     2 |

The second exchange favors `repressed`. The D readers judged “freed from
injustice and violence” (`pg58062`) and laughter “ill repressed” (`pg33609`)
opposite, yet grammatically exchangeable. The other readers accepted the
grammatical exchange with `waning` (`pg1587`). Three D books have **freed our**.
Neither candidate has this follower in A, B or D. E has **repressed our** in
seven books and **waning our** in none. One example in `pg33868` reads “we no
longer repressed our tears”.

This is the test for every triple. Give both candidates up to five identical
offers from the anchor in D. Require the position with that donor alone in D, in
at least two books, and with none of the three in A or B. Keep alphabetic offers
outside the original words and the triple. Prefer more books, then the earliest
use. Count a confirmation only with two E books.

Then reverse the roles. Both candidates offer positions to the **same
recipient**, the anchor. In this comparison use only offers supported in **equal
numbers of D books**. Within each book count, pair them by rank and stop at the
smaller supply. Repeat separately for preceding positions.

| Panel         | Donor      | Position  | Triples offering | Offers per choice | Proposed | Rival | B neighbors |
| ------------- | ---------- | --------- | ---------------: | ----------------: | -------: | ----: | ----------: |
| Three or more | Anchor     | Following |              323 |             1,150 |      104 |    86 |         102 |
| Three or more | Anchor     | Preceding |              335 |             1,258 |       89 |    96 |         105 |
| Three or more | Candidates | Following |              248 |               517 |       53 |    42 |          52 |
| Three or more | Candidates | Preceding |              306 |               727 |       53 |    51 |          62 |
| Two           | Anchor     | Following |              624 |             2,220 |      219 |   199 |         253 |
| Two           | Anchor     | Preceding |              673 |             2,356 |      226 |   206 |         261 |
| Two           | Candidates | Following |              570 |             1,213 |       87 |    79 |          87 |
| Two           | Candidates | Preceding |              672 |             1,567 |      105 |   100 |         119 |

Of the first 1,150 offers, 30 were confirmed for both candidates, 74 for the
proposal only and 56 for the rival only. The proposal won in 58 triples, tied in
224 and lost in 41. Choosing the more frequent word in B would have given
**105**. The [frequency checks](controls.md) give no clear advantage to the
proposed exchange when the candidate counts in B and D are closely matched. On
all 323 triples, [matching E counts directly](controls.md#equal-exposure-in-e)
preserves a small lead over the rival on followers. Direct B neighbors do about
as well.

### What happens with no direct frame?

In the strict three-or-more panel only four of 12 triples offered any followers
from the anchor. None of 11 offers were confirmed for either choice. In reverse,
nine triples offered 18 matched comparisons with three confirmations for the
proposal and none for the rival. In the strict two-origin panel the forward
comparison gave two each of 24, and the reverse gave three against two of 61.

The opening pair reappears in the strict panel with a different rival, `mules`.
This changes the admissible offers. B contains `resort most` once, enough to
exclude that follower in the first triple. In the strict triple, D offers
`arise most` in three books. The suggested `befallen most` appears in three E
books. Compare “factions arise most easily” (`pg36120`) and “have befallen most
of his compeers” (`pg25937`). Even here the same Mass `most` is doing two quite
different things.

### Could we have written the actual next word?

The [continuation test](writing.md) uses those same matched donors when an
actual book prefix ends with the anchor. The first proposed follower recovered
197 of 10,728,781 actual next tokens, against 139 for the rival and 195 for
direct B neighbors. Extending a whole witnessed Collection recovered three
tokens in sequence **once per side**. Trying to align again from the first
generated word rarely found a second position to try.

## Inspect or reproduce

Follow the [reproduction guide](reproduce.md) to inspect any of the 1,348
distinct triples across all panels. It includes the separate checks on the book
evidence, reader assignments and exact continuation counts. The
[original utterances](sources.md) are attributed under CC BY 2.0 FR. The
displayed book fragments are tokenized, sometimes recased, and identified by
PG-19 book ID.
