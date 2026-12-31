# Check reference and placement against one another

Use Python 3.14, C++20 and a little-endian machine. Start with
[the paragraph transfer](../../reproduce.md). This adds about 0.5 GiB of storage
per full split.

Run the proposal stage **before** attaching the
[reference labels](../README.md). The reader sees the training text, original
active votes and the visible opening X. On each opening the [writer](all.cpp)
checks all nineteen prior decisions against the corresponding physical site and
records a separate six-position proposal for every retained training site. The
`.offers` file uses four-byte unsigned integers. Each opening has five header
fields giving request number, row, cut, width of X and number of sites. Each
following record contains the site ID followed by six positions padded with zero
from End onward.

```bash
set -e
a=ai/training/prose/opening/interior/meaning/placement
t=tmp/symbols/prose/opening/interior/meaning/placement
m=ai.training.prose.opening.interior.meaning.placement
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest "$m.test_placement"
mkdir -p "$t"
s=dev # repeat for test
python3 -m "$m.run" "$s" > "$t/$s-write.txt"
sha256sum "$t/$s.offers" > "$t/$s.frozen"
```

Now run the reference evaluation for this split using its
[dependency update](../dependency.md) and [original guide](../reproduce.md).
Then run the comparisons.

```bash
python3 -m "$m.audit" "$s" > "$t/$s-audit.txt"
python3 -m "$m.report" "$s" > "$t/$s-report.txt"
sha256sum -c "$t/$s.frozen"
for k in write audit report
do
    cmp "$a/$s-$k.txt" "$t/$s-$k.txt"
done
sha256sum -c "$a/$s.sha256"
python3 -m "$m.examples" "$s"
```

The [audit](audit.py) takes the first and each subsequent 997th active cut and
the cuts of the first twelve ambiguous opportunities for each label relation
where available. It reads every retained training address there and reconstructs
the words in Python. The [tests](test_placement.py) change the hidden words and
labels, reject a truncated file, retain a first ambiguous opportunity without an
available matching destination and check the pair products by exhaustive
enumeration over four donors.

## Reading the comparisons

[Joining](outcomes.py) and [counting](report.py) must recover the opportunity
and availability counts from the earlier reference study for each of the four
relations in `main` and `leaders`. A panel gives those two counts followed by
opportunities with both a same and a different key **after** restricting to one
representative per training article, then the number of author articles and
spellings represented in this last group.

- `pairs1` and `pairs6` give total opportunities, positive and negative
  differences of the pair products, equal nonzero products, two zeros, sums of
  each product and largest contribution to the sum of both from one prompt. The
  products compare the next or all six positions, respectively.
- The other rows count comparisons, changes in proposed words or keys, number
  correct in each of two methods A and B, gains and losses of A against B,
  positive and negative net article counts and the same by spelling. Finally
  they give the largest and smallest net total among spellings contributing at
  least one gain or loss, with zero for no contributors.
- `_next` uses the first position including End. `_six` uses six real positions.
  `_label` measures destination agreement. `earliest` compares the first
  matching destination (A) with the first differing destination (B). `center`
  uses the best centered text agreement within each of those alternatives.
  `equal` uses the first feasible pair with equal shared Mass and centered
  agreement counts.
- `popular`, `tied` and `rare` partition `earliest` by the number of articles
  with the matching key compared to the largest single other count. `first_page`
  takes the first such pair in the author article before checking remaining
  length. `clear` passes the shared-text screen and `new` requires a six absent
  from training.
- `reverse`, `mass` and `order` compare a choice by centered agreement (A) with
  the indicated text or order control (B), using the whole sample even when the
  author's key is absent. `won` and `lost` restrict the `reverse` comparison of
  proposals to the cases where A alone or B alone had the right key. `from_next`
  and `from_six` compare the earlier labels of the first representative with a
  correct proposal (A) to the first with an incorrect one (B).
- [Examples](examples.py) show the first gain and loss on the `earliest_next`
  comparison. Use `--relation start`, `--relation display` or
  `--relation different` for other relations and `--leaders` for co-leaders
  alone.
