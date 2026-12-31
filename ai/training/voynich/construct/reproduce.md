# Reproducing the Voynich experiments

[Overview](README.md) · [Experiments on English](size.md) ·
[Original plan](plan.md) · [Construction rules](rules.md)

Run these commands at the repository root with Python 3.12 or newer. The
experiments use the standard library and the source code in this repository. The
word space studies also require `g++` with C++20. Reducing `--jobs` reduces
simultaneous memory use. The original corpus and the large lists of proposals
stay under `tmp/`. The saved results are small tab-separated tables.

## Source and examples

```sh
mkdir -p tmp/voynich
curl -4 -fsSL https://www.voynich.nu/data/ZL3b-n.txt -o tmp/voynich/ZL3b-n.txt
sha256sum tmp/voynich/ZL3b-n.txt
python3 -m ai.training.voynich.construct.show --locus f111r.14
python3 -m ai.training.voynich.construct.show --locus f14r.3 --budget 0
python3 -m ai.training.voynich.construct.show --locus f14r.3
python3 -m ai.training.voynich.construct.show --boundary dchedar oteey
python3 -m ai.training.voynich.construct.show --panel s2 --triple okar or aiin
python3 -m ai.training.voynich.construct.show --prefix dchedar oteey lchey ykeeeos aiin
```

[The reader](data.py) requires Zandbergen–Landini version 3b with SHA-256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
[The demonstration](show.py) reads the saved proposals when available and can
recompute just the required lists. The default group is `s3`. Use `--divide` to
supply a string directly, `--count` to give a word count, `--word` for a
spelling and `--order` for a bag of two to eight words. The locator option
requires a held-out locus. The other options let the reader choose any input,
which can include training material.

## Which text supplied the evidence?

We use the [earlier parser](../check.py), taking the first alternative,
preserving extended EVA units and retaining only P loci. A comma marks an
uncertain space. The main reading splits it. The alternate reading joins it. The
digital text and its spaces are the reference throughout. A row marked `clear`
has no question mark, bracketed alternative, comma or `<->` in the source after
comment removal. This tag is used only when scoring.

- `s0` through `s4` partition the main reading by SHA-256 of the folio name
  modulo five. Both faces and all sections of a folio stay together. Assign f85,
  f86 and fRos to the group of f85. Each group is tested against the other four.
  Only the strings go to the constructor.
- `j0` through `j4` repeat those splits with uncertain spaces joined. `M` and
  `T` withhold each of two entire quires on the primary reading. All three
  checks reuse material from the main experiment.
- Sum the five `s` rows for any one condition, including denominators. Compute
  rates after summing. Distinct types are counted once per group. Do not add
  different readings, quire tests, nested subsets or methods to estimate the
  amount of independent evidence.

## Generate before scoring

```sh
set -e
study=ai.training.voynich.construct
dir=ai/training/voynich/construct
python3 -m "$study.write" --jobs 4 > tmp/voynich/forecasts.sha256
cmp "$dir/forecasts.sha256" tmp/voynich/forecasts.sha256
for task in score order context edits existing existing_order anagrams requests reorder intervals units sweep divisions benefit stream capacity
do
  python3 -m "$study.$task" --jobs 4
done
python3 -m "$study.profile"
python3 -m "$study.trace"
```

[Predictions](write.py) for all twelve panels were saved and
[hashed](forecasts.sha256) before the first lookup of construction hits. The
[scorer](score.py) verifies the hashes. It writes the individual matches to
`tmp/voynich/construct/hits.tsv`. The full [capacity count](capacity.py) is
independent of the finite lists and can take several minutes. Run `divisions`
before `benefit` as the second solver checks the first solver's output. Each
program defaults to the tracked [results directory](results/). For a
side-by-side rerun supply the same alternate `--out` directory to each scoring
program.

The [tests of the existing systems](engines.md) use the original training
programs. [Construction](writing.md), [order](order.md) and
[word division](spaces.md) identify the extensions. The [initial plan](plan.md)
followed an earlier pilot on this same transcription.
[Later checks](followup.md), [ordering](order_plan.md), [units](units.md),
[division](unspaced.md) and [corpus size](size_plan.md) had the benefit of
earlier results. Examples were chosen after scoring. The experimental schedules
and changes of unit are part of the method.

## English and scale

Prepare the [shared corpus](../../corpus/README.md) if needed. The tests below
need only its Brown files and the ZL3b source. The first command prepares other
small English corpora too.

```sh
python3 -m ai.training.corpus.prepare
grep 'tmp/symbols/brown/' ai/training/corpus/prepared.sha256 | sha256sum --check
study=ai.training.voynich.construct
python3 -m "$study.english.measure" --jobs 4
python3 -m "$study.matched" writing --jobs 4
python3 -m "$study.matched" ordering --jobs 4
for task in size ambiguity minimum scale tails
do
  python3 -m "$study.$task" --jobs 4
done
```

[Source offsets](english/results/sources.tsv) identify the five disjoint English
samples. The main control matches the word count of each line. The
[second layout](english/README.md) preserves each excerpt's internal sentence
divisions. The [growth study](size.py) uses the held group at every size and
four deterministic orders of the remaining folio groups. Use `eighths=8` only
once per sample and group, or average across the identical repeats.

In [the English construction tables](matched.py), `clear` includes every English
line and folio names only group documents. After the main comparisons we checked
[alternative divisions](ambiguity.py), [minimum word lengths](minimum.py),
isolated pair directions, [larger English references](scale.py) and
[which recorded endings could possibly be reached](tails.py). These diagnostics
use the same test texts.

The [letter chain comparison](chains_plan.md) uses both sources and takes about
a minute.

```sh
python3 -m ai.training.voynich.construct.chains --jobs 4
```

The [divider comparison](dividers_plan.md) took under two minutes with 30 jobs.

```sh
python3 -m ai.training.voynich.construct.dividers --jobs 4
```

## Spacing and possible mistakes

Use both sources above for the [sensitivity study](uncertainty.md). These
programs leave the earlier predictions and reference texts untouched. The gap
test builds the original C++ aligner and uses its own temporary files. The other
three need only Python and the local inputs.

```sh
for task in uncertainty mistakes gaps witnesses
do
  python3 -m "ai.training.voynich.construct.$task" --jobs 4
done
```

## Checks

```sh
python3 -m unittest \
  ai.training.voynich.construct.test_construct \
  ai.training.voynich.construct.test_order \
  ai.training.voynich.construct.test_score \
  ai.training.voynich.construct.test_existing \
  ai.training.voynich.construct.test_transfer \
  ai.training.voynich.construct.english.test_samples \
  ai.training.voynich.construct.test_comparison \
  ai.training.voynich.construct.test_uncertainty \
  ai.training.voynich.construct.test_chains \
  ai.training.voynich.construct.test_dividers
```

The tests include literal enumeration on small inputs, equality to the original
signed-position observations, the split of the source documents, independent
checks of permissible continuations and consistency among the saved tables. The
English input checks require the prepared local data.
