# Can a writer construct a word absent from all its training articles?

Yes, sometimes. The opening of a
[held-out article by Wikipedia contributors](https://en.wikipedia.org/?curid=6828075)
gives us

> The Institute of Chartered Accountants of Jamaica (

The writer added **ICAJ)**. Neither `ICAJ` nor any other case of that token
occurred among 3.56 billion training tokens. The full name, minus the first
`The`, was available in the opening itself. The writer could see neither the
title nor what followed the open parenthesis.

There were **860** occasions when our selected writer proposed initials that
were new in this sense. **67** were exactly what the author wrote. The decision
to propose initials in the first place was often wrong. In only 217 of those 860
places did the next two positions actually contain two to seven capitals in one
token and a closing parenthesis.

The letters can be right for the wrong reason. In
`Office of Scientific Research and Development`, O could come from either of the
first two words. [Check which words supplied the letters](realign/README.md) and
[write the two forms in the opposite order](realign/transfer/README.md).

## Learning from letter positions

Try a column of letters from each word in a Collection, in either direction, on
either side of a word of the same length as the Collection. We supplied these
possible alignments, starting with words of three through seven letters. On a
[systematic sample](discover.py) of 35,377,985 training tokens, the largest
number of **different** matching spellings came from the same configuration as
the example.

| Compare an uppercase word with the preceding Collection, leaving one intervening position | Different spellings | Occurrences |
| ----------------------------------------------------------------------------------------- | ------------------: | ----------: |
| First letters in order                                                                    |               4,716 |       9,284 |
| First letters backwards                                                                   |                 182 |         402 |
| Last letters in order                                                                     |                   6 |           6 |
| Second letters in order                                                                   |                   4 |           4 |

Of the 9,284 matches, 8,990 had `(` and `)` in the two surrounding positions. We
moved the origin to `(` and studied every occurrence. We admitted two-letter
short forms too, and allowed the letters to be separated by other words in the
long form. A bit string specifies which initial letters to read within the
preceding ten positions. The final word must supply the last letter.

| Position relative to the visible mark | −7  | −6        | −5 | −4        | −3          | −2 | −1      |
| ------------------------------------- | --- | --------- | -- | --------- | ----------- | -- | ------- |
| Visible Mass                          | The | Institute | of | Chartered | Accountants | of | Jamaica |
| Initial case                          | U   | U         | l  | U         | U           | l  | U       |
| Revised                               | s   | U         | s  | U         | U           | s  | U       |
| Chosen positions                      |     | 1         | 0  | 1         | 1           | 0  | 1       |
| Letters written                       |     | I         |    | C         | A           |    | J       |

Across 40,287,470 training marks, 2,501,406 had the short form and closing mark.
In 1,481,975 of those we could [align](collect.py) all the letters by working
backwards. Some of these matches are accidental. At interior positions on these
alignments `of` contributed a letter 24,736 times and was skipped 244,752 times.
The corresponding counts for `and` were 14,583 and 108,338. In the next pass,
`s` indicates a spelling that usually made no contribution inside an alignment
and was skipped at least ten times. It does not prohibit using that spelling.

Three comparisons explain the result for Jamaica. We count occurrences, so two
observations could be from the same article.

1. **Literal.** The longest of the last one, two or three words with repeated
   observations before `(` was `of Jamaica`. It occurred 297 times. The most
   frequent continuation, `OJ )`, occurred nine times.
2. **Revised.** We found 2,371 examples of the initial-letter pattern
   `_sUsUUsU`. The leading underscore puts Start in the right place. In 432 of
   them we could read the next word at positions `101101`. Since 432/2,371
   exceeds 9/297, write `ICAJ )`. These counts include **all** other
   continuations in the denominators.
3. **Prefer.** Move to the last word `Jamaica`. In 1,112 occurrences before the
   mark, 68 gave some alignment of letters, against 26 for the most frequent
   literal completion there. Keep the proposed initials. If that check failed,
   we would keep Literal's answer instead.

These tests combine
[Mass, changing origins and observed Mobility](../../symbols.md). The decision
to use these counts in this way is ours. We selected Prefer in development. We
committed [the plan and procedures](plan.md) in `b52eb46` before measuring our
task on test.

## What if the opening never called for initials?

Use all **406,365** occurrences of the opening mark on **50,559** test pages,
including inputs leading to numbers, dates, translations, empty parentheses and
End. The two columns test different requests. On the left we choose one token.
On the right we choose a two-position Collection in one decision, including End
once where appropriate. An unanswered opening earns zero.

| Writer                                                         | Next token exact | Next two positions exact |
| -------------------------------------------------------------- | ---------------: | -----------------------: |
| Most frequent after the revised pattern alone                  |           35,741 |                   18,554 |
| Literal                                                        |           92,735 |                   76,665 |
| Allow initials with simple case alone                          |           93,394 |                   77,421 |
| Mark only the four most frequently omitted lowercase spellings |           93,565 |                   77,613 |
| Mark as many as Revised by interior frequency alone            |           92,939 |                   77,022 |
| Revised                                                        |           93,674 |                   77,776 |
| Revised, require any prior alignment at the final word         |           93,806 |                   77,906 |
| Prefer                                                         |           93,832 |                   77,899 |
| Always write Revised's projection when possible                |           35,472 |                   31,078 |

Prefer raised two-position recovery from **18.87% to 19.17%**. It changed 7,568
proposals, corrected 1,531 and spoiled 297. It gained on 1,141 pages, lost on
245 and tied on 49,173. Leaving out any one page kept the net gain between 1,221
and 1,237. A simpler condition, requiring a single earlier alignment with the
final word, got seven more hits overall. The strict comparison in Prefer was
useful for making **fewer** speculative proposals.

| Where tested                                     |   Marks | Literal | Revised | Prefer |
| ------------------------------------------------ | ------: | ------: | ------: | -----: |
| Leads                                            |  44,337 |   8,428 |   8,571 |  8,630 |
| Later paragraphs                                 | 362,028 |  68,237 |  69,205 | 69,269 |
| First mark per page                              |  50,559 |   9,503 |   9,655 |  9,706 |
| No full paragraph or 32-token repeat in training | 355,863 |  46,718 |  47,834 | 47,937 |
| Author wrote a short form                        |  25,699 |  14,283 |  15,927 | 15,678 |
| Author wrote something else                      | 380,666 |  62,382 |  61,849 | 62,221 |

The last two rows show the trade. Relative to Literal, Prefer recovered 1,395
more short forms and lost 161 ordinary continuations. We cannot tell from this
experiment where to write `(` in the first place.

## Did the new positions help with spelling, timing or both?

Revised and Simple differ by 355 exact two-position completions. Let Revised
decide **when** to write and use Simple's bit string there, falling back to
Literal if necessary. That earns 77,672, only 104 short of Revised itself. So
much of the observed change concerns recognizing the occasion. At the same
opportunities taking capital initials and skipping marked words got 77,357.
Reading Revised's letters backwards got 75,669.

Restrict attention now to the 8,107 positions where Prefer chose to write
initials. Include 539 where it agreed with Literal.

| How to answer there       | Exact pairs |
| ------------------------- | ----------: |
| Literal                   |         655 |
| Take consecutive capitals |       1,191 |
| Also skip marked words    |       1,483 |
| Simple's bit string       |       1,805 |
| Revised's bit string      |       1,889 |
| Reverse Revised's letters |          73 |

These conditions are selected by Prefer. Use the earlier all-mark results to
compare complete writers. In particular `s` permits skipping a word, and
learning positions can beat always skipping such words.

## What was actually new?

We check [spelling and pair exposure](novel.py) against training, preserving
case for both forms unless indicated. The following rows use the **author's**
answer to define an analysis group after all decisions. They overlap.

| Group                                                        | Occurrences | Literal | Revised | Prefer |
| ------------------------------------------------------------ | ----------: | ------: | ------: | -----: |
| No allowed alignment of the short form                       |      10,301 |   4,134 |   4,007 |  4,032 |
| Aligned pair seen with exactly this case                     |      12,057 |   9,990 |  10,597 | 10,538 |
| New aligned pair                                             |       3,341 |     159 |   1,323 |  1,108 |
| New pair but familiar short form                             |       3,033 |     159 |   1,225 |  1,022 |
| New uppercase spelling                                       |         558 |       0 |      98 |     86 |
| Short spelling absent even with case folded                  |         456 |       0 |      77 |     67 |
| First such occurrence per spelling                           |         422 |       0 |      73 |     63 |
| Absent folded, no earlier use on the page, no passage repeat |         414 |       0 |      72 |     62 |

The upper bound for this way of aligning is 15,398 of 25,699 forms. Even correct
letters can be read from the wrong positions. Working backwards can choose the O
of `of` instead of `Office`. A new pair here could have the same long form in
training.

A different diagnostic **tells the writer the form is wanted**. On all 25,699,
looking up short forms alone got 15,088, taking their positions with Simple got
12,200 and Revised 12,973. Comparing literal and projected witness shares within
short forms got **17,921**. There is no clear spelling advantage over a simple
rule on unseen words. On the 456 absent even after folding case, Revised got 179
against 182 for capitals with omissions. The combination got 133. On the 3,341
new pairs the corresponding numbers were 2,609, 1,947 and 2,235.

## A spelling can be plausible and still count as a miss

Reverse the denominator. Count all occasions on which **the writer** chose a
spelling absent after folding case, including the many times an ordinary
continuation was expected. Revised got 77 of 2,864 right. Literal had 63 exact
pairs on these openings. With the extra test in Prefer we got 67 of 860 right.
Literal got 28. The detailed controls are available in the
[test counts](test.txt).

We [checked the rest of the article](again.py) afterwards. Among these 860, the
spelling occurred again in ordinary positions 38 times, including 23 in later
paragraphs. Of the 38, 36 also match the original continuation. Reversing the
letters at those same 860 openings yielded two later matches. A later occurrence
may refer to something else. Later evidence never entered the prediction.

One of the other two was the
[school in South San Francisco](https://en.wikipedia.org/?curid=4842151). Given
the school name and `(`, Prefer wrote `SSFHS )`. The article continued with
`known colloquially`. Eight paragraphs later the school initials appear with
`Earth Club`. In the Jamaica example `ICAJ` appears in later positions including
the beginning of a paragraph. Both are examples from the 2023 snapshot by
Wikipedia contributors. The [source and license](../corpus/README.md) apply to
the tokenized extracts.

## Does the proposed spelling identify the right thing?

- An [independent replay](checks/README.md) agrees on every primary decision.
  Removing all changes with tied literal counts or tied contributions to the
  proposed spelling leaves a gain of 1,013 exact pairs.
- [Readers](reading/README.md) given only the preceding passage agreed on 331
  spellings in 716 selected articles. Prefer supplied 215 of these. In 29 of the
  716, the proposed spelling agreed with both the readers and the author, both
  additional readers accepted it and it also appeared later in the article.
- [Checking both sides for prior uses](provenance/README.md) separated unseen
  initials from unseen names. Among 158 cases with both absent, Prefer recovered
  40 and Revised recovered 46. The writers made 526 and 1,994 proposals
  respectively where both their proposed initials and source name were absent.
- [Reading in reverse](expand/README.md) tests which of several names to write
  given just the initials and earlier text. The choice can change the next word
  as well.

## Reproduction

Use the [full article preparation](../corpus/articles/README.md) with the four
training indices and overlap checks. The largest step here is sorting the
training observations. We used DuckDB 1.4.4 with four threads and a 6 GiB limit
for its tables. Allow about 12 GiB extra disk for this study and temporary work,
excluding the other studies in subdirectories. The unit tests also run with no
data. The SQL fixture uses the same optional dependency.

```bash
python3 -m ai.training.initials.discover
python3 -m ai.training.initials.scan dev train
python3 -m ai.training.initials.collect
uv run --no-project --with duckdb==1.4.4 python -m ai.training.initials.inventory
python3 -m ai.training.initials.controls
python3 -m ai.training.initials.write
python3 -m ai.training.initials.novel --vocabulary
sha256sum -c ai/training/initials/before.sha256
sha256sum -c ai/training/initials/material.sha256
python3 -m ai.training.initials.scan test
python3 -m ai.training.initials.write --split test
python3 -m ai.training.initials.novel --split test
sha256sum -c ai/training/initials/inputs.sha256
for split in dev test
do
    python3 -m ai.training.initials.score --split "$split"
    python3 -m ai.training.initials.again --split "$split"
done
python3 -m ai.training.initials.write --prompt 'The Institute of Chartered Accountants of Jamaica ('
python3 -m ai.training.initials.write --prompt 'He works for the Grand Council of Northern Beekeepers ('
uv run --no-project --with duckdb==1.4.4 python -m unittest ai.training.initials.test_initials
```

The second interactive prompt is invented. Prefer writes `GCNB )`. The
[score script](score.py) checks every proposal's location. Its reports cover
[development](dev.txt) and [test](test.txt). In each block read the heading as
group name followed by method names. Data rows begin with the group and its
size. The final `unanswered` line omits the group size. The later-use counts are
in [development](dev-again.txt) and [test](test-again.txt).
