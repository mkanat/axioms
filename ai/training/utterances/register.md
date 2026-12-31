# Do the changes work in books?

A word can move the same way in two collections even when only one collection
has enough examples to show it. We found an especially sharp difference between
[Tatoeba](../corpus/tatoeba.md) and [PG-19](../corpus/README.md). In matched
training samples, the [two-position rule](README.md) learned **90,846**
directions of change from the first collection and **3,660** from the second.
Both contained **1,301,598 distinct utterances** with identical counts at every
length and final mark.

We first tried transferring the original Tatoeba rules to book passages. Then we
matched training samples and tests, looked for opportunities to answer, and gave
the two sets of rules identical words to change. These are exploratory
follow-ups to the [four-word study](design.md).

## Take the same writer into a book

Given `I wouldn't worry like`, the writer found
[CK's Tatoeba row 2538740](https://tatoeba.org/en/sentences/show/2538740),
`I wouldn't worry about it if I were you.` When `about` changed to `like`, `it`
became `that` in five of seven observations. This gave
`I wouldn't worry like that if I were you.` It matches
[Gutenberg 28988](https://www.gutenberg.org/ebooks/28988), paragraph 38,444 in
the combined PG-19 test file, counting from zero. A speaker had just used
`worry about it` in the same paragraph. The writer saw only four words.

On `Father can take care`, the rule changed `of himself.` to `of me.` The
exchange `Tom` → `Father` had accompanied `himself` → `me` twice in two
observations. Keeping the words in
[CK's row 1095636](https://tatoeba.org/en/sentences/show/1095636) would have
matched [Gutenberg 26239](https://www.gutenberg.org/ebooks/26239), paragraph
69,938. Both readings are possible. The changed word affects who receives care.
The Tatoeba examples and adaptations above use
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).

Use the [59 screened test books](../corpus/overlap.md). From paragraph Start or
immediately after a period, exclamation mark or question mark, take every
interval through the next such mark. Require all intervening tokens to start
with letters or digits and at least one unshown word after the cut. This
deliberately simple definition can include headings, abbreviations and
fragments, and skips many quoted sentences. Training and test share a tokenizer.
Fold case. Reject a whole interval if its normalized words appear together
anywhere in one Tatoeba training row. For each distinct opening, take the
remaining interval with the lowest SHA-256 of its book ID, paragraph number and
start offset.

At four words, 39,743 intervals qualified before checking overlap, 457
overlapped and 36,915 distinct openings remained. At six words the corresponding
counts were 31,489, 48 and 31,288. Use the fixed Tatoeba rules and their
original training rows in ID order. Exact counts require the entire continuation
including punctuation. The last column counts the subset of exact endings with
at least three words.

| Given | Rule                            | Answered | Correct next word | Exact | Exact with ≥3 words |
| ----: | ------------------------------- | -------: | ----------------: | ----: | ------------------: |
|     4 | Copy                            |   18,388 |             1,589 |   104 |                   2 |
|     4 | Forward                         |   18,388 |             1,631 |   107 |                   3 |
|     4 | Nearest                         |   36,117 |             4,653 |   194 |                   6 |
|     4 | Close                           |   36,827 |             5,003 |    86 |                   7 |
|     6 | Copy                            |    1,921 |               159 |    27 |                   2 |
|     6 | Forward                         |    1,921 |               163 |    27 |                   2 |
|     6 | Joint then Single then Separate |    8,852 |               596 |    69 |                   5 |
|     6 | Nearest                         |   30,610 |             3,816 |   220 |                   9 |
|     6 | Close                           |   31,212 |             3,888 |   151 |                   7 |

The [second visible change](visible.md) again recovered many more sources. Here
Nearest recovered more exact endings than the combined rule. The four-word
forward rule gained four endings and spoiled one relative to copying. Its 107
exact endings came from 32 books. Every one already appeared as an unbroken word
sequence somewhere in Tatoeba training, as did all 69 exact endings of the
six-word combined rule.

There were 12,523 utterances longer than the maximum source length of twelve at
the first cut and 13,383 at the second. To check whether this explains the poor
transfer, apply the Tatoeba test success rates at each length to these book
counts, grouping everything over twelve together. That would predict 1,431 exact
forward matches at four words and 1,715 at six. We got 107 and 27.

## Match both the training and the test

Read all 37,304,246 paragraphs of PG-19 training. They contain 13,485,291
eligible intervals of 4–12 words and a mark, counting repeats. For each pair of
length and mark, take as many distinct folded rows as Tatoeba supplies in the
same group. Select by the lowest SHA-256 of `sample ` followed by the folded
row. Sort both training sets by a separate hash with prefix `order ` for
resolving ties. Each contains 10,231,979 tokens including punctuation. This
changes the original Tatoeba tie order and restricts its vocabulary to the
simple rows.

| Training observation                            |   Tatoeba | PG-19 sample |
| ----------------------------------------------- | --------: | -----------: |
| Distinct Masses                                 |    56,884 |      194,410 |
| Aligned cases before choosing direction         | 4,029,540 |      952,044 |
| Aligned cases among the 33,111 twelve-word rows |    69,605 |           47 |
| Decisions to keep a word                        |   168,428 |        5,164 |
| Decisions to change a word                      |    90,846 |        3,660 |
| Changes also selected in reverse                |    47,782 |        1,888 |

The counts include repeated support from different positions of one pair. The
corpus with many more distinct Masses gave fewer repeated alignments. Equal
length and punctuation leave substantial differences in subject matter, period,
word frequencies and how the rows were written or extracted.

Start with the four-word tests above and in the main study. Keep whole
utterances of 5–12 words absent as normalized intervals throughout both the full
Tatoeba training text and the PG sample. This leaves 87,565 Tatoeba and 24,092
book openings. In each length and mark group, take the smaller available count
from both sets by lowest SHA-256 of `confirm ` followed by the folded opening.
This gives **23,618 distinct prompts in each test**. Length and mark are used to
balance and score the tests. The writer still gets just four words.

## Where do the options disappear?

Take each test and look for an eligible source that differs at exactly one
opening word. “Known” requires all four words somewhere in the relevant
vocabulary. The last three columns use the reference after generation to ask
what **any** eligible row could have supplied. They count prompts, once each.
“Shape” means both the right length and the right mark.

| Test    | Source  |  Known | Offered | Shape possible | Exact copy possible | Exact forward possible |
| ------- | ------- | -----: | ------: | -------------: | ------------------: | ---------------------: |
| Tatoeba | Tatoeba | 23,352 |  20,390 |         16,524 |               3,714 |                  4,218 |
| Tatoeba | Books   | 21,196 |  14,012 |          9,258 |                 275 |                    276 |
| Books   | Tatoeba | 19,981 |  11,788 |          7,716 |                 399 |                    404 |
| Books   | Books   | 22,659 |  17,003 |         12,336 |                 784 |                    784 |

Now actually choose a row from the indicated source by its own opening support.
Hold that choice fixed. Copy it, apply the Tatoeba table, or apply the PG-19
table. Translate between numbering systems by literal folded spelling and keep
the word if no decision exists.

| Test    | Source  | Exact copied | Exact with Tatoeba table | Exact with book table |
| ------- | ------- | -----------: | -----------------------: | --------------------: |
| Tatoeba | Tatoeba |        1,079 |                    1,348 |                 1,095 |
| Tatoeba | Books   |           52 |                       56 |                    53 |
| Books   | Tatoeba |           71 |                       74 |                    72 |
| Books   | Books   |          147 |                      150 |                   150 |

Even when **both supplied a row**, the Tatoeba questions still favored the
matching collection. On 13,489 such questions, each using its own changes, the
counts were 696 for Tatoeba and 49 for books. On 11,379 book questions with both
sources they were 71 and 75. Excluding `Tom` and `Mary` from the Tatoeba prompts
and references left 19,293 questions. Tatoeba sources there gave 769 copied and
913 projected. Book sources gave 44 and 45.

## Can both tables make the same change?

We used the answers to locate a more specific opportunity. Find a source in the
same set as the test, require the right length and mark and **exactly one wrong
word in the hidden ending**. Keep the first such row in the fixed hash order.
Apply both tables to that identical row and opening exchange. Count how often
the word that needs to move actually changes and how often its new spelling
agrees with the reference. This diagnostic favors cases with a useful change to
make. It supplies information unavailable during open generation.

| Test and source | Eligible | Table   | Changed that word | Correct there | Entire ending correct |
| --------------- | -------: | ------- | ----------------: | ------------: | --------------------: |
| Tatoeba         |    6,388 | Tatoeba |               912 |           745 |                   712 |
| Tatoeba         |    6,388 | Books   |                60 |            50 |                    48 |
| Books           |    3,180 | Tatoeba |                22 |             3 |                     3 |
| Books           |    3,180 | Books   |                 7 |             3 |                     3 |

In 55 Tatoeba cases both tables changed **that same position**. They agreed on
all 55 words and got 49 right. These prompts used only 19 distinct triples
`(x, y, u)` across 15 opening exchanges. The three most frequent triples
involved `she` → `he` or the reverse and accounted for 26 cases. The agreement
therefore concerns a small set of frequently repeated changes. Coverage differs
by more than an order of magnitude. When the sources and references both come
from books, even the Tatoeba table has very few applicable decisions.

That agreement is specific to the opportunities above. Compare all trained
decisions on the same opening exchange and following Mass, counting each
directed decision once. The two tables both chose to change the word in 514
cases. They selected the same replacement in 378. Both tables also had reverse
majorities in 168 of those 514, with agreement in 126. A decision and its
inverse can refer to the same underlying alignments.

## How did the alternatives read?

Use the [same rubric](rubric.md) as in the [first blind reading](controls.md).
Keep only prompts with both sources. Exclude all 80 previously read openings,
then take the first 40 distinct openings per group by SHA-256 with prefix
`read `, removing each group before the next. Use Tatoeba, then book prompts,
then two further groups of book prompts for which the indicated table changed
the ending of its own source. Selection ignores correctness.

Twenty fresh AI readers in two teams of ten saw one candidate per prompt at
most, without method or reference labels. Reuse a judgment for identical
strings. The two teams agreed on 689 of 727 three-way judgments. They share an
underlying model. These are exploratory judgments of isolated text. Each cell
below counts the displays both judged natural, out of 40.

| Test prompts              | Reference | Tatoeba copy | Tatoeba forward | Book copy | Book forward | Displaced |
| ------------------------- | --------: | -----------: | --------------: | --------: | -----------: | --------: |
| Tatoeba                   |        39 |           28 |              28 |        22 |           22 |         2 |
| Books                     |        34 |           24 |              24 |        19 |           19 |         1 |
| Books with Tatoeba change |        39 |           25 |              22 |        25 |           24 |         2 |
| Books with book change    |        37 |           29 |              29 |        22 |           22 |         0 |

Displaced takes the next opening's projected ending in the group, wrapping at
the end, from the indicated table or the matching collection in the first two
groups. None of the 160 prompts matched its reference exactly by copying or
projection from either collection. In the first group, the Tatoeba and book
tables changed only four and two of their own copied endings respectively. In
the second group they changed zero and one. In the third group Tatoeba changes
gained seven natural outcomes and lost ten. In the fourth the book changes
gained and lost seven each. A close opening often permitted a readable
continuation even when the particular ending was hard to guess. The changes
sometimes made that continuation worse.

See [ratings](comparison.tsv) and [assignment code](judgments.py).

## What if we keep all the book rows?

All **11,909,582** distinct eligible PG-19 training intervals contain
103,795,503 tokens and 664,051 Masses. The previous sample occurs in the same
order inside this larger collection. The mix of lengths and marks changes here.
The 11,512,886 aligned cases now give 96,335 directed changes, 41,872 of them
reciprocal. Of the 4,505 occasions when both this table and Tatoeba recommend a
change for the same three input Masses, 3,561 agree.

Check the whole-utterance exclusion against this larger set before comparing
both sizes. This leaves 86,340 eligible Tatoeba prompts and 23,170 book ones.
Equalizing lengths and marks again gives **22,730 prompts per test**. Each
writer uses its own sources and changes. “Any” is the number of prompts that
some source could have answered after applying the forward rule. The other
columns describe the actual choices.

| Test    | Training    | Answered | Correct next | Any exact possible | Exact copy | Exact forward |
| ------- | ----------- | -------: | -----------: | -----------------: | ---------: | ------------: |
| Tatoeba | Tatoeba     |   19,593 |        4,662 |              3,877 |        965 |         1,219 |
| Tatoeba | Book sample |   13,450 |        1,247 |                210 |         35 |            36 |
| Tatoeba | All books   |   17,037 |        2,000 |                717 |         73 |            77 |
| Books   | Tatoeba     |   11,063 |          985 |                240 |         45 |            47 |
| Books   | Book sample |   16,140 |        1,582 |                483 |         98 |            98 |
| Books   | All books   |   19,265 |        2,502 |              1,390 |        152 |           152 |

On book questions, the larger book collection supplied many more aligned rows
and correct next words. Its 1,101 changes to selected answers gained two
complete endings and spoiled two. Even without changing words, the right ending
was somewhere among the candidates on 1,380 prompts. Choosing the row remains a
major limitation.

Repeat the single-wrong-word check on the Tatoeba test with the first qualifying
Tatoeba source for each opening. This gives 5,839 cases, holding the source
fixed across all three tables.

| Table       | Changed the wrong word | Correct replacement |
| ----------- | ---------------------: | ------------------: |
| Tatoeba     |                    879 |                 723 |
| Book sample |                     56 |                  47 |
| All books   |                    216 |                 168 |

The full book and Tatoeba tables both acted 178 times, agreed 175 times and gave
158 and 161 correct words respectively. The 178 cases used 81 distinct inputs
across 58 opening exchanges. The book table still gave very few applicable
changes to book sources on book prompts. Of 4,376 such cases it acted 25 times
and chose the right word ten times.

## Reproduce

Start with the [main study](README.md#reproduce-the-counts) and prepare
[PG-19](../corpus/README.md). The transfer comparison also needs the original
six-word Tatoeba results. The last loop uses a C++20 compiler and the shared
position index. It took about twelve minutes on one core on the original run and
added about 2.8 GiB to `tmp/symbols/utterances/matched`. Its largest process
used about 1.7 GiB of memory.

```sh
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.pg19
python3 -m ai.training.utterances.study test --width 6
python3 -m ai.training.utterances.prose --workers 3
python3 -m ai.training.utterances.matched sample
python3 -m ai.training.utterances.matched train
python3 -m ai.training.utterances.cross
python3 -m ai.training.utterances.judgments report
for task in extract index train evaluate; do
  python3 -m ai.training.utterances.larger "$task"
done
```

The SHA-256 of the sampled and ordered PG-19 file `matched/pg19/train.txt` was
`552c7f8c57dc40f1052688955465fc326cbe20b6f6997148c2b9aaa696e3db5f`. For
`matched/all-books/train.txt` it was
`c8223fdb9c670418cea65acaeec89b4c21734339c4d9abaa370c54df7a4cd51f`.
