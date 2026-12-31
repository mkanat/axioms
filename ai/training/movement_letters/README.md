# Can moving the letters reveal the words?

Try to turn `ineedtopracticeberber.` into a question. With no spaces in the
training rows or the prompt, our first attempt was

```text
didyou ineed to practice berber ?
```

One useful clue came from two pairs of completely different sentences. Here are
the letters as the program received them.

| Ends in a period                                                      | Ends in a question mark                                               |
| --------------------------------------------------------------------- | --------------------------------------------------------------------- |
| [iamacat.](https://tatoeba.org/en/sentences/show/2068388) (shekitten) | [amiacat?](https://tatoeba.org/en/sentences/show/9963970) (DJ_Saidez) |
| [icanbuythat.](https://tatoeba.org/en/sentences/show/11848182) (CK)   | [canibuythat?](https://tatoeba.org/en/sentences/show/6274908) (CK)    |

`i` and `am` traded places in front of `acat`. The same `i` moved past `can` in
front of `buythat`. That identifies a **movable one-letter Mass** even though
the first [letter alignments](../wordspaces/stream.md) had given `iam acat`,
`ami acat`, `ican buy that` and `cani buy that`.

Now look at the position after other openings that could move. In the initial
divisions, `need` followed 11 such openings at Start, including `we` 2,338 times
and `you` 1,553 times. The pair `i need` occurred separately elsewhere too. This
suggests a cut in `ineed`.

Meanwhile, [CK's `youdidlie.`](https://tatoeba.org/en/sentences/show/2254973)
and [Adelpa's `didyoulie?`](https://tatoeba.org/en/sentences/show/13135536) gave
a reason to divide `didyou`. Changing the cuts **throughout training** and
relearning the [question writer](../questions/README.md) changed the most common
insertion at Start from `didyou` to `do`. Put these two findings together and we
get

```text
do i need to practice berber ?
```

This is the first fully correct gain over the initial divisions among the test
statements. [Amastan](https://tatoeba.org/en/sentences/show/7865057) wrote the
statement. All linked Tatoeba examples here and in
[the writing tests](writing.md) are from the credited authors under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). We removed
case, internal punctuation and spaces, and show our changes to the forms.

## Start with exact changes of position

In [Similarity from Symbols](../../symbols.md), a Collection can move relative
to another one. Here we try all cuts within [limits](plan.md) for this exchange.

```text
A H T .
H A T ?
```

A and H are two initial runs of letters, T the unchanged tail. No word divisions
are supplied. The 1,635,630 [English training rows](../corpus/tatoeba.md) gave
**2,474** distinct pairs that fit. In 134 pairs several cuts were possible. We
left them out.

Afterwards we checked the hidden spaces. In **2,339 of the 2,340** unique cases
both divisions were at original word edges in **both rows**. There was even one
fully aligned choice in each of the 134 ambiguous cases. The shared endings and
recurring names greatly restrict the possible answers. Of the 2,340 pairs, 1,112
were both written by CK. In 1,032 the authors were known and different.

The single miss is informative. Take Spamster's
[I can't wait.](https://tatoeba.org/en/sentences/show/1908927) and
[Can it wait?](https://tatoeba.org/en/sentences/show/1955963). Reading the
letters as `i can twait` and `can i twait` gives an exact exchange and loses
both the boundary and the Meaning.

## Give that information back to the letter divisions

Retain each A that has traded places with at least two H. This gives 42 openings
and 38 movers. Take the initial [inferred units](../wordspaces/stream.md) and
try the following revisions. No knowledge of English or person names is
supplied. These types of search, the position limits and the thresholds are
[experimental choices](methods.md), chosen on training and development.

1. **Turn.** Cut the first unit if it consists of one A and one H in either
   order. Allow combinations not directly observed together.
2. **Extend.** Also allow another unit after A if there is evidence at that same
   position after different openings, as with `need`.
3. **Across.** Also allow the boundary to move between the first two old units
   or disappear when the combined letters form a known A or H.
4. **Nested.** A mover can uncover another opening. Repeat the procedure once
   after H. In an A that itself starts and ends with two known A, separate an
   independently witnessed middle unit. This last check found exactly one
   spelling, `tomandmary`.

All results below cover the same 203,203 nonempty test rows. Each correct word
needs both ends right and no extra cut. F1 gives twice the number of correct
intervals divided by the total of proposed and actual intervals, in percent. The
row column requires all the spaces right.

| Revisions                                     | Changes to rows | Correct added cuts / added | Correct removals / removed | Word F1 | Exact rows |
| --------------------------------------------- | --------------: | -------------------------: | -------------------------: | ------: | ---------: |
| Initial                                       |               0 |                          — |                          — |   77.34 |     65,179 |
| Observed exchanges only                       |          13,759 |            13,759 / 13,759 |                          — |   78.70 |     72,125 |
| Turn                                          |          14,716 |            14,716 / 14,716 |                          — |   78.80 |     72,613 |
| Extend                                        |          26,750 |            26,739 / 26,750 |                          — |   79.96 |     78,262 |
| Across                                        |          35,158 |            29,746 / 29,960 |              8,186 / 8,408 |   80.76 |     81,663 |
| Nested                                        |          36,634 |            32,103 / 32,436 |              8,307 / 8,532 |   80.93 |     82,332 |
| Adjacent pieces without movement              |          29,219 |            26,170 / 29,219 |                          — |   79.58 |     76,189 |
| Frequent openings in Nested                   |          47,745 |            30,971 / 48,476 |                  610 / 741 |   78.83 |     71,207 |
| Nested using movements from initial divisions |           6,997 |              6,378 / 6,577 |              1,638 / 1,830 |   78.03 |     68,486 |

The precise result for Turn covers **44 different initial spellings**. Only 794
of the 14,716 changes involved neither `i` nor `you`. There were 810 distinct
known contributors to the affected rows. CK supplied 7,791. Extend affected 206
spellings. The 11 wrong cuts were all `i trains` or `it sok`. Across and Nested
gained many names. A position away from Start can have another explanation. For
instance, applying Turn everywhere split `ami` even after `s` in a name.

We also applied the same Tatoeba observations to **all** projected Brown and
Books test rows. Turn added 73 cuts on Brown and 249 on Books, all correct.
Extend got 130 of 131 and 344 of 344. Nested raised word F1 from 73.71 to 73.94
and 78.45 to 79.03 respectively. This is much less improvement. Most of those
openings give this rule nothing to revise.

## Can we write better questions and statements?

Relearn the question writer after Extend. Full question letters rose from **94
to 144 of 228**. In the other direction statements rose from **62 to 108 of
126**. The correct letters still came with all the right spaces only 69 and 58
times. Changing just the leading insertion and supplying the revised prompt
recovered much of the gain.

The next problem was the spelling itself. Sometimes the mover left only one
letter behind. [Aligning the shorter forms](shorter/README.md) let the writer
choose between `has` and `is` in some of those cases. On a deliberately
difficult set of 227 joined openings, the complete question letters went from 28
correct with Nested to 203. Only 97 had all the right spaces. Most of the gain
came from recognizing frequent shorter forms.

A [further experiment](compete/README.md) used positions after the mover to
revise the next Mass. For example, separating `a` from `heart` could change the
opening of the question as well. This effect concentrated on `has` and `have`.

- [Writing tests, including new readings where the methods differ](writing.md)
- [Shorter forms, new writing requests and independent links](shorter/checks.md)
- [Test design before scoring the test rows](plan.md)
- [Commands, methods and controls](methods.md)

After [preparation](methods.md), try the same unspaced prompts locally.

```sh
python3 -m ai.training.movement_letters.write --prompts 'ineedtopracticeberber.' 'didyouseethemleave?' 'amijustbeingparanoidagain?'
```
