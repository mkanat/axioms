# Which continuations were missing from training?

The [recurrence writer](../../plan.md) correctly predicted **1,871 test
continuations** whose six-token strings occurred in no training paragraph. All
1,871 are different strings. They come from **670 pages** and 706 predicted
returns of the opening Collection X. Several nearby cuts can catch different
parts of the same return. At the first use of Move on each page, 450 of these
hits remain.

Even after reducing both sides to wholly alphabetic words, **1,722** of these
successes still had no match. There were 557 such successes consisting of six
wholly alphabetic tokens.

The [paper](../../../../symbols.md) treats a symbol's observed positions as
evidence about its Mobility. Here a training donor provides surrounding
positions and the current opening supplies X. The question is how often the
resulting Masses have previously occupied consecutive positions anywhere in
training. An unfamiliar string can express a familiar construction or Meaning.

## Direct replay

We rebuilt the queries from the lead text and the issued replies, then checked
the [original lookup](../../novel.py) by reading the integer text in order. Each
nonempty query is a complete initial X of width one through five, a six-token
reference, or a six-token proposal from Move, Step, After, After Step, Base or
Base Step. End is excluded. A literal donor already witnesses its own reply. The
[query lists](prepare.py) matched the original records.

The [sequential check](exact.cpp) never reads a position index. It uses
[hash buckets](stream.hpp) to narrow the comparisons before verifying all the
tokens. The scan read 310,334,614 tokens in 6,249,159 leads, then 3,559,279,376
tokens in 165,133,872 article paragraphs, including those leads. It checked each
paragraph boundary and permitted no cross-boundary matches.

Every absence and every reported row and offset agreed across 676,090 distinct
queries in the union. For widths three and above the original location is the
earliest occurrence. For widths one and two, take the first shard with a match.
Within that shard the original index prefers the lowest local ID immediately
preceding the match. For width one it next prefers the lowest ID one position
further back. A missing predecessor counts as zero. Break remaining ties by
earliest occurrence. The [full counts](exact.txt) include matches found inside
paragraphs, which matters particularly for very short Xs.

| Split       | Distinct queries | In leads | In articles | Article witness after position zero |
| ----------- | ---------------: | -------: | ----------: | ----------------------------------: |
| Development |          373,474 |  177,783 |     204,000 |                             181,587 |
| Test        |          366,693 |  175,470 |     200,864 |                             178,698 |

## Counting uses of Move

These are **retrospective** checks on fixed predictions. Restrict to openings
where Prefer selected Move, which requires a return with at least two votes.
Count replies of six real tokens and compare them with the original author's
tokens after Unicode case folding, preserving punctuation. The issued column
includes replies that run past the end of the reference. Those are misses. The
next column gives the subset with at least six real tokens available. Every hit
requires all six tokens to agree.

| Test                                          | Issued | Six available |  Hits | Pages with a hit |
| --------------------------------------------- | -----: | ------------: | ----: | ---------------: |
| All six-token Move replies used               | 17,348 |        16,511 | 2,553 |              836 |
| Missing from leads                            | 16,017 |        15,215 | 1,930 |              678 |
| Missing from articles                         | 15,700 |        14,909 | 1,871 |              670 |
| Also missing from the visible opening         | 15,622 |        14,846 | 1,870 |              669 |
| Also excluding leads with substantial overlap | 14,603 |        13,863 | 1,674 |              609 |

Within the 15,700 missing from articles, 1,820 hits used only individually
observed tokens and 1,802 hits had X itself observed in full. Of all 15,305
distinct replies in this group, 1,852 were correct the first time they were
issued. Choosing once per expected return instead gives 614 hits in 9,571
replies, and once per page gives 450 in 6,629. These last two checks mark the
first invocation before filtering by length, novelty or success. A return is
identified by page, predicted start and width of X.

Development had 1,891 exact hits missing from articles on 679 pages. Taking the
first invocation per page left 453 hits in 6,601 replies. The
[score table](scores.txt) gives both splits, distinct outcomes, firsts, and the
number of wholly alphabetic tokens from the original six.

## Ignoring punctuation and spacing

We [prepared](project.py) all 33,857 distinct six-token replies across both
splits regardless of agreement with the author. The [second scan](project.cpp)
applies each transformation to **both** the answer and the training paragraph.
These searches affect only the exposure check. We still require all six original
tokens, including punctuation, for a hit.

- `no_alnum` removes every non-alphanumeric character from each token and drops
  any resulting empty tokens.
- `no_alpha` keeps only original tokens consisting entirely of letters. This
  drops numbers and whole mixed tokens. It can join words far apart in the
  source.
- `no_spacing` joins the alphanumeric characters without spaces. A match may
  redistribute token boundaries but must use the first and last cleaned token in
  full.
