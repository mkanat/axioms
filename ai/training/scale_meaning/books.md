# Do the same decisions carry over to books?

**The distinction between association and shared positions carried over.** On
128 comparisons against a strongly associated alternative, counting common books
picked the intended role 55 times. Matching both immediate neighbors in
different books picked it 98 times.

This repeats the [WikiText experiment](README.md) on books. A paragraph still
supplies the neighboring positions. A whole PG-19 book takes the place of a
Wikipedia article when deciding whether two witnesses come from different
sources.

These comparisons were chosen before scoring PG-19. The questions were already
visible in the other experiments. This checks another corpus with those
questions held fixed. It also checks two additional lists on their own terms.

| List                                                    | Decisions | What they ask                          |
| ------------------------------------------------------- | --------: | -------------------------------------- |
| [Original](../meaning/probes.txt)                       |     1,024 | Four groups of 32 quartets             |
| [Balanced replication](../meaning/replication.txt)      |       512 | Four groups of 16 additional quartets  |
| [Opposition replication](../opposition/replication.txt) |       512 | 64 additional contrasts with opposites |

The scores count a tie as half correct and leave the whole quartet tied when any
member has no observed use. Each quartet gives eight related questions. The
eight questions reuse the same four words. The balanced replication shares 72 of
its 256 words with the original list and the opposition replication shares 14.
The group names and intended pairings are judgments by the assistants who wrote
the probes.

- **Single** compares immediate neighbors separately with their directions
  preserved. **Both** requires the left and right Masses to occur around the
  same hole in a single paragraph. Both comparisons require matching evidence
  across book halves. The halves are disjoint sets of entire books, selected by
  the low bit of each book ID's SHA-256 digest.
- **Mirror** reverses the left and right origins in one half. **Rotate** breaks
  simultaneous observations by rotating right neighbors within each Mass in each
  half. It preserves the two individual column counts.
- **Pooled** matches the same two origins with all the books pooled. **Book**
  compares the sets of books mentioning each Mass. The program prints this last
  row as `Article` for consistency with WikiText.

## Scale

The corpus preparation orders books by a stable hash of the book ID. Use that
order, pausing at the end of the first whole book taking us across each target
of one million, ten million and one hundred million tokens. The fourth reading
uses every training book. Counts include punctuation.

The first five scores use the original questions. The last two use **Both** on
the additional lists.

|  Books |        Tokens | Single |  Both | Mirror | Rotate |  Book | Balanced | Opposition |
| -----: | ------------: | -----: | ----: | -----: | -----: | ----: | -------: | ---------: |
|     12 |     1,031,750 |  59.2% | 57.5% |  52.1% |  57.9% | 52.1% |    51.9% |      51.6% |
|    136 |    10,138,740 |  70.3% | 70.4% |  52.5% |  68.8% | 56.4% |    69.6% |      54.8% |
|  1,218 |   100,039,482 |  73.5% | 77.1% |  56.6% |  72.1% | 58.9% |    76.0% |      60.9% |
| 28,600 | 2,379,580,332 |  75.1% | 79.4% |  60.3% |  76.2% | 58.8% |    79.9% |      63.1% |

On the original questions **Both** tied 218, 10, 0 and 0 times at these
checkpoints. The corresponding counts on the balanced list were 301, 29, 4
and 0. At the smallest scale, ten original and 22 balanced quartets had a
missing Mass. By 100 million tokens every requested Mass had occurred. There
were still gains after that point. Moving from 100 million tokens to the
complete corpus added 24 correct decisions on the original list.

## Similar amounts of text

The same rule on a comparable number of tokens gives a useful check across
domains. Scores for **Both** use only matching frames across source halves. The
last two columns isolate choices against a close associate. Each entry in those
columns compares **Both** to source overlap alone.

| Training text                | Original | Balanced | Opposition | Associated, 128 | Associated, 64 |
| ---------------------------- | -------: | -------: | ---------: | --------------: | -------------: |
| 99.2 million WikiText tokens |    76.4% |    74.4% |      62.8% |  78.1% vs 39.1% | 67.2% vs 28.1% |
| 100.0 million PG-19 tokens   |    77.1% |    76.0% |      60.9% |  74.2% vs 43.8% | 72.7% vs 46.9% |

The gap between co-mention and occupying the same position occurs in both
collections. Articles and books differ in length, vocabulary, subject matter and
tokenization. The comparison does not isolate one cause.

## All books

Each entry gives the number of correct decisions and the corresponding
percentage. There were no ties on any of the three lists at this scale.

| Evidence | Original, 1,024 | Balanced, 512 | Opposition, 512 |
| -------- | --------------: | ------------: | --------------: |
| Book     |     602 (58.8%) |   309 (60.4%) |     268 (52.3%) |
| Single   |     769 (75.1%) |   403 (78.7%) |     317 (61.9%) |
| Both     |     813 (79.4%) |   409 (79.9%) |     323 (63.1%) |
| Pooled   |     813 (79.4%) |   413 (80.7%) |     323 (63.1%) |
| Mirror   |     617 (60.3%) |   277 (54.1%) |     269 (52.5%) |
| Rotate   |     780 (76.2%) |   401 (78.3%) |     312 (60.9%) |

