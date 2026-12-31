# Can a question place a new answer?

Start with a question, the paragraph it asks about and a third row containing an
answer. [Similarity from Symbols](../../../symbols.md#alignment-of-collections)
gives us several ways to align these rows without a dictionary. If the answer
row reappears intact in the paragraph, treat the **whole Collection** as one
position. Collapse that occurrence and use it as zero. Where are the words
shared by the paragraph and question, relative to that zero? Repeated
observations can give evidence about where **another** answer, of a different
width, could go.

This plan precedes internal development scoring. The origin, form, scope and
counting choices below are ours. No grammatical category, list of question
words, annotated answer location or list of topics enters a decision. Use only
the [shared training rows](../schema.md) and the single supplied prompt.

## Example

```text
                 0       +1          +2  +3  +4
passage      ... Rulia   built       Blue Ark .
question         Who     built       Blue Ark ?
answer           Rulia
```

With `Rulia` at **zero**, `built` is at **+1**, `Blue` at **+2** and `Ark` at
**+3**. The aligned positions are

| Mass  | From question Start | From question End | From collapsed answer |
| ----- | ------------------: | ----------------: | --------------------: |
| built |                   2 |                −4 |                    +1 |
| Blue  |                   3 |                −3 |                    +2 |
| Ark   |                   4 |                −2 |                    +3 |

These same three positions would work with `Who wrote Cold Lake ?` and
`Ari Fox wrote Cold Lake .`. These observations still allow `Fox` as a reply by
itself. That is one reason to also inspect the Masses inside and around possible
answer Collections.

## Alignment

- Keep every training occurrence of the exact, case-sensitive, tokenized answer
  row. Use all occurrences if ambiguous and none if the answer does not occur
  intact. A repeated question or paragraph is another example. Keep a record of
  these rates. For comparing question and passage words, fold case.
- Group demonstrations by the first zero, one or two folded words in their
  questions, as Collections aligned on Start. A new prompt consults the widest
  of these groups with at least 128 demonstrations. The empty prefix is always
  available. The count is of input questions, including ones without an exact
  occurrence.
- For every aligned answer occupying `[i,j)` and every pair of equal folded
  Masses at question position `q` and passage position `p`, count the signed
  displacement `d = p − i` on the left or `d = p − j + 1` on the right. Use
  displacements of magnitude 1 through 16. An occurrence inside the answer
  itself does not support a neighboring position. Count the column with `q + 1`
  as the question's position relative to Start. Separately count it with
  `q − len(question)` relative to End. Count once per matching pair and
  alignment. The word common to those two rows need not be common to different
  demonstrations.
- Try **every contiguous Collection** of one through twelve positions in the
  supplied paragraph as the reply, without any hint of whether the question is
  answerable, the intended length, or where in the paragraph to look. A shared
  word at `(q,p)` supplies a vote of size equal to the sum of the two observed
  column counts at its `d`. Each distinct **question position** supplies just
  its strongest such vote over repeated occurrences in the paragraph. Sum them
  to get `signed` support. Ties in scores go to the shortest Collection, then
  the earliest. Return one of the proposed strings in its original case. Do not
  return an answer on a zero score.

## Mass of the placed Collection

Describe a Collection by the appearance of its constituent Masses. For each
token keep the initial uppercase or lowercase distinction, the width of a fully
decimal token capped at six, or one other category. These observations of form
are related to the [earlier study with titles](../../relations/README.md). The
form of the Collection is the ordered row of those descriptions, of the same
width as the proposed reply.

Count how often that form occupies the answer position in the selected
demonstrations. Also count the same form with the immediately preceding and
following forms fixed. Include passage Start and End at these edges. Use the
more specific count whenever it reaches four and the interior count otherwise.
If neither reaches four the form gives no support. Compare to the **exposure**
of exactly the form used, counting every matching interval in all training
passages, one passage per demonstrated question. Exposure uses the same width as
the proposed reply.

The primary `combined` comparison asks how many pairs of observations give both
the signed vote and the proposed form, per available position for that form.
Rank by the product of signed support and the chosen form count divided by
exposure, with exact integer comparison. One demonstration can give both
observations or neither. This ratio is for comparing placements. It does not
estimate the chance that a reply is true. If no placement has both kinds of
evidence use signed support alone. If signed support is absent, compare the form
ratios alone. Return no answer when both are absent.

We will also keep the distinct runner-up and further alternatives from the same
comparison, in case a second alignment can resolve a disagreement. Use all
positive candidates from the first comparison with any support and take only the
best occurrence of each answer.

## Controls

- Compare `combined` with `signed`, form ratio alone, and using the form count
  without dividing by exposure. Compare requiring the flanks with considering
  the interior alone. Also keep the first passage word and the most frequently
  demonstrated complete answer present in this passage, folding case. If
  unavailable the latter abstains.
- Take a single strongest question position. Count relative to question Start
  alone or End alone. Drop the question positions and retain only the signed
  distance in the passage. Reflect the sign of `d`. Pool the two signs at each
  absolute distance. Erase all distances, retaining the same opportunities
  within 16. For each, keep the form comparison identical. Also reflect, pool
  and erase on the raw counts alone.
- Ignore the question opening by using the root group for both comparisons.
  Shuffle questions relative to answers within an identical paragraph by sorting
  training examples by question and answer spelling and moving each question to
  the preceding example with wraparound. A single example is unchanged.
  Recompute both kinds of evidence and report the fraction of changed questions.
  No supplied question changes for this control.
- Compare restricting the combined writer to a single word. Include the distinct
  runner-up as one further comparison. Count successes of remaining silent on
  every question separately.
- A separate optional API accepts additional pairs `(q,p)` as aligned by a
  different inquiry study. This is off for every comparison here. It cannot
  change any counts in training. Verify that a redundant position is inert.

## Measures and limits

For all methods, seal the issued answers before looking at references. Use the
[shared comparison](../schema.md). The primary endpoint is exact case-folded
tokens through End on **all questions with a recorded answer**, counting
abstentions as misses. Retain case sensitivity and success on earlier positions
separately. Compare each rival on the same questions. Include paired gains and
losses, unknown answer wording, answer width, reuse of question openings, ties,
and a breakdown by article and repeated paragraph. Show denominators where any
answer is out of reach because of width or tokenization. Use controls on the
very same prompts to separate increased answering from better placement.

The writer is trying to complete the answer row from the supplied paragraph. The
unsupported questions are especially useful for testing **inappropriate
answers**. Show coverage separately for these and count the cost when silence
would have been right. There is no negative training example in this experiment.
Equal positions provide no guarantee of equal facts. Later labels and references
cannot decide what to write.

Use synthetic cases and an independent calculation of the placements and counts.
Keep any changes motivated by the development comparison in a separate
follow-up. No access to the arithmetic reserve or final until released.