- `no_substring` allows even a match inside a longer word in that joined string.
  This deliberately counts some unrelated strings as familiar.

An empty projection provides no evidence of novelty. The scan compares
characters as UTF-8 without further normalization. Positions are local to a
paragraph. The spacing tests include cases such as `north - star` and
`northstar`. The substring test also admits `northstar` inside `northstars`.

| Missing after transformation                    | Test replies | Six available | Test hits | Development hits / replies |
| ----------------------------------------------- | -----------: | ------------: | --------: | -------------------------: |
| Alphanumeric tokens                             |       15,144 |        14,379 |     1,798 |             1,818 / 15,516 |
| Same characters with flexible spacing           |       15,131 |        14,366 |     1,797 |             1,815 / 15,494 |
| Even as a substring                             |       15,002 |        14,238 |     1,776 |             1,800 / 15,349 |
| Alphabetic tokens only                          |       14,803 |        14,052 |     1,722 |             1,754 / 15,205 |
| At least four such tokens, still missing        |       14,590 |        13,849 |     1,693 |             1,698 / 14,950 |
| All six alphabetic, still missing               |        5,977 |         5,750 |       557 |                527 / 6,094 |
| Missing as alphabetic tokens and as a substring |       14,668 |        13,918 |     1,702 |             1,736 / 15,048 |

