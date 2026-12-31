# What the positions let us write

These examples were chosen while inspecting development pages. None supplies
evidence to a different page in the main experiment.

## Same word on the same page, two different answers

In
[Cheyenne County, Nebraska](https://en.wikipedia.org/w/index.php?oldid=1348358300)
the introduction changed `Census` to `census`. Here are the earlier and later
uses, aligned on the changing word. The intervening year is in the third
position to its left.

| Passage          | −6       | −5 | −4        | −3   | −2     | −1     | Origin | +1     |
| ---------------- | -------- | -- | --------- | ---- | ------ | ------ | ------ | ------ |
| Old introduction | As       | of | the       | 2020 | United | States | Census | ,      |
| New introduction | As       | of | the       | 2020 | United | States | census | ,      |
| Later old use    | Colorado | .  | According | to   | the    | US     | Census | Bureau |
| Another old use  | As       | of | the       | 2000 | United | States | Census | ,      |

The first later use shares **zero** of twelve signed positions. Still, if we
forget their positions, three of its neighbors occur near the earlier word. The
second shares **six** positions, the five words before the origin other than the
year, and the comma. The characters agree after folding case and X disappeared
from the new introduction. Signed leaves the bureau's name alone and lowercases
the second use. Both local choices occur in the later release.

In this example the new introduction contains one Y and no X. The difference in
support for Y and X is therefore 0 at the first site and 6 at the second. More
generally any occurrence of either form in the visible new version can supply
positions. The two-use comparison does not require a character match or a
minimum count of four.

## A newly placed Collection permits a second change

On [N58A](https://en.wikipedia.org/w/index.php?oldid=1292749007) a printed form
appears in the old release as one token and in the new release as two, with one
letter gone. The change looks like an extraction difference. Here is the effect
of using it twice in a later paragraph.

| Step        | Tokenized fragment      |
| ----------- | ----------------------- |
| Old         | `Nav1 . 8 and Nav1 . 9` |
| First pass  | `Nav1 . 8 and Na 1 . 9` |
| Second pass | `Na 1 . 8 and Na 1 . 9` |

The two old occurrences initially satisfy two and six columns of the new form's
position sets. Only the second meets the threshold of four. Its new width
changes the positions to the right of the first. Now five positions agree there,
`+1 .`, `+2 8`, `+4 Na`, `+5 1` and `+6 .`. The second application recovers the
whole paragraph and another on this same page. This one page accounts for all
the extra development matches from the second pass in the unfiltered task.

## Two earlier changes with very different consequences

In the comparison that reveals earlier **matched** paragraphs one at a time, the
writer can see that the earlier uses have all changed. If two instances of X
went to Y, those were all uses of X, those account for all the new uses of Y,
and neither form appeared on the other side, the Repeated rule extends it.

- [Princess Nadejda Petrovna of Russia](https://en.wikipedia.org/w/index.php?oldid=1345689921).
  The first two matched paragraphs change `Nadezhda` to `Nadejda`. The third old
  paragraph mentions her divorce. Only two signed positions agree. Repeating the
  change here recovers the whole new paragraph.
- [Exploration of North America](https://en.wikipedia.org/w/index.php?oldid=1352570294).
  Two early paragraphs change `Italian` to `Genoese` when describing Columbus
  and Caboto. A later paragraph describes Verrazzano. No signed positions agree.
  Repeating the change loses an otherwise exact paragraph. The same description
  was attached to a third person. Agreement about the first two people gave no
  independent reason to replace it in this use.

A [separate comparison](joint.md) asks what happens when another earlier change
recurs at exactly the same displacement.

## Source

English Wikipedia contributors to the linked pages, via the
[2023 release](../../corpus/articles/README.md) and
[2026 release](../../corpus/links/README.md). The article links identify the new
revision in each comparison. We selected fragments, tokenized, aligned and in
some cases substituted the observed words. Adapted text is available under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
