# Completing a participant from a different ordering

[Return to the participant experiment](README.md)

Given the end of the visible text **`Xeko was invented by`**, the joint exchange
supplies **`Amy Tucker`**. It found
[`Amy Tucker invented Xeko`](https://en.wikipedia.org/?curid=14696374) in
another article. The
[article being continued](https://en.wikipedia.org/?curid=8567275) was excluded
from the lookup side, and no direct continuation was available. The reverse
direction also worked when we held the other article out.

```sh
python3 -m ai.training.participants.complete --held 0 --prompt 'Xeko was invented by' 'King Fulk captured'
```

This command uses the
[prepared observations](README.md#reproduce-the-full-study). The second example
supplies `Banias` from
[another article](https://en.wikipedia.org/?curid=78808953) to complete the
[held-out prefix](https://en.wikipedia.org/?curid=78808510). The examples are
selected successes. Most prefixes gave no correct continuation.

## Which name can come next?

The [procedure](complete.py) uses the 7,024,915 articles of Structured
**training** text as an additional cross-article trial. This source had been
used to explore recurrence and endpoint counts. The exchange and its candidate
middles remain fixed from WikiText. Split the articles by parity of the first
byte of SHA-256 of the decimal page ID. Use one half for positions and the other
for prefixes, then reverse. No title is visible.

- The position table includes each arrangement once per evidence article and
  distinct `X M Y` or `X was M by Y`. Require the three
  [middle evidence categories](README.md#what-can-move) and exclude unordered
  endpoint pairs already observed in WikiText. Each lookup chooses the name
  supported by the most distinct articles. Share credit uniformly among tied
  leaders.
- Test **every** prefix in the held-out half ending in `X M` or `X was M by`
  with a qualifying middle. The maximal `X` uses the same capitalization limits
  as training. The first observed word after the cut, the length of the
  remaining text, and the existence of an actual name are all hidden from the
  chooser. Cuts can precede punctuation, a lower-case word, a repeat of `X` or
  End. The algorithm uses only the indicated visible suffix.
- Score the exact next token and the **entire** immediately following maximal
  capitalized run, preserving case. A longer run gets no full credit for its
  prefix. If no such run occurs the method cannot get full credit. Of 3,259,588
  short and 257,776 expanded cuts, 230,217 and 155,588 actually had a
  capitalized run.

With `X M` visible, the four possible lookups read the following positions in
the evidence half. For `X was M by` switch short and long throughout.

| Lookup     | Evidence that supplies Y |
| ---------- | ------------------------ |
| Direct     | X M **Y**                |
| Ends only  | **Y** M X                |
| Words only | X was M by **Y**         |
| Joint      | **Y** was M by X         |

These are the measured totals over both halves. The table counts all partial
credit in hits, displaying it to two decimals. All other cuts are misses,
including abstentions.

| Prefix   | Lookup     |  Answered | Next token hits | Whole run hits |
| -------- | ---------- | --------: | --------------: | -------------: |
| Short    | Direct     | 1,037,247 |        7,110.04 |       5,928.07 |
| Short    | Ends only  |    36,553 |          313.76 |         260.24 |
| Short    | Words only |   327,914 |           31.98 |          12.02 |
| Short    | Joint      |    24,402 |          100.13 |          37.60 |
| Expanded | Direct     |   183,193 |        7,701.99 |       6,638.34 |
| Expanded | Ends only  |       300 |            1.00 |           0.00 |
| Expanded | Words only |   132,083 |           76.36 |          10.18 |
| Expanded | Joint      |    35,396 |           61.53 |          39.33 |

## Does a new ordering add anything?

Count only answers where **direct lookup has no candidate at all**. This
criterion is available before looking at the hidden text.

| Fallback                  | Extra short tries | Short whole hits | Extra expanded tries | Expanded whole hits |
| ------------------------- | ----------------: | ---------------: | -------------------: | ------------------: |
| Ends only                 |            18,646 |            61.33 |                  221 |                0.00 |
| Words only                |            27,125 |             5.00 |                2,210 |                5.83 |
| Joint                     |            13,348 |            24.00 |                1,678 |               31.83 |
| Joint with left-end check |             8,579 |            23.50 |                1,454 |               30.83 |

The last row rejects candidate `Y` if it occurred at least twice on the left and
more than twice as often on the left as on the right in WikiText. This is the
endpoint that would be moved to the right.

[Trace](trace.py) recovered the exact evidence page for every added joint
success. There were 60 raw successes, 52 with a unique leader, yielding 55.83
hits from 15,026 extra attempts. **All 60 completed intervals were absent even
case-folded from both WikiText and the evidence half**, checking arbitrary
substrings of token sequences including inside longer names. This is still just
36 different triples after identifying opposite directions. Twenty-nine of the
60 used `acquired`. Holding out pages leaves repeated claims about the same
people and events.

The ends-only control did better overall, driven by 53 of 77 raw successes on
`defeated`. An opponent from another contest can be a good next name even when
changing the order gives the wrong winner of a particular contest. The
words-only control has `defeated` in all 12 raw successes. This contrasts with
the [sentence readings](README.md#blind-construction-test), where the readers
knew which event the original sentence asserted.

[Allowing related middles](variation.md) supplies a few further continuations.
The trial measures one name at the next position. It does not continue arbitrary
prose after the name or establish the truth of a proposed statement.

The quoted source and target fragments are from Wikipedia contributors,
[Structured snapshot](../corpus/README.md),
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