The filters overlap. The first three rows admit increasingly loose matches. The
alphabetic search is separate. The first test success removed by discarding
punctuation was `the town of mooroopna , and` on
[page 3093](https://en.wikipedia.org/?curid=6532538) at cut 16.
[Training paragraph 145803084](https://en.wikipedia.org/?curid=1134692) has the
same words starting at token four, without the comma.

The one extra hit removed by allowing spaces to move came from
[Littlerock, Washington](https://en.wikipedia.org/?curid=30554982). The matching
training paragraph (83152341) described
[Little Rock, Kentucky](https://en.wikipedia.org/?curid=39268325). Removing the
endpoint condition even found [Whitton](https://en.wikipedia.org/?curid=4375726)
inside [Lawhitton](https://en.wikipedia.org/?curid=20480306) in
paragraph 43002246. A looser comparison of Mass can collapse different Meanings.

The `strict` group requires at least four wholly alphabetic tokens and a
complete return of X. Each original token must occur individually somewhere in
training. Both the alphabetic sequence and the unspaced alphanumeric substring
must be missing from training and from the visible opening. The `clear` filter
additionally removes any page whose lead had an exact whole or 32-token match in
training. This filter may consult the hidden remainder. The `known_x` filter
requires X itself, with its original punctuation, in a training paragraph. All
of these checks are retrospective.

| Additional requirements                 | Test replies | Six available | Test hits | Pages with a hit |
| --------------------------------------- | -----------: | ------------: | --------: | ---------------: |
| Strict                                  |       12,356 |        11,763 |     1,580 |              588 |
| Strict and clear                        |       11,532 |        10,968 |     1,431 |              538 |
| Strict, clear and known X               |       10,597 |        10,137 |     1,421 |              535 |
| All three, first invocation per page    |        4,336 |         4,154 |       340 |              340 |
| All three, six wholly alphabetic tokens |        4,002 |         3,871 |       468 |              281 |

The last two rows apply separate restrictions to the third. Its 1,421 successes
have 1,413 distinct alphabetic sequences and 568 different predicted returns.
Development gave 1,335 successes in 10,920 replies under the same three
restrictions.

## What is the shortest unfamiliar Collection?

Use the replies passing all three filters. In each, write the retained
alphabetic words as D X E. Here X retains its alphabetic words too.
[Request](parts.py) all consecutive parts, from single words through the whole
reply, and [search](pieces.cpp) for them in the corresponding alphabetic text of
every training paragraph. Count the length of the shortest missing part. This
separates a new adjacency, such as the last word of D beside the first of X,
from a long unseen combination of familiar shorter parts. In the latter case
every pair can be known.

X was seen in full, and D and E came from a donor. Every unseen part must
therefore cross at least one edge of X. We [check](missing.py) this for every
retained reply and every missing part. The same search must give the same full
alphabetic witness as the earlier scan, and each witnessed part must have all
shorter consecutive parts witnessed. The [counts](parts.txt) include the side of
each unseen pair and both sides together. A pair can span intervening
punctuation or numbers. Replies with six alphabetic tokens remove this ambiguity
on the generated side.

Of 202,750 requested Collections, the search found 101,271. In the test group
above, **561** hits contained an unseen pair of alphabetic words at an edge of
X. The pair was on the left alone in 229, on the right alone in 231 and on both
sides in 101. The remaining 860 hits used familiar pairs. In 110 of those, every
shorter consecutive part had a witness.

| Shortest missing part | Test hits / replies | With all six tokens alphabetic | Development hits / replies |
| --------------------- | ------------------: | -----------------------------: | -------------------------: |
| Two words             |         561 / 3,852 |                    153 / 1,125 |                545 / 3,888 |
| Three words           |         491 / 4,090 |                    162 / 1,549 |                457 / 4,274 |
| Four words            |         246 / 1,924 |                       79 / 890 |                232 / 1,997 |
| Five words            |           101 / 623 |                       52 / 330 |                   79 / 643 |
| Six words             |            22 / 108 |                       22 / 108 |                   22 / 118 |

Consider the first test successes in the two extreme rows with all six tokens
alphabetic, ordered by page and cut.

- In [Andrushivka](https://en.wikipedia.org/?curid=6862000), page 3492, cut 25,
  Move supplied `administrative center of the former andrushivka`. Training
  contained the [first five words](https://en.wikipedia.org/?curid=4103280) in
  paragraph 510250. It contained the name too. The pair `former andrushivka` was
  missing. At cut 26 the next six tokens included that pair again. The two hits
  concern the same return of X.
- In [North Kansas City High School](https://en.wikipedia.org/?curid=4220654),
  page 261, cut 42, Move supplied `of the north kansas city school`. The
  [first five](https://en.wikipedia.org/?curid=12447557) occur in paragraph
  25803634 at token five. The
  [last five](https://en.wikipedia.org/?curid=6298792) occur in paragraph
  9324024 at token nine. The six together were missing.

The first miss with a new pair shows the limit. At cut 36 on
[page 2](https://en.wikipedia.org/?curid=1650) the writer proposed
`the administrative centre of aloe municipality` in a lead about a plant. The
pair `aloe municipality` was missing too. Moving a word into a new position can
be quite wrong for its Meaning. All example text comes from the tokenized,
case-folded [November 2023 snapshot](../../../corpus/README.md) by Wikipedia
contributors. The links identify pages by ID. Their live wording may have
changed.

## Reading the outputs

In the [score](scores.txt) and [part](parts.txt) tables, `issued` and `future6`
count six-token predictions and the subset with six tokens available. `hits`
always requires the original six-token string. `pages`, `events` and `replies`
count distinct pages, predicted returns and output strings. Their `_hit` columns
count distinct successes. `first_reply_hit` retains only the earliest use of
each reply in that group. `alpha_strings_hit` counts distinct sequences of
alphabetic words among the successes. The tables use zero-based row and token
indices in the underlying files. Each span excludes its right end. For the
substring search offsets count UTF-8 bytes in the compacted paragraph.

The [raw text replay](witness.py) confirmed all **876,037** positive records
directly against the prepared training files before integer encoding. The
[replay counts](witness.txt) count the same query twice when it occurs in both
original splits. The transformed queries are pooled across splits. These checks
share the corpus preparation, tokenization and page split with the original
study. They measure familiarity within those training paragraphs only. Formulaic
writing can repeat with new names and produce many overlapping exact hits.

## Reproduction

Start with the prepared lead and article splits, the existing
[overlap check](../../../corpus/articles/README.md), recurrence writer outputs
and both corrected exposure ledgers. Run from the repository root with Python
3.12 or later, a C++20 compiler and the original index byte order. The reported
checksums use Python 3.14.11 and Unicode 16.0. These commands use sequential
reads and need less than 1 GiB of additional disk.

```sh
code=ai/training/recurrence/checks/exposure
module=ai.training.recurrence.checks.exposure
articles=tmp/symbols/articles/index
work=tmp/symbols/recurrence/checks/exposure
mkdir -p "$work"
grep -h '\.seen$' ai/training/recurrence/development.sha256 ai/training/recurrence/rechecked.sha256 | sha256sum -c -
python3 -m unittest "$module.test_exposure"
for program in exact project pieces
do
    g++ -O3 -Wall -Wextra -Werror -std=c++20 "$code/$program.cpp" -o "$work/scan-$program"
done
set -- "$articles/00" "$articles/01" "$articles/02" "$articles/03"
python3 -m "$module.prepare"
"$work/scan-exact" "$work/dev.exact" "$work/test.exact" tmp/symbols/encyclopedia/index "$@" > "$work/exact.txt"
python3 -m "$module.project"
"$work/scan-project" "$work" "$@" > "$work/projected.tsv"
python3 -m "$module.parts"
"$work/scan-pieces" "$work" "$@" > "$work/locations"
python3 -m "$module.score" > "$work/scores.txt"
python3 -m "$module.missing" > "$work/parts.txt"
python3 -m "$module.witness" > "$work/witness.txt"
for table in exact scores parts witness
do
    cmp "$work/$table.txt" "$code/$table.txt"
done
sha256sum -c "$code/results.sha256"
```
