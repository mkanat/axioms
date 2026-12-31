# Completing a correction notice from the book so far

A reader of PG-19 book pg52506 sees this sequence. Spacing follows the corpus.

> Page 206 , “ Madge ” changed to “ Badge ” ( a certain Proficiency Badge )
>
> Page 217 , “ Committe ” changed to “

The writer produced `Committee ” ( of the Local Committee )`, exactly through
the paragraph boundary. It found `Committee` earlier in this same book. In the
previous notice, the second `Badge` ended a four-token excerpt from the book.
The writer kept those three preceding positions and filled them from a passage
ending at `Committee`. Simply changing the earlier word would have given
`a certain Proficiency Committee`.

**Most of the success was in finding one word.** On 9,776 openings with strong
evidence from the intervening phrase, the combined writer recovered 6,773 next
tokens (69.28%). A simple comparison of spelling and frequency with access to
the same book recovered 6,658 (68.11%). On the wider sample of 29,151 openings
the simple rule won. Of 8,225 endings with at least two distinct alphabetic
words, only 61 were recovered exactly.

## What the reader could know

In “Position vs Mobility”, [Similarity from Symbols](../../../../../symbols.md)
distinguishes “where a symbol is” from “where a symbol can be.” We used three
scales of alignment. We aligned letters in words, words on either side of a
phrase, and notices with earlier positions in the same book. We proposed the
procedures and thresholds in the [plan](plan.md). Like the
[Mass study](../../../../mass/README.md), we ask which movements recur across
otherwise different spellings. Here there is no supplied list of alternatives.

The [two-choice study](../plan.md) had already examined complete notes in these
books. We froze the open procedure before running it on the later half. The
first 14,300 training books supplied the phrases, spelling changes and evidence
about the order of corrections. Outside the original note blocks, 1,160,760,653
tokens supplied 2,373,553 distinct alphabetic forms. The next 14,300 books were
the main evaluation. An earlier paragraph of the current book could supply
evidence, including finished notices. No evaluation book contributed evidence to
any other book.

We supplied a way to find possible notes. After seeing the letters `transcrib`
or `errata`, the reader watches for one quoted alphabetic word X followed by one
to six tokens and another quote, in that paragraph or the next 74. Searching
anywhere after such a cue avoids learning the end of the book in advance. Keep
the opening even if it ends the paragraph. Predict before reading a word, its
length, a closing quote or whether anyone corrected anything. Preserve case.
Empty answers always fail.

- **All** includes 29,151 openings in 3,453 books. Among these, 1,478 were
  immediately followed by a paragraph boundary.
- **Strong** includes 9,776 openings in 1,441 books. The intervening phrase
  consists of alphabetic tokens. In earlier notices, at least two books
  supported one side as the only spelling found outside the notes and at least
  four times as many supported it as the other side. This is visible at the cut.
  `changed to`, `to` and `corrected to` account for 4,824, 1,909 and 1,098
  openings respectively.
- **Distinct** is a diagnostic after writing. Of 9,198 strong openings with a
  different alphabetic word next, 1,838 had that unordered spelling pair in
  either search of earlier notes. From the other 7,360 keep the first occurrence
  per pair, excluding pairs already observed in a closed notice in this book.
  This leaves 6,826 in 1,279 books.

## Which Mass goes next?

Align at both ends, keeping at least one letter and allowing an interval of up
to two changed letters per spelling. A single change or adjacent exchange costs
less than a wider change. Also try previously observed changes at the same
flanking letters or boundaries to construct forms outside either inventory.
Among strong openings, the median number of choices was 90. The median number
also found in the visible body was one. The pool contained the actual answer
8,222 times (84.10%). It excludes X itself, which recurred 341 times, and all
nonalphabetic tokens, which occurred 237 times.

Each cell counts exact next tokens. `Simple` prefers a body match, then any
attestation, then lower cost, higher body count and higher earlier count. The
letter comparisons use earlier pairs oriented toward the spelling attested alone
outside the earlier notes. They prefer changes seen between the same flanks,
then at either flank, then anywhere. A literal pair can take precedence over
cost. The [implementation](writer.py) specifies the ties and controls.

| Choice                                           | All 29,151 | Strong 9,776 | Distinct 6,826 |
| ------------------------------------------------ | ---------: | -----------: | -------------: |
| Replay earlier answer to X and phrase            |        861 |          790 |              0 |
| Most frequent aligned form in earlier books      |      4,385 |        4,050 |          2,997 |
| Lowest cost then frequency in earlier books      |      5,904 |        5,457 |          3,981 |
| Prefer this book and frequency, ignore cost      |      6,044 |        5,495 |          4,220 |
| Lowest cost then frequency in this book only     |      6,961 |        6,452 |          4,835 |
| Simple                                           |      7,281 |        6,658 |          4,999 |
| Simple with literal pair priority                |      7,392 |        6,755 |          4,992 |
| Count changes without flanking letters           |      7,237 |        6,661 |          5,056 |
| Count changes with flanking letters              |      7,339 |        6,751 |          5,084 |
| Reverse the changes with flanking letters        |      7,171 |        6,594 |          4,993 |
| Learned, using literal pairs and flanks          |      7,392 |        6,788 |          5,077 |
| Directed, choosing the side by phrase            |      7,073 |        6,772 |          5,051 |
| Simple with book order before frequency          |      7,298 |        6,675 |          5,021 |
| Joint, directed with book order before frequency |      7,074 |        6,773 |          5,052 |

