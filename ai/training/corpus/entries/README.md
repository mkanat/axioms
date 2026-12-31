# English dictionary checks

The [paper](../../../symbols.md#similarity-of-meaning) asks how much about
Meaning we can discover from usage alone. This directory supplies **external
checks only**. Keep it out of writers and out of the observations used to infer
relationships. Save proposed relationships first. A reported synonym gives
evidence that at least one use is close in Meaning. It need not fit in a
particular sentence. Silence in this source leaves the question open.

## What counts as evidence?

One Mass may occur as the head of several entries, each with several senses. An
outgoing link can belong to the whole entry or to an individual sense.
[Wiktextract](https://github.com/tatuylonen/wiktextract/tree/19f9a30) also
[expands Thesaurus references](https://github.com/tatuylonen/wiktextract/blob/19f9a30/src/wiktextract/extractor/en/page.py#L784-L838)
and
[groups near-synonyms with synonyms](https://github.com/tatuylonen/wiktextract/blob/19f9a30/src/wiktextract/extractor/en/page.py#L732-L763).
We preserve the reported labels, their scope, all duplicates, and the
extractor's source markers. No reverse links or new labels are inferred. A
missing source marker cannot establish that the exact pair was manually entered.
The [source check](markup/README.md) asks which directed pairs have the same
explicit label in the archived Wiktionary markup.

Use these three columns separately. **Sense** and **Entry** require empty source
markers on both the entry and the link, then distinguish the attachment.
**Marked** covers links with either marker. In this release all 535,098 marked
links have a `Thesaurus:` source. There are also 216 entries attributed to the
Thesaurus. These counts include 18 empty targets across all relations and many
self-links. See the [complete counts](counts.txt).

| Relation                    |   Sense |   Entry |  Marked |
| --------------------------- | ------: | ------: | ------: |
| Synonym                     | 174,675 | 100,290 | 454,990 |
| Antonym                     |  18,153 |  13,479 |  22,896 |
| Hypernym                    |  16,839 |   8,137 |   7,686 |
| Hyponym                     |   1,572 |  35,032 |  27,237 |
| Coordinate term             |  40,786 |  26,065 |   3,301 |
| Alternative form (`alt_of`) | 176,916 |       1 |       0 |
| Form of (`form_of`)         | 539,578 |       3 |       0 |

Taking only the first column, discard empty targets and equality to the head,
then count distinct **ordered, case-sensitive** pairs. There are 165,140 synonym
pairs and 15,599 antonym pairs. **85 pairs have both labels**. In 82 cases the
two occur under one entry. In 23 they occur within one recorded sense. Merging
spelling, direction or senses can conceal a disagreement. Preserve ambiguous
cases or report them separately.

Spelling requires care too. Of 176,916 sense-level `alt_of` links, 48,509 attach
to senses tagged as abbreviations and 6,862 as misspellings. These categories
can overlap. Additional variants appear among `forms` and `related` with the tag
`alternative`. Headword forms can come from automatically expanded templates and
include uncommon forms. Look for actual observed positions separately.

## Inventory and source

[English Wiktionary](https://en.wiktionary.org/), contributors, dump dated 1
October 2026. We downloaded the
[raw Wiktextract archive](https://kaikki.org/dictionary/rawdata.html) published
on 30 October. The
[website's processed English export](https://kaikki.org/dictionary/English/) has
additional data and disambiguation and was excluded. See Tatu Ylonen,
[Wiktextract](https://aclanthology.org/2022.lrec-1.140/), LREC 2022, pp.
1317–1325. The raw extraction is itself automated. Coverage, typing, decoding
and sense assignment can be imperfect.

Of 11,121,531 source records, 1,499,161 were labeled English. Their 1,396,111
distinct head spellings include multiword Collections. They have 1,795,048
senses (1,335 without a gloss), 993,231 forms, 2,735,013 outgoing relations and
772,117 example records. The example types are 98,053 examples, 628,747
quotations and 45,317 unspecified. Some quotations can repeat literary training
material. Of the example records, 1,468 lack example text. Of 718,674 with one
or more bold ranges, 29 contain a range outside `0 ≤ start < stop ≤ len(text)`.
Even an in-range highlight can cover the wrong spelling. Verify the substring
before using it.

Kaikki [credits Wiktionary's licenses](https://kaikki.org/dictionary/). Original
entry text is available under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and
[GFDL where applicable](https://en.wiktionary.org/wiki/Wiktionary:Copyrights).
See the
[Wikimedia reuse terms](https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use#7._Licensing_of_Content)
for credit, changes, imported material and exceptions. Quotations can have
separate rights. The archive, English rows and search index stay local. The
fixture text in this directory is invented.

## Which spellings have multiple example uses?

For a sense to qualify here, require a nonempty gloss list and an alphabetic
head spelling that matches one highlighted span exactly, including case. Require
a single highlighted span in the example. Keep only entries with at least two
qualifying senses with different gloss lists. The
[availability counts](coverage.txt) apply these tests separately for each type
of evidence. The `synonyms` and `antonyms` panels additionally require a link in
that category on each qualifying sense, with both source markers empty and a
different, nonempty target.

| Evidence required at each sense                           | Entries | Distinct spellings |
| --------------------------------------------------------- | ------: | -----------------: |
| One usage example                                         |   7,090 |              6,306 |
| Two different usage examples                              |     872 |                804 |
| One quotation with a reference                            |  17,884 |             16,589 |
| Two different quotations with different reference strings |   5,253 |              5,101 |
| An example and a different quotation with a reference     |   1,699 |              1,626 |

These are opportunities to test the relationship between uses. Different
citations can refer to the same book. The counts precede checks for overlap
between senses, authors or training sources. The extractor
[classifies usage examples by their templates](https://github.com/tatuylonen/wiktextract/blob/19f9a30/src/wiktextract/extractor/en/page.py#L3310-L3352).
A blank reference does not identify an author. The extractor's
[highlighting procedure](https://github.com/tatuylonen/wiktextract/blob/19f9a30/src/wiktextract/extractor/share.py#L134-L169)
can match substrings. Check token boundaries and other occurrences when building
prompts.

## Reproduce

Run from the repository root with Python 3.12+, curl and about 10 GiB free for a
fresh build. There are no external Python dependencies. The archive contains
3,082,476,978 bytes. The compressed source and generated files take about 6.3
GiB under ignored `tmp/symbols/entries/`.

```sh
python3 -m unittest ai.training.corpus.entries.test_entries
python3 -m ai.training.corpus.entries.prepare
sha256sum --quiet -c ai/training/corpus/entries/prepared.sha256
python3 -m ai.training.corpus.entries.index
python3 -m ai.training.corpus.entries.verify
python3 -m ai.training.corpus.entries.report | diff - ai/training/corpus/entries/counts.txt
python3 -m ai.training.corpus.entries.coverage | diff - ai/training/corpus/entries/coverage.txt
```

The [download URL](https://kaikki.org/dictionary/raw-wiktextract-data.jsonl.gz)
can change in place. [Preparation](prepare.py) resumes interrupted transfers and
checks the recorded size and SHA-256 on every run. Exact replay after upstream
replacement requires a copy of the matching archive. A mismatched transfer stays
in `.gz.part` for inspection. Use a separate directory for another release.

The [independent replay](verify.py) matched every English row and address to the
original archive using the language name. It checked database integrity and
matched every stored field against the English rows, identifying relation fields
by their contents. The build used Python 3.14 and the replay used 3.12. We pin
text and archive digests. SQLite storage can vary by version.

## Read the data

```python
from ai.training.corpus.entries.lookup import connect, raw, relations, url

with connect() as db:
    for link in relations(db, head="cat", kind="synonyms"):
        if link.local_sense and link.target and link.head != link.target:
            record = raw(db, link.entry)
            print(link.target, link.sense, url(db, link.entry))
```

[Lookup](lookup.py) opens `entries.sqlite` read-only. `local_sense` implements
only the scope and source checks above. Sort explicitly if order matters. The
[SQL schema](schema.sql) allows bulk checks.

- `entries.id` is the zero-based row in `english.jsonl`. Each line is a verbatim
  source record. `rows.tsv` and columns `line, start, bytes` give the zero-based
  source line, byte offset in the English file and size including newline.
  `head` holds the original spelling and `title` the optional original page
  title. `url` constructs a present-day link. The JSON does not pin revisions.
- Join each other table's `entry` to `entries.id`. `sense` is zero-based within
  the entry. A relation with `sense=-1` belongs to the whole entry and has no
  corresponding row in `senses`. A textual `hint` can be present even then.
  Targets are spellings. The target's own sense can remain ambiguous.
- `ordinal` is the zero-based index in its source list. `tags`, `glosses`,
  `raw_glosses` and `offsets` are JSON arrays. Offsets are character positions
  with the stop excluded. Missing optional text and lists become an empty string
  and `[]`, respectively. Use `raw` to inspect the full metadata.
- [The index](index.py) includes explicit lexical relations, forms, definitions
  and examples. Ordinary gloss links, descendants and translations remain
  available only in the original records.
