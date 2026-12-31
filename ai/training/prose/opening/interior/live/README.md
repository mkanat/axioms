# Continue a paragraph by resolving competing offers

Try the [interior comparison](../README.md) on your own paragraph openings.
These rules use the [live reader](../../../live/README.md) for literal
occurrences, repeated writing and source traces. Only the training text and your
visible words enter the choice. The reader keeps the punctuation and case-folds
the spelling. A position can be a word, punctuation or the end of a paragraph.

## A small example that runs without Wikipedia

Run the example from the repository root with Python 3.14 and a C++20 compiler.

```bash
m=ai.training.prose.opening.interior.live
a=ai/training/prose/opening/interior/live/example
python3 -m "$m" \
    --training "$a/aster.txt" --training "$a/birch.txt" \
    --training "$a/cedar.txt" --training "$a/outside.txt" \
    --rule one --rule edge --rule tie --rule common --rule pair --trace \
    'Jade went with west north south east came to shore'
```

Each UTF-8 file is one training document. The order resolves remaining ties. The
four short [example files](example/aster.txt) were made for this check. Five
observations end in `came to shore`.

| Rule                | Six new positions             | What decides                                                          |
| ------------------- | ----------------------------- | --------------------------------------------------------------------- |
| `one`               | aster found a warm red hut    | First contributor at the longest shared suffix                        |
| `edge`              | jade found a warm red hut     | The opening returns, here as Jade                                     |
| `tie`               | jade saw the green glass wall | Birch also aligns `west north south`                                  |
| `common` and `pair` | jade found a warm red hut     | [Another document](example/outside.txt) supports this entire spelling |

[Birch](example/birch.txt) itself contains a second paragraph supporting
`jade saw the green glass wall` literally. That cannot be the outside witness
because it is in the same document as a retained alignment. Remove the fourth
file or change Jade to a new spelling such as Opal to see how this affects the
vote.

## Rules and feedback

Repeat `--rule` to compare replies. `one_col` and `opening_col` count support by
column. `opening` gives the same answer as `edge`. `keep` defers to One on an
active alignment tie. [`both_tie`](../resolve/README.md) uses Tie only if the
vote for the literal continuation also ties. These **double ties** offer three
ways to compare the two sets of continuations.

- [`common`](../mutual/README.md), the default, looks for exact agreement with
  an outside literal co-leader.
- `prefix` takes the longest common beginning of a pair of offers.
- [`pair`](../mutual/columns/README.md) counts matching pairs at each successive
  position and retains the leading pairs.

On the other prompts these three make the same choice as `both_tie`. Read the
[conditions](../plan.md) on the original opening alignment. Without it these
methods use One, which can decline to answer.

`--limit 24` asks for up to 24 new positions. `--stride 6` takes a block before
asking again. `--stride 1` reopens after each new position.
`--rule pair --stride shared` or `--rule prefix --stride shared` takes the
positions jointly supported, one if none. See the
[commitment comparison](rollout/README.md) for further options. An End or
abstention stops the writer. With the Jade example and `common`, stride six
gives the red hut plus a period and End, whereas stride one gives the green
glass wall plus a period and End. Both paths really feed the written words back
in.

Omit positional arguments to read one prompt per line. Add `--json` for one JSON
object per continuation and `--trace` for the offered and taken words, which
training passage supplied them and any outside supporter. Training row and token
offsets are zero-based. An original donor can differ from the offer when the
opening returns.

## Longer text and errors

Without `--training` the reader expects the
[full training tables](../../reproduce.md). Use `--pilot` for the small training
run. The wrapper exposes just the named training files and keeps generated
helper programs under `tmp/symbols/prose/opening/interior/live/`. User-supplied
training files get a temporary index there.

Consider the [Norwood opening](../sensitivity/README.md). Six at a time, `pair`
reproduces `only high school in the norwood`. Its next six come from a different
school, `school division no . 8 .`. One at a time, the first three positions
agree but the new lookup then chooses `under`. The resulting text attributes
jurisdiction to the `norwood football club`. Both are errors. An exact first
block is weak protection against joining unrelated texts.

These fragments adapt text from English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The
[opening](https://en.wikipedia.org/w/index.php?oldid=1346950458) was case-folded
and split into tokens. The generated branches combine positions from
[Boardman](https://en.wikipedia.org/w/index.php?oldid=1345531848),
[Nelson McIntyre](https://en.wikipedia.org/w/index.php?oldid=1339580123),
[Pinon](https://en.wikipedia.org/w/index.php?oldid=1339826444),
[Holbrook](https://en.wikipedia.org/w/index.php?oldid=1339601429),
[Ganado](https://en.wikipedia.org/w/index.php?oldid=1339815383) and
[Jim Michalanney](https://en.wikipedia.org/w/index.php?oldid=1304954919).

## Replay the batch decisions

```bash
m=ai.training.prose.opening.interior.live
a=ai/training/prose/opening/interior/live
python3 -m unittest "$m.test_live"
sha256sum -c "$a/before.sha256"
python3 -m "$m.check" dev > "$a/dev-check.txt"
sha256sum -c "$a/dev.sha256"
```

The [development check](dev-check.txt) matched all 4,326 choices across 618
prefixes, including 445 active ties, 275 double ties and 48 inputs with new
spellings. The sample combines evenly spaced ordinary cuts, systematic
subsamples of switches and active ties, the first sixteen examples of each
outside agreement length and the first 32 tied maxima in the repeated
comparison. Each replay asks seven rules plus the literal control. It checks
training addresses and any outside sources separately. The audit reads reference
openings and recorded choices outside the reader. The writer can operate without
either file.
