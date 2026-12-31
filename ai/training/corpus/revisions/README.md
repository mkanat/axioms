# Two versions of the same English page

How much changes in a passage that we can recognize by a few Collections of
Masses? And how often would we have found the right passage **without** seeing
the word we want to follow?

The answer depends on what we supply to the reader. The first paragraph is
available by position alone. Finding the corresponding passage elsewhere uses
information from **both** versions. On development, 30,287 of 62,713 paired
first paragraphs differed. Among 319,580 passages retained by matching, 97,439
differed. The second collection of examples already favors unchanged writing.
Both include punctuation and case changes as differences.

- **For a prospective writing test**, use `leads` and give the writer only the
  earlier text and any prompt declared in advance. A page can change subjects or
  lose its opening. No minimum resemblance between the paragraphs is required.
  Qualify the population as pages available in both sources.
- **For a study of corresponding passages**, `pairs` includes every successful
  match, changed or unchanged. It can supply observations for training. Using
  its membership to select a test or tell a writer where to act discloses
  something about the target. Always describe that condition.
- **For alignment itself**, [these checks](checks.md) use concealed spellings,
  position controls and two blind readers. The
  [location study](../../revisions/locations/README.md) then uses one
  correspondence to make another. It follows individual words inside a passage.
  Neither a successful correspondence nor exact spelling establishes identical
  Meaning.

## What enters each file

