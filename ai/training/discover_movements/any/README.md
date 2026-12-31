# Can the writer discover a useful change on its own?

Give the writer an ordinary utterance. Supply no target, movement, set of
participants, punctuation to change or grammatical information. A search over
[movements in Tatoeba](../README.md) suggested a change on about one in six new
inputs from Brown and Books. In a blind sample of 128 such suggestions, readers
agreed that 20 preserved the Meaning and 44 connected a question to the
corresponding assertion. **Half failed both tests.**

The strongest clue was which words the new sentence supplies. Suppose two
Collections have passed one another in earlier texts. Substituting new material
**outside** the exchange often worked. Moving the new material itself was much
less reliable.

## Where this comes from

Read every movement both ways. In turn let one Collection vary while all the
others stay exactly as observed. For instance, two utterance pairs supplied
distinct values of C in this change.

```text
it would C .    →   would it C ?
```

Require at least two different occupants of that one blank with exactly the same
other Collections, order and edits. This leaves **67,212** ways to make a
change, with **32,217** distinct surroundings of the blank in the input. On a
new utterance, consider every positive-length interval as that blank. Choose the
movement with the most different observed occupants. Prefer more observations at
the proposed width in a tie, then a fixed digest. The new material can have a
length never seen at this blank.

The first development run moved many periods past final quotation marks. We
therefore required some of the retained **words** to pass each other even after
ignoring punctuation. For [the actual test](plan.md), retokenize the Brown and
Books training files with the common corpus tokenizer. Fold case, take 4–16
tokens, deduplicate by words and exclude any matching Tatoeba training row. Only
Tatoeba trained this procedure. The other corpora are
[shared research material](../../corpus/README.md). Their training files were
fresh for this procedure and the final check uses separate test files.

| Source | Eligible | Any movement | A word must pass another | Two or more possible outputs |
| ------ | -------: | -----------: | -----------------------: | ---------------------------: |
| Brown  |   18,155 |        3,479 |                    3,401 |                        2,488 |
| Books  |   18,105 |        4,909 |                    2,995 |                        2,074 |

From each source take 64 proposed changes in digest order. No check on Meaning,
author or availability of an answer enters the choice. None of the 128 revised
word sequences occurred as a Tatoeba training row. In 118 cases both the input
and output were absent as entire stretches and differed in at least two
positions from every training row of the same length. Of these 118 cases, 60
passed the combined test.

## What the readers saw

The readers saw an input and one proposed result. Two different agent sessions
judged each pair using the [same instructions](reader.txt). Neither saw any
other response to that input or the identity of the rule. Count an utterance as
readable only if both allowed it. To count a relationship both must credit the
**same** kind of change.

- **M** preserves the Meaning of an assertion or question.
- **Q** changes an assertion into its corresponding yes/no question or the
  reverse, retaining participants, roles, tense and polarity.

A changed fact can be readable and fail both tests. Cases judged unusable at the
outset also stay in the denominator. In the first round six agent sessions
agreed on 380 of 398 distinct displays, including the controls and matched
comparison below. The readers share a model family and can make the same
mistakes. For example, both credited the output
`a coach and four , as they fetched elijah in ?` from
`in a coach and four , as they fetched elijah ?` (Melville, Books training row
41,221). That judgment seems particularly generous.

### Same inputs and two alternatives

The first comparison chooses by [signed adjacency](../concordance.py) among
**exactly** the same movements. The second gives the adjacency procedure the
chosen movement, including which Masses to add or remove, and lets it choose any
cuts consistent with those edits and word order changing. Both include the
original proposal, favoring it in a tie. Summing adjacency evidence can reward
extra words in the first comparison. The second holds output length fixed.

| Choice                                | Readable |  M |  Q | M or Q |
| ------------------------------------- | -------: | -: | -: | -----: |
| Most occupants of the blank           |       83 | 20 | 44 |     64 |
| Adjacency among the same alternatives |       55 | 16 | 12 |     28 |
| Adjacency given movement and edits    |       37 | 13 |  9 |     22 |

By the combined criterion the original choice won 37 comparisons and lost one
against adjacency among the same alternatives. It won 46 and lost four against
adjacency given the movement. Each corpus supplied ten successes on M and 22 on
Q. The question movement accounted for much of the difference.

| Original choice                     | Inputs | Readable |  M |  Q | M or Q |
| ----------------------------------- | -----: | -------: | -: | -: | -----: |
| A B C . → B A C ?                   |     45 |       40 |  0 | 40 |     40 |
| Inverse                             |      8 |        7 |  3 |  3 |      6 |
| Everything else                     |     75 |       36 | 17 |  1 |     18 |
| At least ten previous occupants     |     54 |       40 |  4 | 32 |     36 |
| Fewer than ten                      |     74 |       43 | 16 | 12 |     28 |
| Width observed here before          |     23 |       18 |  6 |  9 |     15 |
| New width here                      |    105 |       65 | 14 | 35 |     49 |
| New Collection outside the exchange |     59 |       52 |  7 | 44 |     51 |
| New Collection crosses another      |     69 |       31 | 13 |  0 |     13 |

A further 48 **pairs of inputs** matched a strong change with a weaker one using
the same source corpus, movement, edits, index of the blank and input length
within one word. The stronger evidence passed on 38 and the weaker on 33. There
were six wins and one loss. Of those 48 pairs, 25 used the forward question
movement.

## Hold the movement and the input fixed

Every forward question in that first sample had the blank **outside** the
exchange. To check the role of the blank apart from the choice of movement, we
[went back](roles.md) to the remaining inputs before making any new judgments.

