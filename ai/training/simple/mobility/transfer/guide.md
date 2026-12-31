# Reproduce the transfer study

Start in the repository root with the
[paired introductions](../../../corpus/simple/README.md) and the
[learned exchanges](../plan.md). Generate the two
[mutual support screens](../strong.py) as well. The
[input fingerprints](training.sha256) identify the two training text files and
the seven correspondence files. The text inputs are the same-title training
introductions alone. Both editions contribute training positions, with a shared
page number used where an experiment calls for separate witnesses. No article
names, URLs, external dictionary or grammar labels enter the writer.

Python orchestrates the study and encodes case-folded spellings. The C++20
programs scan and align the positions. This run used Python 3.14.11 with GCC
16.2.1 on x86-64. Binary scratch files use little-endian 32-bit unsigned
integers. The index reserves zero for a paragraph boundary and uses the highest
bit of a saved site to indicate a donor in the other edition.

```bash
study=ai.training.simple.mobility.transfer
folder=ai/training/simple/mobility/transfer

sha256sum -c "$folder/training.sha256"
python3 -m "$study.run" train
python3 -m "$study.run" pairs
python3 -m "$study.signed" strong
sha256sum -c "$folder/index.sha256"
python3 -m "$study.repeat" calibrate dev
```

The [driver](repeat.py) runs each explicitly selected partition and replaces its
previous aggregate tables. It processes one edition at a time and reuses the
same training files for both title cohorts. Use
`python3 -m "$study.repeat" reserve test` for the final partitions. The
[calibration reading](panel/README.md) has its own separate commands.

### Try an opening or a placement

With the three training steps above complete, [the demo](demo.py) can use the
training files directly. Each of these commands takes user-supplied words, with
spaces between tokens including punctuation. Use `--side en` before `continue`
or `choose` to request ordinary English. Simple English is the default.

```bash
python3 -m "$study.demo" continue "these six books chronicle the mythology and"
python3 -m "$study.demo" choose 1 largest when readership makran
```

The first command gives up to six positions, including an earlier End. It
reports the strongest proposal, whether the two-page majority test accepted it,
and the literal and exchanged writers. If the top literal vote ties on a known
ending, the command also shows repeated construction. A missing last word can
leave the writer with no vote. All suggestions are unverified. See
[the worked case](traces.md) for the change of topic after a good first word.

The second command offers `readership` and `makran` at position +1 after
`largest` and `when`. To ask about a word before an origin, give a negative
distance. Quote a multiword origin. Both origins must have learned partners and
match in width. The command checks the [eligibility conditions](signed.md),
including that all four placements are unseen at the requested distance. The
origins and offered words can come in any order within their respective pairs.
The output gives the chosen pairing or `unresolved`. [This example](examples.md)
shows the observations behind the answer.

### What the writer can see

The [index](index.cpp) orders each edition's locations by their preceding
Masses, starting at the current word and reading toward Start. An alignment is a
set of locations with exactly the same preceding positions. Looking up all those
positions gives the same set as scanning each page separately. The output
preserves the selected donor site, so an entire response through six positions
can be replayed. The writer receives one prefix at a time, including the whole
introductory paragraph for the End question. End is hidden in every question. No
continuation can cross a paragraph boundary.