On the 64 strongly associated alternatives in the balanced list, **Both** got 50
right, compared with 28 for **Book**. For these two lists, keeping the direction
was more important than requiring the two sides to have occurred together. The
difference between **Single** and **Both** is only six decisions on the balanced
list.

**Opposites remain hard to distinguish.** On the original list **Both** gave
239/256 for same kind, 211/256 for near synonyms and 205/256 for similar roles.
Choosing the same side of a contrast against opposite alternatives gave 158/256.
On the balanced list those counts are 118, 119, 100 and 72 out of 128
respectively. A position can admit both ends of a contrast.

The two halves contain 14,264 and 14,336 book IDs. Different IDs can still share
passages and topics. These results describe how the observations agree with the
specified choices. The choices do not identify which sense of a Mass was active
in a particular book.

### Repeated paragraphs

Keeping only the first occurrence of every case-folded training paragraph
removes 3,630,308 of 37,304,246 rows, or 81,969,157 tokens. This leaves
2,297,611,175 tokens and keeps the book halves fixed. The lookup checks the
original text for equality before dropping a row.

Under that restriction **Both** gives 814 correct on the original list, 409 on
the balanced replication and 323 on the opposition replication. **Book** gives
606, 310 and 271. The two associated-foil subsets still give **Both** an
advantage over **Book** with 99 versus 55 of 128 and 50 versus 28 of 64. Exact
paragraph repetition has little effect on these comparisons. Excerpts within
longer paragraphs and altered copies can still occur.

## The paper's own comparisons

**Both** gives the same four positional answers as on WikiText. For `dog`, it
prefers `truck` (2.3163%) to `ran` (1.1146%). Here the two sides matter.
**Single** prefers `ran` (7.3203%) to `truck` (6.4831%). **Both** also puts
`low` closer to `cold` than to `wall`, `wall` closer to `water` than to
`wooden`, and `fence` closer to `wall` than to `water`.

The two Meaning questions show a different limitation. There are 7,823 uses of
`kitten`, 68,622 of `cat`, 165,634 of `dog` and 1,188,021 of `young`. The first
two measures use all the two-sided observations. The last two pool the books and
compare
[equal numbers of uses](README.md#the-papers-examples-on-the-larger-corpus) with
$k=100$. The last column also requires exact lowercase central words.

| Reference | Alternatives in order | Both              | Pooled            | Equal uses       | Exact centers, equal uses |
| --------- | --------------------- | ----------------- | ----------------- | ---------------- | ------------------------- |
| cat       | kitten, dog           | 7.2134%, 10.5985% | 7.4229%, 11.0491% | 7.3649%, 6.6462% | 7.7884%, 7.0794%          |
| young     | kitten, cat           | 0.3166%, 0.9505%  | 0.3292%, 0.9740%  | 0.8749%, 0.9528% | 0.8437%, 0.9098%          |

As on WikiText, equating uses moves `cat` toward `kitten`. The reversal for
`young` after requiring lowercase central words on WikiText does not repeat
here. A constituent of a description need not fit the positions of the thing
described. [A test with Collections](age.md) asks whether `young cat` fits the
positions of `kitten` better than `old cat` does.
[The equal-use check](equal.md) extends the comparison of single words to the
three lists of quartets.

## Reproduce

Follow the [PG-19 preparation instructions](../corpus/README.md). Then run from
the repository root.

```bash
python3 -m ai.training.scale_meaning.books
python3 -m ai.training.scale_meaning.books --equal
python3 -m ai.training.scale_meaning.books --deduplicate
python3 -m ai.training.scale_meaning.run --pg19 --compare cat kitten dog --compare young kitten cat --compare dog truck ran --compare low cold wall --compare wall water wooden --compare fence wall water
python3 -m ai.training.scale_meaning.run --pg19 --exact-centers --compare cat kitten dog --compare young kitten cat
```

The first command reads training paragraphs once. It retained 167,575,161
occurrences of the 842 requested Masses. The measured run took 7 minutes 24
seconds on one CPU core with a peak resident size of 1.34 GiB. Each occurrence
of a requested Mass contributes three unsigned 32-bit integers to a temporary
file, one book ID and the two immediate neighbor IDs. These are exact lookups.
Zero means a neighbor was missing at a paragraph boundary. The comparison
reconstructs one quartet at a time and preserves occurrence order for the
rotation control. The temporary files in `tmp/symbols/scale_meaning/` took about
1.9 GiB and are removed on exit. Running this compact representation on the
WikiText training split reproduced all the measures it shares with the direct
implementation. No 32-occupant restriction is applied here. That test would
require counting the other occupants of the same holes throughout the books.
