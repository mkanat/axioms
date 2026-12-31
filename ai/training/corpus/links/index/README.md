# A single position index for all the prose

This index records all **3,391,170,214 token positions** in the
[training paragraphs](../README.md). Each occurrence belongs to a paragraph. A
single set of integer IDs identifies case-folded Masses across all 48,642,388
paragraphs. Only `train.txt` supplies observations. No evaluation paragraphs,
editorial links, titles or other labels enter the index.

These observations include **11,097,978 distinct spellings**. Of those,
5,822,349 occur just once and 1,547,275 occur twice. Even at this scale, more
than half the spellings have no second observation from which to compare their
use elsewhere.

The [paper](../../../../symbols.md#4-combining-the-matrices) defines a signed
position relative to an origin in the same row. We keep the individual
occurrences so the user can choose origins and distances later. Positive
integers label spellings in order of first appearance. Subtract position
numbers, never spelling IDs.

## Looking up witnesses

This is the same [Index](../../../completion/index.py) used for other corpora.
The following example locates three adjacent Masses across all the training
prose and reports the next position in each row, preserving paragraph End.

```python
from collections import Counter

from ai.training.completion.index import Index
from ai.training.corpus.links.fetch import DEST

t = Index(DEST / "index")
a = t.encode(["jumped", "over", "the"])
sites = t.witnesses(a, width=3)
next_words = Counter(t.words[t.text[p + 1]] or "[End]" for p in sites)
print(len(sites), next_words.most_common(5))

p = sites[0]
r = t.row(p)
start, stop = t.starts[r : r + 2]
excerpt = t.text[p - 2 : min(stop - 1, p + 4)]
print(r, p - start, [t.words[w] for w in excerpt])
```

A three-token lookup supplies each position of the final `the`. The origin
`jumped` lies two positions earlier. Use `t.row(p)` to recover the original
training line. The TSV files in the [corpus guide](../README.md) use the same
zero-based row, so a scoring study can identify that occurrence independently.

## What happens to the six example words?

On the [paper’s six rows](../../../../symbols.md#a-multi-sentence-matrix), the
[six columns](matrix.py) reproduce the two reported groups exactly. We use those
rows only in a fixture. In the **19,278 actual training paragraphs containing
`jumped`**, five of the six words occupy all six positions at least once. Here
each cell counts pairs, using any `the` that follows a `jumped` in the
paragraph. We also checked every pair in the reverse direction, exchanging the
two Masses and negating the displacement.

| Mass   | +3 from jumped | +4 from jumped | +1 from the | +2 from the | −2 from . | −1 from . |
| ------ | -------------: | -------------: | ----------: | ----------: | --------: | --------: |
| low    |              3 |              2 |           8 |           3 |        28 |         5 |
| cold   |              6 |              3 |          20 |           6 |        15 |         9 |
| wooden |              0 |              0 |           8 |           1 |         9 |         0 |
| wall   |             45 |             15 |         129 |          61 |         6 |        66 |
| water  |            237 |             24 |         513 |          31 |        46 |       228 |
| fence  |             55 |             13 |         122 |          87 |         4 |        49 |

The **sets** of observed positions in this narrow window now coincide for `low`,
`cold`, `wall`, `water` and `fence`. The counts still differ. This comparison
concerns only those six columns. It says nothing about equality of their full
Mobility.

Now cut after every literal period, keep only the resulting pieces containing
`jumped`, and ask for all three origins around the **same occurrence**. Require
`the` exactly two places after `jumped`, as on the six rows. At +3 the word is
one place after `the`, and at +4 it is two places after. Each heading gives the
displacements from `jumped` and the period.

| Mass   | +3, −2 | +3, −1 | +4, −2 | +4, −1 |
| ------ | -----: | -----: | -----: | -----: |
| low    |      0 |      0 |      0 |      0 |
| cold   |      2 |      0 |      0 |      0 |
| wooden |      0 |      0 |      0 |      0 |
| wall   |      0 |      5 |      0 |      0 |
| water  |      0 |     30 |      0 |      2 |
| fence  |      0 |      4 |      0 |      1 |

These questions trade coverage for specificity. For the four words with
witnesses, the evidence distinguishes `cold` from the three words occurring
immediately before the period. No observed position here decides where `low` or
`wooden` would fit.

Repeated wording is common. Take the exact case-folded text from `jumped`
through the period. The 30 observations of `water` at +3, −1 give only four
distinct strings. The five for `wall` give two, and the four for `fence` give
one.

**The counts describe fewer situations than they suggest.** Both observations of
`cold` at +3, −2 and both observations of `water` at +4, −1 come from the same
two passages.
[Old Shatterhand (film)](https://en.wikipedia.org/w/index.php?oldid=1352698841)
and [Daliah Lavi](https://en.wikipedia.org/w/index.php?oldid=1353547590)
describe Gordana Ceko making a jump. The last nine tokens match in both
paragraphs (rows 42,926,779 and 48,229,854).

The [full counts](sample.txt) change one decision at a time. With paragraph
boundaries and the joint test there is one extra pair, `wall` at +3, −2. In
[Vladimir Antonov-Ovseenko](https://en.wikipedia.org/w/index.php?oldid=1350846514)
(row 36,627,769), an ellipsis after `wall` supplies periods at **both**
displacements. Cutting after the first period removes the second one from that
piece.

## What one continuation can tell us

The [check](sample.py) compares every occurrence of `jumped`, `jumped over` and
`jumped over the` against a second pass through the training text. The
[counts](sample.txt) are 20,414, 562 and 250. The last prefix has **129
different continuations**, led by `fence` (20), `wall` (17), `moon` (15), `side`
(13) and `top` (6). None of the four choices in the
[paper](../../../../symbols.md#using-sentence-matrixes-to-construct-sentences)
occurs next.

### Use only the prefix

Repeat the
[earlier comparison](../../articles/positions.md#leave-the-ending-open) with
`horse` and `cow`. Keep `jumped over the` fixed and change what we require to
its left. Each number counts occurrences. No word to the right can qualify a
row.

| Earlier text in this paragraph                    | Horse cases | Next moon | Cow cases | Next moon |
| ------------------------------------------------- | ----------: | --------: | --------: | --------: |
| Anywhere before `jumped`                          |           7 |         0 |        14 |        13 |
| Immediately before `jumped`                       |           0 |         0 |         8 |         8 |
| Immediately before `jumped` and preceded by `the` |           0 |         0 |         8 |         8 |

The eight exact `the cow jumped over the` openings give one continuation. The
seven loose `horse` cases give six different continuations. None has `horse`
immediately before `jumped`. Both corresponding examples in the 2023 check
remain in the later source as list entries, outside these paragraphs
([Ed Flanders](https://en.wikipedia.org/w/index.php?oldid=1341694868) and
[Camsdorf Bridge](https://en.wikipedia.org/w/index.php?oldid=1339828252)). A
study restricted to these training rows cannot reproduce either completion from
an exact left match.

### Supply both sides of the opening

If we also require the next two positions after the blank to be `fence .`, the
only observation supplies `second` in
[Teharje camp](https://en.wikipedia.org/w/index.php?oldid=1331928198) (training
row 9,503,038). It vanishes on requiring the preceding `horse`.

Now consider each displacement in `the horse jumped over the ___ fence .` in the
[earlier order](../../articles/positions.md). Restrict the observations to
19,278 paragraphs containing `jumped`, or cut at every literal period and keep
the 20,279 resulting pieces containing it. Keep each displacement inside a
qualifying unit. The columns count **distinct alphabetic spellings**. In the
separate test different occurrences may meet each requirement. In the joint test
a single occurrence must meet all the requirements so far.

| Add this requirement | Paragraphs separate | Paragraphs joint | Pieces separate | Pieces joint |
| -------------------- | ------------------: | ---------------: | --------------: | -----------: |
| +3 from `jumped`     |               3,081 |            3,081 |           2,990 |        2,990 |
| +1 from `the`        |               2,252 |            1,282 |           1,888 |        1,266 |
| −2 from `.`          |               1,669 |               98 |             860 |           97 |
| −1 from `fence`      |                  47 |                1 |              21 |            1 |
| +2 from `over`       |                  34 |                1 |              14 |            1 |
| +4 from `horse`      |                  10 |                0 |               2 |            0 |
| +5 from `the`        |                  10 |                0 |               2 |            0 |

The two spellings surviving all seven separate questions in the shorter pieces
are `back` and `high`. Neither has all the required neighbors around one
occurrence. These are observations about training coverage. They give no
estimate of the quality of a new continuation.

For the comparison with the earlier work, the second step of this table allows
any `the`. Requiring it to follow a `jumped`, as in the six-word table above,
leaves 44 paragraph candidates at step four. Requiring it to occur exactly two
places after `jumped` leaves 29. The joint count is still one.

### Why the answer changed across collections

The
[2023 article check](../../articles/positions.md#which-rows-belong-in-the-matrix)
left one of the four choices, `wooden`, when it required the first four
displacements separately in paragraphs containing `jumped`. This 2026 paragraph
check leaves none. The two earlier observations at +3 are worth tracing.

- In [Robert Emmet Odlum](https://en.wikipedia.org/w/index.php?oldid=1349512895)
  the distance is now +9. The 2026 text includes `90 feet ( 27 m )` between
  `jumped` and `from` (row 34,268,152).
- In [Expedition!](https://en.wikipedia.org/w/index.php?oldid=1345935918)
  `jumped from tall wooden platforms` is still present in the structured source.
  It is a definition in a list, outside the selected paragraphs (shard 37, row
  46,303, section path 4.32.0).

Of the 19,278 eligible paragraphs, two contain `wooden fence`. The first
`jumped` in each comes **after** `wooden`, by 96 positions in
[Norfolk & Washington Steamboat Company](https://en.wikipedia.org/w/index.php?oldid=1326763871)
(row 19,033,665) and by 51 in
[Salvador Pacetti and Paulo Virgínio road](https://en.wikipedia.org/w/index.php?oldid=1351493415)
(row 39,581,282). Neither pair survives the cut at periods. Both the source
revision and the extraction procedure differ across the two collections, so this
comparison cannot isolate the effect of corpus size.

The revision links credit English Wikipedia contributors. The tokenized examples
follow the
[corpus attribution and license](../README.md#source-and-preparation).

## Construction and verification

Use Python 3.14, a C++20 compiler named `g++` and the ordinary
[prose preparation](../README.md). Run from the repository root. The first line
below uses only tiny fixtures. The two construction steps publish first the
verified integer rows and then their verified ordering in
`tmp/symbols/links/index/`. Large scratch files live under
`tmp/symbols/links/index-build/`. Allow about 90 GiB of free space including the
25.78 GiB completed index. To repeat the worked example on a completed index run
just the last command.

```sh
python3 -m unittest ai.training.corpus.links.index.test_index
python3 -m ai.training.corpus.links.index.build encode
python3 -m ai.training.corpus.links.index.build postings
sha256sum -c ai/training/corpus/links/index/prepared.sha256
python3 -m ai.training.corpus.links.index.edges
python3 -m ai.training.corpus.links.index.sample
```

Use `python3 -m ai.training.corpus.links.index.build check` to rerun both
independent checks on existing files. The native unsigned integer arrays use
four bytes per element. The recorded run used little-endian Python 3.14.11 and
Unicode 16.0.0. Use that combination to reproduce the digests. The programs also
run under Python 3.12, but its Unicode 15 tables fold ten source tokens in eight
paragraphs differently. Even a single different spelling can shift the IDs of
words first encountered later.

1. [The shared encoder](../../../completion/build_large.py) writes `words`,
   `counts`, `text` and `starts`. The text starts with two zeroes and ends each
   paragraph with another zero. Row numbers start at zero. Real positions in row
   r run from `starts[r]` through `starts[r + 1] - 2`, inclusive. Every position
   fits in an **unsigned** four-byte integer. Many exceed the signed range.
2. [An independent reader](decode.cpp) checks the order of first appearance,
   uniqueness of all spellings, every paragraph boundary and each frequency. It
   decodes the entire file. [The build](build.py) compares the result with the
   digest of independently folded paragraphs and checks the original training
   file against the [source manifest](../prepared.sha256).
3. [The external sort](order.cpp) groups occurrences by ranges of final Mass
   IDs. Within each group, stable byte sorts compare the two preceding
   positions, nearest first, with zero padding before the paragraph. Equal
   projections retain increasing source order. A single frequent Mass can occupy
   several sorted runs, which are then merged. Each run holds at most 100
   million sites. The `positions` file stores only the absolute token positions.
   The entries for spelling w occupy `positions[counts[w]:counts[w + 1]]`.
4. [A separate verifier](verify.cpp) rearranges the finished positions by **text
   location**. It reads the actual three Masses at every occurrence, then
   revisits the posting list to reconstruct those columns in list order. It
   checks that each occurrence is real, belongs to the right spelling range and
   strictly follows the previous key when the absolute position is included. A
   duplicate occurrence would repeat an identical key. Strict order excludes it,
   and the correct total then implies that no occurrence is missing. A separate
   spread of 10,001 ordinary lookups exercises the Python reader.
5. The optional [edge check](edges.py) starts from the paragraph numbers. In 257
   rows it checks original text, 1,023 sites near row boundaries or the signed
   integer limit, and 257 longer Collections. Row 32,294,522 straddles that
   limit. Its entries in `starts` are 2,147,483,575 and 2,147,483,666.

In two preliminary runs with 16,000,079 and 96,000,017 tokens, the resulting
`positions` files matched
[the full in-memory sorter](../../../completion/order.cpp) byte for byte. The
[fixtures](test_index.py) also compare all five files to a small direct
implementation. They check malformed order, duplicate positions, incorrect
counts, corrupted row boundaries and mismatched spellings.

For the full run, encoding took 17 minutes 38 seconds and peaked at 2.43 GiB
resident. The independent source digest and reconstruction took another 3
minutes 23 seconds and 1 minute 18 seconds respectively, measured separately.
Sorting and verifying all positions took 12 minutes 26 seconds with a peak of
6.63 GiB resident, including memory-mapped lookups in Python. These are
measurements from a shared machine. For sparse lookups, [`open_index`](build.py)
opens the same reader and advises the operating system that the two largest
tables will be read in random order.
