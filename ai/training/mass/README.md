# Can spelling changes predict changes in Mobility?

Brown's training split contains neither `wallow` nor `wallowing`. Its test split
has two slots, `to ___ in` and `was ___ in`. Give each spelling one slot. Both
direct Mobility rows are empty. The right neighbor is identical.

There are 1,225 training pairs where appending `ing` turns one observed word
into another. In 119 pairs, including `ask/asking`, the shorter word prefers the
first slot and the longer word prefers the second. One pair, `part/parting`,
prefers the reverse. The rest abstain. This is enough to recover both placements
without seeing either word before.

The same procedure reverses `The drummer flogged` and `No drummers here` by 33
pairs to 15. It ties on `quack/quacks`. The spelling relationship can predict
where a form goes without establishing what it means.

## What was measured

The first two experiments use **two blanks and two supplied spellings**, each
used once. Thus a spelling's frequency alone cannot settle the assignment. Each
trial is one decision between two orders. A tie gets half credit, so 50% is the
score for always abstaining. Swapping the slots negates every margin. All
figures below use held-out documents. Brown and Books were trained and tested
separately with the [shared corpus splits](../corpus/README.md).

From [Similarity from Symbols](../../symbols.md) we take the Mass of a word,
signed positions, alignment and comparisons by observed sets. Restrict the
Mobility row of a word to distances one on either side. For `to wallow in`, the
slot contains `(+1, to)` and `(−1, in)`. Keep punctuation and add Start and End
at sentence boundaries. Count each distinct signed position in a training row
once, regardless of frequency. Rows can combine evidence from different
sentences.

Our extension is to align twice, first the letters of two words, then the
Mobility rows of other words with the same change in their letters. The choice
of letter boundaries, minimum support and voting rules are experimental.

## 1. Same prefix, different endings

For alphabetic words, fold case, align at the start and keep the longest shared
prefix of at least three letters. Each remainder can have zero to three letters.
Thus `move/moving` contributes `e → ing`, while `ask/asking` contributes
`∅ → ing`. All such changes come from training words. No ending list or grammar
enters the calculation. Accidents such as `nil/nilly` count too.

For a slot, a word gets one point for each of its two signed positions present
in that word's row.

- **Direct** compares the total for the two possible assignments. An unseen
  spelling has an empty row.
- **Paired** asks each training form which slot gives it more points. Count one
  vote only when the members of a pair prefer opposite slots.
- **Columns** makes the same comparison with every combination of the first and
  second training columns. They can come from different prefixes. For
  `wallow/wallowing`, the two orders get `665 × 168` and `19 × 42` votes. These
  combinations reuse evidence and are not independent observations.
- **Scrambled** swaps the two members of every other training pair in sorted
  order, then uses Columns. This disrupts which form a column represents.
- **Direct then Columns** keeps every direct decision and uses Columns only to
  break ties.

| Test                   | Pairs | Direct | Paired | Columns | Scrambled | Direct then Columns | Correct / tied / wrong in last column |
| ---------------------- | ----: | -----: | -----: | ------: | --------: | ------------------: | ------------------------------------: |
| Brown                  | 3,438 |  68.0% |  69.3% |   71.0% |     50.6% |               75.2% |                     2,497 / 176 / 765 |
| Books                  | 1,849 |  71.0% |  74.4% |   75.5% |     49.7% |               78.4% |                      1,420 / 59 / 370 |
| Brown, one form unseen |   423 |  60.3% |  67.6% |   68.4% |     53.8% |               70.6% |                        280 / 37 / 106 |
| Books, one form unseen |   147 |  59.2% |  70.1% |   70.7% |     55.8% |               69.4% |                           99 / 6 / 42 |
| Brown, both unseen     |    61 |  50.0% |  59.8% |   67.2% |     48.4% |               67.2% |                           37 / 8 / 16 |
| Books, both unseen     |    23 |  50.0% |  71.7% |   73.9% |     52.2% |               73.9% |                            17 / 0 / 6 |

