# Positional rules in Voynich running text

[Reproduction](README.md) determines what was written. To test whether a pattern
transfers to another folio, we used [Mobility](../../symbols.md) at two scales.
The same written Mass can occupy a slot in several Collections. Treat the word
as a Collection of characters, then as a Mass in a line. Ask whether an exchange
keeps every required local placement attested.

## Examples of constraints

In the 4,130 running-text loci of ZL3b, splitting uncertain spaces, we find
these descriptive tendencies.

- Of 5,359 occurrences of EVA `q`, 5,234 have `o` immediately to the right
  within the word.
- Of 5,830 occurrences of `n`, 5,763 end a word.
- Among adjacent words both interior to the line, a word starting in `q` follows
  2,845 of 9,749 words ending in `y` (29.2%) and 1,056 of 13,041 other words
  (8.1%).

Keeping each line's first and last words fixed and permuting its interior
uniformly gives an expected 1,871 such `y q` placements. For each eligible
predecessor in an interior of size N, count the other eligible successors and
divide by N. Each specified directed adjacency has probability 1/N. Sum over
predecessors. Joining uncertain spaces gives 2,733 against an expectation of
1,888.

These examples were selected after inspection. The last result controls for the
inventory of each line. A layout convention, transcription practice or copying
procedure could also create this dependence.

## Testing exchanges on other folios

The [checker](grammar.py) groups both faces and all panels of a folio together,
then assigns folios to five groups by the SHA-256 of their identifier modulo
five. Each group in turn supplies tests while the other four supply all allowed
placements. We exclude labels, circular and radial writing. We compare distinct
adjacent internal units in their observed and exchanged orders. A decision
requires all queried placements to occur in training for exactly one order. Both
supported and neither supported count as ties.

| Test, splitting uncertain spaces                    | Recorded wins | Exchange wins |   Ties | Recorded share of decisions |
| --------------------------------------------------- | ------------: | ------------: | -----: | --------------------------: |
| Character pairs within unseen words                 |         5,016 |            23 | 12,103 |                       99.5% |
| Character triples within unseen words               |        11,111 |           136 |  5,895 |                       98.8% |
| Direct word pair                                    |         2,276 |         1,220 | 19,044 |                       65.1% |
| New pair, two outside word relationships            |           229 |           118 | 15,905 |                       66.0% |
| New pair, central boundary only, two signs per side |         1,130 |           840 | 14,282 |                       57.4% |
| New pair, all three boundaries, two signs per side  |         1,495 |           865 | 13,892 |                       63.3% |
| Same three-boundary test on shuffled interiors      |         1,270 |         1,272 | 14,411 |                       50.0% |

For spelling, require every consecutive pair or triple within the proposed word.
Both spellings must be absent from training. Count each distinct held-out word
once per fold per eligible site. Transpositions can disrupt EVA conventions for
rendering one sign with multiple characters. The test measures local spelling
regularity and says little about morphemes by itself.

For words, count each eligible site. Given `L A B R`, compare it with `L B A R`.
In the new-pair tests neither `A B` nor `B A` occurred in training. The outside
test asks whether `L A` and `B R` both occurred, and likewise for the exchange.
The boundary tests replace each word pair with the last two EVA units on the
left and the first two on the right, using the whole word if shorter. Each
boundary may have a different witness. This lets the system propose combinations
of familiar parts beyond memorized word pairs.

The three-boundary test decided 14.5% of new-pair cases. It favored the recorded
order in each fold, with margins of 82, 110, 80, 207 and 151. Joining uncertain
spaces gave 1,261 recorded wins and 812 exchange wins (60.8%), also positive in
every fold. The shuffled control permutes held-out line interiors once with a
fixed seed and recomputes eligibility. Sites overlap, so the counts are
descriptive and cannot be treated as independent trials.

This gives a partial system of local constraints. It does not establish that an
alternative is ungrammatical. To investigate larger units, find interchangeable
spans between common anchors, then ask whether those classes predict new
placements after matching their spelling boundaries. Semantic interpretations
would need independent evidence.

Run after the [download](README.md#reproduce) from the repository root.

```sh
python3 -m ai.training.voynich.grammar tmp/voynich/ZL3b-n.txt
```
