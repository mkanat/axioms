# Reproducing the shorter-origin study

Run from the repository root. These scripts use standard Python 3.12 or later,
C++20 via `g++` and the shared little-endian Linux formats. They use exact
integer positions. No external vocabulary or statistical model is needed.

## Small checks

```bash
sha256sum -c ai/training/prose/returns/shorter/before.sha256
python3 -m unittest \
    ai.training.prose.returns.shorter.test_shorter \
    ai.training.prose.returns.shorter.test_continuation \
    ai.training.prose.returns.shorter.test_handoff \
    ai.training.prose.returns.shorter.test_links
```

These tests build their own examples. They cover changed hidden text, multiple
paragraphs on an excluded article, two different witnesses on one article,
reversed neighbors, shifted origins, an early End, mismatching positions past
the sixth, a placement inside a discarded part of the ending and reciprocal
counts including failures. An independent traversal of all openings in a small
invented ledger checks the calculations that skip unaffected openings. A
separate check writes from ordinary text files without any evaluation index. The
test of links checks displacement, same-Mass controls, article exclusion and
keeping earlier evidence on its own article.

To run a new example on your own files, supply one UTF-8 file per document, one
paragraph per line. Use `--training` once per file. This builds a temporary
training index each time. The distinctive-Mass condition in the
[original study](../plan.md) requires at least 6,201 training positions for a
word observed twice to be distinctive. With smaller inputs expect mainly literal
copying or abstention.

```bash
python3 -m ai.training.prose.returns.shorter.handoff \
    --training article1.txt --training article2.txt --training article3.txt \
    --through 3 --limit 24 --trace 'An opening of your choice'
```

The default `--through 3` tries to write at least three unchanged positions past
X on an added movement. Use `--through 12` to require and commit twelve
positions from the cut, or `--through 0` for the main writer. Each falls back to
the [original supported decision](../support/plan.md). Decisions use only the
prefix and training tables. The optional explanation retrieves source
information after writing. The [shared live reader](../../live/) also exposes
the main writer as `--rule shorter`.

## A self-contained demonstration

[This small example](garden.py) is independent of the corpus study. It uses the
frozen live writer on four new text files and needs no downloaded data. One file
supplies a teacher, another a guide, and the article matching the longest ending
describes a student. A fourth file repeats an unrelated sentence 1,400 times so
that even a name used four times meets the unchanged distinctive-Mass condition.
The example is designed to illustrate the rule, with no score.

```bash
python3 -m ai.training.prose.returns.shorter.garden --trace
python3 -m ai.training.prose.returns.shorter.garden 'Jamie Wynn' --returns 2
```

The first command supplies this paragraph opening three times.

```text
An engineer named Hana Lee lifted a lantern. At the edge of the winter garden,
```

At first all three training articles continue with `everyone thanked Mira`, even
where the earlier person is Tomas or Noor. The next run changes `thanked Mira`
to `thanked Tomas` in the teacher's article. In the last run, the guide's
article also changes, to `thanked Noor`.

| Outside articles returning their own name | Continuation                                              |
| ----------------------------------------: | --------------------------------------------------------- |
|                                    0 of 2 | everyone thanked mira for showing them the way home .     |
|                                    1 of 2 | everyone thanked mira for showing them the way home .     |
|                                    2 of 2 | everyone thanked hana lee for showing them the way home . |

Only the student's article matches all twelve final visible positions. The other
two articles agree on `winter garden ,`. In the last run both outside articles
put their earlier Collection at +3. The writer uses the corresponding two
previously unseen Masses from the prompt. It commits through `for showing them`,
then aligns there again and writes `the way home .` and End. With `Jamie Wynn`
the same two positions in the prompt supply `jamie wynn`. There is no inference
here about whether anyone deserved thanks.

## Shared input

Start with the [paragraphs and link tables](../../../corpus/links/README.md),
[training index](../../../corpus/links/index/README.md) and
[shared formats](../../files.md). For a smaller rehearsal, start with the same
source files, run `python3 -m ai.training.prose.pilot` and use the first 6,000
training and first 500 development articles throughout. Their paragraph ordinals
match the respective prefixes of the full annotation files. No pilot observation
is pooled into the full results.

The commands below show the full development run. Substitute `test` only after
freezing the rules. Use the corresponding existing outputs if already prepared
for another prose study. For the pilot omit both `prose.prepare` calls, add
`--data pilot` to each `returns.run` call, and add `--pilot` to the other
commands.

