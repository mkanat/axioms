# A surface grammar of the Voynich transcription

[Run the experiments](reproduce.md) · [How the training systems did](engines.md)
· [Writing without a prompt](writing.md) ·
[Recovering word divisions](spaces.md) ·
[Word order and changes of form](order.md) ·
[What the same methods recover from English](size.md) ·
[Which rules transfer to new words](english/constraints.md) ·
[Uncertain spaces and possible mistakes](uncertainty.md)

**We can learn how to assemble some new spellings, and use them to divide
previously unseen lines into words.** We can often tell which way two words went
together. We have very little ability to choose which words to write next. We
have no verified Meanings for the symbols.

The manuscript observations come from one [EVA transcription](../README.md). We
used the 4,130 running-text loci, with 35,069 word occurrences and 7,226
distinct spellings on the main reading. A locus is one recorded stretch of text.
A written line may end because the writer reached the edge of the page. We use
it as a Collection without assuming it is a sentence.

**Is that enough text?** We repeated the tests on five independent samples of
English with exactly the same number of words and the same line lengths. The
full word matrix admitted just 4–10 of 4,045 English lines per sample and two
Voynich lines. Even with six times as much English training material, it
admitted none of the 2,680 lines of eight words or more. These results tell us
how much evidence the rules require. They leave the extent of the underlying
grammar open. [Read the comparison](size.md).

**How much can we trust the spaces?** Of 1,121 single-sign words, 687 depend on
gaps already marked uncertain in the transcription. With every space erased, the
signs still indicate where recorded gaps tend to fall. We cannot conclude what
those gaps mean. The [sensitivity tests](uncertainty.md) also show that the
system can often detect an introduced change but rarely identify the original
sign with certainty. A missing witness alone gives no reason to correct the
manuscript.

## What did we give the program?

Each question below used training observations from other folios. The five
held-out groups together cover the running text once.

| What we supplied at test time                      | What we asked for                           | What came back                                                                                                                                       |
| -------------------------------------------------- | ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| No part of the target                              | New spellings                               | Of 1,000 proposals per group, 537 of 5,000 were confirmed. The frequency comparison found 148.                                                       |
| No part of the target                              | Three words in a row                        | Joining two observed pairs gave 127 confirmations in 5,000 proposals. Allowing exactly one proposed pair gave 45 in a separate 5,000.                |
| No part of the target                              | A new complete line of at least three words | No hits within the first 10,000 per rule and group. The full word matrix admitted two lines deeper in the search.                                    |
| Letters of a word in a bag                         | Its spelling                                | The original Collection solver found 1,340 sole correct answers among 3,428 unseen spellings whose letter bags were also new.                        |
| Letters of a line in order, with all spaces erased | All its word divisions                      | With training boundaries available, the system uniquely recovered 437 complete lines. In 52 of those it needed at least two different new spellings. |
| Two words, neither order seen                      | Which goes first                            | The two-sign comparison was right 60.5% of the time on 14,897 placements of known words, giving a tie half credit.                                   |
| All words of a line, unordered                     | Their full order                            | The same comparison found 59 sole correct answers among 1,616 eligible bags of four to eight words.                                                  |
| First five words                                   | The rest of the line                        | On the 3,348 lines that continued, the original continuation engine recovered a complete ending once. It was one word.                               |

The numbers have different denominators and different hints. In particular,
recognizing a line, dividing an existing stream and selecting that line without
any prompt are three different achievements.

