# Can a name emerge from unspaced letters?

`airservicesofindiawasaprivateairline` became
`air services of india was aprivate air line`. The divisions are imperfect, but
one of the learned markers, `was`, follows the name. We recovered
`air services of india` in full.

On 71,432 encyclopedia leads, the same approach found **13,719** complete title
spellings. Looking for the learned markers anywhere in the letters raised that
to **30,951** (43.33%). Only **11,879** also had every space right (16.63%). A
check that never inferred words at all recovered 30,068 spellings. Finding the
outer edges of a name turns out to be considerably easier here than finding its
internal divisions.

## From letters to names

1. Use the [Structured English Wikipedia split](../corpus/README.md). Erase
   every byte except ASCII letters, keeping row boundaries. Apply the
   [letter alignments](../wordspaces/stream.md) to infer word divisions. Their
   initial counts use the first 399,999,110 training letters, their repeated
   comparisons about the first eight million. Those counts divide every training
   and evaluation row. Only the explicit capital controls use the restored case.
2. Apply [the earlier title rule](../boundaries/README.md) to these inferred
   units. Take every sixteenth training row from zero, preserving row numbers
   through any empty projections. There were 439,058 nonempty rows in this
   sample. At +2 through +4 from Start, count how many different immediate
   neighbors each Mass has on each side. Take the four largest counts of left
   neighbors minus right neighbors, breaking ties by first observation.
3. Skip the most common opening Mass if another follows. Keep one to sixteen
   units preceding the first marker after at least one retained unit. With no
   such marker the rule abstains.
4. Repeat independently with the supplied word divisions after identical
   projection. Keep only ASCII letters within each original token, dropping
   tokens which become empty. Check every row for identical letters and case
   before comparing the two segmentations.

No training titles, topics or supplied spaces enter the inferred-word run. We
saved the predictions using inferred words, fixed letter blocks, spread recounts
and supplied words before opening the evaluation titles. We added the crossed
and marker-start controls during the novelty scan, before reviewing the scores.
These articles also appeared in the earlier, spaced title study. This is a new
input condition on that split. We score the entire page title after the same
projection, folding case. **Letters** requires every letter in order and exactly
the right length. **Spaces** also requires every internal word break.
Abstentions and empty projected titles count as misses. Removed digits,
punctuation and non-ASCII characters can make distinct names identical.

## Where can a marker appear?

The most common opening was `the` in both samples. With the supplied word
divisions the four markers were `is`, `was`, `may` and `also`. The corresponding
inferred units often included the following article.

| Inferred unit | Occurrences | Distinct left | Distinct right | Difference |
| ------------- | ----------: | ------------: | -------------: | ---------: |
| `isa`         |      55,645 |        29,996 |          3,735 |     26,261 |
| `wasa`        |      22,637 |        18,009 |          2,165 |     15,844 |
| `isan`        |      21,183 |        13,816 |            652 |     13,164 |
| `was`         |      21,336 |        13,850 |          2,388 |     11,462 |

A disjoint sample starting at row eight recovered the same four and the same
next four, `wasan`, `in`, `also` and `isthe`. We tried three ways to use the
markers. The first requires an exact inferred unit. The second requires the
marker to **start** at an inferred unit boundary. Its spelling can run across
several units or stop inside one. The third searches the letters directly. It
skips the opening string `the` when present and cuts at the first marker after
at least one retained letter, anywhere in the row. In this last condition,
`isan` and `wasa` add nothing once we have `isa` and `was`. Put back only the
inferred spaces inside the chosen interval.

| Rule                                                | Dev letters /71,624 | Dev spaces | Test letters /71,432 | Test spaces |
| --------------------------------------------------- | ------------------: | ---------: | -------------------: | ----------: |
| First inferred unit                                 |               7,560 |      2,361 |                7,656 |       2,377 |
| Skip opener, take two units                         |               8,447 |      4,824 |                8,568 |       4,894 |
| Skip opener, take one and continue through capitals |              16,491 |      8,592 |               16,625 |       8,674 |
| Most frequent four in column +2                     |              11,355 |      4,821 |               11,522 |       4,959 |
| Reverse the neighbor comparison                     |                 111 |         45 |                  101 |          36 |
| Four whole units as markers                         |              13,699 |      5,288 |               13,719 |       5,180 |
| Eight whole units as markers                        |              16,663 |      6,492 |               16,662 |       6,353 |
| Four with just the marker start aligned             |              18,217 |      7,046 |               18,259 |       6,979 |
| Four anywhere in the letters                        |              30,773 |     12,003 |               30,951 |      11,879 |
| Eight anywhere in the letters                       |              27,774 |     11,193 |               27,955 |      11,089 |
| Supplied spaces, four whole units                   |              36,525 |     36,449 |               36,852 |      36,786 |
| Supplied spaces, eight whole units                  |              37,012 |     36,937 |               37,396 |      37,325 |

The letter search gained 17,338 spellings and lost 106 against four whole units
on test. The inferred lead began `the cave of bacineteisa cave`. Searching
inside `bacineteisa` recovered `cave of bacinete`. The same rule gave `l` for
`lisa barclay` and `east` for `east washington street`. Both of those names were
correct under the whole-unit rule.

Requiring more context after the marker gave fewer answers. Joining each of the
four markers to each of its three most frequent following units and searching
for those longer strings gave 25,564 proposals, 9,682 right spellings and 3,567
including spaces.

Could the longer search range account for the improvement? As a follow-up, keep
the same inferred opener and the limit of sixteen units. Searching within that
window still recovered 30,464 spellings and 11,710 with spaces. Requiring at
least one **complete** unit before the cut reduced those to 22,620 and 8,355.

## Can we skip word discovery altogether?