Two collections of [English Wikipedia](https://en.wikipedia.org/) contributors'
writing supply the passages.

| Snapshot                                 | First paragraph                          | Other paragraphs                                                                |
| ---------------------------------------- | ---------------------------------------- | ------------------------------------------------------------------------------- |
| [1 November 2023](../articles/README.md) | First nonblank source line               | All subsequent nonblank lines, including headings and list items                |
| [13 May 2026](../links/README.md)        | First nonempty extracted prose paragraph | Nested sections in source order, excluding headings, lists, tables and captions |

Use the [existing partition](../README.md) of each release. A SHA-256 digest of
the decimal page ID, modulo 100, assigns 0 to development, 1 to test and the
rest to training. The earlier snapshot is incomplete. Both extractions remove
duplicate openings or abstracts upstream. Hence the absence of an ID is not a
deletion label. Each retained numeric page ID belongs to just one split, but
identical wording can recur on other pages. The later input uses the highest
available revision ID on each page.

| Split       |  IDs in both | First paragraphs | Identical first paragraphs | Pages with a match |    Matches | Identical matches | Matches also in first paragraphs |
| ----------- | -----------: | ---------------: | -------------------------: | -----------------: | ---------: | ----------------: | -------------------------------: |
| Training    |    6,147,130 |        6,145,904 |                  3,172,809 |          5,610,873 | 31,396,804 |        21,778,454 |                        4,924,944 |
| Development |       62,730 |           62,713 |                     32,426 |             57,362 |    319,580 |           222,141 |                           50,390 |
| Test        | TEST_SUMMARY |                  |                            |                    |            |                   |                                  |

The last column is the intersection by **both** paragraph addresses. Never add
the two cohorts together as independent examples. Some shared pages have no
later prose. We keep their IDs in the exclusions. See the full
[training](results/train.counts.tsv) and [development](results/dev.counts.tsv)
counts for both input sizes, exclusion reasons, token totals and overlap by
ordinal. Training includes **9,618,350 changed matches**. Their earlier sides
contain 874,537,928 tokens, and their later sides 907,023,117. Across changed
and unchanged matches there are 2,312,988,899 earlier tokens and 2,345,474,088
later tokens. The two sides frequently repeat the same writing.

### Repetition across partitions

The [overlap check](overlap-plan.md) also tests the **entire later paragraph**
against every paragraph in both training extractions after case folding. On
[development](results/dev.repeats.tsv), 96 of 62,713 later first paragraphs
occurred in at least one training extraction. Among matched paragraphs 5,975 of
319,580 repeated. Of those, 5,328 were unchanged between the two versions of the
evaluation page and 647 had changed. This screen cannot detect a repeated
passage inside a longer paragraph. See the
[separate score check](../../revisions/locations/construct/observations/README.md#exclude-complete-repeats)
for the effects of excluding these pages from one training comparison.

## How paragraphs are paired

The [paper](../../../symbols.md) permits an entire passage as the component
under analysis. We take the Mass of a token here to be its exact spelling in the
extracted line. The tokenizer retains case, separates punctuation, replaces
curly apostrophes and normalizes whitespace. The comparison uses neither the
titles nor the link annotations.

1. On a shared page, form each Collection of three adjacent tokens in order.
   Keep only Collections occurring once in the complete earlier article and once
   in the complete later article. No Collection crosses a paragraph boundary. A
   repeated occurrence in the same paragraph also disqualifies it.
2. Each surviving Collection offers its position in each paragraph. For any
   proposed pair of paragraphs, find the largest number `k` which can be aligned
   in the same order with no token position reused on either side.
3. Require `k ≥ 3`, and `3k` tokens covering at least three fifths of **each**
   paragraph. In each direction require at least two more Collections than for
   any competing paragraph. A paragraph can belong to at most one retained
   match. There is no constraint on the order of **paragraphs** in the article.

These thresholds are [experimental choices](plan.md). For instance, an unchanged
eight-token passage cannot pass. An entire long paragraph copied twice in one
version can fail for lack of unique evidence.
[Independent recomputation](controls.py) checks the
[faster implementation](match.hpp) on a page sample, including competing counts.
The [concealed-word checks](checks.md) ask whether all these conditions
contribute.

## What a difference means

The two snapshots supply an earlier and a later extraction. They give no ordered
list of edits. The earlier extraction lacks exact revision IDs, and a later page
can carry a revision date older than the earlier release. We set aside the three
months around November 2023. On the earliest pages, extraction, rendering or
template changes can still change what appears in the text. On later pages an
edit elsewhere on the page can leave our passage unchanged. These observations
cannot isolate intentions or editorial causes.

**Development changes by the later page's supplied modification day**

| Period                        | First paragraphs | Matched paragraphs |
| ----------------------------- | ---------------: | -----------------: |
| Before October 2023           |      407 / 4,673 |        754 / 7,178 |
| October through December 2023 |        127 / 635 |        247 / 1,509 |
| January 2024 onward           |  29,753 / 57,405 |   96,438 / 310,893 |

The first row alone shows why a difference cannot be taken as evidence of an
edit to the page. The dates are useful **only after writing and scoring**. The
denominators in the two columns differ. The matched column can have several
observations per page. The [date checks](results/dev.dates.tsv) also count
distinct pages and case-only changes.

The [training check](results/train.dates.tsv) found 40,458 changed early first
paragraphs among 456,083, and 71,197 changed early matches among 694,140. None
of those early changes consisted solely of a change in case. Late first
paragraphs differed in 2,920,321 of 5,627,336 cases. Late matches differed in
9,523,556 of 30,544,689 cases.

## Read the files

Everything below lives in `tmp/symbols/revisions/`. Replace `dev` with `train`
or `test` as needed. Both `dev.leads.tsv` and `dev.pairs.tsv` are unquoted UTF-8
with no header. Records end in LF. Split each on a literal tab into six fields.

| Field | Contents                             |
| ----- | ------------------------------------ |
| 1     | Numeric Wikipedia page ID            |
| 2     | Later revision ID                    |
| 3     | Zero-based row in `articles/dev.txt` |
| 4     | Zero-based row in `links/dev.txt`    |
| 5     | Full earlier tokenized line          |
| 6     | Full later tokenized line            |

Rows follow the earlier article order and then the earlier paragraph order.
Neither the page ID nor the new row number is guaranteed to increase. The two
row fields are global within their respective partitions. For C++,
`std::getline` followed by five literal tab splits preserves punctuation and
quotes. In Python the [reader](pairs.py) streams the same rows.

```python
from ai.training.corpus.revisions.pairs import pairs

for pair in pairs("dev", "leads"):
    earlier_tokens = pair.old.split()
    # Pass only the authorized prompt to a writer.
```

These additional files are for checks and reporting.

| File               | Fields                                                                                                                                                                 |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `dev.evidence.tsv` | One line per `pairs` row, giving both row numbers, both lengths, `k`, strongest alternative holding the earlier paragraph fixed, strongest holding the later one fixed |
| `dev.missing.tsv`  | Page ID and `only_2023`, `only_2026` or `empty_2026`                                                                                                                   |
| `dev.counts.tsv`   | Label and count, including the first failed condition per earlier paragraph on common pages                                                                            |
| `dev.dates.tsv`    | Page ID, revision and ISO day, in later page order, including pages unavailable in the earlier corpus                                                                  |

Raw text and per-page metadata stay local. The [instructions](reproduce.md)
recreate these files, the independent checks and the published aggregates. The
2023
[source files](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en)
and 2026
[pinned release](https://huggingface.co/datasets/wikimedia/structured-wikipedia/tree/693ec78d0facb1bda16ed3356728f184cf2c4c83/enwiki/data)
are by Wikipedia contributors, the latter through Wikimedia Enterprise. This
adaptation selects and pairs tokenized passages. Preserve source attribution and
applicable licenses when sharing passages, including
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) on the
structured prose. The [source directory](../links/README.md) gives page titles
and URLs for attribution. `pair.revision_url` locates the later version.
