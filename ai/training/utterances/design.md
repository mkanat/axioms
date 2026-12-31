# Choices recorded after development and before test

Use the [Tatoeba split](../corpus/tatoeba.md). Give each procedure only the
first four words of a simple English utterance. Every other token before the
terminal period, question mark or exclamation point begins with a letter or
digit. Require at least one unshown word. Retain contractions as tokenized.
Select one by SHA-256 of `utterance <ID>` per connected component, then one per
distinct case-folded prefix, both by lowest digest. All predictions are first
choices. Include failures to predict in overall denominators.

## Development

We explored how to choose a source differing in one word at Start and how to
change the rest of its utterance. The main comparison fixes the source using
only the support for its opening change. It asks if a majority of previously
witnessed positions can improve on copying that source. Support sums the counts
in cells with a repeated, strict majority in both directions, including cells
staying the same. Break ties by earlier English ID.

The 94,423 development prompts gave these exact whole-ending counts, including
punctuation. Where a word in the ending has no applicable majority we keep it.

| Priority for source                                               |      Copy | Majority forward | Also require reverse |
| ----------------------------------------------------------------- | --------: | ---------------: | -------------------: |
| Earliest source                                                   |     2,351 |            2,731 |                2,676 |
| Latest source                                                     |     2,003 |            2,300 |                2,243 |
| Leftmost opening difference                                       |     4,690 |            5,666 |                5,580 |
| Rightmost opening difference                                      |     1,855 |            2,062 |                2,021 |
| Cases with opening change at same distance from Start             |     5,989 |            6,998 |                6,920 |
| Same, only cases with unchanged other position                    |     6,094 |            7,077 |                7,019 |
| Supported opening change divided by all support from its old Mass |     5,992 |            6,826 |                6,758 |
| Divide by sum for both old and new Mass                           |     6,037 |            6,929 |                6,872 |
| Strongest later change, then opening                              |     4,266 |            6,466 |                6,413 |
| **Supported opening change**                                      | **6,008** |        **7,094** |            **7,016** |

Using support for a later change to resolve equal opening scores gave 5,863
copied and 7,152 forward. This uses extra information about candidate endings
during source selection. Keep it as a separate comparison. Other variations with
the main source scored 5,974 for repeating the visible exchange literally, 6,514
for the most common new spelling of the old Mass at the same changed positions,
7,080 for one change, 7,029 for the same distance, 5,954 looking before the
origin, 6,029 reversing its direction, 7,095 for two-step connections and 7,101
changing origin at each new change. On just the first 1,000 development prompts,
[close and nearest](../completion/README.md) got 30 and 39.

## Test

1. **Primary.** Compare `oneway` and `copy` on exact whole ending, including
   punctuation. Report gains and losses. Show next word, first two words,
   lexical ending, length, final mark and abstentions separately. Use `close`
   and `nearest` with the same position index, limit 16. Keep the other variants
   as controls and exploratory comparisons. Also check a practical fallback to
   nearest when no source is available.
2. **Reuse.** Check normalized word sequences with punctuation stripped. Count
   whole endings absent as intervals anywhere in training. Identify successes
   where a changed pair was never witnessed at the new signed distance, and
   two-step successes without a direct witness.
3. **Concentration.** Separate overlap with development prompts, mentions of Tom
   or Mary, ties, source and target contributors, closely spaced IDs and the
   largest training component. Repeat after excluding every training utterance
   owned by CK and examine CK targets separately.
4. **Readings.** Use the first 40 prompts with a source and the first 40
   additional prompts where a change gives an ending of at least three words
   absent as a normalized interval. Do not select by correctness. Compare
   forward, copy, close, nearest, held-out and displaced forward endings. Use
   two independent, blinded AI readers per distinct display. No reader sees
   multiple endings of the same prompt. Require both to find the full result
   natural for strict credit.
