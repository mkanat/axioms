# When one change calls for another

Give the writer just **Tom's wife is three**. It finds a training row with one
different word at the start. Follow what happens if that word changes.

| Step                                    | Utterance                                         |
| --------------------------------------- | ------------------------------------------------- |
| Earlier English row                     | My wife is three years younger than I am.         |
| Keep the rest                           | Tom's wife is three **years younger than I am.**  |
| Change words that move with the opening | Tom's wife is three **years younger than he am.** |
| Change the origin again                 | Tom's wife is three **years younger than he is.** |

In other pairs of utterances, changing `my` to `Tom's` went with changing `I` to
`he` in **10 of 13** matching positions. The writer made that change. It then
used `I` → `he` as the next origin. In **167 of 254** positions `am` became
`is`. This repaired an error the first change introduced. The last line exactly
recovered the held-out wording. Both the
[earlier row 2764813](https://tatoeba.org/en/sentences/show/2764813) and the
[test row 7736984](https://tatoeba.org/en/sentences/show/7736984) are from CK.

The whole utterance was absent from training. Its last five words appeared
together in six other rows, including
[CK's 4015112](https://tatoeba.org/en/sentences/show/4015112) about a
girlfriend. The [drum example](indirect.md#when-the-new-origin-stops-a-change)
shows the same procedure producing an ending whose words never appeared together
in that order.

This example shows the recursion particularly well. It was rare. Moving the
origin again changed 279 endings in 94,693 trials. It recovered 14 and spoiled
five. Of the 50,794 prompts whose source and target had different known owners
and IDs at least 100 apart, the additional step recovered 11 and spoiled three.
When we [removed all of CK's training rows](indirect.md), the extra step
recovered only two more of CK's 28,434 test endings and spoiled none. In a
[follow-up by owner and training source](concentration.md), **all 14 gains and
all five losses** in the full study involved just three owner IDs, CK, CF and
CH. The gains came from 14 different training components.

The bigger effect came from carrying **one opening change** forward. Keeping the
same source rows, we recovered **7,048 whole endings** with the change and
**5,883** by copying. These sentences often came in closely related families.
[How much depended on repeated forms, names and contributors?](controls.md)

## Try it

From the repository root, first
[prepare the English rows](../corpus/tatoeba.md). Run `observe` with `--build`
the first time to create the shared index. The changes are explicit counts
derived from the English training text.

```sh
python3 -m ai.training.corpus.tatoeba
python3 -m ai.training.utterances.observe --build
python3 -m ai.training.utterances.changes
python3 -m ai.training.utterances.run "Tom's wife is three" "Tom's family is happy" "She told us an"
```

Try a short opening. The output shows the source's Tatoeba ID and owner, the
proposed endings and the votes for changes. Add `--controls` to see other
choices. If no row matches, the command tries
[nearest](../completion/README.md). The tables score that fallback separately.
The other two prompts above come from
[CK's 2044943](https://tatoeba.org/en/sentences/show/2044943) and
[CK's 314071](https://tatoeba.org/en/sentences/show/314071).

The examples here and on the linked reports use Tatoeba sentences
([CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/)). We tokenized
them, folded case and restored case and spacing for display. The proposed
continuations are experiments with those rows.

To try the later combination of
[signed position checks](position-checks.md#try-the-combined-writer), use the
same training data.

```sh
python3 -m ai.training.utterances.writer "Tom's family is happy" "Everybody knows who you"
```

On the second prompt it finds
[CK's 2891171](https://tatoeba.org/en/sentences/show/2891171),
`Everybody knows who Tom is.` When `Tom` changed to `you`, `is` became `are` in
226 of 401 positions. This gives `Everybody knows who you are.`, as in
[CK's 3515183](https://tatoeba.org/en/sentences/show/3515183).

## Learn from two positions

[Similarity from Symbols](../../symbols.md) supplies the positions, the
direction from Start, alignment by Mass and the idea of changing origins. Here
we compare two positions **in the same pair of rows**. The voting, cutoffs and
choice of source are our experiments.

1. Take English rows of 4–12 words ending in a period, question mark or
   exclamation point. Every earlier token must start with a letter or digit.
   Keep apostrophes and hyphens within words. Fold case and count a repeated row
   once. This leaves 1,301,598 rows.
2. Pick two word positions `i < j`. Group rows that match everywhere else from
   Start through the final punctuation. Discard a group with more than eight
   distinct rows to limit the combinations from very open positions. Record all
   pairs in each remaining group. Repeat for every pair of positions. There were
   4,029,540 cases before choosing the direction.
3. If the words at `i` differ, write their change as `x` → `y`. Observe the
   corresponding words `u` → `v` at `j`. Also read the rows in reverse order to
   observe `y` → `x` and `v` → `u`. **Count unchanged words too.** If one row
   pair keeps the same spelling at several positions, it can contribute several
   votes. The main comparison pools positive distances.
4. For a given `x`, `y` and `u`, require at least two votes for `v` and strictly
   more than all other alternatives combined. This yielded 90,846 directed
   changes and 168,428 decisions to keep a word. Call the decision reciprocal if
   starting at `y` → `x` and `v` also selects `u`. There were 47,782 reciprocal
   changes and 150,714 reciprocal decisions to keep a word.

For example, changing `Tom` to `Mary` went with `he` → `she` in 6,554 of 6,562
positions. Going the other way gave 6,554 of 7,555. These are observed
regularities among the writers of this collection. Assigning the appropriate
reference in a new sentence can require information absent from those positions.

## From an opening to an ending

Take every training row with a simple opening of the given length that differs
in **exactly one** visible word. Use the same ending-mark and word restrictions
as above. Allow up to 12 words in the whole row and require at least one after
the cut. An unknown prompt word prevents this procedure from answering.

The different word tells us the exchange `x` → `y` needed to obtain the prompt.
Rank it by the sum of votes for all its reciprocal decisions, including
decisions to keep a word. Break ties by earliest training row. Thus selecting
the source can use evidence of what has moved together without inspecting which
particular ending it would produce. A zero score still permits copying.

For each following word `u` in that row, look up the majority for this exchange.
With no majority, keep `u`. Keep the punctuation and the position of End. The
primary rule (`oneway`) applies each decision from the same origin. The
recursive rule (`walk`) gives the latest changed word priority as the next
origin. If it has no decision, consult the opening again.

No reference answer, length, output vocabulary shortlist, word class, dictionary
or translation link enters this procedure. Requiring a simple row with at least
one unshown word favors this kind of completion.

## What came after four words?

We used a [separate development split](design.md) before scoring the test. Of
203,203 test rows, 149,876 met the simple utterance condition with at least five
words. Take one per linked component, then one per distinct four-word opening.
This left 94,693 prompts. Links include shared translations and matching
normalized text. Training and test share no component. Writers can still repeat
a template across components.

These are exact first choices with abstentions counted as misses. The first two
words column uses the 73,266 references long enough to supply them. Words alone
removes a final mark. Entire includes punctuation.

| Rule                                        | Answered | Next word | First two words | Words alone | Entire |
| ------------------------------------------- | -------: | --------: | --------------: | ----------: | -----: |
| Close                                       |   94,607 |    28,358 |           8,625 |       3,187 |  3,001 |
| Nearest                                     |   94,534 |    23,863 |           5,628 |       4,699 |  4,333 |
| Copy chosen ending                          |   82,513 |    18,926 |           5,741 |       5,922 |  5,883 |
| Majority forward                            |   82,513 |    20,009 |           6,566 |       7,088 |  7,048 |
| Move origin again                           |   82,513 |    20,009 |           6,566 |       7,097 |  7,057 |
| Majority forward, then Nearest if no source |   94,534 |    22,037 |           6,939 |       7,464 |  7,395 |

**The best next word and the best whole utterance came from different choices.**
Close recovered 29.95% of next words. Majority forward with fallback recovered
23.27%. For the complete ending they recovered 3.17% and 7.81% respectively.
Close and Nearest use the same English position index with a limit of 16 tokens.
The new procedure has access to the entire earlier row and preserves its length.

The forward rule changed 8,187 of the copied endings. It gained 1,228 exact
matches and lost 63. It changed more than one word in 583 endings, gaining 28
and losing one. These gains need not imply better writing.
[Two readers judged novel completions](controls.md#how-did-the-completions-read)
and often found the unmodified alternative just as natural.

[Removing the direct exchange](indirect.md) still gave 6,916 exact endings by
passing through other Masses. [Other controls](controls.md) test whether the
order matters, how much of an ending was already available and how concentrated
the successes are in a few patterns.

When we reveal more of the opening, one visible difference can become two.
[Recognizing changes that were previously witnessed together](visible.md)
restores many of the earlier sources. On six-word openings, allowing a second
difference raised entire recoveries from 8,157 to 10,155 of 72,121.

[Checking signed positions](position-checks.md) was particularly useful for
choosing among sources tied on opening support. It raised whole-ending recovery
from 7,048 to 7,913 while recovering fewer entirely new endings. We also
[read every case where the two origins disagreed](position-checks.md#can-positions-tell-us-when-to-change-the-origin-again)
and tried letting the original ending compete with both alternatives.

[What happened in books?](register.md) On 36,915 four-word openings from PG-19,
the same Tatoeba rule recovered only 107 entire endings. Copying got 104.
Matching the training sets by length, punctuation and number of rows still gave
very different supplies of evidence.

## Reproduce the counts

After building the observations, run the following. All large files and
generated text stay under `tmp/symbols/utterances`. The two earlier rules take
several minutes on four cores. Omit `--workers 4` to use one.

```sh
python3 -m unittest ai.training.utterances.test_utterances
python3 -m ai.training.utterances.study dev
python3 -m ai.training.utterances.development
python3 -m ai.training.utterances.study dev --earlier --limit 1000
python3 -m ai.training.utterances.study test
python3 -m ai.training.utterances.study test --earlier --workers 4
python3 -m ai.training.utterances.measure build
python3 -m ai.training.utterances.measure test --earlier
python3 -m ai.training.utterances.audit
python3 -m ai.training.utterances.end
python3 -m ai.training.utterances.readings report
```

For the contribution and indirect controls, build the second set of
observations. It keeps the same test questions.

```sh
python3 -m ai.training.utterances.observe --build --without-ck
python3 -m ai.training.utterances.changes --without-ck
python3 -m ai.training.utterances.study test --without-ck
python3 -m ai.training.utterances.measure build --without-ck
python3 -m ai.training.utterances.measure test --without-ck
python3 -m ai.training.utterances.indirect
```

The SHA-256 of `test-4.tsv` was
`5a519d4a64b2c93158404849f8d928a9725a4f674f7c3afdb5f2e615969168cc`. The file
includes all controls and prompts, with no references.