Replace inferred units with nonoverlapping blocks of exactly two, three or four
letters from Start, allowing a shorter final block. Use the same three columns
to discover the markers. Apply them anywhere in the letters.

| Block width | Opener | Four markers          | Test letters with four | Test letters with eight |
| ----------- | ------ | --------------------- | ---------------------: | ----------------------: |
| 2           | `th`   | `ai fm ii is`         |                 14,518 |                  12,587 |
| 3           | `the`  | `ais isa may was`     |                 30,068 |                  22,988 |
| 4           | `thes` | `aisa isan mayr wasa` |                 11,582 |                  16,351 |

Even choosing the best fixed prefix length with knowledge of every test title
gave only 3,090 correct letter strings at twelve letters. The triples discovered
`may`, useful for `sun bowl mayreferto`. They also discovered `ais`, cutting
`aterpiaisa` one letter early. The four triples already got 29,679 development
spellings. As a follow-up we restored the same inferred spaces inside the
intervals the triples chose. They got 12,210 full test answers with spaces, 331
more than the variable-unit markers. This control uses inferred words only for
the interior.

## Which errors are forced?

The full letter string occurred somewhere in 49,936 test leads, even allowing
matches inside words. It was absent in 21,465, and 31 titles lost all their
letters. Forcing the answer to start at the rule's chosen opening and end at a
division restricts what is possible.

| Maximum reach, before choosing a marker     | Inferred divisions | Supplied divisions |
| ------------------------------------------- | -----------------: | -----------------: |
| Title letters start at proposed opening     |             44,024 |             44,878 |
| Also end at a division within sixteen units |             28,083 |             44,665 |
| Also have correct divisions inside          |             11,776 |             44,565 |

An exact whole-unit marker cannot exceed those last two bounds. A marker allowed
**inside** a unit can. In `albinile blancwas`, finding `was` gives all the
letters of `albini leblanc` while leaving a misplaced internal space.

We checked novelty against **all 2,505,250,239 training letters** in the
7,024,915 leads. Any contiguous match inside a row counts as seen, including one
spanning former word breaks. Among 29,593 nonempty titles whose spelling was
new, 17,626 appeared somewhere in their own lead.

| Test group                       |   Rows | Four whole units, letters | With spaces | Four anywhere, letters | With spaces |
| -------------------------------- | -----: | ------------------------: | ----------: | ---------------------: | ----------: |
| New spelling                     | 29,593 |                     5,023 |       1,532 |                 12,402 |       3,613 |
| Multiple projected words         | 62,285 |                    12,469 |       4,350 |                 25,198 |       7,247 |
| Entire lead absent from training | 70,352 |                    13,665 |       5,152 |                 30,804 |      11,806 |

These groups overlap. The triples alone got 10,773 new spellings. The supplied
spaces and four markers got 13,634 new spellings and 13,604 including spaces.
Removing 1,080 repeated leads changes little. Other leads still share templates,
so the examples are dependent.

## Do the markers travel between different divisions?

We repeated the procedure with the [spread recounts](../wordspaces/stream.md).
These keep the same first alignment but distribute the eight million letters for
the later comparisons across its rows. The title learner uses exactly the same
two samples from the original article order. Its four markers now include `is`
in place of `isan`. Each cell counts entire test spellings with the rule
requiring a whole unit.

| Learn markers from | Apply to original inference | Apply to spread | Apply to supplied |
| ------------------ | --------------------------: | --------------: | ----------------: |
| Original inference |                      13,719 |          15,458 |             7,802 |
| Spread             |                      13,119 |          17,616 |            33,405 |
| Supplied           |                       4,930 |           8,108 |            36,852 |

Each row uses the same marker set in three different readings. Applying `isa` as
a single Mass to text that says `is a` loses information. Allowing just its
start to align brought the upper right count from 7,802 to 31,183. The spread
procedure gave 7,688 exact answers with spaces using four units, and 29,574
spellings and 12,580 with spaces when matching letters anywhere.

We also investigated [restoring the internal spaces](reuse.md) after seeing
these results. Repeated independent uses helped identify some reliable
divisions, but copying the most common one lost more answers than it gained.

## Reproduce

Use Python 3.12 or later and a C++20 compiler named `g++` in the repository
root. Start with [Structured](../corpus/README.md). Generate the divided leads
and spread control once if absent.

```sh
python3 -m ai.training.wordspaces.stream structured
python3 -m ai.training.wordspaces.spread structured --start 0
```

The first two commands below need only the original letter stream and its
inferred words. The third uses just letters. The fourth uses supplied cuts as a
control. The last two build the spread and crossed comparisons.

```sh
python3 -m ai.training.unspaced_titles.demo airservicesofindiawasaprivateairline
python3 -m ai.training.unspaced_titles.run inferred dev test
python3 -m ai.training.unspaced_titles.bare dev test
python3 -m ai.training.unspaced_titles.run supplied dev test
python3 -m ai.training.unspaced_titles.spread
python3 -m ai.training.unspaced_titles.cross dev test
sha256sum --check ai/training/unspaced_titles/predictions.sha256
```

The scoring stage opens the evaluation titles. It needs about 2.5 GB of
temporary storage for a case-folded copy of the unspaced training rows.
Predictions, novelty checks and the per-page audits are under
`tmp/symbols/unspaced_titles/`. The last comparison checks the effect of the
search limit.

```sh
python3 -m ai.training.unspaced_titles.novelty dev test
for split in dev test; do
    python3 -m ai.training.unspaced_titles.score "$split"
    python3 -m ai.training.unspaced_titles.score "$split" --spread
done
python3 -m ai.training.unspaced_titles.cross --score dev test
python3 -m ai.training.unspaced_titles.limits dev test
python3 -m unittest discover -s ai/training/unspaced_titles
```
