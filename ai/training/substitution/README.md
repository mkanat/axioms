# Can a different word say the same thing?

A rewrite starts with the complete sentence. The system sees the original word
and must change it. We ask three separate questions. Is the result grammatical?
Does it make sense? Does it still express the same thought?

Of 48 rewrites where two comparisons strongly agreed, both judges accepted 47 as
grammatical. Only 17 preserved the gist. In a [second experiment](expansion.md)
we substitute a two-word Collection in a new position, ask whether it also
selects the original Mass in reverse and test whether a pattern like `occur` →
`take place` can reveal a missing member of another family.

## What the system sees

Use the [shared data](../corpus/README.md). The sole training evidence is
99,203,929 WikiText tokens in paragraph rows, including punctuation and keeping
case. The 13,712 possible replacements are lowercase alphabetic Masses of four
or more letters observed at least 200 times. The same restriction applies to the
original word. It limits computation and asks about well-attested words. Any
Mass can serve as an origin.

For each internal occurrence of `x` in `L x R`, keep two descriptions of its
[Mobility](../../symbols.md).

- **Signed positions** record `+1` from `L` and `−1` from `R` separately.
- **Joint positions** record the two origins `(L,R)` together. A witness on each
  side from different occurrences cannot establish this entry.

Count a position only once per Mass in each set. Compare two sets by the
fraction of their union they share. The paper motivates keeping observed
positions, changing origins, and using them together. The fraction, selection
rules and following tests are experimental choices.

## Generating a rewrite

For each position nominated by the Brown and Books test TSVs in rows up to 18
tokens long, require at least two other words witnessed in its exact `L _ R`
position. Choose one substitute in each of three ways.

1. **Local** takes the most frequent other occupant of this exact position.
2. **Signed** chooses the occupant sharing the largest fraction of signed
   positions with the original word across all Wiki training paragraphs.
3. **Joint** does the same with joint positions.

Break ties by local count, then alphabetically. Keep the first eligible
opportunity per original Mass per corpus under a fixed ordering by SHA-256 of
the input TSV row. We chose the following selection procedure after examining
development rewrites and before scoring the test panel.

- Nominate a pair when Signed and Joint uniquely choose the same word. Omit
  nominations where either written form extends the other at the end. This Mass
  check removes many inflection changes without naming any affixes.
- In each corpus take the 24 nominations with the largest difference between the
  first and second Joint scores. Also take the first 16 other eligible
  opportunities in the fixed order for comparison.
- For each of those 24 pairs count how often the less frequent word has the
  other word exactly two positions away on either side, divided by all
  occurrences of that less frequent word. Count each occurrence once, even if
  both sides match. Split the 24 at the median within each corpus. Ties retain
  the order by the Joint lead.

Why measure this last distance? Two words can both occupy the same positions yet
be alternatives a writer explicitly contrasts. In development, `especially` and
`particularly` shared positions but were never observed two places apart.
`minutes` and `seconds` frequently occurred two places apart. We use any single
intervening Mass, without naming a connecting word.

## How often does it work?

The first two columns count sentences. The final two count distinct original
words within each corpus.

| Corpus | Short rows | Original in vocabulary | At least two alternatives | Unique agreement after Mass check |
| ------ | ---------: | ---------------------: | ------------------------: | --------------------------------: |
| Brown  |      2,422 |                  1,150 |                       615 |                               273 |
| Books  |      2,326 |                  1,032 |                       445 |                               199 |

Two AI agents independently judged the 167 distinct rewrites in the 80 selected
cases. Each saw the original, one proposed change and the [rubric](rubric.md),
with methods hidden and rows ordered by a hash of the marked original and
proposed replacement. Identical proposals for a given row shared one pair of
judgments. The agents agreed on 161 of 167 four-way labels. They share a model
family and are a limited substitute for human judgment.

Every result below requires **both** judges to credit that property. The columns
are cumulative. Preserving the gist requires coherence, which requires
grammatical fit. All 167 full rewritten token sequences were absent from the
training paragraphs, although their immediate three-token slots occurred by
construction.

| Group         | Method           | Cases | Tied first | Grammatical | Coherent | Gist preserved |
| ------------- | ---------------- | ----: | ---------: | ----------: | -------: | -------------: |
| Lower co-use  | Local            |    24 |          6 |          22 |       15 |              5 |
| Lower co-use  | Signed and Joint |    24 |          0 |          24 |       19 |             10 |
| Higher co-use | Local            |    24 |          4 |          18 |       11 |              4 |
| Higher co-use | Signed and Joint |    24 |          0 |          23 |       15 |              7 |
| Other         | Local            |    32 |          4 |          24 |       11 |              2 |
| Other         | Signed           |    32 |          0 |          29 |       16 |              7 |
| Other         | Joint            |    32 |          0 |          28 |       14 |              7 |

The 48 selected agreements illustrate the gap between fit and Meaning. **47**
passed grammar, **34** were coherent and **17** preserved the gist. Against
Local, agreement preserved the gist in 12 additional cases and lost four that
Local got right. Among the 38 with a unique Local winner, the gist counts were
13 for agreement and 6 for Local. The co-use split is weak evidence. Brown gave
5/12 in either half, Books 5/12 versus 2/12. In the 32 other cases, Signed and
Joint chose different replacements 16 times and had the same overall gist count.
The panel deliberately favors strong agreements. Its rates cannot be projected
to arbitrary words.

## Why a good positional match can fail

Some test examples illustrate the limit.

- In `was mortally wounded`, Local chose `severely`, changing the likely
  outcome. Signed and Joint chose `fatally`, preserving the gist. The two Masses
  share 42 of 253 distinct signed positions and 20 of 287 joint positions,
  including after `was` and before `wounded`.
- The change from `a short pause` to `a long pause` reads well while reversing
  the description. These two Masses share 1,692 of 16,719 joint positions. The
  same pair changed `so long as I` to `so short as I`. Looking back at the
  evidence, both training instances of `so short as` continued with `to be`.
- The change from `only road off the peninsula` to `only song off the peninsula`
  fails farther away. The sole `only song off` witness in training continued
  with `the album`.

After inspecting the rewrites, we checked whether the same training witness
matched one more visible Mass immediately on either side of the three-token
slot. In this exploratory comparison, both judges accepted grammar in 49/51
rewrites with a longer match and 96/116 without one. Coherence was 26/51 and
61/116 respectively, gist 11/51 and 21/116. An additional origin looks more
useful for diagnosing grammatical fit than for detecting a change of sense here.
These are different subsets of proposals, so this comparison cannot isolate a
causal effect.

## Reproduction

Run from the repository root after preparing Brown, Books and Wiki. The first
full run took about two minutes and 2.3 GiB of memory on this machine.

```sh
python3 -m unittest ai.training.substitution.test_run
python3 -m ai.training.substitution.run
```

`tmp/symbols/substitution/blind.tsv` has the question ID, the complete original
with the selected word in brackets, and a replacement. In `panel.tsv` each row
gives the corpus, group, marked sentence, Local, Signed, Joint, the Joint lead,
the fraction observed two places apart, slot counts for the original and Joint
choice, and their two overlap fractions. The [ratings](ratings.tsv) store only
the ID and two judgments. Changing the generated panel invalidates those ratings
and stops scoring.

All TSV files here use literal tabs. Split each line on `\t`. Quotation marks
can be observed Masses, so a CSV reader should use `quoting=csv.QUOTE_NONE`.
