# Which earlier words help predict later words?

Consider `the quick brown fox`. One way to make the proposed Similarity question
precise is to ask which has more effect on the model's predictions.

- How much does seeing `the` help predict `quick`?
- How much does seeing `quick` help predict `fox` when `brown` intervenes?

For `quick brown` as one participant, ask how much `the` helps predict those two
words, and how much they together help predict `fox`. Read the words in the
order they actually occur, whichever one is asking the question.

## The fox example

We measured the change in log probability, in nats, on four pretrained models.
On SmolLM2-135M we get the following totals. A larger number means a stronger
connection.

| Participant   | With `the` | With `fox` | Favors |
| ------------- | ---------: | ---------: | ------ |
| `quick`       |      3.951 |      2.868 | the    |
| `brown`       |      5.921 |      6.804 | fox    |
| `quick brown` |      9.872 |      9.672 | the    |

The individual words disagree, which is exactly when
[Agreement](../../../../../../space/space_from_reason_alone.md#29-agreement)
leaves a choice. Even
[all the individual answers](forcing.md#even-a-complete-ordering-can-leave-it-open)
leave this case open. Once we learn the pair favors `the`, the pair and `brown`
together force `quick` to favor `the`. Otherwise the pair would have to favor
`fox`.

Here are the original judgments and a test with the two inner words swapped.

| Model                 | `quick` | `brown` | `quick brown` | `brown quick` in the reversed text |
| --------------------- | ------- | ------- | ------------- | ---------------------------------- |
| Pythia-70M            | the     | fox     | fox           | fox                                |
| SmolLM2-135M          | the     | fox     | the           | fox                                |
| SmolLM2-360M-Instruct | fox     | fox     | fox           | fox                                |
| GPT-2                 | the     | fox     | fox           | the                                |

Appending `jumped` leaves every judgment in the original four words unchanged
under this definition. The [whole sentence test](README.md) lets that last word
matter. If instead we ask `brown` to choose between `the quick` and
`fox jumped`, SmolLM2-135M favors the first pair and the other three models
favor the second.

Order matters to the text. The
[Collection](../../../../../../space/space_from_reason_alone.md#26-collections-of-collections)
$(A,B)$ itself is unchanged by exchanging its members. Swapping words in the
sentence changes which occurrences we are measuring.

## What did we measure?

For an earlier span $A$, the intervening words $G$ and a later span $B$, define

$$
g(A,B)=\log P(B\mid S A G)-\log P(B\mid S G).
$$

$S$ is a fixed starting context. By default it is one beginning-of-sequence
token. We omit anything before $A$ except $S$. Thus the second question above
compares predictions of `fox` after `quick brown` and after `brown`. The two
spans are nonempty and disjoint. They keep their original token boundaries and
spaces even when words are removed. The score may be negative.

We compare the average $s(A,B)=g(A,B)/(|A||B|)$ per pair of words. When the two
alternatives have equal length, the normalization cancels. This definition of
Similarity is a hypothesis about predictability. The paper supplies the
inferences to test once we choose a measurement.

### An exact identity

Expand the log probability of $B$ into the sum for its words. For each such
word, add the words of $A$ one at a time, beginning with the nearest. The
intermediate log probabilities cancel. This proves

$$
g(A,B)=\sum_{i\in A,\,j\in B}g(i,j).
$$

In particular, the last row of the first table is the sum of the two above, up
to rounding. Agreement at the anchor follows for **any** causal predictor.
Observing it here tells us about the definition. To test the model independently
we need a measurement that allows the pair to [break the prediction](README.md).

### Other ways of asking

For each permutation of the four words, ask both inner words which end they
favor. The nearer end won 43, 41, 22 and 44 times out of 48 in the model order
above. Starting each sequence with `I saw` instead gave 28, 30, 30 and 24. This
also gives the first word a leading space. With `I saw`, `Yesterday` or
`Once upon a time,`, SmolLM2-135M favored `fox` for both `quick` and
`quick brown`. The starting context matters.

Another possible reading is to **keep the full prefix** and delete one word or
both before predicting `fox`. In SmolLM2-135M the gains for `quick`, `brown` and
both together become 6.070, 7.643 and 9.418. Compare them with the unchanged
`the` column above. Both individuals now favor `fox` but the pair favors `the`.
The two individual deletions count a shared contribution of
$6.070+7.643-9.418=4.295$ nats twice. This interpretation fails Agreement.

Finally we asked the model directly to choose the next token ` fox` or ` dog`.
With no start token, SmolLM2-135M favors dog after `the quick` and after
`the brown`, but fox after `the quick brown`. The logit differences for fox
minus dog are $-0.290,-0.930,+7.283$. This rules out treating the last prefix as
the midpoint of those two shorter prefixes for this question. With a start
token, the first choice switches to fox. This is a different question from how
`quick` relates to `the` and `fox`.

## Three pairs in a model

What if the alternatives themselves are Collections? Consider these six
consecutive words from
[the paper](../../../../../inference.md#knowing-what-we-do-and-dont-know).

| A    | B    | C     | D  | E        | F  |
| ---- | ---- | ----- | -- | -------- | -- |
| what | data | would | be | required | to |

Here are five individual comparisons measured in SmolLM2-360M-Instruct. The
higher gain in each row implies a smaller individual difference.

| Higher         |   Gain | Lower        |   Gain |
| -------------- | -----: | ------------ | -----: |
| what, required |  1.815 | required, to |  0.244 |
| what, to       |  0.201 | what, be     |  0.115 |
| data, required |  1.962 | data, would  |  1.802 |
| data, to       | −0.097 | data, be     | −0.460 |
| would, be      | 10.937 | what, would  |  4.575 |

[Adding those five inequalities](forcing.md#three-pairs) proves that `what data`
must favor **`required to`** if all three pairs are Collections. Yet the average
gains give `would be` **1.508** and `required to` **0.970**. The measured answer
is incompatible with every drawing satisfying just those five judgments. We
found this example by searching the measurements.

### Why the difference inside an alternative matters

For one explicit drawing put the single-word gains $g(i,j)$ off the diagonal of
a symmetric matrix. Put the same number $r$ on each diagonal, larger than the
largest row sum of absolute off-diagonal entries. Then the matrix is positive
definite by $2|ab|\leq a^2+b^2$. We can therefore use it as a Gram matrix of
vectors for the words.

All the individual vectors have equal squared length $r$. By the identity above,
the dot product of two disjoint group means is their average gain. So choosing
between two **individual** alternatives by gain always gives the same answer as
choosing the closer point in this drawing.

A midpoint $(C,D)$ has squared length $(r+g(C,D))/2$. For two pairs $Y=(C,D)$
and $Z=(E,F)$, choosing the nearer midpoint means comparing

$$
s(X,Y)-g(C,D)/4 \qquad\text{and}\qquad s(X,Z)-g(E,F)/4.
$$

In the example, the adjustment for `would be` is $10.937/4$, versus $0.244/4$
for `required to`. That reverses the result. This constructs one compatible
drawing of the individual answers. The five comparisons prove that the reversal
is unavoidable in **every** such drawing.

### How frequently does this happen?

We used all 30 words in
[one sentence of the paper](../../../../../inference.md#knowing-what-we-do-and-dont-know).
For each adjacent pair as anchor, take every two other disjoint words, then
every two other disjoint adjacent pairs. The [test](pairs.py) supplies only the
individual judgments to the [matching procedure](forcing.md). Totals across four
models are below.

| Alternatives | Questions | Forced as Collections | Measured gain disagrees |
| ------------ | --------: | --------------------: | ----------------------: |
| Two words    |    43,848 |                24,052 |                       0 |
| Two pairs    |    35,100 |                 1,772 |                      81 |

For two words, Agreement alone gave 21,710 answers. The drawing explains the
zero errors. For two pairs, 74 of the 81 contradictions came from the
instruction model. If the target is specifically the sum of the individual
gains, omit the two internal terms from the matching test. Then 7,951 of the
35,100 gain judgments follow from individual comparisons. By the identity, every
one must match.

## A short description of every intervening phrase

Fix the two alternatives $L$ and $R$, with $m$ words between them. For any
contiguous phrase $[i,j)$ in the middle, we can read its answer from just the
order of the cuts $i$ and $j$.

Let the middle run from cut $a$ through cut $b$ and write $[t,b)$ for the words
from cut $t$ up to $R$. Give each cut a value

$$
H_t=|R|\,g(L,[a,t))+|L|\log P(R\mid S\,[t,b)).
$$

The gain of an empty phrase is zero. Subtracting gives

$$
H_j-H_i=|R|\,g(L,[i,j))-|L|\,g([i,j),R).
$$

Thus the phrase favors $L$ if the second cut is higher, $R$ if it is lower and
gives a tie if equal. Every pair of cuts is a real phrase question. We can
[sort the cuts using only judgments](order.py). Retaining adjacent links in the
sorted order takes exactly $m$ answers. With fewer, the graph of $m+1$ cuts
would be disconnected and we could shift one component without changing any
retained answer. This is minimal given the order model alone. Arbitrary phrase
lengths here use the gain identity. A balanced Collection with equal leaf
weights has power-of-two size.

Take `One of` and `find out.` as the alternatives in the 30-word sentence. There
are 26 words in the middle. Sorting asked 93, 93, 90 and 93 questions
respectively. The [saved orders](orders.json) retain 26 answers per model. We
checked all 351 intervening phrases per model directly. Every answer matched.
These counts measure questions and stored judgments. Extracting the log
probabilities still uses the original weights.

[Reproduce these experiments](reproduce.md)
