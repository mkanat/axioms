# Which sequence comparisons can we infer?

[Checking an output weight before removal](practical.md)

In `the quick brown fox`, is `quick` more similar to `the` or to `fox`? What
about `quick brown` together?

## Counting words in order

If Similarity means proximity in the sentence, the word positions already answer
the first question. Number the words from zero.

| Word     | the | quick | brown | fox | jumped |
| -------- | --: | ----: | ----: | --: | -----: |
| Position |   0 |     1 |     2 |   3 |      4 |

`quick` is one step from `the` and two from `fox`. A phrase needs a position
too. If we use its first word, `quick brown` favors `the`. With the paper's
[midpoint interpretation](forcing.md#four-words) its position is 1.5, **equally
far from both**. Appending `jumped` leaves those distances unchanged. Comparing
the pair to `the` and the pair `fox jumped` gives distances 1.5 and 2, so it
favors `the`.

These answers require only word positions. Removing any weight leaves the word
counts unchanged. To investigate what we can safely leave out of a model we also
need an observable that depends on the weights.

## Comparing effects on the model's probabilities

The rest of this experiment uses a separate definition of Similarity. It asks
which groups affect one another's probabilities when we remove words.
[Changing a single Pythia weight](weights.md) preserved every one of 375 such
judgments on a five-word text and its subsequences while changing a next-token
choice. Another edit preserved every tested next-token choice within the five
words while changing a phrase judgment.

We found two endings of this sequence where **the only answer that changes is
the one about `quick brown`**. The two cases agree on every individual
comparison, even the full Ordering of differences. Both sets of answers admit
exact drawings under the axioms of
[Space From Reason Alone](../../../../../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem).

| Text given to SmolLM2-135M       | `quick` favors | `brown` favors | `quick brown` favors |
| -------------------------------- | -------------- | -------------- | -------------------- |
| the quick brown fox              | the            | the            | the                  |
| the quick brown fox jumped       | fox            | the            | fox                  |
| the quick brown fox **squirrel** | fox            | the            | **the**              |
| the quick brown fox **obscured** | fox            | the            | **fox**              |

Here “only” refers to the last two rows and **45 questions** defined below. We
compare positions in the two texts, withholding the last word's identity. We
found these examples by searching the vocabulary. Each row uses the same
weights. Nothing is sampled.

## What is the model actually comparing?

We chose one observable meaning of “go together.” Remove `quick brown` from a
sentence and measure how the model's log probability of the text changes. Repeat
with `the` already removed. The difference tells us how much the effect of
`quick brown` depends on the presence of `the`. Then do the same for `fox`.

More precisely, let $L(A)$ be the log probability of the sequence left after
deleting the word positions in $A$. All remaining words stay in their original
order. For two disjoint sets of positions let

$$
H(A,B)=L(\varnothing)-L(A)-L(B)+L(A\cup B).
$$

We take the larger interaction to mean greater Similarity. Each of the four
terms comes from a real model evaluation. $H$ is symmetric, but changing the
order of the input words can change every term.

The model gives us probabilities. **We** interpret these interactions as
Similarity answers and test whether pairs of word occurrences act like the
paper's Collections. This experiment cannot identify what a transformer computes
internally. An [alternative based on predicting only the later span](gain.md)
gives different answers and makes some of the inferences automatic.

### What does the last word change?

Write $T,Q,B,F$ for the first four words. In `the quick brown fox`, the
interaction of `quick brown` with `the` is 9.618 nats and with `fox` it is
9.418. Subtract the two expressions for $H$. The probabilities of the original
sentence and of `the fox` cancel. What remains is

$$
D=\log\frac{P(TQB)P(F)}{P(QBF)P(T)}\approx +0.199456.
$$

The [other measure](gain.md) gives this **same difference** between its
unnormalized gains whenever the three spans, in order, make up the whole text.
Its two gains each subtract $\log P(QB)$, which cancels. The measures can
disagree for an individual word in the middle.

Now append a word $W$. The earlier predictions stay fixed. The new advantage for
`the` is exactly

$$
D+\log\frac{P(W\mid F)P(W\mid TQB)}{P(W\mid QBF)P(W\mid T)}.
$$

For `jumped`, the new term is about $-1.316621$ nats. The two interactions are
now 11.941 and 13.058, so `fox` wins. The last word changes how well each
shortened prefix predicts the observed text.

Here $P$ follows the original tokens, including spaces before noninitial words.
If we [retokenize after deletion](reproduce.md#search-the-endings), some answers
change.

## Which questions stay the same?

Write $T,Q,B,F,W$ for the five positions, with $W$ occupied by `squirrel` or
`obscured`. Compare disjoint participants. Each can be one word or two adjacent
words, and the two alternatives must have the same size. Swapping the
alternatives counts as the same question.

| Anchor           | Alternatives       | Questions | Same answer |
| ---------------- | ------------------ | --------: | ----------: |
| One word         | Two other words    |        30 |          30 |
| An adjacent pair | Two other words    |        12 |          11 |
| One word         | Two adjacent pairs |         3 |           3 |

For `squirrel`, the pair's advantage for `the` over `fox` is $+1.180$ nats. For
`obscured` it is $-4.696$. The two members disagree in both sentences. So
[Agreement](../../../../../../space/space_from_reason_alone.md#29-agreement)
leaves the question open. Do the other answers settle it?

If we also ask about [one word in the absence of the other](contexts.md), two
individual answers settle each example. If we restrict ourselves to the original
45 questions, the other 44 leave it open.

### An exact proof

Here are squared distances that reproduce all the measured answers. They are a
mathematical construction. They are independent of the numerical sizes of the
model's log probabilities.

| $QB$ | $TB$ | $BF$ | $QF$ |                $TQ$ | $TF$ | $FW$ | $BW$ | $TW$ | $QW$ |
| ---: | ---: | ---: | ---: | ------------------: | ---: | ---: | ---: | ---: | ---: |
|  100 |  102 |  104 |  106 | **107, 108 or 109** |  110 |  112 |  114 |  116 |  121 |

All three rows we can make this way are
[realizable in Euclidean space](forcing.md#why-a-failed-matching-proves-something).
The smallest entry is $100>4(121-100)$. The entire order stays fixed. For the
midpoint of `quick` and `brown`, the choice reduces to comparing two sums.

- The sum for `the` is $TQ+TB$, giving **209, 210 or 211**.
- The sum for `fox` is $QF+BF$, always **210**.

The smaller sum wins. With 107 we reproduce all 45 answers for `squirrel`. With
109 we reproduce all 45 for `obscured`. With 108 we get a tie on just this
question. [The verifier](endings.py) checks every answer using integers.

In the language of
[Inference from Similarity](../../../../../inference.md#discovering-a-particular-answer),
the answer is **Necessary within this family**. Even giving nine of the ten
exact distances in these drawings leaves it open. A predictor given the final
word's identity or the numerical model scores has extra information.

### If we allow nonadjacent pairs

On Pythia-70M the endings `lady` and `gentleman` give the same phenomenon even
when we allow **any** two positions to form a pair. We get 30 individual
questions, 30 questions from a pair to two words and 15 from a word to two
pairs. The only change among all **75** is again `quick brown` choosing between
`the` and `fox`.

In the same column order as above, the squared distances are
$200,208,216,202,(209\text{ or }210\text{ or }211),212,234,226,214,204$. Only
the fifth entry moves. The corresponding measured advantages are $+0.402$ and
$-0.395$ nats. These are rare endings. The result shows what is possible, and
gives no estimate of frequency in ordinary language.

## When inference works and when it breaks

For `the quick brown fox helped` and `the quick brown fox made` the full
individual Ordering is again identical. Now **both members favor `the`** in both
sentences. Agreement requires the pair to favor `the`. It does so with `helped`
and favors `fox` with `made`. This directly rules out our proposed
interpretation for the second sentence.

There is also a positive result. Even if the members **disagree**, other
individual comparisons sometimes force the answer. We have an
[exact test and proof](forcing.md) for disjoint balanced groups with equal-sized
alternatives. It tells us when the answer follows, and produces three drawings
when it does not. If we can choose the premises,
[five individual answers suffice and four cannot](counts.md) for a choice
between three pairs.

[How well does this predict the model?](trial.md) We supplied only individual
comparisons from the first measurements, then tested the inferences with
separate model evaluations on sentences from both papers. The logical test is
exact under its assumptions. Some model measurements violate them. This prevents
a guarantee that these inferences could replace weights without changing model
behavior.

## Try it without the models

From the repository root, the first command shows a deduction, the second an
open question and the third a contradiction. The last verifies the examples and
both sets of drawings.

```sh
python3 -m ai.inference.experiments.behavior.failed.sequences.explain "the quick brown fox" "quick brown" the fox
python3 -m ai.inference.experiments.behavior.failed.sequences.explain "the quick brown fox jumped" "quick brown" the fox
python3 -m ai.inference.experiments.behavior.failed.sequences.explain "the quick brown fox made" "quick brown" the fox
python3 -m ai.inference.experiments.behavior.failed.sequences.endings
```

[Reproduce the model measurements, vocabulary search and controls](reproduce.md)
