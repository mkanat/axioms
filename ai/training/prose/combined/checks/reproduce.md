# Checking the combined prose experiment

Use Python 3.12 or later, a C++20 compiler called `g++` and a little-endian
Linux host. From the repository root, run the following checks without any
language data.

```sh
d=ai.training.prose.combined.checks
sha256sum -c ai/training/prose/combined/checks/before.sha256
python3 -m unittest "$d.test_checks"
```

These fixtures create training and evaluation paragraphs, component ledgers and
expected answers for 116 openings. They test a leading End, a veto, a difference
between the two tasks, a change of displacement, the removal of the original
article and a case where ending a reply at +6 cuts through a Collection. A
deliberately changed official answer must fail comparison.

## Inputs

Use the [common preparation](../../files.md), including the literal choices, the
earlier article ballots, confirmed returns, opening exchanges, partner
agreement, selected joint decisions, overlap tables and official
[combined replies](../plan.md). Each choice in [replay.cpp](replay.cpp) comes
solely from a component ledger, the training text and visible words. The
official combined ledger is used only for comparison after the independent
reconstruction is written. One may prepare these ledgers in parallel. The
[independent continuations](../chains/plan.md) are required only for the last
step.

- The small rehearsal uses `tmp/symbols/prose/pilot` for the corpus. As in the
  combined writer, the opening, history and joint experiments keep their small
  answer tables in `tmp/symbols/prose/` under the respective experiment
  directories in `pilot`. Its strong decision is the short literal control. The
  rehearsal used for checks has the refreshed joint choices selected on full
  development.
- The large runs use `tmp/symbols` as the corpus root, with the published
  component answers, official replies and independent continuations in
  `tmp/symbols/prose`. Do not mix ledgers from different runs.
- All output of these checks goes to `tmp/symbols/prose/combined/checks` under
  `pilot`, `dev` or `test`. Binary files and per-opening data remain there. Only
  aggregates and logs are needed for the report.

```sh
d=ai.training.prose.combined.checks
python3 -m "$d.run" dev --pilot
python3 -m "$d.manual" dev --pilot
python3 -m "$d.availability"
python3 -m "$d.chains" dev --pilot

part=dev
python3 -m "$d.run" "$part"
python3 -m "$d.manual" "$part"
python3 -m "$d.chains" "$part"
sha256sum -c "tmp/symbols/prose/combined/checks/$part/replay.sha256"
```

Use `part=test` for the final comparison. To interrupt or rerun individual
stages, pass one or more `--step` arguments to `run` in order. The stages are
`replay`, `score`, `proposals`, `flanks`, `report`. After replay, `score`
requires exact binary identity with both official ledgers and compares resolved
answers position by position. The full runs read the shared text and position
files by memory map, including random reads across those files.

## Independent routes to the counts

1. [Exposure](exposure.hpp) obtains training suffix widths of the **author's**
   words from the literal study. It checks full words, sixes, rows and the
   32-position condition against the vocabulary and
   [overlap tables](../../overlap/plan.md). For earlier article matches it
   computes suffix widths from earlier occurrences. For repeated words in one
   paragraph it separates six possible cut positions, ensuring the previous copy
   ends by the original cut. Greedily remove the longest known suffix to count
   the minimum number of observed pieces. Truncating the final pieces of any
   competing cover cannot increase the number needed for an earlier prefix.
2. [Direct matching](presence.hpp) checks **proposals** without using width
   tables or overlap matches. Search the training positions and the article
   supplied through the cut. Try all shorter contiguous pieces for absent
   proposals and use dynamic programming to count the least number. Require
   identical successful requests, source decisions, coverage and adjacent pair
   masks from these two routes. One always continues in the training paragraph.
   Verify every real change proposed by the strong literal and direct article
   writers against the corresponding source. Proposals agreeing with those
   verified answers need no further search.
3. The [exhaustive pilot check](availability.py) physically lists **all**
   relevant intervals from training, previous paragraphs and the open paragraph.
   It independently recounts paired effects for every writer on the eight tasks
   per ballot, combinations of sources, widths reaching left, new pairs, longest
   pieces, minimum assembly and internal new links. Large-scale versions of
   these checks use the first two routes.
4. For **every** proposed fresh six, [manual reconstruction](manual.py) repeats
   the donor exchange on the complete word sequences before comparing the result
   with both the output and all continuations through +12. It also repeats the
   alternative-passage search by trying all possible placements in Python. Do
   that for all pilot questions and all full cases with at most 128 sites. At
   129 to 1,024 sites check requests divisible by 67. At larger counts check
   requests divisible by 1,021. The primary [search](flanks.cpp) always
   considers **every** site for every proposal.
5. [Reopening](chains.py) compares each later choice against a separate
   [forward record](../chains/plan.md). The exact set of starts, their page,
   paragraph, visible length and continued agreement through twelve or End must
   match when reopening at six. Other points of reopening are measured on
   exactly these proposals.

The pilot prompted some additional detail. When an ordered pair is new,
distinguish whether only its left or only its right Mass was unknown to
training, both or neither. When the left was unknown, check whether this is the
first time the article has supplied it. A new link **after** an unseen spelling
and a new link **to** an unseen spelling make different demands on the writer.
