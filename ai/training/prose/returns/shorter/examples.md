# Four development openings

These are selected examples. In the alignments below, `|` is the proposed
opening and brackets mark the two occurrences of a Collection. The opening shown
in each case is everything supplied to the writer. Attribution for the
case-folded words, displacements and edited continuations goes to the
contributors to the linked revisions of Wikipedia under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). For a
repeatable inspection of these or other development openings, run the following
after [preparing the ledgers](reproduce.md).

```bash
python3 -m ai.training.prose.returns.shorter.show 9583561 4429728 14203 47776
```

## Which team came second?

[Group 5](https://en.wikipedia.org/w/index.php?oldid=1281553470) gives
development opening 9,583,561.

```text
group 5 consisted of faroe islands , germany , iceland , lithuania and scotland . group winners were germany , who finished four points clear of
```

The last seven positions pick out just
[Group 9](https://en.wikipedia.org/w/index.php?oldid=1293469115). Literal
writing answers `second-placed team wales who qualified for`. The single site
suggests a return. No second article can demonstrate that movement while still
matching the last seven positions. Back up only three positions from the cut and
[Group 3](https://en.wikipedia.org/w/index.php?oldid=1350117223) supplies a
test.

```text
and [ wales ] .         ... points clear of | second-placed team [ wales ] who qualified for
and [ netherlands ] .   ... points clear of | second-placed team [ netherlands ] .
and [ scotland ] .      ... points clear of | second-placed team [ scotland ] who qualified for
```

On the last line the right-hand side is what we wrote. It agrees exactly with
the author. These six positions together never occurred in training. We could
confirm this transfer only by counting from the earlier position. In 217 other
articles there was a qualifying Collection between `and` and `.` before
`points clear of`. Just **one** also continued with `second-placed team`. It
returned its own Collection in the proposed position, and none put `wales` there
under that condition. A majority of one is particularly weak. The two training
sources disagree immediately after the return. Requiring agreement farther on
would forgo this success.

## When the longer ending points to a different subject

[Embassy of Canada, Kyiv](https://en.wikipedia.org/w/index.php?oldid=1321235699)
gives opening 4,429,728.

```text
the embassy of canada to ukraine in kyiv is the
```

Literal One finds `ukraine in kyiv is the` in
[a memorial article](https://en.wikipedia.org/w/index.php?oldid=1234098695) and
continues `memorial sign dedicated to the belarusians`. Shorten by one to
`in kyiv is the`. The discarded Mass `ukraine` is now free to join the
Collection between `of` and `in`. These are two of the eight articles whose
complete replies agree after substitution.

```text
of [ bulgaria ] in            kyiv is the | diplomatic mission of [ bulgaria ] in ukraine .
of [ azerbaijan ] in          kyiv is the | diplomatic mission of [ azerbaijan ] in ukraine .
of [ canada to ukraine ] in   kyiv is the | diplomatic mission of [ canada to ukraine ]
```

The [Bulgarian](https://en.wikipedia.org/w/index.php?oldid=1268904103) and
[Azerbaijani](https://en.wikipedia.org/w/index.php?oldid=1248182742) articles
supply the two witnesses. The strongest literal reply at this shorter ending
gets one vote. The resulting six positions are new and all correct. Both
witnesses would continue with `in ukraine .`. Here that repeats part of X. The
author instead ends the paragraph with a period. Agreement on the movement and
the words following it can still yield an excessive continuation.

## When the same position should contain something new

[10th New York Cavalry Regiment](https://en.wikipedia.org/w/index.php?oldid=1272101240)
gives opening 14,203.

```text
the regiment was attached to bayard's cavalry brigade , army of virginia , august – september 1862 . bayard's brigade , cavalry division
```

The last eight positions lead to
[1st Pennsylvania](https://en.wikipedia.org/w/index.php?oldid=1345497681) and
the correct literal `, army of the potomac ,`. With only
`brigade , cavalry division` the new procedure finds these examples.

```text
, [ vii corps ] ,                   ... , cavalry division | , [ vii corps ] , to october
, [ district of west tennessee ] ,  ... , cavalry division | , [ district of west tennessee ] , to february
, [ army of virginia ] ,            ... , cavalry division | , [ army of virginia ] , to
```

[1st Nebraska](https://en.wikipedia.org/w/index.php?oldid=1272104198) and
[4th Iowa](https://en.wikipedia.org/w/index.php?oldid=1272107555) demonstrate a
recurrence. Sixteen articles support the marked answer against twelve sites for
the strongest literal six at that shorter ending. X lies entirely before the
longer ending and the intervening comma agrees. We replace a correct answer with
an incorrect one. The two articles disagree on the seventh position. Requiring
agreement through three positions past X would have preserved the longer literal
answer.

## Recovering the year and the borough

[2018 Brentwood](https://en.wikipedia.org/w/index.php?oldid=1211270472) gives
opening 47,776.

```text
the 2018 brentwood borough council election took place on 3 may
```

The last nine positions lead to
[1990 Brentwood](https://en.wikipedia.org/w/index.php?oldid=1222513220) and the
wrong year. With eight positions a group of 48 articles supports the same marked
reply. The strongest literal answer gets three votes. The earlier neighbors of X
retain the correct year in the alignment.

```text
2018 [ castle point ] borough      ... on 3 may | 2018 to elect members of [ castle point ] borough council in
2018 [ tunbridge wells ] borough   ... on 3 may | 2018 to elect members of [ tunbridge wells ] borough council in
2018 [ brentwood ] borough         ... on 3 may | 2018 to elect members of [ brentwood ] borough council in
```

[Castle Point](https://en.wikipedia.org/w/index.php?oldid=1220758971) and
[Tunbridge Wells](https://en.wikipedia.org/w/index.php?oldid=1278632027) agree
through eleven positions after substitution. The first six are new in this
combination. Requiring agreement through three positions beyond X allows the
writer to commit nine positions before asking again. The twelve-position
requirement declines.