The subsets are included in the first two rows. Of Brown's 1,354 direct ties,
Columns recovered 835, reversed 343 and left 176 tied. This trade improved
coverage. Among decisions with a unique winner, accuracy fell from 1,662/2,084
(79.8%) to 2,497/3,262 (76.5%). Using Paired instead as the tiebreaker scored
74.3% on Brown and 78.4% on Books. Much of the transferable information survives
separating the columns.

### Changing only initial case

Repeat with lowercase and initial-capital forms of the same letters. Skip the
first alphabetic word of each sentence in training and testing to reduce the
effect of sentence-initial capitalization. The **folded neighbors** control
keeps the candidate spellings distinct but folds the case of their anchors.
Completely merging the two spellings would make every direct score tie.

| Test  | Pairs | Direct | Direct then Columns | Correct / tied / wrong | Same method, folded neighbors |
| ----- | ----: | -----: | ------------------: | ---------------------: | ----------------------------: |
| Brown |   708 |  67.9% |               76.0% |         526 / 24 / 158 |                         69.8% |
| Books |   203 |  69.2% |               77.8% |          153 / 10 / 40 |                         76.8% |

In Brown, `will march to` and `, March 26` were assigned correctly. The
procedure swapped `bank` and `Bank` in `south bank` and `World Bank and`.
Different Meanings could explain some of these distinctions. Capitalization
conventions and neighboring names can supply evidence on their own.

## 2. Different prefixes, same change

Now both supplied spellings must be absent from training. Each must have a known
variant, and both variants must undergo the **same directed change**. This
removes the cue that distinguished the two forms above.

For example, `redcoats` and `shines` each occurred four times in Brown. Removing
`s` gives the two unseen spellings. Copying the known rows to the slots
`a ___ officer` and `to ___ for` ties. Can we get a second opinion from other
pairs undergoing the same change?

1. For each training pair, compare its first row with the two known rows. Prefer
   whichever shares more signed positions.
2. Compare its second row with the two slots in the same way.
3. The pair votes to place its preferred word's changed form in its preferred
   slot. Ignore a tie at either step. The Columns control again allows the two
   decisions to come from different pairs.

Here 851 paired votes favored the observed assignment and 608 opposed it. The
Columns control picked the wrong order. More generally, the gain from this
second pass was small.

| Test  | Pairs | Reversed signs when copying | Copy known rows | Paired | Copy then Columns | Copy then Paired | Correct / tied / wrong in last column |
| ----- | ----: | --------------------------: | --------------: | -----: | ----------------: | ---------------: | ------------------------------------: |
| Brown |   444 |                       49.7% |           56.1% |  53.6% |             54.6% |            57.2% |                        246 / 16 / 182 |
| Books |   140 |                       46.4% |           55.7% |  54.3% |             57.1% |            58.6% |                           79 / 6 / 55 |

In Brown, Paired resolved 137 of the 280 direct ties correctly and 127
incorrectly. This is weak evidence for choosing a particular unseen word once
its spelling change is held fixed. It does not establish that the procedure
identified a shared Meaning.

### Sampling the paired decisions

Use the first eligible test occurrence per spelling. Require distinct sentences
and exclude either spelling or known variant among the immediate neighbors. For
the first experiment, take disjoint pairs greedily by training support for the
change, then lexical order. For the second, choose the most supported change per
unseen spelling, breaking ties by the lexically last known form. Within a
change, sort by the known form's training count then by unseen spelling and pair
consecutive entries, dropping an odd last entry. Exclude any training pair
containing a queried form or its source from the votes. Require ten remaining
examples. Each test spelling is used at most once per experiment, though
different tests can share sentences.

## 3. Generate the end of a word

The paired test supplied `wallowing`. Can we write it ourselves?

Take the first occurrence of each alphabetic spelling, folding case. Show its
shortest prefix of at least four letters that is itself a complete training
word. At least one letter must remain hidden. Skip words without such a prefix
or with an identical immediate neighbor. Show just the prefix and the two
neighboring symbols. Withhold the answer length, the list of possible
completions and whether the answer occurred in training.

