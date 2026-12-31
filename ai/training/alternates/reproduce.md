# Repeating the spelling comparisons

Use a checkout with both the [2023 articles](../corpus/articles/README.md) and
the [2026 paragraphs and references](../corpus/links/README.md) prepared. The
first source needs the training text and its article lookup. The second needs
both held-out partitions, their reference lookups and the exact paragraph
overlap checks. The four case-folded article indices are optional for this
study.

Run from the repository root. The tested environment used Python 3.14.11, GCC
16.2.1, standard C++20 and little-endian four-byte unsigned integers. Unicode
character classes and case folding can vary by Python version. The extra files
in `tmp/symbols/alternates/` take about 17 GiB. Allow 20 GiB of free space and
at least 4 GiB of RAM in addition to the two sources. [The driver](run.py) runs
the steps in separate processes, one at a time.

```sh
python3 -m unittest ai.training.alternates.test_alternates
sha256sum -c ai/training/alternates/before.sha256
python3 -m ai.training.alternates.run train
sha256sum -c ai/training/alternates/positions.sha256
sha256sum -c ai/training/alternates/extensions.sha256
python3 -m ai.training.alternates.run dev > tmp/symbols/alternates/dev.txt
cmp tmp/symbols/alternates/dev.txt ai/training/alternates/dev.txt
python3 -m ai.training.alternates.run test > tmp/symbols/alternates/test.txt
cmp tmp/symbols/alternates/test.txt ai/training/alternates/test.txt
```

The second command checks the procedures and development record saved before
scoring test. The other manifests check the first and additional training
tables. To trace a pair of spellings after the training step, use their
zero-based numbers from the `terms` file.

```sh
python3 -m ai.training.alternates.trace 256832 187123 33666 120656
```

This prints one witness per matching origin pair with its signed positions,
occupant count, then the two supporting page IDs, paragraph numbers and
within-paragraph positions. Page IDs refer to the snapshot. The last two numbers
for each witness start at zero. Use the
[article reader](../corpus/articles/lookup.py) to check the original lines.

## Reading the output

Each heading in [development](dev.txt) and [test](test.txt) is the module name
under `ai.training.alternates`. Each step can also run on its own with the
partition name as its argument after its inputs have been built. The
[protocol](protocol.md) defines the comparisons and exclusions.

- `discovery` reports all position windows and occupancy rules. Level 0 excludes
  shared words. Level 1 also requires four letters and excludes shared
  three-letter runs. The opportunity line gives level, eligible spelling count
  and four ceilings. The first two are before and after excluding shared sample
  pages, followed by the same two ceilings with two-page witnesses. `review`
  breaks down the main forecasts. It reads only unique offers, so its tie column
  is zero.
- `contrast`, `shared`, `judge` and `isolation.evaluate` handle the supplied
  alternatives. `one` and `two` count origins. `raw` and `balanced` are
  percentages with half credit for ties. The remaining columns are counts.
  `apart` in the isolation results withholds joint pages.
- `placement.tally` counts recipients, offers, successes on at least one or two
  pages, the corresponding comparison totals and recipients with success on both
  sides. The comparison is the exchanged donor except on the `loose` and
  `other_loose` rows. The latter requires a different donor.
- `construction.evaluate` counts distinct observed prefixes. `both` uses the
  left and right positions together. `partner` uses only the right position. The
  final lines show first continuations verified absent in exact case and the
  subset also absent after folding case.
- `layout.score` and `layout.orders` use role 0 for prediction of the second
  spelling from the first. Role 1 reverses that lookup. In `orders`,
  `same_events` searches backwards over the same layout instances. `exchanged`
  requires instances with the printed roles switched. `both_top` also requires
  both choices to win in those exchanged roles. `distinct` counts each of those
  pairs once.
- `layout.move` follows the mutually chosen pairs to other pages. Every
  percentage is an average over the same complete groups of four spellings. The
  first win, tie and loss counts compare the partner with the swap. The last
  three compare it with the recipient's own table. `issued` measures coverage. A
  conditioning requirement adds the word immediately before the recipient.
- `fresh` runs on test only. It separates new checks from repeated checks of the
  same predictions. The suffix 0 or 1 on a method gives the spelling rule.
  `new_targets` can overlap the other rows.

## Independent checks

The small fixtures run the production scans and compare their outputs with
direct calculations from the fixture text. The [sample check](check.py) examines
all 26,001,984 page assignments for duplicates and verifies 10,000 first
occurrences and both windows against the original text. The
[layout replay](layout/replay.py) recovers the winning arrangement and recounts
strict choices from raw lines, independently of the integer table. The
[novelty check](placement/novel.cpp) seeks full proposed sequences using their
least frequent case-folded component. It checks all proposed new words and
bridge pairs and every successful first completion in the prefix test.