On strong openings the planned joint comparison gained 581 and lost 466 against
simple. It improved 281 books and hurt 194. Equally weighting books gives 61.48%
versus 60.60%. Removing any one book leaves a net gain of 108 to 123 tokens. On
all openings, joint lost 207 net to simple, with equal-book means 18.14% versus
18.97%. The learned rule that always favors the attested spelling outscored
joint in all three columns.

In pg35750, paragraph 2023, cut 246, `questor` could become either `questo` or
`quaestor` at the lower cost. Each occurred once in the body. One earlier pair,
`questiones → quaestiones`, showed adding `a` between `u` and `e`. This picked
the correct `quaestor`. At cut 86 of that same paragraph, flank evidence picked
`vitiosus` for `vitious`. The simpler rule picked the correct `vicious`, present
four times against one. The English books also contain other languages.

## Knowing the direction still leaves a spelling to find

For 9,385 strong openings, the phrase predicted that the next spelling would be
the attested one. Joint got 6,744 and simple got 6,611. For the other 391, the
first spelling was expected in the body. Only 43 actual next tokens were there.
Favoring absent spellings and reversing the letter evidence gave 29 hits against
47 for simple. On the 826 strong openings whose next token was absent from the
visible body, the earlier inventory alone got 235 and joint got 160.

Only two of 142 alphabetic targets absent from **every** earlier learning book
and the visible prefix were written correctly by joint. Both guesses dropped `i`
between `t` and `o`. Twelve earlier pairs supported that reverse change,
including `attention → attenton`. It produced `confederation → confederaton`
(pg34751, paragraph 9, cut 42) and `justification → justificaton` (pg41856, 946,
26). These are two uses of one pattern. The candidate pool could have supplied
52 of the 142.

After writing, we [matched](ratings.py) all 552 independently graded
[two-choice excerpts](../review.md) by exact coordinates. Among the 205 with
strong phrases, readers agreed that 154 reported using the second spelling, 41
the first and seven neither. Three were unclear. The predicted direction agreed
on all 195 definite changes. Yet joint wrote only 80 of the 154 second-side
answers and one of the 41 first-side answers. Simple got 86 and one. This was a
stratified set of complete pairs. It tests what the phrase distinction captured
and cannot estimate the prevalence of true corrections. The reader grades were
never input to the writer.

## Does the position of a previous correction help?

When a previous notice with the same phrase and mark supplies a unique location
in the body, use that as the origin. Of 218 earlier books where we could compare
such positions, 206 tended forward, six backward and six tied. On 815 strong
second-side openings in 225 later books, there was an origin and more than one
closest spelling in the body. Frequency picked 356. Taking the first of these
words encountered from the origin gave 373 in the learned direction and 310 in
reverse. Starting at either book boundary gave 291 and 318. The forward walk
beat the reverse on 140 cases and lost on 77.

Letter evidence was stronger. Learned got 397, and using order to resolve
remaining ties gave just one more. In pg52506 (1673, 9), the previous origin was
`majority`. For `Form`, the walk picked the correct `From`, 240 positions later.
Frequency picked `For`. Joint picked `Farm`, which occurred only before the
origin.

## Can we write the rest?

We reused a prior notice with the same phrase and mark. When a quoted word
recurred in that notice, we aligned its surroundings against the body, then
tried to transfer that interval around our new word. The
[passage code](passage.py) limits the search to the first 32 occurrences per
word and the earlier tail to 64 tokens. All writers below except literal replay
use the same joint first word. The first two columns require the exact remaining
tokens including punctuation and the paragraph boundary. The third checks only
the first three alphabetic tokens where there are at least three.

| Continuation                                          | Full 9,776 | Full with distinct words 8,225 | First three words 8,068 |
| ----------------------------------------------------- | ---------: | -----------------------------: | ----------------------: |
| Replay prior tail                                     |         14 |                              4 |                      10 |
| Word and closing mark                                 |        251 |                              0 |                       0 |
| Change old word everywhere                            |        565 |                              8 |                     226 |
| Transfer offsets to first usable occurrence           |        601 |                             44 |                     377 |
| Use two positions on each side near the prior passage |        591 |                             34 |                     501 |
| Transfer offsets near the prior passage               |        618 |                             61 |                     445 |

The transferred offsets supplied 53 extra exact endings in 45 books on 2,386
attempts. The fixed width won on the shorter three-word check. The opening
example is pg52506 (1666, 9). In the same book at (1648, 9), after
`“ anl ” changed to “`, the procedure wrote `an ” ( then tie an overhand knot )`
instead of `and ” ( and slugs as food )`. Finding a real passage can make a
wrong choice look plausible.

