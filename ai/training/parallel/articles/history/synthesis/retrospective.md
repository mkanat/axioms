# A second transfer after seeing a test error

**This analysis began after reading test outcomes.** A test article suggested
the procedure. The counts below are exploratory and separate from the
[frozen comparison](README.md).

## Why try another alignment?

In paragraph 18,560 of the
[Once Upon a Time article](https://en.wikipedia.org/?curid=4329296) the visible
opening ends in `by Simple`. The program got as far as `Minds from the`, then
retained 1977 from an earlier description. The author used 1985. Earlier
paragraphs 18,537 and 18,539 supplied both the different artist names and their
different years. Could the same two rows also supply this second change?

We first make the [original prediction](construct.py) without altering its
source rows or selected intervals. When R and S are separate paragraphs, use the
two Collections X U and Y V as new origins. Align up to 64 tokens on each side
of those Collections, comparing the left flanks separately from the right. Keep
pairs of changed intervals between aligned Masses. Apply those changes to T,
preserving the newly supplied V. Use the same
[whole-interval rule](../../../align.py) as before. Conflicting changes leave
the original word in place.

In the motivating example the new process correctly supplies 1985. The next word
still differs. This is a gain of one position, with no credit for the whole
continuation.

## Results on the same openings

| Measurement                    | Development |     Test |
| ------------------------------ | ----------: | -------: |
| Original main openings         |         255 |      283 |
| R and S in separate paragraphs |         208 |      240 |
| Changed outputs                |          12 |       25 |
| Longer exact prefix            |           2 |        8 |
| Shorter exact prefix           |           0 |        3 |
| Gained whole continuation      |           2 |        7 |
| Lost whole continuation        |           0 |        1 |
| Whole hits before and after    |    12 to 14 | 16 to 22 |

Reversing the second set of interval changes altered one development and four
test proposals, with no net change in whole answers on either split.

The two development gains used six distinct source paragraphs and came from
different pages. The seven test gains occurred on seven paragraphs in only four
articles. They used 18 distinct earlier paragraphs. One successful target later
served as a source. Connecting any cases sharing a source or target leaves five
groups. The loss was one paragraph on a different page, with three distinct
earlier paragraphs. These are counts of overlap, and the cases can remain
dependent through shared articles or conventions.

All seven test gains were sports table records on four pages,
[Serhii Adamchuk](https://en.wikipedia.org/?curid=50254362),
[Daniel Puertas Gallardo](https://en.wikipedia.org/?curid=62825286),
[Kazuki Miburo](https://en.wikipedia.org/?curid=67339394) and
[Chihiro Suzuki](https://en.wikipedia.org/?curid=73437831). One error in the
[Sam Bleakley article](https://en.wikipedia.org/?curid=34136766) replaced the
period after `Corners` with `and` and damaged a previously exact result.

## The two-source requirement changes the interpretation

**None of the nine added hits across the two splits required two word sources.**
In every case one earlier paragraph contained all the alphabetic words missing
from the opening. The full word sequence was still absent as a contiguous run
from every earlier paragraph in the prompt. We checked both properties after
case folding and removing nonalphabetic tokens.

Reusing another changed interval can replace the very word that made the
original second paragraph indispensable. The extra matches show that the two
constraints are different. They cannot count as additional successes under the
original two-source requirement. The check here concerns only the preceding 64
paragraphs and the opening. We made no new training-corpus novelty claim for the
altered endings.

After the main run, use the [retrospective script](retrospective.py) from the
repository root. It prints the page, zero-based target paragraph, visible token
count and old and new exact prefix lengths when they differ.

```bash
python3 -m ai.training.parallel.articles.history.synthesis.retrospective --split dev
python3 -m ai.training.parallel.articles.history.synthesis.retrospective --split test
```

The examples abbreviate tokenized text by
[English Wikipedia contributors](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en)
under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
