# Reproduce the opposition and writing experiments

Start from the repository root. All substantial intermediate files, including
the reading packets, are under `tmp/symbols/lexicon/opposites/`. The reference
run used Python 3.14.11, a C++20 compiler, little-endian four-byte unsigned
integers and DuckDB 1.4.4 for title metadata. The experiment after source
preparation needs about 5 GiB of local storage. Run stages in order. The writers
and both reading selections can run without a dictionary database.

## Required sources

- Use [corpus preparation](../../corpus/README.md) for PG-19, Tatoeba, WikiText
  and Brown. Keep the PG-19 training Parquet files as well as the prepared
  training rows. Use the original [Tatoeba snapshot](../../corpus/tatoeba.md)
  for identical judgments and check its digests. Tatoeba refreshes its exports.
- Prepare the complete [articles](../../corpus/articles/README.md) with their
  four training indexes and page lookups. Prepare and index the
  [parliamentary turns](../../corpus/speech/README.md). These two sources are
  only needed at evaluation.
- For dictionary scoring prepare the
  [English entries](../../corpus/entries/README.md) and
  [literal source markup](../../corpus/entries/markup/README.md). These guides
  include exact source identities, licenses and preparation checks. The word
  links are from the same 1 October 2026 English Wiktionary dump.

## Learn and freeze

The first two commands here can be skipped if the PG-19 index and
`tmp/symbols/bridges/frames.tsv` already exist. The tests exercise small
examples with no downloaded data.

```sh
python3 -m ai.training.completion.build_large pg19
python3 -m ai.training.bridges.frames --build
study=ai.training.lexicon.opposites
source=ai/training/lexicon/opposites
out=tmp/symbols/lexicon/opposites
python3 -m unittest "$study.test_opposites" "$study.test_next" "$study.test_audits"
sha256sum -c "$source/before.sha256"
uv run --no-project --with duckdb==1.4.4 python -m "$study.screen"
python3 -m "$study.derive" positions
python3 -m "$study.forms" > "$out/forms.txt"
python3 -m "$study.derive" openings
python3 -m "$study.exclude"
python3 -m "$study.write"
python3 -m "$study.blind"
sha256sum -c "$source/predicted.sha256"
```

The [first plan](plan.md) explains how each comparison is constructed. The
`forms` command just repeats the selection in `derive positions` to save the
human-readable alignments. Each line of [forms.txt](results/forms.txt) gives the
pattern, the number of qualifying `un` pairs, the number of books containing
those pairs in that pattern and the number of all spelling pairs in it. The
first two lines are the most frequent single interiors used for controls. The
final line gives the number of patterns for each variant.

`exclude` independently recovers counts for all 282,704 exchanges from the
openings. It verifies both occurrence and book totals against the original
interval scan, and counts what survives removing a whole interior. The
[raw replay](replay_raw.py) below checks those openings themselves. A separate
full learning run with Python 3.12 and a different hash seed reproduced all 61
digests in [predicted.sha256](predicted.sha256). The second run also reproduced
both dictionary comparisons, the book packets, both sets of scores from the
published ballots, the follow-up forecasts and the entire follow-up writing
table byte for byte.

## Score the first plan

```sh
python3 -m "$study.dictionary" > "$out/lexical.links"
python3 -m "$study.markup" > "$out/markup.links"
python3 -m "$study.readings"
python3 -m "$study.measure" speech
python3 -m "$study.measure" articles
```

The two [link](results/lexical.links) [reports](results/markup.links) count
accepted unordered opposites and synonyms under each source restriction. The
`.txt` tables give methods on matched sets. `wins` and `ties` are individual
comparisons. `head_percent` gives each X the same weight. `joint_wins` and
`joint_losses` compare Joint with the named method, allowing a change between a
tie and a decision to count. The last columns count X's where Joint did better
or worse after averaging each X's comparisons. `.open` reports a single choice
against the whole inventory. Unresolved choices include links excluded for
ambiguity or source scope.

In the writing tables, `pages` counts whole documents, including one turn per
document for speech. All differences are against the unrestricted literal
writer. Gains and losses compare exact hits, and plus and minus count documents
with a net improvement or decline. In `.matched`, `origins` counts X M pairs and
`x` counts distinct first words. `expected` uses the number of observations with
U at **each** X M times the corresponding control hit rate. The two means give
each X M equal weight. Plus and minus compare the two rates by X M.

