# Would a reader understand a name the writer just constructed?

Given [Outward Bound New Zealand](https://en.wikipedia.org/?curid=57528141) and
an opening parenthesis, the [writer](../README.md) supplied `OBNZ )`. Two
readers accepted it. Two others, who saw only the opening, independently
suggested `OBNZ`. The author wrote it there and used it again 25 paragraphs
later. Only **29 articles** combined both readers' acceptance, two other readers
suggesting those letters, an exact match and later reuse.

Across **716 articles**, both readers accepted **412** proposed continuations,
but only **60** were the author's next two tokens. Among the other 352 accepted
answers, only **two** appeared later in ordinary positions on the same page. We
can measure a locally understandable expansion, a possible place for a short
form, and the author's actual choice separately.

## The test

The writer applies [Similarity from Symbols](../../../symbols.md) at two scales.
It aligns words at an opening parenthesis and letters at the starts of those
words. Which positions contributed letters in earlier alignments? An observed
pattern of contributing positions turns a visible Collection into a new written
Mass. We asked whether readers could recover the extent of that Collection from
the resulting letters.

The [first plan](plan.md) followed a 40-article development pilot. We used the
[full English Wikipedia articles](../../corpus/articles/README.md) from
November 2023. On 860 held-out occasions the writer called **Prefer** chose
initials whose spelling was absent as a token in any case from 3,559,279,376
training tokens. The [selection](packet.py) used a fixed digest of the article
and position to retain one occasion per eligible article. The author could have
written anything after the mark. We chose openings where Prefer wanted to invent
initials, so the comparison favors that use. The
[all-opening comparison](../README.md) measures how well each writer recognizes
the occasion.

We gave 96 fresh AI reader sessions the same [instructions](reader.md). Each saw
64 openings, with up to twelve preceding tokens, the mark and one proposed
continuation. We preserved spelling, punctuation, case and explicit paragraph
End. Readers saw no title, authorship, method or other continuation for the same
hint. Two separate assignments shuffled both the readings and their order. A
shared hint and identical continuation received the same two votes wherever they
recurred. The readers used the same underlying model and may have encountered
the texts before. Blinding the origin leaves possible clues in the text itself,
particularly an unfamiliar abbreviation. Reader judgments have no role in the
writer, training or selection.

## Two positions after the mark

An acceptance requires **two A grades** for a natural local continuation. For a
word of two through seven ASCII capitals followed by `)`, readers also gave the
first position of the expression it appeared to abbreviate. The **start** column
requires agreement on a positive position, and **both** requires start and
acceptance. A zero can mean either no clear expression or a continuation outside
that form. The last two columns count openings where only one of Prefer and the
row's proposal earned acceptance.

| Continuation on the same 716 openings                                   | Exact | Capitals and close | Accepted | Start | Both | Prefer alone | Other alone |
| ----------------------------------------------------------------------- | ----: | -----------------: | -------: | ----: | ---: | -----------: | ----------: |
| Prefer, positions learned with likely omissions marked                  |    60 |                716 |      412 |   618 |  410 |            — |           — |
| Literal, most frequent continuation after a repeated suffix or fallback |    21 |                288 |      261 |    16 |   16 |          278 |         127 |
| Skip, consecutive capital initials allowing marked omissions            |    53 |                697 |      354 |   533 |  345 |           69 |          11 |
| Equal, positions learned without the omission sign                      |    52 |                716 |      384 |   588 |  381 |           38 |          10 |
| Reverse, same letters in reverse order                                  |     2 |                716 |        3 |     2 |    2 |          409 |           0 |
| Author                                                                  |   716 |                183 |      655 |   150 |  149 |           46 |         289 |

Skip and Equal retain Literal when they cannot form a spelling. We kept
identical continuations in the totals. Prefer changed 203 of Skip's and 151 of
Equal's proposals. Reversal was an easy check. Among the 714 changed reversals,
just one earned acceptance. It was also the author's answer, `PLRA` for the
[Authentic Radical Liberal Party](https://en.wikipedia.org/?curid=39048040).

All 618 agreed starts for Prefer matched its first contributing word. In **208**
of those cases at least one reader still rejected the continuation. Another
reason to separate the tests is that 533 openings had no short form and close in
the actual text. The readers accepted 259 of Prefer's guesses and 484 of the
actual continuations there. Even when **all five** proposals missed the author,
338 of 632 Prefer proposals earned acceptance. In 306 of Prefer's 352 accepted
misses, the actual alternative also earned acceptance.

## Can readers identify the same Collection unaided?

Seeing a plausible abbreviation can suggest where to start reading. In a
[second protocol](alone/plan.md), 28 new sessions saw only the original
openings. We asked for the first position of a coherent expression ending at the
mark and, optionally, a natural short form. The [instructions](alone/reader.md)
still drew attention to abbreviations. Two readers chose the same positive start
688 times and offered the same spelling 331 times. On 311 occasions neither
offered a spelling, on 47 only one did and on 27 they offered different
spellings. They agreed positively on both fields 328 times.

| Rule                         | Spellings offered out of 716 | Matched agreed start out of 688 | Matched agreed spelling out of 331 | Matched both out of 328 |
| ---------------------------- | ---------------------------: | ------------------------------: | ---------------------------------: | ----------------------: |
| Prefer                       |                          716 |                             472 |                                215 |                     212 |
| Equal                        |                          716 |                             384 |                                182 |                     179 |
| Skip                         |                          690 |                             419 |                                181 |                     178 |
| Consecutive capital initials |                          604 |                             319 |                                143 |                     142 |
| Author                       |                          183 |                               — |                                102 |                       — |

An unavailable construction supplies no start or spelling here. The author
supplies no reference start. All 215 matches to Prefer's spelling also earned
acceptance when shown. Of these, 159 differed from the actual continuation.
Counting every opening, Prefer matched both fields **212/716** times. On one
example per distinct hint, the corresponding count was 211/706.

Readers identified the writer's start on both tasks 470 times. Another 148
matches occurred only with the suggestion visible, two only without it. The
readers and questions changed together, so that difference cannot isolate the
effect of seeing the letters. One illustration comes from the
[discussion of the Digital Millennium Copyright Act in the United States](https://en.wikipedia.org/?curid=163901).
Both readers shown `DMCAUS )` traced it to `Digital` but found the insertion
implausible. Both readers of the opening alone picked `United` and wrote `US`.
The author continued with `and similar`.

## What changed when the writer learned which words to skip?

In an [exploratory comparison of the spans](span.txt), **148 of the 151**
different spellings between Prefer and Equal changed the first contributing
word. Prefer began earlier 136 times. On those 136 openings the two readers
without suggestions agreed with Prefer's start 96 times and Equal's six times.
Against Skip, Prefer shortened 173 names and matched 73 agreed starts to
Skip's 32. This sample tells us very little about choosing **interior** letters
while holding the name's extent fixed.

| Writer's span compared with the two readers of the opening alone | Articles | Both readers shown the spelling found that start | Both accepted | Exact |
| ---------------------------------------------------------------- | -------: | -----------------------------------------------: | ------------: | ----: |
| Same                                                             |      472 |                                              470 |           376 |    58 |
| Writer included earlier words                                    |      123 |                                               44 |            14 |     1 |
| Writer began later                                               |       93 |                                               78 |            15 |     1 |
| No agreed positive start from opening alone                      |       28 |                                               26 |             7 |     0 |

Even when the first letters allow readers to reconstruct the writer's span, they
can prefer a different unit. Agreement on the span is evidence for a shared
reading of the visible words. It leaves the actual Meaning, the conventional
short name and the next thought open.

## Did anyone actually use the proposed word?

We [checked the text afterwards](context.py) for the same uppercase token beyond
the two positions, excluding later `( WORD )` labels. Of the 60 exact matches,
32 occurred later and 19 in later paragraphs. Three appeared earlier too. Both
readers accepted all 32. In 29 of these the readers of the opening alone also
agreed with the writer on the start and spelling. Of the 656 misses, the only
two later uses were both among the 352 accepted. Both also matched the readers'
suggestions from the opening alone.

- After
  [South San Francisco High School](https://en.wikipedia.org/?curid=4842151) the
  author wrote `known colloquially`. The proposed `SSFHS` occurs eight
  paragraphs later in `SSFHS Earth Club`.
- After
  [Siddhartha Boarding Higher Secondary School](https://en.wikipedia.org/?curid=40646061)
  the text has empty parentheses followed by a comma. The same paragraph then
  introduces `SBHSS` in words. Both readers rejected the actual two positions. A
  fragment of extracted markup can make the author look worse.

Article reuse is sparse and dependent on the original article. An unused
abbreviation may still make sense, and the same spelling can denote something
else. The linked excerpts are from the 2023 snapshot by Wikipedia contributors
under the [corpus terms](../../corpus/README.md).

## Checks

Of 3,072 distinct displays, readers agreed on 2,975 full grades and on 2,976
decisions to accept or decline. No reader marked an opening unusable. Of 2,132
displays with capitals and close, both gave a positive start for 873 and agreed
on 868 of those. Dropping all comparisons touched by any one reading session
left Prefer's net gain in acceptances between 132 and 158 over Literal, 49 and
59 over Skip, and 23 and 30 over Equal.

| Openings retained                                       | Articles | Prefer accepted | Literal | Skip | Equal | Author |
| ------------------------------------------------------- | -------: | --------------: | ------: | ---: | ----: | -----: |
| No repeated paragraph or 32-token span in training      |      685 |             399 |     240 |  346 |   372 |    626 |
| Distinct visible openings                               |      706 |             411 |     252 |  354 |   382 |    645 |
| Entire paragraph up to the mark visible                 |      271 |             146 |     105 |  134 |   126 |    241 |
| No isolated straight quote or apostrophe in any display |      692 |             400 |     250 |  342 |   372 |    634 |

None of the 445 clipped hints placed Prefer's inferred start right at the cut,
but an earlier name could still extend beyond it. No opening or continuation
contained two consecutive isolated apostrophes. In 51 cases Literal proposed a
different short form of the same length. Prefer earned 35 acceptances there and
Literal two. The corresponding comparisons with Skip and Equal have only two and
four such cases.

## Replay

After the [parent study's preparation](../README.md), run from the project root.
The first checksum covers the first plan, reader instructions, selection,
grading and pilot votes. The second covers the follow-up plan and instructions.
The third checks the stored readings. Replaying requires no new readers. The
programs regenerate the shuffled assignments and verify the packet number, local
row, digest of the displayed text and validity of every response.

```bash
sha256sum -c ai/training/initials/reading/before.sha256
sha256sum -c ai/training/initials/reading/alone/protocol.sha256
sha256sum -c ai/training/initials/reading/votes.sha256
python3 -m ai.training.initials.reading.rate
python3 -m ai.training.initials.reading.rate --split test
python3 -m ai.training.initials.reading.context --split test
python3 -m ai.training.initials.reading.alone.compare
python3 -m ai.training.initials.reading.span 57528141 39048040 163901 4842151 40646061
python3 -m unittest ai.training.initials.reading.test_packet ai.training.initials.reading.test_context ai.training.initials.reading.alone.test_alone
```

The [main counts](test.txt), [context checks](context.txt),
[unaided readings](alone/test.txt) and [span counts](span.txt) correspond to the
last four reports, omitting individual examples. The [pilot](dev.tsv) and
[test](test.tsv) vote files end with grade and start. The
[second reading](alone/references.tsv) ends with start and optional spelling. To
inspect anonymous task sheets, run the modules
`ai.training.initials.reading.packet --split test` and
`ai.training.initials.reading.alone.pack` with `python3 -m`. The sheets and the
combined per-page table from `alone.compare` live under
`tmp/symbols/initial-reading/`.
