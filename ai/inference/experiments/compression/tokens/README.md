# Which token comparisons survive removing weights?

Consider the Pythia-70M input vectors for ` cat`, ` dog` and ` car`. A space is
part of each token. In the trained table, dog favors cat over car and car favors
dog over cat. By the
[General Rule of Favor](../../../../inference.md#general-rule-of-favor), **cat
must favor dog over car**. If we remove weights, preserving the first two
judgments guarantees the third for this choice of Similarity.

Here an Entity is a token and the smaller squared Euclidean distance between
input rows wins. Equal distances produce a tie. A coordinate is a parameter used
to make a measurement. We never ask whether a coordinate favors one coordinate
over another.

We can preserve every one of these judgments on
[15 tokens](../../behavior/failed/judgments/words.py) with substantially smaller
embeddings. There are two limits. Extending the vocabulary can invalidate a
deletion, and the
[language model can answer differently](#does-the-llm-still-give-the-same-answers)
even on the original 15 tokens.

## The minimum premises for a particular set of answers

Write $AB$ for the difference between tokens A and B. By
[Symmetry and Ordering](../../../../../space/space_from_reason_alone.md#40-symmetry)
it is the same difference at both anchors. A question at A compares $AB$ to
$AC$. Start with
[the paper's consecutive comparisons](../../../../inference.md#the-full-law-of-minimum-decisions)
at each anchor. There are $n(n-2)$ including ties.

[The reduction](basis.py) makes one vertex for each unordered pair of tokens. It
connects tied pairs, contracts each connected group of ties, then draws arrows
for strict comparisons from nearer to farther. A cycle containing a strict
comparison is a contradiction. In the remaining acyclic graph, a path forces an
ordering. In the absence of a path in either direction the comparison is open.
The [realization argument](../identification/) shows that all three outcomes
remain possible in the paper's unrestricted space.

Let $t_i$ count vertices in tie group $i$, including singleton groups. Let $h$
count the **covers** in the strict order. A cover is a strict relation with no
forced intermediate group. Then the paper's minimum for this particular universe
is

$$
M(U)=\sum_i(t_i-1)+h.
$$

A group of $t_i$ vertices needs at least $t_i-1$ ties to connect it. Strict
judgments cannot prove a tie. Each cover needs at least one direct premise
because a path through another group would contradict the definition of a cover.
Both bounds are attained together. Keep a spanning tree of the observed ties in
each group and one actual question per cover. The proof uses no direct
comparison of disjoint pairs.

For three tokens the [independent test](test_basis.py) checks all 13 answer
sheets. For four it checks all 3,147 sheets, reconstructing them from the
retained premises and ruling out every smaller selection by enumeration. Of
those sheets, 2,829 need five judgments, 300 need six and 18 need eight. None
needs exactly seven. This is a description after seeing the answers. Finding it
can require asking more questions.

For [one particular question](particular.md), any answer that follows from all
the others has a proof using at most $n-1$ of them. With ties, a minimum set can
include judgments that are individually inferrable. We tested both claims across
all 3,147 four-Entity universes.

## Removing original weights

The ranking of 14 alternatives at 15 anchors gives 195 consecutive comparisons
and 1,365 individual questions. All four tables were strict. We store the
[identified premises](evidence/) and verify equality of judgments after deleting
whole columns from **just those 15 rows**.

For a strict premise $AB < AC$, the test on retained columns $S$ is

$$
\sum_{k\in S} \left[(E_{Ak}-E_{Ck})^2-(E_{Ak}-E_{Bk})^2\right]>0.
$$

For a tie the sum must be zero. Every weight is dyadic, so [the test](reduce.py)
scales to integers before computing a gap. Checking these minimum premises is
necessary and sufficient. We separately compared all 1,365 answers, including
both orientations, using exact arithmetic and a CPU embedding layer with
binary64 distance calculations.

| Model                 | Width | Minimum premises | Columns individually removable | Changed answers when all those columns are removed | Width retained by joint search |
| --------------------- | ----: | ---------------: | -----------------------------: | -------------------------------------------------: | -----------------------------: |
| Pythia-70M            |   512 |              167 |                              5 |                                                  4 |                            507 |
| SmolLM2-135M          |   576 |              161 |                            112 |                                                 59 |                            410 |
| SmolLM2-360M-Instruct |   960 |              160 |                              7 |                                                  4 |                            702 |
| GPT-2                 |   768 |              160 |                             63 |                                                 26 |                            600 |

The joint search tries 16 deterministic shuffle orders, accepting each deletion
only if all premises survive. It revisits previously rejected columns until a
pass makes no progress. All four resulting tables changed **zero** answers.
These are feasible widths. We have no proof of minimal width. A column that
fails individually can become removable after another change. For example, at 15
tokens there are four Pythia column pairs whose joint deletion is safe although
neither column is safe alone.

## Learning from the judgments alone

We also threw away every teacher coordinate and trained a new embedding from
each minimum CSV. [The fitter](learn.py) minimizes squared violations of the
strict inequalities with a unit margin, or squared differences for ties. It
tries five initializations at each requested width until it finds a binary16
table whose exact distances pass every premise. It fails if any question remains
open or the search cannot meet the constraints. An optimization failure gives no
lower bound on dimension.

| Model                 | Original weight bytes | New dimensions | New weight bytes | New file bytes | Changed answers |
| --------------------- | --------------------: | -------------: | ---------------: | -------------: | --------------: |
| Pythia-70M            |                15,360 |              8 |              240 |            436 |               0 |
| SmolLM2-135M          |                17,280 |              7 |              210 |            406 |               0 |
| SmolLM2-360M-Instruct |                28,800 |              7 |              210 |            406 |               0 |
| GPT-2                 |                46,080 |              7 |              210 |            406 |               0 |

The original cost counts the same 15 rows at checkpoint precision. The new file
includes the weights, 15 signed 32-bit token IDs and the safetensors header. It
runs directly as a new layer for the specified distance queries. It needs no
original weights or CSV at runtime. The CSV itself is 3,361 to 3,501 bytes
including word identities.

A direct table for these strict answers needs just 171 bytes at one bit per
question. One byte per unordered token pair also suffices to rank 105
differences. The distinctive result is a working Euclidean embedding trained
only from the logically sufficient comparisons. Its distances can differ from
the originals. [Exact recovery of the numerical rows](../failed/recovery/) is a
separate test.

## What happens as the vocabulary grows?

[The scaling test](scale.py) extends the first 15 words to 120 with tokens drawn
from [the paper](../../../../inference.md). The literal list is in the script.
We scanned the lowercased Markdown at revision `72c5269` with `\b[a-z]+\b`,
keeping new words of length at least three that round-trip as one leading-space
token in all four tokenizers. The sets are nested.

| Tokens | Questions | Pythia premises | SmolLM2-135M | SmolLM2-360M-Instruct |  GPT-2 |
| -----: | --------: | --------------: | -----------: | --------------------: | -----: |
|      4 |        12 |               6 |            5 |                     6 |      6 |
|      8 |       168 |              38 |           37 |                    34 |     39 |
|     15 |     1,365 |             167 |          161 |                   160 |    160 |
|     30 |    12,180 |             745 |          731 |                   727 |    746 |
|     60 |   102,660 |           3,205 |        3,178 |                 3,190 |  3,146 |
|    120 |   842,520 |          13,329 |       13,204 |                13,208 | 13,064 |

At 120 tokens only about 1.6% of the judgments are necessary. Applying the
column selections learned at 15 to all 120 rows changes 19,276, 48,368, 67,895
and 40,084 answers respectively.

We exhaustively tested every one- and two-column deletion against the premises.
For Pythia and both SmolLM2 models, the first 30 tokens already rule out all
such deletions. GPT-2 has four surviving columns at 120 tokens, 36, 314, 430 and
496, and exactly the six pairs among them. We searched additional tokens for a
witness. The GPT-2 token ` signific` favors ` somet` over ` med` in the original
table (IDs 2216, 1054 and 1117). All ten remaining deletions strictly reverse
that one judgment. These are token fragments.

Consequently **every one of 1,054,080 single or paired whole-column deletions**
across these four input tables changes some geometric judgment in its full
vocabulary. One counterexample suffices. This says nothing conclusive about
larger joint deletions, changing selected entries, or changing the remaining
weights.

## Does the LLM still give the same answers?

[The transfer test](transfer.py) zeroed the jointly removable columns at the 15
token rows in a running model, leaving the architecture unchanged. Every
geometric judgment at those rows still passed. We repeated all 2,730
[original prompt presentations](../../behavior/failed/judgments/) per model. We
also repeated the two tied-table models with a separate input copy so the output
weights stayed fixed. Neither test changes the checkpoint on disk.

| Model                 | Weights affected        | Strict switches among the two words and `equal` | Of these, both margins > 0.01 | Unrestricted winner switches |
| --------------------- | ----------------------- | ----------------------------------------------: | ----------------------------: | ---------------------------: |
| Pythia-70M            | Input                   |                                              60 |                            38 |                            0 |
| SmolLM2-135M          | Shared input and output |                                           2,639 |                         2,619 |                        2,594 |
| SmolLM2-135M          | Input only              |                                           2,008 |                         1,986 |                        2,594 |
| SmolLM2-360M-Instruct | Shared input and output |                                           2,519 |                         2,504 |                        1,307 |
| SmolLM2-360M-Instruct | Input only              |                                           1,965 |                         1,938 |                        1,307 |

The shared edit affects the two offered words' output weights and leaves the
`equal` row alone. This can bias the restricted comparison. Even with a fixed
classifier there were many changes.

### How do we know the winner changed?

There is no sampling. With the model in evaluation mode, we compare the largest
and runner-up logits before sampling for identical inputs. We do this separately
for the three permitted answers and for the entire output table. A tied maximum
is an abstention. One additional restricted Pythia change involved an
abstention. This accounts for 61 changed readouts but only 60 strict switches.
The 0.01 logit threshold is a descriptive sensitivity check.

On Pythia we repeated the unedited and edited runs with seeds 0 and 1. All 2,730
full logit vector digests matched on each repeat. Across edits all 2,730 digests
changed. A binary64 rerun reproduced 58 of the 60 strict switches with the same
winners, and no unrestricted switches. In the two that disappeared, one margin
was below 0.001 in binary32.
[Reflecting the two token tables](../../behavior/failed/witness/) gives a strict
unrestricted switch on a different prompt.

### Does a change help?

We tried two limited criteria. First, at each triple keep only premises at the
two other anchors that stay stable in both orders before and after the edit. On
Pythia those premises force 269 predictions. Both target displays matched 166
before and 167 after. Three matches were lost and four gained. For example, when
bed and star each favored neither alternative, Equality required orange to
answer `equal` too. Both displays agreed before the edit. The second chose star
afterward.

Second, we used a rough grouping of the catalog into animals, fruits, vehicles,
furniture and celestial objects. On the 720 displays with exactly one in-group
candidate, four Pythia changes moved to the in-group word and eleven moved away.
This is a post hoc proxy. Neither test establishes that a model improved or
retained general language ability.

## Reproduction

The [CSV-only example](evidence/) needs no pretrained weights. To repeat the
checkpoint tests, use the three
[local directories](../../behavior/failed/judgments/#reproduction) plus `gpt2`
containing `tokenizer.json` and `model.safetensors` from
[GPT-2 revision 607a30d](https://huggingface.co/openai-community/gpt2/tree/607a30d783dfa663caf39e06633721c8d4cfcd7e).
[The experiment](experiment.py) verifies all four weight digests. Its `--output`
option saves CSVs and both kinds of layers and checks the reloaded files.

```sh
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.compression.tokens.experiment pythia smol instruct gpt2 --output tmp/token-comparisons
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.compression.tokens.scale pythia smol instruct gpt2
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.compression.tokens.transfer pythia --controls
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.compression.tokens.transfer smol instruct
uv run --locked --group inference python -m unittest ai.inference.experiments.compression.tokens.test_basis ai.inference.experiments.compression.tokens.test_tokens
```
