# Auditing and collecting human rankings

We tested the [benchmark auditor](../../tools/audit/) and
[labeling assistant](../../tools/labeler/) on the same 5,000 human rankings in
[Toshihiro Kamishima's SUSHI survey](https://www.kamishima.net/sushi/), set A.
Each person ranked ten items, giving 45 distinct pairwise comparisons. These are
two separate experiments. The survey supplied complete rankings, so we can
replay any sequence of questions and check every answer. We count comparisons
saved. The survey provides no measurements of time saved during live labeling.

## A model comparison changes when we separate the questions

For each person, draw 36 comparisons without replacement for training and
reserve nine for testing. We evaluated two simple predictors.

- **Personal win rate** picks the item with the higher fraction of wins in that
  person's observed comparisons. It guesses randomly on ties or missing
  evidence.
- **Population majority** picks the winner of that pair across all training
  respondents who compared it, breaking ties in favor of the left item.

| Test questions                             |  Count | Personal win rate | Population majority |
| ------------------------------------------ | -----: | ----------------: | ------------------: |
| All                                        | 45,000 |            87.44% |              65.70% |
| Deducible from that person's training data | 32,592 |            98.93% |              69.02% |
| Unresolved                                 | 12,408 |            57.27% |              57.00% |

A duplicate check finds zero repeated questions, even allowing for reversed
pairs. The auditor found training proofs for **72.43%** of the test set. We
independently checked the paths with NetworkX 3.7 and replayed the cited
training records. The shortest proof used two records in 32,379 cases and three
in 213. All inferred labels agreed with the survey.

The personal predictor had 9,783 more correct answers overall. Only 33 of those
net additional successes came on unresolved comparisons. The distinction matters
if the deployment goal is to predict preferences that the available answers
leave open. Deducible questions remain useful for measuring consistency, and
this audit alone cannot tell us how a predictor arrived at its answers.

## How many more comparisons do we need?

Give all four methods the same randomized starting order for each respondent. In
the second condition, supply the same 12 randomly chosen comparisons before
starting. Every method reproduced all 5,000 complete rankings in both
conditions.

| Method                                         | New questions from scratch | New questions with 12 known |
| ---------------------------------------------- | -------------------------: | --------------------------: |
| Python sorted with a direct answer cache       |                    113,046 |                      82,913 |
| Python sorted with transitive inference        |                    112,215 |                      66,053 |
| Python bisect.insort with transitive inference |                    111,089 |                      65,829 |
| Labeling assistant                             |                    110,462 |                      60,525 |

The last three methods share the same inference engine. This isolates the effect
of choosing which question to ask. Compared with binary insertion, the assistant
saved **5,304 questions (8.06%)** on the partially completed rankings. The mean
saving was 1.061 questions per respondent, with an approximate 95% paired
interval of 1.006 to 1.116. From scratch, the saving was just 0.125 per
respondent (0.085 to 0.166). Intervals use the sample standard error across
respondents for this randomized replay.

The assistant spends additional CPU time planning questions. Its advantage
depends on prior knowledge, the order of the items and the cost of asking. See
[other workloads](../../tools/labeler/) for cases where sorting wins. Both tools
assume internally consistent comparisons. The rankings here guarantee that
property by construction.

## Reproduction

From the repository root, download the original archive for research use and
pass its path to the [validation script](sushi.py). We used Python 3.14.11. The
default run uses only the standard library and the two local tools. It reads the
order file directly from the archive. We omit the survey data from this
repository under its terms of use.

```sh
mkdir -p tmp
curl -fL https://www.kamishima.net/asset/sushi3-2016.zip -o tmp/sushi3-2016.zip
python3 -m ai.inference.experiments.validation.sushi tmp/sushi3-2016.zip
```

The script prints the accuracy denominators and paired savings. To reproduce the
independent shortest path and proof checks, run with NetworkX from the inference
environment.

```sh
uv run --locked --group inference python -m ai.inference.experiments.validation.sushi tmp/sushi3-2016.zip --verify
```

Data reference — T. Kamishima, “Nantonac Collaborative Filtering, Recommendation
Based on Order Responses,” KDD 2003, pp. 583–588.
