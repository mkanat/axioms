# What can a writer see?

Consider these invented English rows.

```text
Passage   Orna won the river race. Gold went to Mira at the lake.
Question  Who won the river race?
Answer    Orna
```

In the [paper](../../symbols.md#the-geometry-of-a-sentence) each Mass occupies a
position in a row. We have made the answer a separate row, which can end before
the period in the passage. Where the answer occurs in the passage is itself a
question about positions. A word can occur many times. Replacing `river` with
`lake` could call for a different answer, or no answer at all.

## Inputs and exclusions

[Preparation](../corpus/inquiries/README.md) gives 68,760 demonstrations from
the public training file with all three rows. These are human questions paired
with human answers. This is extra evidence compared with learning from prose
alone. The demonstrations do not mark which passage positions to choose. Even an
answer covering a fragment of a word is supplied in its original spelling. A
writer must discover how to use the demonstrations. A method can ignore one or
more rows. Such comparisons are specified in the individual plans.

At a fresh question, supply only **one paragraph and one question**. Include no
title, article number, other question, position of a possible answer,
answerability flag, or tempting wrong answer. The same writer must handle
prompts with a recorded answer and prompts marked unsupported. Never use the
order of the questions as evidence. The plans identify separate experiments that
supply additional demonstrations or part of a requested row.

Use no outside collections of English in the common procedures. A fixed
comparison against an earlier corpus, when identified, has a different exposure
to the subjects in these questions. No dictionary, syntactic annotation, fitted
model or human check enters a common prediction.

## Public interfaces

Use Python 3.12 or later. The [data module](data.py) exposes these types and
iterators.

```python
from ai.training.inquiries.data import ROOT, Prompt, Example, Words
from ai.training.inquiries.data import tokenize, fold, training, requests

# Words = tuple[str, ...]
# Prompt(passage: Words, question: Words)
# Example(prompt: Prompt, answer: Words)
# training() yields Example
# requests("dev") yields Prompt
```

`tokenize` takes every run of word characters and each other non-whitespace
character individually. In Python the expression is `r"\w+|[^\w\s]"`. Keep
punctuation, original case and repeated tokens. `fold` applies case folding
within each position, preserving the token count. Start lies at −1 and End at
`len(words)` in each row. Neither marker occupies a token in an array. The
shared [writer interface](issue.py) takes a function of one prompt.

```python
from ai.training.inquiries.issue import publish

def predict(q: Prompt) -> dict[str, Words]:
    return {"first": q.passage[:1], "silent": ()}

folder = ROOT / "demo" / "dev"
publish(folder, "dev", predict)
```

Issue exactly one complete answer per method per prompt, without a menu or
length hint. Supply a tuple of consecutive output positions. An empty tuple
means abstention. Every nonempty tuple ends immediately after its last Mass. The
common format is for completed answers. Studies of incomplete prefixes record
stopping reasons separately. Keep a stable set of method names matching
`[A-Za-z0-9_][A-Za-z0-9_.-]*`. Use a separate directory per study and split.

Each `folder/<method>.jsonl` has one JSON array of strings per line. A
`written.sha256` binds the ordered request projection and demonstration
projection to all issued ledgers. For a native program producing the identical
format, `issue.seal(folder, split, names)` supplies the same record. Keep
supplementary evidence in separate files. Do not score a method that skipped
questions, changed decisions between identical prompts, or changed its ledger
after seeing the scores.

- `dev` is internal development. The plans distinguish choices based on this set
  from the ones made before the first trial. Test the procedures on these
  articles first.
- `reserve` is a fresh set from the same public training file. Each article
  belongs to one set.
- `final` uses the separate public development file. The project's official test
  set is unavailable here. Our results are measurements under this protocol with
  its own training subset and scoring rules.

For both later sets, publish requests first. Seal the ordinary writers'
decisions before exposing the reference files. Restrictions on additional
evidence and paired questions are described in each separate plan. Code, studies
and selection criteria are recorded before release. Any subsequent change needs
a separate record with its timing.

## What counts as a successful completion?

After issuance use the [scorer](score.py). `truth(split)` yields `Gold` records
in request order with all accepted spellings, plausible wrong spellings and
source addresses. A zero-based `starts` entry is the token start of the labeled
interval, or `None` if the reference does not align to tokens. The raw character
intervals and exact words are kept even for these cases. No reference position
is needed for ordinary scoring.

```python
from ai.training.inquiries.score import evaluate

evaluate(folder, "dev", (("first", "silent"),))
```

Every group in `outcomes.tsv` reports counts. To avoid ambiguity, divide by the
following denominators.

- **Exact wording.** `exact` requires the complete token sequence of any one
  supplied answer including case, punctuation and End. Divide by `available`,
  including every abstention on an answerable question. The `folded` column
  ignores case only. Whitespace is unscored. No article, punctuation mark or
  other Mass is removed. Accepted alternatives count once even if an interval
  occurs multiple times. An answer occupying only part of a token can be
  difficult or impossible for an extractor of whole Masses.
- **First positions.** `first` requires the first token of any answer, divided
  by `available`. `first_two` and `first_three` require that many real tokens in
  order from one answer. Their eligible totals are `multi_possible` and
  `three_possible`. `through_prefix` is the total number of consecutive real
  tokens matched from the start up to the first mismatch or either End, taking
  the longest match to one recorded variant per question. `too_short_prefix` and
  `too_long_prefix` require failure on the full answer. With several references,
  a candidate can be a proper prefix of one and have another as its own proper
  prefix.
- **Eligibility and silence.** `answered_available` counts nonempty replies to
  answerable questions, regardless of wording. `silent_unavailable` counts
  correct abstentions on questions with no recorded answer. `answerability` is
  their sum. The columns `issued` and `words` give the number of nonempty
  replies and total written tokens. `in_passage` and `in_question` count
  nonempty replies present verbatim in that row. `plausible` counts exact
  agreements with the distractors, which the writer never receives.
- **Both decisions.** `through = exact + silent_unavailable` on all `n`
  requests. `folded_through` allows case folding. Neither score can be
  interpreted without the two component counts. A writer can abstain often,
  especially on a set with many unsupported prompts. A correct first word can
  still lead to the wrong concept. Exact matching can penalize a legitimate
  phrasing the annotators never supplied.

In `pairs.tsv`, gains and losses compare the first named method with the second
on each identical question. Keep the count `changed` and the number both
attempted. For each measurement count articles with more gains, more losses or a
tie, and retain the minimum and maximum net change per article. `articles.tsv`
gives the underlying figures. `scored.sha256` binds these tables to the issue
and reference files.

Keep all questions, including any duplicates. Also split by recorded
answerability and whether any answer aligns to complete tokens in the passage.
Repeat on the first question per source paragraph (`first_passage`) and on the
first occurrence of each case-folded question across the split
(`first_question`). “First” here follows the preassigned digest order. These are
dependent checks on the same sample. Within a paragraph, prompts often share
words or the same answer.
