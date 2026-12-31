# Can we say the same thing another way?

Give the system a complete utterance. It decides **where** to change the words,
**how many** to change and **what to put there**. It gets no suggested
alternative. We learned exchanges from English rows alone and then checked what
the program wrote against independently linked utterances and blind readings.

| Input                               | First exchange                   | If forced to change another interval |
| ----------------------------------- | -------------------------------- | ------------------------------------ |
| The sun disappeared behind a cloud. | The sun vanished behind a cloud. | The moon vanished behind a cloud.    |

The first change reproduces
[CM's wording](https://tatoeba.org/en/sentences/show/275054) of
[CK's utterance](https://tatoeba.org/en/sentences/show/275051). Training
contained ten complete frames shared by `disappeared` and `vanished`. It
contained zero occurrences of either `sun vanished` or `vanished behind`. The
second change also has positional evidence. It changes the subject.

The most useful distinction was **how much of each form's observed use the pair
shares**. This can identify a few highly reliable exchanges. On arbitrary
utterances, most proposed changes lose some of the original Meaning. We found
exact linked alternatives much more readily than the ability to rephrase
arbitrary prose would suggest.

## What was learned

We used the alignment of Collections in
[Similarity from Symbols](../../symbols.md). Use the complete text on each side
as two origins. Look for frames where only an interior interval changes,
allowing Start and End as neighbors. Keep the order, length and identities of
both occupants. Change the origins to the two immediate neighbors when asking
where else to try that exchange.

Our [specific choices](methods.md) gave 44,734 pairs of one-to-three-word
intervals sharing at least three complete frames, each frame with two to four
occupants. For a pair with $c$ shared frames and $a,b$ uses, we tried ranking by
$c$ and by **coverage** $c/(a+b-c)$. We also used evidence of capitalization in
noninitial positions to avoid changing names and allowed a change of case
pattern when one spelling can be read in order in the other. The main rule
(`free`) uses coverage and this check. It can place the pair at new neighbors.

Separately, comparing **empty** intervals with occupied ones revealed 65,604
insertions or removals of `that`. The same test found 4,437 of `not`. Both can
fit. One can reverse an assertion. The combined rule (`dominant`) lets the most
widespread optional interval compete with nonempty exchanges. It measures
coverage for this optional change at the proposed two neighbors.

## Can readers still recognize the assertion?

Two readers independently graded each of 490 distinct pairs, without the rule
name or any reference answer. Twelve AI agents read six mixed batches. No reader
saw two different answers to the same input. They agreed exactly on 479 grades.
The agents share a model family. Use these as judgments under
[the stated rubric](reading.md), with possible shared errors. We used the lower
score of each pair.

The [sample](review.py) came from the 203,203 test utterances without checking
any link. We took rows of four to 24 tokens and kept at most one row per
connected component, across all groups. “Strong” means coverage at least one
eighth, chosen after looking at development examples.

| Sample                                 | Rule                                                      | Readable | Same Meaning |
| -------------------------------------- | --------------------------------------------------------- | -------: | -----------: |
| 80 ordinary rows                       | Shared frame count, capitalization check                  |       74 |            8 |
| Same 80                                | Free exchange                                             |       68 |           21 |
| Same 80                                | Require the replacement between these neighbors somewhere |       78 |           24 |
| Same 80                                | Combined                                                  |       68 |           27 |
| 64 with a strong combined proposal     | Free exchange                                             |       59 |           32 |
| Same 64                                | Combined                                                  |       64 |           61 |
| 64 strong distinctly spelled exchanges | Count within that inventory                               |       50 |           31 |
| Same 64                                | Coverage within that inventory                            |       64 |           58 |
| 48 with two strong changes             | First change                                              |       46 |           46 |
| Same 48                                | Apply a second change                                     |       44 |           35 |

This reliability has a narrow scope.

- The strong combined rule applied to 28,416 test rows across all lengths. In
  the 64 sampled, 48 changes involved `that`. Four outputs already occurred in
  training after removing punctuation, and 34 matched a held-out reference. Of
  the remaining 26, both readers credited 23.
- The distinctly spelled rule excludes punctuation, normally capitalized words,
  shared words and pairs where one spelling contains every letter of the other
  in order. Only 3,886 rows cleared the threshold. Three changes accounted for
  53 of 64, exchanging `anybody` with `anyone`, `everybody` with `everyone` or
  `no one` with `nobody`. None of the 64 outputs appeared in training. Forty
  passed both readers despite having no matching reference.
- The two-change reading uses the broader optional inventory described below.
  The second change spoiled eleven successes and fixed none.

A particularly informative high-coverage failure changes
[urro's “No parking is permitted here.”](https://tatoeba.org/en/sentences/show/12606864)
to “No parking is required here.” Although `permitted` and `allowed` share 361
frames, their coverage is 0.1472. The 177 frames shared with `required` give
0.1495. Both candidates fit the measured positions. More evidence of this kind
alone may simply confirm a shared role.

## What happens in other English prose?

After seeing these results, we tried the identical combined rule and cutoff on
[Brown and Books](../corpus/README.md). Keep four through 24 tokens after the
same tokenization. Within each source remove duplicate word sequences and any
Tatoeba training match, ignoring case and punctuation. Eight fresh readers used
the same blind rubric and agreed on 245 of 247 grades. None of those rewritten
word sequences occurred in Tatoeba training.

| Source | Rows kept | Strong | Same Meaning among 64 strong | Strong, matched subset | Weaker, matched subset |
| ------ | --------: | -----: | ---------------------------: | ---------------------: | ---------------------: |
| Brown  |     3,529 |    153 |                           52 |                  43/55 |                  18/55 |
| Books  |     3,138 |    230 |                           49 |                  49/64 |                  17/64 |

[The comparison](prose.py) takes up to one lower-coverage change from the same
document per strong proposal, matching insertion, deletion, spelling containment
or other exchange and a length band of 4–12 or 13–24. It chooses the nearest
length without reuse, leaving nine Brown proposals unmatched. Coverage helped
select useful changes outside the source corpus. The specific words still vary
between examples, so selection can favor easier changes.

## Do we produce other people's actual alternatives?

We used the linked [Tatoeba split](../corpus/tatoeba.md), with 1,635,630
training utterances. The [plan](plan.md) records our choices after development.
All proposals were written before test scoring. The direct check uses English
links. The indirect check excludes direct edges and requires shared translations
in at least two languages. Links and contributor names never enter a prediction.
Every result counts source IDs with at least one qualifying alternative. Credit
requires an entire linked utterance, including punctuation, after folding case.
An abstention gets zero. We dropped links with identical word sequences after
punctuation removal.

| Rule using nonempty exchanges                     | Direct, 6,997 | Indirect, 9,131 |
| ------------------------------------------------- | ------------: | --------------: |
| Shared count                                      |           172 |             246 |
| Shared count after capitalization check           |           764 |             874 |
| Coverage alone                                    |         3,671 |           1,230 |
| Free exchange                                     |     **4,142** |           1,629 |
| Require shared frames with these neighbors        |         3,478 |           1,500 |
| Require just the replacement with these neighbors |         3,857 |       **1,710** |
| Reverse these neighbors around the replacement    |            33 |              86 |

Here the reference must be reachable by changing a nonempty interval of one to
three words into another. The program receives no information about that
restriction on the reference. Of the 4,142 direct successes, 3,131 had a shared
frame at these immediate neighbors. In 444 more, the replacement had occurred
between them elsewhere. The other **567** placed it at a new pair of neighbors,
including eight with neither adjacent connection previously seen.

For distinctly spelled exchanges, using the same spelling restrictions on the
reference apart from the capitalization check, coverage got 1,597/2,812 direct
and 1,230/5,913 indirect. Shared count got 388 and 727. The indirect evidence
needs caution. Among the 1,629 indirect free successes, 116 changed `her` and
`him`, and 96 changed `he` and `she`. Translation can lose such distinctions.

| Open rule on all eligible sources                                 | Direct, 20,399 | Indirect, 12,369 |
| ----------------------------------------------------------------- | -------------: | ---------------: |
| Free exchange                                                     |          4,142 |            1,629 |
| Most widespread optional form supported here, ties to local count |         11,712 |              330 |
| Let every optional form compete on local coverage                 |         14,862 |            1,696 |
| Combined, allowing only the most widespread optional form         |     **15,279** |        **1,862** |

In the last row, **11,923** of the direct matches only added or removed `that`.
Remove those reference edges and score all remaining alternatives. The combined
rule gets 3,356/8,923 direct, behind 4,142 for free exchange. Letting any
optional form compete recovered 143 of 552 sources with some other optional
change and 179 of 1,051 on the indirect check.

[Further checks](checks.md) cover repeated forms, training without the main
contributor, changing a spelling for a new beginning, constructing two changes
and the costs of revisiting a sentence. [Commands and hashes](reproduce.md)
include a command to try an utterance.

The English utterances and links are from
[Tatoeba contributors](https://tatoeba.org/en/downloads) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). Examples show
tokenized, case-normalized or edited versions of the linked rows.
