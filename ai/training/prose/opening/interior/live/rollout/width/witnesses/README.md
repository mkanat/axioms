# A vote can lose on all six positions and agree on the next one

[Two sets of leading offers](../../../../mutual/columns/README.md) agree through
k positions. They disagree at k+1. Could a literal offer farther down the list
still supply the next position of the selected alignment G? We can answer using
only the prompt and training observations.

## A live example

Run from the repository root with Python 3.14 and C++20.

```bash
a=ai/training/prose/opening/interior/live/rollout/width/witnesses
p=ai/training/prose/opening/interior/live/example
m=ai.training.prose.opening.interior.live.rollout.width.witnesses
python3 -m "$m.live" --training "$a/branches.txt" --training "$p/aster.txt" --training "$p/birch.txt" --training "$p/cedar.txt" --trace 'Jade went with west north south east came to shore'
```

The [first training file](branches.txt) gives `jade watched a bright white gull`
twice after `came to shore`, and `jade waited for the last boat` twice. The
remaining observations all have different six-position replies after that
ending. On the alignment side [Birch](../../../example/birch.txt) offers
`jade saw the green glass wall` when the visible opening returns where its own
name did.

Both literal leaders agree with the alignment on `jade`. Neither next word
agrees with `saw`. Asking again after `jade` gives equal support to `watched`,
`waited` and `saw`. The opening column vote falls back to the literal column
vote here and selects the earliest, `watched`.

Look at **all** six sites supporting `jade`. Two support `saw`. One belongs to
Birch's own article. The other belongs to the first file and offers
`jade saw another tall brown wall`, with only one vote. This gives an outside
source for just the one more position we asked about.

| Decision at position two             | Generated words through End        |
| ------------------------------------ | ---------------------------------- |
| Ask the opening column vote          | jade watched a bright white gull . |
| Keep one more position of G          | jade saw another tall brown wall . |
| Keep it only with an outside witness | jade saw another tall brown wall . |

Each method resumes [Pair](../../README.md) from its own written text. Even when
it chose `saw`, it then took the brown wall from a different paragraph. The
witness for `saw` also comes from the same document as both literal leaders.
Outside means outside the retained **alignment** articles.

## Why the distinction matters

Each of these extra agreements on a real position preserves the entire original
literal width W. It extends to W+k+1 under the
[same position bound](../../../../../../paths/argument.md). At any positive
partial k, **every outside site furnishing k+1 must support a lower-ranked
reply**. An outside literal leader matching that far would have survived every
earlier prefix comparison with the selected G. Then k would have been longer.

Test one change. Take the initial agreed prefix. Stay with G at k+1 if at least
one outside literal site also supplies this next word or End. Otherwise ask the
opening by column. Resume by writing the agreed prefix where possible, or six.
Compare the exact run through k+2 or earlier End with always asking the opening
by column at k+1. Use the same positions and opportunities in the
[single intervention](../../exit/README.md).

See [the conditional plan](plan.md) and [reproduction details](reproduce.md).