This follow-up is exploratory for Brown and Books because we had already
inspected their paired test results. We tried several ways of aligning letters
and positions on development data, then fixed the procedure before the
additional test on WikiText paragraphs using **only Brown training**.

For each observed addition to a word, count how many distinct training pairs
exhibit it. Keep additions of one to three letters with at least ten pairs. `s`
has the most pairs in both corpora. The **Letter** method restricts the count to
other words whose last letter matches the last visible letter. Append the
winning addition. **Signed** first counts how many of those pairs place the
extended word in at least one of the required signed positions. Break ties by
Letter. **Reversed** negates the signs. Unresolved ties and absent evidence are
abstentions, counted as misses.

| Training → test | Eligible / all types | Unseen among eligible | Most common addition | Letter | Signed | Reversed | Signed correct among unseen |
| --------------- | -------------------: | --------------------: | -------------------: | -----: | -----: | -------: | --------------------------: |
| Brown → Brown   |       6,299 / 12,466 |                   969 |                17.2% |  17.9% |  22.5% |    14.4% |                   146 / 969 |
| Books → Books   |        3,143 / 6,634 |                   295 |                17.3% |  19.1% |  28.3% |    14.3% |                    53 / 295 |
| Brown → Wiki    |       7,939 / 17,457 |                 2,088 |                16.6% |  17.3% |  22.1% |    13.2% |                 224 / 2,088 |

Among the unseen targets, the available additions could produce only 431, 142
and 787 respectively. Letter alone recovered 132, 53 and 201. In Wiki row 78,
`were outclass… by` became `were outclassed by`. The most common addition to a
word ending in `s` was `ly`, with 106 pairs. After asking for the signed
positions, `ed` had 21 votes to 10 for `ly`. In Brown row 2516, `was wall… in`
became `was wallly in`. The correct `wallowing` requires five more letters. The
successful paired decision at the start of this report hid a genuine generation
problem.

### When to use the generated spelling

**Known** considers every longer training word with the visible prefix. It
prefers more matching signed positions, then more occurrences. **Combined**
switches to Signed whenever no known word matches either position. **Fallback**
switches only when Known has no unique winner. Its Letter control makes the same
switch with the position information removed from the generator.

| Test  | Known | Combined | Fallback with Letter | Fallback with Signed | Correct novel guesses / novel guesses with last method |
| ----- | ----: | -------: | -------------------: | -------------------: | -----------------------------------------------------: |
| Brown | 39.1% |    37.1% |                40.6% |                40.9% |                                               78 / 245 |
| Books | 50.7% |    49.0% |                52.1% |                52.5% |                                                32 / 81 |
| Wiki  | 32.5% |    31.1% |                34.3% |                34.5% |                                              120 / 423 |

Combined made too many new guesses. On Wiki it recovered 191 unseen targets but
got 110 fewer total answers right than Known. Fallback preserves all Known
decisions. It added 160 correct answers on Wiki, 120 unseen and 40 from ties
among known spellings. In the 555 slots where Known abstained, both generators
got 125 right, Signed alone got 35 right and Letter alone got 18 right. Much of
the improvement comes from the spelling pattern itself.

## Reproduction

Run from the repository root after [preparing the corpora](../corpus/README.md).
Omit `--wiki` to use only the smaller downloads.

```sh
python3 -m unittest ai.training.mass.test_mass
python3 -m ai.training.mass.run --split dev
python3 -m ai.training.mass.run
python3 -m ai.training.mass.run --details
python3 -m ai.training.mass.generate --split dev
python3 -m ai.training.mass.generate --wiki
```

The paired detailed output includes zero-based sentence indices, signed margins
and the counts of vote pairs. Within each comparison, `1` prefers the first
option, `−1` the second, and `0` ties. The Brown examples above use sentence
pairs 5528 and 2516 for `wallow`, 4878 and 4166 for `drummer`, and 4149 and 1803
for `redcoat`.
