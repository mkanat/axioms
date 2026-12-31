# Can we change the middle of an ending?

> When the manager handed me the key I knew it was time to

A book continued the last four words with
`go to the reception for which he was dressed.` Another book supplied
`the lock in which` near `key`. We now have two witnesses for the positions of
`the` and `which`, with two Masses between them in each book. Exchange those two
Masses, keeping both sides.

> When the manager handed me the key I knew it was time to go to the lock in
> which he was dressed.

This ending gives an exceptionally clear reason to doubt a local check. Every
successive group of **four** words in the ending occurred in a book. The signed
positions of `lock` agreed with those of `reception` by 59% on our measure, and
`in` with `for` by 67%. Even two readers shown another opening with `microphone`
in place of `key` could tell which prompt this ending belonged to. All of that
leaves the problem of being dressed in a lock.

Here is a change both other readers accepted. After “While we waited for our
plane the children watched the”, a passage supplied “telegraph wires to see **if
we** could detect any movement.” The new ending reads “telegraph wires to see
**whether they** could detect any movement.” Its second source came from a
paragraph containing `watched`. Change the plane to a ferry and the writer
produces that same ending.

Those are two selected examples. We never obtained two coherent, distinguishable
endings for a pair with the main rule. The most reliable way to get a sentence
that made sense in this experiment was to keep the whole ending of one observed
passage. That rule ignored the distinction in every pair.

## What the writer had to do

Two independent agents wrote [40 pairs](pairs.tsv) of short story openings
without seeing the results. One early word changes, leaving at least the final
four words alone. One group concerned everyday activities and travel, the other
included wildlife and the outdoors. The writer saw each opening alone, without a
mark on the changed word, answer choices, a desired ending or its length. None
of the 80 openings appeared in the 28,600 training books of
[PG-19](../corpus/README.md).

The [plan](plan.md) fixed the main comparison before we opened the new prompts.
It builds on [the earlier exchange](../completion/exchange.md).
[Similarity from Symbols](../../symbols.md) suggests aligning a Collection by
its two ends, holding multiple origins in view and examining sets of signed
positions. The following sampling choices, sizes, combination of observations
and limits on copying are experimental.

1. Keep case folded and punctuation separate. Use a paragraph as one row. For
   each of the last one, two and three Masses of the prompt take up to 8,192
   occurrences of that suffix, evenly spaced over the
   [position index](../completion/README.md). Combine the positions and keep
   each just once. Require 7–11 distinct alphabetic words followed by a period.
   Exclude an immediate repetition of the final visible word. Order by the
   length of the agreeing prompt suffix, the number of matching positions in the
   entire opening and then earliest occurrence.
2. For each of the first 1,024 endings, take every interior of two to four words
   leaving at least two words on each side. For each pair of immediate flanks
   and interior length, retain the first eight locations.
3. Select up to three of the least frequent distinct alphabetic Masses of the
   opening occurring 64 to 1,500,000 times. For each such origin take up to
   8,192 appearances, sampled as before. Keep the first sampled per paragraph
   and go out 24 positions to either side within it. Let $r$ be the number of
   these neighborhoods containing word $y$, $n$ their total for origin $x$ and
   $f$ the frequency in the books. When $r>1$ add $(r-1)/(n(1+f(y)/f(x)))$ to
   the evidence for $y$. The first appearance can supply a passage but cannot by
   itself establish a repeated association.
4. Find a new interior in one of those neighborhoods in another book between the
   same flanks at the same distance. Each of its words must be alphabetic and
   absent elsewhere in the ending, the original interior and the visible prompt.
   The original ending also cannot contain any of the chosen origins. Take the
   largest association from step 3 among the new words.
5. For a second comparison use the positions immediately before and after the
   127 most frequent Masses and the paragraph boundary. For each word with at
   least 64 occurrences, divide each cell count by its total number of
   occurrences and round to the nearest 64th. For an exchange of two words take
   the sum of the smaller shares in corresponding cells divided by the larger
   total over all cells on either side. Give zero when there is no recorded
   evidence. Use the smallest of these agreements over the changed positions.
   [The counter](columns.cpp) recorded 202,149 such words.
6. Prefer the most prompt words agreeing consecutively before the ending, up to
   three, then the **product** of the two comparisons, then the Mobility
   agreement. [Resolve ties](similar.py) by aligned prompt positions, adjacent
   identical words on both sides together, proximity to the origin and earlier
   positions. Check up to 2,048 proposals per ordering. Every four-word
   Collection in the resulting ending must occur somewhere in training. No
   contiguous training passage may supply more than three quarters of its words.
   Both checks concern just the ending, excluding the period.

There are two reasons to keep those last checks distinct. The first may allow a
different witness for each position. The second can exclude a continuation that
is both apt and natural.

## Two independent tasks

We varied the priority or removed a check, keeping the same limits. Mobility
alone uses the agreement from step 5, topic alone the association from step 4.
Both still search around selected prompt Masses. Reflected interchanges positive
and negative positions on one side in step 5. No four-word check keeps the
copying limit. Displaced replaces the origins for step 3 with those of the
opening eleven pairs ahead within its group, wrapping around and keeping the
same side. The last two comparisons use an intact continuation. Source keeps the
passage selected by the main rule before it made its change. First row uses the
earliest winner of step 1.

