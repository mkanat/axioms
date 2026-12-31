# Looking up a new opening

Once the [training index](../../corpus/links/index/README.md) and page numbers
exist, any opening can be answered without providing a page, a length still to
come or a list of evaluation prompts. The [English reader](../live/__main__.py)
handles spelling and display. For example, with [the pilot](reproduce.md)
prepared, compare two ways of choosing a continuation.

```sh
python3 -m ai.training.prose.live --pilot --rule one --rule one_col --trace "the city is located"
```

## An index on the training rows

A frequent spelling can have millions of possible continuations. It is possible
to compare every one of them at each request. A faster option is to answer the
common questions in advance. Run the command for the desired corpus once.

```sh
python3 -m ai.training.prose.literal.catalog --pilot --minimum 8
python3 -m ai.training.prose.literal.catalog
```

[The builder](catalog.cpp) uses only the training index and the training article
boundaries. It lists every contiguous ending occurring at least 1,024 times on
the full corpus, or at the requested count on a smaller one. Each entry gives
the exact votes after that ending and a list of its common one-position
extensions to the left. A rare ending cannot become common by demanding another
earlier Mass. All children of a common ending can therefore be found by sorting
only its own sites by the preceding Mass.

The positions for one or two words are already in this order in the main index.
The new index orders each common triple's positions by successively earlier
Masses. Longer endings name subranges of those positions. The fields
`first_child`, `children` in [an entry](catalog.hpp) identify the common
extensions. The fields `begin` and `choice.sites` identify the full range of
occurrences. An extension too rare to have its own entry is still recoverable by
two searches in that range. [The live reader](live.hpp) examines all such sites
directly, including any matching positions further left. The threshold only
affects which comparisons can be done ahead of time.

