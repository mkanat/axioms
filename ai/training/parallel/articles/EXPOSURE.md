# Could a visible or trained Mass supply each word?

This supplementary diagnostic was specified after the main plan was frozen and
some earlier-row results were known. It cannot change any generator. It
separates two causes of an unfamiliar continuation. An individual word may have
been unseen in training, or a new arrangement may use entirely familiar words.

Work on the screened requests. Retain case-folded alphabetic tokens for the word
tests, using the same convention as [sequence novelty](words/README.md). For
each target, ask whether each individual word occurs anywhere in the training
vocabulary and whether it appears within the 16 preceding paragraphs or the
visible opening. Check the first six positions or End and the entire remaining
paragraph separately. Also test whether the prompt contains **every** required
spelling with punctuation and numbers retained. Repetition within a target is
allowed, so the test requires only one occurrence of each spelling.

An answer made only from visible positions cannot supply an absent token. A
direct continuation drawn wholly from training cannot supply a word missing from
its vocabulary. If a required word is absent from **both** sources, none of
these procedures can recover the complete original wording. Enforce those
implications in [exposure.py](exposure.py). A positive availability test is an
upper bound. It need not imply any procedure actually proposes the sequence.

Report how many requests and articles meet each condition, exact successes by
source, and how many distinct articles support those successes. Count separately
the sequence-novel cases for which every individual word was observed in
training. As in the main study, absence in a particular corpus or prompt leaves
open what another source could provide.

## Six positions or End

Each method column counts exact author recoveries on the test split. The groups
overlap. `visible_all` requires every token apart from End to be in the visible
prompt. The `unknown` groups ask about alphabetic words alone. `unknown_both`
requires the **same** needed word to be absent from both sources. In
`unknown_training_visible_words`, the prompt has every word and training lacks
at least one. The `new_sequence_known_words` subset has an unfamiliar
combination of words that are all individually present in training.

| Case                           | Requests | Pages | agreement |   two | whole12 | together |
| ------------------------------ | -------: | ----: | --------: | ----: | ------: | -------: |
| all                            |   26,900 | 3,797 |     5,591 | 5,628 |   1,934 |    5,877 |
| new_sequence                   |    9,147 | 2,019 |       611 |   611 |       0 |      588 |
| new_sequence_known_words       |    8,871 | 1,993 |       596 |   596 |       0 |      573 |
| unknown_both                   |      211 |    72 |         0 |     0 |       0 |        0 |
| unknown_prompt                 |   11,597 | 2,637 |         0 |    26 |     210 |      170 |
| unknown_training               |      390 |    99 |        93 |    93 |       0 |       93 |
| unknown_training_visible_words |      155 |    31 |        93 |    93 |       0 |       93 |
| visible_all                    |   13,001 | 1,924 |     5,591 | 5,602 |   1,685 |    5,687 |
| with_word                      |   25,598 | 3,674 |     5,126 | 5,163 |   1,388 |    5,364 |

Only 13,001 of 26,900 targets had every spelling available in the prompt.
Agreement recovered 5,591 of these, about 43%. Where at least one word was
missing from the prompt, the direct whole answer recovered 210 and the combined
rule recovered 170. Conversely, a word absent from training did not prevent
using it when it was visible in the article. Agreement made 93 such recoveries
across 11 articles. The [reciprocal test](reciprocal/README.md) excludes the
entire earlier article in its definition of a missing word. Here the prompt has
only the last sixteen complete paragraphs and the new opening, so a word earlier
on the page can count as unavailable here.

Of the 611 unfamiliar word sequences recovered by agreement, 596 used words
already present individually in training. The remaining 15 involved a word not
available there. The authors' 211 continuations with a word missing from both
inventories were out of reach.

## Whole remainders

| Case                           | Requests | Pages | origin_moved | vote_copy | vote_both |
| ------------------------------ | -------: | ----: | -----------: | --------: | --------: |
| all                            |   26,900 | 3,797 |        2,608 |     2,373 |     3,547 |
| new_sequence                   |   15,101 | 2,616 |          396 |         0 |       384 |
| new_sequence_known_words       |   14,355 | 2,534 |          388 |         0 |       376 |
| unknown_both                   |      518 |   151 |            0 |         0 |         0 |
| unknown_prompt                 |   16,047 | 3,019 |            0 |         0 |         0 |
| unknown_training               |      900 |   193 |           29 |        17 |        32 |
| unknown_training_visible_words |      199 |    25 |           29 |        17 |        32 |
| visible_all                    |    8,586 | 1,291 |        2,608 |     2,373 |     3,547 |
| with_word                      |   25,672 | 3,677 |        2,607 |     1,911 |     3,085 |

The visible ceiling falls to 8,586 complete remainders. Voting among unchanged
and transferred earlier endings recovered 3,547 of those, about 41%. Of 384
successful new sequences, 376 were composed entirely of words previously seen in
training.

See the [development](results/dev.exposure.tsv) and
[test](results/test.exposure.tsv) tables for each numerator's article count and
additional controls. These inventories measure spelling alone. They cannot
identify whether a word appeared with the same Meaning or whether its required
relative positions were previously observed.

## A name missing from training

Try this shortened pair from
[Koumala, Queensland](https://en.wikipedia.org/?curid=39922703), test rows
867984 and 867985. The latter stops after position seven.

```sh
printf '%s\n' \
  'The neighbourhood name Inneston comes from the Inneston railway station, which was named by the Queensland Railways Department.' \
  'The neighbourhood name Karremal comes from the' |
  python3 -m ai.training.parallel.articles.suggest --emit agreement
```

The result is `Karremal railway station , which was`. It matches the author in
every position. The case-folded Mass `karremal` occurred in none of the four
training vocabularies. The article supplied it in the opening. The entire
earlier paragraph puts Inneston's naming in November 1911. The new one puts
Karremal's naming in December 1920. Carrying the old date forward would yield an
error even though the transfer worked through the next six positions.

Of the 93 correct agreement answers containing an unfamiliar word, 59 came from
[one article’s bibliography](https://en.wikipedia.org/?curid=240540). Only 15 of
the 93 had a word sequence absent from both training and the visible article.
Those 15 came from five articles. This example therefore illustrates a
possibility with little independent evidence about prevalence.

Excerpts shortened and tokenized from English Wikipedia contributors, November
2023, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