```bash
set -e
split=dev
python3 -m ai.training.prose.prepare train
python3 -m ai.training.prose.prepare "$split"
python3 -m ai.training.prose.returns.run index
python3 -m ai.training.prose.literal.write "$split"
python3 -m ai.training.prose.overlap.run "$split"
for kind in one three
do
    for step in find vote
    do
        python3 -m ai.training.prose.returns.run "$step" --kind "$kind" --split "$split"
    done
done
python3 -m ai.training.prose.returns.support.run "$split"
python3 -m ai.training.prose.returns.fixed.run "$split" --method whole
```

The first training preparation and previous-position index are needed only once
per training corpus. The [literal catalog](../../literal/catalog.py) is optional
for live use.

## Study and independent checks

```bash
set -e
study=ai.training.prose.returns.shorter
for step in look check reopen recheck reverse issue trace
do
    python3 -m "$study.run" "$step" --split "$split"
done
for step in exposure measure score bench match survive follow links
do
    python3 -m "$study.run" "$step" --split "$split"
done
python3 -m "$study.audit" --split "$split"
python3 -m "$study.replay" --split "$split"
```

All study outputs live under `tmp/symbols/prose/returns/shorter/`, with the
pilot in its own `pilot/` subdirectory. The compiled programs are reused as
paths and rebuilt before each stage. A stage writes into a temporary directory
and publishes completed files only. The C++ programs map the large shared
training files read-only. The private development ledgers use about 1.1 GiB.
Work on the full index can take many minutes even with warm data. In particular,
the earlier-position search has billions of opportunities to inspect.

The decision stages run before the outcome comparisons. The following
cross-checks help detect mistakes that aggregate hit rates could hide.

- [check](check.cpp) re-reads every stored confirmation witness in the original
  paragraph, checking both placements and article exclusions. It also
  re-enumerates both origins directly on the full pilot. At scale this direct
  comparison covers every list of at most sixteen sites and otherwise questions
  with number divisible by 1,009.
- [recheck](recheck.cpp) verifies every stored proposed placement and its
  witnesses. It repeats the vote from scratch on eligible questions numbered in
  multiples of 1,009 at scale and all eligible pilot questions.
- [reverse](reverse.cpp) starts from the other end of the alignment. Its return
  counts must equal those from [look](look.cpp). The [Python audit](audit.py)
  separately rebuilds both decisions from raw evidence, verifies every spelling
  and donor, and reconciles the paired changes against the common scorer. It
  reconstructs both extensions and their independent agreement lengths.
- [replay](replay.py) gives [the live writer](live.cpp) a temporary directory
  containing only training files. The comparison process gives unknown Masses
  new IDs. It checks each pilot opening. At scale it takes every 50,021st
  opening, every additional response whose request number is divisible by 53,
  and every combined response whose request number is divisible by 211. It
  checks the six-position decision and both variable-length alternatives.
- [links](links.cpp) is the only study stage that reads link annotations. It
  scans every training link to form the unrelated-display controls. The full run
  can let the [separate title audit](../../combined/checks/title_probe.hpp)
  observe that same sequential read by compiling with `-DSHARED_TITLES` and
  supplying the two extra audit paths. This optional listener receives read-only
  displayed text, destination key and training article number. The standalone
  command above suffices for all results in this directory. Both outputs were
  checked for exact equality to separate runs on the pilot.

There are also early **development-only** measurements and a separate test of
keeping the longer donor while trying the placement suggested by the shorter
one. To recover those outputs and display the worked examples after the
development run, use

```bash
for step in carry marked opened distance retained screen
do
    python3 -m "$study.run" "$step" --split dev
done
python3 -m "$study.show"
```

The binary ledgers stay in the working directory. Compare their digests with
`sha256sum -c ai/training/prose/returns/shorter/dev/ledgers.sha256` for the
development run. Use the analogous `test` file on the held-out run.

## Checking only the published totals

[The table check](verify.py) was added after the code freeze. It reads only the
published text and tab-separated files and needs no corpus. Among other things
it reconciles the overlapping groups of link observations, the separate reports
on repeated writing and the effect of waiting under the same agreement
requirement.

```bash
python3 -m ai.training.prose.returns.shorter.verify dev
python3 -m ai.training.prose.returns.shorter.verify test
```