To count the same reply at shorter alignments, move the origin to the last real
word of that reply. For example, the number of times **c** is followed by **x y
End** equals the number of occurrences of **c x y** immediately before End. An
entry's `ends` field gives precisely that count. For a six-word reply that never
reached End, every occurrence of the combined sequence qualifies. Extending to
the left gives all the counts for
[the prescribed tie order](controls.md#how-to-decide-ties). As before, once a
left extension becomes rare, the same comparisons continue on the remaining
sites directly.

The catalog lives under `prose/literal/catalog` relative to the training root.
Keep it with exactly the index used to generate it. Startup checks the table
lengths and format. To compare all bytes against a fresh build, repeat the
corresponding command with `--check`.

For the full training index, 70,226 individual spellings reached the cutoff.
They cover 3,261,852,174 positions. Including longer endings, the builder
counted 7,138,777,762 observations on 760,008 distinct endings. Of those, 63,456
had at least two positions and a tie in the first or whole vote.

| Catalog file |         Bytes | What it contains                          |
| ------------ | ------------: | ----------------------------------------- |
| `info`       |            32 | Format, cutoff and sizes                  |
| `entries`    |    54,720,648 | Root and 760,008 records at 72 bytes each |
| `sites`      | 4,012,061,056 | 1,003,015,264 training origins            |

These files add 3.79 GiB to the original training index. A three-worker build
took 10 minutes 59 seconds on the shared 60 GiB Linux machine with the training
text already in memory. Verify the files using
`sha256sum -c ai/training/prose/literal/catalog.sha256`.

## Integer prompts

[The C++20 example](example.cpp) uses the original reader without precomputed
counts. It accepts one line of space-separated positive word identifiers at a
time and writes one line of JSON per opening. Compile from the repository root
after the [development selections](selected.hpp) are available.

```sh
g++ -std=c++20 -O3 -pthread ai/training/prose/literal/example.cpp -o tmp/symbols/prose/literal/example
printf '1 2 3\n1 3\n' | tmp/symbols/prose/literal/example tmp/symbols/prose/pilot
```

Use the same interface with the optional catalog by changing the include from
`query.hpp` to `live.hpp` and qualifying `Continuations` with `live::` inside
the example's namespace. The following sequence needs no evaluation files.

```cpp
#include "ai/training/prose/literal/live.hpp"
#include "ai/training/prose/literal/selected.hpp"

int main() {
  literal::live::Continuations reader("tmp/symbols/prose/pilot");
  std::vector<literal::Id> visible{1, 2, 3};
  auto decision = reader.ask(visible);
  auto next = reader.words(decision.origins[literal::study::chosen_next]);
  auto six = reader.words(decision.origins[literal::study::chosen_six]);
  return next.empty() && six.empty() ? 1 : 0;
}
```

Reuse the reader across prompts. `accelerated()` reports whether the catalog was
available at construction. An optional second constructor argument limits the
number of short endings remembered for reuse in the process. Zero disables this
reuse. Use one reader per thread.

- An empty input produces silence. Zero is reserved for End, so it cannot be in
  an opening. Spellings unseen in training use positive identifiers beyond its
  vocabulary. No literal match can include such a spelling.
- `decision.one.record` and `decision.three.record` have the eight
  [primary fields](../files.md#literal-decisions). Each accompanying `witnesses`
  vector holds every training origin in ascending order if the width is at least
  three and the count at most 256. Otherwise it is empty.
- `decision.origins` gives one training address per [rule](choose.hpp).
  `words(address)` returns the continuation of length at most six including any
  earlier End. The next-position choice uses its first element. A single zero
  represents an immediate End. Address zero yields the empty vector, meaning
  silence.

## Replay checks

After the pilot and its batch controls are available, the following checks
compare every primary field, every stored occurrence and the origins selected by
all 32 controls at every opening. The pilot has 75,452 openings. `check_catalog`
builds temporary indexes at eleven cutoffs ranging from two to a cutoff above
the entire training corpus. It repeats the cutoff of eight with one worker and
two and checks byte identity.

```sh
python3 -m ai.training.prose.literal.check_catalog
python3 -m ai.training.prose.literal.benchmark dev --pilot --repeats 2
python3 -m ai.training.prose.literal.benchmark dev --pilot --repeats 2 --plain
python3 -m ai.training.prose.literal.benchmark dev --step 1009 --repeats 2
python3 -m ai.training.prose.literal.benchmark dev --step 100003 --repeats 2
python3 -m ai.training.prose.literal.benchmark dev --step 100003 --repeats 2 --plain
```

The [timer](benchmark.cpp) measures `ask` on one persistent reader. It times
startup separately. Decoding addresses, checking the saved claims, cutting
prompts and compiling the reader are outside the per-prompt measurements.
`--step` selects request numbers zero and successive multiples in physical
order. Repeating a pass reuses both the reader and whatever training pages
remain in memory.

## What the index changed

On development, the two readers agreed with every requested vote, stored witness
and control origin in the checks below. Times are for the
[recorded passes](results/dev.timing.tsv) on a machine also serving other corpus
readers. They depend strongly on which parts of the training text and position
files were already in memory.

| Reader  | Openings | Pass | Total in `ask` |   Median | 95th percentile |    Slowest |
| ------- | -------: | ---: | -------------: | -------: | --------------: | ---------: |
| Direct  |      345 |    1 |      159.197 s | 4.037 ms |         1.312 s |   72.524 s |
| Indexed |      345 |    1 |        0.575 s | 0.752 ms |        7.031 ms |  18.531 ms |
| Direct  |      345 |    2 |        0.930 s | 0.515 ms |        8.216 ms | 115.276 ms |
| Indexed |      345 |    2 |        0.052 s | 0.044 ms |        0.610 ms |   2.057 ms |
| Indexed |   34,181 |    1 |       49.360 s | 0.333 ms |        5.374 ms | 375.096 ms |
| Indexed |   34,181 |    2 |       36.139 s | 0.229 ms |        3.870 ms | 310.102 ms |

The two 345-opening runs use exactly the same prompts. They include the first
opening of development, a single spelling with 213,023,656 training sites.
Direct counting can have a high cost on a first encounter of this kind. On a
second pass even the direct reader has remembered some earlier votes. The larger
indexed check has a much wider range of prompts than its in-process cache can
hold. Measured construction of the reader took 1.23 to 1.87 seconds, separate
from the query totals. The check covers a systematic sample of development. The
small pilot replay above covers every turn.
