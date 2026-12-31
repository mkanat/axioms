# Repeating the checks

Run from the repository root with Python 3.12 or later and g++ with C++20
support. The fixtures need no corpus.

```sh
d=ai/training/editions/unpaired/checks
m=ai.training.editions.unpaired.checks
x=tmp/symbols/editions/unpaired/checks
mkdir -p "$x"
sha256sum -c "$d/before.sha256"
python3 -m unittest "$m.test_checks"
```

For the full checks, produce the [study inputs and forecasts](../) first. Keep
the independently sorted text files, discovery products, paired training files
in both directions, requests, positions, reference texts, forecasts, by-book
counts and the compiled writer. The checks write only beneath
`tmp/symbols/editions/unpaired/checks/`. They compile their own copy of the
discovery program and the independent comparators. Use a separate process per
command.

```sh
for split in dev test
do
    if [ "$split" = dev ]
    then
        set -- bbe-ylt
    else
        set -- one-two bbe-one bbe-two ylt-one ylt-two
    fi
    python3 -m "$m.rekey" "$@" > "$x/$split.rekey.tsv"
    python3 -m "$m.origins" "$@" > "$x/$split.origins.tsv"
    python3 -m "$m.margins" "$@" > "$x/$split.margins.tsv"
    python3 -m "$m.overlap" "$split" > "$x/$split.overlap.tsv"
    if [ "$split" = dev ]
    then
        set -- bbe-ylt ylt-bbe
    else
        set -- one-two two-one bbe-one one-bbe bbe-two two-bbe \
            ylt-one one-ylt ylt-two two-ylt
    fi
    python3 -m "$m.replay" "$@" > "$x/$split.replay.tsv"
    python3 -m "$m.scores" "$split" "$@" > "$x/$split.scores.tsv"
done
for f in "$d"/results/*.tsv
do
    cmp "$f" "$x/${f##*/}"
done
```

## Reading the tables

The [plan](plan.md) specifies what to compare. A mismatch stops the
corresponding command.

- **rekey** counts files reproduced byte for byte after permuting both inputs.
  The remaining columns count pairs and word links checked after replacing every
  spelling.
- **origins** gives accepted pairs, matched positions and the number of links
  learned through each round. The last three columns count sampled questions,
  reciprocal winners among them and individual comparisons in the exhaustive
  search, including reverse checks.
- **margins** counts addresses with a repeated alphabetic projection on either
  side. The last column counts proposed text pairs found under the same
  editorial address, up to the multiplicity of each true pair. It includes
  accidental matches in broken pairings.
- **overlap** gives the number of held-out addresses, those flagged under each
  projection and both, and those clear under both. The last two columns count
  distinct literal six-token sequences shared with the earlier split.
- **replay** counts paired training rows, renamed requests, the original
  requests in each separate process before duplication, independent vote
  recounts and the long requests among them. The final column counts all
  qualifying exact endings with at least two new lexical spellings included in
  that recount, even if the fixed sample already contained them.
- **scores** gives the number of questions in each panel and exact answers.
  Condition names use Strong. Other writer names use the second set of recovered
  pairs. `missing` and `first_missing` count requests requiring at least one
  unavailable lexical spelling for the second and first rounds. `both_available`
  counts requests passing this vocabulary check for both. Gains and losses
  compare second with first. The two blocked columns count gains or losses where
  the losing side failed the vocabulary check.