A [verbatim check](verbatim.py) found none of the 61 longer correct endings as
contiguous token sequences in the earlier books and just one in the visible
prefix. All 53 transferred inner passages were already in the prefix. The
evidence supports recombination of words, marks and excerpts. It shows little
ability here to write new prose.

## Checks on other books

The original procedure used unchanged evidence on PG-19 development and test.
None of the strong openings predicted a first-side spelling or qualified for the
order tie break. The small counts limit comparisons.

| Split               | Openings | Books | Simple | Joint |
| ------------------- | -------: | ----: | -----: | ----: |
| Development, all    |       95 |     7 |      8 |     9 |
| Development, strong |        3 |     1 |      2 |     3 |
| Test, all           |      201 |    22 |     55 |    52 |
| Test, strong        |       58 |     9 |     47 |    47 |

An [independent scan](audit.py) matched all 29,447 cuts and targets across the
three samples. We physically removed everything after the opening quote and
reran 405 selected cases from the main half, all 95 development cases and all
201 test cases. The candidate counts, directions and every predicted word and
ending were unchanged.

## Follow-ups suggested by the errors

These checks used results from the main sample to pose their questions.

1. [Earlier positions in the same notice](earlier.md). A nearby spelling earlier
   in the paragraph helped for first-side phrases, gaining 11 and losing one,
   but six gains came from one book. Over all strong openings, taking the
   nearest earlier spelling lost 56 net. A much stronger signal was an earlier
   instance of the same X, phrase and mark in this book. Replaying its word got
   249 of 277, gaining 74 without a new word loss. Requiring positions in a
   previous paragraph alone gained 56. Same-paragraph reuse alone gained 18.
   These gains include literal repetition.
2. A previous notice that retained its word but added punctuation suggested
   applying the same operation to X. This got just six of 38. Requiring X
   followed by those marks in the body kept all six successes among eight
   remaining attempts, including `Staggering . "` in pg52924 (1151, 9). The
   combined earlier example and punctuation rules took joint from 6,773 to 6,852
   words and from 6,188 to 6,283 complete short quotations. They took learned
   from 6,788 to 6,867 words. Neither rule applied on the small development or
   test sample.
3. [Use order before spelling](position.md). On the same 815 ambiguities, rank
   only forms attested after the previous origin if there are any. This raised
   learned from 397 to 419, with 26 gains and four losses in 24 improving books
   and four declining ones. Reversing the sign gave 344. Among 531 cases with no
   earlier pair, the corresponding counts were 250, 273 and 209. The motivating
   `Form` example still failed, this time with `For`. Excluding an earlier
   candidate leaves other plausible words.

For an [internal stability check](stability.md), we rebuilt the evidence from
only the first 7,150 books and applied the same positional restriction to the
next 7,150. Of 326 qualifying openings in 108 books, learned recovered 138,
restricting to later positions recovered 148 and reversing the sign
recovered 123. All ten gains came on the 242 openings without a previous pair,
across nine books with no losses. These books had already contributed to design
counts, including the prevalence of forward movement.

The clearest evidence of **Meaning** here is narrow. We could often tell which
side the editor presented as the replacement. That distinction helped identify a
kind of position to look for. It was much less useful for inventing the other
spelling. Evidence of **Mobility** at book scale also affected which words were
worth comparing by **Mass**. On ambiguous openings, requiring a position in the
observed direction before comparing letters worked better than waiting for a
tie.

## Reproducing the run

From the repository root use Python 3.12 or later. The recorded run used
3.14.11. Prepare [PG-19](../../../../corpus/README.md) and the earlier
[two-choice tables](../plan.md). If those tables are already present, start at
the line with `order`.

```bash
notices=ai.training.parallel.revision.errata
here=ai/training/parallel/revision/errata/open
python3 -m "$notices.collect" learn
python3 -m "$notices.collect" check
python3 -m "$notices.frequency"
python3 -m "$notices.open.order"
sha256sum -c "$here/before.sha256"
python3 -m "$notices.open.run" check dev test
sha256sum -c "$here/after.sha256"
python3 -m "$notices.open.report" check dev test
python3 -m "$notices.open.ratings"
python3 -m "$notices.open.audit" check dev test
python3 -m "$notices.open.verbatim"
sha256sum -c "$here/earlier.sha256" "$here/position.sha256" "$here/stability.sha256"
python3 -m "$notices.open.earlier" check dev test
python3 -m "$notices.open.position"
python3 -m "$notices.open.stability"
python3 -m unittest discover -s "$here" -p 'test_*.py'
```

The open writer needs only the learning half of the two-choice tables. The
second table is used for the independent reading comparison after writing. The
output records live in `tmp/symbols/parallel/revision/errata/open/`. Paragraph
numbers start at zero. A cut counts visible tokens in its paragraph. The three
JSONL files contain all answers, source coordinates, target lengths, first three
alphabetic words and up to 128 tokens of each target. Predicted endings are
shorter than that cap. Scores require the actual length. The
[prediction hashes](before.sha256) and [output hashes](after.sha256) can detect
accidental changes. They record this run and cannot prove when it took place.
