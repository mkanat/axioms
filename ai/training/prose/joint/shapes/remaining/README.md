# When all direct ending counts still tie

**The signed vote improved the next word on a small group of openings.** On
9,759 remaining development ties it got 975 answers right (9.99%), against 695
for Short (7.12%) and 721 for Strong (7.39%). Only 1,597 correct answers were
among the remaining candidates. The vote recovered 61.05% of those.

These ties cover **0.225%** of 4,334,060 openings on 8,951 sampled articles.
Substituting the vote on those ties alone changes Strong's full score from
1,447,176 to 1,447,430, a gain of **0.00586 percentage points**. There were 558
gains and 304 losses, with 413 articles improving and 218 declining. The largest
gain on one article was six answers and the largest loss four. This is
exploratory development evidence. The original results and the development
selection of Strong both preceded this follow-up.

## Where the differences came from

Of 435,309 original ties, 192,759 required an unavailable count. Short agreed
with the earliest survivor on every one of the other 242,550. Shorter counts
settled 232,791 of them. See [coverage](results/dev-coverage.tsv) and
[all paired results](results/dev.tsv).

| Longest matching ending | Original ties | Still tied | Short right | Strong right | Joint right | Gains / losses vs Strong |
| ----------------------- | ------------: | ---------: | ----------: | -----------: | ----------: | -----------------------: |
| One word                |         6,049 |      6,049 |         450 |          450 |         664 |                352 / 138 |
| Two words               |        62,434 |      2,690 |         206 |          205 |         254 |                165 / 116 |
| Three words             |       174,067 |      1,020 |          39 |           66 |          57 |                  41 / 50 |

Most of the gain came where there was no shorter count to consult. At widths two
and three combined only 3,710 of 236,501 ties remained. Here the vote gained 40
over Strong. Among 9,590 clear openings it gained 250. On the first remaining
tie per article it gained 94 over 3,059 articles. On 971 entirely alphabetic
cases it **lost eight** (35 gains, 43 losses). The subsets overlap.

On 8,622 unique vote wins the comparison against Strong was 540 gains to 275
losses. Where the vote itself tied, it was 18 to 29. Where Strong proposed a
word outside the survivors, it was 121 to 119. Only 551 remaining ties involved
eliminating any alternatives. On the full 9,759 the original joint vote before
elimination actually got 980 right, five more than the restricted vote. The
result supports using the unresolved tie to identify useful opportunities. It
gives little reason to discard candidates before voting.

## How much did spacing and order matter?

On the same 9,759 choices, voting on single positions got 920 right. Moving the
joint positions gave 905, ignoring exact spacing 950, and keeping only pairs
touching the final visible word 736. Summing all ten joint counts gave 966. The
three observations with gaps between every pair gave 974. Using all ten gained
72 and lost 71 against those three. These results give little evidence that all
ten observations are necessary.

With exactly two choices the signed vote favored each end of the original order
on thousands of occasions. The answer was more often the favored one in both
directions. The counts below include all openings, even where neither candidate
matched the author.

| More votes for | Openings | Earlier right | Later right |
| -------------- | -------: | ------------: | ----------: |
| Earlier        |    2,773 |           324 |         131 |
| Later          |    2,640 |           149 |         289 |
| Equal votes    |      717 |            53 |          42 |

Among 3,629 ties with three or more choices, the vote chose an interior
candidate 1,642 times. On those openings it got 133 right against 47 for the
earliest and 42 for the latest.

## How the comparison works

This [follow-up](plan.md) examines one decision left open by the
[Short Column control](../../../literal/controls.md). All contenders already tie
on the next Mass after the longest ending. Keep every contender with the
greatest count after the nearest shorter ending and repeat down through one
word. If two or more survive, every possible shorter consecutive count ties too.
For matched widths up through three the saved position tables supply all these
counts. Width four needs a missing four-Mass column, so we leave those replies
alone.

Strong is the [selected literal rule](../../../literal/selected.hpp). It uses
Short on the original ending or, in the
[Extra comparison](../../../literal/controls.md#when-to-use-the-shorter-alignment-instead),
on an ending supported by three or more articles. The second choice can produce
an answer outside the original tied set.

To see how the choice changes, put the next word at zero. The
[paper's combined positions](../../../../../symbols.md#4-combining-the-matrices)
allow us to ask where a proposed Mass occurs relative to several earlier ones.
Here we ask ten questions using pairs from the last five visible positions. For
each pair, count how often both occur at their given signed distances before a
proposed answer in the same training paragraph. Every survivor with the greatest
positive count gets a vote. Recompute the maxima after removing any contenders.
A tie in total votes goes to the earliest surviving answer by first training
occurrence. End participates just like a word.

The original [experiment](../plan.md) supplies every candidate and witness.
[The new writing pass](issue.py) checks the earliest survivor against the stored
Short reply on every tested opening, including those already settled. It saves
[the votes](rules.py) without opening author outcomes. Only the
[separate scoring pass](score.py) reads next words and exposure flags. Each
baseline keeps all of its answers outside the selected requests.

## Reading the tables

Each result row compares the same signed vote with the named reference. `base`
and `joint` count exact first answers including End. Gains and losses are paired
against that reference. Page counts use net gains and losses within each
article. `available` counts next words among the survivors. A reference free to
choose outside that set can also be correct elsewhere. The two all-opening rows
use the corresponding existing baseline on every unselected request, including
its contribution to availability.

The [position controls](../plan.md#positions-compared) have their original
names. `last` refers to the count after the final visible Mass and `latest` to
the last survivor in first occurrence order. `late_vote` breaks any remaining
joint vote tie from the other end of that order. `original` uses the signed vote
before filtering. In groups prefixed by `two_` and `many_`, the suffixes
`early`, `late` and `even` distinguish which endpoint receives more votes or
whether the endpoints tie. An answer between the endpoints can still win.

## Reproduction

Run from the repository root after the [parent comparison](../plan.md). Keep the
original Short exchanges, Strong development exchange and saved shape tables. No
new training text scan is needed.

```bash
d=ai/training/prose/joint/shapes
sha256sum --check "$d/check/before.sha256"
sha256sum --check "$d/remaining/before.sha256"
python3 -m unittest discover -s "$d/remaining"
for split in pilot dev
do
  python3 -m ai.training.prose.joint.shapes.remaining.issue "$split"
  python3 -m ai.training.prose.joint.shapes.remaining.score "$split"
  out=tmp/symbols/prose/joint/shapes/remaining/$split
  cmp "$out/coverage.tsv" "$d/remaining/results/$split-coverage.tsv"
  cmp "$out/report.tsv" "$d/remaining/results/$split.tsv"
done
sha256sum --check "$d/remaining/after.sha256"
```

The [pilot coverage](results/pilot-coverage.tsv) left 3,006 unresolved openings,
with an available next Mass in 475 of them. In the
[pilot results](results/pilot.tsv), the signed vote scored 285, Short 197 and
the same vote ignoring spacing 300. Strong was unavailable in this rehearsal.
These counts are kept separate from full development. The
[source manifest](before.sha256) and plan were fixed before applying this
selection to either set. The original development totals and earlier checks were
already known.
