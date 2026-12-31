# Four uses of one spelling

Can a word we have never seen in books have distinguishable Meanings? The
[paper](../../../symbols.md#alignment-by-mobility) suggests comparing what else
can occupy its position. **The alternatives distinguished two readings in 530 of
941 questions** (56.3% against 50% chance). They also worked on 172 of 309
questions whose central spelling never occurred in the training books. Literal
matches scored higher overall. Using a second passage selected by inferred
Meaning did **not** improve two-way continuation.

## How a missing word can serve as the origin

Consider this invented example, setting aside the exposure limits of the
experiment. Four passages end with the same Mass.

| Passage                    | Earlier observation | Alternative for the last position |
| -------------------------- | ------------------- | --------------------------------- |
| They passed a steep bank   | steep slope         | slope                             |
| They passed a local bank   | local office        | office                            |
| They passed a central bank | central office      | office                            |
| They passed a muddy bank   | muddy slope         | slope                             |

Drop words shared across the passages. In the first row, `steep` is at −1 from
`bank`. It was also at −1 from `slope`. The same observation about `muddy` lets
us pair the first and fourth uses. The other two share `office` as an
alternative. The books need never have said `bank`. If we also saw
`slope collapsed` and `office closed`, we could use those observed +1 positions
in choosing which passage to continue with `collapsed`.

In the experiment, take any eligible Mass U at signed position i from X. For
every candidate R, check if i occurs in
[M(U,R)](../../../symbols.md#4-combining-the-matrices). This checks the same
position as asking if −i occurs in M(R,U). Combine the alternatives admitted by
at least one known position. Compare two passages by the fraction of their
combined alternatives they have in common. The **central word and all other
visible words are excluded** from the alternatives. Individual observations can
come from different book paragraphs. A candidate that fits one position can make
little sense in the complete passage.

## What was held out

The [plan](plan.md) specified the comparisons before scoring. We observed
2,332,867,406 tokens in [28,390 English books](../../corpus/README.md) after
[setting aside likely reference works](../opposites/screen.py). Each paragraph
supplied positions including punctuation. We used six positions on either side,
folded case, and kept alphabetic alternatives seen 1,000 to 1,000,000 times. A
visible alphabetic cue needed just one observation up to that same ceiling. For
the main rule, remove cues shared across passages.

The [English dictionary](../../corpus/entries/README.md) supplied questions and
answers. Each question has two uses on each side. The center spelling is
identical in all four, including case. Each side covers the same two distinct
senses under a single entry. Decide which pairing preserves the senses by
summing the two comparisons for each assignment. All ties receive half credit.
We saved predictions before scoring with the entry keys.

We drew **5,716 questions**, one per folded spelling. We set aside questions
where any of the four passages shared a run of six alphabetic tokens anywhere in
a training book, or all its alphabetic tokens for shorter passages. This
conservative screen catches common phrases as well as direct quotation. The
stricter check also removes reused sequences of four covering X and applies both
checks to three earlier English collections. See the
[question counts and source checks](tables/questions.tsv).

| Uses compared                                                  | Spellings |   Right |  Ties |      Score | Descriptive bounds |
| -------------------------------------------------------------- | --------: | ------: | ----: | ---------: | -----------------: |
| **After the six-word book check**                              |   **941** | **530** | **0** | **56.32%** |    **53.15–59.49** |
| Example to quotation                                           |       207 |     115 |     0 |     55.56% |        48.77–62.34 |
| Quotation to quotation                                         |       635 |     366 |     0 |     57.64% |        53.79–61.48 |
| Example to example                                             |        99 |      49 |     0 |     49.49% |        39.60–59.39 |
| No eligible cue repeated across passages, at least one in each |       694 |     381 |     0 |     54.90% |        51.19–58.60 |
| X absent from the retained training books                      |       309 |     172 |     0 |     55.66% |        50.12–61.21 |
| Stricter check                                                 |       656 |     374 |     0 |     57.01% |        53.22–60.80 |
| Before either check                                            |     5,716 |   3,159 |     2 |     55.28% |        54.00–56.57 |

The middle rows are subsets of the first. The sample consists mostly of
quotations. The mixed example and quotation result remains uncertain on its own.
Across all questions, we could [locate](source.py) all four passages with their
exact emphasis under unique source definitions in **412** cases. All 412
pairings agreed with the extraction. These gave 228 correct decisions overall
but only 66 of the 135 passing the six-word check. That subset has 72
examples-only questions. Agreement with an editorial grouping can reflect
syntax, subject matter or a recurrent phrase as well as Meaning.

## Where the evidence lies

| Rule on the same 941 questions                      |  Score |
| --------------------------------------------------- | -----: |
| Observed signed positions                           | 56.32% |
| Reflect all cues to the other side of X             | 56.64% |
| Same distance, either side                          | 56.96% |
| Anywhere within six positions                       | 55.26% |
| Require at least two supporting positions           | 54.25% |
| Require all retained positions                      | 52.71% |
| Compare just the sizes of the alternative sets      | 51.75% |
| Rotate one set by a rank in book exposure           | 52.82% |
| Literal alphabetic Masses at any offset             | 61.37% |
| Literal alphabetic Masses at the same signed offset | 61.32% |

Across the 3,764 passages, a median of three retained positions admitted a
median of **16,029.5** alternatives from 39,119 possibilities. Requiring all
positions cut this median to 209. For the one-position check 879 questions had
at least one alternative in every passage. Requiring all positions reduced that
to 575. See [coverage](tables/coverage.tsv).

The signed rule beat comparing set sizes by 4.57 percentage points and rotation
by 3.51, with paired bounds of 1.06–8.08 and 1.26–5.75. Rotation preserves sizes
while usually matching alternatives of similar exposure. The exact direction has
weaker evidence. Reflecting every passage retained almost all the advantage. The
literal checks used every visible alphabetic Mass, including shared and very
common ones. The [follow-up](check/README.md) asks whether inferred alternatives
help when those literal checks tie.

**More observations did little for this decision.** With vocabulary fixed, the
first 12,000 books gave 534 correct. The full collection changed 44 decisions,
helping 20 and hurting 24. Requiring a signed observation in both disjoint book
collections gave 531 correct. The combined table contains 654,493,048 distinct
ordered Mass pairs with a signed offset, including extra entries for checking
continuation offers. Of these, 246,599,672 occur in both collections.

### Which positions reverse?

In the [audit of the full table](reciprocal.tsv) all 478,222,894 directed
positions available for lookup with **the two words exchanged** had the required
opposite sign. This checks the implementation of M(U,R) = −M(R,U).

Keep **the same ordered pair** instead. How often does an observed position also
appear with its sign reversed? Across all supported signed positions, the share
is 30.61% at one step, 46.69% at two, 52.77% at three and 55.47% at six. Count
an observation of both signs once in each direction. These are shares of
distinct positions in the recorded book table, irrespective of how often they
occur or which questions use them. They give some reason to expect alternatives
from more distant cues to overlap under reflection.

## Can we continue the right passage?

In 452 screened questions, the final two uses were followed immediately by
different alphabetic words. Give these two words in alphabetical order. Show
**only the five positions before X** in each use, X and the offers. Hide
everything after X, including in the reference passages. Which prefix should
take which next word? Compare a prefix's alternatives with those that have been
observed one position before the offer. Recompute the pairing of passages from
the prefixes alone.

| Two-way decision                                          | Right | Tied | Wrong |  Score |
| --------------------------------------------------------- | ----: | ---: | ----: | -----: |
| Pairing the supplied prefixes by sense                    |   232 |   36 |   184 | 55.31% |
| Assigning next words directly from observed cue positions |   125 |  256 |    71 | 55.97% |
| Assigning next words from the prefix's own alternatives   |   242 |   12 |   198 | 54.87% |
| Using only the inferred companion's alternatives          |   227 |   28 |   197 | 53.32% |
| Adding the inferred companion's score to the prefix's own |   242 |    5 |   205 | 54.09% |
| Adding the companion from the recorded sense              |   237 |    5 |   210 | 52.99% |
| Adding the companion from the other sense                 |   238 |    5 |   209 | 53.21% |

The inferred companion helped on 29 and hurt on 32, a change of −0.77 points
with bounds of −4.14 to +2.59. Even supplying the recorded companion gave little
separation from supplying its opposite assignment. This is a constrained choice
between two actual continuations of the same spelling. Both the menu and the
requirement to use each offer once provide information that an open writer would
lack.

See the [complete rates](tables/rates.tsv),
[paired differences](tables/differences.tsv) and
[reproduction guide](reproduce.md). Bounds use 1.96 standard errors across
spellings. The spelling groups can share topics, sources and book evidence, and
the related checks have no adjustment for multiplicity.