The completion failure has a specific cause. Of the 3,017 Voynich endings longer
than one word, 1,273 used known words from the fifth word onward. Just 47 had
every contact, including End, somewhere in training. **Zero** had all the
observations required by the continuation engine's pair walk. Even perfect
choices within that rule would miss every one. On the next word alone, repeated
alignment earned 1.68% against 2.45% from always proposing the most frequent
training word.
[Which endings were possible?](size.md#could-the-engine-have-made-the-right-choice)

## An actual construction

Withhold folio 111. Remove every space from `f111r.14`. Give the program this
string alone.

```text
dchedaroteeylcheyykeeeosaiinshearoteedytedamoteeypchedeychedylchedy
```

In the training text `dche` occurred before `y`. The part `ain` occurred before
both `y` and `dar`. Align the two beginnings on `y`, then try the same exchange
before `dar`.

|        | `y`               | `dar`                  |
| ------ | ----------------- | ---------------------- |
| `ain`  | `ainy` on f87v.14 | `aindar` on f82v.30    |
| `dche` | `dchey` on f8r.15 | **`dchedar` proposed** |

There were 748 such witnesses at this cut. Every pair of positions and every
consecutive triple in the proposed spelling had also occurred, including
positions from the word boundaries. Three other spellings of this line were
constructed in the same way.

| New spelling | A best division | Supporting inner joins | Rank among new spellings |
| ------------ | --------------- | ---------------------: | -----------------------: |
| `dchedar`    | `dche + dar`    |                    748 |                    1,615 |
| `ykeeeos`    | `ykee + eos`    |                    563 |                    3,465 |
| `tedam`      | `te + dam`      |                    525 |                    4,043 |
| `pchedey`    | `pched + ey`    |                    683 |                    2,097 |

Use the known spellings and the first 10,000 proposals. There are
**5,909,746,811,904** ways of dividing the string using these forms. Compare the
last two signs of each word with the first two of the next. For instance, `ar`
followed by `ot` across a space occurred 105 times, including `ychear otchal` on
f3v.5. Compare divisions by their weakest supported boundary, then the next
weakest, using the [ordering experiment's comparison](../../ordering/README.md).
There is one winner across all 48 possible word counts.

```text
dchedar oteey lchey ykeeeos aiin shear oteedy tedam oteey pchedey chedy lchedy
```

Every division agrees with the transcription. The alternatives included
`d chedar` and `ted am`. This is a selected example. Giving the continuation
engine just the first five words of the same line made it predict End.

**The same rule can spoil a correct answer.** On `f14r.3` the original inventory
gives `ydaiin olchy kchor daiin olol`. Adding the proposals changes it to
`ydaiin olch yk chordaiin olol`. Across all 4,130 lines, the additions gained
178 unique recoveries and lost 100. The net change in individual words recovered
at both boundaries was just seven. See the
[paired comparisons and the independent check](spaces.md).

The number of possible divisions depends heavily on the shortest words. In a
[follow-up test](spaces.md#what-if-we-apply-the-restriction-to-every-line) we
excluded one-sign words from every proposed division. Complete lines recovered
rose from 437 to 659 of 4,130. Individual words recovered fell from 19,216 to
18,533. All five English samples lost complete lines under the same restriction.
This was an exploratory choice after looking at the data.

## What kind of grammar have we got?

A compact description uses three levels of the same operation.

1. **Signs within a word.** Align on an EVA unit or a boundary and ask what can
   occur at each signed displacement. Of 5,359 occurrences of `q`, 5,326 begin a
   word and 5,234 have `o` immediately after them. Of 5,830 occurrences of `n`,
   5,763 end a word. These are separate counts with exceptions.
2. **Parts of words as Collections.** Align on a shared part, exchange whole
   parts as above and check the internal placements. Once constructed, a
   spelling can participate as a Mass. It contributes no new observations.
3. **Words and their surroundings.** Read the whole word or open it to inspect
   the parts nearest the gap. Join compatible Collections, such as `okar or` and
   `or aiin`, on the shared `or`. In one split we had to construct `okar or`
   first. The resulting triple was the 33rd proposal on its list and appeared on
   the withheld f95v2.3. [Read the witnesses](writing.md).

The choice of unit matters. A word ending in `dy` followed by one beginning in
`qo` occurs 1,926 times. Uniformly rearranging the very same words within each
line gives an expectation of 1,101. For `in` followed by `qo` the result goes
the other way, 375 against 688. A word ending in `am` occurs at the end of the
line 500 times against 80 expected. [Position counts](results/profile.tsv)

The observations support a grammar of **forms and placements**. They are
compatible with several explanations, including writing conventions, layout,
repetition and the transcription's choices of signs and spaces. A shared
position can suggest a relationship between Meanings. There are no independent
readings here with which to identify concepts, assign names to grammatical
categories or verify that an invented line says anything.

## What came from the paper?

- [Similarity from Symbols](../../../symbols.md) supplies Mass, Meaning,
  Mobility, signed positions, alignment on different origins, Collections and
  the idea of reusing an alignment at another level. The
  [direct matrix experiment](writing.md) uses the repository's original
  observation code.
- The [existing training systems](engines.md) already implement particular ways
  to join parts, compare witnesses, group origins, make substitutions, continue
  a prefix and find spaces. We ran those implementations on EVA. No English
  vocabulary, dictionary, model weights or outside grammar enters.
- We also [tested extensions](rules.md). Counting three-corner witnesses, the
  proposal budgets, looking at two signs on opposite sides of a space, and
  [voting by excess over rearrangements](order_plan.md) are experimental
  decisions. The last of these contributes to the 83.7% mean ordering rank
  discussed [here](order.md). That number is a rank among permutations. It would
  greatly overstate exact recovery. The 437 divisions above use the two-sign
  comparison without the rearrangement vote.

## Does it matter whether the symbols are letters or words?

Yes. Hold the entire line fixed as the row. Require a witness for every signed
position. Of the same 4,045 withheld lines of at least three words, **3,449 pass
as EVA units with the spaces removed, 3,322 as EVA units including spaces, and
two as whole words**. The letter matrix often admits the words in reverse order
too. [Same lines at three scales](writing.md#the-same-lines-at-three-scales)

Requiring every signed word position allows 4.38 billion new complete lines
across the five searches, yet excludes almost every real one. Of those 4,045,
only 1,160 even consist entirely of words seen in training.

The smaller Masses bring their own problem. On 594 complete lines, the observed
vocabulary alone lets us put back the spaces at least a million ways, including
the recorded division. No matched English line had this property.
[Short words account for much of the ambiguity](spaces.md#how-many-alternatives-were-there).
The main open question is which Collections can stand in for a whole word while
retaining enough evidence to decide among their placements.

## Try it

After [downloading the pinned transcription](reproduce.md) run these from the
repository root. The first two use the same held-out group. The command can
regenerate a needed list from training alone if no saved predictions exist.

```sh
python3 -m ai.training.voynich.construct.show --locus f111r.14
python3 -m ai.training.voynich.construct.show --locus f14r.3
python3 -m ai.training.voynich.construct.show --panel s2 --triple okar or aiin
python3 -m ai.training.voynich.construct.show --prefix dchedar oteey lchey ykeeeos aiin
```

[Experimental design](plan.md) · [Run and audit everything](reproduce.md) ·
[Earlier pilot](../grammar.md) · [Experiment tracker](../../README.md)
