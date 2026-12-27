# Can we reuse the deduction when the wording changes?

If the Entities are concepts, then changing the wording while keeping the anchor
and alternatives fixed is a useful test. Can we omit the target judgment in both
versions of the prompt?

## Test fixed after the first experiment

The first [experiment](README.md) used 15 concepts. We chose another 15 before
querying them, in [this order](words.py).

```text
horse mouse bear bread rice cheese boat ship plane shirt hat coat rain snow wind
```

The second prompt is

```text
Is cat more similar to dog or to human? Give only the chosen word. If the two are equally similar, say equal.
```

Use the same three models, suffixes, chat settings and candidate scoring in
[all four combinations](ask.py) of tokens and wording. Ask all 1,365 questions
in both presentation orders per combination.

For each set of concepts, predict the answer at A from B and C in the original
wording alone. Require each premise to survive the swap. Predict only if the
General Rules of Favor and Equality permit exactly one answer. Freeze the set of
predictions before scoring any targets. Count matches to both displays in the
original wording, both in the second wording, and all four together. Keep
unstable targets in the denominator. Also report the narrower test where the two
premises themselves agree in all four presentations.

Compare to two other ways of defining Similarity, Euclidean distance and cosine
similarity in the input token table. Score the same questions. These measures
use static weights while the deductions use two observed judgments. Report the
subset with a strict prediction separately since the rules can predict `equal`.
Count exact ties for the largest candidate logit as abstentions.

Results will be descriptive. The questions share tokens, triples and premises,
and this second wording only tests one paraphrase.
