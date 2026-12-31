# Which word was transferred?

These are selected **development** openings. All excerpts are adapted from
English Wikipedia contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The links
identify the exact source revisions. We case-folded the text, separated
punctuation and shortened the examples. Article names and links are available
here for attribution after writing. Only the unlabelled positions entered the
decisions.

## A new pair where the first two words fit

> … the genus pseudomonilicaryon , which is distinguished from dileptus …

In [this opening](https://en.wikipedia.org/w/index.php?oldid=1338081407) the
author continued `by the shape of its macronucleus`. No training paragraph had
`from dileptus` or `dileptus by`. The literal continuation from
[`dileptus`](https://en.wikipedia.org/w/index.php?oldid=1298168912) began with
`margaritifer`. After the earlier five Masses `, which is distinguished from`,
the most common first proposal over
[all substitutions](https://en.wikipedia.org/w/index.php?oldid=1288546549) was a
period, with four votes out of 31.

Only three substitutions passed the two-sided check. Two gave `by`.

| Substitution                                                   | Earlier continuation after it         | A matching pair elsewhere                                                                                                                                                                       |
| -------------------------------------------------------------- | ------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [lepas](https://en.wikipedia.org/w/index.php?oldid=1330073131) | by the form of the carina             | [dileptus is](https://en.wikipedia.org/w/index.php?oldid=1257530521) and [lepas is](https://en.wikipedia.org/w/index.php?oldid=1353327034) at the start of a paragraph                          |
| [canis](https://en.wikipedia.org/w/index.php?oldid=1347209575) | by dentition highly specialised for a | [dileptus margaritifer is](https://en.wikipedia.org/w/index.php?oldid=1298168912) and [canis cedazoensis is](https://en.wikipedia.org/w/index.php?oldid=1265923635) at the start of a paragraph |

Start was at −1 in both comparisons. In one, `is` occupied +1. In the other,
`is` occupied +2. Voting gave `by`, then the earlier donor won a tie and
supplied `the form of the carina`. The first two positions match the author. The
first comparison points to a page about a car marque. Even a useful alignment
can bring together quite different Meanings of the same Mass.

## A misplaced proposal with the same support

> … a record producer and recording engineer who co-founded radiobeat …

The [author](https://en.wikipedia.org/w/index.php?oldid=1306099851) wrote
`studios`. A
[direct observation](https://en.wikipedia.org/w/index.php?oldid=1338720919)
would have supplied it. The two-sided check again retained three sites, with two
in agreement.

- [synchron](https://en.wikipedia.org/w/index.php?oldid=1222654979) had
  `in 2012`. Elsewhere
  [at radiobeat records in](https://en.wikipedia.org/w/index.php?oldid=1308263976)
  and
  [at synchron stage in](https://en.wikipedia.org/w/index.php?oldid=1339729409)
  shared −1 and +2.
- [instagram](https://en.wikipedia.org/w/index.php?oldid=1351115085) had
  `in 2010`. Elsewhere
  [and radiobeat ,](https://en.wikipedia.org/w/index.php?oldid=1297108727) and
  [and instagram ,](https://en.wikipedia.org/w/index.php?oldid=1348828073)
  shared −1 and +1.

The vote changed `studios` to `in`. The training evidence for those words did
not establish that the name was already complete.

## All six positions, with two separate explanations

> … on 30 april 2024 , it was announced adekoya …

The [author](https://en.wikipedia.org/w/index.php?oldid=1288924115) wrote
`will be leaving the club at`. No training occurrence of `adekoya` had `will`
next. Two of the six earlier substitutions supplied all six positions,
[fernandes](https://en.wikipedia.org/w/index.php?oldid=1312912254) and
[mcintyre](https://en.wikipedia.org/w/index.php?oldid=1351181885). They were the
only two-sided partners. This gave agreement where previously there had been no
majority. But a simple vote with **no** majority requirement would have supplied
exactly the same words.

Another illustration comes from
[gec](https://en.wikipedia.org/w/index.php?oldid=1287813099) after
`as a player for the yugoslavia national basketball team`. The two successive
alignments in [the original experiment](plan.md) supplied
[participated in 1950 world championship and](https://en.wikipedia.org/w/index.php?oldid=1351491595),
matching the author. A plain vote could use
[a different player](https://en.wikipedia.org/w/index.php?oldid=1287820927) with
exactly the same continuation. One witness for the alignment between `gec` and
`popović` came from
[a crater](https://en.wikipedia.org/w/index.php?oldid=1312605864) and
[a spelling variant](https://en.wikipedia.org/w/index.php?oldid=1080627736),
both with `or` before and `is` after. The observed agreement can be much
narrower than the inferred use.

## A six that had never appeared

> … rhizothera is constructed of two greek words : rhiza …

The [author](https://en.wikipedia.org/w/index.php?oldid=1314823796) continued
`, meaning " root " and`. The
[literal continuation](https://en.wikipedia.org/w/index.php?oldid=1292796904)
was `, meaning root . this refers`. The selected agreement writer kept it. A
separate [construction experiment](construction.md) tried an exchange after
writing two positions. Observe where `meaning` sits in both rows.

| Origin                                                         | +1 | +2      | +3 | +4    | +5   | +6  |
| -------------------------------------------------------------- | -- | ------- | -- | ----- | ---- | --- |
| [parme](https://en.wikipedia.org/w/index.php?oldid=1342799492) | ,  | meaning | '  | fruit | bowl | '   |
| [rhiza](https://en.wikipedia.org/w/index.php?oldid=1311106204) | "  | meaning | "  | root  | "    | and |
| From the two observations                                      | ,  | meaning | "  | root  | "    | and |

The new six matched exactly, despite its absence from the entire training
corpus. Punctuation distinguishes it from the second observation. This was the
**only** exact new six among 26,203 new six-position proposals from that
procedure on the two-sided development ballots. It also lost 154 originally
correct sixes and gained five in total.

## Trace these decisions

After generating all ballots, the ten-article checks and the construction
experiment, run the [source display](show.py).

```bash
python3 -m ai.training.prose.partners.show dev 14140577 1987841 10376328 1486593 17146526
```

The display shows training positions, witness counts, selected words, the source
of the literal decision and the author's own text. An earlier occurrence winning
the full six-position vote can differ from the one providing the strongest
evidence at the first position.
