# Finishing a description with a name

> The art of folding paper is called **origami**\
> The art of beautiful handwriting is called **calligraphy**

Neither answer needed a training example of the entire sentence. In the 2026
snapshot even `called origami` never occurred in the training introductions. The
program found the words in the description at the beginning of a page called
_Origami_. It could move the title to the end of the description.

There is an important assumption here. Wikipedia supplies a Collection for each
article, **its title**, and marks out the introduction. We ask what
[aligning on Masses and on Start](../../symbols.md) can do given that much
structure. The program receives no choices, class of answer or answer length. It
can only propose a short title. Compare
[free continuation](../completion/README.md),
[discovering names without titles](../boundaries/README.md) and
[finding an answer in the subject's article](../subjects/README.md).

## Which row describes the answer?

Take the four least frequent distinct alphanumeric Masses in the prompt known to
the corpus, or all if fewer. Use folded case throughout. Keep training rows
observed under either of the two rarest origins, up to 10,000 occurrences per
origin evenly spaced through its index. Use only the first 160 positions of each
row. Require a shared origin in that part of the row. For an answer take the
title, removing a final parenthesized qualifier, and require one to four
alphanumeric tokens. Exclude titles already in the prompt.

For each row count three things.

- **Shared** counts the distinct selected Masses in the row.
- **Early** counts those in its first 20 positions.
- **Reverse** counts how many different introductions reached from the prompt
  also mention this answer. For each of the four origins take the longest
  visible title containing it, choosing the earliest one in a tie. If there are
  several articles with the same folded name, take the last unqualified title,
  otherwise the first qualified one. Look for contiguous title Collections in
  each of those rows.

Rank by the sum. Prefer more occurrences of the whole answer anywhere in
training introductions, then more distinct prompt Masses shared anywhere in the
first 160 (including punctuation), then the largest number of identical signed
positions on aligning around one shared origin, then the earlier row. Keep the
strongest row per spelling. The choice to add the three counts, thresholds and
tie rules are our experiments. All alternatives operate on the same observations
except where the source of proposals changes.

## Preparing a test

We used 120 factual prefixes from [the initial panel](../completion/prompts.tsv)
and [its replication](../completion/replication.tsv) for development. We
inspected misses and tried ten further priorities including requirements for
corroboration. The sum tied for the best first choice on Structured, with 27/120
against 4 for free continuation. On the earlier source it got 14 against zero.
The Wikipedia sources [overlap substantially](../corpus/README.md). The earlier
one has shorter introductions and lacks some pages. Changes between them cannot
be attributed to size alone.

A separate writer prepared [50 pairs](fresh.tsv), ten pairs per topic. Each pair
has different answers and shares at least its final two words. We ran with the
answers masked and recorded the prediction digests before opening the key.
Running with the answers visible reproduced both digests. The writer did not see
the development list. Two prompts and 22 answer occurrences nevertheless repeat
development material. We report the whole test and remove entire affected pairs
below.

Titles must match the full folded reference. A different correct name can
therefore miss. The unrestricted rule `close` has up to 16 steps and gets credit
if its answer **begins** with the reference on a token boundary, even if it
later contradicts it. For example, `watt per square metre` earns credit for
`watt`. A hit alone is weak evidence of understanding.

## Results on all 100 prompts

| Rule                                         | 2023 first | 2023 in five | 2026 first | 2026 in five |
| -------------------------------------------- | ---------: | -----------: | ---------: | -----------: |
| Combined                                     |         10 |           18 |         18 |           28 |
| Drop Reverse                                 |         10 |           18 |         16 |           26 |
| Drop Early                                   |         10 |           22 |         13 |           30 |
| Drop the usage tie rule                      |          5 |           12 |         15 |           27 |
| Drop the signed tie rule                     |         10 |           18 |         18 |           28 |
| Most frequent eligible title                 |          1 |            3 |          0 |            1 |
| Shared, Early, total overlap, then usage     |          8 |           13 |         14 |           24 |
| Insert signed alignment before total overlap |          8 |           13 |         12 |           24 |
| Instead reflect the signed offsets           |          7 |           13 |         12 |           24 |
| Prioritize any reverse support               |          6 |           17 |         14 |           24 |
| Shared, then Reverse                         |          8 |           14 |         14 |           23 |
| Propose directly from reverse introductions  |          0 |            2 |          0 |            2 |
| Unrestricted continuation                    |          6 |            — |          6 |            — |

The largest 2026 difference among the omissions was the use of **Start**.
Restoring it fixed 11 and spoiled 6. Restoring Reverse fixed 3 and spoiled 1. It
changed a few decisions, with no net increase in the older source. Signed order
as the final substantive tie rule changed no first choices. Promoting it failed
to beat reflection in 2026. The evidence here favors looking near the beginning
of a row and identifying that row's subject. It gives little support for a
special role of equality at long signed distances.

| Evidence for the reference, anywhere in training unless specified | 2023 | 2026 |
| ----------------------------------------------------------------- | ---: | ---: |
| Occurs as text                                                    |  100 |  100 |
| Available as an allowed title in some sense                       |   89 |   99 |
| Follows the last Mass of the prompt                               |   83 |   89 |
| Follows its last three                                            |   37 |   41 |
| Follows the entire prompt                                         |    1 |    1 |
| Reached as the title of a selected row                            |   47 |   64 |
| Mentioned in a reverse introduction                               |   29 |   40 |
| Both of the last two                                              |    9 |   23 |

In 2026 the combined rule recovered 8 natural science, 5 everyday vocabulary, 3
history, 2 books or arts and **0 geography** answers out of 20 each. It got both
sides of four pairs correct (heart/bladder, Venus/Earth, joule/watt,
origami/calligraphy), repeated the same answer across 13 pairs and gave the
other side's reference once. Free continuation got both sides of none, repeated
26 continuations and crossed five answers. On 2023 the combined rule got one
pair, repeated 14 answers and crossed one.

### How many hits survive stricter exclusions?

Keep pairs intact. Each line adds another exclusion to the previous one.

| Remaining prompts                                     | 2023 combined | 2023 free | 2026 combined | 2026 free |
| ----------------------------------------------------- | ------------: | --------: | ------------: | --------: |
| All 100                                               |            10 |         6 |            18 |         6 |
| 96 without a repeated prompt                          |             8 |         6 |            17 |         6 |
| 62 without a repeated reference                       |             3 |         4 |            10 |         4 |
| 60 without the full prompt plus reference in training |             3 |         3 |             8 |         3 |

On the last line, none of the eight 2026 successes had ever followed the
prompt's last three Masses. Two had never followed even its last Mass,
`John Wilkes Booth` and `origami`. Only one pair remained fully correct. These
smaller groups are checks made after opening the answers.

### Did the right evidence win?

We recovered the actual winning row behind each of the 28 first-choice hits. Two
AI readers independently saw prompt, answer, original title and first 160
positions. For a control we kept that same title, answer and row but switched to
the other prompt in its pair. The readers did not see the condition, and
[agreed on all 56 displays](ratings.tsv). They share a model.

| Rows                   | Explicitly states the answer, including paraphrases | Indirect | Unrelated or wrong |
| ---------------------- | --------------------------------------------------: | -------: | -----------------: |
| 2023 hits              |                                                  10 |        0 |                  0 |
| 2026 hits              |                                                  16 |        1 |                  1 |
| Crossed prompts pooled |                                                   0 |        0 |                 28 |

The indirect row discusses collagen. The false success is more revealing. For
`A baby sheep is called a` the winning title was **Lamb (island)**,
page 2174401. Its mention of Sheep Dogs and the removal of the qualifier made a
good spelling available for the wrong reason. Several genuinely helpful rows,
including `Heart`, were disambiguation pages. Simply rejecting every qualified
title would also remove useful evidence.

## Reproduce

Prepare both
[Wikipedia sources and their positional indexes](../corpus/README.md). From the
repository root run the following. Each run uses one source at a time.

```sh
python3 -m ai.training.definitions.run --explain 'The art of folding paper is called' 'A baby sheep is called a'
for source in encyclopedia structured
do
  python3 -m ai.training.definitions.study "$source"
  python3 -m ai.training.definitions.study "$source" --fresh
done
python3 -m ai.training.definitions.compare
python3 -m ai.training.definitions.evidence
python3 -m unittest ai.training.definitions.test_run
```

The first two study runs per source write ranked answers and coverage under
`tmp/symbols/definitions/`. The comparison reconstructs the label-free files
from the scored ones and prints their SHA-256 digests. The evidence check
rebuilds the reader material from the original training rows and verifies each
ID against the saved readings.

```text
08aecacea5d404e54042f64b31e17b4b5e702e4c3489ea19e9ef59ff8dc8df6a  encyclopedia-fresh.predictions
3b0abe09d0e36b7aad1149185ec39c957f58006ca5b1e8dc0b529f12e743e3d8  structured-fresh.predictions
```
