# Reproduction by position in the Voynich manuscript

[Testing positional rules on unseen folios](grammar.md) ·
[A surface grammar of the transcription](construct/README.md) ·
[English controls of the same size](construct/size.md)

**Four EVA character positions or two whole-word positions** uniquely determine
the 5,385 nonempty text units in the
[Zandbergen–Landini transcription, version 3b](https://www.voynich.nu/data/ZL3b-n.txt).
Each unit (IVTFF locus) is one row, including running lines, labels, circular
writing and radial writing. Following
[Reproduction by Position](../../reproduction_by_position.md), we count all
joint patterns through the stated order, including the origin, at every spacing
within a row. Row contents and multiplicities are recoverable. Page layout, row
order and transcription annotations are lost.

| Mass          | Space convention       | Occurrences | Distinct Masses | Distinct rows | Minimum |
| ------------- | ---------------------- | ----------: | --------------: | ------------: | ------: |
| EVA character | Split uncertain spaces |     228,281 |             113 |         5,173 |       4 |
| EVA character | Join uncertain spaces  |     225,533 |             113 |         5,171 |       4 |
| EVA character | Remove all spaces      |     194,646 |             112 |         5,168 |       4 |
| Word          | Split uncertain spaces |      39,020 |           8,326 |         5,173 |       2 |
| Word          | Join uncertain spaces  |      36,272 |           9,404 |         5,171 |       2 |

A word is a space-delimited string. The word experiment takes the spelling of
each word as given. The character experiment uses
[EVA transcription units](https://www.voynich.nu/transcr.html), which can use
several letters to represent a written sign. Neither experiment assumes a
reading or a language.

## Why three characters fail

Remove one copy of each label on the left and add one copy of each label on the
right.

| Remove | Source locus | Add   |
| ------ | ------------ | ----- |
| okaly  | f72r2.10     | okal  |
| okar   | f80r.9       | okary |
| okol   | f73v.1       | okoly |
| okory  | fRos.30      | okor  |
| otal   | f72r2.23     | otaly |
| otary  | f68r3.14     | otar  |
| otoly  | f72v3.10     | otol  |
| otor   | f68r1.26     | otory |

Each label starts with `o`. The four choices are `k/t`, `a/o`, `l/r` and the
absence or presence of a final `y`. The left side makes an odd number of second
choices, the right side an even number. Every observation on three or fewer
positions leaves a choice free. Flipping it pairs each removed match with an
added match at exactly the same positions. This even works with absolute
coordinates. Meanwhile the count of the consecutive string `tory` increases by
one.

The checker counts both sides directly. This witness uses labels, so it leaves
open the minimum for running text alone.

## Why four suffice

Four relative positions give three absolute positions by the difference at the
left edge. We use the source to find a single absolute position or a pair shared
only by copies of one row. In any collection with the same counts, conditioning
on that key forces the same Mass or absence at every other position, with the
same multiplicity. Subtract all such rows and repeat. This certifies uniqueness
without materializing a full four-position table.

| Character convention | Left after single positions | Left after pairs | Candidate row types in residual | Recovered residual types |
| -------------------- | --------------------------: | ---------------: | ------------------------------: | -----------------------: |
| Split                |                       4,989 |              287 |                             124 |                      122 |
| Join                 |                       5,014 |              291 |                             125 |                      123 |
| Remove spaces        |                       5,046 |              297 |                             132 |                      128 |

For each residual we build exact relative counts through four and pass only
those counts to the [existing solver](../allpairs/recover/finish.py). It
enumerates possible rows and forces their multiplicities in two rounds. Every
residual agrees exactly with the source.

## Why pairs suffice for words

The decoder starts with pooled counts of words and ordered pairs by distance. A
word occurring once reveals its whole row through its pairs. When those run out,
any pair spanning the maximum remaining distance has to be the endpoints of a
longest row. For each interior position we intersect the choices allowed by both
endpoints. We discard choices lacking a compatible partner at any other
position. When every position has one choice, the endpoint count gives the row
multiplicity. Subtract and repeat. Once no pairs remain, all remaining rows are
single words.

The decoder recovered both word collections exactly. Reversing one
nonpalindromic row preserves all single-word counts and changes the collection,
so one position fails.

## Reproduce

From the repository root with Python 3.12 or later, run

```bash
mkdir -p tmp/voynich
curl -4 -fsSL https://www.voynich.nu/data/ZL3b-n.txt -o tmp/voynich/ZL3b-n.txt
python3 -m ai.training.voynich.check tmp/voynich/ZL3b-n.txt
```

[The checker](check.py) pins the download by SHA-256. It takes the first
alternative in brackets, keeps case and the unknown marker `?`, treats each
extended `@number;` code as one symbol, strips braces and apostrophes, treats an
interruption `<->` as a space and drops other angle-bracket annotations. Dots
mark spaces and commas mark uncertain spaces. No locus IDs or boundaries are
added to the rows.
