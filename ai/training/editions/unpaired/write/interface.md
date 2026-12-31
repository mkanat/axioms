# Pairing to writing

All paths are relative to the repository root. A cohort contains paired training
text from a selection procedure and a common set of requests. Files are UTF-8,
tab-separated with Unix newlines. Text fields use casefolded tokens, including
punctuation, separated by single ASCII spaces. The paths have this form.

```text
tmp/symbols/editions/unpaired/cohort/<source>-<target>/
    pairs/<condition>.tsv
    requests.tsv
    evaluation.tsv
    positions.tsv
tmp/symbols/editions/unpaired/write/<source>-<target>/
    <condition>.tsv
    forecasts.sha256
    by_book.tsv
    paired.tsv
```

## Generation

The writer opens one training file and reads one stream of prompts. Neither has
a header. There are no addresses, assigned roles, scores or markers. The files
contain no literal [Start] or [End].

- Each training line gives a complete source rendering, a tab and a complete
  target rendering. Both are nonempty. Keep multiplicity and sort by source
  token tuple then target token tuple for all conditions. Each selection starts
  from independently ordered collections. If projecting just alphabetic tokens
  for matching, keep each full rendering on its own side to resolve ties between
  different renderings with the same projection.
- Each request line gives a complete source, a tab and the visible target
  opening. The opening can be empty. The forecast program knows neither future
  words nor how many words will follow.

Run in the repository root with Python 3.12 or later and a C++20 compiler.
Omitting condition names uses all sorted training file stems under pairs. The
program compiles once per invocation.

```sh
m=ai.training.editions.unpaired.write
python3 -m "$m.run" bbe-ylt
```

To run a single condition with the resulting binary, supply the appropriate
paths to the following shell command.

```sh
tmp/symbols/editions/unpaired/write/program "$pairs" < "$requests" > "$ledger"
```

The [writer](program.cpp) issues a ledger per condition with the following
header, in the same order as its requests. The first six fields are integers.

| Field                        | Value                                                                                                           |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------- |
| k                            | Number of supplied target positions                                                                             |
| origin_a, origin_b           | Zero-based placement by the final alignment                                                                     |
| strong_first                 | Source position of the first proposal reaching beyond the opening                                               |
| strong_steps, strong_changes | Counts of proposals reaching the response and of exchanges among them                                           |
| strong                       | Main writer from the [earlier study](../../write/procedure.md)                                                  |
| seed                         | Use only literal alignments                                                                                     |
| limited                      | Copy after a first changed proposal                                                                             |
| copy                         | Copy from the first Strong proposal's source position                                                           |
| align                        | Copy from the literal alignment's source position adjusted for the visible partial interval                     |
| loose                        | At that adjusted position use substitutions supported by immediate neighbors in the two independent collections |
| pivot                        | At that adjusted position use the target's prior positions and the next source position                         |

The last seven fields each contain only the proposed continuation, space
separated. At k equal to zero or six, each includes a final [End]. At all other
openings it stops after six positions or [End], whichever comes first. Loose and
Pivot each use the same two training inventories as Strong with all pairings
removed by separately sorting each side. They use no paired alignment even to
position the supplied opening. All training derives from the given file only. No
smaller word correspondences are provided.

The run command writes a file of digests for the requests, training and
forecasts. Retain it before reading references.

## Scoring

Two additional files, both without headers, are reserved for evaluation.

- evaluation.tsv has one line per passage giving its zero-based ID, book,
  chapter, verse, complete source and complete target.
- positions.tsv has one line per request giving passage ID, k, clear, novel. The
  two flags use 0 or 1. A clear passage passed the separate overlap check. A
  novel six contains six actual positions absent as an ordered interval from all
  training editions and both parts of the visible input.

Supply every opening from zero through target length inclusive. The coordinator
sorts requests by k and then by the source and visible target token tuples. The
scorer checks consistency and coverage on receipt.

```sh
python3 -m ai.training.editions.unpaired.write.score bbe-ylt
```

Both commands accept --cohort and --out paths to alternate **direction
folders**. The scorer also accepts --focus, which defaults to second. To score
pre-existing ledgers without pair files, supply the condition names.

The by_book.tsv header is direction, book, panel, condition, writer, n, exact,
differ, gains, losses. The last three fields compare the focused condition's
Strong with that row's answers over the positions scored. Differ counts
different responses, including where both were wrong. Gains and losses favor and
disfavor the focus respectively. The paired.tsv header is direction, book,
panel, condition, baseline, n, gains, losses. It gives every ordered pair of
different conditions using Strong for both. Gains in this file favor the
condition named first.

- first includes all nonempty openings, even if only End remains. word is the
  subset followed by a lexical word, new where that spelling occurs in neither
  visible part. stop counts cases with no remaining position. continue scores
  the decision to continue on openings with real positions still to write,
  regardless of which word is issued.
- six requires a nonempty opening and at least six real positions left. clear
  and novel use the respective flags. hard requires both and at least two
  distinct new lexical spellings in the six.
- start_six and start_hard use the initial opening, with no target given.
  start_full scores the whole output including End. start_changed also requires
  that the reference differ from the source. start_two_new requires at least two
  distinct new lexical spellings anywhere in the reference.
- k6_six, k6_hard, k6_full and k6_two_new use an opening of six positions
  followed by at least six real positions, even for the complete output. The
  last panel requires two distinct new lexical spellings anywhere among the
  remaining reference positions.

A lexical spelling begins with a letter or number. A new spelling must be absent
from both the complete source and the supplied target opening.
