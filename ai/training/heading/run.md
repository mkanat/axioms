# Reproducing the paragraph experiments

All commands start in the repository root. Data, readers' packets and large
output files stay under `tmp/symbols/`. The new training tables and predictions
need about 13 GiB in addition to the prepared corpora and their indices. We used
Linux, Python 3.14.11, GCC 16.2 and native little-endian four-byte unsigned
integers. Run the passes sequentially. The largest of these training passes used
about 2.2 GiB of resident memory. The shared corpus indices need more memory to
build.

## Corpora and checks

Use the [article preparation commands](../corpus/articles/README.md#reproduce)
through the encyclopedia lead index and the
[overlap check](../corpus/articles/positions.md#how-to-reproduce-the-checks).
The required pieces are the training, development and test article files, page
lookups and four article index parts, the lead index, the original titles and
the `articles/overlap/{dev,test}.tsv` files. Avoid adding lead and article
counts as they include the same openings.

The source is
[English Wikipedia, 1 November 2023](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en)
by Wikipedia contributors. Linked article examples are short tokenized excerpts
or adaptations with the corresponding page ID. The additional source is
[WikiText-103 raw v1](https://huggingface.co/datasets/Salesforce/wikitext/tree/main/wikitext-103-raw-v1)
by Stephen Merity, Caiming Xiong, James Bradbury and Richard Socher, also from
Wikipedia contributors. See [the source notes](../corpus/README.md) and
[Wikipedia's text license](https://creativecommons.org/licenses/by-sa/4.0/). The
marked-section check uses the raw files through the existing loader. It rejoins
WikiText hyphens, retokenizes the lines and keeps one copy of each normalized
title. The same source format can leave markup and imperfectly identified
sections.

```sh
python3 -m unittest ai.training.heading.test_heading
python3 -m ai.training.heading.prepare
sha256sum -c ai/training/heading/before.sha256
uv run --no-project --with duckdb==1.4.4 python -m ai.training.heading.validation
uv run --no-project --with duckdb==1.4.4 python -m ai.training.heading.older
```

[Collect](collect.cpp) screens whole lines at every length before keeping exact
per-document spelling counts in `mass.tsv` and the ordered positions and
openings in `pairs.tsv`. [Encode](encode.cpp) gives repeated spellings IDs and
writes one sequence per page to `observed`. The initial hash screens only
discard entries too rare to qualify. Any collision would enlarge the pool for
the exact pass. [Count](count.cpp) reads those sequences and records 5,334,676
columns in 34,022 groups. The first three unsigned integers of each column give
the cue, number of observed positions and number of Ends. The next fourteen give
seven pairs of IDs and observed counts. The last ten give the body choice
holding H fixed and the choice of both positions together, first literally and
then with movement.

## Fixed forward proposals

```sh
for split in dev test; do
  python3 -m ai.training.heading.predict "$split"
  python3 -m ai.training.heading.score "$split"
  python3 -m ai.training.heading.sequence "$split"
done
python3 -m ai.training.heading.evidence test
python3 -m ai.training.heading.readings report
```

[Enumerate](openings.py) one opening after the lead and after each pair,
including the final End on each article. The reader of the raw article knows
where the pairs are. [Prediction](predict.py) passes only the visible prompt to
the writer and saves the complete replies before [scoring](score.py). The scorer
rejoins the raw answers and verifies the page, cut and prompt. The outer
decision and the conditional spelling are stored separately. The decision to
continue can still leave a blank answer.

In the score output `n` counts openings, `alive` counts continuations and
`linked` counts exact complete short lines using both origins. `lead` and
`prior` are the single-origin comparisons. `rotate` moves lead cues and
`possible` counts target spellings in the inventory. The heading test uses
`alive` as its denominator. The End test uses `n`. On the following words `one`
and `three` indicate literal forms and `move` and `triple` permit movement. The
prefix `prior` keeps the previous origin with lead cues, `new` uses the proposed
heading and `given` receives the author's heading where recognized.
`both_triple` requires both positions with the new origin. `moved_joint` takes
the entire Collection as the unit of choice.

The [masked reading](readings.py) replays [two grades per display](grades.tsv)
using digests of the displayed text. To inspect the packets themselves, run
`python3 -m ai.training.heading.readings packets`. The original readers each
received just the [rubric](rubric.md) and one of the resulting packet files in
`tmp/symbols/heading/blind/`. The `collect` operation validates the
corresponding `.ratings` files and replaces the grade file. It is unnecessary
for replay. A new panel may produce different judgments.

## Changing origins inside the body

```sh
python3 -m ai.training.heading.prepare --alternatives start edge two upper
for split in dev test; do
  python3 -m ai.training.heading.edges "$split"
  python3 -m ai.training.heading.holding "$split"
done
python3 -m ai.training.heading.novelty test
python3 -m ai.training.heading.assemblies test
```

[Edges](edges.py) checks that the heading and cue vocabularies and both literal
opening vocabularies remain identical before changing movement. The follow-up
[holding comparison](holding.py) verifies that it reproduces every earlier
revised opening before varying the origin and joint selection. Both novelty
checks use the four article indices. They release sparse memory-mapped pages in
batches with Linux `madvise`.

## Reading back from the body

```sh
work=tmp/symbols/heading
g++ -std=c++20 -Wall -Wextra -Werror -O3 ai/training/heading/mirror.cpp -o "$work/mk-mirror"
"$work/mk-mirror" "$work"
sha256sum -c ai/training/heading/extra.sha256
for split in dev test; do
  python3 -m ai.training.heading.mirror "$split"
  python3 -m ai.training.heading.feedback "$split"
  python3 -m ai.training.heading.balance "$split"
  python3 -m ai.training.heading.same "$split"
  python3 -m ai.training.heading.revision "$split"
done
```

[Mirror](mirror.py) emits a proposed concealed line and two versions of the next
line. [Feedback](feedback.py) checks that the original controls still match
every existing forward proposal. In that output `old` uses the old column alone,
`paired` prioritizes body columns, `union` lets the old column compete, and
`rotated_union` changes the actual body evidence. Names with `_via` use H as the
new origin, `_direct` reads J directly and `_both` requires H and J via H to be
correct. [Page balancing](balance.py) and [reconsideration](revision.py) are
exploratory checks. The first samples one place per eligible page by minimizing
the digest of `heading-check/{page}/{cut}`. The second verifies that restoring
the same six author tokens reproduces every corresponding reading.

## Moving words in the short paragraph

This follow-up uses the same observed cue and heading IDs. [Lines](lines.cpp)
replaces the four data columns otherwise reserved for body openings with four
forms of the short line. [Origin](origin.cpp) exchanges the original heading ID
and one of these form IDs to align the next page position on the form itself.
Its mass ledger counts the reduced sequence of pairs, where every short position
precedes a long one. Neither experiment uses the auxiliary high-follower
spelling restriction. Run after both training passes above.

```sh
work=tmp/symbols/heading
mkdir -p "$work/lines"
cp "$work/mass.tsv" "$work/heads.tsv" "$work/cues.tsv" "$work/lines/"
g++ -std=c++20 -Wall -Wextra -Werror -O3 ai/training/heading/lines.cpp -o "$work/mk-lines"
g++ -std=c++20 -Wall -Wextra -Werror -O3 ai/training/heading/origin.cpp -o "$work/mk-origin"
"$work/mk-lines" "$work"
"$work/count" "$work/lines"
for k in 0 1; do
  out="$work/origin$k"
  mkdir -p "$out"
  cp "$work"/lines/body?.tsv "$work/cues.tsv" "$out/"
  cp "$out/body$k.tsv" "$out/heads.tsv"
  cp "$work/heads.tsv" "$out/body$k.tsv"
  "$work/mk-origin" "$work/lines" "$out" "$((k+1))"
  "$work/count" "$out"
done
for split in dev test; do
  python3 -m ai.training.heading.lines "$split"
  python3 -m ai.training.heading.origin "$split"
  python3 -m ai.training.heading.roll "$split"
done
sha256sum -c ai/training/heading/results.sha256
```

## Trying other leads

```sh
python3 -m ai.training.heading.writer 'Aule Veth was an American actor, composer and writer.' --steps 4
python3 -m ai.training.heading.trace
python3 -m ai.training.heading.trace --article test 19429779 6
python3 -m ai.training.heading.roll test --page 51240112
```

The first command needs just the main training tables. It shows the proposed
answer even when the stop decision says End. It feeds back only proposed short
lines, stopping at End or the requested limit. Pass earlier headings as further
positional arguments. [Trace](trace.py) also shows the inferred interval and the
separate reading task. The last argument of `--article` is the zero-based index
of the last exposed paragraph inside the article, with zero for the lead. These
examples were selected to illustrate successes and failures after inspecting
results. The last command feeds back each new heading starting only from the
lead. It prints a conditional proposal for five steps. In the separate binary
decision code 1 means End and code 2 means continue.

## Verification

The [small tests](test_heading.py) cover signed movement, End, rotation, masked
packet isolation and a synthetic page corpus through the C++ passes. We also
compared the primary page and spelling records to a separate raw scan, including
all 263 zero-token rows. Of 8,024,958 recognized training positions, 7,861,225
were first occurrences of that spelling on a page. An independent reader checked
column examples and reconstructed the primary answers on every development and
test opening. A repeat encoding after adding alternative intervals matched the
original ledgers byte for byte. A second lookup with bounded sparse reads
reproduced all novelty counts.

The [primary plan](plan.md) and [follow-up plan](feedback-plan.md) distinguish
the earlier choices from later diagnostics. File checksums identify the frozen
code, tables and prediction files. They provide a way to catch changes during
replay. They do not make this an independent replication or turn follow-up
analyses on the same pages into a new holdout.
