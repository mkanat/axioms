# Watching a continuation take shape

## A constructed example

Run this demonstration without the downloaded corpus.

```bash
python3 -m ai.training.revisions.continuation.live --demo twice --limit 36 --trace
```

Three paired observations describe a river near Oak Hill, West Field and
Kingston in otherwise identical language. On each of the three pages an added
`now` precedes `flows east and`. The changed text also adds `upper` before
`valley`. Here is the question and what the two writers actually return. A bar
separates the opening from the generated words.

```text
 Old     the river crosses the valley near pine ridge .
 Base    the river now | flows east and crosses the upper valley near oak hill .
 Marked  the river now | flows east and crosses the upper valley near pine ridge .
```

Both first write six words, `flows east and crosses the upper`. The difference
comes on the **next** decision, where the latest visible Mass is now one the
writer supplied itself. The first four old positions have found partners. The
new `upper` has no match in this old paragraph. All three training pages agree
on continuing with consecutive old positions starting at the fifth position,
`valley`. Counting these positions before reading them back in this particular
question preserves Pine Ridge. With literal replies Oak Hill wins a three-way
tie by occurring first.

This example was designed to need two decisions. The measured
[free continuations](README.md) test how often a second vote actually helped.

The [arbitrary-prompt command](reproduce.md#ask-another-question) offers a
useful warning. Given the earlier road through a valley near Pine Ridge and a
revision starting `the road crosses the upper`, the full training archive could
not supply even one paired observation with that gap and both nearest Masses.
Both writers continued with information about the Rhine and German cities, then
switched back to Pine Ridge. A familiar ending on another page can produce
plausible language while losing the subject completely.
