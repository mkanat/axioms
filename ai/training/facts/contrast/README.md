# Does a new request select the other city?

For Michigan, changing `The capital of Michigan is` to
`The largest city in Michigan is` made no difference to a search using the
learned positions of names relative to each other. It answered **Detroit**
twice. Counting positions of the proposed answer relative to `capital` and
`largest` gave **Lansing** and **Detroit**.

Across 55 places with different capitals and largest cities, the first search
gave both names correctly for **one** place. Adding positions relative to the
requested word gave **19**. But much of the evidence can be an explicit
description of the city somewhere else in the same article. When the role
witness for each position had to come from an article lacking the exact tokens
of the place name, the stricter procedure gave **three** correct pairs. Also
excluding possessives such as `Kazakhstan's` gave **two**.
[Inspect the passages and stricter checks](checks.md).

In a [follow-up comparison](checks.md#is-it-enough-to-count-repetitions) we kept
the same candidates and allowed the place name in the role evidence. Counting
each segment that put the name near the requested word gave **37 of 55** pairs,
including all 19 successes from counting distinct positions. Multiple segments
can repeat the same fact.

## What changed

The [earlier comparison](../encyclopedia.md#changing-the-prompt) checked both
requests against the capital. We can now grade both. We reused the final 30
places from [Phrasing](../../phrasing/README.md) and 25 from
[Descriptions](../../phrasing/descriptions/README.md). These places, their
answers and earlier results were known when we wrote the [plan](plan.md). This
is an exploratory test on a deliberately selected panel. The labels concern
population. The prompts give no date or boundary definition. The
[reference check](labels.md) covers these limitations and repeated names.

Use only the bare name X from the old questions, without qualifiers such as
`US state of`. Supply the two wordings above. No answer list, answer length,
title index or reference file goes into the [search](run.py). A missing
qualifier can leave X ambiguous. For instance, `Washington` alone does not say
whether the request concerns the state. The original template also drops `the`
before United States, United Arab Emirates and Philippines. That can prevent an
exact match.

We reused the [capital search](../README.md#how-each-pass-changes-the-origin) on
7,024,915 [2026 training abstracts](../../corpus/README.md) with 596,602,881
tokens. An exact `.`, `!` or `?` token ends a segment. The search uses three
ideas from [Similarity from Symbols](../../../symbols.md).

1. **Align by Mass.** Treat up to four adjacent capitalized words as a
   Collection. Align on the fixed words before X. Look for the nearest other
   capitalized Collection Y within eight positions on either side. Omit all 55
   test names from the X slot when deciding which order recurs for the most
   distinct pairs. We find `Y , the capital of X` from 1,247 pairs and
   `Y is the largest city in X` from 150. The case rule admits `It` as Y in 34
   of those 150.
2. **Change the origin to X.** On segments with neither `capital` nor `largest`,
   find where each of the learned pairs recurs. Each pair votes once per
   distinct signed distance and exact intervening sequence. Transfer these votes
   to candidates occupying the same positions relative to the new X. With W the
   sum of matching votes, C the number of shared segments and D the sum of the
   segment counts of X and Y, the transfer score is $WC/D^2$.
3. **Change the origin to the requested word.** Use the least frequent fixed
   word in each prompt, here `capital` or `largest`. For each proposed Y count
   how many distinct positions it occupied within five places on either side of
   that word in the cue segments. Multiply transfer by this count divided by one
   plus the number of segments containing Y in step 2. We call this the role
   rule. This use of observed positions as evidence for Mobility can suggest a
   Meaning. Proximity alone cannot establish which Meaning was used. The
   windows, case assumptions and arithmetic are experimental choices.

## Both names have to be right

Each request earns one for an exact spelling, $1/k$ if correct among $k$ tied
answers, and zero for a blank. **Both** requires two uniquely correct answers on
the same place. **Opposite** scores each of the 110 answers against the other
label with the same fractional rule. **Same** counts identical nonempty answers
to both requests.

| 2026 segments                           | Capital / 55 | Largest / 55 | Both / 55 | Opposite / 110 | Same / 55 |
| --------------------------------------- | -----------: | -----------: | --------: | -------------: | --------: |
| Direct prompt order                     |            3 |            0 |         0 |              0 |         0 |
| Discovered order                        |          29½ |           11 |         8 |              0 |         0 |
| Direct, then discovered, then transfer  |          32½ |           42 |        23 |             23 |        25 |
| Co-presence C/D                         |            6 |           28 |         0 |             34 |        55 |
| Transfer with reversed signs            |            6 |           31 |         0 |             38 |        52 |
| Transfer                                |            5 |           39 |         1 |             42 |        51 |
| Co-presence times role                  |           36 |           24 |        16 |             10 |         8 |
| Transfer times role                     |           37 |           30 |        19 |             13 |        13 |
| Transfer times role outside X's segment |           38 |           33 |        21 |             14 |        17 |

The first two rules use explicit occurrences with the requested X. Direct order
left 107 blanks, discovered order 68. Discovery and the fallback each had one
tie. The remaining rows answered all 110 uniquely. The fallback did particularly
well on the 18 places outside the two subnational groups.

Role gained 19 complete pairs over transfer and lost one. The loss was Alberta.
Transfer gave Edmonton and Calgary, and role repeated Edmonton. The improvement
was mostly on **capital**. All five correct capitals remained and 32 were
gained. For **largest**, four were gained and 13 lost. A rule that often chooses
a prominent city can do well on the second request without distinguishing the
two requests.

### Which change of origin tells the requests apart?

Keep each place fixed. Give both questions the same set of votes in step 2, or
the same cue in step 3. Swapping the two sets of votes still yields 21 complete
pairs. Swapping the two cues instead yields **zero** and gets both names exactly
backwards on 21 places.

| Step 2 votes for the two questions | Step 3 cues in order | Both / 55 | Same / 55 |
| ---------------------------------- | -------------------- | --------: | --------: |
| Respective                         | capital, largest     |        19 |        13 |
| Capital for both                   | capital, largest     |        21 |        12 |
| Largest for both                   | capital, largest     |        19 |        12 |
| Swapped                            | capital, largest     |        21 |        11 |
| Respective                         | capital, capital     |         0 |        53 |
| Respective                         | largest, largest     |         0 |        50 |
| Respective                         | largest, capital     |         0 |        11 |

The two sets of votes favor many of the same placements. For instance, `Y , X`
has 742 votes from capital pairs and 51 from largest-city pairs. `Y in X` has
502 and 49. The choice of cue in step 3 does most of the work of distinguishing
the requests. Even co-presence times role recovered 16 complete pairs. These
results give little reason to attribute the distinction to the two different
sets of learned intervals.

### Where the evidence comes from

The separate rule keeps a signed position only if at least one segment
witnessing it lacks X. For the stricter version, require an entire abstract
lacking X and exclude whole abstracts containing either cue from step 2. Keep
local distances within a segment. The three remaining successes were Ecuador,
Kazakhstan and New Zealand. The first and last were right under both screens.
Kazakhstan was a gain. All 19 other segment successes disappeared.

| Both correct, 2026               | Places | Fallback | Transfer | Role | Separate segment | Separate abstract |
| -------------------------------- | -----: | -------: | -------: | ---: | ---------------: | ----------------: |
| US states                        |     32 |        8 |        0 |   12 |               13 |                 0 |
| Canadian provinces               |      5 |        3 |        1 |    2 |                2 |                 0 |
| Other places                     |     18 |       12 |        0 |    5 |                6 |                 3 |
| All places                       |     55 |       23 |        1 |   19 |               21 |                 3 |
| Neither request has either order |     22 |        0 |        0 |    9 |                8 |                 0 |

The last row is a subset of the 55. Its 22 places had no candidate from the
direct or discovered order for **either** request. Nine successes there show
that the search can answer even when neither exact order yields a name for X.
There can still be explicit answers in other orders. Only the last column
changes the transfer text.

### Earlier text

On the 6,249,159 training leads from 2023 (310,334,614 tokens), the same orders
appeared with 832 and 98 pairs. Transfer earned both answers for one place and
role for 23, with 23 gains and one loss. Using either vote list for both
requests gave 22 or 23. Using just one cue gave zero or one. The 2023 and 2026
sets [share 6,147,130 training page IDs](../encyclopedia.md). Treat this as a
sensitivity check on the source.

| Both correct, 2023               | Places | Fallback | Transfer | Role | Separate segment | Separate lead |
| -------------------------------- | -----: | -------: | -------: | ---: | ---------------: | ------------: |
| US states                        |     32 |        8 |        1 |   14 |               15 |             2 |
| Canadian provinces               |      5 |        2 |        0 |    3 |                1 |             0 |
| Other places                     |     18 |        9 |        0 |    6 |                3 |             3 |
| All places                       |     55 |       19 |        1 |   23 |               19 |             5 |
| Neither request has either order |     25 |        0 |        0 |    8 |                8 |             1 |

## Reproduce

Prepare both [Wikipedia snapshots](../../corpus/README.md) and work from the
repository root with Python 3.12 or later. Each search took about five minutes
on the earlier text or ten on the later text, with peak memory under 1 GiB per
process here. Outputs are under `tmp/symbols/facts/contrast/`. The
[first digests](before.sha256) identify the plan, search and inputs. The
[output digests](predictions.sha256) identify every tied selection and blank.

```sh
sha256sum -c ai/training/facts/contrast/before.sha256
grep -E '/(structured|encyclopedia)/train\.txt$' ai/training/corpus/prepared.sha256 | sha256sum -c -
for source in structured encyclopedia
do
  python3 -m ai.training.facts.contrast.run --source "$source"
  python3 -m ai.training.facts.contrast.run --source "$source" --article
  python3 -m ai.training.facts.contrast.score --source "$source" --details
done
sha256sum -c ai/training/facts/contrast/predictions.sha256
python3 -m unittest -b ai.training.facts.contrast.test_contrast
```
