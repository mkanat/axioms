# Two independent checks

We added these checks after [freezing the experiments](before.sha256), while the
test scan was underway. We froze [their code and instructions](checks.sha256)
before opening test references or scoring any test outcome. They have no effect
on the predictions or the [planned comparisons](plan.md).

## Did a new combination occur anywhere?

For every successful new join reported by [the continuation check](revisit.py),
[read the actual donor paragraph](verify.py) at the recorded site. Verify that
the proposed Collection and the next word occur together there. Independently
look up the complete visible suffix D plus Y and the following word in every
training shard via the [posting tables](../completion/index.py). Confirm that D
followed by Y occurs, and that adding the final token gives zero witnesses. This
tests the original claim even when only the final nine tokens were used in
scoring.

Reconstruct the first 64 such cases where a word of XY occurs at most 4,096
times in training. For each, enumerate the full occurrences of XY and of D
followed by Y, remove the original donor pages, recover the fresh page sample
and replay its votes in Python. The code verifies the decisions for the full
fresh pools of each origin.

## What extent would a reader choose?

The text may support a reasonable reading different from the editor's choice.
Ask two fresh AI readers for a separate descriptive check. Their judgments are
from the same model family. They can share biases and could already know the
text. The agreement of two readers gives limited evidence about a particular
interpretation. No reading enters the experiment as training data.

Use [200 windows](readers.py) from distinct test pages, all passing the clear
criterion. Rank by SHA-256 of `reading/{row}/{anchor}`.

- Take the first 80 references, skipping repeated pages.
- Continue through the ranking where Capital and SharedCase give different
  answers. Take 24 where only Capital agrees with the editor, 24 where only
  SharedCase agrees, and 24 where neither does. These deliberately balanced
  examples cannot estimate how often the rules help overall.
- Take 24 pairs of identical multiword spellings from the
  [transfer check](paired.py), in rank order of the linked side. Both pages must
  be new. The unlabelled side has a copied hypothetical extent.

Show each reader all 200 windows in a separately randomized order with opaque
IDs. Preserve the case and punctuation of up to 12 tokens on each side of the
anchor. Reveal no rule, prediction, reference answer, source ID, group, title or
other judgment. Readers can use scripts to handle the files and check the
response format. Ask for their own readings in the following terms.

> Read each window in ordinary English. Decide which consecutive words,
> including the word at [0], together refer to the person, place, thing, work,
> event or concept being discussed there. Choose the natural complete expression
> in context. Include connecting words that belong inside it. Leave out
> surrounding descriptions or articles unless integral to the expression. If the
> word stands alone, choose zero on both sides. If several readings seem
> reasonable or the context is insufficient, give your best choice and mark it
> uncertain. Count every numbered token, including punctuation. Return the ID,
> number before the anchor, number after it, and 0 for clear or 1 for uncertain.

Check both exact boundaries, count how often the readers agree with each other
and with each supplied extent, and show agreement when both readers are
confident. For the matched pairs, count how often both readers choose the
recorded spelling on both pages. Preserve the original judgments, even in
disagreements.