## Follow-ups

The [new writers](next.md) and the [second reading](book_plan.md) were fixed
separately after inspecting the primary results. Each checksum covers the
corresponding plan, procedures and forecasts or packets. The
[usage audit](audit.md) only reclassifies observations after scoring.

```sh
python3 -m "$study.continue_pairs"
python3 -m "$study.retie"
python3 -m "$study.double"
sha256sum -c "$source/next.sha256"
python3 -m "$study.unseen"
python3 -m "$study.book_packets"
sha256sum -c "$source/book.sha256"
python3 -m "$study.book_readings"
sha256sum -c "$source/audit.sha256"
python3 -m "$study.usage"
python3 -m "$study.check" > "$out/check.txt"
python3 -m "$study.replay_raw"
sha256sum -c "$source/after.sha256"
for file in "$source/results/"*
do
    cmp "$file" "$out/${file##*/}"
done
```

[check.py](check.py) independently groups spelling pairs in SQL and recovers the
main comparison with a separate calculation. It also checks the paired hit
arithmetic in all 5,188 writing rows and equality of the interval and majority
forecasts for **every** possible input. The slower [raw pass](results/raw.txt)
rereads the case-preserving tokenized training text of all books, articles and
turns. It reconstructs the positions in strings and compares every event's
document, offset, first word, interval, earlier alignment and answer with the
numeric scan. It checks from prepared text onward. See the corpus guides for
checks on tokenization and extracts.

The [follow-up writing table](results/unseen.txt) reports each split and a
`combined` row when there is more than one split. `forms` counts distinct U X M.
Gains and losses compare the given action with the literal baseline for that
length. The last columns compare with the `suffix` action of the same length.
For two tokens that action first writes the extension and then settles literal
ties by the corresponding longer X M Y count.

In [usage.txt](results/usage.txt) the letters `a` and `s` identify opposite and
synonym. In `triples` they stand for the proposed partner and its matched
control. `given_link` conditions on an answer in one of those two groups at each
X M. The columns otherwise follow the matched-position tables.

## Reading assignments

The two text-free [utterance](ballots.txt) and [book](book_ballots.txt) ballot
files have one line per fresh session. Each line gives the packet number,
SHA-256 of its exact local display and the labels in display order. The
[utterance](rubric.md) and [book](book_rubric.md) instructions were the only
task information supplied with each packet. Each session received a single local
file and returned numbered labels. These judgments are observations. Repeating
the sessions could produce different responses.

The default commands above recompute agreement from those observations after
verifying every packet, prompt and key. `alone` counts triples where only that
arm had two readers agreeing on that category. In the book table, `first` and
`second` follow the order of the comparison name. For `matched_book` the two
sides are Joint and control. For `fixed_book` they are with and without U. The
last two columns identify disagreements within the one-sided counts. A dash is a
disagreement and a question mark is joint uncertainty.

For a new reading, give each packet in `blind/` or `passages/` and its
corresponding rubric to a separate reader with no surrounding history. Record
one response per line such as `1 A` in a file with the same two-digit stem and
the suffix `.ratings` next to that packet. Pass `--collect` to the corresponding
reading command to build a fresh local ballot. The checksums of the original
outcomes apply to the published ballots only.

## Try an exchange or a prefix

The [trace command](trace.py) looks up the original evidence and forecasts.
Separate punctuation marks with spaces. A completion needs one of the retained
openings at the end of its prompt and an eligible X. Anything before that
opening is ignored. Book votes can return offensive or obsolete language, even
for ordinary prompts.

```sh
python3 -m ai.training.lexicon.opposites.trace compare vacant occupied open
python3 -m ai.training.lexicon.opposites.trace complete 'both agreed and'
python3 -m ai.training.lexicon.opposites.trace complete 'between the past and'
```

The first command reports the book and zero-based position in the PG-19 training
index, whose first two cells are reserved. The last query shows why two
continuations can be plausible. The longer literal opening produced
`the present`. The fixed partner vote produced `the future`. A local choice
cannot establish which one a particular author intended.
