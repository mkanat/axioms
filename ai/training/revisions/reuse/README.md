# Which later uses should change?

An earlier revision writes `census` where the old text had `Census`. Later, the
old article mentions both the US Census Bureau and an earlier United States
Census. The second use shares six positions with the example. The bureau shares
none. Changing just the second recovers both of the editor's local choices.
[See the actual columns and a counterexample.](worked.md)

We tried the operations in [Similarity from Symbols](../../../symbols.md) on
[two releases of English Wikipedia](../../corpus/revisions/README.md). The
writer sees an old introduction, its replacement, then each remaining old
paragraph. It can copy, change one occurrence or change several at once,
including replacing a word with a longer Collection. The writer gets no opening
words from the new paragraph, no indication that it survived the revision, and
no list of places that should change.

## Try it

```sh
python3 -m ai.training.revisions.reuse \
  --pair 'The road to Northbridge crosses the river.' \
         'The road to North Bridge crosses the river.' \
  'The road to Northbridge crosses the valley.' \
  'Another route leads to Northbridge.'
```

This miniature example requires no download. Eight columns, including the
boundaries, support writing `North Bridge` in the first sentence. Only `to` is
in place in the second, so it keeps `Northbridge`. Add another `--pair` to
provide more history. Compare `--rule all`, `--rule repeated` or `--rule again`.
The [writer](writer.py) records the witnesses and the [decision rules](rules.py)
determine which intervals to rewrite.

## What we took from the paper

- **Mass** identifies repeated words, Collections, and positions in the letters
  of two forms. Two unchanged words on either side can identify a changing
  interval. We call the old contents X and the new contents Y.
- **Mobility** gives a question for each later occurrence. Which positions
  relative to its two edges have already been observed around Y? Around X? We
  store up to six positions in each direction using the paper's
  [combination of matrices](../../../symbols.md#4-combining-the-matrices).
- **Meaning** places a limit on transfer. Replacing X by Y in one paragraph can
  correct the spelling, change a fact or refer to something else. Even repeated
  agreement on where a new description fits can attach it to the wrong person.

The [design](plan.md) records the experimental choices, including development
decisions and controls. [Joint changes](joint.md) and
[repeated expressions](templates.md) are two supplementary checks motivated by
development errors. See [reproduction and table guide](reproduce.md) for
commands and raw count definitions.
