# Paired English introductions

Two English accounts of a subject need not open the same way. They may put
different words in the same position, place the same idea at a different
distance from Start, or say different things altogether. The
[paper](../../../symbols.md) suggests looking again after such an alignment. We
supply the two rows as the starting point for this question. No assumption of
sentence equivalence, exact paraphrase or agreement about facts is needed.

## Data available to the writer

Use `tmp/symbols/simple/` for the primary cohort. Both editions have the same
exact, unique original title and independently match on a unique Wikidata item.
Use `tmp/symbols/simple/different/` separately for a second cohort, where the
two editions have **different** original titles but match on a unique item.
Title equality uses the original Unicode strings before tokenization, without
changing capitalization. The second cohort has the same file layout and split
policy. In either cohort the rows of a given split correspond one to one in the
following UTF-8 files, with no header.

| File by split        | Contents                                                                                    |
| -------------------- | ------------------------------------------------------------------------------------------- |
| `train.en.txt`       | One retained ordinary English introduction per line                                         |
| `train.simple.txt`   | The corresponding Simple English introduction per line                                      |
| `train.simple.jsonl` | One JSON string per line containing the complete Simple English text before tokenization    |
| `train.spans`        | Tab-separated first and exclusive stop paragraph row in `train.simple.all`                  |
| `train.simple.all`   | One tokenized nonblank line of Simple English per paragraph row, concatenated in page order |

Replace `train` with `calibrate`, `dev`, `reserve` or `test`. Use zero-based
line numbers throughout. Read lines on ASCII LF, preserving punctuation and
case. Split tokenized text on spaces. A missing Simple opening leaves a blank
row. For training that uses paired rows, keep the two members of each pair
together. A study should specify explicitly if the writer receives an entire
paired article, one opening, a prefix, or no evidence from that article.

## Evidence kept apart

`train.meta` contains nine tab-separated fields. In order these are the decimal
English page ID, decimal Simple page ID, original English split, index of that
article within the original split, shared Wikidata ID, English title, Simple
title, English URL and Simple URL. This file supports attribution and checking
the pairs. Page IDs, titles, URLs, metadata in the pair lookup, and overlap
outcomes stay outside the writer unless a different condition is explicitly
declared. A common item is independent evidence for a shared subject. It does
not force every use of an individual Mass to have equal Meaning.

Use the November 2023 Wikimedia snapshots for **both** texts. The independent
item evidence is later. It uses the Simple English page properties from the May
2026 Wikimedia release and the English `main_entity.identifier` metadata from
[the structured release](../links/README.md), joined by each edition's own page
IDs. Exclude ambiguous item assignments. Later page edits, splits, moves and
mergers can make the verification imperfect.

## Page assignment

Use the [original English split](../encyclopedia.py) for `dev` and `test`.
Further divide **only the original English training pages**, taking SHA-256 of
ASCII `simple:` followed by the decimal English page ID, interpreted as a big
endian integer, modulo 100. Values 0 to 9 go to `reserve`, 10 to 14 to
`calibrate` and 15 to 99 to `train`. The same rule applies to both cohorts.

- Use `train` for paired observations.
- Use `calibrate` and `dev` to develop and check decisions. Keep the two results
  separate. The ordinary English side of `calibrate` was available in earlier
  training studies.
- Keep `reserve` and `test` untouched until the decisions are fixed. Report both
  separately. The ordinary English side of `reserve` was available to other
  English training studies. Avoid training on outside tables containing those
  pages. The other English studies already used `test` for evaluation. Neither
  held-out set was visible as **paired English observations** when these
  experiments were designed.

Check complete repeated introductions and pages separately across splits. A
clean introduction can still include phrases which recur elsewhere. A writer
should also report if its successful output simply occurs in the supplied
source. Use the original split and article index to retrieve the same ordinary
English page from the [complete articles](../articles/README.md) only when that
material is part of the declared experiment.

## Overlap and rivals

Each `train.overlap` row has nine tab-separated fields. The first five identify
the earliest supporting page in the form `same/train/25` or `different/train/7`,
using zero-based ordinals and `-` for no match. The last four are counts or
flags.

1. Earlier opening equal to this ordinary English introduction.
2. Earlier opening equal to this Simple English introduction.
3. Earlier paragraph equal to this ordinary English introduction.
4. Earlier paragraph equal to this Simple English introduction.
5. Earlier complete Simple account equal to this one.
6. Number of Simple paragraph occurrences on this page already present in the
   earlier paragraph collection.
7. Whether the two current introductions agree in full.
8. Longest continuous token agreement between the two introductions.
9. Whether the introductions are nonempty and neither occurs in the earlier
   paragraph collection.

The screen uses case-folded tokens with punctuation. Compare each pair before
adding either member. Both kinds of opening enter the earlier opening
collection. All Simple paragraphs and ordinary English introductions enter the
earlier paragraph collection. Order splits by training, calibration,
development, reserve and test. Within each, do the same-title cohort first and
the different-title cohort second, with Simple page IDs increasing in each file.
All earlier pairs count, including those failing this screen. `train.clean`
lists the row numbers passing the ninth check, one per line. `train.legacy`
gives the page ID of the matching introduction in all 6.25 million ordinary
English training introductions, or zero. `train.marks` gives a separate Simple
disambiguation flag from the page metadata. Keep these tables for evaluation.

In the different-title cohort only, `train.rival.en.txt` offers a second
ordinary English page for a Simple page. Its original ordinary title exactly
matches the Simple title but its unique item differs. `train.rival.simple.txt`
reverses the question. Rivals must be in this split or in paired training. The
first direction can also use ordinary articles outside the paired set, under the
same page assignment. The reverse direction requires the Simple rival to have a
paired ordinary article. Each missing rival gives a blank line and each nonempty
row gives its introduction. Matching `.meta` tables replace `.txt` and give the
page ID, item ID, assigned split, source ordinal and whether the rival was
paired. The ordinal refers to the **original** English split for ordinary
articles or to the corresponding different-title file for Simple articles.