The driver has the one requested edition's text in order to pose successive
questions. The [decision](choose.hpp) gets a view ending at the cut. An unknown
word gets a new ID to match other instances of that word but has no training
locations. The [scorer](score.cpp) reads the held-out continuation and
[overlap screen](../../../corpus/simple/plan.md#overlap-and-rivals) only after
[the decisions have been saved and hashed](run.py). The stricter screen
additionally requires that the evaluated introduction share no uninterrupted
twelve-token passage with either training edition. Neither screen affects
training or which answer is issued.

For [the signed choices](signed.md) the question maker sees natural uses and
constructs alternatives. Each [choice](assign.cpp) receives two origins, two
words and a signed distance. It gets neither their original assignments nor
surrounding text. The [same-page follow-up](within.md) uses the very same
chooser. The [six-position construction](construct.md) starts from literal ties
known from the opening. The decision at a later position can depend on an
earlier **generated** word, with the author's words after the cut still hidden.

### Which part of the paper is being tested?

| Operation here                                                                                                                                                | Basis in the paper                                                                                                                                                                                    |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fold case and line up equal spellings and punctuation. Extend that alignment to the left as long as all the Masses agree.                                     | [Alignment by Mass](../../../../symbols.md#alignment-by-mass) and [Alignment of Collections](../../../../symbols.md#alignment-of-collections)                                                         |
| Ask which Masses occupy the next column and count how often each one occupies that position. Remove the requirement that it be at this position as a control. | [Similarity by Column](../../../../symbols.md#1-similarity-by-column) and [Similarity by Set of Positions](../../../../symbols.md#2-similarity-by-set-of-positions)                                   |
| Ask whether z was seen at signed offset d from X. Test whether this can supply a missing observation of z at d from Y.                                        | [Changing the Origin](../../../../symbols.md#3-changing-the-origin) and [A Recursive Process for Learning](../../../../symbols.md#a-recursive-process-for-learning)                                   |
| Check an offered Mass against several required positions. After choosing it, move the cut and ask again.                                                      | [Combining the Matrices](../../../../symbols.md#4-combining-the-matrices) and [Using Sentence Matrixes to Construct Sentences](../../../../symbols.md#using-sentence-matrixes-to-construct-sentences) |

For a one-word origin Y, the paper's entry for the word z is a set of signed
positions, written `M(z, Y)`. The assignment task tests the case where `d` is
absent for every offered `M(z, Y)`. We let a matching entry in `M(z, X)` support
a pairing without adding it to the observed entries of `M(z, Y)`. For a
multiword origin, measure d from the nearer edge. That keeps “immediately after”
meaningful even if X and Y have different lengths.

The paper gives several ways of comparing symbols. Choosing the widest
alignment, requiring a majority, ordering the tie decisions, limiting how many
earlier origins to inspect and deciding when to stop are experimental choices.
The one-word representation also treats every use of the same folded Mass alike.
A good choice under that simplification can reflect a recurring topic, a similar
grammatical position or two related Meanings.

### What follows from the procedure alone?

Three limits matter when interpreting the numbers.

1. **A single set of donor sites cannot produce a new six.** The original vote
   removes every site that disagrees with the chosen next Mass. At least one
   site survives every vote, and it contains the entire continuation written so
   far. Even after a successful X for Y exchange, the answer itself is an
   observed continuation. In `writer.tsv`, `seen_six` therefore bounds the
   number of possible exact six-token hits. The [repeated writer](construct.md)
   can admit new sites between votes.
2. **Counting after Y can add information only if Y is shorter than the aligned
   ending.** If Y spans the whole ending, the sites are the original sites and
   the counts must tie again. When Y is shorter, additional sites can favor one
   of the original tied words. If exactly one token precedes Y inside the
   ending, counting after Y and counting after the shorter ending are the same
   test on that opening.
3. **Deleting a direct discovery page is redundant for unseen immediate
   neighbors.** A [first-round observation](../learn.hpp) requires X and Y each
   to occur once, with the same immediate neighbors. If z occurs in position +1
   at that X, it already occurs in position +1 at that Y. Such a placement fails
   the [novelty screen](signed.md). The same applies at −1. A later observation
   using a changed boundary can differ on that side, and at greater distances
   even a direct observation could supply a witness. The stronger `unpaired`
   comparison removes all X donors whose paired training text contains Y
   anywhere.

### Independent checks

```bash
python3 -m unittest discover -s "$folder"
python3 -m "$study.audit" calibrate simple
python3 -m "$study.audit" calibrate en
python3 -m "$study.panel.ratings"
```

The two [fixture suites](test_transfer.py) and
[assignment checks](test_positions.py) exercise both directions, boundaries,
repeated evidence from just one article, concealed assignments, changes to
hidden suffixes, abstention and a changed choice after a later exchange.
[An independent Python scan](audit.py) uses raw words from the start of each
training file. It checks the original literal and exchanged votes, winning donor
sites, two page exclusions and primary signed placement flags. Twelve evenly
spaced accepted interventions and twelve assignment questions per edition gave
24 opening checks and 96 possible placements on calibration. All passed. This
scan checks the nominated exchange, leaving the ranking of alternative proposals
to the other tests.

The workflow keeps the complete scratch records in
`tmp/symbols/simple/mobility/transfer/`. The [reporter](report.py) verifies
stored digests, a second implementation of the R = 2 decision, the initial Y
decision in the multi-origin writer and [count controls](counts.md), and the
Y-only assignment counts. The `within` check independently decodes all original
+1 answers used there. The published `digests.tsv` in each partition identifies
the complete decision files. [The table guide](tables.md) maps names to
conditions.

### Order of decisions

- [The initial protocol](plan.md) and [its fingerprint](initial.sha256) precede
  the training run. The initial width, majority, support and comparison choices
  remained fixed.
- [Additional measures](checks.md) and [open writer code](opening.sha256) were
  recorded before scoring calibration.
- [The signed study](signed.md) and [code fingerprints](signed.sha256) include
  secondary checks, such as the mutual strength screens added after the
  open-writing pilot. The first signed questions were issued before scoring
  their concealed assignments.
- [Combining two origins](joint.md), [tie decisions](refine.md),
  [sequential construction](construct.md), the
  [small reading panel](panel/plan.md), [within-article questions](within.md)
  and [frequent word control](counts.md) are additions prompted by the pilot.
  They retain every primary trial. [The development report](development.md)
  distinguishes the results that motivated them.
- Checksums document file identity. They cannot independently establish
  chronology or prevent a process from seeing a file. The boundaries above
  describe how these runs were conducted.
- [The final manifest](freeze.sha256) fixes the procedures together. Check it
  from the repository root with `sha256sum -c "$folder/freeze.sha256"`. The
  [protocol](freeze.md) specifies which comparisons have priority.
