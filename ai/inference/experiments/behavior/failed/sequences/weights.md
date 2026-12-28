# Can one weight matter to a phrase alone?

We changed **one number** in Pythia-70M and asked every question of the
following form. Take any subsequence of five words. Does one group of its words
go together more strongly with a second group or with a third?

For `the quick brown fox tells`, **one of the 375 answers changed**. It was
`quick brown` choosing between `the` and `fox`. All 26 choices between two later
tokens after an earlier subsequence stayed the same.

Then we tried the reverse. For `the quick brown fox gentleman`, a different
weight left **all 375 answers intact**. Exactly one of the 26 next-token choices
changed. After `the`, the model originally preferred ` gentleman` to ` fox`. Now
it preferred ` fox`.

This is a test of
[which answers are Necessary](../../../../../inference.md#discovering-a-particular-answer).
For either changed answer, we have two actual networks that agree on every other
answer in these two lists. No deduction from those other answers alone can
guarantee the missing one across both networks.

## What did we change?

Each edit sets one entry of the untied output matrix `embed_out.weight` to zero
in memory. The model, text, tokenization, and all other weights stay fixed. We
restore the entry after each run. We verified that restoring the weights
reproduces all the recorded measurements.

| Last word |    Row | Column |   Weight removed | Group answers changed | Next-token answers changed |
| --------- | -----: | -----: | ---------------: | --------------------: | -------------------------: |
| tells     |  8,599 |    176 |     0.0791015625 |                 **1** |                          0 |
| gentleman | 21,205 |    173 | 0.12237548828125 |                     0 |                      **1** |
| gentleman | 21,205 |      0 |  0.0770263671875 |                     3 |                          1 |

Indices start at zero. The total for `tells` includes the pair's advantage for
`the` over `fox` changing from $-0.2004$ to $+0.1548$ nats.

The last row gives a link to the
[Euclidean drawings](README.md#if-we-allow-nonadjacent-pairs). Among the 205
questions with equal-sized alternatives, only the same phrase answer changes. It
goes from $-0.3949$ to $+0.0411$. The two drawings for `gentleman` and `lady`
reproduce the 75 answers for singles and pairs in the full sentence before and
after this edit, **now with the same last word**. Two questions with
unequal-sized alternatives also change.

### Which questions did we count?

We keep each word's original tokens including any leading space. For the
[group score](README.md#what-is-the-model-actually-comparing), allow all
nonempty disjoint groups of positions. We compare total interactions without
dividing by group size. We count each reversal of the alternatives only once.
The 375 questions include 120 about three individuals.

| Words retained | Subsequences | Group questions per subsequence | Total |
| -------------: | -----------: | ------------------------------: | ----: |
|              5 |            1 |                             195 |   195 |
|              4 |            5 |                              30 |   150 |
|              3 |           10 |                               3 |    30 |

For the next token, pick any two positions as alternatives. Use any subset of
the positions preceding **both** as a prefix in its original order. With $i$
positions preceding the earlier alternative, this gives $2^i$ prefixes. We have
$4+6+8+8=26$ questions. Each of these five words is one token here. We checked
the answers both by comparing sequence probabilities and by reading logits after
just the prefix.

All three edits also preserve the following information.

- The full Ordering of the individual interactions in each retained text, 150
  comparisons in all, including comparisons of disjoint differences.
- The starting rank of all five tokens relative to each other.
- For each pair of proposed next tokens, the order of their log odds over all
  its prefixes, 43 comparisons in all.

Many of these answers depend on each other. We list them to specify what a
predictor could be given, without attributing independent evidence to each one.

## Why preserving every group answer can miss the next token

Let $Y$ and $Z$ be two tokens and $X$ a preceding phrase. Take the retained text
$XYZ$. Write $d(X)=\log P(Y\mid X)-\log P(Z\mid X)$. Expanding the
[interaction](README.md#what-is-the-model-actually-comparing) gives

$$
H(X,Y)-H(X,Z)=d(X)-d(\varnothing).
$$

So the Similarity answer tells us **which way the odds moved**. We need to know
where they started to tell which token wins. Here is what happened when we
removed weight 173. Positive values favor ` fox` over ` gentleman`.

| Log odds            |    Original |      Edited |
| ------------------- | ----------: | ----------: |
| At the start        |     +0.2263 |     +3.2815 |
| After `the`         | **−0.4132** | **+2.5275** |
| Change due to `the` |     −0.6395 |     −0.7540 |

`the` helps ` gentleman` relative to ` fox` both times. Only the first change is
enough to put ` gentleman` ahead. Even the full order of the eight log odds for
this pair stays fixed. The smallest value is negative in the first network and
positive in the second.

### What extra information would suffice?

Suppose we have the **numerical** differences of interactions. With $n$ distinct
single tokens, knowing the starting log odds on the $n-1$ links of any tree
connecting them suffices. Add the signed values along the tree to recover any
starting log odds. Then add the change measured by the corresponding group
question. This recovers every next-token comparison defined above.

That many starting ratios can also be necessary even if given the exact
numerical interactions. Write $\ell(S)$ for the log probability of the
**retained** positions $S$. Adding $\sum_{i\in S} b_i$ to every $\ell(S)$ leaves
every interaction unchanged. Each word's contribution cancels. But it changes
each log odds for $i$ versus $j$ by $b_i-b_j$. If the supplied ratios leave the
graph disconnected, we can shift all the values in one component.

Such examples exist for causal predictors. Use distinct tokens, with
$\ell(S)=-C|S|+\sum_{i\in S} b_i$ and $C$ large enough to leave probability for
an unused token. Even independent draws suffice. The argument concerns what the
scores determine in general. The Pythia examples above preserve orders while
their numerical interactions can change.

### If we know only the answers

Even exact starting probabilities need not suffice with ordinal group answers.
Give ` fox` a starting advantage of one nat over the last word. In the previous
example add a bonus of $b$ to every retained text containing both `the` and the
last word. All group interactions then scale together with $b$. Changing $b$
from $1/2$ to $2$ preserves every group answer and the starting probabilities.
The advantage after `the` changes from $1-1/2$ to $1-2$. A sufficiently large
$C$ again makes this possible. At each prefix, give each allowed next word its
conditional probability and assign the remainder to the unused token.

## Did a top token change?

We also compared the entire vocabulary on a longer prompt, repeating the first
four words after a comma. No sampling was involved.

| Prompt                                               | Original winner | Edited winner | Original probability of the repeated word | Edited probability |
| ---------------------------------------------------- | --------------- | ------------- | ----------------------------------------: | -----------------: |
| `the quick brown fox gentleman, the quick brown fox` | gentleman       | comma         |                                    21.60% |              1.05% |
| `the quick brown fox tells, the quick brown fox`     | tells           | is            |                                    18.53% |              5.31% |

Here we used columns 173 and 176. The winner after the first four words alone
stayed the same. We searched endings, weights and repetition formats for
examples. A different winner establishes a behavioral difference. It gives no
general quality ranking of the two networks.

## How often did the checks miss a change?

We also removed each of the 512 weights of each selected output row separately.
Each entry below counts how many edits passed the indicated checks and how many
**of those** changed the winner on the longer prompt.

| Answers preserved                                     | gentleman, passed | Changed winner | tells, passed | Changed winner |
| ----------------------------------------------------- | ----------------: | -------------: | ------------: | -------------: |
| All 120 individual answers                            |               166 |            140 |           150 |            102 |
| All 205 answers with equal-sized alternatives         |                50 |             35 |            63 |             30 |
| All 375 group answers                                 |                21 |             10 |            24 |              2 |
| Also every individual Ordering and the starting order |                19 |              8 |            22 |              1 |

All eight in the last row for `gentleman` also changed the direct choice after
`the`. These are selected rows and prompts. The results rule out using the group
checks as a guarantee of safe weight removal. They do not establish that a
particular weight contains a phrase or that a particular comparison caused the
change on the repeated prompt.

[Replay the measurements, controls and precision checks](reproduce.md#remove-one-weight)