An example from Edgeworth (Books training row 27,502) starts
`It would do his old, warm heart good.` The **same order and edits** could apply
twice. Both placements had two previous occupants of their blank.

| Blank                   | A  | B                            | C                           | Output                                |
| ----------------------- | -- | ---------------------------- | --------------------------- | ------------------------------------- |
| C, outside the exchange | it | would                        | do his old, warm heart good | Would it do his old, warm heart good? |
| B, crossing A           | it | would do his old, warm heart | good                        | Would do his old, warm heart it good? |

We found 45 inputs allowing such a comparison, including 11 of the forward
question movement. Separately we matched 48 pairs of **different inputs** on the
movement and edits, corpus, length within one and support within a factor of
two. Four fresh sessions agreed on 182 of 186 displays.

| Inputs              | Role of blank | Readable |  M |  Q | M or Q |
| ------------------- | ------------- | -------: | -: | -: | -----: |
| Identical, 45 pairs | Outside       |       31 | 14 | 13 |     27 |
| Identical, 45 pairs | Crossing      |       16 | 11 |  1 |     12 |
| Matched, 48 pairs   | Outside       |       42 | 12 | 30 |     42 |
| Matched, 48 pairs   | Crossing      |       17 |  5 | 10 |     15 |

Choosing the blank outside the exchange won 15 and lost zero on the identical
inputs. Choosing by support instead passed 24, or 22 by adjacency. For the
matched inputs the outside blank won 27 and lost zero. Many cases failed both
ways. All ten identical inputs that took A B C → `i` B A C failed both ways.
This small comparison favors holding the actual exchanged words fixed,
especially for the question change. It leaves open how much of the benefit
depends on the number and identity of words left around the blank.

## Try the preference on an ordinary sample

For [the final test](confirm.md), use the separate Brown and Books test files.
Exclude any matching source from Tatoeba training or the earlier Brown and Books
training and development inputs. Take the best movement that puts the blank
outside the exchange, keeping the original choice if none does. Also check what
happens if we abstain in the latter case.

| Source | Eligible | Any word movement | With the blank outside | Answer changed |
| ------ | -------: | ----------------: | ---------------------: | -------------: |
| Brown  |    2,104 |               355 |                    181 |             44 |
| Books  |    2,246 |               421 |                    206 |             55 |

Again sample 64 proposals per source. Four fresh agent readers agreed on 139 of
142 distinct displays. Only 14 answers changed in the sample. The preference
gained ten and lost none by the combined criterion. Its gains all came from
asking a corresponding question.

| Choice                            | Inputs answered | Readable |  M |  Q | M or Q |
| --------------------------------- | --------------: | -------: | -: | -: | -----: |
| Original                          |             128 |       70 | 22 | 43 |     65 |
| Prefer keeping the blank outside  |             128 |       81 | 21 | 54 |     75 |
| Require keeping the blank outside |              69 |       59 |  4 | 54 |     58 |
| Remaining original choices        |              59 |       22 | 17 |  0 |     17 |

The preference went from 32 to 36 successes on Brown and 33 to 39 on Books. A
look at the changed inputs shows how narrow the improvement was. Six gains began
with `there`, including four with `there was`. For example, take this line from
Carroll's _Alice's Adventures in Wonderland_ (Books test row 4,273), with
capitalization and punctuation spacing restored.

|                     | Text                                           |
| ------------------- | ---------------------------------------------- |
| Input               | There was certainly too much of it in the air. |
| Original            | Was certainly too much of it in the air there. |
| With the preference | Was there certainly too much of it in the air? |

Insisting on this preference would yield an answer on **387 of 4,350** eligible
inputs. It would also lose good rewordings, such as moving `now` from the end to
the start of Melville's `I cannot rehearse that now.` (Books training row
40,638). In that case 95 observations support letting a whole new Collection
move past `now`. The same order produced the unusable
`Was sufficient information this.` from Edgeworth's
`This was sufficient information.` (Books training row 26,198). Requiring one
kind of change or counting every exchange as equivalent would conceal this
difference.

## Try it and reproduce the readings

From the repository root first build the [movement table](../README.md) and
prepare [Brown and Books](../../corpus/README.md). The example program accepts
one or more English utterances. It tokenizes the sentences, prints the winning
order, shows the cuts and identifies the varying Collection. Use `--choice any`
for the original rule, `prefer` to try an outside blank first and `fixed` to
require it.

```sh
python3 -m ai.training.corpus.prepare
python3 -m ai.training.discover_movements.any.show --choice prefer \
  "She was waiting for us this morning." \
  "I cannot rehearse that now."
python3 -m ai.training.discover_movements.any.transfer --all-marks
python3 -m ai.training.discover_movements.any.review pilot
sha256sum -c ai/training/discover_movements/any/before.sha256
python3 -m ai.training.discover_movements.any.score
sha256sum -c ai/training/discover_movements/any/roles.sha256
python3 -m ai.training.discover_movements.any.roles score
sha256sum -c ai/training/discover_movements/any/confirm.sha256
python3 -m ai.training.discover_movements.any.confirm score
```

Each scoring script rebuilds its own inputs and proposals before matching the
displayed strings by digest to the saved judgments ([initial](votes.tsv),
[roles](roles.tsv), [confirmation](confirm.tsv)). The checksums record the plans
and code as each test was set up. The trial files give the ID and two letters
per display. Besides M and Q, D means readable with a different relationship, U
an unusable output and B an unusable input. For a local inspection of the
anonymous panels use `any.review packets`, `any.roles packets` or
`any.confirm packets` with the same module prefix. Their `collect` commands were
used only in preparing the recorded judgments from the readers' original
replies.
