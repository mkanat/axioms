# Two articles or two different Collections?

The [paper](../../../../../symbols.md#position-vs-mobility) distinguishes where
a symbol is from where it can be. Suppose two training paragraphs use different
Ys in both places where a returning X is proposed. That variation may tell us
more than a repeated occurrence of the same Y.

This [follow-up](plan.md) uses the same nominations and the same winning groups
as the [grouping study](../). It changes only whether a winning transfer is
accepted. It follows inspection of the development counts. The related
[placement study](../../support/plan.md) goes further by accepting agreement on
the two placements even when other words in the reply differ.

## What development suggested

Here `position` counts prompt positions, `mass` combines transfers with the same
spelling in the same columns, and `written` counts the resulting words together
even when observations disagree about which columns moved. Require the first
supporter to propose a transfer. All rows below compare whole votes against the
literal answer on the same **31,573,483** development sixes. `Allowed` counts
openings with six positions ahead where the rule permitted the transfer. Some
wrote the original literal answer.

| Grouping and requirement       | Allowed | Changed | Gained |   Lost |    Net |
| ------------------------------ | ------: | ------: | -----: | -----: | -----: |
| Position, first supporter only | 556,406 | 549,764 | 13,672 | 20,424 | −6,752 |
| Position, two sites            | 127,892 | 126,728 |  7,235 |  2,606 | +4,629 |
| Position, two pages            | 117,175 | 116,101 |  7,030 |  2,497 | +4,533 |
| Position, different Ys         |  35,168 |  34,788 |  6,326 |    303 | +6,023 |
| Position, both                 |  34,204 |  33,828 |  6,292 |    297 | +5,995 |
| Mass, both                     |  34,737 |  34,340 |  6,408 |    307 | +6,101 |
| Written, both                  |  36,236 |  35,661 |  6,565 |    330 | +6,235 |

Under position grouping, requiring a second article in addition to a second site
gave up 205 gains and avoided 109 losses. Requiring different Ys in addition to
different pages gave up 738 gains and avoided 2,200 losses. Requiring both
versus different Ys alone gave up 34 gains and avoided six losses. The strong
distinction here was whether the repeated training words **varied**. These
subsets can also differ in topic and amount of support.

With both requirements, counting written answers instead of positions changed
2,524 sixes for 364 gains and 124 losses. Of these changes, 121 gains and 16
losses were on sixes absent from training. Excluding those already present in
the visible opening left **101 gains and 16 losses**. Requiring the paragraph
overlap screen as well left 86 and 16. These counts measure exact sequences.
Shorter fragments and constructions can already be familiar.

Allowing a supporter with an exact X = Y match to help meet both requirements
for `written` gave a further 283 gains and 38 losses. None were on author sixes
absent from training. Every newly accepted answer here already had a training
witness spelling it literally. Here the winning vote stays fixed. Marking X = Y
before counting in the [grouping study](../plan.md) can also change which answer
wins.

## A gain and a loss

These are the first development gain and loss under both requirements after
excluding sixes seen in training or in the visible opening. Inspect either from
the repository root with
`python3 -m ai.training.prose.returns.checks.trace full NUMBER`.

At **205061** the next tokens in
[Albota de Sus](https://en.wikipedia.org/w/index.php?oldid=1190372987) were
`three villages : Albota de Sus`. Two training paragraphs could supply those
words.

| Training article                                                       | Original Y | Transferred X | First transferred column |
| ---------------------------------------------------------------------- | ---------- | ------------- | -----------------------: |
| [Albota de Jos](https://en.wikipedia.org/w/index.php?oldid=1053294857) | Jos        | Sus           |                        6 |
| [Cealîc](https://en.wikipedia.org/w/index.php?oldid=933973978)         | Cealîc     | Albota de Sus |                        4 |

The position vote found the correct answer with one supporter. With two
required, it fell back to the literal answer ending in `Jos`. Counting the
spelling let both supporters agree and recovered the correct six.

At **2594832** the author of
[Vigevano Cathedral](https://en.wikipedia.org/w/index.php?oldid=1305179371) used
`of the Bishop of Vigevano .`. The
[Tivoli](https://en.wikipedia.org/w/index.php?oldid=1331900517) and
[Novara](https://en.wikipedia.org/w/index.php?oldid=1343646257) cathedral
articles both pointed to `Vigevano` at position zero of the opening. A competing
answer used `Archbishop`. Its two supporters,
[Acerenza](https://en.wikipedia.org/w/index.php?oldid=1286984101) and
[Oristano](https://en.wikipedia.org/w/index.php?oldid=1352400748), pointed to
positions seven and zero respectively. Combining the two uses of the name gave
the competing answer a tie, which it won by the earlier training position.

The examples adapt tokenized text by English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The linked
revisions identify the contributors. See the
[source description](../../../../corpus/links/README.md).

## Reading the results

- The [support table](../results/support.tsv) gives eligibility, changes and
  paired gains and losses. `allowed` and `allowed6` count permission under the
  **after** rule. The [field guide](../tables.md) explains the remaining counts.
  `first` requires the earliest winning contributor to make a transfer. `both`
  requires two marked supporters from distinct pages with different displaced
  Ys. See the [plan](plan.md) for each variation.
- The [novelty table](../results/novelty.tsv) uses only the
  [training-absent author sixes](novelty.md). `prompt_contains` and `prompt_new`
  split those by whether the complete answer was already visible.
  `clear_prompt_new` also excludes paragraphs with a matching 32-position run or
  complete match. `article_new` separately excludes answers seen in earlier
  paragraphs of the same article. Unique strings and articles are counted
  separately on each side. `first_gain` and `first_loss` identify the earliest
  requests, with `-1` for none.
- The [reproduction commands](../reproduce.md) include the independent
  [placement audit](confirm.py), [rule comparison](evaluate.py) and
  [prompt check](novelty.py). The [audit log](../results/audit.txt) records the
  full-file comparisons with the placement study.
