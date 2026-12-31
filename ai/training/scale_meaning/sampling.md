# Can the assignment procedure reveal the answers?

Yes. The first version of the
[two-hole experiment](README.md#use-the-comparisons-to-recover-missing-words)
ordered complete triples by a hash of their article ID, frame and answer. It
took the highest remaining key and paired it with the lowest compatible key.
That left a recognizable pattern even without reading training text.

The original key was the SHA-256 digest of Python's `f"{doc}/{frame}/{answer}"`,
read as a big-endian unsigned integer. Here `frame` is the tuple of the two
visible origins.

For each possible assignment compute the first completed key minus the second.
Prefer the larger difference. A second test ignores presentation order and
prefers the larger absolute difference. In the original test, the first
procedure recovered 128 of 156 common-origin assignments just from the keys. The
same test without article IDs recovered 69.

The position comparisons receive only the two frames and the candidates in
alphabetical order. They never receive the article ID or the key. Even so, the
question selection was sensitive enough to warrant replacing it and rerunning
every reported assignment. This correction followed inspection of the original
test results. It does not affect the separate quartet or age experiments.

## Random priorities

Within each group, shuffle all pairs of occurrence indices using Python's
`Random(0)`. Flip a coin for which index to present first on every proposal,
including rejected ones. Accept a pair if both indices are unused and both
possible assignments satisfy the same eligibility conditions. A rejected index
can still be used in a later proposal. Within a group, the proposal order is
independent of spellings, completed keys and document IDs. Eligibility still
depends on observations and the requirement that the articles differ. Accepting
an early pair can prevent later matches.

These are the fractions the key alone recovered. **Separate** means both origins
have witnesses individually. **Common** means only the common origin has a
witness for each candidate. The two columns at right also remove the article IDs
from the key.

| Inventory | Origins  | Pairing | Questions | Signed | Absolute | Signed, no IDs | Absolute, no IDs |
| --------- | -------- | ------- | --------: | -----: | -------: | -------------: | ---------------: |
| Probe     | Separate | Former  |       543 |  82.9% |    68.1% |          53.6% |            51.2% |
| Probe     | Separate | Seed 0  |       488 |  47.5% |    52.3% |          47.7% |            51.2% |
| Probe     | Separate | Seed 1  |       490 |  51.4% |    50.6% |          48.4% |            55.7% |
| Probe     | Common   | Former  |       156 |  82.1% |    66.0% |          44.2% |            53.8% |
| Probe     | Common   | Seed 0  |       152 |  42.1% |    52.0% |          49.3% |            44.1% |
| Probe     | Common   | Seed 1  |       152 |  60.5% |    48.7% |          49.3% |            52.6% |
| Sampled   | Separate | Former  |       443 |  85.6% |    72.5% |          54.6% |            49.7% |
| Sampled   | Separate | Seed 0  |       407 |  46.9% |    49.6% |          48.6% |            52.3% |
| Sampled   | Separate | Seed 1  |       408 |  49.3% |    48.8% |          44.9% |            50.7% |
| Sampled   | Common   | Former  |       213 |  82.2% |    65.7% |          54.5% |            48.4% |
| Sampled   | Common   | Seed 0  |       211 |  46.9% |    52.6% |          47.4% |            48.3% |
| Sampled   | Common   | Seed 1  |       210 |  47.1% |    43.8% |          50.0% |            49.5% |

Individual draws still fluctuate. For example, the signed rule on the Probe
common-origin questions scores 42.1% and 60.5%. The earlier advantage for the
exact key with article IDs does not persist across the draws.

The actual position rules on these two draws give the following percentages. The
Single, Both and Narrow columns use the candidates as references, with half
credit for ties. The main experiment reports seed 0 throughout.

| Inventory | Origins  | Seed | Assignments | Columns | Single |  Both | Narrow |
| --------- | -------- | ---: | ----------: | ------: | -----: | ----: | -----: |
| Probe     | Separate |    0 |         488 |   88.0% |  56.6% | 58.4% |  58.9% |
| Probe     | Separate |    1 |         490 |   89.9% |  57.8% | 58.6% |  59.6% |
| Probe     | Common   |    0 |         152 |   50.0% |  59.9% | 58.9% |  64.8% |
| Probe     | Common   |    1 |         152 |   50.0% |  64.1% | 67.4% |  71.4% |
| Sampled   | Separate |    0 |         407 |   86.7% |  64.4% | 65.4% |  63.3% |
| Sampled   | Separate |    1 |         408 |   85.4% |  61.2% | 64.0% |  61.9% |
| Sampled   | Common   |    0 |         211 |   50.0% |  70.6% | 67.5% |  62.3% |
| Sampled   | Common   |    1 |         210 |   50.0% |  69.0% | 66.0% |  61.4% |

The original Probe estimate for Narrow on common-origin assignments was 73.1%
(103 right, 31 wrong and 22 ties). The corrected results are 64.8% and 71.4%.
The estimate depends on which holes get paired even though the prediction rule
does not see the article IDs.

## Discard every failed proposal

As a further check, shuffle the indices in each group once and take them in
consecutive pairs. Unpaired indices at the end of a group are unused. Discard
both indices of every rejected pair. The choice of one partner now cannot affect
later proposals. Repeat for seeds 1 through 8. Different draws can reuse the
same material, so these are sensitivity ranges over eight runs. The endpoints
give the lowest and highest results recorded for each column separately,
counting a tie as half credit.

| Inventory | Origins  | Assignments |   Columns |     Single |       Both |     Narrow |
| --------- | -------- | ----------: | --------: | ---------: | ---------: | ---------: |
| Probe     | Separate |       16–35 | 83.3–100% | 36.1–69.2% | 41.7–71.2% | 48.6–71.2% |
| Sampled   | Separate |        6–19 | 71.4–100% | 50.0–72.2% | 42.9–94.4% | 28.6–94.4% |
| Probe     | Common   |      97–115 |     50.0% | 58.0–64.3% | 56.7–65.2% | 67.0–74.1% |
| Sampled   | Common   |     158–171 |     50.0% | 64.9–73.1% | 61.6–70.3% | 58.2–68.1% |

All three transfer columns use the candidate as reference. In the Separate
design few pairs pass the conditions for all four placements. Those small
samples give little precision. The Common design still has enough examples to
see the advantage of transfer when direct witness counts tie. The size of the
advantage varies with the particular pairings.

## Score every compatible pair

We can also remove the random draw entirely. Allow each held-out triple to
participate in **every** compatible pair once. This gives two useful ways to
count. **Per pair** gives each assignment one vote. **Per triple** first
averages a triple's result over all of its partners, then averages over all
participating triples. This keeps a triple with many partners from dominating
the result. Each tie receives half credit.

For the Separate design, Columns gives the following results.

| Inventory | Participating triples | All pairs | Right / wrong / tied | Per pair | Per triple |
| --------- | --------------------: | --------: | -------------------: | -------: | ---------: |
| Probe     |        1,230 of 1,305 |    33,261 |  29,383 / 3,868 / 10 |    88.4% |      88.7% |
| Sampled   |        1,146 of 1,314 |    18,382 |  15,687 / 2,683 / 12 |    85.4% |      86.9% |

For the Common design, 336 of 392 eligible Probe triples have a compatible
partner, as do 463 of 528 Sampled triples. The results below use candidates as
references. The Columns comparison ties every assignment by construction.

| Evidence | Probe, 3,070 pairs | Per triple | Sampled, 4,949 pairs | Per triple |
| -------- | -----------------: | ---------: | -------------------: | ---------: |
| Size     |              51.9% |      52.0% |                49.9% |      49.9% |
| Article  |              60.3% |      59.4% |                63.8% |      60.8% |
| Single   |              63.6% |      62.3% |                73.1% |      70.0% |
| Both     |              65.8% |      65.1% |                69.4% |      67.3% |
| Narrow   |              71.8% |      69.8% |                64.8% |      64.3% |
| Mirror   |              51.3% |      49.4% |                47.8% |      46.8% |

Narrow in the Probe inventory gives 2,030 correct, 690 wrong and 350 ties.
Single in the Sampled inventory gives 3,318 correct, 1,036 wrong and 595 ties.
Under either way of counting, which positions give the strongest result still
depends on the inventory. These assignments overlap extensively. They measure
performance on this fixed set of comparisons and cannot be counted as thousands
of independent trials.

## Reproduce

After [preparing WikiText](../corpus/README.md), run from the repository root.
The audit reconstructs the former selection for the key comparisons and the
historical Columns and Narrow results.

```bash
python3 -m ai.training.scale_meaning.transfer test --audit
python3 -m ai.training.scale_meaning.transfer test --from-counts --audit
python3 -m ai.training.scale_meaning.transfer test --pair-seed 1
python3 -m ai.training.scale_meaning.transfer test --from-counts --pair-seed 1
python3 -m ai.training.scale_meaning.transfer test --all-pairs
python3 -m ai.training.scale_meaning.transfer test --from-counts --all-pairs
```
