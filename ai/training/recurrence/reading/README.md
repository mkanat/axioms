# What does a repeated opening refer to?

In a development article, [Kofçaz](https://en.wikipedia.org/?curid=4105292)
names a town. Later in the same paragraph, _Kofçaz District_ names the district
of which it is the seat. Someone writing this needs a **related but different**
name. Copying the town's spelling helps construct that name.

The [Move writer](../plan.md) uses other articles to infer where the opening
Collection `X` can return. When it tried this on 512 test pages, two blinded AI
readers both accepted the continuation on **270 pages**, against **234** for
completing from the longest familiar suffix. Almost the entire net gain came
where the author also used `X` again. Among the accepted, fully visible returns,
separate readers more often saw two linked things than a second mention of the
same thing.

## What the readers saw

Using 310 million tokens of Wikipedia introductions, the writer aligned two
Collections following `X`, one next to it and one at the cut. The words between
them could vary. Of 271,011 test cuts with a qualifying alignment, 18,988 had a
winning proposal to return some or all of `X` with at least two training sites
voting for the whole proposal. We used hashes to select one such cut on each of
7,712 pages and take the first 512 pages in a separate order. The
[plan](plan.md) fixed the sample, controls and checks after a 48-page pilot.
This measures places where the writer chose to move something. The
[broader experiment](../) evaluates writing at every cut.

Readers saw the full opening and one proposed continuation. They could read
through a period or stop mid-name. An explicit End closed the paragraph early.
All text was case-folded, including the author's. A session saw no other reply
to that opening and no source label, title, vote or hidden text. Identical
displays shared judgments. Two assignments used fresh sessions with different
orders and groupings.

- **[Local fit](fit.md)** used 96 sessions. Both readers allowed the grammar for
  a _formed_ reply and both had to find it natural and locally plausible to
  _accept_ it. No words were marked. Across both samples, grades agreed on 2,814
  of 2,926 distinct displays.
- **[Reference](role.md)** used 32 other sessions. We marked the two occurrences
  of `X` in each complete return and asked what the **whole expressions
  containing them** named. Grades agreed on 668 of 700 displays.

The 7,252 test judgments came from one underlying AI model. Sessions can share
biases, recognize styles or recall Wikipedia. No judgment enters the writer.
Local plausibility can include false information. These results measure
agreement under the rubrics and supply no human ratings or fact checks.

## Where moving helps

Each row below uses all 512 pages. Exact means the author's entire next six
tokens or the same shorter answer through End. The last two columns compare
acceptance on the same opening, counting pages where only one of the pair
passed.

| Continuation | Exact | Formed | Accepted | Move alone | Other alone |
| ------------ | ----: | -----: | -------: | ---------: | ----------: |
| Move         |    30 |    453 |      270 |          — |           — |
| Suffix       |    13 |    484 |      234 |        111 |          75 |
| Literal      |    10 |    484 |      228 |        108 |          66 |
| Donor        |     1 |    474 |      150 |        144 |          24 |
| Author       |   512 |    505 |      502 |          3 |         235 |

Moving improved local fit even though **fewer replies passed the grammar
check**. Against Suffix the net gain of 36 ranged from 25 to 41 after removing
all pages touched by any one reading session in turn. Keeping only the first
page for each pair of short anchors gave 246 vs 211 accepted on 472 pages.
Articles can still share training examples and formulas.

Literal votes on unchanged replies at the same alignment. Donor undoes the
substitution in the first witness to Move's actual winning proposal. When the
two opening Collections had equal widths and the entire return fit, everything
outside that substitution stayed fixed. On these 187 pages readers accepted 137
Move and 71 Donor replies, with 72 gains and 6 losses. The local spelling
matters even when the rest of the continuation is identical.

### When the author wrote something else

We counted an author return anywhere starting in the next six positions, even
when it continued beyond the display. These are retrospective groups.

| Pages in the primary sample            | Pages | Move accepted | Suffix accepted | Donor accepted | Move alone vs Suffix | Suffix alone |
| -------------------------------------- | ----: | ------------: | --------------: | -------------: | -------------------: | -----------: |
| Author starts `X` again                |    83 |            75 |              40 |             28 |                   38 |            3 |
| Author does not                        |   429 |           195 |             194 |            122 |                   73 |           72 |
| Of those, clear, new and fully visible |   320 |           151 |             151 |             93 |                   57 |           57 |

The last row requires a complete return and an introduction with no
[long overlap](../../corpus/articles/positions.md) with training. Move's exact
six-token sequence must be absent from both the visible opening and every
training paragraph across **3.56 billion tokens**. Here the 151 accepted returns
offer plausible alternatives. Suffix offers just as many, with 57 successes
unique to each.

Across all 491 clear pages, Move and Suffix had 257 and 227 acceptances. The 21
flagged pages had 13 and 7. On the 61 pages with only a partial return visible,
readers accepted 22 and 25.

### When training sites agree

In the primary sample 44 proposals received more than half the votes of **all**
sites at the selected alignment. Move and Suffix had 35 and 22 acceptances
there, 235 and 212 on the other 468 pages. Exact recoveries were 20 vs 5 with a
majority and just 10 vs 8 elsewhere.

Of the remaining 641 majority pages we took a **separate** sample of 192. Move
recovered 110 answers exactly against 13 for Suffix. Readers accepted 169 vs 87,
with 87 gains and 5 losses. On the 60 without an author return the counts were
45 vs 33. Even among the 118 clear pages with new six-token replies, Move
recovered 58 exactly and readers accepted 99, against 5 and 58 for Suffix. This
condition selects especially repeatable constructions. A vote is per training
site and several sites can belong to one page.

## The same Mass can help name two different things

Here are all fully visible primary returns. The middle rows use the independent
unmarked judgments. The final row uses only pages where the author repeated `X`
in full within the six positions.

| Reading                          | Total | Same | Linked but distinct | Unrelated | No reference | Too short or unclear | Disagree |
| -------------------------------- | ----: | ---: | ------------------: | --------: | -----------: | -------------------: | -------: |
| Move                             |   451 |  153 |                 209 |        44 |            8 |                   11 |       26 |
| Move accepted                    |   248 |   93 |                 153 |         1 |            0 |                    0 |        1 |
| Accepted in the strict 320 above |   151 |   56 |                  93 |         1 |            0 |                    0 |        1 |
| Author                           |    80 |   32 |                  47 |         0 |            0 |                    0 |        1 |

Two examples selected after scoring from these 320 show the difference.

- [Cubao Cathedral](https://en.wikipedia.org/?curid=21880383) ends the visible
  opening with _It is the_. Move supplied _seat of the Diocese of Cubao_.
  Readers accepted this and saw a link between the cathedral and the diocese.
  The writer changed [Novaliches](https://en.wikipedia.org/?curid=21882485) to
  Cubao. Readers also accepted the donor, illustrating the limits of local
  judgment. The actual next words were _episcopal seat of the Roman Catholic_.
  The exact Move phrase occurs later in paragraph 8, counting from zero.
- [Diario Popular](https://en.wikipedia.org/?curid=26359802), a newspaper,
  reaches _It is_. Move supplied _the administrative centre for Diario Popular_.
  Both readers allowed the grammar but rejected the fit, and both marked
  readings found incompatible references. Suffix supplied _located in the
  Greater Buenos Aires_, which both accepted as a possible beginning.

This tests a distinction from [Similarity from Symbols](../../../symbols.md).
The aligned positions give evidence of **Mobility** for the spelling. To use
that evidence for **Meaning**, we have to ask which larger Collections those
positions belong to. Even in the author's own writing a return often helps
construct a different name. We did not infer the underlying concepts from
spelling or feed the readers' interpretations back into generation.

## Two checks on every selected page

**Does the hidden title tell us where the name ends?** On 7,712 pages, `X`
equalled the full tokenized title 2,660 times, with 180 exact replies from Move.
A strict title prefix gave 335 exact replies on 2,868 pages. For 2,463 title
matches we could compare nonmatches with equal width, return offset, majority
status and first two tokens after the opening `X`. Move got 160 exact replies
against 161.66 from averaging those controls. Whole-title equality gave little
additional evidence under this comparison.

**Does the proposed wording occur later?** We looked inside later paragraphs of
the same page, including headings and lists. Of 7,086 six-token Move replies, 44
occurred later, 21 of them absent from the entire introduction. Only six of
those 21 contained two or more alphabetic words outside the return. Suffix had 5
later matches in 6,778 replies, 2 absent from the introduction. The author had
120 in 7,139. In the primary panel just 4 accepted and 1 other Move reply
occurred later while absent from the introduction.

Here are two cases outside the reader panels, selected after that search. On
[Argentina–Serbia relations](https://en.wikipedia.org/?curid=17105939),
replacing [Libya](https://en.wikipedia.org/?curid=21638607) gave _Argentina has
an embassy in Belgrade_. Those six tokens occurred in paragraph 10 and nowhere
in training. Conversely,
[Take This to Your Grave](https://en.wikipedia.org/?curid=2103262) followed by a
period reappears in paragraph 26, yet proposing it after _American rock band_
puts the album title where the band name belongs.

We also checked just `X` and its immediate neighbor `Y` on the right when that
neighbor was alphabetic. For comparison we used another eligible page's proposed
`Y` at the same width and return offset, still requiring the combination to be
new on the receiving page. The controls below are sums of the fractions that
would match, over pages with alternatives. Holding the opening neighbors fixed
also requires the same two tokens after the initial `X`.

| Where `X Y` must be new | Hold opening neighbors fixed | Compared | Found later | Controls |
| ----------------------- | ---------------------------- | -------: | ----------: | -------: |
| Visible opening         | No                           |    2,222 |         170 |    67.69 |
| Visible opening         | Yes                          |    1,740 |         125 |    76.89 |
| Entire introduction     | No                           |    1,873 |          89 |    50.82 |
| Entire introduction     | Yes                          |    1,502 |          67 |    51.09 |

The last comparison gave 62 vs 50.45 on 1,429 clear test pages and only 51 vs
49.58 on 1,480 development pages overall. Evidence for a new neighbor beyond the
introduction is mixed. None of these checks establishes that the writer could
choose the later position correctly.

## Replay

Examples adapt text by English Wikipedia contributors from the
[1 November 2023 snapshot](../../corpus/README.md) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Links identify
articles by page ID. Token spacing and case have been restored for readability.
The [full articles](../../corpus/articles/README.md) enter only the checks.
Prepare both corpora and run the [writers](../), including the Suffix and
exposure checks, first.

From the repository root, replay the [fit](test-fit.tsv) and
[reference](test-role.tsv) ledgers and compare all [counts](results.txt).

```bash
d=ai/training/recurrence/reading
sha256sum -c "$d/before.sha256" "$d/results.sha256"
sha256sum -c "$d/../issued.sha256" "$d/../rechecked.sha256"
python3 -m unittest ai.training.recurrence.reading.test_reading
for check in score title reuse; do
  python3 -m ai.training.recurrence.reading.$check test
done | diff -u "$d/results.txt" -
python3 -m ai.training.recurrence.reading.score test 21880383 26359802
python3 -m ai.training.recurrence.reading.reuse test 17105939
```

Use `dev` in place of `test` for the pilot. The [assignment script](deal.py) can
regenerate anonymous packets with
`python3 -m ai.training.recurrence.reading.deal test` under
`tmp/symbols/recurrence/reading/test/`. Each fresh session received one packet
and its rubric with instructions to read only those files and write one adjacent
`.votes` file. Ledgers retain packet, local number, display digest and grade.
[Replay](ratings.py) verifies every assignment and display. New sessions can
produce different grades.
