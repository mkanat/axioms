# Predicting a phrase choice before measuring it

We tested whether the [rules for Collections](forcing.md) predict how much two
words go together with a third word or with another pair. We used
[whole-sentence effects](README.md#what-is-the-model-actually-comparing). We can
measure these independently for a single word and for a pair.

Here is the experiment in one sentence from
[Inference from Similarity](../../../../../inference.md#the-upper-bound-for-necessary-questions).

> The math here is actually quite simple.

Does `quite simple.` favor `is` or `actually`? We have four individual
interactions from Pythia-70M.

| Word      | With `is` | With `actually` | Favors   |
| --------- | --------: | --------------: | -------- |
| `quite`   |     2.948 |           3.117 | actually |
| `simple.` |     4.273 |           0.429 | is       |

The words disagree. But four comparisons of individual differences
[force the pair to favor `is`](forcing.md#four-words) if it behaves as a
Collection. We withheld the measurements needed to check the pair's answer until
after prediction. Its interactions were 8.492 with `is` and 2.569 with
`actually`.

The test can fail. In “These numbers keep getting smaller and smaller.” the
individual comparisons in SmolLM2-135M force `These numbers` to favor `keep`
over the first `smaller`. The measured interactions are 5.740 and 7.388. The
model favors `smaller`.

## Keeping the answer out of the premises

For each sentence we use one position per word, leaving punctuation attached. We
first give the predictor the log probabilities of the original sentence and
versions with one or two words deleted. It orders the individual differences at
each word by interaction strength. Only these comparisons reach the
[logical test](forcing.py). It either predicts the only answer consistent with
treating the phrases as Collections or leaves the question open.

For an adjacent pair $X$ choosing between alternatives $Y,Z$, the measured
difference is

$$
H(X,Y)-H(X,Z)=L(X\cup Y)-L(Y)-L(X\cup Z)+L(Z).
$$

$L$ is the log probability of the remaining sequence after the indicated
deletions. The first and third terms require removing **three** words if the
alternatives are individuals and **four** if they are pairs.
[The predictor](trial.py) cannot read either term. The checker uses both. The
two calculations do share the terms for deleting each alternative alone. The
controls below include a prediction using only those two terms.

We tried every disjoint triple with an adjacent pair as anchor and two
individuals or two adjacent pairs as alternatives. All relative positions are
allowed. For example, the anchor can come after both alternatives. The
alternatives are in textual order to avoid counting a question twice.

## What happened?

We began with [27 short sentences](texts.py) from the inference paper. We then
repeated the same comparison on 135 other sentences from
[Space From Reason Alone](../../../../../../space/space_from_reason_alone.md).
The totals include all four models. We count an actual tie as its own answer.
There were no ties in the measured targets here.

| Individual answers used                       | First 27 sentences, correct / predicted | Next 135 sentences, correct / predicted |
| --------------------------------------------- | --------------------------------------: | --------------------------------------: |
| Members agree about two words                 |                         11,008 / 12,383 |                         56,961 / 64,441 |
| Members disagree but chains settle the choice |                               345 / 390 |                           1,860 / 2,166 |
| Three pairs, settled by matching              |                           1,671 / 1,829 |                           8,888 / 9,906 |

On the 135 sentences the two word-alternative rows together cover 66,607 of
104,412 questions. In the 2,166 disagreements where a conclusion followed,
copying the first member gets 1,079 right and copying the second gets 1,087.
Adding their numerical advantages gets the same 1,860 as the chains. The chains
certify that knowing just the order suffices for that sum's sign.

For three pairs, the rule makes a prediction on 22.4% of 44,160 questions. Here
are the results on exactly those questions.

| Model                 | Predictions | Collection rule | Add individual scores | Prefer the alternative whose deletion costs more |
| --------------------- | ----------: | --------------: | --------------------: | -----------------------------------------------: |
| Pythia-70M            |       2,550 |           2,279 |                 2,253 |                                            1,521 |
| SmolLM2-135M          |       2,369 |           2,139 |                 2,109 |                                            1,610 |
| SmolLM2-360M-Instruct |       2,536 |           2,242 |                 2,216 |                                            1,766 |
| GPT-2                 |       2,451 |           2,228 |                 2,219 |                                            1,594 |
| **Total**             |   **9,906** |       **8,888** |             **8,797** |                                        **6,491** |

Adding each anchor member's ranks of the candidate words gave 8,753 hits and 112
ties. Choosing the pair nearer in the text gave 7,696 hits and 614 ties. The
rule and numerical addition gave different answers just 297 times. The rule won
194 and addition won 103. Pooling models within each sentence gave the rule more
hits on 45 sentences and fewer on 18, with 72 tied. Many questions reuse the
same words and model evaluations. They are dependent observations.

The choice of questions matters. We also let addition choose its own questions
with the largest absolute margins, keeping the same number within each sentence
and model. It got **8,873** correct to the rule's **8,888**. On the first 27
sentences it got **1,681** to the rule's **1,671**. We have little reason to
prefer one method to the other on accuracy alone if both can choose when to
answer and both have scores.

### What does knowing the entire Ordering add?

Individual judgments compare only differences that share a word. What if we also
know the order of all disjoint differences? In that case the
[matching test](forcing.md#the-general-test) can sort each side and pair
corresponding terms. If a term on the larger side falls short, there are too few
partners for it and the terms above it on the other side.

On the 135 sentences this supplies 9,017 more predictions about a pair choosing
between two individual words. The model agrees with 6,690. It supplies another
3,818 predictions about three pairs, with 3,072 correct.

## What numerical information does the paper suggest using?

Let $Y=(C,D)$ and $Z=(E,F)$. Compare how well $X$ goes with each pair by summing
the four individual interactions across the two groups. Call the advantage for
$Y$ by this method $R$. The
[geometry of the midpoints](gain.md#why-the-difference-inside-an-alternative-matters)
suggests also using $I=H(C,D)-H(E,F)$, the difference in how strongly the two
words **inside** each alternative go together.

In one Euclidean drawing of the individual judgments, the advantage has the sign
of $R-I$. On a forced question, every compatible drawing agrees. On the
remaining questions, numerical choices about the drawing can change the answer.

| Evidence that forces a sign    | Three-pair questions | $R$ correct | $R-I$ correct |
| ------------------------------ | -------------------: | ----------: | ------------: |
| Individual comparisons         |                9,906 |       8,797 |         8,888 |
| Need the full Ordering as well |                3,818 |       3,043 |         3,072 |
| Even that leaves the sign open |               30,436 |      20,709 |        20,363 |

Always using the full adjustment loses 226 answers overall. Using it only where
the individual judgments force the choice gains 91. The key distinction is when
the sign follows from the order alone.

### Can we estimate the effect better?

We tried $R-\lambda I$ for $\lambda$ from 0 to 1 in steps of 0.1 on the first 27
sentences. The highest count was 6,385 out of 8,160 at $\lambda=0.3$. This is an
**empirical estimate**. The paper supplies the internal terms and their full
coefficients for the midpoint drawing. It supplies no fitted fraction.

On the 135 sentences, this estimate gained 709 answers over addition. We had
already examined the results of addition and the full correction on these
sentences when we tried the intermediate values. We therefore fixed 0.3 and
tested on 204 new sentences from the
[formalization](../../../../../../space/formalized.md).

| Sentences | Questions | Addition | Partial adjustment | Full midpoint adjustment |
| --------- | --------: | -------: | -----------------: | -----------------------: |
| First 27  |     8,160 |    6,237 |              6,385 |                    6,112 |
| Next 135  |    44,160 |   32,549 |             33,258 |                   32,323 |
| Final 204 |    70,536 |   51,122 |             51,853 |                   49,742 |

On the final set the partial adjustment gained 731 correct answers, about one
percentage point. It gained 61 on Pythia, 293 on SmolLM2-135M, 202 on
SmolLM2-360M-Instruct and 175 on GPT-2. Pooling models by sentence, it won on
118, tied on 35 and lost on 51. It was wrong 18,683 times.

### Can we save model evaluations?

Suppose we want every choice between three disjoint pairs, even when the members
of a pair are separated. For an $n$-word text we can estimate all $45\binom n6$
choices from $1+n+\binom n2$ sequence scores. By contrast, if we measure the
answers directly and reuse each deletion across all questions, the formula needs
$\binom n2+\binom n4$ scores. There is no need to run the model again for every
comparison.

On the first 27 sentences this gives 1,223 scored sequences per model for
estimation and 5,149 for direct measurement. We repeated the estimation with a
separate run containing **only** the original texts and the one- and two-word
deletions. The adjusted estimate matched 753,715 of 891,540 answers (84.5%).
Addition alone matched 746,463. These sentences were also used to choose the
coefficient on adjacent pairs.

This saves about 76% of the sequence evaluations in this particular analysis.
For one question, direct measurement needs just four scores. These counts
measure neither execution time nor model size.

[Reproduction commands and precision checks](reproduce.md)
