# A new origin reveals a third example

The [paper](../../../symbols.md) asks if earlier evidence about Mobility can
supply new alignments. Here is a complete case in which that happened. These are
training observations chosen to illustrate both a success and a limit. The
[matching experiment](README.md) tests the consequences on other pages.

## From motor to auto

The program first found the pairs of openings itself, using common Masses. When
both directions agreed on one unique match with at least two qualifying origins,
it could inspect the positions inside those two openings. The examples below use
the original tokenized paragraphs from the November 2023
[paired collection](../../corpus/simple/README.md). Links identify the
contributors and pages. Current text on a page can differ from the original
snapshot.

| Paired subject     | Ordinary English                                                | Simple English                                                  | Literal witness                                                       |
| ------------------ | --------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------------- |
| Jody Scheckter     | [former motor racing](https://en.wikipedia.org/?curid=243054)   | [former auto racing](https://simple.wikipedia.org/?curid=73913) | Both fillers are one position after `former` and one before `racing`. |
| Russian Grand Prix | [annual motor racing](https://en.wikipedia.org/?curid=17380995) | [annual auto race](https://simple.wikipedia.org/?curid=721208)  | Both occur one position after `annual`.                               |

These are two separate witnesses for `motor` ↔ `auto`. The first example has two
usable origins, but it contributes just one vote. The
[learned table](results/train.exchanges.tsv) requires three article pairs. So
this possibility stayed out of the first table.

A second relation was available. In **five** article pairs `racing` and `race`
occupied the same signed position relative to an identical spelling. Two
examples of such spellings were `motor` and `annual`. To keep a new observation
from supplying its own origin we split the independently shuffled Simple
openings by their position in the pile. Four of those five witnesses were in the
even half. The relation `racing` ↔ `race` won in both directions in that half.
We could use it on the odd half.

The [Canadian Grand Prix](https://en.wikipedia.org/?curid=247636) and its
[Simple account](https://simple.wikipedia.org/?curid=132126) occupy such a pair.
The following columns give relative positions in their first paragraphs.

| Edition          | −2       | −1      | 0        | +1      |
| ---------------- | -------- | ------- | -------- | ------- |
| Ordinary English | `annual` | `motor` | `racing` | `event` |
| Simple English   | `an`     | `auto`  | `race`   | `held`  |

The original positions of `motor` and `auto` are 9 and 17, counting from zero.
There was no shared literal origin within three positions placing the two
occupants at the same displacement. Set `racing` and `race` to zero and both
occupants appear at −1. This third witness allowed `motor` ↔ `auto` into the
second table. All three predicted article pairs had the same item on both sides
when checked afterwards. That evidence is about a **particular use**. The
induced relationship came with no rule about every other occurrence of `motor`.

## A shared position can also preserve a disagreement

In the first table `largest` ↔ `biggest` appeared on 64 training pairs. In the
[ordinary account](https://en.wikipedia.org/?curid=2372915) of a stadium in
Naples the phrase is “fourth largest football stadium”. The
[Simple account](https://simple.wikipedia.org/?curid=611373) has “third biggest
stadium”. The titles also differ, though both pages correspond to Wikidata item
`Q82709` in the pairing evidence. The two numbers are precisely one position
before the respective origins.

The second table admits `fourth` ↔ `third`. Ten of the eleven contributing
article pairs have independently confirmed common subjects. A wrong page
alignment therefore cannot explain most of this evidence. It is quite possible
for two writers to rank the same thing differently. Their occupying the same
position licenses no inference that those ranks are equal.

## A convention can look like a word relationship

The first table found 129 observations of `population` ↔ `states`. All but one
were on correctly matched pages. Here is a verified example from Pacheco,
California, same-title training row 45,412.

| Edition                                              | 0          | +1 | +2     | +3         |
| ---------------------------------------------------- | ---------- | -- | ------ | ---------- |
| [Ordinary](https://en.wikipedia.org/?curid=107412)   | California | .  | The    | population |
| [Simple](https://simple.wikipedia.org/?curid=334998) | California | ,  | United | States     |

Punctuation occupies a position even though it cannot serve as a lexical origin
in this study. The two rightmost words are both three positions after
`California`. This relation can be genuinely useful. If one writer gives a
population after a US state and the other ends that description with the
country, we have evidence about the subject of the two passages. Replacing
either rightmost word by the other in these sentences would make nonsense.

## What changed over the training set?

Both rounds admitted 687 correspondences. Sixteen entered and sixteen left. Of
the second-round entries, 81 had at least one supporting paragraph pair that
required a learned origin. Across the 18,807 contributing combinations of a
relation and a paragraph pair, 936 needed one. Every accepted relation also had
**some** literal support. More than one relation can occur on the same page.

- `adapted` ↔ `based` went from 17 literal witnesses to 54 in total. For
  instance “adapted from” in
  [one opening](https://en.wikipedia.org/?curid=3367826) and “based on” in
  [the other](https://simple.wikipedia.org/?curid=19669) agree at −1 if `from`
  and `on` are used as the origins.
- `MGM` ↔ `Metro-Goldwyn-Mayer` had two literal witnesses and three additional
  ones. `favourite` ↔ `favorite` had two and one. The same procedure also
  admitted `defender` ↔ `national`. Shared slots can result from the style of a
  recurring description.
- Among the 18,224 combinations supporting the original table, 18,075 involved
  item-confirmed article pairs. For 684 of the 687 relations, the confirmed
  pairs alone still supplied three examples and two distinct ordinary origin
  spellings. The uniqueness contest against other possible partners has
  additional requirements.

The [lineage check](lineage.py) verified every offset and independently
recovered the necessary other-half contests for the learned origins. For the
motor example, the zero-based Simple ordinals in the shuffled pile are 70,938,
7,027 and 461. Their original same-title training rows were 9,148, 93,952 and
17,887. Use the [reproduction guide](guide.md) and inspect the witnesses
locally.

```python
from ai.training.simple.align import exchange, lineage, prepare

folder = prepare.WORK
words = exchange.words(folder / "train")
for item in lineage.witnesses(folder / "lexicon" / "twice.support"):
    if words[item.x] == "motor" and words[item.y] == "auto":
        print(item.j, words[item.a], words[item.b], item.d)
```

## Which microbiologist?

A separate example from development shows how placement affects the first search
for the page itself. Here the titles and names have been restored for the
reader. The Simple question is row 57 of the different-title sample, or 22,584
in the mixed, independently ordered pile.

The [Simple introduction](https://simple.wikipedia.org/?curid=267228) to
Hamilton Smith and the [ordinary one](https://en.wikipedia.org/?curid=1574095)
use different titles but begin with essentially the same sentence. Hide the
first four positions, their later spellings, capitalized words, numbers and
punctuation. Smith's words `born`, `is`, `an`, `microbiologist` and `and` are
still present at positions 4, 10, 11, 13 and 14 on both sides.

Of 173,827 ordinary pages, 44 shared a qualifying origin with this Simple
question. Five tied for first on count and rarity. Comparing two ways to break
that tie gave these winners.

| Candidate                                                        | Distinctive words | Distinctive adjacent pairs | Rarest origin's combined page count | Most first occurrences at one displacement | Total shared spellings |
| ---------------------------------------------------------------- | ----------------: | -------------------------: | ----------------------------------: | -----------------------------------------: | ---------------------: |
| Hamilton O. Smith                                                |                 1 |                          1 |                                   9 |                                          5 |                      5 |
| [Antonie van Leeuwenhoek](https://en.wikipedia.org/?curid=42001) |                 1 |                          1 |                                   9 |                                          2 |                      8 |

Ignoring displacement chooses Van Leeuwenhoek. The five agreements at zero
displacement select Smith, who also chooses this Simple page uniquely in
reverse. The shared phrasing before the mask is important. This is a case of
order preserving evidence of a similar sentence after several words disappear.
It is weak evidence about the ability to identify the same person from an
independently worded biography.

## A position can also favor the wrong frog

Development row 160 in the same different-title cohort had only two proposed
answers after hiding words. This was the
[Simple question](https://simple.wikipedia.org/?curid=768212) about a frog. Both
alternatives shared five visible spellings with the question. Both shared the
distinctive `dentata`. Look at a few of the first positions.

| Word      | Simple question | [Linked account](https://en.wikipedia.org/?curid=3674392) | [Other account](https://en.wikipedia.org/?curid=12376155) |
| --------- | --------------: | --------------------------------------------------------: | --------------------------------------------------------: |
| `dentata` |               6 |                                                         7 |                                                         7 |
| `is`      |               8 |                                                        17 |                                                         9 |
| `a`       |               9 |                                                        18 |                                                        10 |

The linked account has two words at displacement +9 and one at +1. The other has
all three at +1. Its paragraph also presents the species as
`... dentata ) is a ...`. The program selected that paragraph uniquely. Ordinary
and Simple used `Litoria dentata` for the linked article. The false match was
`Smilisca dentata`. We had hidden the very words that could have distinguished
them. The proposed row failed the reverse confirmation.

The initial comparison using only the origin count, rarity and shared spelling
count tied. It gave the right answer by the fixed ordering of the piles. This is
one reason the [direct tables](results/dev.direct.tsv) report fractional credit
for a tie as well as the actual nominee.