| Rule               | Wrote /80 | Formed /80 | Coherent /80 | Same ending /40 | Different /40 | Matched /40 | Reversed /40 | Matched and both coherent /40 |
| ------------------ | --------: | ---------: | -----------: | --------------: | ------------: | ----------: | -----------: | ----------------------------: |
| Both               |        79 |         60 |            6 |              23 |            16 |          10 |            0 |                             0 |
| Mobility alone     |        80 |         61 |            6 |              36 |             4 |           0 |            0 |                             0 |
| Topic alone        |        79 |         47 |            2 |              22 |            17 |          11 |            4 |                             0 |
| Reflected          |        80 |         47 |           10 |              22 |            18 |           9 |            1 |                             0 |
| No four-word check |        80 |         66 |            2 |              17 |            23 |          22 |            1 |                             0 |
| Displaced          |        80 |         63 |            8 |              26 |            14 |           3 |            2 |                             1 |
| Source             |        79 |         65 |           20 |              25 |            14 |           4 |            3 |                             1 |
| First row          |        80 |         72 |           28 |              40 |             0 |           0 |            0 |                             0 |

- **Whole sentence.** Two blind readings per distinct sentence, 32 separate
  reader agents altogether. A 0 means broken, garbled or incomplete, 1 formed
  but unclear or implausible and 2 a natural, coherent, substantive narrative
  sentence. Ignore lowercasing and punctuation spacing. Count a sentence as
  formed if both readers gave at least 1, coherent if both gave 2. Equal scores
  on 569 of 597 displays.
- **Which opening?** A different 14 agents read two openings and the two endings
  when both were available and different. A reader could use any clear semantic
  connection even if the sentences were awkward, or choose neither assignment.
  Show both orders of the endings, one per reader. After correcting for order
  the two readings agreed on 96 of 106 displays, including 26 mutual
  abstentions. Count a match or reversal only on agreement. No single reader on
  either task saw two displays from the same pair. Identical displays were rated
  once per reading and those decisions shared by all methods that supplied them.
  These are judgments by agents of the same model.
- **Take the intersection.** The last column requires an agreed correct match
  and two coherent readings of **each** sentence. Even the displaced control got
  one. The fan appeared to cause a letter to fall, while the television could
  suggest a pictured figure. Both readings infer circumstances that the writer
  did not supply. For the main rule all six accepted sentences came in pairs
  with identical endings. Against its own unchanged source, the main rule gained
  one coherent sentence and lost fifteen.

Dropping the four-word check made it easier to identify the opening. Only three
of those 80 endings passed the check incidentally. Signed agreement helped more
with form than with coherent Meaning. Relative to reversing the signs it gained
20 formed sentences and lost seven, but gained only three coherent sentences and
lost seven. The small samples and repeated words leave the fine distinctions
uncertain.

## What became of the changed word?

A [follow-up](ablate.py) located the changed word after scoring. It was one of
the three selected origins on 75 of the 80 trials. In every one of those 75 it
supplied an alternative in the first 2,048. In 68 it supplied one that passed
both checks. Just **16** winning changes used its neighborhood.

Keep all the same restrictions on repetition and the same initial continuations
and remove just that origin's observations. In 23 of the 75 cases this changed
the answer, including all 16 in which it had supplied the passage. In 21 the
source of the unchanged words changed as well. Ten answers became the one that
the other opening had elicited. An origin can also influence the selection
through its repeated associations with a proposed interior from elsewhere.

The [audit](audit.py) traced both fragments to different books, verified the
flanks and every four-word interval, and found no main ending within a single
word insertion, deletion or substitution of any contiguous training interval.
For either sort of edit at least one of two disjoint endpoint triples must
survive. Search all occurrences of those triples and check the whole span.
Seventy changes used two words, seven used three and two used four. The longest
copied runs totaled 421 of 674 words. The unchanged portions still came from one
observation, even when a different book happened to contain the longest run.

## Reproduce

Build the [full PG-19 index](../completion/README.md#try-it). Use the same
little-endian system for the index and the extra occurrence columns. The latter
take about 400 MiB.

```sh
mkdir -p tmp/symbols/interiors
g++ -std=c++17 -Wall -Wextra -Werror -O3 ai/training/interiors/columns.cpp -o tmp/symbols/interiors/columns
tmp/symbols/interiors/columns tmp/symbols/pg19/index tmp/symbols/interiors
python3 -m ai.training.interiors.similar 'When the manager handed me the key I knew it was time to'
python3 -m ai.training.interiors.study
python3 -m ai.training.interiors.display
python3 -m ai.training.interiors.score --examples both
python3 -m ai.training.interiors.trace 20
python3 -m ai.training.interiors.trace 28
python3 -m ai.training.interiors.audit
python3 -m ai.training.interiors.ablate
python3 -m ai.training.interiors.ablate --report
python3 -m unittest ai.training.interiors.test_interiors
```

Both `study` and `ablate` can also run with `--step 6 --part i` for all six
parts from 0 through 5. The SHA-256 of the 80 trial files concatenated in order
was `f1a04282845859ca45e2e3c1206e2484cfcbcbcd700d5b44e03bad5408109480`.
[Fluency](fluency.tsv) and [matching](matching.tsv) store the two readings per
display by digest. Matching uses A for the alphabetically first ending assigned
to the first prompt, B for the other and ? for no preference. `display`
recreates the shuffled tasks locally. The scorer verifies the set of display
digests before applying the recorded decisions. Regeneration of text requires no
agents.
