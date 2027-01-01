# A surface grammar of the Voynich transcription

[Run the experiments](reproduce.md) · [How the training systems did](engines.md)
· [Writing without a prompt](writing.md) ·
[Recovering word divisions](spaces.md) ·
[Word order and changes of form](order.md) ·
[What the same methods recover from English](size.md) ·
[Which rules transfer to new words](english/constraints.md) ·
[From Mobility to Similarity](similarity.md) ·
[Testing the reciprocal cycle](reciprocity.md) ·
[Which positions occurred together?](conditional/README.md) ·
[Uncertain spaces and possible mistakes](uncertainty.md)

**We can learn how to assemble some new spellings, and use them to divide
previously unseen lines into words.** Ordinary letter chains
[do both better](#ordinary-methods-do-better) on this manuscript. We can often
tell which way two words went together. We have very little ability to choose
which words to write next. We have no verified Meanings for the symbols.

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
signs still indicate where recorded gaps tend to fall, as
[others have also found](#what-the-spaces-mean). We cannot conclude what those
gaps mean. The [sensitivity tests](uncertainty.md) also show that the system can
often detect an introduced change but rarely identify the original sign with
certainty. A missing witness alone gives no reason to correct the manuscript.

## What did we give the program?

Each question below used training observations from other folios. The five
held-out groups together cover the running text once.

| What we supplied at test time                      | What we asked for                           | What came back                                                                                                                                                                                                                       |
| -------------------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| No part of the target                              | New spellings                               | Of 1,000 proposals per group, 537 of 5,000 were confirmed. An [ordinary letter chain](writing.md#does-an-ordinary-letter-chain-do-as-well) found 693.                                                                                |
| No part of the target                              | Three words in a row                        | Joining two observed pairs gave 127 confirmations in 5,000 proposals. Allowing exactly one proposed pair gave 45 in a separate 5,000.                                                                                                |
| No part of the target                              | A new complete line of at least three words | No hits within the first 10,000 per rule and group. The full word matrix admitted two lines deeper in the search.                                                                                                                    |
| Letters of a word in a bag                         | Its spelling                                | The original Collection solver found 1,340 sole correct answers among 3,428 unseen spellings whose letter bags were also new.                                                                                                        |
| Letters of a line in order, with all spaces erased | All its word divisions                      | With training boundaries available, the system uniquely recovered 437 complete lines. In 52 of those it needed at least two different new spellings. An [ordinary sign chain](spaces.md#ordinary-methods-do-better) recovered 1,205. |
| Two words, neither order seen                      | Which goes first                            | The two-sign comparison was right 60.5% of the time on 14,897 placements of known words, giving a tie half credit.                                                                                                                   |
| All words of a line, unordered                     | Their full order                            | The same comparison found 59 sole correct answers among 1,616 eligible bags of four to eight words.                                                                                                                                  |
| First five words                                   | The rest of the line                        | On the 3,348 lines that continued, the original continuation engine recovered a complete ending once. It was one word.                                                                                                               |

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

### Ordinary methods do better

**Exchanging parts is not the best way to find new Voynich spellings.** Counting
which sign follows the previous three did better in every group. On English
samples of the same size the exchange did better, 207–224 against 108–135.
Ranking the exchange's own proposals by the letter chain found 741 in Voynich,
the most of any method we tried.
[The comparison](writing.md#does-an-ordinary-letter-chain-do-as-well)

**Comparing divisions by their weakest boundary is not the best way to restore
the spaces.** Treat the space as one more sign, and count which sign follows the
previous three. This recovers 1,205 of the 4,130 complete lines, against
our 437. It needs no list of words. On English a chain like this recovers
2,441–2,563 lines, against our 929–1,044.
[The comparison](spaces.md#ordinary-methods-do-better)

**What lost was our choice of rules.**
[Similarity from Symbols](../../../symbols.md) supplies the alignments and the
signed positions. It does not say to rank a new spelling by its number of
witnesses, or to judge a division by its weakest boundary. Our experiments
[added those rules](#what-came-from-the-paper). The letter chains are standard
outside methods, which we used only for comparison. So these tests show that our
rules are not the best way to use the signs. They do not test the paper's
account of Mobility.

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
constructed in the same way. Neither [the exchange](#constructing-new-spellings)
nor
[the check on every pair of positions](#requiring-a-witness-for-every-position)
is new. Kunegis published the same count of witnesses for predicting links in
networks, and Riseman and Hanson used a similar table of positions to correct
spelling.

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
This way of comparing is [already known](#dividing-and-ordering) in operations
research. There is one winner across all 48 possible word counts.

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
   5,763 end a word. These are separate counts with exceptions. D'Imperio
   described the pattern for `q` in 1978, and Stolfi described both in 1997.
   [Earlier word grammars](#the-shapes-of-voynich-words)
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

These relationships were [discovered before us](#which-word-follows-which).
Currier reported in 1976 that words ending in `y` are often followed by `qo`.
Smith and Ponzi measured both the excess after `y` and the shortage after `n`
in 2019. Stolfi noted in 2000 that `m` is unusually common at the end of a line.
Rozanova and Temerev also compare to rearrangements within each line, using
random samples. We calculate the expected counts exactly.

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
  proposal budgets, looking at two signs on opposite sides of a space, comparing
  divisions by their weakest boundary, and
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

## Related Works

_This section was written by Claude Opus 5.6, based on its own search of the
literature. "We did not find" means just that. It isn't proof that nobody has
done it before. Several of the 2026 works are preprints that have not been peer
reviewed._

### The Shapes of Voynich Words

Our counts for `q` and `n` confirm things that were already well known.
[D'Imperio](https://archive.org/details/DTIC_ADA070618) (1978, Section 4.4.1)
says that the symbol we call `q` is almost always followed by `o`, and rarely
seen except at the beginning of words.
[Stolfi](http://www.voynich.nu/hist/stolfi/prefix-midfix-suffix.html) wrote in
1997 that "as we all know" `q` nearly always begins a word and `n` nearly always
ends one.

There are many earlier grammars of Voynich words.

- [Stolfi's grammar](http://www.voynich.nu/hist/stolfi/grammar.html) (2000)
  covers over 96.5% of the words in the text. Stolfi points out the weakness of
  letting parts combine freely. `daiin`, `qokeedy` and `qokaiin` are all common,
  while `deedy` hardly exists. Our exchange has the same weakness.
- [Zattera](https://ceur-ws.org/Vol-3313/paper10.pdf) (2022, Table 2) compares
  several grammars by how many of the spellings they generate are real. The best
  balanced one generates 3,110 spellings, of which 1,113 occur. Those were
  counted in the same text used to design the grammar. Our 537 of 5,000 counts
  only new spellings found on withheld folios, so the two rates can't be
  compared directly.
- [Timm](https://arxiv.org/abs/1407.6639) (2014) predicts that particular
  spellings should exist because similar ones do.
- [Kummervold](https://arxiv.org/abs/2612.17262) (2026) tests a word grammar on
  unseen pages. It accepts 98.3% of the recurring vocabulary there. This
  measures which words are allowed, and does not propose new ones.

### Which Word Follows Which

The relationship between the end of one word and the beginning of the next is
also an earlier discovery. [Currier](http://www.voynich.nu/extra/curr_main.html)
reported in 1976 that, in one section of the manuscript, words ending in `y` are
followed about four times as often by words beginning with `qo`. Currier also
found a symbol that comes at the end of a line 85% of the time, and called the
line "a functional entity".
[Stolfi](http://www.voynich.nu/hist/stolfi/grammar.html) (2000) says that `m` is
"inordinately common at the end of lines".

[Smith and Ponzi](https://doi.org/10.1080/01611194.2019.1596998) (2019) compared
every such pair of signs to what we would expect if the words were in random
order.
[Feaster](https://griffonagedotcom.wordpress.com/2020/08/24/ruminations-on-the-voynich-manuscript/)
(2020) did so for longer combinations. Their results go in the same direction as
ours. The numbers differ in part because we rearrange words only within their
own lines, and each of us treats uncertain spaces and short words differently.

| Contact        | Source          | Observed | Expected | Ratio |
| -------------- | --------------- | -------: | -------: | ----: |
| `y` then `q`   | Smith and Ponzi |    3,479 |    1,964 |  177% |
| `dy` then `qo` | Feaster         |    1,882 |          |  214% |
| `dy` then `qo` | Ours            |    1,926 |    1,101 |  175% |
| `n` then `q`   | Smith and Ponzi |      387 |      796 |   49% |
| `in` then `qo` | Ours            |      375 |      688 |   55% |

[Reddy and Knight](https://aclanthology.org/W11-1511/) (2011) tested both of our
main observations about word order on withheld text. The end of one word helps
to predict the beginning of the next. The whole word hardly helps at all.
Knowing the previous word raised their next-word accuracy from 2.30% to 2.50% in
the part of the manuscript known as Voynich B. For English it went from 4.72% to
11.9%.

[Rozanova and Temerev](https://arxiv.org/abs/2608.17096) (2026) is the closest
work to ours that we found. They use the same transcription and compare it to
other texts cut to the same number of words and the same line lengths. They find
that the signs on either side of a space carry more information in Voynich than
in any of their prose controls, while whole words carry less. Looking at two
signs on each side added only about a fifth to what one sign told them. We also
get most of our evidence from the nearest sign. One sign on each side picks the
right order of two known words 57.8% of the time, and two signs 60.5%.
[Both comparisons](results/orient.tsv)

### What the Spaces Mean

Others have already shown that the signs predict the spaces.

- [Feaster](https://griffonagedotcom.wordpress.com/2020/08/24/ruminations-on-the-voynich-manuscript/)
  gives rules based on the neighboring signs that restore the spaces with
  slightly over 95% accuracy. Each gap is scored separately, on the text from
  which the rules came.
- Rozanova and Temerev predict spaces on withheld quires from just the two signs
  around them. They also erase every space and find recurring units in what is
  left. Those units cross 2.5% of the certain spaces and 20.3% of the uncertain
  ones. We found the same kind of difference between
  [certain and uncertain spaces](uncertainty.md).
- [Zhang and Sheng](https://arxiv.org/abs/2610.34499) (2026) show that the
  uncertain spaces fall where the surrounding signs leave the choice open.
- An unreviewed [web project](https://voynich.rfox.eu/site/d/docs/FACTS.html)
  (2026, entry I372) restores spaces from two signs on each side, learning from
  half of the pages at a time. It recovers 74.4% of whole words. That is more
  than the 55% from our own divider, and close to the 77% from the
  [ordinary sign chain](spaces.md#ordinary-methods-do-better) we compared it to.

None of these reports how many complete lines come out right. We did not find an
earlier attempt to recover the complete division of a Voynich line, or a count
of how many divisions are possible.

### Constructing New Spellings

**Our exchange rule is not new.** Draw a line from each left part to every right
part it has been seen with. Our score for a new spelling is then the number of
three-step paths between its two halves.
[Kunegis](https://arxiv.org/abs/1412.6073) (2015, Section 6.2) uses exactly this
count to predict missing links in networks. The idea that parts sharing one
context may share others goes back to
[Harris](https://doi.org/10.1080/00437956.1954.11659520) (1954). Harris also
proposed testing it on data that had been set aside.
[Clark and Eyraud](https://jmlr.org/papers/v8/clark07a.html) (2007) describe the
languages in which a single shared context would be proof.

Others have used similar exchanges to predict new words and phrases.

- [Fam and Lepage](https://ceur-ws.org/Vol-1815/paper5.pdf) (2016) fill in the
  gaps in tables of related words from the Gospel of Matthew, and look for the
  results among the new words of Luke. They do this in 12 languages.
- [Gosme and Lepage](https://aclanthology.org/2011.jeptalnrecital-long.25/)
  (2011) show that most unseen sequences of three words can be rebuilt from
  three sequences that were seen.
- [Rasooli and coauthors](https://aclanthology.org/P14-1127/) (2014) recombine
  parts of words, rank the results using groups of three letters, and check them
  against withheld text in seven languages. This is the most similar complete
  procedure.

### Requiring a Witness for Every Position

Riseman and Hanson
[corrected spelling with a similar matrix](https://doi.org/10.1109/t-c.1974.223971)
in 1974. For each pair of positions in a word, they recorded only whether each
pair of letters had ever occurred there. They used absolute positions in words
of a fixed length, where we use the distance between two signs.
[Kukich](https://doi.org/10.1145/146370.146380) (1992) describes how the missing
pairs show where an error is, and how the remaining positions suggest the
correction. That is essentially our [substitution test](uncertainty.md).

Their results were much better than ours. With three positions at a time, they
detected 98.6% of errors in six-letter words and corrected 62.4%. We recovered
almost none. They had a dictionary of complete words, while we worked on whole
lines without spaces. So our failure tells us about this text and this setup. It
does not show that the method can't correct errors.

[Montanari](https://doi.org/10.1016/0020-0255(74)90008-5) (1974) explains why
the matrix allows so many lines that nobody wrote. Checking a set of rows two
positions at a time will always allow at least the original rows, and usually
others.
[Guthrie and coauthors](http://www.lrec-conf.org/proceedings/lrec2006/pdf/357_pdf.pdf)
(2006) show that the opposite problem, real text that has no witness, persists
in collections thousands of times larger than ours.

### Dividing and Ordering

Comparing two choices by their weakest link, then by the next weakest, is known
in operations research as a _lexicographic bottleneck_ problem.
[Della Croce, Paschos and Tsoukiàs](https://doi.org/10.1016/S0167-6377(99)00013-9)
(1999) apply it to finding paths. We did not find it used to divide text into
words or to put words in order.

[Fourtassi and coauthors](https://aclanthology.org/W13-2601/) (2013) measure how
many ways a known vocabulary can divide a sentence once the spaces are gone.
They find English less ambiguous than Japanese, much as we found it less
ambiguous than Voynich. [Goodman](https://aclanthology.org/P96-1024/) (1996)
showed, for parsing, that the method which gets the most complete sentences
right is not the one which gets the most individual parts right. We saw the same
when we excluded one-sign words.

Recovering a sentence from an unordered bag of its words was a test used by
[Brown and coauthors](https://aclanthology.org/J90-2002/) (1990). They recovered
24 of 38 short English sentences exactly, using a language model built from
other text.

[Hauer and Kondrak](https://aclanthology.org/Q16-1006/) (2016) solve anagrams in
the Voynich manuscript, but for a different purpose. They look for words of a
known language. We only try to recover the EVA spelling.
[Alhashemy](https://doi.org/10.5281/zenodo.24640454) (2026) comes closer, by
testing whether pairs of neighboring signs prefer a withheld word to random
rearrangements of it. They usually do.

### Other Undeciphered Writing

The Indus script has been studied in the most similar way.
[Rao and coauthors](https://doi.org/10.1073/pnas.0906237106) (2009) learned
which signs follow which, and generated new inscriptions.
[Yadav and coauthors](https://doi.org/10.1371/journal.pone.0009506) (2010)
withheld a fifth of the texts at a time and restored signs that had been
removed. Their 74% means that the right sign was in a list of likely candidates,
so it should not be compared to our counts of sole correct answers. They note
that some generated texts occur in the collection, without saying how many.

An
[earlier study](https://www.harappa.com/sites/default/files/pdf/indus-texts.pdf)
by some of the same authors (2008) divided the longer Indus texts into smaller
units. They left out signs that appear alone, because those might split up
larger units. We ran into the same problem with one-sign words.

Critics of that work give a good reason to be careful with ours.
[Farmer, Sproat and Witzel](https://www.safarmer.com/fsw2.pdf) (2004) point out
that regular sign positions appear in nearly all systems of symbols, including
those that don't record speech.

### Is There Meaning in the Manuscript?

This is still disputed.
[Montemurro and Zanette](https://doi.org/10.1371/journal.pone.0066344) (2013)
find that words are distributed through the manuscript as they are in real
languages. [Gaskell and Bowern](https://ceur-ws.org/Vol-3313/paper4.pdf) (2022)
asked people to write gibberish, and found that the manuscript resembles it more
than it resembles meaningful text.
[Timm and Schinner](https://doi.org/10.1080/01611194.2019.1596999) (2020)
propose that the writer kept copying and changing earlier words. Our results are
compatible with either side.

### What Appears to Be New

We did not find these in any earlier work:

- Proposing a ranked list of new Voynich spellings, and counting how many appear
  on withheld folios. The same goes for pairs, triples and lines.
- Recovering the complete division of Voynich lines from which every space has
  been erased, along with exact counts of the possible divisions.
- Recovering the full order of a Voynich line, or the spelling of an unseen
  word, from an unordered bag.
- Applying the same position matrix to signs and to whole words on the same
  lines of the manuscript.

The parts of the method are mostly known. What we have added is putting them
together and testing them on text that was held back.
