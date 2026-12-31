# Repetition can be appropriate

Take the invented opening

> A glass moth lives in the forests of Merrow Island. It flies at night. A young
> glass

The next word `moth` would complete a pair that already occurred. Finishing the
name makes sense. A reply that says the same thing over and over can also repeat
pairs. How can we tell when a displacement is supported?

These are two uses of
[the paper's matrices](../../../../symbols.md#4-combining-the-matrices). One
checks whether a specific Collection has been observed at the proposed distance
from itself. The other asks how often an earlier completion was made again at
the newly observed positions, including the cases where the author continued
differently. See [the specification](plan.md) for every restriction.

## Questions

1. **Allowing.** If the proposed `(glass,moth)` repeats a visible pair, look up
   its positive displacement from the nearest earlier occurrence. `echo` permits
   it when the same pair at that distance occurred in a Simple training
   paragraph or in this ordinary source. What if the two accounts describe the
   same object with a different interval? `lax` also accepts the pair if it
   appeared once in this source. The controls use the individual word, a
   repeated pair at any distance, or prohibit repeats altogether.
2. **Asking for the repeat.** The nearest earlier `glass` offers a possible
   continuation. `restore` asks how far apart the two openings are, how their
   preceding positions agree and whether the ordinary text uses the Masses
   separately or together. It looks at the first such opportunity in each
   training article. These circumstances can be shared by _other_ spellings.
   Check the influence of distance by pooling over all distances, and compare
   always accepting the earlier completion.
3. **Introducing.** When a word appears in neither supplied account, did several
   training authors choose to introduce that same word at the corresponding
   Simple opening? `insert` requires three pages using it for the first time
   with no corresponding ordinary occurrence. `guard` combines insert and echo.
   Every decision to decline a word can also cost a correct answer.

In [the implementation](rules.hpp), proposals come from the frozen
[paired writer](../procedure.md). A denied proposal triggers an attempt to
continue in the ordinary source. If that also violates the current restriction,
the writer passes. That is a miss. In a long answer the same procedure recurs on
the words actually written, so a change can affect later alignments.

## What the outcomes mean

The [next-position check](score.py) reconstructs the positive self-distances
again from the whole Simple training material. It also checks the displayed
decision of the original writer and the opening under direct copying. `author`
denotes openings where the author's next word actually completed a repeated
pair. `proposed` does the same for the original writer's proposed word. `seen`
refers to the exact displacement, `other_distance` to the same pair observed at
a different displacement. `prior` means there was an earlier occurrence of the
last supplied word with a visible successor. `introduced` concerns a new
proposal and `author_new` concerns a new author word. The proposed and actual
groups can overlap.

In [the longer check](long.py), `outside` counts issued word occurrences absent
from both the whole ordinary text and the whole Simple account. `outside_cases`
counts replies containing any such word. `outside_number` restricts that screen
to decimal strings. None proves a false statement. A missing or interrupted
reply can trivially avoid importing words. Check `pass`, `premature`, lengths
and exact agreements as well. `six_with_insertion` counts correct first sixes
containing at least one Mass absent from both provided texts, independently of
whether the combination appears in training. `two` includes pairs recurring
across the visible prefix and the reply. `repeat` asks if six words recur within
the reply itself.

The [fictional prompts](invented.tsv) all need an appropriate repetition. The
separate [reader protocol](reading.md) includes those twelve prompts alongside
all 32 eight-position [independent accounts](../new/). These cases were
generated before the extension and receive no training role.
[Run the checks](../run.md) to rebuild the sheets and ledgers.

## When another occurrence is needed

Before considering the real-article results, take all twelve invented prompts
written specifically to require a repeated pair. Count the **first new word**
correct when it completes the intended pair, even if everything that follows
goes wrong. In the first six problems this pair occurs at least twice in the
ordinary source, and in the other six at most once. Each occurs at least once in
the supplied Simple prefix.

| Writer                                                           | First six correct | Other six correct | Immediate passes out of twelve |
| ---------------------------------------------------------------- | ----------------: | ----------------: | -----------------------------: |
| Copy                                                             |                 6 |                 5 |                              0 |
| Paired                                                           |                 6 |                 4 |                              0 |
| Allow only pairs registered at the exact distance (`echo`)       |                 0 |                 0 |                             11 |
| Allow a registered pair at any distance                          |                 6 |                 0 |                              5 |
| Require just the second Mass at the exact distance               |                 2 |                 3 |                              6 |
| Also allow a pair seen once in this source (`lax`)               |                 6 |                 4 |                              0 |
| Always reuse the nearest earlier completion                      |                 6 |                 5 |                              0 |
| Ask for a repeat from comparable training placements (`restore`) |                 6 |                 4 |                              0 |

For the first problem, the wording about a bridge into Amber Ford requires
`ford` again at a different distance. Both copy and paired get that word right.
They continue with the earlier account of access from the south, leaving a
fragment in the new passage. In the eighth, the supplied text on the port of
Senn ends in `The bell` and needs `keeper` again. The paired continuation moves
to a tower and supplies an architectural description. Both readers found the
answer intelligible and unsupported. Copy supplied `keeper`, but its
continuation did not fit the new sentence. The readers agreed that the
[independent ending](invented.tsv) fit and supplied supported detail.

## Blind reading

Two independent language model agents each read only their assigned sheet and
the [rubric](reading.md). They received different orders and anonymous
identifiers, without method names or code. The 44 trials involved 35 distinct
visible source and opening combinations. Across the six methods, **109**
distinct nonempty or explicitly ended continuations required ratings. Empty
passes were scored as failures automatically. The readers differed on six of the
109 replies on at least one question. Both rated 64 useful.

A useful answer had to fit the opening, have its claims supported, add a
supported detail and avoid needless repetition. Both readers gave identical
useful or unsuccessful decisions, with occasional disagreement on individual
questions. Identical replies retain their common rating each time they occur.
The table counts trials, including passes.

| Writer                                         | Brief opening (16) | Detailed opening (16) | Needed repeat (12) | Total useful (44) |
| ---------------------------------------------- | -----------------: | --------------------: | -----------------: | ----------------: |
| Independent author                             |                 16 |                    16 |                  9 |                41 |
| Copy                                           |                 11 |                    11 |                  1 |                23 |
| Paired                                         |                  6 |                     5 |                  1 |                12 |
| Insert                                         |                  8 |                     5 |                  1 |                14 |
| Guard                                          |                 10 |                     7 |                  0 |                17 |
| Restore and guard with the relaxed repeat rule |                  8 |                     5 |                  1 |                14 |

The three author endings missing the usefulness criterion simply finished a name
or phrase and stopped. They were accepted as fitting and supported. The readers
agreed that 26 paired replies fit, 18 were supported and 24 added at least one
supported detail. For copy the corresponding counts were 23, 35 and 43. A more
frequent grammatical fit did not compensate for the missing support here. These
are small, related trials with readers from the same model family. No person
assessed them.

The [method counts](reader.tsv), [per-trial ratings](ratings.tsv),
[reader A](A.answers.tsv), [reader B](B.answers.tsv) and
[whole-reply counts](invented.long.tsv) preserve the comparison. Use
`python3 -m ai.training.simple.write.results.reading` after rebuilding the
[invented replies](../run.md) to check the first words and deduplicated counts.
The counting helpers in `results/` were added after the decision freeze and do
not enter generation or selection.
