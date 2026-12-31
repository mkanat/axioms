# English parliamentary turns

How much of a continuation survives a change of speaker? Here a unit in
[Symbols](../../../symbols.md) can be one turn, the next uninterrupted exchange,
or a whole debate section. This corpus preserves the order needed to try all
three.
[Hansard](https://www.parliament.uk/about/how/publications/hansard/index/) is an
edited record of formal proceedings. It includes procedural statements and
speeches. Adjacency alone cannot establish that someone answered a question.

## Source and scope

Contains Parliamentary information licensed under the
[Open Parliament Licence v3.0](https://www.parliament.uk/site-information/copyright-parliament/open-parliament-licence/).

Tomaž Erjavec et al.,
[ParlaMint 5.0](https://www.clarin.si/repository/xmlui/handle/11356/2004),
CLARIN.SI, 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
[UK component](https://github.com/clarin-eric/ParlaMint/tree/v5.0/Samples/ParlaMint-GB)
credits Matthew Coole for its TEI encoding. Its source is the UK Parliament
Hansard API. We used the
[English UK archive](https://www.clarin.si/repository/xmlui/bitstream/handle/11356/2004/ParlaMint-GB.tgz?sequence=14&isAllowed=y)
for both chambers from 5 January 2015 through 21 July 2022. The archive header
counts 126,705,494 words. Our tokenizer counts punctuation separately.

We assigned whole calendar years before examining completions. A meeting covers
one chamber on one day. The table counts sections with at least one turn. A
switch requires consecutive turns in that section, no intervening note and two
different identified speakers. The last column counts switches whose preceding
turn ends in a question mark.

| Split | Years             | Meetings | Sections |   Turns |      Tokens | Switches | After `?` |
| ----- | ----------------- | -------: | -------: | ------: | ----------: | -------: | --------: |
| Train | 2015–20           |    1,740 |   24,449 | 536,113 | 108,720,991 |  493,842 |   143,716 |
| Dev   | 2021              |      267 |    3,928 |  75,093 |  17,359,012 |   67,899 |    19,759 |
| Test  | 2022 through July |      202 |    2,798 |  59,706 |  12,740,250 |   54,053 |    15,653 |

Training contains 1,898 of the 1,951 identified speakers. The 37 development
speakers absent from training contribute 1,456 turns. In test, 47 speakers
absent from training contribute 1,821 turns. Sixteen first appear in test.
Speaker recurrence and formulaic parliamentary language both matter when
interpreting continuations.

## Preparation and checks

Run from the repository root with Python 3.12 or newer, curl, a C++20 compiler
named `g++` and about 4 GiB free for a fresh build. The download is 545,300,967
bytes. [Preparation](prepare.py) verifies its pinned SHA-256 even on reuse.
Archive and generated files stay under ignored `tmp/symbols/speech/`.

```bash
python3 -m unittest ai.training.corpus.speech.test_speech
python3 -m ai.training.corpus.speech.prepare
python3 -m ai.training.corpus.speech.verify
python3 -m ai.training.corpus.speech.index
python3 -m ai.training.corpus.speech.overlap
sha256sum --quiet -c ai/training/corpus/speech/prepared.sha256
```

Independent builds on Python 3.13.15 and 3.14.11 produced identical
[digests for all 51 files](prepared.sha256) on little-endian Linux. The binary
position tables use the machine's native byte order.

[Verification](verify.py) matched **all 670,912 turns** to the same release's
plain text by turn ID after tokenization. It also checked the one-to-one speaker
mapping, chair labels against the metadata export, chronological IDs, file
alignment and exact concatenation of years. Every turn has text. The
[fixture tests](test_speech.py) cover missing speakers, interruptions, repeated
text, mismatched exports and matches at row boundaries.

## Reading the rows

Training, development and test use the basenames `train`, `dev`, `test`.
Individual years have the same layout under `years/`. All four files are UTF-8
with one line per turn and no header. Ordering is by date, Commons before Lords
on a shared date, then original source order within each meeting. Each chamber
and section starts a new context.

- `.txt` joins the segments of one TEI utterance with spaces, preserving case
  and punctuation under the shared [tokenizer](../encyclopedia.py). It converts
  curly apostrophes to straight ones. Editorial notes and headings stay out.
- `.ids` identifies a section by date, chamber and one-based original division
  number, including empty divisions when numbering.
- `.meta` gives tab-separated `date chamber debate speaker turn gap segments`.
  The debate matches `.ids`. The speaker is a stable code assigned on first
  observation. The 2,996 missing attributions use `-`, which cannot establish
  identity. The turn is the original TEI ID. A gap of 1 marks a section start or
  intervening editorial material. A gap of 0 permits adjacency even when the
  speaker stays the same. The final field counts source segments.
- `.roles` is for reference checks only. Tabs separate the turn ID, source role
  (`chair` or `regular`), section type and tokenized original heading. All
  16,345 chair labels occur in the Commons. Computed topics and linguistic
  annotations are excluded.

```python
from ai.training.corpus.speech.prepare import turns

first = next(turns("train"))
assert first == next(turns("2015"))
```

The [position index](index.py) uses folded training text only, with one row per
turn, 156,604 distinct Masses and zero-based rows matching `turns("train")`. The
index keeps turn boundaries intact. To study a longer exchange, join rows
explicitly using section IDs and the gap field.

## Repetition across time

The [overlap check](overlap.py) uses the
[article search](../articles/overlap.py) within turn boundaries. Among
development turns, 2,123 equal a complete training turn after case folding and
542 more share a run of at least 32 tokens. Among test turns those counts are
1,806 and 188. The longest shared runs have 149 and 708 tokens respectively. We
kept these turns so removal cannot create artificial neighbors. The check misses
shorter partial matches and paraphrases.

Each sparse `dev.overlap.tsv` or `test.overlap.tsv` row contains a held-out row,
matched length, whole-turn flag, held-out start, training row and training
start, all tab-separated. Positions start at zero. These are evaluation records
and include information from the unseen continuation. Keep them outside
generation.
